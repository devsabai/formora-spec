"""Reference parser/evaluator for the Formora Sheet Formula Language 1.0 draft."""
from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, DecimalException, ROUND_HALF_EVEN, localcontext
from typing import Any, Mapping, Sequence


class FormulaSyntaxError(ValueError):
    pass


class FormulaError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class FormulaContext:
    fields: Mapping[str, Any] = field(default_factory=dict)
    tables: Mapping[tuple[str, str], Sequence[Any]] = field(default_factory=dict)
    ranges: Mapping[str, Sequence[Any]] = field(default_factory=dict)
    calculation_instant: datetime | None = None
    timezone: str = "UTC"


_TOKEN = re.compile(
    r"(?P<WS>\s+)"
    r"|(?P<FIELD>\[@[0-9A-Fa-f-]{36}\])"
    r"|(?P<TABLE>[A-Za-z][A-Za-z0-9_]*\[[0-9A-Fa-f-]{36}\])"
    r"|(?P<NUMBER>(?:0|[1-9][0-9]*)(?:\.[0-9]+)?)"
    r'|(?P<STRING>"(?:\\.|[^"\\])*")'
    r"|(?P<IDENT>[A-Za-z][A-Za-z0-9_]*)"
    r'|(?P<OP><=|>=|<>|[-+*/^&=<>(),])'
)
_UUID = re.compile(r"^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-4[0-9A-Fa-f]{3}-[89AaBb][0-9A-Fa-f]{3}-[0-9A-Fa-f]{12}$")
_PRECEDENCE = {"=": 10, "<>": 10, "<": 10, "<=": 10, ">": 10, ">=": 10, "&": 20, "+": 30, "-": 30, "*": 40, "/": 40, "^": 60}
_COMPARISONS = {"=", "<>", "<", "<=", ">", ">="}
BLANK = object()


def _valid_uuid(value: str) -> str:
    if not _UUID.fullmatch(value):
        raise FormulaSyntaxError(f"Reference must contain a canonical UUID v4: {value}")
    return str(uuid.UUID(value))


class Parser:
    def __init__(self, source: str):
        self.source = source
        self.tokens: list[tuple[str, str]] = []
        position = 0
        while position < len(source):
            match = _TOKEN.match(source, position)
            if not match:
                raise FormulaSyntaxError(f"Unexpected character at offset {position}")
            kind = match.lastgroup or ""
            value = match.group()
            position = match.end()
            if kind != "WS":
                self.tokens.append((kind, value))
        self.index = 0

    def peek(self, value: str | None = None) -> bool:
        if self.index >= len(self.tokens):
            return False
        return self.tokens[self.index][1] == value if value is not None else True

    def take(self) -> tuple[str, str]:
        if not self.peek():
            raise FormulaSyntaxError("Unexpected end of formula")
        token = self.tokens[self.index]
        self.index += 1
        return token

    def expect(self, value: str) -> None:
        if not self.peek(value):
            raise FormulaSyntaxError(f"Expected {value!r}")
        self.take()

    def parse(self) -> tuple:
        if not self.tokens:
            raise FormulaSyntaxError("Formula must not be empty")
        node = self.expression()
        if self.peek():
            raise FormulaSyntaxError(f"Unexpected token {self.tokens[self.index][1]!r}")
        return node

    def expression(self, minimum: int = 0) -> tuple:
        if self.peek("+") or self.peek("-"):
            operator = self.take()[1]
            left = ("unary", operator, self.expression(50))
        else:
            left = self.primary()

        while self.peek():
            operator = self.tokens[self.index][1]
            precedence = _PRECEDENCE.get(operator, -1)
            if precedence < minimum:
                break
            if operator in _COMPARISONS and left[0] == "binary" and left[1] in _COMPARISONS:
                raise FormulaSyntaxError("Comparison operators are non-associative; combine comparisons with AND/OR")
            self.take()
            right = self.expression(precedence if operator == "^" else precedence + 1)
            left = ("binary", operator, left, right)
        return left

    def primary(self) -> tuple:
        kind, value = self.take()
        if kind == "NUMBER":
            return ("literal", Decimal(value))
        if kind == "STRING":
            try:
                decoded = json.loads(value)
                if any(0xD800 <= ord(character) <= 0xDFFF for character in decoded):
                    raise FormulaSyntaxError("String literals MUST NOT contain unpaired surrogate code points")
                return ("literal", decoded)
            except json.JSONDecodeError as exc:
                raise FormulaSyntaxError("Invalid string escape") from exc
        if kind == "FIELD":
            return ("field", _valid_uuid(value[2:-1]))
        if kind == "TABLE":
            name, reference = value.split("[", 1)
            return ("table", name, _valid_uuid(reference[:-1]))
        if kind == "IDENT":
            upper = value.upper()
            if upper in ("TRUE", "FALSE"):
                return ("literal", upper == "TRUE")
            if self.peek("("):
                self.take()
                arguments = []
                if not self.peek(")"):
                    while True:
                        arguments.append(self.expression())
                        if not self.peek(","):
                            break
                        self.take()
                self.expect(")")
                return ("call", upper, tuple(arguments))
            return ("name", value)
        if value == "(":
            node = self.expression()
            self.expect(")")
            return node
        raise FormulaSyntaxError(f"Unexpected token {value!r}")


