from __future__ import annotations

from app.db.database import get_connection
from app.db.models import Produto


def cadastrar_produto(
    nome: str,
    preco: float,
    ncm: str | None,
    estoque: float,
    codigo_interno: str | None = None,
    unidade_comercial: str | None = None,
    cest: str | None = None,
    cfop: str | None = None,
    origem: str | None = None,
    csosn: str | None = None,
    cst_pis: str | None = None,
    cst_cofins: str | None = None,
    aliquota_icms: float = 0,
    aliquota_pis: float = 0,
    aliquota_cofins: float = 0,
) -> int:
    """Cadastra um produto e retorna o ID criado."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO produtos (
                nome, preco, ncm, estoque, codigo_interno, unidade_comercial,
                cest, cfop, origem, csosn, cst_pis, cst_cofins,
                aliquota_icms, aliquota_pis, aliquota_cofins
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nome.strip(),
                float(preco),
                (ncm or "").strip() or None,
                float(estoque),
                (codigo_interno or "").strip() or None,
                (unidade_comercial or "").strip() or None,
                (cest or "").strip() or None,
                (cfop or "").strip() or None,
                (origem or "").strip() or None,
                (csosn or "").strip() or None,
                (cst_pis or "").strip() or None,
                (cst_cofins or "").strip() or None,
                float(aliquota_icms),
                float(aliquota_pis),
                float(aliquota_cofins),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def listar_produtos() -> list[Produto]:
    """Lista todos os produtos cadastrados."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, nome, preco, ncm, estoque,
                   codigo_interno, unidade_comercial, cest, cfop,
                   origem, csosn, cst_pis, cst_cofins,
                   aliquota_icms, aliquota_pis, aliquota_cofins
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


def editar_produto(
    produto_id: int,
    nome: str,
    preco: float,
    ncm: str | None,
    estoque: float,
    codigo_interno: str | None = None,
    unidade_comercial: str | None = None,
    cest: str | None = None,
    cfop: str | None = None,
    origem: str | None = None,
    csosn: str | None = None,
    cst_pis: str | None = None,
    cst_cofins: str | None = None,
    aliquota_icms: float = 0,
    aliquota_pis: float = 0,
    aliquota_cofins: float = 0,
) -> bool:
    """Edita um produto existente. Retorna True se atualizou alguma linha."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE produtos
            SET nome = ?, preco = ?, ncm = ?, estoque = ?,
                codigo_interno = ?, unidade_comercial = ?, cest = ?, cfop = ?,
                origem = ?, csosn = ?, cst_pis = ?, cst_cofins = ?,
                aliquota_icms = ?, aliquota_pis = ?, aliquota_cofins = ?
            WHERE id = ?
            """,
            (
                nome.strip(),
                float(preco),
                (ncm or "").strip() or None,
                float(estoque),
                (codigo_interno or "").strip() or None,
                (unidade_comercial or "").strip() or None,
                (cest or "").strip() or None,
                (cfop or "").strip() or None,
                (origem or "").strip() or None,
                (csosn or "").strip() or None,
                (cst_pis or "").strip() or None,
                (cst_cofins or "").strip() or None,
                float(aliquota_icms),
                float(aliquota_pis),
                float(aliquota_cofins),
                int(produto_id),
            ),
        )
        conn.commit()
        return cursor.rowcount > 0


def excluir_produto(produto_id: int) -> bool:
    """Exclui um produto por ID. Retorna True se removeu alguma linha."""
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM produtos WHERE id = ?", (int(produto_id),))
        conn.commit()
        return cursor.rowcount > 0
