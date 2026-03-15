from __future__ import annotations

import sqlite3
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[2]
DB_PATH = APP_DIR / "data" / "pdv.db"

PRODUTOS_FISCAL_COLUMNS: dict[str, str] = {
    "codigo_interno": "TEXT",
    "unidade_comercial": "TEXT",
    "cest": "TEXT",
    "cfop": "TEXT",
    "origem": "TEXT",
    "csosn": "TEXT",
    "cst_pis": "TEXT",
    "cst_cofins": "TEXT",
    "aliquota_icms": "REAL NOT NULL DEFAULT 0",
    "aliquota_pis": "REAL NOT NULL DEFAULT 0",
    "aliquota_cofins": "REAL NOT NULL DEFAULT 0",
}

=======
SCHEMA_SQL = (
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        preco REAL NOT NULL DEFAULT 0,
        ncm TEXT,
        estoque REAL NOT NULL DEFAULT 0,
        codigo_interno TEXT,
        unidade_comercial TEXT,
        cest TEXT,
        cfop TEXT,
        origem TEXT,
        csosn TEXT,
        cst_pis TEXT,
        cst_cofins TEXT,
        aliquota_icms REAL NOT NULL DEFAULT 0,
        aliquota_pis REAL NOT NULL DEFAULT 0,
        aliquota_cofins REAL NOT NULL DEFAULT 0
=======
        estoque REAL NOT NULL DEFAULT 0
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        cpf_cnpj TEXT,
        endereco TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS vendas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        data TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        total REAL NOT NULL DEFAULT 0,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS itens_venda (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        venda_id INTEGER NOT NULL,
        produto_id INTEGER NOT NULL,
        quantidade REAL NOT NULL,
        preco REAL NOT NULL,
        FOREIGN KEY(venda_id) REFERENCES vendas(id),
        FOREIGN KEY(produto_id) REFERENCES produtos(id)
    )
    """,
)


def get_connection() -> sqlite3.Connection:
    """Retorna conexão SQLite local com chaves estrangeiras habilitadas."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _table_columns(conn: sqlite3.Connection, table_name: str) -> set[str]:
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return {str(row[1]) for row in rows}


def _ensure_produtos_columns(conn: sqlite3.Connection) -> None:
    existing = _table_columns(conn, "produtos")
    for column_name, ddl_type in PRODUTOS_FISCAL_COLUMNS.items():
        if column_name not in existing:
            conn.execute(f"ALTER TABLE produtos ADD COLUMN {column_name} {ddl_type}")


def initialize_database() -> None:
    """Cria automaticamente o banco local, garante schema e dados base na inicialização."""
=======
def initialize_database() -> None:
    """Cria automaticamente o banco local e as tabelas base na inicialização."""
    with get_connection() as conn:
        cursor = conn.cursor()
        for ddl in SCHEMA_SQL:
            cursor.execute(ddl)

        _ensure_produtos_columns(conn)
=======
        conn.commit()