def parse_formula(source: str) -> tuple:
    return Parser(source).parse()


def _decimal(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (Decimal, int)):
        raise FormulaError("#VALUE!")
    try:
        return Decimal(value)
    except (DecimalException, ValueError):
        raise FormulaError("#NUM!") from None


def _integer(value: Any) -> int:
    number = _decimal(value)
    if number != number.to_integral_value():
        raise FormulaError("#VALUE!")
    return int(number)


def _criteria_equal(left: Any, right: Any) -> bool:
    try:
        return _compare(left, right) == 0
    except FormulaError:
        return False


def _fixed_timezone(value: str):
    if value in ("UTC", "Z", "+00:00"):
        return timezone.utc
    match = re.fullmatch(r"([+-])([0-9]{2}):([0-9]{2})", value)
    if not match:
        raise FormulaError("#VALUE!")
    hours, minutes = int(match.group(2)), int(match.group(3))
    if hours > 14 or minutes > 59 or (hours == 14 and minutes != 0):
        raise FormulaError("#VALUE!")
    offset = timedelta(hours=hours, minutes=minutes)
    if match.group(1) == "-":
        offset = -offset
    return timezone(offset)


def _flatten(values: Sequence[Any]) -> list[Any]:
    result: list[Any] = []
    for value in values:
        if isinstance(value, (list, tuple)):
            result.extend(_flatten(value))
        else:
            result.append(value)
    return result


def _is_blank(value: Any) -> bool:
    return value is BLANK or value is None


def _truth(value: Any) -> bool:
    if not isinstance(value, bool):
        raise FormulaError("#VALUE!")
    return value


def _compare(left: Any, right: Any) -> int:
    if _is_blank(left) or _is_blank(right):
        if _is_blank(left) and _is_blank(right):
            return 0
        raise FormulaError("#VALUE!")
    if isinstance(left, bool) or isinstance(right, bool):
        if type(left) is not type(right):
            raise FormulaError("#VALUE!")
    elif isinstance(left, (Decimal, int)) and isinstance(right, (Decimal, int)):
        left, right = _decimal(left), _decimal(right)
    elif type(left) is not type(right):
        raise FormulaError("#VALUE!")
    try:
        return (left > right) - (left < right)
    except TypeError:
        raise FormulaError("#VALUE!") from None


def _eval(node: tuple, context: FormulaContext) -> Any:
    kind = node[0]
    if kind == "literal":
        return node[1]
    if kind == "field":
        return context.fields.get(node[1], BLANK)
    if kind == "table":
        table_name, field_id = node[1].casefold(), node[2].lower()
        for (candidate_table, candidate_field), values in context.tables.items():
            if candidate_table.casefold() == table_name and candidate_field.lower() == field_id:
                return list(values)
        raise FormulaError("#REF!")
    if kind == "name":
        key = node[1].casefold()
        for candidate, values in context.ranges.items():
            if candidate.casefold() == key:
                return list(values)
        raise FormulaError("#NAME?")
    if kind == "unary":
        value = _decimal(_eval(node[2], context))
        return value if node[1] == "+" else -value
    if kind == "binary":
        operator = node[1]
        left = _eval(node[2], context)
        right = _eval(node[3], context)
        if operator == "&":
            if not isinstance(left, str) or not isinstance(right, str):
                raise FormulaError("#VALUE!")
            return left + right
        if operator in _COMPARISONS:
            comparison = _compare(left, right)
            return {"=": comparison == 0, "<>": comparison != 0, "<": comparison < 0,
                    "<=": comparison <= 0, ">": comparison > 0, ">=": comparison >= 0}[operator]
        a, b = _decimal(left), _decimal(right)
        try:
            with localcontext() as decimal_context:
                decimal_context.prec = 34
                decimal_context.rounding = ROUND_HALF_EVEN
                if operator == "+":
                    return a + b
                if operator == "-":
                    return a - b
                if operator == "*":
                    return a * b
                if operator == "/":
                    if b == 0:
                        raise FormulaError("#DIV/0!")
                    return a / b
                if operator == "^":
                    if b != b.to_integral_value() or abs(b) > 10000:
                        raise FormulaError("#NUM!")
                    if a == 0 and b < 0:
                        raise FormulaError("#DIV/0!")
                    return a ** int(b)
        except DecimalException:
            raise FormulaError("#NUM!") from None
    if kind == "call":
        return _call(node[1], node[2], context)
    raise FormulaError("#VALUE!")


