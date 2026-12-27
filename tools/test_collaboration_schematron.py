"""Positive and negative Schematron conformance for Collaboration 1.0."""
from copy import deepcopy
from pathlib import Path
import unittest
from lxml import etree, isoschematron

ROOT = Path(__file__).resolve().parents[1]
COL = 'urn:formora:collaboration:1'
CORE = 'urn:formora:core:1'
DOC = 'urn:formora:document:1'
SP = 'urn:formora:spreadsheet:1'
NS = {'collab':COL,'core':CORE,'doc':DOC,'sp':SP,'svrl':'http://purl.oclc.org/dsdl/svrl'}
EXPECTED_ASSERTIONS = {
    'COLLAB-ROOT-000','COLLAB-ROOT-001','COLLAB-ROOT-002',
    *{f'COLLAB-SUG-{i:03d}' for i in range(1,10)},
    *{f'COLLAB-OP-{i:03d}' for i in range(1,9)},
}
SCHEMATRON = isoschematron.Schematron(
    etree.parse(str(ROOT / 'extensions/collaboration/1.0.0/schematron/collaboration.sch')),
    store_report=True,
)


def fixture(fmt='document'):
    name = 'valid-document.fdocument' if fmt == 'document' else 'valid-spreadsheet.fspreadsheet'
    return etree.parse(str(ROOT / 'conformance/collaboration' / name))


def add_suggestion(tree, *, target_kind='document-node', action='delete'):
    collab = tree.find('collab:collaboration', NS)
    item = etree.SubElement(collab, f'{{{COL}}}suggestion', {
        'id':'550e8400-e29b-41d4-a716-446655440190',
        'status':'pending','created-at':'2026-12-28T12:00:00Z',
        'author':'agent:test','target-kind':target_kind,
        'target-id':'550e8400-e29b-41d4-a716-446655440199',
        'snapshot-sha256':'a'*64,
    })
    if target_kind == 'spreadsheet-cell':
        item.attrib.pop('target-id', None)
        item.set('sheet-id','550e8400-e29b-41d4-a716-446655440101')
        item.set('record-id','550e8400-e29b-41d4-a716-446655440130')
        item.set('field-id','550e8400-e29b-41d4-a716-446655440111')
    operation = etree.SubElement(item, f'{{{COL}}}operation', action=action)
    return item, operation


class CollaborationSchematronTests(unittest.TestCase):
    def assert_rule(self, tree, code):
        self.assertFalse(SCHEMATRON.validate(tree), code)
        failed = SCHEMATRON.validation_report.xpath('//svrl:failed-assert/@id', namespaces=NS)
        self.assertIn(code, failed)

    def test_all_collaboration_assertions_have_negative_coverage(self):
        schema = etree.parse(str(ROOT / 'extensions/collaboration/1.0.0/schematron/collaboration.sch'))
        actual = set(schema.xpath('//sch:assert/@id', namespaces={'sch':'http://purl.oclc.org/dsdl/schematron'}))
        self.assertEqual(actual, EXPECTED_ASSERTIONS)

    def test_document_and_spreadsheet_payloads_pass_all_rules(self):
        self.assertTrue(SCHEMATRON.validate(fixture('document')))
        self.assertTrue(SCHEMATRON.validate(fixture('spreadsheet')))

    def test_root_manifest_version_and_unique_id_rules(self):
        tree=fixture(); tree.getroot().remove(tree.find('core:extensions',NS)); add_suggestion(tree)
        self.assert_rule(tree,'COLLAB-ROOT-000')
        tree=fixture(); tree.find('collab:collaboration',NS).set('format-version','9.0.0'); self.assert_rule(tree,'COLLAB-ROOT-001')
        tree=fixture(); item,_=add_suggestion(tree); tree.find('collab:collaboration',NS).append(deepcopy(item)); self.assert_rule(tree,'COLLAB-ROOT-002')

    def test_suggestion_metadata_and_anchor_rules(self):
        mutations = [
            ('COLLAB-SUG-001', lambda i,o: i.set('author','   ')),
            ('COLLAB-SUG-002', lambda i,o: i.set('created-at','2026-12-28T12:00:00')),
            ('COLLAB-SUG-003', lambda i,o: i.set('updated-at','2026-12-28T12:01:00')),
            ('COLLAB-SUG-004', lambda i,o: (i.set('archived','true'), i.set('status','pending'))),
            ('COLLAB-SUG-005', lambda i,o: i.remove(o)),
            ('COLLAB-SUG-006', lambda i,o: (i.set('target-kind','spreadsheet-cell'), i.set('sheet-id','550e8400-e29b-41d4-a716-446655440101'), i.set('record-id','550e8400-e29b-41d4-a716-446655440130'), i.set('field-id','550e8400-e29b-41d4-a716-446655440111'), i.set('target-id','550e8400-e29b-41d4-a716-446655440199'))),
            ('COLLAB-SUG-007', lambda i,o: (i.set('target-kind','document-text-range'), i.attrib.pop('target-id'))),
            ('COLLAB-SUG-008', lambda i,o: i.set('status','accepted')),
            ('COLLAB-SUG-009', lambda i,o: (i.set('target-kind','spreadsheet-record'), i.attrib.pop('field-id',None))),
        ]
        for code, mutate in mutations:
            with self.subTest(code=code):
                tree=fixture(); item,operation=add_suggestion(tree); mutate(item,operation); self.assert_rule(tree,code)

    def test_operation_shape_and_payload_rules(self):
        mutations = [
            ('COLLAB-OP-001','document','document-node','delete','text'),
            ('COLLAB-OP-002','document','document-node','insert','text'),
            ('COLLAB-OP-003','document','document-node','replace','format'),
            ('COLLAB-OP-004','spreadsheet','spreadsheet-record','insert','text'),
            ('COLLAB-OP-005','spreadsheet','spreadsheet-cell','replace','text'),
            ('COLLAB-OP-006','document','document-node','format','text'),
            ('COLLAB-OP-007','document','document-text-range','replace','text'),
            ('COLLAB-OP-008','document','document-node','insert','content'),
        ]
        for code,fmt,kind,action,payload_name in mutations:
            with self.subTest(code=code):
                tree=fixture(fmt); item,operation=add_suggestion(tree,target_kind=kind,action=action)
                payload=etree.SubElement(operation,f'{{{COL}}}{payload_name}')
                if code == 'COLLAB-OP-008':
                    payload.set('proposed-id','550e8400-e29b-41d4-a716-446655440198')
                    etree.SubElement(payload,f'{{{DOC}}}paragraph',id='550e8400-e29b-41d4-a716-446655440198')
                self.assert_rule(tree,code)


if __name__ == '__main__': unittest.main()
