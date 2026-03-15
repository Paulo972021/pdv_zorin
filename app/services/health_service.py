from __future__ import annotations

from app.db.database import get_connection


def check_database_health() -> bool:
    """Executa uma verificação simples no banco local."""
    with get_connection() as conn:
        conn.execute("SELECT 1")
    return True
