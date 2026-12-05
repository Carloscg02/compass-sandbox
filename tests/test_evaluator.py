"""Unit and integration tests for sandbox_app.evaluator."""

from __future__ import annotations

import pytest

from sandbox_app.evaluator import (
    ExpressionDivisionError,
    ExpressionError,
    ExpressionEvaluationError,
    ExpressionHistory,
    ExpressionSyntaxError,
    HistoryEntry,
    HistorySummary,
    UnknownVariableError,
    UnsafeExpressionError,
    evaluate,
)


class TestValidArithmetic:
    """Tests for valid arithmetic expressions and operator precedence."""

    def test_basic_binary_operations(self) -> None:
        assert evaluate("2 + 3") == 5
        assert evaluate("10 - 4") == 6
        assert evaluate("3 * 7") == 21
        assert evaluate("9 / 2") == 4.5
        assert evaluate("9 // 2") == 4
        assert evaluate("9 % 2") == 1
        assert evaluate("2 ** 5") == 32

    def test_floats_and_unary_operators(self) -> None:
        assert evaluate("-5 + 3") == -2
        assert evaluate("+5 - 2") == 3
        assert evaluate("--4") == 4
        assert evaluate("-2.5 * 4.0") == -10.0

    def test_operator_precedence_and_parentheses(self) -> None:
        assert evaluate("2 + 3 * 4") == 14
        assert evaluate("(2 + 3) * 4") == 20
        assert evaluate("2 ** 3 ** 2") == 512  # right-associative
        assert evaluate("(2 ** 3) ** 2") == 64
        assert evaluate("-2 ** 2") == -4  # unary minus has lower precedence than **
        assert evaluate("(-2) ** 2") == 4
        assert evaluate("((10 - 2) * (3 + 1)) // 5") == 6


class TestVariables:
    """Tests for optional numeric variable substitution."""

    def test_single_and_multiple_variables(self) -> None:
        assert evaluate("x + 1", {"x": 4}) == 5
        assert evaluate("a * x ** 2 + b * x + c", {"a": 2, "x": 3, "b": 4, "c": 1}) == 31

    def test_unknown_variable_raises_typed_error(self) -> None:
        with pytest.raises(UnknownVariableError):
            evaluate("x + 1")
        with pytest.raises(ExpressionError):
            evaluate("x + y", {"x": 1})

    def test_invalid_variable_type_rejected(self) -> None:
        with pytest.raises(ExpressionError):
            evaluate("x + 1", {"x": True})  # type: ignore[dict-item]
        with pytest.raises(ExpressionError):
            evaluate("x + 1", {"x": "2"})  # type: ignore[dict-item]


class TestSyntaxAndEvaluationErrors:
    """Tests for syntax errors and arithmetic evaluation errors."""

    @pytest.mark.parametrize("bad_expr", ["", "   ", "2 +", "(1 + 2", "1 2"])
    def test_invalid_syntax_raises_expression_syntax_error(self, bad_expr: str) -> None:
        with pytest.raises(ExpressionSyntaxError):
            evaluate(bad_expr)

    @pytest.mark.parametrize("expr", ["1 / 0", "1 // 0", "1 % 0", "0 ** -1", "x / y"])
    def test_division_by_zero_raises_typed_error(self, expr: str) -> None:
        variables = {"x": 10, "y": 0} if "x" in expr else None
        with pytest.raises(ExpressionDivisionError) as exc_info:
            evaluate(expr, variables)
        assert isinstance(exc_info.value, ExpressionError)
        assert isinstance(exc_info.value, ZeroDivisionError)

    def test_complex_result_rejected(self) -> None:
        with pytest.raises(ExpressionEvaluationError):
            evaluate("(-1) ** 0.5")


class TestSecurityRejections:
    """Tests ensuring unsafe AST constructs are strictly rejected."""

    @pytest.mark.parametrize(
        "unsafe_expr",
        [
            "abs(-1)",
            "__import__('os').system('echo pwned')",
            "eval('1 + 1')",
            "exec('x = 1')",
            "(1).__class__",
            "x.real",
            "[1, 2, 3]",
            "{'a': 1}",
            "[x for x in (1, 2)]",
            "(lambda x: x + 1)(2)",
            "1 < 2",
            "True + 1",
            "'hello'",
        ],
    )
    def test_unsafe_constructs_rejected(self, unsafe_expr: str) -> None:
        with pytest.raises(UnsafeExpressionError) as exc_info:
            evaluate(unsafe_expr, {"x": 1})
        assert isinstance(exc_info.value, ExpressionError)

    def test_statement_import_rejected(self) -> None:
        with pytest.raises(ExpressionSyntaxError):
            evaluate("import os")


class TestExpressionHistory:
    """Tests for bounded FIFO ExpressionHistory and stats integration."""

    def test_invalid_max_size_raises_value_error(self) -> None:
        with pytest.raises(ValueError):
            ExpressionHistory(max_size=0)
        with pytest.raises(ValueError):
            ExpressionHistory(max_size=-3)

    def test_fifo_eviction_and_recent(self) -> None:
        history = ExpressionHistory(max_size=3)
        history.record("1 + 1", 2)
        history.record("2 + 2", 4)
        history.record("3 + 3", 6)
        history.record("4 + 4", 8)

        assert len(history) == 3
        entries = history.recent()
        assert all(isinstance(entry, HistoryEntry) for entry in entries)
        assert [entry.expression for entry in entries] == ["2 + 2", "3 + 3", "4 + 4"]
        assert [entry.result for entry in entries] == [4, 6, 8]

        last_two = history.recent(limit=2)
        assert [entry.result for entry in last_two] == [6, 8]
        assert history.recent(limit=0) == []

        with pytest.raises(ValueError):
            history.recent(limit=-1)

    def test_clear_resets_history(self) -> None:
        history = ExpressionHistory(max_size=5)
        history.record("10 / 2", 5.0)
        assert len(history) == 1
        history.clear()
        assert len(history) == 0
        assert history.recent() == []

    def test_summary_uses_stats_mean_and_median(self) -> None:
        history = ExpressionHistory(max_size=5)
        empty_summary = history.summary()
        assert empty_summary == HistorySummary(
            count=0,
            mean=None,
            median=None,
            min=None,
            max=None,
        )

        # Integration with evaluate()
        for expr in ["1 + 1", "2 * 5", "3 + 1", "2 ** 4"]:
            result = evaluate(expr)
            history.record(expr, result)

        # Results: [2, 10, 4, 16] -> sorted: [2, 4, 10, 16]
        # mean = 32 / 4 = 8.0, median = (4 + 10) / 2 = 7.0
        summary = history.summary()
        assert summary.count == 4
        assert summary.mean == 8.0
        assert summary.median == 7.0
        assert summary.min == 2
        assert summary.max == 16
