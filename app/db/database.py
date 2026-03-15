from __future__ import annotations

import sqlite3
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[2]
DB_PATH = APP_DIR / "data" / "pdv.db"

SCHEMA_SQL = (
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        preco REAL NOT NULL DEFAULT 0,
        ncm TEXT,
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


def initialize_database() -> None:
    """Cria automaticamente o banco local e as tabelas base na inicialização."""
    with get_connection() as conn:
        cursor = conn.cursor()
        for ddl in SCHEMA_SQL:
            cursor.execute(ddl)
        conn.commit()
