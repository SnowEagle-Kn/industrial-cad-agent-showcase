# -*- coding: utf-8 -*-
"""Clean-room four-state parameter gate and bounded AST arithmetic evaluator."""

import ast
import math

from ..contracts import (CODE_OK, CODE_PARAMETER_FORMULA_UNSUPPORTED,
                         CODE_PARAMETERS_BLOCKING, ENGINEERING_FLAGS)

MAX_PARAMETERS, MAX_SCALAR_MAGNITUDE = 64, 1e12
MAX_EXPR_LEN, MAX_AST_NODES, MAX_AST_DEPTH = 256, 64, 12
ALLOWED_STATES = frozenset({"measured", "derived", "assumed", "undefined"})
ALLOWED_FUNCS = frozenset({"min", "max", "abs", "sqrt"})
_BIN_OPS = (ast.Add, ast.Sub, ast.Mult, ast.Div)
_UNARY_OPS = (ast.UAdd, ast.USub)


class ParameterInputError(ValueError):
    """Schema or value-domain error in parameter input; maps to CLI exit 2."""


class FormulaUnsupportedError(ValueError):
    """Disallowed formula syntax, unknown variable, cycle or bound overflow."""
    def __init__(self, detail):
        self.code = CODE_PARAMETER_FORMULA_UNSUPPORTED
        super().__init__(detail)


def _bounded_float(value, label, exc_cls=ParameterInputError):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise exc_cls("%s must be a finite number" % label)
    if isinstance(value, int) and abs(value) > MAX_SCALAR_MAGNITUDE:
        raise exc_cls("%s exceeds scalar bound 1e12" % label)
    number = float(value)
    if not math.isfinite(number) or abs(number) > MAX_SCALAR_MAGNITUDE:
        raise exc_cls("%s must be finite within [-1e12, 1e12]" % label)
    return number


def _parse_and_validate_ast(expr):
    if not isinstance(expr, str) or not (1 <= len(expr.strip()) <= MAX_EXPR_LEN):
        raise FormulaUnsupportedError("Formula must be a non-empty string <= %d chars" % MAX_EXPR_LEN)
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except (SyntaxError, ValueError, RecursionError) as exc:
        raise FormulaUnsupportedError("Invalid formula syntax: %s" % exc)
    refs, count = set(), 0

    def walk(node, depth):
        nonlocal count
        count += 1
        if count > MAX_AST_NODES or depth > MAX_AST_DEPTH:
            raise FormulaUnsupportedError("Formula exceeds AST complexity limit")
        if isinstance(node, ast.Expression):
            walk(node.body, depth + 1)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, _BIN_OPS):
            walk(node.left, depth + 1); walk(node.right, depth + 1)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, _UNARY_OPS):
            walk(node.operand, depth + 1)
        elif isinstance(node, ast.Constant):
            _bounded_float(node.value, "formula literal", FormulaUnsupportedError)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if not node.id.isidentifier() or node.id.startswith("_"):
                raise FormulaUnsupportedError("Disallowed identifier: %r" % node.id)
            refs.add(node.id)
        elif isinstance(node, ast.Call):
            if (not isinstance(node.func, ast.Name) or node.func.id not in ALLOWED_FUNCS
                    or node.keywords or any(isinstance(a, ast.Starred) for a in node.args)):
                raise FormulaUnsupportedError("Unsupported function call")
            nargs = len(node.args)
            if (node.func.id in ("abs", "sqrt") and nargs != 1) or (
                    node.func.id in ("min", "max") and not (2 <= nargs <= 8)):
                raise FormulaUnsupportedError("Invalid arity for %s()" % node.func.id)
            for arg in node.args:
                walk(arg, depth + 1)
        else:
            raise FormulaUnsupportedError("Unsupported AST node: %s" % type(node).__name__)

    walk(tree, 0)
    return tree, refs


