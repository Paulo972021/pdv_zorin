from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from app.db.database import get_connection, initialize_database
from app.services import nfe_service
from app.services.clientes_service import cadastrar_cliente
from app.services.nfe_service import (
    assinar_xml_nfe,
    autorizar_nfe_homologacao,
    gerar_estrutura_nfe,
    gerar_json_nfe,
    gerar_xml_nfe,
    listar_vendas_para_selecao,
)
from app.services.produtos_service import cadastrar_produto
from app.services.vendas_service import salvar_venda


def setup_function() -> None:
    initialize_database()
    with get_connection() as conn:
        conn.execute("DELETE FROM itens_venda")
        conn.execute("DELETE FROM vendas")
        conn.execute("DELETE FROM produtos")
        conn.execute("DELETE FROM clientes")
        conn.commit()

    for xml_dir_name in ("nfe_json", "nfe_xml", "nfe_xml_assinado", "nfe_retorno", "nfe_logs"):
        xml_dir = Path(xml_dir_name)
        if xml_dir.exists():
            for file in xml_dir.glob("*.xml"):
                file.unlink()

    for cert_name in ("cert_teste.pfx", "cert_teste_inexistente.pfx"):
        cert_path = Path(cert_name)
        if cert_path.exists():
            cert_path.unlink()


def test_listar_vendas_para_selecao() -> None:
    cliente_id = cadastrar_cliente("Cliente NFe", "99999999999", "Rua NF")
    produto_id = cadastrar_produto("Produto NF", 10.0, "0000.00.00", 5)
    venda_id = salvar_venda(cliente_id, [{"produto_id": produto_id, "quantidade": 2, "preco": 10.0}])

    vendas = listar_vendas_para_selecao()

    assert len(vendas) == 1
    assert vendas[0]["id"] == venda_id
    assert vendas[0]["cliente_nome"] == "Cliente NFe"
    assert vendas[0]["total"] == 20.0


def test_gerar_estrutura_nfe_com_blocos_e_totais() -> None:
    cliente_id = cadastrar_cliente("Maria", "12345678901", "Rua A")
    prod1 = cadastrar_produto("Teclado", 100.0, "8471.60.52", 10)
    prod2 = cadastrar_produto("Mouse", 50.0, "8471.60.53", 15)
    venda_id = salvar_venda(
        cliente_id,
        [
            {"produto_id": prod1, "quantidade": 1, "preco": 100.0},
            {"produto_id": prod2, "quantidade": 2, "preco": 50.0},
        ],
    )

    nfe_data = gerar_estrutura_nfe(venda_id)

    assert "emitente" in nfe_data
    assert "destinatario" in nfe_data
    assert "produtos" in nfe_data
    assert "valores" in nfe_data
    assert "venda" in nfe_data

    assert nfe_data["emitente"]["nome"] == "PDV Zorin LTDA"
    assert nfe_data["destinatario"]["nome"] == "Maria"
    assert len(nfe_data["produtos"]) == 2
    assert nfe_data["valores"]["total_itens"] == 200.0
    assert nfe_data["valores"]["total_nota"] == 200.0


def test_gerar_estrutura_nfe_com_campos_fiscais_do_produto() -> None:
    cliente_id = cadastrar_cliente("Fiscal", None, "Rua Fiscal")
    prod = cadastrar_produto(
        nome="Produto Fiscal",
        preco=15.0,
        ncm="1234.56.78",
        estoque=5,
        codigo_interno="SKU-FISCAL",
        unidade_comercial="UN",
        cest="1234567",
        cfop="5102",
        origem="0",
        csosn="102",
        cst_pis="01",
        cst_cofins="01",
        aliquota_icms=18,
        aliquota_pis=1.65,
        aliquota_cofins=7.6,
    )
    venda_id = salvar_venda(
        cliente_id,
        [{"produto_id": prod, "quantidade": 2, "preco": 15.0}],
    )

    nfe_data = gerar_estrutura_nfe(venda_id)
    item = nfe_data["produtos"][0]

    assert item["codigo_interno"] == "SKU-FISCAL"
    assert item["unidade_comercial"] == "UN"
    assert item["ncm"] == "1234.56.78"
    assert item["cest"] == "1234567"
    assert item["cfop"] == "5102"
    assert item["origem"] == "0"
    assert item["csosn"] == "102"
    assert item["cst_pis"] == "01"
    assert item["cst_cofins"] == "01"
    assert item["aliquota_icms"] == 18
    assert item["aliquota_pis"] == 1.65
    assert item["aliquota_cofins"] == 7.6


