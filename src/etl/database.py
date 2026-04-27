from __future__ import annotations

import sqlite3
from pathlib import Path


def get_connection(database_path: Path) -> sqlite3.Connection:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def bootstrap_database(connection: sqlite3.Connection, schema_sql_path: Path) -> None:
    with schema_sql_path.open("r", encoding="utf-8") as handle:
        script = handle.read()
    connection.executescript(script)
    connection.commit()
