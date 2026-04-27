from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "settings.json"
DEFAULT_MAPPING_PATH = PROJECT_ROOT / "config" / "field_mapping.json"


@dataclass(frozen=True)
class Settings:
    environment: str
    source_csv_path: Path
    database_path: Path
    schema_sql_path: Path
    batch_size: int
    load_mode: str
    reject_limit: int
    log_path: Path
    field_mapping_path: Path


def _resolve_path(value: str | None, fallback: Path) -> Path:
    raw = Path(value) if value else fallback
    if raw.is_absolute():
        return raw
    return PROJECT_ROOT / raw


def load_settings(config_path: str | None = None) -> Settings:
    config_file = _resolve_path(config_path, DEFAULT_CONFIG_PATH)
    with config_file.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    return Settings(
        environment=payload.get("environment", "dev"),
        source_csv_path=_resolve_path(payload.get("source_csv_path"), PROJECT_ROOT / "data" / "sample_ems_records.csv"),
        database_path=_resolve_path(payload.get("database_path"), PROJECT_ROOT / "data" / "ems_warehouse.db"),
        schema_sql_path=_resolve_path(payload.get("schema_sql_path"), PROJECT_ROOT / "sql" / "sqlite_bootstrap.sql"),
        batch_size=int(payload.get("batch_size", 5000)),
        load_mode=payload.get("load_mode", "full").lower(),
        reject_limit=int(payload.get("reject_limit", 1000)),
        log_path=_resolve_path(payload.get("log_path"), PROJECT_ROOT / "logs" / "etl_run.log"),
        field_mapping_path=_resolve_path(payload.get("field_mapping_path"), DEFAULT_MAPPING_PATH),
    )


def load_field_mapping(mapping_path: Path) -> dict[str, str]:
    with mapping_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)
