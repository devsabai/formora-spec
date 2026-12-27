"""Executable reference semantics used by Collaboration conformance vectors.

This is a specification test adapter, not an Application implementation.
It applies operations to a copy and returns a candidate only after all checks pass.
"""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
from lxml import etree
from collaboration_semantics import cleanup_suggestions

CORE = 'urn:formora:core:1'
DOC = 'urn:formora:document:1'
SP = 'urn:formora:spreadsheet:1'
COL = 'urn:formora:collaboration:1'
NS = {'core': CORE, 'doc': DOC, 'd': DOC, 'sp': SP, 'collab': COL}


class CollaborationConflict(ValueError):
    pass


def digest(node) -> str:
    return sha256(etree.tostring(node, method='c14n', with_comments=False)).hexdigest()


def collaboration(root):
    matches = root.xpath('./collab:collaboration', namespaces=NS)
    if len(matches) != 1:
        raise ValueError('expected exactly one Collaboration payload')
    return matches[0]


def target(root, suggestion):
    kind = suggestion.get('target-kind')
    if kind.startswith('document-'):
        found = root.xpath('.//*[@id=$id]', id=suggestion.get('target-id'))
        found = [n for n in found if etree.QName(n).namespace == DOC]
        if len(found) != 1:
            raise CollaborationConflict('Document target is missing or ambiguous')
        return found[0]
    if kind in {'spreadsheet-cell', 'spreadsheet-record'}:
        if kind == 'spreadsheet-cell':
            sheet_id, record_id = suggestion.get('sheet-id'), suggestion.get('record-id')
        else:
            record_id = suggestion.get('target-id')
            sheet_id = None
        records = root.xpath('.//sp:record[@id=$id]', namespaces=NS, id=record_id)
        if len(records) != 1:
            raise CollaborationConflict('Spreadsheet Record target is missing or ambiguous')
        record = records[0]
        sheet = record
        while sheet is not None and sheet.tag != f'{{{SP}}}sheet': sheet = sheet.getparent()
        if sheet is None or (sheet_id is not None and sheet.get('id') != sheet_id):
            raise CollaborationConflict('Spreadsheet Record does not belong to the identified Sheet')
        table_data = record.getparent()
        table_id = table_data.get('table-ref') if table_data is not None else None
        tables = sheet.xpath('./sp:schema/sp:table[@id=$id]', namespaces=NS, id=table_id)
        if len(tables) != 1:
            raise CollaborationConflict('Spreadsheet Record Table is missing or ambiguous')
        field_id = suggestion.get('field-id')
        fields = tables[0].xpath('./sp:field[@id=$id]', namespaces=NS, id=field_id)
        if kind == 'spreadsheet-cell':
            if len(fields) != 1: raise CollaborationConflict('Spreadsheet cell Field does not belong to the Record Table')
            values = record.xpath('./sp:value[@field-ref=$id]', namespaces=NS, id=field_id)
            if len(values) != 1: raise CollaborationConflict('Spreadsheet cell target is missing or ambiguous')
            return values[0]
        if len(fields) != 1: raise CollaborationConflict('Spreadsheet Insert Field does not belong to the Record Table')
        if record.xpath('./sp:value[@field-ref=$id]', namespaces=NS, id=field_id):
            raise ValueError('Spreadsheet Insert target Field already has a value in this Record')
        return record
    raise ValueError(f'unsupported conformance target kind: {kind}')


