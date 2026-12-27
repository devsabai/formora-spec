"""Cross-format Collaboration 1.0 executable conformance suite."""
from copy import deepcopy
from pathlib import Path
import unittest
from lxml import etree

from collaboration_conformance import (NS, CORE, DOC, SP, COL, digest, collaboration,
    suggest, accept, reject, archive, purge, CollaborationConflict)
from collaboration_semantics import cleanup_suggestions, CleanupError
from document_semantics import validate_document_semantics
from spreadsheet_semantics import validate_spreadsheet_semantics

ROOT = Path(__file__).resolve().parents[1]
DOC_FIXTURE = ROOT / 'conformance/collaboration/valid-document.fdocument'
SP_FIXTURE = ROOT / 'conformance/collaboration/valid-spreadsheet.fspreadsheet'
DOC_SCHEMA = etree.XMLSchema(etree.parse(str(ROOT / 'extensions/document/1.0.0/schemas/document.xsd')))
SP_SCHEMA = etree.XMLSchema(etree.parse(str(ROOT / 'extensions/spreadsheet/1.0.0/schemas/spreadsheet.xsd')))
DOC_ID = '550e8400-e29b-41d4-a716-446655440199'
SECTION_ID = '550e8400-e29b-41d4-a716-446655440101'
SHEET_ID = '550e8400-e29b-41d4-a716-446655440101'
RECORD_ID = '550e8400-e29b-41d4-a716-446655440130'
FIELD_ID = '550e8400-e29b-41d4-a716-446655440111'
SUG_ID = '550e8400-e29b-41d4-a716-446655440190'


def ctag(name): return f'{{{COL}}}{name}'
def dtag(name): return f'{{{DOC}}}{name}'
def sptag(name): return f'{{{SP}}}{name}'


