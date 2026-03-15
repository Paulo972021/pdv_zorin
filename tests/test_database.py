from __future__ import annotations

from app.db.database import DB_PATH, get_connection, initialize_database
from app.services.health_service import check_database_health

EXPECTED_TABLES = {"produtos", "clientes", "vendas", "itens_venda"}


def test_initialize_database_creates_local_file() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    initialize_database()

    assert DB_PATH.exists()


def test_initialize_database_creates_expected_tables() -> None:
    initialize_database()

    with get_connection() as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()

    table_names = {row[0] for row in rows}
    assert EXPECTED_TABLES.issubset(table_names)


def test_check_database_health() -> None:
    initialize_database()
    assert check_database_health() is True
