"""Persistent calculation history backed by a JSON file.

JSON was chosen over SQLite or a new external dependency because the sandbox
history is small, human-readable and only needs append/read/clear operations.
Only the Python standard library is required.
"""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_OPERATION_KEY = "calculations"


@dataclass(frozen=True, slots=True)
class CalculationRecord:
    """A single calculation stored in the history."""

    operation: str
    operands: tuple[float, ...]
    result: float
    timestamp: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "operation": self.operation,
            "operands": list(self.operands),
            "result": self.result,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CalculationRecord:
        return cls(
            operation=str(data["operation"]),
            operands=tuple(data.get("operands", ())),
            result=float(data["result"]),
            timestamp=str(data.get("timestamp", "")),
        )


class CalculationHistory:
    """Append-only calculation history persisted to a JSON file."""

    def __init__(self, path: str | os.PathLike[str]) -> None:
        self.path = Path(path)

    def all(self) -> list[CalculationRecord]:
        """Return every stored record, oldest first."""
        return self._read()

    def add(
        self,
        operation: str,
        operands: tuple[float, ...],
        result: float,
    ) -> CalculationRecord:
        """Append a calculation and persist it immediately."""
        record = CalculationRecord(
            operation=operation,
            operands=tuple(operands),
            result=result,
            timestamp=datetime.now(UTC).isoformat(),
        )
        records = self._read()
        records.append(record)
        self._write(records)
        return record

    def clear(self) -> None:
        """Remove every record from the history file."""
        self._write([])

    def _read(self) -> list[CalculationRecord]:
        if not self.path.exists():
            return []
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        if not isinstance(payload, dict):
            return []
        raw_records = payload.get(_OPERATION_KEY, [])
        if not isinstance(raw_records, list):
            return []
        records: list[CalculationRecord] = []
        for raw_record in raw_records:
            if not isinstance(raw_record, dict):
                continue
            try:
                records.append(CalculationRecord.from_dict(raw_record))
            except (KeyError, TypeError, ValueError):
                continue
        return records

    def _write(self, records: list[CalculationRecord]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {_OPERATION_KEY: [record.to_dict() for record in records]}
        serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        temp_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix=f".{self.path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temp_file:
                temp_path = temp_file.name
                temp_file.write(serialized)
                temp_file.flush()
                os.fsync(temp_file.fileno())
            os.replace(temp_path, self.path)
        finally:
            if temp_path is not None and os.path.exists(temp_path):
                os.unlink(temp_path)
