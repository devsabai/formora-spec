"""Semantic validation for Sheet 1.0 schema/data/formula contracts."""
from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import urlsplit

from formula_language import FormulaSyntaxError, find_circular_dependencies, parse_formula

SHEET = "{urn:formora:sheet:1}"
IDENTIFIER = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
INTEGER = re.compile(r"^-?(?:0|[1-9][0-9]*)$")
DECIMAL = re.compile(r"^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$")
DURATION = re.compile(r"^-?P(?=\d|T\d)(?:\d+Y)?(?:\d+M)?(?:\d+D)?(?:T(?:\d+H)?(?:\d+M)?(?:\d+(?:\.\d+)?S)?)?$")
EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
FORMULA_TYPES = {"integer", "decimal", "boolean", "text", "date", "time", "date-time", "duration", "currency", "percent"}


def _name(node: Any) -> str:
    tag = node.tag
    return tag[len(SHEET):] if isinstance(tag, str) and tag.startswith(SHEET) else ""


def _children(node: Any, name: str) -> list[Any]:
    return [child for child in list(node) if _name(child) == name]


def _descendants(node: Any, name: str) -> list[Any]:
    return [child for child in node.iter() if _name(child) == name]


def _norm(value: str) -> str:
    return unicodedata.normalize("NFC", value).casefold()


def _value_text(value: Any) -> str:
    return value.text or ""


def _valid_typed_value(field: Any, value: Any) -> bool:
    kind = field.get("type", "")
    text = _value_text(value)
    if value.get("nil") == "true":
        return text == "" and not any(key in value.attrib for key in ("currency-code", "target-record-ref"))
    if kind in ("text", "rich-text"):
        return True
    if kind == "integer":
        return bool(INTEGER.fullmatch(text))
    if kind in ("decimal", "percent", "currency"):
        if not DECIMAL.fullmatch(text):
            return False
        try:
            Decimal(text)
        except InvalidOperation:
            return False
        if kind == "currency":
            return bool(re.fullmatch(r"[A-Z]{3}", value.get("currency-code", "")))
        return "currency-code" not in value.attrib
    if kind == "boolean":
        return text in ("true", "false")
    if kind == "date":
        try:
            return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", text)) and date.fromisoformat(text).isoformat() == text
        except ValueError:
            return False
    if kind == "time":
        try:
            parsed = time.fromisoformat(text)
            return parsed.tzinfo is None and bool(re.fullmatch(r"\d{2}:\d{2}:\d{2}(?:\.\d+)?", text))
        except ValueError:
            return False
    if kind == "date-time":
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", text):
            return False
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
            return parsed.tzinfo is not None and parsed.utcoffset() is not None
        except ValueError:
            return False
    if kind == "duration":
        return bool(DURATION.fullmatch(text))
    if kind == "enum":
        options = {item.get("id") for item in _descendants(field, "option")}
        return text in options
    if kind == "reference":
        return not text and bool(value.get("target-record-ref"))
    if kind == "attachment-ref":
        path = PurePosixPath(text)
        return (text.startswith("assets/") and not path.is_absolute() and "\\" not in text
                and ":" not in text and "?" not in text and "#" not in text
                and all(part not in ("", ".", "..") for part in text.split("/")))
    if kind == "url":
        parsed = urlsplit(text)
        return parsed.scheme in ("https", "http", "mailto") and bool(parsed.netloc or parsed.path)
    if kind == "email":
        return bool(EMAIL.fullmatch(text))
    return False


def _formula_nodes(ast: tuple):
    if not isinstance(ast, tuple):
        return
    if ast and isinstance(ast[0], str) and ast[0] in {"literal", "field", "table", "name", "call", "unary", "binary"}:
        yield ast
        for child in ast[1:]:
            yield from _formula_nodes(child)
    else:
        for child in ast:
            yield from _formula_nodes(child)


