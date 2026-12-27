"""Reference cleanup semantics for Formora Collaboration Extension 1.0."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from lxml import etree

NS = {'collab': 'urn:formora:collaboration:1'}
RESOLVED = {'accepted', 'rejected'}


class CleanupError(ValueError):
    """Raised when a cleanup request violates the safe purge contract.

    ``report`` describes blocked IDs; no candidate tree is committed.
    """
    def __init__(self, message: str, report: dict | None = None):
        super().__init__(message)
        self.report = report or {
            'requested': None, 'eligible': 0, 'removed': 0, 'skipped': 0,
            'blocked': 0, 'removed_ids': [], 'skipped_ids': [],
            'blocked_ids': [], 'changed': False,
        }


def cleanup_suggestions(root: etree._Element, *, suggestion_ids: list[str] | None = None,
                        archived_only: bool = False, allow_pending: bool = False,
                        destructive_confirmation: bool = False) -> tuple[etree._Element, dict]:
    """Return a cleaned copy and a deterministic report; never mutate *root*.

    Pending proposals are protected unless both allow_pending and explicit
    destructive_confirmation are true. Any blocked Pending request aborts the
    whole operation before a candidate tree is produced.
    """
    if etree.QName(root).namespace != NS['collab'] or etree.QName(root).localname != 'collaboration':
        raise CleanupError('root must be collab:collaboration')
    source = root.xpath('./collab:suggestion', namespaces=NS)
    by_id = {node.get('id'): node for node in source}
    if len(by_id) != len(source):
        raise CleanupError('duplicate suggestion IDs prevent safe cleanup')
    requested = list(dict.fromkeys(suggestion_ids)) if suggestion_ids is not None else None
    selected = [by_id[x] for x in requested if x in by_id] if requested is not None else source
    pending = [n.get('id') for n in selected if n.get('status') == 'pending'] if requested is not None else []
    if pending and not (allow_pending and destructive_confirmation):
        report = {
            'requested': len(requested), 'eligible': 0, 'removed': 0, 'skipped': 0,
            'blocked': len(pending), 'removed_ids': [], 'skipped_ids': [],
            'blocked_ids': [{'id': sid, 'reason': 'pending-requires-destructive-confirmation'} for sid in pending],
            'changed': False,
        }
        raise CleanupError('Pending suggestions require explicit destructive confirmation: ' + ','.join(pending), report)

    candidate = deepcopy(root)
    candidate_by_id = {n.get('id'): n for n in candidate.xpath('./collab:suggestion', namespaces=NS)}
    removed, skipped = [], []
    for node in selected:
        sid = node.get('id')
        status = node.get('status')
        archived = node.get('archived', 'false') in ('true', '1')
        eligible = status in RESOLVED and (not archived_only or archived)
        if status == 'pending':
            eligible = allow_pending and destructive_confirmation
        if eligible:
            target = candidate_by_id.get(sid)
            if target is not None:
                target.getparent().remove(target)
                removed.append(sid)
        else:
            skipped.append({'id': sid, 'reason': 'not-resolved' if status not in RESOLVED else 'not-archived'})
    unknown = [sid for sid in requested or [] if sid not in by_id]
    skipped.extend({'id': sid, 'reason': 'not-found'} for sid in unknown)
    report = {
        'requested': len(requested) if requested is not None else None,
        'eligible': len(removed), 'removed': len(removed), 'skipped': len(skipped),
        'blocked': 0, 'removed_ids': removed, 'skipped_ids': skipped,
        'blocked_ids': [], 'changed': bool(removed),
    }
    return candidate, report
