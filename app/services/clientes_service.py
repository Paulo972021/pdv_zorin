from __future__ import annotations

from app.db.database import get_connection
from app.db.models import Cliente


def cadastrar_cliente(nome: str, cpf_cnpj: str | None, endereco: str | None) -> int:
    """Cadastra um cliente e retorna o ID criado."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO clientes (nome, cpf_cnpj, endereco)
            VALUES (?, ?, ?)
            """,
            (nome.strip(), (cpf_cnpj or "").strip() or None, (endereco or "").strip() or None),
        )
        conn.commit()
        return int(cursor.lastrowid)


def listar_clientes() -> list[Cliente]:
    """Lista todos os clientes cadastrados."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, nome, cpf_cnpj, endereco
            FROM clientes
            ORDER BY id DESC
            """
        ).fetchall()

    return [
        Cliente(id=row[0], nome=row[1], cpf_cnpj=row[2], endereco=row[3])
        for row in rows
    ]


def editar_cliente(cliente_id: int, nome: str, cpf_cnpj: str | None, endereco: str | None) -> bool:
    """Edita um cliente existente. Retorna True se atualizou alguma linha."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE clientes
            SET nome = ?, cpf_cnpj = ?, endereco = ?
            WHERE id = ?
            """,
            (nome.strip(), (cpf_cnpj or "").strip() or None, (endereco or "").strip() or None, int(cliente_id)),
        )
        conn.commit()
        return cursor.rowcount > 0


def excluir_cliente(cliente_id: int) -> bool:
    """Exclui um cliente por ID. Retorna True se removeu alguma linha."""
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM clientes WHERE id = ?", (int(cliente_id),))
        conn.commit()
        return cursor.rowcount > 0
