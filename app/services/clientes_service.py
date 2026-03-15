from __future__ import annotations

from app.db.database import get_connection
from app.db.models import Cliente

CONSUMIDOR_NAO_IDENTIFICADO_NOME = "Consumidor não identificado"


def normalizar_cpf_cnpj(valor: str | None) -> str | None:
    if not valor:
        return None

    digits = "".join(ch for ch in valor if ch.isdigit())
    if not digits:
        return None

    if len(digits) <= 11:
        cpf = digits.zfill(11)[:11]
        return f"{cpf[0:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:11]}"

    cnpj = digits.zfill(14)[:14]
    return f"{cnpj[0:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:14]}"


def obter_ou_criar_consumidor_nao_identificado() -> int:
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM clientes WHERE nome = ? ORDER BY id LIMIT 1",
            (CONSUMIDOR_NAO_IDENTIFICADO_NOME,),
        ).fetchone()
        if existing is not None:
            return int(existing[0])

        cursor = conn.execute(
            "INSERT INTO clientes (nome, cpf_cnpj, endereco) VALUES (?, NULL, NULL)",
            (CONSUMIDOR_NAO_IDENTIFICADO_NOME,),
        )
        conn.commit()
        return int(cursor.lastrowid)

=======

def cadastrar_cliente(nome: str, cpf_cnpj: str | None, endereco: str | None) -> int:
    """Cadastra um cliente e retorna o ID criado."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO clientes (nome, cpf_cnpj, endereco)
            VALUES (?, ?, ?)
            """,
            (
                nome.strip(),
                normalizar_cpf_cnpj(cpf_cnpj),
                (endereco or "").strip() or None,
            ),
=======
            (nome.strip(), (cpf_cnpj or "").strip() or None, (endereco or "").strip() or None),
        )
        conn.commit()
        return int(cursor.lastrowid)


def listar_clientes() -> list[Cliente]:
    """Lista todos os clientes cadastrados."""
    obter_ou_criar_consumidor_nao_identificado()

=======
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, nome, cpf_cnpj, endereco
            FROM clientes
            ORDER BY CASE WHEN nome = ? THEN 0 ELSE 1 END, id DESC
            """,
            (CONSUMIDOR_NAO_IDENTIFICADO_NOME,),
        ).fetchall()

    return [Cliente(id=row[0], nome=row[1], cpf_cnpj=row[2], endereco=row[3]) for row in rows]
=======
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
            (
                nome.strip(),
                normalizar_cpf_cnpj(cpf_cnpj),
                (endereco or "").strip() or None,
                int(cliente_id),
            ),
=======
            (nome.strip(), (cpf_cnpj or "").strip() or None, (endereco or "").strip() or None, int(cliente_id)),
        )
        conn.commit()
        return cursor.rowcount > 0


def excluir_cliente(cliente_id: int) -> bool:
    """Exclui um cliente por ID. Retorna True se removeu alguma linha."""
    consumidor_id = obter_ou_criar_consumidor_nao_identificado()
    if int(cliente_id) == consumidor_id:
        return False

=======
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM clientes WHERE id = ?", (int(cliente_id),))
        conn.commit()
        return cursor.rowcount > 0
