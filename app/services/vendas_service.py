from __future__ import annotations

from app.db.database import get_connection
from app.db.models import Cliente, Produto


def listar_clientes_para_selecao() -> list[Cliente]:
    """Lista clientes para preencher o dropdown de seleção."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, nome, cpf_cnpj, endereco
            FROM clientes
            ORDER BY nome ASC
            """
        ).fetchall()

    return [Cliente(id=row[0], nome=row[1], cpf_cnpj=row[2], endereco=row[3]) for row in rows]


def listar_produtos_para_selecao() -> list[Produto]:
    """Lista produtos para preencher o dropdown de seleção."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, nome, preco, ncm, estoque
            FROM produtos
            ORDER BY nome ASC
            """
        ).fetchall()

    return [
        Produto(id=row[0], nome=row[1], preco=float(row[2]), ncm=row[3], estoque=float(row[4]))
        for row in rows
    ]


def calcular_total_venda(itens: list[dict[str, float | int]]) -> float:
    """Calcula o total de uma venda com base nos itens informados."""
    return float(sum(float(item["quantidade"]) * float(item["preco"]) for item in itens))


def salvar_venda(cliente_id: int, itens: list[dict[str, float | int]]) -> int:
    """Salva uma venda e seus itens. Retorna o ID da venda."""
    if not cliente_id or int(cliente_id) <= 0:
        raise ValueError("A venda precisa de um cliente válido.")

    if not itens:
        raise ValueError("A venda precisa ter pelo menos um item.")

    total = calcular_total_venda(itens)

    with get_connection() as conn:
        cliente_existe = conn.execute(
            "SELECT 1 FROM clientes WHERE id = ?",
            (int(cliente_id),),
        ).fetchone()
        if cliente_existe is None:
            raise ValueError("Cliente informado não existe.")

        cursor = conn.execute(
            """
            INSERT INTO vendas (cliente_id, total)
            VALUES (?, ?)
            """,
            (int(cliente_id), total),
        )
        venda_id = int(cursor.lastrowid)

        for item in itens:
            conn.execute(
                """
                INSERT INTO itens_venda (venda_id, produto_id, quantidade, preco)
                VALUES (?, ?, ?, ?)
                """,
                (
                    venda_id,
                    int(item["produto_id"]),
                    float(item["quantidade"]),
                    float(item["preco"]),
                ),
            )

        conn.commit()

    return venda_id