def _call(name: str, arguments: tuple[tuple, ...], context: FormulaContext) -> Any:
    arity = {
        "SUM": (1, 255), "AVERAGE": (1, 255), "MIN": (1, 255), "MAX": (1, 255),
        "COUNT": (1, 255), "COUNTA": (1, 255), "IF": (3, 3), "IFS": (3, 255),
        "AND": (1, 255), "OR": (1, 255), "NOT": (1, 1), "IFERROR": (2, 2),
        "CONCAT": (1, 255), "LEFT": (1, 2), "RIGHT": (1, 2), "MID": (3, 3),
        "LEN": (1, 1), "LOWER": (1, 1), "UPPER": (1, 1), "TRIM": (1, 1),
        "DATE": (3, 3), "TIME": (3, 3), "DATEVALUE": (1, 1), "TIMEVALUE": (1, 1),
        "YEAR": (1, 1), "MONTH": (1, 1), "DAY": (1, 1), "HOUR": (1, 1),
        "MINUTE": (1, 1), "SECOND": (1, 1), "TODAY": (0, 0), "NOW": (0, 0),
        "LOOKUP": (3, 3), "MATCH": (2, 2), "INDEX": (2, 2),
        "SUMIF": (2, 3), "COUNTIF": (2, 2), "AVERAGEIF": (2, 3),
    }
    if name not in arity:
        raise FormulaError("#NAME?")
    low, high = arity[name]
    if not low <= len(arguments) <= high:
        raise FormulaError("#VALUE!")

    # Lazy functions evaluate only the branch/argument they need.
    if name == "IF":
        return _eval(arguments[1] if _truth(_eval(arguments[0], context)) else arguments[2], context)
    if name == "IFERROR":
        try:
            return _eval(arguments[0], context)
        except FormulaError:
            return _eval(arguments[1], context)
    if name in ("AND", "OR"):
        wanted = name == "AND"
        for argument in arguments:
            value = _truth(_eval(argument, context))
            if value != wanted:
                return not wanted
        return wanted
    if name == "IFS":
        if len(arguments) % 2 == 0:
            raise FormulaError("#VALUE!")
        for index in range(0, len(arguments) - 1, 2):
            if _truth(_eval(arguments[index], context)):
                return _eval(arguments[index + 1], context)
        return _eval(arguments[-1], context)

    values = [_eval(argument, context) for argument in arguments]
    if name == "NOT":
        return not _truth(values[0])
    if name in ("SUM", "AVERAGE", "MIN", "MAX", "COUNT", "COUNTA"):
        flattened = _flatten(values)
        nonblank = [value for value in flattened if not _is_blank(value)]
        if name == "COUNTA":
            return Decimal(len(nonblank))
        if name == "COUNT":
            return Decimal(sum(1 for value in nonblank if isinstance(value, (Decimal, int)) and not isinstance(value, bool)))
        numeric = [_decimal(value) for value in nonblank]
        if not numeric:
            if name in ("SUM",):
                return Decimal(0)
            if name in ("MIN", "MAX"):
                return Decimal(0)
            raise FormulaError("#DIV/0!")
        if name == "SUM":
            return sum(numeric, Decimal(0))
        if name == "AVERAGE":
            return sum(numeric, Decimal(0)) / Decimal(len(numeric))
        return min(numeric) if name == "MIN" else max(numeric)
    if name == "CONCAT":
        if not all(isinstance(value, str) for value in values):
            raise FormulaError("#VALUE!")
        return "".join(values)
    if name in ("LEFT", "RIGHT", "MID", "LEN", "LOWER", "UPPER", "TRIM"):
        if not isinstance(values[0], str):
            raise FormulaError("#VALUE!")
        source = values[0]
        if name == "LEN":
            return Decimal(len(source))
        if name == "LOWER":
            return source.lower()
        if name == "UPPER":
            return source.upper()
        if name == "TRIM":
            return " ".join(source.split())
        if name in ("LEFT", "RIGHT"):
            count = _integer(values[1]) if len(values) > 1 else 1
            if count < 0:
                raise FormulaError("#VALUE!")
            return source[:count] if name == "LEFT" else (source[-count:] if count else "")
        start, count = _integer(values[1]), _integer(values[2])
        if start < 1 or count < 0:
            raise FormulaError("#VALUE!")
        return source[start - 1:start - 1 + count]
    if name == "DATE":
        year, month, day = (_integer(value) for value in values)
        try:
            return date(year, month, day)
        except ValueError:
            raise FormulaError("#VALUE!") from None
    if name == "TIME":
        hour, minute = _integer(values[0]), _integer(values[1])
        second = _decimal(values[2])
        if hour not in range(24) or minute not in range(60) or second < 0 or second >= 60:
            raise FormulaError("#VALUE!")
        microsecond = int((second % 1) * Decimal(1000000))
        return time(hour, minute, int(second), microsecond)
    if name in ("DATEVALUE", "TIMEVALUE"):
        if not isinstance(values[0], str):
            raise FormulaError("#VALUE!")
        try:
            if name == "DATEVALUE":
                if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", values[0]):
                    raise FormulaError("#VALUE!")
                return date.fromisoformat(values[0])
            if not re.fullmatch(r"[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?", values[0]):
                raise FormulaError("#VALUE!")
            return time.fromisoformat(values[0])
        except ValueError:
            raise FormulaError("#VALUE!") from None
    if name in ("YEAR", "MONTH", "DAY", "HOUR", "MINUTE", "SECOND"):
        value = values[0]
        if not isinstance(value, (date, time, datetime)):
            raise FormulaError("#VALUE!")
        attribute = {"YEAR": "year", "MONTH": "month", "DAY": "day", "HOUR": "hour", "MINUTE": "minute", "SECOND": "second"}[name]
        if not hasattr(value, attribute):
            raise FormulaError("#VALUE!")
        component = getattr(value, attribute)
        if name == "SECOND" and hasattr(value, "microsecond"):
            return Decimal(component) + Decimal(value.microsecond) / Decimal(1000000)
        return Decimal(component)
    if name in ("TODAY", "NOW"):
        if (context.calculation_instant is None or context.calculation_instant.tzinfo is None
                or context.calculation_instant.utcoffset() is None):
            raise FormulaError("#VALUE!")
        local = context.calculation_instant.astimezone(_fixed_timezone(context.timezone))
        return local.date() if name == "TODAY" else local
    if name in ("LOOKUP", "MATCH", "INDEX"):
        if name == "INDEX":
            source = _flatten(values[0])
            position = _integer(values[1])
            if position < 1 or position > len(source):
                raise FormulaError("#REF!")
            return source[position - 1]
        lookup = values[0]
        source = _flatten(values[1])
        matches = [index for index, value in enumerate(source) if _criteria_equal(value, lookup)]
        if not matches:
            raise FormulaError("#N/A")
        if name == "MATCH":
            return Decimal(matches[0] + 1)
        results = _flatten(values[2])
        if len(results) != len(source):
            raise FormulaError("#VALUE!")
        return results[matches[0]]
    if name in ("SUMIF", "COUNTIF", "AVERAGEIF"):
        criteria_range = _flatten(values[0]) if isinstance(values[0], (list, tuple)) else [values[0]]
        criteria = values[1]
        selected = [index for index, value in enumerate(criteria_range) if _criteria_equal(value, criteria)]
        if name == "COUNTIF":
            return Decimal(len(selected))
        target = _flatten(values[2]) if len(values) == 3 else criteria_range
        if len(target) != len(criteria_range):
            raise FormulaError("#VALUE!")
        numeric = [_decimal(target[index]) for index in selected if not _is_blank(target[index])]
        if name == "SUMIF":
            return sum(numeric, Decimal(0))
        if not numeric:
            raise FormulaError("#DIV/0!")
        return sum(numeric, Decimal(0)) / Decimal(len(numeric))
    raise FormulaError("#NAME!")