def suggest(root, *, suggestion_id, target_kind, target_id=None, sheet_id=None,
            record_id=None, field_id=None, action, payload=None, author='agent:test'):
    """Create a Pending suggestion and return a new root; canonical bytes stay fixed."""
    candidate = deepcopy(root)
    collab = collaboration(candidate)
    if collab.xpath('./collab:suggestion[@id=$id]', namespaces=NS, id=suggestion_id):
        raise ValueError('duplicate suggestion ID')
    suggestion = etree.SubElement(collab, f'{{{COL}}}suggestion', {
        'id': suggestion_id, 'status': 'pending', 'created-at': '2026-12-28T12:00:00Z',
        'author': author, 'target-kind': target_kind,
        'snapshot-sha256': '0'*64,
    })
    if target_id is not None: suggestion.set('target-id', target_id)
    if sheet_id is not None: suggestion.set('sheet-id', sheet_id)
    if record_id is not None: suggestion.set('record-id', record_id)
    if field_id is not None: suggestion.set('field-id', field_id)
    operation = etree.SubElement(suggestion, f'{{{COL}}}operation', action=action)
    if payload is not None: operation.append(deepcopy(payload))
    resolved = target(candidate, suggestion)
    if target_kind == 'document-text-range' and (etree.QName(resolved).localname not in {'paragraph','heading'} or len(resolved)):
        raise ValueError('Document text-range target must be a plain-text Paragraph or Heading')
    if target_kind == 'document-node' and action == 'insert' and etree.QName(resolved).localname != 'section':
        raise ValueError('Document Insert parent target must be a Section')
    if target_kind == 'document-node' and action == 'insert':
        if payload is None or payload.tag != f'{{{COL}}}content' or len(payload) != 1:
            raise ValueError('Document Insert requires one collab:content payload')
        proposed_id = payload.get('proposed-id')
        if len(payload[0]) or payload[0].get('id') is not None:
            raise ValueError('Document Insert proposal block must not carry a canonical id or nested content in this minimal profile')
        if candidate.xpath('.//*[@id=$id]', id=proposed_id):
            raise ValueError('Document Insert proposed-id is already in use')
    suggestion.set('snapshot-sha256', digest(resolved))
    return candidate


def _apply_document(candidate, suggestion, operation, resolved):
    action = operation.get('action')
    payload = operation[0] if len(operation) else None
    if action == 'insert':
        section = resolved
        body = section.find(f'{{{DOC}}}body')
        block = None if payload is None else payload[0] if len(payload) else None
        if body is None or block is None or etree.QName(block).namespace != DOC:
            raise ValueError('Document Insert requires a Document block payload and Section target')
        inserted = deepcopy(block)
        proposed_id = payload.get('proposed-id')
        if proposed_id: inserted.set('id', proposed_id)
        body.append(inserted)
    elif action == 'delete':
        parent = resolved.getparent()
        if parent is None: raise ValueError('cannot delete Document root')
        parent.remove(resolved)
    elif action == 'replace':
        if payload is None or payload.tag != f'{{{COL}}}text': raise ValueError('Document Replace requires collab:text')
        if operation.get('start') is not None or operation.get('end') is not None:
            try: start, end = int(operation.get('start')), int(operation.get('end'))
            except (TypeError, ValueError): raise ValueError('text-range offsets must be integers')
            original = resolved.text or ''
            if start < 0 or end < start or end > len(original) or len(resolved):
                raise ValueError('text-range offsets are invalid or target is not a plain text node')
            resolved.text = original[:start] + (payload.text or '') + original[end:]
        else:
            for child in list(resolved): resolved.remove(child)
            resolved.text = payload.text or ''
    elif action == 'format':
        if payload is None or payload.tag != f'{{{COL}}}format': raise ValueError('Document Format requires collab:format')
        fmt = resolved.find(f'{{{DOC}}}format')
        if fmt is None: fmt = etree.SubElement(resolved, f'{{{DOC}}}format')
        for key, value in payload.attrib.items(): fmt.set(key, value)
    else: raise ValueError(f'unsupported action: {action}')


def _apply_spreadsheet(candidate, suggestion, operation, resolved):
    action = operation.get('action')
    payload = operation[0] if len(operation) else None
    if action == 'insert':
        if payload is None or payload.tag != f'{{{COL}}}value': raise ValueError('Spreadsheet Insert requires collab:value')
        value = etree.SubElement(resolved, f'{{{SP}}}value', {'field-ref': suggestion.get('field-id')})
        value.text = payload.text or ''
    elif action == 'delete':
        parent = resolved.getparent()
        if parent is None: raise ValueError('cannot delete Spreadsheet root')
        parent.remove(resolved)
    elif action == 'replace':
        if payload is None or payload.tag != f'{{{COL}}}value': raise ValueError('Spreadsheet Replace requires collab:value')
        resolved.text = payload.text or ''
        for child in list(resolved): resolved.remove(child)
    elif action == 'format':
        if payload is None or payload.tag != f'{{{COL}}}format': raise ValueError('Spreadsheet Format requires collab:format')
        fmt = resolved.find(f'{{{SP}}}format')
        if fmt is None: fmt = etree.SubElement(resolved, f'{{{SP}}}format')
        for key, value in payload.attrib.items(): fmt.set(key, value)
    else: raise ValueError(f'unsupported action: {action}')