def validate_sheet_semantics(root: Any) -> list[tuple[str, str]]:
    errors: list[tuple[str, str]] = []

    def add(code: str, message: str) -> None:
        item = (code, message)
        if item not in errors:
            errors.append(item)

    if _name(root) != "sheet":
        return [("SHEET-ROOT-001", "Semantic Sheet validator requires a Sheet root.")]

    schemas = _children(root, "schema")
    datas = _children(root, "data")
    views_containers = _children(root, "views")
    if len(schemas) != 1 or len(datas) != 1 or len(views_containers) != 1:
        add("SHEET-ROOT-002", "Sheet requires exactly one schema, data, and views container.")
        return errors
    schema, data, views_container = schemas[0], datas[0], views_containers[0]
    tables = _children(schema, "table")
    table_by_id = {item.get("id"): item for item in tables if item.get("id")}
    table_names: dict[str, Any] = {}
    table_formula_names: dict[str, Any] = {}
    fields_by_table: dict[str, dict[str, Any]] = {}
    field_by_id: dict[str, tuple[str, Any]] = {}
    all_ids: dict[str, Any] = {}

    for node in root.iter():
        if _name(node) == "option":
            continue
        object_id = node.get("id")
        if object_id:
            if object_id in all_ids:
                add("SHEET-ID-001", f"Duplicate Sheet object id {object_id!r}.")
            else:
                all_ids[object_id] = node

    for table in tables:
        table_id, display_name = table.get("id", ""), table.get("name", "")
        normalized = _norm(display_name)
        if normalized in table_names:
            add("SHEET-SCHEMA-006", f"Duplicate Table name after Unicode normalization: {display_name!r}.")
        table_names[normalized] = table
        formula_name = table.get("formula-name") or display_name
        if not IDENTIFIER.fullmatch(formula_name):
            add("SHEET-SCHEMA-006", f"Table {display_name!r} requires a valid formula-name identifier.")
        formula_key = formula_name.casefold()
        if formula_key in table_formula_names:
            add("SHEET-SCHEMA-006", f"Duplicate Table formula-name {formula_name!r}.")
        table_formula_names[formula_key] = table
        field_map: dict[str, Any] = {}
        field_names: set[str] = set()
        for field in _children(table, "field"):
            field_id, field_name = field.get("id", ""), field.get("name", "")
            field_key = _norm(field_name)
            if field_key in field_names:
                add("SHEET-SCHEMA-006", f"Duplicate Field name in Table {display_name!r}: {field_name!r}.")
            field_names.add(field_key)
            if field_id in field_map:
                add("SHEET-ID-001", f"Duplicate Field id {field_id!r} in Table.")
            field_map[field_id] = field
            field_by_id[field_id] = (table_id, field)
        fields_by_table[table_id] = field_map
        if not field_map:
            add("SHEET-SCHEMA-003", f"Table {display_name!r} must define at least one Field.")

    table_data_items = _children(data, "table-data")
    table_data_by_id: dict[str, Any] = {}
    for item in table_data_items:
        table_ref = item.get("table-ref", "")
        if table_ref not in table_by_id:
            add("SHEET-DATA-002", f"table-ref {table_ref!r} does not resolve.")
        if table_ref in table_data_by_id:
            add("SHEET-DATA-005", f"Duplicate table-data for Table {table_ref!r}.")
        table_data_by_id[table_ref] = item
    if len(table_data_items) != len(tables) or set(table_data_by_id) != set(table_by_id):
        add("SHEET-DATA-001", "Sheet data must contain exactly one table-data for every declared Table.")

    records_by_table: dict[str, dict[str, Any]] = {}
    for table_id, table_data in table_data_by_id.items():
        records = _children(table_data, "record")
        record_map: dict[str, Any] = {}
        for record in records:
            record_id = record.get("id", "")
            if record_id in record_map:
                add("SHEET-ID-001", f"Duplicate Record id {record_id!r} in Table.")
            record_map[record_id] = record
        records_by_table[table_id] = record_map

    formula_asts: dict[str, tuple] = {}
    formula_fields: dict[str, Any] = {}
    for table_id, field_map in fields_by_table.items():
        for field_id, field in field_map.items():
            formula = field.get("formula")
            if formula is None:
                continue
            formula_fields[field_id] = field
            try:
                ast = parse_formula(formula)
                formula_asts[field_id] = ast
            except FormulaSyntaxError as exc:
                add("SHEET-FORMULA-001", f"Formula on Field {field_id!r} is invalid: {exc}")
            for table_data in [table_data_by_id.get(table_id)]:
                if table_data is None:
                    continue
                for record in _children(table_data, "record"):
                    if any(value.get("field-ref") == field_id for value in _children(record, "value")):
                        add("SHEET-FORMULA-006", f"Calculated Field {field_id!r} contains a stored value.")

    for table_id, table_data in table_data_by_id.items():
        field_map = fields_by_table.get(table_id, {})
        for record in _children(table_data, "record"):
            values_by_field: dict[str, Any] = {}
            for value in _children(record, "value"):
                field_ref = value.get("field-ref", "")
                if not field_ref:
                    add("SHEET-DATA-003", "Every value must identify its Field by field-ref.")
                    continue
                field = field_map.get(field_ref)
                if field is None:
                    add("SHEET-DATA-004", f"Value field-ref {field_ref!r} does not resolve in its Table.")
                    continue
                if field_ref in values_by_field:
                    add("SHEET-DATA-006", f"Record contains duplicate values for Field {field_ref!r}.")
                values_by_field[field_ref] = value
                if field.get("formula") is not None:
                    add("SHEET-FORMULA-006", f"Calculated Field {field_ref!r} contains a stored value.")
                elif not _valid_typed_value(field, value):
                    add("SHEET-DATA-007", f"Value for Field {field_ref!r} is invalid for type {field.get('type')!r}.")

                if field.get("type") == "reference" and value.get("nil") != "true":
                    target_table = field.get("target-table-ref", "")
                    target_record = value.get("target-record-ref", "")
                    if target_table not in records_by_table or target_record not in records_by_table.get(target_table, {}):
                        add("SHEET-DATA-010", f"Reference target {target_record!r} does not resolve in Table {target_table!r}.")

            for field_id, field in field_map.items():
                if field.get("required") == "true" and field.get("formula") is None:
                    value = values_by_field.get(field_id)
                    if value is None or value.get("nil") == "true" or (
                        field.get("type") in ("text", "rich-text") and not _value_text(value).strip()
                    ):
                        add("SHEET-DATA-008", f"Required Field {field_id!r} is absent or blank.")

    for table_id, field_map in fields_by_table.items():
        for field_id, field in field_map.items():
            if field.get("unique") != "true" or field.get("formula") is not None:
                continue
            seen: set[tuple[str, str]] = set()
            table_data = table_data_by_id.get(table_id)
            for record in _children(table_data, "record") if table_data is not None else []:
                value = next((item for item in _children(record, "value") if item.get("field-ref") == field_id), None)
                if value is None or value.get("nil") == "true":
                    continue
                text = _value_text(value)
                kind = field.get("type", "")
                if kind in ("integer", "decimal", "percent"):
                    key = str(Decimal(text))
                elif kind == "currency":
                    key = str(Decimal(text)) + ":" + value.get("currency-code", "")
                elif kind in ("text", "rich-text"):
                    key = unicodedata.normalize("NFC", text)
                else:
                    key = text
                if (kind, key) in seen:
                    add("SHEET-DATA-009", f"Unique Field {field_id!r} contains duplicate non-Blank values.")
                seen.add((kind, key))

    # Formula references are validated against the schema and expanded to record-level dependencies.
    named_ranges = {}
    references = _children(root, "references")
    if references:
        for named_range in _children(references[0], "named-range"):
            range_name = (named_range.get("formula-name") or named_range.get("name") or "").casefold()
            if range_name:
                if not IDENTIFIER.fullmatch(range_name):
                    add("SHEET-SCHEMA-006", f"Named range formula-name {range_name!r} is not a valid identifier.")
                if range_name in named_ranges:
                    add("SHEET-SCHEMA-006", f"Duplicate named-range formula-name {range_name!r}.")
                named_ranges[range_name] = named_range
            members = _children(named_range, "member")
            if not members:
                add("SHEET-FORMULA-004", f"Named range {range_name!r} must contain at least one member.")
            for member in members:
                target_table = member.get("table-ref", "")
                target_field = member.get("field-ref", "")
                if target_table not in table_by_id or target_field not in fields_by_table.get(target_table, {}):
                    add("SHEET-FORMULA-003", f"Named range {range_name!r} contains an unresolved Table/Field member.")
                elif member.get("record-ref") and member.get("record-ref") not in records_by_table.get(target_table, {}):
                    add("SHEET-FORMULA-003", f"Named range {range_name!r} contains an unresolved Record member.")

    graph: dict[str, list[str]] = {}
    node_for: dict[tuple[str, str, str], str] = {}
    for table_id, records in records_by_table.items():
        for record_id in records:
            for field_id, field in fields_by_table.get(table_id, {}).items():
                if field.get("formula") is not None:
                    node = f"{table_id}/{record_id}/{field_id}"
                    node_for[(table_id, record_id, field_id)] = node
                    graph[node] = []

    for table_id, field_map in fields_by_table.items():
        for field_id, ast in formula_asts.items():
            owner_table = field_by_id[field_id][0]
            if owner_table != table_id:
                continue
            for record_id in records_by_table.get(table_id, {}):
                source_node = node_for.get((table_id, record_id, field_id))
                if source_node is None:
                    continue
                for part in _formula_nodes(ast):
                    if part[0] == "field":
                        target_field = part[1]
                        if target_field not in field_map:
                            add("SHEET-FORMULA-002", f"Formula Field reference {target_field!r} does not resolve in its Table.")
                        elif target_field in formula_fields:
                            dependency = node_for.get((table_id, record_id, target_field))
                            if dependency:
                                graph[source_node].append(dependency)
                    elif part[0] == "table":
                        target_table = table_formula_names.get(part[1].casefold())
                        if target_table is None:
                            add("SHEET-FORMULA-003", f"Formula Table reference {part[1]!r} does not resolve.")
                            continue
                        target_table_id = target_table.get("id", "")
                        target_field = fields_by_table.get(target_table_id, {}).get(part[2])
                        if target_field is None:
                            add("SHEET-FORMULA-003", f"Formula Table Field reference {part[2]!r} does not resolve.")
                        elif target_field.get("formula") is not None:
                            for target_record_id in records_by_table.get(target_table_id, {}):
                                dependency = node_for.get((target_table_id, target_record_id, part[2]))
                                if dependency:
                                    graph[source_node].append(dependency)
                    elif part[0] == "name":
                        named_range = named_ranges.get(part[1].casefold())
                        if named_range is None:
                            add("SHEET-FORMULA-004", f"Named range {part[1]!r} does not resolve.")
                        else:
                            for member in _children(named_range, "member"):
                                target_table_id = member.get("table-ref", "")
                                target_field_id = member.get("field-ref", "")
                                target_field = fields_by_table.get(target_table_id, {}).get(target_field_id)
                                if target_field is None or target_field.get("formula") is None:
                                    continue
                                member_records = ([member.get("record-ref")] if member.get("record-ref")
                                                  else list(records_by_table.get(target_table_id, {})))
                                for target_record_id in member_records:
                                    dependency = node_for.get((target_table_id, target_record_id, target_field_id))
                                    if dependency:
                                        graph[source_node].append(dependency)

    for node in find_circular_dependencies(graph):
        add("SHEET-FORMULA-005", f"Formula dependency cycle affects {node!r}.")

    views = _children(views_container, "view")
    types = [view.get("type", "") for view in views]
    if types.count("grid") != 1:
        add("SHEET-VIEW-001", "Exactly one Grid view is required.")
    if any(view_type not in ("grid", "kanban", "gantt") for view_type in types):
        add("SHEET-VIEW-002", "Only Grid, Kanban, and Gantt views are supported.")
    if len(types) != len(set(types)):
        add("SHEET-VIEW-003", "A built-in view type occurs more than once.")
    default_view = root.get("default-view", "grid")
    if types.count(default_view) != 1:
        add("SHEET-VIEW-005", f"Default view {default_view!r} does not resolve to exactly one view.")
    for view in views:
        if view.get("table-ref") not in table_by_id:
            add("SHEET-VIEW-004", f"View table-ref {view.get('table-ref')!r} does not resolve.")

    return errors