def test_gerar_xml_nfe_para_venda_valida_com_estrutura_fiscal() -> None:
    cliente_id = cadastrar_cliente("Maria", "12345678901", "Rua A")
    prod1 = cadastrar_produto("Teclado", 100.0, "8471.60.52", 10)
    venda_id = salvar_venda(
        cliente_id,
        [{"produto_id": prod1, "quantidade": 2, "preco": 100.0}],
    )

    xml_path = gerar_xml_nfe(venda_id)
    assert Path(xml_path).exists()

    root = ET.parse(xml_path).getroot()
    assert root.tag == "NFe"

    inf_nfe = root.find("infNFe")
    assert inf_nfe is not None

    assert inf_nfe.find("ide") is not None
    assert inf_nfe.find("emit") is not None
    assert inf_nfe.find("dest") is not None
    assert inf_nfe.find("total") is not None

    det_items = inf_nfe.findall("det")
    assert len(det_items) == 1
    assert det_items[0].attrib.get("nItem") == "1"

    total = inf_nfe.find("total/ICMSTot")
    assert total is not None
    assert total.find("vProd").text == "200.0"
    assert total.find("vNF").text == "200.0"


def test_gerar_xml_nfe_com_campos_fiscais_do_produto() -> None:
    cliente_id = cadastrar_cliente("Fiscal XML", None, None)
    prod = cadastrar_produto(
        nome="Produto XML",
        preco=10.0,
        ncm="8471.60.52",
        estoque=5,
        codigo_interno="SKU-XML",
        unidade_comercial="UN",
        cest="7654321",
        cfop="5101",
        origem="0",
        csosn="500",
        cst_pis="49",
        cst_cofins="49",
        aliquota_icms=12,
        aliquota_pis=0.65,
        aliquota_cofins=3.0,
    )
    venda_id = salvar_venda(cliente_id, [{"produto_id": prod, "quantidade": 1, "preco": 10.0}])

    xml_path = gerar_xml_nfe(venda_id)
    inf_nfe = ET.parse(xml_path).getroot().find("infNFe")
    assert inf_nfe is not None

    prod_xml = inf_nfe.find("det/prod")
    assert prod_xml is not None
    assert prod_xml.findtext("cProd") == "SKU-XML"
    assert prod_xml.findtext("uCom") == "UN"
    assert prod_xml.findtext("CEST") == "7654321"
    assert prod_xml.findtext("CFOP") == "5101"

    imposto_xml = inf_nfe.find("det/imposto")
    assert imposto_xml is not None
    assert imposto_xml.findtext("ICMS/orig") == "0"
    assert imposto_xml.findtext("ICMS/CSOSN") == "500"
    assert imposto_xml.findtext("PIS/CST") == "49"
    assert imposto_xml.findtext("COFINS/CST") == "49"


def test_venda_sem_cliente_identificado_gera_json_xml_sem_erro() -> None:
    prod = cadastrar_produto("Sem Cliente", 20.0, "1111.11.11", 10)
    venda_id = salvar_venda(None, [{"produto_id": prod, "quantidade": 1, "preco": 20.0}])

    estrutura = gerar_estrutura_nfe(venda_id)
    assert estrutura["destinatario"]["nome"] == "Consumidor não identificado"
    assert estrutura["destinatario"]["cpf_cnpj"] is None

    xml_path = gerar_xml_nfe(venda_id)
    dest = ET.parse(xml_path).getroot().find("infNFe/dest")
    assert dest is not None
    assert dest.findtext("xNome") == "Consumidor não identificado"


def test_assinar_xml_nfe_gera_caminho_de_saida(monkeypatch: pytest.MonkeyPatch) -> None:
    cliente_id = cadastrar_cliente("Assinatura", "11111111111", "Rua A")
    prod1 = cadastrar_produto("Produto Ass", 10.0, "1234.56.78", 3)
    venda_id = salvar_venda(
        cliente_id,
        [{"produto_id": prod1, "quantidade": 2, "preco": 10.0}],
    )

    cert_path = Path("cert_teste.pfx")
    cert_path.write_bytes(b"FAKE_PFX")

    def _fake_signer(xml_bytes: bytes, certificado_path: str, senha_certificado: str) -> bytes:
        return xml_bytes + b"\n<!-- assinado -->"

    monkeypatch.setattr(nfe_service, "_assinar_xml_com_pynfe", _fake_signer)

    output_path = assinar_xml_nfe(venda_id, str(cert_path), "1234")

    assert output_path.endswith(f"nfe_venda_{venda_id}_assinado.xml")
    assert Path(output_path).exists()


