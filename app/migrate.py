"""Мягкая миграция схемы spectra: добавляет поля связи с каталогом.

`create_all` не меняет существующие таблицы, поэтому при старте проверяем
колонки и добавляем недостающие. Работает и для SQLite, и для PostgreSQL.
"""
from __future__ import annotations

import logging

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

log = logging.getLogger("uvicorn.error")

COLUMNS = {
    "raw_run_id": "VARCHAR(40) DEFAULT ''",
    "raw_fid_sha256": "VARCHAR(64) DEFAULT ''",
    "raw_sample_id": "VARCHAR(40) DEFAULT ''",
    "raw_node": "VARCHAR(100) DEFAULT 'home-pc'",
    "raw_path": "VARCHAR(1000) DEFAULT ''",
}

INDEXES = {
    "ix_spectra_raw_run_id": "raw_run_id",
    "ix_spectra_raw_fid_sha256": "raw_fid_sha256",
}


def ensure_schema(engine: Engine) -> list[str]:
    insp = inspect(engine)
    if "spectra" not in insp.get_table_names():
        return []
    have = {c["name"] for c in insp.get_columns("spectra")}
    added: list[str] = []
    with engine.begin() as conn:
        for name, ddl in COLUMNS.items():
            if name in have:
                continue
            conn.execute(text(f"ALTER TABLE spectra ADD COLUMN {name} {ddl}"))
            added.append(name)
        for index, column in INDEXES.items():
            conn.execute(text(
                f"CREATE INDEX IF NOT EXISTS {index} ON spectra({column})"))
    if added:
        log.info("Схема spectra: добавлены колонки %s", ", ".join(added))
    return added
