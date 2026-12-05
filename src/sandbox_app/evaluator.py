"""Safe AST-based arithmetic expression engine and bounded evaluation history."""

from __future__ import annotations

import ast
import math
import operator
from collections import deque
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import TypeGuard

from sandbox_app.stats import mean, median

Number = int | float


class ExpressionError(Exception):
    """Base exception for all expression parsing, security, and evaluation errors."""


class ExpressionSyntaxError(ExpressionError):
    """Raised when an expression is empty or syntactically invalid."""


class UnsafeExpressionError(ExpressionError):
    """Raised when an expression contains disallowed AST constructs."""


class UnknownVariableError(ExpressionError):
    """Raised when an expression references an undefined variable."""


class ExpressionEvaluationError(ExpressionError):
    """Raised when an arithmetic evaluation fails (e.g., complex result or overflow)."""


class ExpressionDivisionError(ExpressionEvaluationError, ZeroDivisionError):
    """Raised on division, floor division, or modulo by zero."""


_BINARY_OPS: dict[type[ast.operator], Callable[[Number, Number], Number]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_ZERO_CHECKED_OPS = frozenset({ast.Div, ast.FloorDiv, ast.Mod})

_UNARY_OPS: dict[type[ast.unaryop], Callable[[Number], Number]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _is_valid_number(value: object) -> TypeGuard[Number]:
    """Return True if value is a finite int or float (excluding bool)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(value)


def _validate_variables(variables: Mapping[str, Number] | None) -> dict[str, Number]:
    """Validate and copy variable mappings to ensure all values are finite numbers."""
    if variables is None:
        return {}
    validated: dict[str, Number] = {}
    for name, value in variables.items():
        if not _is_valid_number(value):
            raise ExpressionEvaluationError(
                f"Variable {name!r} must be a finite int or float, got {type(value).__name__}"
            )
        validated[name] = value
    return validated


def _eval_node(node: ast.AST, variables: dict[str, Number]) -> Number:
    """Recursively evaluate a whitelisted AST node."""
    if isinstance(node, ast.Expression):
        return _eval_node(node.body, variables)

    if isinstance(node, ast.Constant):
        if not _is_valid_number(node.value):
            raise UnsafeExpressionError(
                f"Disallowed constant type: {type(node.value).__name__}"
            )
        return node.value

    if isinstance(node, ast.Name):
        if not isinstance(node.ctx, ast.Load):
            raise UnsafeExpressionError(f"Disallowed name context: {type(node.ctx).__name__}")
        if node.id not in variables:
            raise UnknownVariableError(f"Unknown variable: {node.id!r}")
        return variables[node.id]

    if isinstance(node, ast.UnaryOp):
        op_fn = _UNARY_OPS.get(type(node.op))
        if op_fn is None:
            raise UnsafeExpressionError(f"Disallowed unary operator: {type(node.op).__name__}")
        return op_fn(_eval_node(node.operand, variables))

    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        op_fn = _BINARY_OPS.get(op_type)
        if op_fn is None:
            raise UnsafeExpressionError(f"Disallowed binary operator: {op_type.__name__}")
        left = _eval_node(node.left, variables)
        right = _eval_node(node.right, variables)
        if op_type in _ZERO_CHECKED_OPS and right == 0:
            raise ExpressionDivisionError("cannot divide or modulo by zero")
        try:
            result = op_fn(left, right)
        except ZeroDivisionError as exc:
            raise ExpressionDivisionError("cannot divide by zero") from exc
        except (OverflowError, ValueError) as exc:
            raise ExpressionEvaluationError(f"Arithmetic evaluation error: {exc}") from exc

        if not _is_valid_number(result):
            raise ExpressionEvaluationError(
                f"Expression produced non-real or non-finite result: {result!r}"
            )
        return result

    raise UnsafeExpressionError(f"Disallowed expression construct: {type(node).__name__}")


def evaluate(expression: str, variables: Mapping[str, Number] | None = None) -> Number:
    """Safely evaluate an arithmetic expression string using Python's AST."""
    if not isinstance(expression, str) or not expression.strip():
        raise ExpressionSyntaxError("Expression must be a non-empty string")

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ExpressionSyntaxError(f"Invalid expression syntax: {exc.msg}") from exc

    validated_vars = _validate_variables(variables)
    return _eval_node(tree, validated_vars)


@dataclass(frozen=True)
class HistoryEntry:
    """Immutable record of an evaluated expression and its numeric result."""

    expression: str
    result: Number
    variables: dict[str, Number] | None = None


@dataclass(frozen=True)
class HistorySummary:
    """Summary statistics over recorded expression results."""

    count: int
    mean: float | None
    median: float | None
    min: Number | None
    max: Number | None


class ExpressionHistory:
    """Bounded FIFO history of evaluated expressions with summary statistics."""

    def __init__(self, max_size: int = 100) -> None:
        if isinstance(max_size, bool) or not isinstance(max_size, int) or max_size <= 0:
            raise ValueError("max_size must be a positive integer")
        self._max_size = max_size
        self._entries: deque[HistoryEntry] = deque(maxlen=max_size)

    def __len__(self) -> int:
        return len(self._entries)

    def record(
        self,
        expression: str,
        result: Number,
        variables: Mapping[str, Number] | None = None,
    ) -> HistoryEntry:
        """Record an evaluated expression and result, evicting the oldest if full."""
        if not _is_valid_number(result):
            raise ValueError("result must be a finite int or float")
        vars_copy = dict(variables) if variables is not None else None
        entry = HistoryEntry(expression=expression, result=result, variables=vars_copy)
        self._entries.append(entry)
        return entry

    def recent(self, limit: int | None = None) -> list[HistoryEntry]:
        """Return recent entries in chronological order, optionally limited to the last N."""
        if limit is None:
            return list(self._entries)
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
            raise ValueError("limit must be a non-negative integer")
        if limit == 0:
            return []
        return list(self._entries)[-limit:]

    def clear(self) -> None:
        """Remove all recorded entries."""
        self._entries.clear()

    def summary(self) -> HistorySummary:
        """Compute count, mean, median, min, and max over recorded results."""
        if not self._entries:
            return HistorySummary(count=0, mean=None, median=None, min=None, max=None)
        results = [entry.result for entry in self._entries]
        return HistorySummary(
            count=len(results),
            mean=mean(results),
            median=median(results),
            min=min(results),
            max=max(results),
        )
