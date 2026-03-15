from __future__ import annotations

from app.db.database import get_connection
from app.db.models import Cliente, Produto
from app.services.clientes_service import (
    CONSUMIDOR_NAO_IDENTIFICADO_NOME,
    obter_ou_criar_consumidor_nao_identificado,
)


def listar_clientes_para_selecao() -> list[Cliente]:
    """Lista clientes para preencher o dropdown de seleção."""
    consumidor_id = obter_ou_criar_consumidor_nao_identificado()

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, nome, cpf_cnpj, endereco
            FROM clientes
            ORDER BY CASE WHEN id = ? THEN 0 ELSE 1 END, nome ASC
            """,
            (consumidor_id,),
        ).fetchall()

    return [Cliente(id=row[0], nome=row[1], cpf_cnpj=row[2], endereco=row[3]) for row in rows]


def listar_produtos_para_selecao() -> list[Produto]:
    """Lista produtos para preencher o dropdown de seleção."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, nome, preco, ncm, estoque,
                   codigo_interno, unidade_comercial, cest, cfop,
                   origem, csosn, cst_pis, cst_cofins,
                   aliquota_icms, aliquota_pis, aliquota_cofins
            FROM produtos
            ORDER BY nome ASC
            """
        ).fetchall()

    return [
        Produto(
            id=row[0],
            nome=row[1],
            preco=float(row[2]),
            ncm=row[3],
            estoque=float(row[4]),
            codigo_interno=row[5],
            unidade_comercial=row[6],
            cest=row[7],
            cfop=row[8],
            origem=row[9],
            csosn=row[10],
            cst_pis=row[11],
            cst_cofins=row[12],
            aliquota_icms=float(row[13]),
            aliquota_pis=float(row[14]),
            aliquota_cofins=float(row[15]),
        )
        for row in rows
    ]


def calcular_total_venda(itens: list[dict[str, float | int]]) -> float:
    """Calcula o total de uma venda com base nos itens informados."""
    return float(sum(float(item["quantidade"]) * float(item["preco"]) for item in itens))


def salvar_venda(cliente_id: int | None, itens: list[dict[str, float | int]]) -> int:
    """Salva uma venda e seus itens. Retorna o ID da venda."""
    if not itens:
        raise ValueError("A venda precisa ter pelo menos um item.")

    cliente_id_real = int(cliente_id) if cliente_id else obter_ou_criar_consumidor_nao_identificado()
    total = calcular_total_venda(itens)

    with get_connection() as conn:
        cliente_existe = conn.execute(
            "SELECT 1 FROM clientes WHERE id = ?",
            (cliente_id_real,),
        ).fetchone()
        if cliente_existe is None:
            raise ValueError("Cliente informado não existe.")

        cursor = conn.execute(
            """
            INSERT INTO vendas (cliente_id, total)
            VALUES (?, ?)
            """,
            (cliente_id_real, total),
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
