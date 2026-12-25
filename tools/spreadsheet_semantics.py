"""Semantic validation for Spreadsheet 1.0 cross-Sheet references."""
from __future__ import annotations

SP = "{urn:formora:spreadsheet:1}"


def validate_spreadsheet_semantics(root):
    diagnostics = []
    if root.tag != f"{SP}spreadsheet":
        return diagnostics
    sheets_node = root.find(f"{SP}sheets")
    if sheets_node is None:
        return diagnostics
    sheets = {sheet.get("id"): sheet for sheet in sheets_node.findall(f"{SP}sheet") if sheet.get("id")}

    for sheet in sheets_node.findall(f"{SP}sheet"):
        tables = {}
        schema = sheet.find(f"{SP}schema")
        data = sheet.find(f"{SP}data")
        if schema is None:
            continue
        for table in schema.findall(f"{SP}table"):
            table_id = table.get("id")
            if table_id:
                tables[table_id] = table
        records_by_table = {}
        if data is not None:
            for table_data in data.findall(f"{SP}table-data"):
                table_id = table_data.get("table-ref")
                records_by_table[table_id] = {
                    record.get("id") for record in table_data.findall(f"{SP}record") if record.get("id")
                }

        for table in tables.values():
            fields = {field.get("id"): field for field in table.findall(f"{SP}field") if field.get("id")}
            for field in fields.values():
                if field.get("type") != "reference":
                    continue
                target_sheet_id = field.get("target-sheet-ref")
                target_table_id = field.get("target-table-ref")
                display_field_id = field.get("display-field-ref")
                target_sheet = sheets.get(target_sheet_id)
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
                target_records = records_by_table.get(target_table_id, set()) if target_sheet is sheet else None
                if target_sheet is not sheet:
                    target_data = target_sheet.find(f"{SP}data")
                    target_records = set()
                    if target_data is not None:
                        for table_data in target_data.findall(f"{SP}table-data"):
                            if table_data.get("table-ref") == target_table_id:
                                target_records.update(record.get("id") for record in table_data.findall(f"{SP}record") if record.get("id"))
                for table_data in (data.findall(f"{SP}table-data") if data is not None else []):
                    if table_data.get("table-ref") != table.get("id"):
                        continue
                    for record in table_data.findall(f"{SP}record"):
                        for value in record.findall(f"{SP}value"):
                            if value.get("field-ref") == field.get("id") and (value.text or "").strip() not in target_records:
                                diagnostics.append(("SHEET-SPREADSHEET-017", f"Reference value in record {record.get('id')} does not resolve to a Record in the declared target Table."))
    return diagnostics
