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


def test_cadastrar_e_listar_produtos() -> None:
    produto_id = cadastrar_produto("Teclado", 120.5, "8471.60.52", 10)

    produtos = listar_produtos()

    assert produto_id > 0
    assert len(produtos) == 1
    assert produtos[0].nome == "Teclado"
    assert produtos[0].preco == 120.5
    assert produtos[0].ncm == "8471.60.52"
    assert produtos[0].estoque == 10


def test_editar_produto() -> None:
    produto_id = cadastrar_produto("Mouse", 50, "8471.60.53", 5)

    atualizado = editar_produto(produto_id, "Mouse Gamer", 99.9, "8471.60.53", 7)
    produtos = listar_produtos()

    assert atualizado is True
    assert produtos[0].nome == "Mouse Gamer"
    assert produtos[0].preco == 99.9
    assert produtos[0].estoque == 7


def test_excluir_produto() -> None:
    produto_id = cadastrar_produto("Monitor", 800, "8528.52.20", 3)

    removido = excluir_produto(produto_id)
    produtos = listar_produtos()

    assert removido is True
    assert produtos == []
