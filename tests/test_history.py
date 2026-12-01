"""Tests for persistent calculation history."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sandbox_app.calculator import Calculator
from sandbox_app.history import CalculationHistory


def test_missing_history_file_is_empty(tmp_path: Path) -> None:
    history = CalculationHistory(tmp_path / "history.json")

    assert history.all() == []


def test_history_persists_across_instances(tmp_path: Path) -> None:
    path = tmp_path / "history.json"

    CalculationHistory(path).add("add", (2, 3), 5)
    restored = CalculationHistory(path).all()

    assert len(restored) == 1
    assert restored[0].operation == "add"
    assert restored[0].operands == (2, 3)
    assert restored[0].result == 5
    assert restored[0].timestamp


def test_history_appends_multiple_records(tmp_path: Path) -> None:
    history = CalculationHistory(tmp_path / "history.json")

    history.add("add", (1, 2), 3)
    history.add("add", (4, 5), 9)

    assert [record.result for record in history.all()] == [3, 9]


def test_history_creates_parent_directories(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "dir" / "history.json"

    CalculationHistory(path).add("add", (1, 1), 2)

    assert path.is_file()


def test_corrupt_history_file_is_treated_as_empty(tmp_path: Path) -> None:
    path = tmp_path / "history.json"
    path.write_text("not valid json", encoding="utf-8")

    history = CalculationHistory(path)

    assert history.all() == []
    history.add("add", (1, 2), 3)
    assert len(CalculationHistory(path).all()) == 1


def test_clear_removes_all_records(tmp_path: Path) -> None:
    path = tmp_path / "history.json"
    history = CalculationHistory(path)
    history.add("add", (1, 2), 3)

    history.clear()

    assert history.all() == []
    assert CalculationHistory(path).all() == []


def test_history_writes_readable_json(tmp_path: Path) -> None:
    path = tmp_path / "history.json"

    CalculationHistory(path).add("add", (2, 3), 5)

    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["calculations"][0]["operation"] == "add"
    assert payload["calculations"][0]["result"] == 5


def test_calculator_records_add_operations(tmp_path: Path) -> None:
    path = tmp_path / "history.json"
    calculator = Calculator(history_path=path)

    assert calculator.add(2, 3) == 5
    assert calculator.add(10, 4) == 14

    records = Calculator(history_path=path).history
    assert [record.result for record in records] == [5, 14]


def test_calculator_without_history_keeps_no_records() -> None:
    calculator = Calculator()

    assert calculator.add(2, 3) == 5
    assert calculator.history == []


def test_calculator_accepts_existing_history_instance(tmp_path: Path) -> None:
    history = CalculationHistory(tmp_path / "history.json")
    calculator = Calculator(history=history)

    calculator.add(7, 8)

    assert [record.result for record in history.all()] == [15]


def test_calculator_rejects_two_history_sources(tmp_path: Path) -> None:
    history = CalculationHistory(tmp_path / "history.json")

    with pytest.raises(ValueError):
        Calculator(history=history, history_path=tmp_path / "other.json")
