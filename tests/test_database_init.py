from __future__ import annotations

from app.db.database import DB_PATH, get_connection, initialize_database

EXPECTED_TABLES = {"produtos", "clientes", "vendas", "itens_venda"}


def test_database_and_tables_are_created() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    initialize_database()

    assert DB_PATH.exists()

    with get_connection() as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()

    existing_tables = {row[0] for row in rows}
    assert EXPECTED_TABLES.issubset(existing_tables)
