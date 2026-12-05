"""Tests for sandbox_app.reporter."""

from __future__ import annotations

from sandbox_app.evaluator import ExpressionHistory, evaluate
from sandbox_app.reporter import build_calculation_report


def test_build_calculation_report_empty_history() -> None:
    history = ExpressionHistory()

    assert build_calculation_report(history) == "No calculations recorded."


def test_build_calculation_report_includes_formatted_summary() -> None:
    history = ExpressionHistory()
    for expression in ("1 + 1", "3 * 2"):
        history.record(expression, evaluate(expression))

    report = build_calculation_report(history)

    assert report.startswith(
        "count: 2\n"
        "mean: 4.00\n"
        "median: 4.00\n"
        "min: 2.00\n"
        "max: 6.00\n"
    )


def test_build_calculation_report_lists_recent_calculations_in_order() -> None:
    history = ExpressionHistory()
    for expression in ("1 + 1", "3 * 2"):
        history.record(expression, evaluate(expression))

    report = build_calculation_report(history)

    assert report.endswith("Calculations:\n1 + 1 = 2.00\n3 * 2 = 6.00")


def test_build_calculation_report_formats_float_results_with_two_decimals() -> None:
    history = ExpressionHistory()
    history.record("9 / 2", evaluate("9 / 2"))

    report = build_calculation_report(history)

    assert "9 / 2 = 4.50" in report


def test_build_calculation_report_reflects_history_eviction() -> None:
    history = ExpressionHistory(max_size=2)
    for expression in ("1 + 1", "2 + 2", "3 + 3"):
        history.record(expression, evaluate(expression))

    report = build_calculation_report(history)

    assert "count: 2" in report
    assert "1 + 1 = 2.00" not in report
    assert "2 + 2 = 4.00" in report
    assert "3 + 3 = 6.00" in report
