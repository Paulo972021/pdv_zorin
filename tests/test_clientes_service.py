from __future__ import annotations

from app.db.database import get_connection, initialize_database
from app.services.clientes_service import (
    CONSUMIDOR_NAO_IDENTIFICADO_NOME,
    cadastrar_cliente,
    editar_cliente,
    excluir_cliente,
    listar_clientes,
    normalizar_cpf_cnpj,
)


def setup_function() -> None:
    initialize_database()
    with get_connection() as conn:
        conn.execute("DELETE FROM vendas")
        conn.execute("DELETE FROM clientes")
        conn.commit()


def test_cadastro_de_cliente_sem_cpf_cnpj() -> None:
    cliente_id = cadastrar_cliente("Maria Silva", None, "Rua A, 100")
    clientes = listar_clientes()

    assert cliente_id > 0
    maria = next(c for c in clientes if c.id == cliente_id)
    assert maria.cpf_cnpj is None


def test_normalizacao_cpf_cnpj() -> None:
    assert normalizar_cpf_cnpj("12345678901") == "123.456.789-01"
    assert normalizar_cpf_cnpj("12345678000199") == "12.345.678/0001-99"


def test_listagem_de_clientes_com_consumidor_nao_identificado() -> None:
    cadastrar_cliente("Maria Silva", "12345678901", "Rua A, 100")

    clientes = listar_clientes()

    assert len(clientes) >= 2
    assert clientes[0].nome == CONSUMIDOR_NAO_IDENTIFICADO_NOME


def test_edicao_de_cliente() -> None:
    cliente_id = cadastrar_cliente("João", "99999999999", "Rua B")

    atualizado = editar_cliente(cliente_id, "João Souza", "11111111111", "Rua C")
    clientes = listar_clientes()

    assert atualizado is True
    joao = next(c for c in clientes if c.id == cliente_id)
    assert joao.nome == "João Souza"
    assert joao.cpf_cnpj == "111.111.111-11"
    assert joao.endereco == "Rua C"


def test_exclusao_de_cliente_comum() -> None:
    cliente_id = cadastrar_cliente("Empresa XPTO", "00111222000199", "Av. Central")

    removido = excluir_cliente(cliente_id)
    clientes = listar_clientes()

    assert removido is True
    assert all(c.id != cliente_id for c in clientes)
