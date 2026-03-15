from __future__ import annotations

from app.db.database import get_connection, initialize_database
from app.services.clientes_service import cadastrar_cliente
from app.services.produtos_service import cadastrar_produto, listar_produtos
from app.services.vendas_service import calcular_total_venda, salvar_venda


def setup_function() -> None:
    initialize_database()
    with get_connection() as conn:
        conn.execute("DELETE FROM itens_venda")
        conn.execute("DELETE FROM vendas")
        conn.execute("DELETE FROM produtos")
        conn.execute("DELETE FROM clientes")
        conn.commit()


def test_cadastro_de_produtos() -> None:
    produto_id = cadastrar_produto("Notebook", 3500.0, "8471.30.12", 4)

    produtos = listar_produtos()

    assert produto_id > 0
    assert len(produtos) == 1
    assert produtos[0].nome == "Notebook"
    assert produtos[0].preco == 3500.0


def test_cadastro_de_clientes() -> None:
    cliente_id = cadastrar_cliente("Empresa ABC", "12345678000199", "Rua das Flores, 10")

    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, nome, cpf_cnpj, endereco FROM clientes WHERE id = ?", (cliente_id,)
        ).fetchone()

    assert row is not None
    assert row[1] == "Empresa ABC"
    assert row[2] == "12.345.678/0001-99"
    assert row[3] == "Rua das Flores, 10"


def test_criacao_de_vendas() -> None:
    cliente_id = cadastrar_cliente("Cliente Venda", "99999999999", "Av. Principal")
    produto_id = cadastrar_produto("Impressora", 900.0, "8443.32.99", 2)

    venda_id = salvar_venda(
        cliente_id,
        [{"produto_id": produto_id, "quantidade": 2, "preco": 900.0}],
    )

    with get_connection() as conn:
        venda = conn.execute(
            "SELECT id, cliente_id, total FROM vendas WHERE id = ?", (venda_id,)
        ).fetchone()
        itens = conn.execute(
            "SELECT venda_id, produto_id, quantidade, preco FROM itens_venda WHERE venda_id = ?", (venda_id,)
        ).fetchall()

    assert venda is not None
    assert venda[1] == cliente_id
    assert venda[2] == 1800.0
    assert len(itens) == 1
    assert itens[0][1] == produto_id


def test_calculo_total_da_venda() -> None:
    itens = [
        {"produto_id": 1, "quantidade": 3, "preco": 100.0},
        {"produto_id": 2, "quantidade": 2, "preco": 45.5},
    ]

    total = calcular_total_venda(itens)

    assert total == 391.0
