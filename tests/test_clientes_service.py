from __future__ import annotations

from app.db.database import get_connection, initialize_database
from app.services.clientes_service import (
    cadastrar_cliente,
    editar_cliente,
    excluir_cliente,
    listar_clientes,
)


def setup_function() -> None:
    initialize_database()
    with get_connection() as conn:
        conn.execute("DELETE FROM vendas")
        conn.execute("DELETE FROM clientes")
        conn.commit()


def test_cadastro_de_cliente() -> None:
    cliente_id = cadastrar_cliente("Maria Silva", "12345678901", "Rua A, 100")

    assert cliente_id > 0


def test_listagem_de_clientes() -> None:
    cadastrar_cliente("Maria Silva", "12345678901", "Rua A, 100")

    clientes = listar_clientes()

    assert len(clientes) == 1
    assert clientes[0].nome == "Maria Silva"
    assert clientes[0].cpf_cnpj == "12345678901"
    assert clientes[0].endereco == "Rua A, 100"


def test_edicao_de_cliente() -> None:
    cliente_id = cadastrar_cliente("João", "99999999999", "Rua B")

    atualizado = editar_cliente(cliente_id, "João Souza", "11111111111", "Rua C")
    clientes = listar_clientes()

    assert atualizado is True
    assert clientes[0].nome == "João Souza"
    assert clientes[0].cpf_cnpj == "11111111111"
    assert clientes[0].endereco == "Rua C"


def test_exclusao_de_cliente() -> None:
    cliente_id = cadastrar_cliente("Empresa XPTO", "00111222000199", "Av. Central")

    removido = excluir_cliente(cliente_id)
    clientes = listar_clientes()

    assert removido is True
    assert clientes == []