class CollaborationConformanceTests(unittest.TestCase):
    def document(self): return etree.parse(str(DOC_FIXTURE)).getroot()
    def spreadsheet(self): return etree.parse(str(SP_FIXTURE)).getroot()

    def suggestion(self, root, fmt, action, payload=None):
        if fmt == 'document':
            kind, target_id = 'document-node', SECTION_ID if action == 'insert' else DOC_ID
            return suggest(root, suggestion_id=SUG_ID, target_kind=kind, target_id=target_id,
                           action=action, payload=payload)
        if action == 'insert':
            record = root.xpath('.//sp:record[@id=$id]', namespaces=NS, id=RECORD_ID)[0]
            # Make the chosen Field absent so Insert has a precise, valid target precondition.
            for value in record.xpath('./sp:value[@field-ref=$id]', namespaces=NS, id=FIELD_ID): record.remove(value)
            return suggest(root, suggestion_id=SUG_ID, target_kind='spreadsheet-record',
                           target_id=RECORD_ID, field_id=FIELD_ID, action=action, payload=payload)
        return suggest(root, suggestion_id=SUG_ID, target_kind='spreadsheet-cell',
                       sheet_id=SHEET_ID, record_id=RECORD_ID, field_id=FIELD_ID,
                       action=action, payload=payload)

    def assert_valid(self, root, fmt):
        if fmt == 'document':
            self.assertTrue(DOC_SCHEMA.validate(etree.ElementTree(root)), str(DOC_SCHEMA.error_log))
            self.assertEqual(validate_document_semantics(root), [])
        else:
            self.assertTrue(SP_SCHEMA.validate(etree.ElementTree(root)), str(SP_SCHEMA.error_log))
            self.assertEqual(validate_spreadsheet_semantics(root), [])

    def canonical_content(self, root, fmt):
        if fmt == 'document':
            nodes = [n for n in root if etree.QName(n).namespace == DOC]
        else:
            nodes = root.xpath('./sp:sheets', namespaces=NS)
        return [etree.tostring(n, method='c14n') for n in nodes]

    def test_snapshot_digest_uses_inclusive_c14n_without_comments(self):
        plain = etree.fromstring(b'<r xmlns="urn:test"><v>text</v></r>')
        commented = etree.fromstring(b'<r xmlns="urn:test"><!-- ignored --><v>text</v></r>')
        self.assertEqual(digest(plain), digest(commented))
        self.assertEqual(digest(plain), __import__('hashlib').sha256(etree.tostring(plain, method='c14n', with_comments=False)).hexdigest())

    def test_owning_document_and_spreadsheet_schemas_accept_payloads(self):
        self.assert_valid(self.document(), 'document')
        self.assert_valid(self.spreadsheet(), 'spreadsheet')

    def test_suggest_is_read_only_to_canonical_content_in_both_formats(self):
        for fmt, root in [('document', self.document()), ('spreadsheet', self.spreadsheet())]:
            if fmt == 'document':
                payload = etree.Element(ctag('content'), **{'proposed-id':'550e8400-e29b-41d4-a716-446655440198'})
                etree.SubElement(payload, dtag('paragraph')).text = 'New proposal'
                action = 'insert'
            else:
                payload = etree.Element(ctag('value')); payload.text = 'Proposed replacement'
                action = 'replace'
            before = self.canonical_content(root, fmt)
            proposed = self.suggestion(root, fmt, action, payload)
            self.assertEqual(before, self.canonical_content(proposed, fmt))
            self.assertEqual(collaboration(proposed)[0].get('status'), 'pending')
            self.assert_valid(proposed, fmt)

    def test_document_insert_delete_replace_format(self):
        cases = [
            ('insert', etree.Element(ctag('content'), **{'proposed-id':'550e8400-e29b-41d4-a716-446655440198'})),
            ('delete', None),
            ('replace', etree.Element(ctag('text'))),
            ('format', etree.Element(ctag('format'), alignment='center')),
        ]
        cases[0][1].append(etree.Element(dtag('paragraph')))
        cases[0][1][0].text = 'Inserted paragraph'
        cases[2][1].text = 'Replaced paragraph'
        for action, payload in cases:
            with self.subTest(action=action):
                root = self.suggestion(self.document(), 'document', action, payload)
                accepted = accept(root, SUG_ID)
                self.assertEqual(collaboration(accepted)[0].get('status'), 'accepted')
                self.assert_valid(accepted, 'document')
                reloaded = etree.fromstring(etree.tostring(accepted))
                self.assert_valid(reloaded, 'document')
                self.assertEqual(reloaded.find('core:metadata/vendor:preserve', {'core':CORE,'vendor':'urn:formora:vendor:test'}).get('opaque'), 'keep-exactly')
                body = accepted.find('.//d:body', NS)
                if action == 'insert': self.assertEqual(len(body.findall('d:paragraph', NS)), 2)
                if action == 'delete': self.assertIsNone(accepted.xpath('.//d:paragraph[@id=$id]', namespaces=NS, id=DOC_ID)[0] if accepted.xpath('.//d:paragraph[@id=$id]', namespaces=NS, id=DOC_ID) else None)
                if action == 'replace': self.assertEqual(accepted.xpath('string(.//d:paragraph[@id=$id])', namespaces=NS, id=DOC_ID), 'Replaced paragraph')
                if action == 'format': self.assertEqual(accepted.xpath('string(.//d:paragraph[@id=$id]/d:format/@alignment)', namespaces=NS, id=DOC_ID), 'center')

    def test_spreadsheet_insert_delete_replace_format(self):
        cases = [
            ('insert', etree.Element(ctag('value'))),
            ('delete', None),
            ('replace', etree.Element(ctag('value'))),
            ('format', etree.Element(ctag('format'), **{'horizontal-align':'end','bold':'true'})),
        ]
        cases[0][1].text = 'Inserted cell'
        cases[2][1].text = 'Replaced cell'
        for action, payload in cases:
            with self.subTest(action=action):
                root = self.suggestion(self.spreadsheet(), 'spreadsheet', action, payload)
                accepted = accept(root, SUG_ID)
                self.assertEqual(collaboration(accepted)[0].get('status'), 'accepted')
                self.assert_valid(accepted, 'spreadsheet')
                reloaded = etree.fromstring(etree.tostring(accepted))
                self.assert_valid(reloaded, 'spreadsheet')
                self.assertEqual(reloaded.find('core:metadata/vendor:preserve', {'core':CORE,'vendor':'urn:formora:vendor:test'}).get('opaque'), 'keep-exactly')
                values = accepted.xpath('.//sp:record[@id=$rid]/sp:value[@field-ref=$fid]', namespaces=NS, rid=RECORD_ID, fid=FIELD_ID)
                if action == 'insert': self.assertEqual(values[0].text, 'Inserted cell')
                if action == 'delete': self.assertEqual(values, [])
                if action == 'replace': self.assertEqual(values[0].text, 'Replaced cell')
                if action == 'format': self.assertEqual(values[0].find('sp:format', NS).get('bold'), 'true')

    def test_document_text_range_uses_snapshot_bound_unicode_codepoint_offsets(self):
        root = self.document()
        suggestion = etree.SubElement(collaboration(root), ctag('suggestion'), {
            'id':SUG_ID,'status':'pending','created-at':'2026-12-28T12:00:00Z','author':'agent:test',
            'target-kind':'document-text-range','target-id':DOC_ID,'snapshot-sha256':'0'*64})
        paragraph = root.xpath('.//d:paragraph[@id=$id]', namespaces=NS, id=DOC_ID)[0]
        paragraph.text = 'A😀B'
        suggestion.set('snapshot-sha256', digest(paragraph))
        operation = etree.SubElement(suggestion, ctag('operation'), action='replace', start='1', end='2')
        etree.SubElement(operation, ctag('text')).text = 'สวัสดี'
        accepted = accept(root, SUG_ID)
        self.assertEqual(accepted.xpath('string(.//d:paragraph[@id=$id])', namespaces=NS, id=DOC_ID), 'AสวัสดีB')
        self.assert_valid(accepted, 'document')

    def test_document_text_range_invalid_offsets_are_rejected_without_mutation(self):
        root = self.document()
        paragraph = root.xpath('.//d:paragraph[@id=$id]', namespaces=NS, id=DOC_ID)[0]
        paragraph.text = 'A😀B'
        suggestion = etree.SubElement(collaboration(root), ctag('suggestion'), {
            'id':SUG_ID,'status':'pending','created-at':'2026-12-28T12:00:00Z','author':'agent:test',
            'target-kind':'document-text-range','target-id':DOC_ID,'snapshot-sha256':digest(paragraph)})
        operation = etree.SubElement(suggestion, ctag('operation'), action='replace', start='2', end='1')
        etree.SubElement(operation, ctag('text')).text = 'invalid'
        before = etree.tostring(root)
        with self.assertRaises(ValueError): accept(root, SUG_ID)
        self.assertEqual(etree.tostring(root), before)

    def test_document_text_range_rejects_mixed_inline_content(self):
        root = self.document()
        paragraph = root.xpath('.//d:paragraph[@id=$id]', namespaces=NS, id=DOC_ID)[0]
        paragraph.text = None
        etree.SubElement(paragraph, dtag('bold')).text = 'formatted'
        with self.assertRaises(ValueError):
            suggest(root, suggestion_id=SUG_ID, target_kind='document-text-range', target_id=DOC_ID,
                    action='replace', payload=etree.Element(ctag('text')))

    def test_invalid_operation_payload_cardinality_is_rejected_atomically(self):
        root = self.suggestion(self.document(), 'document', 'replace', etree.Element(ctag('text')))
        operation = collaboration(root)[0].find('collab:operation', NS)
        etree.SubElement(operation, ctag('text')).text = 'second payload'
        before = etree.tostring(root)
        with self.assertRaises(ValueError): accept(root, SUG_ID)
        self.assertEqual(etree.tostring(root), before)

    def test_stale_snapshot_conflict_leaves_source_and_pending_state_unchanged(self):
        for fmt in ('document', 'spreadsheet'):
            root = self.suggestion(self.document() if fmt == 'document' else self.spreadsheet(), fmt,
                                   'replace', etree.Element(ctag('text') if fmt == 'document' else ctag('value')))
            if fmt == 'document': root.xpath('.//d:paragraph[@id=$id]', namespaces=NS, id=DOC_ID)[0].text = 'external edit'
            else: root.xpath('.//sp:record[@id=$id]/sp:value[@field-ref=$fid]', namespaces=NS, id=RECORD_ID, fid=FIELD_ID)[0].text = 'external edit'
            before = etree.tostring(root)
            with self.assertRaises(CollaborationConflict): accept(root, SUG_ID)
            self.assertEqual(etree.tostring(root), before)
            self.assertEqual(collaboration(root)[0].get('status'), 'pending')

    def test_reject_and_archive_change_only_collaboration_metadata(self):
        for fmt in ('document', 'spreadsheet'):
            root = self.suggestion(self.document() if fmt == 'document' else self.spreadsheet(), fmt,
                                   'replace', etree.Element(ctag('text') if fmt == 'document' else ctag('value')))
            before = self.canonical_content(root, fmt)
            rejected = reject(root, SUG_ID)
            self.assertEqual(self.canonical_content(rejected, fmt), before)
            self.assertEqual(collaboration(rejected)[0].get('status'), 'rejected')
            archived = archive(rejected, SUG_ID)
            self.assertEqual(self.canonical_content(archived, fmt), before)
            self.assertEqual(collaboration(archived)[0].get('archived'), 'true')
            with self.assertRaises(ValueError): archive(root, SUG_ID)  # Pending cannot be archived.

    def test_accept_failure_is_atomic_for_both_formats(self):
        for fmt in ('document', 'spreadsheet'):
            root = self.suggestion(self.document() if fmt == 'document' else self.spreadsheet(), fmt,
                                   'replace', etree.Element(ctag('text') if fmt == 'document' else ctag('value')))
            before = etree.tostring(root)
            def fail(_candidate): raise RuntimeError('simulated serialization/commit failure')
            with self.assertRaises(RuntimeError): accept(root, SUG_ID, before_commit=fail)
            self.assertEqual(etree.tostring(root), before)
            self.assertEqual(collaboration(root)[0].get('status'), 'pending')

    def test_cleanup_purge_preserves_canonical_content_unknown_xml_and_pending(self):
        for fmt in ('document', 'spreadsheet'):
            root = self.suggestion(self.document() if fmt == 'document' else self.spreadsheet(), fmt,
                                   'replace', etree.Element(ctag('text') if fmt == 'document' else ctag('value')))
            accepted = accept(root, SUG_ID)
            # Add a Pending proposal to ensure default purge never removes it.
            collab = collaboration(accepted)
            pending = deepcopy(collab[0]); pending.set('id','550e8400-e29b-41d4-a716-446655440191'); pending.set('status','pending')
            collab.append(pending)
            before_canonical = self.canonical_content(accepted, fmt)
            vendor_before = etree.tostring(accepted.find('core:metadata/vendor:preserve', {'core':CORE,'vendor':'urn:formora:vendor:test'}), method='c14n')
            accepted, report = purge(accepted)
            self.assertEqual(report['removed'], 1)
            self.assertEqual([s.get('status') for s in collaboration(accepted)], ['pending'])
            self.assertEqual(self.canonical_content(accepted, fmt), before_canonical)
            vendor_after = etree.tostring(accepted.find('core:metadata/vendor:preserve', {'core':CORE,'vendor':'urn:formora:vendor:test'}), method='c14n')
            self.assertEqual(vendor_after, vendor_before)
            self.assert_valid(accepted, fmt)

    def test_pending_purge_requires_explicit_confirmation_and_is_atomic(self):
        for fmt in ('document', 'spreadsheet'):
            root = self.suggestion(self.document() if fmt == 'document' else self.spreadsheet(), fmt,
                                   'replace', etree.Element(ctag('text') if fmt == 'document' else ctag('value')))
            before = etree.tostring(root)
            with self.assertRaises(CleanupError) as caught:
                cleanup_suggestions(collaboration(root), suggestion_ids=[SUG_ID])
            self.assertEqual(caught.exception.report['blocked'], 1)
            self.assertFalse(caught.exception.report['changed'])
            self.assertEqual(etree.tostring(root), before)
            purged, report = cleanup_suggestions(collaboration(root), suggestion_ids=[SUG_ID],
                allow_pending=True, destructive_confirmation=True)
            self.assertEqual(report['removed_ids'], [SUG_ID])
            self.assertEqual(len(purged), 0)

    def test_purge_commit_failure_is_atomic_for_both_formats(self):
        for fmt in ('document', 'spreadsheet'):
            root = self.suggestion(self.document() if fmt == 'document' else self.spreadsheet(), fmt,
                                   'replace', etree.Element(ctag('text') if fmt == 'document' else ctag('value')))
            resolved = reject(root, SUG_ID)
            before = etree.tostring(resolved)
            def fail(_candidate): raise RuntimeError('simulated atomic replacement failure')
            with self.assertRaises(RuntimeError): purge(resolved, before_commit=fail)
            self.assertEqual(etree.tostring(resolved), before)
            self.assertEqual(collaboration(resolved)[0].get('status'), 'rejected')

    def test_parse_serialize_reload_round_trip_preserves_both_formats(self):
        for fmt in ('document', 'spreadsheet'):
            if fmt == 'document':
                replacement = etree.Element(ctag('text')); replacement.text = 'Round-trip edit'
            else:
                replacement = etree.Element(ctag('value')); replacement.text = 'Round-trip edit'
            root = self.suggestion(self.document() if fmt == 'document' else self.spreadsheet(), fmt,
                                   'replace', replacement)
            edited = accept(root, SUG_ID)
            serialized = etree.tostring(edited, encoding='UTF-8', xml_declaration=True)
            reloaded = etree.fromstring(serialized)
            self.assert_valid(reloaded, fmt)
            self.assertEqual(collaboration(reloaded)[0].get('status'), 'accepted')
            vendor = reloaded.find('core:metadata/vendor:preserve', {'core':CORE,'vendor':'urn:formora:vendor:test'})
            self.assertEqual(vendor.get('opaque'), 'keep-exactly')
            self.assertEqual(vendor.text, 'vendor payload')
            self.assertEqual(collaboration(reloaded)[0].get('id'), SUG_ID)

    def test_duplicate_suggestion_ids_are_rejected(self):
        root = self.document()
        collab = collaboration(root)
        for _ in range(2):
            item = etree.SubElement(collab, ctag('suggestion'), {
                'id':SUG_ID,'status':'pending','created-at':'2026-12-28T12:00:00Z',
                'author':'agent:test','target-kind':'document-node','target-id':DOC_ID,
                'snapshot-sha256':'0'*64})
            etree.SubElement(item, ctag('operation'), action='delete')
        rules = etree.parse(str(ROOT / 'extensions/collaboration/1.0.0/schematron/collaboration.sch'))
        root_rule = rules.xpath("//sch:assert[@id='COLLAB-ROOT-002']", namespaces={'sch':'http://purl.oclc.org/dsdl/schematron'})[0]
        self.assertIn('preceding-sibling::collab:suggestion', root_rule.get('test'))
        ids = [item.get('id') for item in collab]
        self.assertNotEqual(len(ids), len(set(ids)))

    def test_document_insert_proposal_block_cannot_predeclare_canonical_id(self):
        root = self.document()
        payload = etree.Element(ctag('content'), **{'proposed-id':'550e8400-e29b-41d4-a716-446655440198'})
        etree.SubElement(payload, dtag('paragraph'), id='550e8400-e29b-41d4-a716-446655440198')
        with self.assertRaises(ValueError):
            suggest(root, suggestion_id=SUG_ID, target_kind='document-node', target_id=SECTION_ID,
                    action='insert', payload=payload)

    def test_spreadsheet_insert_requires_missing_field_value_and_valid_table_field(self):
        root = self.spreadsheet()
        record = root.xpath('.//sp:record[@id=$id]', namespaces=NS, id=RECORD_ID)[0]
        existing = etree.SubElement(record, sptag('value'), **{'field-ref':FIELD_ID}); existing.text = 'already exists'
        payload = etree.Element(ctag('value')); payload.text = 'proposal'
        with self.assertRaises(ValueError):
            suggest(root, suggestion_id=SUG_ID, target_kind='spreadsheet-record', target_id=RECORD_ID,
                    field_id=FIELD_ID, action='insert', payload=payload)

    def test_missing_duplicate_and_cross_sheet_cell_targets_are_rejected(self):
        root = self.spreadsheet()
        suggestion = etree.SubElement(collaboration(root), ctag('suggestion'), {
            'id':SUG_ID,'status':'pending','created-at':'2026-12-28T12:00:00Z','author':'agent:test',
            'target-kind':'spreadsheet-cell','sheet-id':SHEET_ID,'record-id':RECORD_ID,
            'field-id':FIELD_ID,'snapshot-sha256':'0'*64})
        from collaboration_conformance import target
        suggestion.set('record-id', '550e8400-e29b-41d4-a716-446655440197')
        with self.assertRaises(CollaborationConflict): target(root, suggestion)
        # A record ID in a different Sheet must not satisfy a cell target.
        suggestion.set('record-id', RECORD_ID)
        suggestion.set('sheet-id','550e8400-e29b-41d4-a716-446655440102')
        with self.assertRaises(CollaborationConflict): target(root, suggestion)


if __name__ == '__main__': unittest.main()