def test_assinar_xml_nfe_com_cliente_opcional(monkeypatch: pytest.MonkeyPatch) -> None:
    prod = cadastrar_produto("Sem Cliente Ass", 12.0, "1234.00.00", 2)
    venda_id = salvar_venda(None, [{"produto_id": prod, "quantidade": 1, "preco": 12.0}])

    cert_path = Path("cert_teste.pfx")
    cert_path.write_bytes(b"FAKE_PFX")

    def _fake_signer(xml_bytes: bytes, certificado_path: str, senha_certificado: str) -> bytes:
        return xml_bytes + b"\n<!-- assinado cliente opcional -->"

    monkeypatch.setattr(nfe_service, "_assinar_xml_com_pynfe", _fake_signer)

    output_path = assinar_xml_nfe(venda_id, str(cert_path), "1234")
    assert Path(output_path).exists()


def test_assinar_xml_nfe_venda_inexistente() -> None:
    cert_path = Path("cert_teste_inexistente.pfx")
    cert_path.write_bytes(b"FAKE_PFX")

    with pytest.raises(ValueError, match="Venda não encontrada"):
        assinar_xml_nfe(999999, str(cert_path), "1234")


def test_assinar_xml_nfe_sem_certificado_ou_senha() -> None:
    with pytest.raises(ValueError, match="caminho do certificado"):
        assinar_xml_nfe(1, "", "1234")

    with pytest.raises(ValueError, match="senha do certificado"):
        assinar_xml_nfe(1, "/tmp/cert.pfx", "")


def test_autorizar_nfe_homologacao_fluxo_com_mock(monkeypatch: pytest.MonkeyPatch) -> None:
    cliente_id = cadastrar_cliente("Cliente Homolog", "33333333333", "Rua H")
    produto_id = cadastrar_produto("Produto H", 25.0, "1111.22.33", 10)
    venda_id = salvar_venda(
        cliente_id,
        [{"produto_id": produto_id, "quantidade": 2, "preco": 25.0}],
    )

    cert_path = Path("cert_teste.pfx")
    cert_path.write_bytes(b"FAKE_PFX")

    xml_assinado_path = Path("nfe_xml_assinado") / f"nfe_venda_{venda_id}_assinado.xml"
    xml_assinado_path.parent.mkdir(parents=True, exist_ok=True)
    xml_assinado_path.write_text("<NFe><assinado/></NFe>", encoding="utf-8")

    def _fake_transmissao(xml_assinado: bytes, certificado_path: str, senha_certificado: str, uf: str) -> bytes:
        return b"<retConsReciNFe><cStat>100</cStat><xMotivo>Autorizado o uso da NF-e</xMotivo></retConsReciNFe>"

    monkeypatch.setattr(nfe_service, "_transmitir_nfe_homologacao", _fake_transmissao)

    resultado = autorizar_nfe_homologacao(venda_id, str(cert_path), "1234", "pr")

    assert resultado["sucesso"] is True
    assert resultado["status"] == "100"
    assert "Autorizado" in str(resultado["motivo"])
    assert str(resultado["arquivo_json"]).endswith(f"nfe_venda_{venda_id}.json")
    assert str(resultado["arquivo_envio"]).endswith(f"nfe_venda_{venda_id}.xml")
    assert str(resultado["arquivo_assinado"]).endswith(f"nfe_venda_{venda_id}_assinado.xml")
    assert str(resultado["arquivo_retorno"]).endswith(f"retorno_venda_{venda_id}.xml")
    assert str(resultado["arquivo_log"]).endswith(f"log_venda_{venda_id}.txt")
    assert Path(str(resultado["arquivo_json"])).exists()
    assert Path(str(resultado["arquivo_retorno"])).exists()
    assert Path(str(resultado["arquivo_log"])).exists()

    log_content = Path(str(resultado["arquivo_log"])).read_text(encoding="utf-8")
    assert "venda_id=" in log_content
    assert "venda_com_cliente_identificado=True" in log_content
    assert "arquivo_json=" in log_content
    assert "arquivo_xml=" in log_content
    assert "arquivo_assinado=" in log_content
    assert "campos_fiscais_itens=" in log_content