def accept(root, suggestion_id, *, before_commit=None):
    """Apply to a deep copy; stale target or injected commit failure leaves input intact."""
    candidate = deepcopy(root)
    collab = collaboration(candidate)
    matches = collab.xpath('./collab:suggestion[@id=$id]', namespaces=NS, id=suggestion_id)
    if len(matches) != 1: raise ValueError('suggestion missing or ambiguous')
    suggestion = matches[0]
    if suggestion.get('status') != 'pending': raise ValueError('only Pending suggestions can be accepted')
    resolved = target(candidate, suggestion)
    if digest(resolved) != suggestion.get('snapshot-sha256'):
        raise CollaborationConflict('target snapshot is stale')
    operation = suggestion.find('collab:operation', NS)
    if operation is None: raise ValueError('operation missing')
    action = operation.get('action')
    payload_count = len(operation)
    if action == 'delete' and payload_count != 0: raise ValueError('Delete MUST NOT carry a payload')
    if action in {'insert', 'replace', 'format'} and payload_count != 1: raise ValueError('Insert/Replace/Format MUST carry exactly one payload')
    if action not in {'insert', 'delete', 'replace', 'format'}: raise ValueError('unsupported operation action')
    if suggestion.get('target-kind').startswith('document-'):
        if suggestion.get('target-kind') == 'document-node' and action == 'insert':
            payload = operation[0] if len(operation) else None
            proposed_id = payload.get('proposed-id') if payload is not None else None
            if not proposed_id or candidate.xpath('.//*[@id=$id]', id=proposed_id):
                raise ValueError('Document Insert proposed-id is missing or already in use')
        _apply_document(candidate, suggestion, operation, resolved)
    else:
        # Re-resolve and revalidate composite Sheet/Record/Field identity immediately before mutation.
        resolved = target(candidate, suggestion)
        _apply_spreadsheet(candidate, suggestion, operation, resolved)
    suggestion.set('status', 'accepted')
    suggestion.set('updated-at', '2026-12-28T12:01:00Z')
    if before_commit is not None: before_commit(candidate)
    return candidate


def reject(root, suggestion_id):
    candidate = deepcopy(root)
    matches = collaboration(candidate).xpath('./collab:suggestion[@id=$id]', namespaces=NS, id=suggestion_id)
    if len(matches) != 1 or matches[0].get('status') != 'pending': raise ValueError('only one Pending suggestion can be rejected')
    matches[0].set('status', 'rejected')
    matches[0].set('updated-at', '2026-12-28T12:02:00Z')
    return candidate


def archive(root, suggestion_id):
    candidate = deepcopy(root)
    matches = collaboration(candidate).xpath('./collab:suggestion[@id=$id]', namespaces=NS, id=suggestion_id)
    if len(matches) != 1 or matches[0].get('status') == 'pending': raise ValueError('only a resolved suggestion can be archived')
    matches[0].set('archived', 'true')
    matches[0].set('updated-at', '2026-12-28T12:03:00Z')
    return candidate


def purge(root, *, suggestion_ids=None, archived_only=False, allow_pending=False,
          destructive_confirmation=False, before_commit=None):
    """Purge from an owning Document/Spreadsheet root as an atomic candidate."""
    candidate = deepcopy(root)
    payload = collaboration(candidate)
    cleaned, report = cleanup_suggestions(
        payload, suggestion_ids=suggestion_ids, archived_only=archived_only,
        allow_pending=allow_pending, destructive_confirmation=destructive_confirmation)
    candidate.replace(payload, cleaned)
    if before_commit is not None:
        before_commit(candidate)
    return candidate, report
