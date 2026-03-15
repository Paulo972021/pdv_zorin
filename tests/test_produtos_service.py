from __future__ import annotations

from app.db.database import get_connection, initialize_database
from app.services.produtos_service import (
    cadastrar_produto,
    editar_produto,
    excluir_produto,
    listar_produtos,
)


def setup_function() -> None:
    initialize_database()
    with get_connection() as conn:
        conn.execute("DELETE FROM itens_venda")
        conn.execute("DELETE FROM produtos")
        conn.commit()


def test_cadastrar_produto_com_campos_fiscais() -> None:
    produto_id = cadastrar_produto(
        nome="Teclado",
        preco=120.5,
        ncm="8471.60.52",
        estoque=10,
        codigo_interno="SKU001",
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

    produtos = listar_produtos()

    assert produto_id > 0
    assert len(produtos) == 1
    p = produtos[0]
    assert p.codigo_interno == "SKU001"
    assert p.unidade_comercial == "UN"
    assert p.cfop == "5102"
    assert p.aliquota_icms == 18


def test_editar_produto_campos_fiscais() -> None:
    produto_id = cadastrar_produto("Mouse", 50, "8471.60.53", 5)

    atualizado = editar_produto(
        produto_id,
        nome="Mouse Gamer",
        preco=99.9,
        ncm="8471.60.53",
        estoque=7,
        codigo_interno="SKU002",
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
    produtos = listar_produtos()

    assert atualizado is True
    assert produtos[0].nome == "Mouse Gamer"
    assert produtos[0].codigo_interno == "SKU002"
    assert produtos[0].aliquota_cofins == 3.0


def test_excluir_produto() -> None:
    produto_id = cadastrar_produto("Monitor", 800, "8528.52.20", 3)

    removido = excluir_produto(produto_id)
    produtos = listar_produtos()

    assert removido is True
    assert produtos == []
