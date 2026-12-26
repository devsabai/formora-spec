"""Semantic validation for Spreadsheet 1.0 identity, data, and references."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import re
import unicodedata
import uuid

SP = "{urn:formora:spreadsheet:1}"


def _key(value: str | None) -> str:
    return unicodedata.normalize("NFC", value or "").casefold()


def _valid_uuid4(value: str | None) -> bool:
    try:
        parsed = uuid.UUID(value or "")
        return parsed.version == 4 and str(parsed) == (value or "").lower()
    except (ValueError, AttributeError):
        return False


def _valid_value(field, raw: str | None, enum_options: set[str]) -> bool:
    value = raw or ""
    kind = field.get("type")
    if kind == "text":
        return True
    if kind == "integer":
        return re.fullmatch(r"-?(0|[1-9][0-9]*)", value) is not None
    if kind == "decimal":
        try:
            return Decimal(value).is_finite()
        except InvalidOperation:
            return False
    if kind == "boolean":
        return value in {"true", "false"}
    if kind == "date":
        try:
            return date.fromisoformat(value).isoformat() == value
        except ValueError:
            return False
    if kind == "date-time":
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return parsed.tzinfo is not None
        except ValueError:
            return False
    if kind == "enum":
        return value in enum_options
    return True


def _format_diagnostics(format_node, field, owner_label):
    errors = []
    if format_node is None:
        return errors
    allowed = {"start", "center", "end"}
    if format_node.get("horizontal-align") is not None and format_node.get("horizontal-align") not in allowed:
        errors.append(("SHEET-SPREADSHEET-029", f"{owner_label} horizontal-align is invalid."))
    if format_node.get("vertical-align") is not None and format_node.get("vertical-align") not in {"top", "middle", "bottom"}:
        errors.append(("SHEET-SPREADSHEET-029", f"{owner_label} vertical-align is invalid."))
    for name in ("wrap", "bold", "italic", "number-grouping"):
        if format_node.get(name) is not None and format_node.get(name) not in {"true", "false"}:
            errors.append(("SHEET-SPREADSHEET-029", f"{owner_label} {name} must be true or false."))
    width = format_node.get("width")
    if width is not None and (not width.isdigit() or int(width) < 1 or int(width) > 2000):
        errors.append(("SHEET-SPREADSHEET-029", f"{owner_label} width must be an integer from 1 through 2000."))
    for color_name in ("text-color", "background-color"):
        color = format_node.get(color_name)
        if color is not None and re.fullmatch(r"#[0-9A-Fa-f]{6}", color) is None:
            errors.append(("SHEET-SPREADSHEET-029", f"{owner_label} {color_name} must use #RRGGBB."))
    number_decimals = format_node.get("number-decimals")
    if number_decimals is not None:
        if field.get("type") not in {"integer", "decimal"} or not number_decimals.isdigit() or int(number_decimals) > 10:
            errors.append(("SHEET-SPREADSHEET-031", f"{owner_label} number-decimals is only valid for integer/decimal Fields and must be 0 through 10."))
    date_pattern = format_node.get("date-pattern")
    if date_pattern is not None:
        if field.get("type") not in {"date", "date-time"} or date_pattern not in {"iso", "dmy-slash", "mdy-slash", "d-mmm-yyyy", "mmm-d-yyyy"}:
            errors.append(("SHEET-SPREADSHEET-030", f"{owner_label} date-pattern is invalid for this Field type."))
    return errors


def validate_spreadsheet_semantics(root):
    diagnostics = []
    if root.tag != f"{SP}spreadsheet":
        return diagnostics
    all_ids = [node.get("id") for node in root.iter() if node.get("id") is not None and node.tag != f"{SP}option"]
    for value in all_ids:
        if not _valid_uuid4(value):
            diagnostics.append(("SHEET-SPREADSHEET-026", f"Addressable ID {value!r} is not a canonical UUID v4."))
            break

    sheets_node = root.find(f"{SP}sheets")
    if sheets_node is None:
        return diagnostics
    sheets = sheets_node.findall(f"{SP}sheet")
    sheet_by_id = {sheet.get("id"): sheet for sheet in sheets if sheet.get("id")}
    sheet_names = [_key(sheet.get("name")) for sheet in sheets]
    if len(sheet_names) != len(set(sheet_names)):
        diagnostics.append(("SHEET-SPREADSHEET-019", "Sheet names must be unique after Unicode normalization and case folding."))

    for sheet in sheets:
        schema = sheet.find(f"{SP}schema")
        data = sheet.find(f"{SP}data")
        views = sheet.find(f"{SP}views")
        if schema is None:
            continue
        tables = schema.findall(f"{SP}table")
        table_by_id = {table.get("id"): table for table in tables if table.get("id")}
        table_names = [_key(table.get("name")) for table in tables]
        if len(table_names) != len(set(table_names)):
            diagnostics.append(("SHEET-SPREADSHEET-020", f"Table names in Sheet {sheet.get('id')} are not unique."))
        for table in tables:
            fields = table.findall(f"{SP}field")
            field_by_id = {field.get("id"): field for field in fields if field.get("id")}
            field_names = [_key(field.get("name")) for field in fields]
            if len(field_names) != len(set(field_names)):
                diagnostics.append(("SHEET-SPREADSHEET-021", f"Field names in Table {table.get('id')} are not unique."))
            for field in fields:
                if field.get("computed") not in {None, "true", "false"}:
                    diagnostics.append(("SHEET-FORMULA-008", f"Field {field.get('id')} computed must be true or false."))
                field_formats = field.findall(f"{SP}format")
                if len(field_formats) > 1:
                    diagnostics.append(("SHEET-SPREADSHEET-029", f"Field {field.get('id')} may contain at most one format element."))
                if field_formats:
                    diagnostics.extend(_format_diagnostics(field_formats[0], field, f"Field {field.get('id')}"))
                options = field.find(f"{SP}options")
                if options is not None:
                    option_ids = [option.get("id") for option in options.findall(f"{SP}option")]
                    if any(not item for item in option_ids) or len(option_ids) != len(set(option_ids)):
                        diagnostics.append(("SHEET-SPREADSHEET-027", f"Enum option IDs in Field {field.get('id')} must be present and unique."))

        table_data_items = data.findall(f"{SP}table-data") if data is not None else []
        table_data_refs = [item.get("table-ref") for item in table_data_items]
        if len(table_data_refs) != len(set(table_data_refs)) or set(table_data_refs) != set(table_by_id):
            diagnostics.append(("SHEET-SPREADSHEET-023", f"Sheet {sheet.get('id')} table-data entries must match each declared Table exactly once."))

        records_by_table = {}
        for table_data in table_data_items:
            table_id = table_data.get("table-ref")
            table = table_by_id.get(table_id)
            if table is None:
                continue
            fields = {field.get("id"): field for field in table.findall(f"{SP}field") if field.get("id")}
            records = table_data.findall(f"{SP}record")
            record_ids = [record.get("id") for record in records]
            if len(record_ids) != len(set(record_ids)):
                diagnostics.append(("SHEET-SPREADSHEET-022", f"Record IDs in Table {table_id} are duplicated."))
            records_by_table[table_id] = set(record_ids)
            for record in records:
                values = record.findall(f"{SP}value")
                field_refs = [value.get("field-ref") for value in values]
                if len(field_refs) != len(set(field_refs)) or any(ref not in fields for ref in field_refs):
                    diagnostics.append(("SHEET-SPREADSHEET-024", f"Record {record.get('id')} contains duplicate or unresolved field-ref values."))
                    continue
                for value in values:
                    field = fields[value.get("field-ref")]
                    option_node = field.find(f"{SP}options")
                    option_ids = {option.get("id") for option in option_node.findall(f"{SP}option")} if option_node is not None else set()
                    formula = value.find(f"{SP}formula")
                    cached = value.find(f"{SP}cached-value")
                    if formula is not None:
                        formula_source = (formula.text or "").strip()
                        if "!" in formula_source:
                            for match in re.finditer(r"(?:'((?:[^']|'')+)'|([A-Za-z_][A-Za-z0-9_.]*))!", formula_source):
                                target_name = (match.group(1) or match.group(2) or "").replace("''", "'")
                                target_sheet = next((item for item in sheets if _key(item.get("name")) == _key(target_name)), None)
                                if target_sheet is None or not target_sheet.get("formula-view-ref"):
                                    diagnostics.append(("SHEET-FORMULA-015", f"Cross-Sheet formula target {target_name!r} is missing or has no formula-view-ref."))
                        if field.get("computed") != "true":
                            diagnostics.append(("SHEET-FORMULA-009", f"Formula in Field {field.get('id')} requires computed=true."))
                        if not (formula.text or "").strip().startswith("="):
                            diagnostics.append(("SHEET-FORMULA-010", "Formula source must begin with '='."))
                        if value.text and value.text.strip():
                            diagnostics.append(("SHEET-FORMULA-011", "Formula Value cannot also contain a literal value."))
                        if len(value.findall(f"{SP}formula")) != 1 or len(value.findall(f"{SP}cached-value")) > 1:
                            diagnostics.append(("SHEET-FORMULA-012", "Formula Value must contain one formula and at most one cached result."))
                    elif cached is not None:
                        diagnostics.append(("SHEET-FORMULA-013", "cached-value is valid only with a formula."))
                    elif not _valid_value(field, value.text, option_ids):
                        diagnostics.append(("SHEET-SPREADSHEET-028", f"Value for Field {field.get('id')} does not match type {field.get('type')!r}."))
                    value_formats = value.findall(f"{SP}format")
                    if len(value_formats) > 1:
                        diagnostics.append(("SHEET-SPREADSHEET-029", f"Value in Record {record.get('id')} may contain at most one format element."))
                    if value_formats:
                        diagnostics.extend(_format_diagnostics(value_formats[0], field, f"Value in Record {record.get('id')}"))

        if views is not None:
            for view in views.findall(f"{SP}view"):
                if view.get("table-ref") not in table_by_id:
                    diagnostics.append(("SHEET-SPREADSHEET-025", f"View {view.get('id')} table-ref does not resolve in its Sheet."))
        formula_view_ref = sheet.get("formula-view-ref")
        if formula_view_ref:
            formula_view = None if views is None else next((v for v in views.findall(f"{SP}view") if v.get("id") == formula_view_ref and v.get("type") == "grid"), None)
            if formula_view is None:
                diagnostics.append(("SHEET-FORMULA-014", f"Sheet {sheet.get('id')} formula-view-ref must identify a Grid View in that Sheet."))

        for table in tables:
            fields = {field.get("id"): field for field in table.findall(f"{SP}field") if field.get("id")}
            for field in fields.values():
                if field.get("type") != "reference":
                    continue
                target_sheet_id = field.get("target-sheet-ref")
                target_table_id = field.get("target-table-ref")
                display_field_id = field.get("display-field-ref")
                target_sheet = sheet_by_id.get(target_sheet_id)
                if target_sheet is None:
                    diagnostics.append(("SHEET-SPREADSHEET-012", f"Reference Field {field.get('id')} target Sheet does not resolve."))
                    continue
                target_schema = target_sheet.find(f"{SP}schema")
                target_table = None if target_schema is None else next(
                    (item for item in target_schema.findall(f"{SP}table") if item.get("id") == target_table_id), None
                )
                if target_table is None:
                    diagnostics.append(("SHEET-SPREADSHEET-015", f"Reference Field {field.get('id')} target Table does not resolve."))
                    continue
                target_fields = {item.get("id") for item in target_table.findall(f"{SP}field")}
                if display_field_id not in target_fields:
                    diagnostics.append(("SHEET-SPREADSHEET-016", f"Reference Field {field.get('id')} display Field does not resolve in its target Table."))
                if field.find(f"{SP}options") is not None:
                    diagnostics.append(("SHEET-SPREADSHEET-018", f"Reference Field {field.get('id')} must derive dropdown choices from target records, not a copied options list."))
                target_data = target_sheet.find(f"{SP}data")
                target_records = set()
                if target_data is not None:
                    for table_data in target_data.findall(f"{SP}table-data"):
                        if table_data.get("table-ref") == target_table_id:
                            target_records.update(record.get("id") for record in table_data.findall(f"{SP}record") if record.get("id"))
                own_data = sheet.find(f"{SP}data")
                for table_data in (own_data.findall(f"{SP}table-data") if own_data is not None else []):
                    if table_data.get("table-ref") != table.get("id"):
                        continue
                    for record in table_data.findall(f"{SP}record"):
                        for value in record.findall(f"{SP}value"):
                            if value.get("field-ref") == field.get("id") and (value.text or "").strip() not in target_records:
                                diagnostics.append(("SHEET-SPREADSHEET-017", f"Reference value in record {record.get('id')} does not resolve to a Record in the declared target Table."))
    return diagnostics