def evaluate_formula(source: str, context: FormulaContext | None = None) -> Any:
    """Parse and evaluate one formula; FormulaError.code is the stable error result."""
    try:
        with localcontext() as decimal_context:
            decimal_context.prec = 34
            decimal_context.rounding = ROUND_HALF_EVEN
            decimal_context.Emin = -6143
            decimal_context.Emax = 6144
            return _eval(parse_formula(source), context or FormulaContext())
    except FormulaError:
        raise
    except (DecimalException, OverflowError, ValueError, TypeError):
        raise FormulaError("#VALUE!") from None


def find_circular_dependencies(graph: Mapping[str, Sequence[str]]) -> set[str]:
    """Return every formula node that belongs to or depends on a directed cycle."""
    visiting: list[str] = []
    active: set[str] = set()
    visited: set[str] = set()
    cyclic: set[str] = set()

    def visit(node: str) -> None:
        if node in active:
            start = visiting.index(node)
            cyclic.update(visiting[start:])
            return
        if node in visited:
            return
        active.add(node)
        visiting.append(node)
        for dependency in graph.get(node, ()):
            visit(dependency)
            if dependency in cyclic:
                cyclic.add(node)
        visiting.pop()
        active.remove(node)
        visited.add(node)

    for node in graph:
        visit(node)
    return cyclic
