from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterator


def read_batches(csv_path: Path, batch_size: int, field_mapping: dict[str, str]) -> Iterator[list[dict[str, str]]]:
    batch: list[dict[str, str]] = []

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row_number, row in enumerate(reader, start=2):
            normalized: dict[str, str] = {"source_row_number": str(row_number)}
            for canonical_name, source_name in field_mapping.items():
                normalized[canonical_name] = (row.get(source_name) or "").strip()

            batch.append(normalized)
            if len(batch) >= batch_size:
                yield batch
                batch = []

    if batch:
        yield batch
