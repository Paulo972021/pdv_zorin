from __future__ import annotations

from datetime import datetime
import json
=======
import xml.etree.ElementTree as ET
from pathlib import Path
from random import randint
from typing import Any

from app.db.database import get_connection
from app.services.clientes_service import CONSUMIDOR_NAO_IDENTIFICADO_NOME
=======

# Provisório nesta fase do MVP:
# como ainda não há cadastro de emitente no sistema,
# usamos um bloco fixo local para montar a estrutura da NF-e.
EMITENTE_PROVISORIO = {
    "nome": "PDV Zorin LTDA",
    "cnpj": "00000000000191",
    "endereco": "Rua Local, 100 - Centro",
}


def listar_vendas_para_selecao() -> list[dict[str, str | int | float]]:
    """Retorna vendas salvas para seleção na aba de preparação de NF-e."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT v.id, c.nome, v.data, v.total
            FROM vendas v
            JOIN clientes c ON c.id = v.cliente_id
            ORDER BY v.id DESC
            """
        ).fetchall()

    return [
        {
            "id": int(row[0]),
            "cliente_nome": str(row[1]),
            "data": str(row[2]),
            "total": float(row[3]),
        }
        for row in rows
    ]


def gerar_estrutura_nfe(venda_id: int) -> dict[str, object]:
    """Monta estrutura JSON de NF-e para uma venda (sem emissão real/SEFAZ)."""
    with get_connection() as conn:
        venda_row = conn.execute(
            """
            SELECT v.id, v.data, v.total, c.nome, c.cpf_cnpj, c.endereco
            FROM vendas v
            JOIN clientes c ON c.id = v.cliente_id
            WHERE v.id = ?
            """,
            (int(venda_id),),
        ).fetchone()

        if venda_row is None:
            raise ValueError("Venda não encontrada.")

        itens_rows = conn.execute(
            """
            SELECT p.id, p.nome, p.ncm, iv.quantidade, iv.preco,
                   p.codigo_interno, p.unidade_comercial, p.cest, p.cfop,
                   p.origem, p.csosn, p.cst_pis, p.cst_cofins,
                   p.aliquota_icms, p.aliquota_pis, p.aliquota_cofins
=======
            SELECT p.id, p.nome, p.ncm, iv.quantidade, iv.preco
            FROM itens_venda iv
            JOIN produtos p ON p.id = iv.produto_id
            WHERE iv.venda_id = ?
            ORDER BY iv.id
            """,
            (int(venda_id),),
        ).fetchall()

    produtos: list[dict[str, object]] = []
    total_itens = 0.0

    for row in itens_rows:
        quantidade = float(row[3])
        preco_unitario = float(row[4])
        subtotal = quantidade * preco_unitario
        total_itens += subtotal

        produtos.append(
            {
                "id": int(row[0]),
                "nome": str(row[1]),
                "codigo_interno": row[5],
                "unidade_comercial": row[6],
                "ncm": row[2],
                "cest": row[7],
                "cfop": row[8],
                "origem": row[9],
                "csosn": row[10],
                "cst_pis": row[11],
                "cst_cofins": row[12],
                "aliquota_icms": float(row[13] or 0),
                "aliquota_pis": float(row[14] or 0),
                "aliquota_cofins": float(row[15] or 0),
=======
                "ncm": row[2],
                "quantidade": quantidade,
                "preco_unitario": preco_unitario,
                "subtotal": subtotal,
            }
        )

    destinatario_nome = str(venda_row[3])
    destinatario_cpf_cnpj = venda_row[4]
    if destinatario_nome == CONSUMIDOR_NAO_IDENTIFICADO_NOME:
        destinatario_cpf_cnpj = None

    return {
        "emitente": EMITENTE_PROVISORIO,
        "destinatario": {
            "nome": destinatario_nome,
            "cpf_cnpj": destinatario_cpf_cnpj,
            "endereco": venda_row[5],
            "consumidor_nao_identificado": destinatario_nome == CONSUMIDOR_NAO_IDENTIFICADO_NOME,
=======
    return {
        "emitente": EMITENTE_PROVISORIO,
        "destinatario": {
            "nome": str(venda_row[3]),
            "cpf_cnpj": venda_row[4],
            "endereco": venda_row[5],
        },
        "produtos": produtos,
        "valores": {
            "total_itens": total_itens,
            "total_nota": float(venda_row[2]),
        },
        "venda": {
            "id": int(venda_row[0]),
            "data": str(venda_row[1]),
        },
    }


def gerar_json_nfe(venda_id: int) -> str:
    """Gera e salva JSON da NF-e em arquivo local em ./nfe_json/."""
    estrutura = gerar_estrutura_nfe(venda_id)
    output_dir = Path("nfe_json")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"nfe_venda_{int(estrutura['venda']['id'])}.json"
    output_path.write_text(json.dumps(estrutura, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(output_path)


=======
def _build_ide(parent: ET.Element) -> None:
    ide = ET.SubElement(parent, "ide")
    ET.SubElement(ide, "cNF").text = str(randint(10000000, 99999999))
    ET.SubElement(ide, "natOp").text = "Venda"
    ET.SubElement(ide, "mod").text = "55"


def _build_emit(parent: ET.Element, emitente: dict[str, object]) -> None:
    emit = ET.SubElement(parent, "emit")
    ET.SubElement(emit, "xNome").text = str(emitente["nome"])
    ET.SubElement(emit, "CNPJ").text = str(emitente["cnpj"])

    ender_emit = ET.SubElement(emit, "enderEmit")
    ET.SubElement(ender_emit, "xLgr").text = str(emitente["endereco"])


def _build_dest(parent: ET.Element, destinatario: dict[str, object]) -> None:
    dest = ET.SubElement(parent, "dest")
    ET.SubElement(dest, "xNome").text = str(destinatario.get("nome") or "Consumidor final")

    cpf_cnpj = destinatario.get("cpf_cnpj")
    ET.SubElement(dest, "CPF_CNPJ").text = str(cpf_cnpj or "")

    ender_dest = ET.SubElement(dest, "enderDest")
    ET.SubElement(ender_dest, "xLgr").text = str(destinatario.get("endereco") or "")


def _build_det(parent: ET.Element, produtos: list[dict[str, object]]) -> None:
    for idx, produto in enumerate(produtos, start=1):
        det = ET.SubElement(parent, "det", attrib={"nItem": str(idx)})
        prod = ET.SubElement(det, "prod")

        ET.SubElement(prod, "cProd").text = str(produto.get("codigo_interno") or produto["id"])
        ET.SubElement(prod, "xProd").text = str(produto["nome"])
        ET.SubElement(prod, "NCM").text = str(produto.get("ncm") or "")
        ET.SubElement(prod, "CEST").text = str(produto.get("cest") or "")
        ET.SubElement(prod, "CFOP").text = str(produto.get("cfop") or "")
        ET.SubElement(prod, "uCom").text = str(produto.get("unidade_comercial") or "UN")
        ET.SubElement(prod, "qCom").text = str(produto["quantidade"])
        ET.SubElement(prod, "vUnCom").text = str(produto["preco_unitario"])
        ET.SubElement(prod, "vProd").text = str(produto["subtotal"])

        imposto = ET.SubElement(det, "imposto")
        icms = ET.SubElement(imposto, "ICMS")
        ET.SubElement(icms, "orig").text = str(produto.get("origem") or "0")
        ET.SubElement(icms, "CSOSN").text = str(produto.get("csosn") or "")
        ET.SubElement(icms, "pICMS").text = str(produto.get("aliquota_icms") or 0)

        pis = ET.SubElement(imposto, "PIS")
        ET.SubElement(pis, "CST").text = str(produto.get("cst_pis") or "")
        ET.SubElement(pis, "pPIS").text = str(produto.get("aliquota_pis") or 0)

        cofins = ET.SubElement(imposto, "COFINS")
        ET.SubElement(cofins, "CST").text = str(produto.get("cst_cofins") or "")
        ET.SubElement(cofins, "pCOFINS").text = str(produto.get("aliquota_cofins") or 0)


def _build_total(parent: ET.Element, valores: dict[str, object]) -> None:
    total = ET.SubElement(parent, "total")
    icms_tot = ET.SubElement(total, "ICMSTot")
    ET.SubElement(icms_tot, "vProd").text = str(valores["total_itens"])
    ET.SubElement(icms_tot, "vNF").text = str(valores["total_nota"])


def gerar_xml_nfe(venda_id: int) -> str:
    """Gera XML simplificado da NF-e e salva em arquivo local em ./nfe_xml/."""
    estrutura = gerar_estrutura_nfe(venda_id)

    root = ET.Element("NFe")
    inf_nfe = ET.SubElement(root, "infNFe")

    _build_ide(inf_nfe)
    _build_emit(inf_nfe, estrutura["emitente"])
    _build_dest(inf_nfe, estrutura["destinatario"])
    _build_det(inf_nfe, estrutura["produtos"])
    _build_total(inf_nfe, estrutura["valores"])

    tree = ET.ElementTree(root)
    output_dir = Path("nfe_xml")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / f"nfe_venda_{int(estrutura['venda']['id'])}.xml"
    tree.write(output_path, encoding="utf-8", xml_declaration=True)
    return str(output_path)


def _assinar_xml_com_pynfe(xml_bytes: bytes, certificado_path: str, senha_certificado: str) -> bytes:
    """Assina o XML com certificado A1 usando bibliotecas do ecossistema PyNFe/pytrustnfe."""
    try:
        from pytrustnfe.certificado import Certificado
    except Exception as exc:  # pragma: no cover - depende de ambiente externo
        raise RuntimeError("Biblioteca de certificado não disponível. Instale dependências do PyNFe.") from exc

    cert = Certificado(pfx_file=Path(certificado_path).read_bytes(), password=senha_certificado)

    try:
        from pytrustnfe.xml.signer import Assinatura

        assinador = Assinatura(cert)
        signed = assinador.assina_xml(xml_bytes)
        if isinstance(signed, str):
            return signed.encode("utf-8")
        return signed
    except Exception:
        pass

    raise RuntimeError(
        "Falha ao assinar XML com estratégia atual do PyNFe/pytrustnfe. "
        "Verifique versão da biblioteca e estratégia de assinatura."
    )


def assinar_xml_nfe(venda_id: int, certificado_path: str, senha_certificado: str) -> str:
    """Assina XML da NF-e com certificado A1 e salva em ./nfe_xml_assinado/."""
    if not certificado_path or not certificado_path.strip():
        raise ValueError("Informe o caminho do certificado A1 (.pfx).")

    if not senha_certificado or not senha_certificado.strip():
        raise ValueError("Informe a senha do certificado A1.")

    cert_path = Path(certificado_path)
    if not cert_path.exists():
        raise ValueError("Arquivo de certificado não encontrado.")

    gerar_estrutura_nfe(venda_id)
    xml_path = Path("nfe_xml") / f"nfe_venda_{int(venda_id)}.xml"
    if not xml_path.exists():
        xml_path = Path(gerar_xml_nfe(venda_id))

    xml_assinado = _assinar_xml_com_pynfe(
        xml_bytes=xml_path.read_bytes(),
        certificado_path=str(cert_path),
        senha_certificado=senha_certificado,
    )

    output_dir = Path("nfe_xml_assinado")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"nfe_venda_{int(venda_id)}_assinado.xml"
    output_path.write_bytes(xml_assinado)
    return str(output_path)


def _normalizar_retorno_autorizacao(retorno: Any) -> bytes:
    if isinstance(retorno, bytes):
        return retorno
    if isinstance(retorno, str):
        return retorno.encode("utf-8")

    if isinstance(retorno, ET.Element):
        return ET.tostring(retorno, encoding="utf-8", xml_declaration=True)

    if isinstance(retorno, dict):
        for key in ("received_xml", "resposta", "retorno", "xml", "sent_xml", "object"):
            if key in retorno and retorno[key] is not None:
                return _normalizar_retorno_autorizacao(retorno[key])

    if hasattr(retorno, "xml"):
        return _normalizar_retorno_autorizacao(getattr(retorno, "xml"))

    return str(retorno).encode("utf-8")


def _transmitir_nfe_homologacao(
    xml_assinado: bytes,
    certificado_path: str,
    senha_certificado: str,
    uf: str,
) -> bytes:
    """Transmite NF-e para homologação usando PyNFe/pytrustnfe e retorna XML bruto."""
    try:
        from pytrustnfe.certificado import Certificado
    except Exception as exc:  # pragma: no cover - depende de ambiente externo
        raise RuntimeError("Biblioteca pytrustnfe não disponível para transmissão.") from exc

    cert = Certificado(pfx_file=Path(certificado_path).read_bytes(), password=senha_certificado)

    try:
        from pytrustnfe.nfe import autorizar_nfe  # type: ignore
    except Exception as exc:  # pragma: no cover - depende de ambiente externo
        raise RuntimeError("Função de autorização não disponível na biblioteca instalada.") from exc

    xml_texto = xml_assinado.decode("utf-8")
    uf_upper = uf.upper()

    tentativa_erros: list[str] = []
    for kwargs in (
        {"certificado": cert, "xml": xml_texto, "estado": uf_upper, "ambiente": 2, "modelo": "55"},
        {"certificado": cert, "nfe": xml_texto, "estado": uf_upper, "ambiente": 2, "modelo": "55"},
        {"certificado": cert, "xml": xml_texto, "uf": uf_upper, "ambiente": 2, "modelo": "55"},
    ):
        try:
            retorno = autorizar_nfe(**kwargs)
            return _normalizar_retorno_autorizacao(retorno)
        except TypeError as exc:
            tentativa_erros.append(str(exc))
            continue
        except Exception as exc:
            raise RuntimeError(f"Falha na transmissão em homologação: {exc}") from exc

    raise RuntimeError(
        "Não foi possível transmitir com as assinaturas conhecidas da biblioteca. "
        f"Detalhes: {' | '.join(tentativa_erros)}"
    )


def _extrair_status_motivo_retorno(retorno_bytes: bytes) -> tuple[str, str]:
    try:
        root = ET.fromstring(retorno_bytes)
    except Exception:
        return ("RETORNO_INVALIDO", "Não foi possível interpretar o XML de retorno.")

    cstat = root.findtext(".//cStat")
    xmotivo = root.findtext(".//xMotivo")

    if not cstat:
        return ("RETORNO_SEM_STATUS", xmotivo or "Retorno sem cStat informado.")

    return (cstat, xmotivo or "Sem motivo informado.")


def _escrever_log_homologacao(
    venda_id: int,
    uf: str,
    certificado_path: str,
    arquivo_json: str,
    arquivo_xml: str,
    arquivo_assinado: str,
    arquivo_retorno: str,
    venda_com_cliente_identificado: bool,
    campos_fiscais_itens: list[str],
    status: str,
    motivo: str,
    erro: str = "",
) -> str:
    output_dir = Path("nfe_logs")
    output_dir.mkdir(parents=True, exist_ok=True)
    arquivo_log = output_dir / f"log_venda_{int(venda_id)}.txt"

    linhas = [
        f"data_hora={datetime.now().isoformat()}",
        f"venda_id={int(venda_id)}",
        f"uf={uf}",
        f"certificado_path={certificado_path}",
        f"venda_com_cliente_identificado={venda_com_cliente_identificado}",
        f"arquivo_json={arquivo_json}",
        f"arquivo_xml={arquivo_xml}",
        f"arquivo_assinado={arquivo_assinado}",
        f"arquivo_retorno={arquivo_retorno}",
        f"status={status}",
        f"motivo={motivo}",
    ]

    if campos_fiscais_itens:
        linhas.append("campos_fiscais_itens=")
        linhas.extend(campos_fiscais_itens)

    if erro:
        linhas.append(f"erro={erro}")

    arquivo_log.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return str(arquivo_log)


def autorizar_nfe_homologacao(
    venda_id: int,
    certificado_path: str,
    senha_certificado: str,
    uf: str,
) -> dict[str, object]:
    """Autoriza NF-e em homologação (sem produção) e salva retorno bruto em ./nfe_retorno/."""
    if not certificado_path or not certificado_path.strip():
        raise ValueError("Informe o caminho do certificado A1 (.pfx).")

    if not senha_certificado or not senha_certificado.strip():
        raise ValueError("Informe a senha do certificado A1.")

    if not uf or not uf.strip():
        raise ValueError("Informe a UF para autorização em homologação.")

    cert_path = Path(certificado_path)
    if not cert_path.exists():
        raise ValueError("Arquivo de certificado não encontrado.")

    estrutura = gerar_estrutura_nfe(venda_id)

    arquivo_json = Path("nfe_json") / f"nfe_venda_{int(venda_id)}.json"
    if not arquivo_json.exists():
        arquivo_json = Path(gerar_json_nfe(venda_id))

    arquivo_xml = Path("nfe_xml") / f"nfe_venda_{int(venda_id)}.xml"
    if not arquivo_xml.exists():
        arquivo_xml = Path(gerar_xml_nfe(venda_id))

    arquivo_assinado = Path("nfe_xml_assinado") / f"nfe_venda_{int(venda_id)}_assinado.xml"
    if not arquivo_assinado.exists():
        arquivo_assinado = Path(assinar_xml_nfe(venda_id, str(cert_path), senha_certificado))

    arquivo_retorno = ""
    status = ""
    motivo = ""
    erro = ""
    sucesso = False

    try:
        retorno_bytes = _transmitir_nfe_homologacao(
            xml_assinado=arquivo_assinado.read_bytes(),
            certificado_path=str(cert_path),
            senha_certificado=senha_certificado,
            uf=uf.strip().upper(),
        )

        output_dir = Path("nfe_retorno")
        output_dir.mkdir(parents=True, exist_ok=True)
        retorno_path = output_dir / f"retorno_venda_{int(venda_id)}.xml"
        retorno_path.write_bytes(retorno_bytes)
        arquivo_retorno = str(retorno_path)

        status, motivo = _extrair_status_motivo_retorno(retorno_bytes)
        sucesso = status in {"100", "150"}
    except Exception as exc:
        status = "ERRO_TRANSMISSAO"
        motivo = str(exc)
        erro = str(exc)

    campos_fiscais_itens = [
        (
            f"item_{idx}:codigo_interno={item.get('codigo_interno')}|ncm={item.get('ncm')}|"
            f"cest={item.get('cest')}|cfop={item.get('cfop')}|origem={item.get('origem')}|"
            f"csosn={item.get('csosn')}|cst_pis={item.get('cst_pis')}|cst_cofins={item.get('cst_cofins')}|"
            f"aliquota_icms={item.get('aliquota_icms')}|aliquota_pis={item.get('aliquota_pis')}|"
            f"aliquota_cofins={item.get('aliquota_cofins')}"
        )
        for idx, item in enumerate(estrutura["produtos"], start=1)
    ]

    arquivo_log = _escrever_log_homologacao(
        venda_id=venda_id,
        uf=uf.strip().upper(),
        certificado_path=str(cert_path),
        arquivo_json=str(arquivo_json),
        arquivo_xml=str(arquivo_xml),
        arquivo_assinado=str(arquivo_assinado),
        arquivo_retorno=arquivo_retorno,
        venda_com_cliente_identificado=not bool(estrutura["destinatario"].get("consumidor_nao_identificado")),
        campos_fiscais_itens=campos_fiscais_itens,
        status=status,
        motivo=motivo,
        erro=erro,
    )

    return {
        "sucesso": sucesso,
        "status": status,
        "motivo": motivo,
        "arquivo_json": str(arquivo_json),
        "arquivo_envio": str(arquivo_xml),
        "arquivo_assinado": str(arquivo_assinado),
        "arquivo_retorno": arquivo_retorno,
        "arquivo_log": arquivo_log,
    }
