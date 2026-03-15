from __future__ import annotations

import pytest

from app.db.database import get_connection, initialize_database
from app.services.clientes_service import CONSUMIDOR_NAO_IDENTIFICADO_NOME, cadastrar_cliente
from app.services.produtos_service import cadastrar_produto
from app.services.vendas_service import (
    calcular_total_venda,
    listar_clientes_para_selecao,
    listar_produtos_para_selecao,
    salvar_venda,
)


def setup_function() -> None:
    initialize_database()
    with get_connection() as conn:
        conn.execute("DELETE FROM itens_venda")
        conn.execute("DELETE FROM vendas")
        conn.execute("DELETE FROM produtos")
        conn.execute("DELETE FROM clientes")
        conn.commit()


def test_listagens_para_selecao_com_consumidor_padrao() -> None:
    cliente_id = cadastrar_cliente("Ana", "11111111111", "Rua 1")
    produto_id = cadastrar_produto("Cabo HDMI", 25.0, "8544.42.00", 20)

    clientes = listar_clientes_para_selecao()
    produtos = listar_produtos_para_selecao()

    assert clientes[0].nome == CONSUMIDOR_NAO_IDENTIFICADO_NOME
    assert any(c.id == cliente_id for c in clientes)
    assert produtos[0].id == produto_id
    assert produtos[0].nome == "Cabo HDMI"


def test_recarregamento_listas_reflete_novos_registros() -> None:
    clientes_antes = listar_clientes_para_selecao()
    produtos_antes = listar_produtos_para_selecao()

    cadastrar_cliente("Bruna", None, None)
    cadastrar_produto("Carregador", 80.0, "8504.40.90", 7)

    clientes_depois = listar_clientes_para_selecao()
    produtos_depois = listar_produtos_para_selecao()

    assert len(clientes_depois) == len(clientes_antes) + 1
    assert len(produtos_depois) == len(produtos_antes) + 1


def test_calcular_total_venda() -> None:
    itens = [
        {"produto_id": 1, "quantidade": 2, "preco": 10.0},
        {"produto_id": 2, "quantidade": 1.5, "preco": 20.0},
    ]

    assert calcular_total_venda(itens) == 50.0


def test_criacao_e_persistencia_de_venda_com_itens() -> None:
    cliente_id = cadastrar_cliente("Carlos", "22222222222", "Rua 2")
    prod1 = cadastrar_produto("Teclado", 100.0, "8471.60.52", 10)
    prod2 = cadastrar_produto("Mouse", 50.0, "8471.60.53", 15)

    venda_id = salvar_venda(
        cliente_id,
        [
            {"produto_id": prod1, "quantidade": 2, "preco": 100.0},
            {"produto_id": prod2, "quantidade": 1, "preco": 50.0},
        ],
    )

    with get_connection() as conn:
        venda = conn.execute("SELECT id, cliente_id, total FROM vendas WHERE id = ?", (venda_id,)).fetchone()
        itens = conn.execute(
            "SELECT venda_id, produto_id, quantidade, preco FROM itens_venda WHERE venda_id = ? ORDER BY id",
            (venda_id,),
        ).fetchall()

    assert venda is not None
    assert venda[1] == cliente_id
    assert venda[2] == 250.0
    assert len(itens) == 2


def test_salvar_venda_sem_cliente_identificado() -> None:
    prod = cadastrar_produto("Produto Livre", 30.0, "0000.00.00", 5)
    venda_id = salvar_venda(None, [{"produto_id": prod, "quantidade": 2, "preco": 30.0}])

    with get_connection() as conn:
        venda = conn.execute(
            """
            SELECT v.id, c.nome
            FROM vendas v
            JOIN clientes c ON c.id = v.cliente_id
            WHERE v.id = ?
            """,
            (venda_id,),
        ).fetchone()

    assert venda is not None
    assert venda[1] == CONSUMIDOR_NAO_IDENTIFICADO_NOME


def test_salvar_venda_sem_itens_gera_erro() -> None:
    with pytest.raises(ValueError, match="pelo menos um item"):
        salvar_venda(None, [])
