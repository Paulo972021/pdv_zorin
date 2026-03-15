from __future__ import annotations

from app.db.database import get_connection
from app.db.models import Produto


def cadastrar_produto(nome: str, preco: float, ncm: str | None, estoque: float) -> int:
    """Cadastra um produto e retorna o ID criado."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO produtos (nome, preco, ncm, estoque)
            VALUES (?, ?, ?, ?)
            """,
            (nome.strip(), float(preco), (ncm or "").strip() or None, float(estoque)),
        )
        conn.commit()
        return int(cursor.lastrowid)


def listar_produtos() -> list[Produto]:
    """Lista todos os produtos cadastrados."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, nome, preco, ncm, estoque
            FROM produtos
            ORDER BY id DESC
            """
        ).fetchall()

    return [
        Produto(
            id=row[0],
            nome=row[1],
            preco=float(row[2]),
            ncm=row[3],
            estoque=float(row[4]),
        )
        for row in rows
    ]


def editar_produto(produto_id: int, nome: str, preco: float, ncm: str | None, estoque: float) -> bool:
    """Edita um produto existente. Retorna True se atualizou alguma linha."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE produtos
            SET nome = ?, preco = ?, ncm = ?, estoque = ?
            WHERE id = ?
            """,
            (nome.strip(), float(preco), (ncm or "").strip() or None, float(estoque), int(produto_id)),
        )
        conn.commit()
        return cursor.rowcount > 0


def excluir_produto(produto_id: int) -> bool:
    """Exclui um produto por ID. Retorna True se removeu alguma linha."""
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM produtos WHERE id = ?", (int(produto_id),))
        conn.commit()
        return cursor.rowcount > 0