def _eval_node(node, scope):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body, scope)
    if isinstance(node, ast.Constant):
        return _bounded_float(node.value, "formula literal", FormulaUnsupportedError)
    if isinstance(node, ast.Name):
        if node.id not in scope:
            raise FormulaUnsupportedError("Unknown variable: %s" % node.id)
        return _bounded_float(scope[node.id], node.id, FormulaUnsupportedError)
    if isinstance(node, ast.UnaryOp):
        v = _eval_node(node.operand, scope)
        return _bounded_float(v if isinstance(node.op, ast.UAdd) else -v, "unary", FormulaUnsupportedError)
    if isinstance(node, ast.BinOp):
        left, right = _eval_node(node.left, scope), _eval_node(node.right, scope)
        if isinstance(node.op, ast.Div) and right == 0.0:
            raise FormulaUnsupportedError("Division by zero in formula")
        res = (left + right if isinstance(node.op, ast.Add) else left - right if isinstance(node.op, ast.Sub)
               else left * right if isinstance(node.op, ast.Mult) else left / right)
        return _bounded_float(res, "binary", FormulaUnsupportedError)
    if isinstance(node, ast.Call):
        fn, vals = node.func.id, [_eval_node(a, scope) for a in node.args]
        if fn == "sqrt" and vals[0] < 0.0:
            raise FormulaUnsupportedError("Square root of negative value")
        res = (abs(vals[0]) if fn == "abs" else math.sqrt(vals[0]) if fn == "sqrt"
               else min(vals) if fn == "min" else max(vals))
        return _bounded_float(res, fn, FormulaUnsupportedError)
    raise FormulaUnsupportedError("Unsupported AST node: %s" % type(node).__name__)


def safe_eval_formula(expr, scope):
    """Evaluate a restricted arithmetic expression in a bounded float domain."""
    if not isinstance(scope, dict):
        raise ParameterInputError("Formula scope must be an object")
    return _eval_node(_parse_and_validate_ast(expr)[0], scope)


def evaluate_parameters(parameters):
    """Validate and resolve a four-state parameter list."""
    if not isinstance(parameters, list) or not (1 <= len(parameters) <= MAX_PARAMETERS):
        raise ParameterInputError("parameters must be a list of 1..%d items" % MAX_PARAMETERS)
    specs, seen, resolved, unverified, pending = [], set(), {}, set(), {}
    for idx, row in enumerate(parameters):
        if not isinstance(row, dict):
            raise ParameterInputError("parameters[%d] must be an object" % idx)
        name, state, required = row.get("name"), row.get("state"), row.get("required", True)
        if not isinstance(name, str) or not name.isidentifier() or name.startswith("_") or name in seen:
            raise ParameterInputError("Invalid or duplicate parameter name at index %d" % idx)
        if state not in ALLOWED_STATES or not isinstance(required, bool):
            raise ParameterInputError("Invalid state or required flag on %s" % name)
        seen.add(name); specs.append((name, state, required))
        if state == "measured":
            if "value" not in row:
                raise ParameterInputError("Measured parameter %s requires value" % name)
            resolved[name] = _bounded_float(row["value"], name)
        elif state == "derived":
            if not isinstance(row.get("formula"), str):
                raise ParameterInputError("Derived parameter %s requires string formula" % name)
            pending[name] = _parse_and_validate_ast(row["formula"])
        else:
            if row.get("value") is not None:
                _bounded_float(row["value"], name)
            unverified.add(name)

    for name, (_, refs) in pending.items():
        if refs - seen:
            raise FormulaUnsupportedError("Unknown variable(s) in %s: %s" % (name, ", ".join(sorted(refs - seen))))
    while pending:
        progressed = False
        for name in list(pending):
            tree, refs = pending[name]
            if refs & unverified:
                unverified.add(name); del pending[name]; progressed = True
            elif refs <= resolved.keys():
                resolved[name] = _eval_node(tree, resolved); del pending[name]; progressed = True
        if not progressed:
            raise FormulaUnsupportedError("Circular dependency: %s" % ", ".join(sorted(pending)))

    counts, blocking, items_out = {"GIVEN": 0, "ASSUMED_PENDING": 0, "OPEN": 0}, [], []
    for name, state, required in specs:
        gs = ("GIVEN" if state == "measured" or (state == "derived" and name in resolved)
              else "ASSUMED_PENDING" if state == "assumed" else "OPEN")
        counts[gs] += 1
        if required and gs != "GIVEN":
            blocking.append(name)
        items_out.append({"name": name, "input_state": state, "gate_state": gs,
                          "required": required, "value": round(resolved[name], 9) if gs == "GIVEN" else None})
    allowed = not blocking
    return {"allowed": allowed, "code": CODE_OK if allowed else CODE_PARAMETERS_BLOCKING,
            "resolved_values": {k: round(v, 9) for k, v in sorted(resolved.items())},
            "counts_by_state": counts, "blocking_parameters": blocking, "items": items_out, **ENGINEERING_FLAGS}