def test_autorizar_nfe_homologacao_validacoes_obrigatorias() -> None:
    with pytest.raises(ValueError, match="caminho do certificado"):
        autorizar_nfe_homologacao(1, "", "1234", "PR")

    with pytest.raises(ValueError, match="senha do certificado"):
        autorizar_nfe_homologacao(1, "/tmp/cert.pfx", "", "PR")

    with pytest.raises(ValueError, match="UF"):
        autorizar_nfe_homologacao(1, "/tmp/cert.pfx", "1234", "")


def test_autorizar_nfe_homologacao_venda_inexistente() -> None:
    cert_path = Path("cert_teste_inexistente.pfx")
    cert_path.write_bytes(b"FAKE_PFX")

    with pytest.raises(ValueError, match="Venda não encontrada"):
        autorizar_nfe_homologacao(999999, str(cert_path), "1234", "PR")


def test_log_homologacao_com_consumidor_nao_identificado(monkeypatch: pytest.MonkeyPatch) -> None:
    prod = cadastrar_produto("Produto sem cliente", 9.0, "1111.11.11", 3, codigo_interno="SKU-CLI0")
    venda_id = salvar_venda(None, [{"produto_id": prod, "quantidade": 1, "preco": 9.0}])

    cert_path = Path("cert_teste.pfx")
    cert_path.write_bytes(b"FAKE_PFX")

    xml_assinado_path = Path("nfe_xml_assinado") / f"nfe_venda_{venda_id}_assinado.xml"
    xml_assinado_path.parent.mkdir(parents=True, exist_ok=True)
    xml_assinado_path.write_text("<NFe><assinado/></NFe>", encoding="utf-8")

    def _fake_transmissao(xml_assinado: bytes, certificado_path: str, senha_certificado: str, uf: str) -> bytes:
        return b"<retConsReciNFe><cStat>100</cStat><xMotivo>OK</xMotivo></retConsReciNFe>"

    monkeypatch.setattr(nfe_service, "_transmitir_nfe_homologacao", _fake_transmissao)

    resultado = autorizar_nfe_homologacao(venda_id, str(cert_path), "1234", "PR")
    log_content = Path(str(resultado["arquivo_log"])).read_text(encoding="utf-8")
    assert "venda_com_cliente_identificado=False" in log_content


def test_autorizar_nfe_homologacao_retorna_erro_de_transmissao(monkeypatch: pytest.MonkeyPatch) -> None:
    cliente_id = cadastrar_cliente("Cliente Homolog", "33333333333", "Rua H")
    produto_id = cadastrar_produto("Produto H", 25.0, "1111.22.33", 10)
    venda_id = salvar_venda(
        cliente_id,
        [{"produto_id": produto_id, "quantidade": 2, "preco": 25.0}],
    )

    cert_path = Path("cert_teste.pfx")
    cert_path.write_bytes(b"FAKE_PFX")

    xml_assinado_path = Path("nfe_xml_assinado") / f"nfe_venda_{venda_id}_assinado.xml"
    xml_assinado_path.parent.mkdir(parents=True, exist_ok=True)
    xml_assinado_path.write_text("<NFe><assinado/></NFe>", encoding="utf-8")

    def _fake_transmissao(*args: object, **kwargs: object) -> bytes:
        raise RuntimeError("falha simulada")

    monkeypatch.setattr(nfe_service, "_transmitir_nfe_homologacao", _fake_transmissao)

    resultado = autorizar_nfe_homologacao(venda_id, str(cert_path), "1234", "PR")

    assert resultado["sucesso"] is False
    assert resultado["status"] == "ERRO_TRANSMISSAO"
    assert "falha simulada" in str(resultado["motivo"])
    assert str(resultado["arquivo_log"]).endswith(f"log_venda_{venda_id}.txt")
    assert Path(str(resultado["arquivo_log"])).exists()


def test_gerar_json_nfe_gera_arquivo() -> None:
    cliente_id = cadastrar_cliente("Json", None, None)
    prod = cadastrar_produto("Produto Json", 5.0, "0000.00.00", 1)
    venda_id = salvar_venda(cliente_id, [{"produto_id": prod, "quantidade": 1, "preco": 5.0}])
    json_path = gerar_json_nfe(venda_id)
    assert Path(json_path).exists()


def test_gerar_xml_nfe_para_venda_inexistente() -> None:
    with pytest.raises(ValueError, match="Venda não encontrada"):
        gerar_xml_nfe(999999)


def test_gerar_estrutura_nfe_para_venda_inexistente() -> None:
    with pytest.raises(ValueError, match="Venda não encontrada"):
        gerar_estrutura_nfe(999999)
