"""End-to-end smoke check verifying evaluator, stats, formatter, and reporter together."""

from __future__ import annotations

from sandbox_app.evaluator import ExpressionHistory, evaluate
from sandbox_app.reporter import build_calculation_report


def main() -> None:
    history = ExpressionHistory(max_size=5)
    for expr in ("2 + 3 * 4", "(10 - 4) / 2", "2 ** 3"):
        history.record(expr, evaluate(expr))
    report = build_calculation_report(history)
    assert "14.00" in report
    assert "3.00" in report
    assert "8.00" in report


if __name__ == "__main__":
    main()
