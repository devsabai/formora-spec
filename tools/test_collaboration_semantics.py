import unittest
from lxml import etree
from pathlib import Path
from collaboration_semantics import cleanup_suggestions, CleanupError

NS = 'urn:formora:collaboration:1'


def payload():
    root = etree.Element('{%s}collaboration' % NS, nsmap={'collab': NS})
    root.set('format-version', '1.0.0')
    for sid, status, archived in [('accepted-1', 'accepted', 'false'),
                                  ('rejected-1', 'rejected', 'true'),
                                  ('pending-1', 'pending', 'false')]:
        item = etree.SubElement(root, '{%s}suggestion' % NS)
        item.set('id', sid); item.set('status', status); item.set('archived', archived)
    return root


class CollaborationCleanupTests(unittest.TestCase):
    def test_collaboration_schema_accepts_example_payload(self):
        repo = Path(__file__).resolve().parents[1]
        schema = etree.XMLSchema(etree.parse(str(repo / 'extensions/collaboration/1.0.0/schemas/collaboration.xsd')))
        document = etree.parse(str(repo / 'examples/collaboration/pending-suggestion.xml'))
        self.assertTrue(schema.validate(document), str(schema.error_log))

    def test_default_cleanup_removes_only_resolved_and_preserves_pending(self):
        root = payload()
        cleaned, report = cleanup_suggestions(root)
        self.assertEqual([x.get('id') for x in cleaned], ['pending-1'])
        self.assertEqual(report['removed_ids'], ['accepted-1', 'rejected-1'])
        self.assertEqual(report['removed'], 2)
        self.assertEqual([x.get('id') for x in root], ['accepted-1', 'rejected-1', 'pending-1'])

    def test_explicit_pending_requires_confirmation_and_is_atomic(self):
        root = payload()
        with self.assertRaises(CleanupError) as caught:
            cleanup_suggestions(root, suggestion_ids=['accepted-1', 'pending-1'])
        self.assertEqual(caught.exception.report['blocked'], 1)
        self.assertEqual(caught.exception.report['blocked_ids'][0]['id'], 'pending-1')
        self.assertFalse(caught.exception.report['changed'])
        self.assertEqual(len(root), 3)

    def test_confirmed_pending_purge_is_explicit(self):
        cleaned, report = cleanup_suggestions(payload(), suggestion_ids=['pending-1'],
                                               allow_pending=True, destructive_confirmation=True)
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(report['removed_ids'], ['pending-1'])

    def test_archived_resolved_filter_and_unknown_ids_are_reported(self):
        cleaned, report = cleanup_suggestions(payload(), archived_only=True,
                                               suggestion_ids=['accepted-1', 'rejected-1', 'missing'])
        self.assertEqual([x.get('id') for x in cleaned], ['accepted-1', 'pending-1'])
        self.assertEqual(report['removed_ids'], ['rejected-1'])
        self.assertEqual(report['skipped_ids'], [
            {'id': 'accepted-1', 'reason': 'not-archived'},
            {'id': 'missing', 'reason': 'not-found'}])

    def test_cleanup_is_idempotent(self):
        once, _ = cleanup_suggestions(payload())
        twice, report = cleanup_suggestions(once)
        self.assertEqual(etree.tostring(once), etree.tostring(twice))
        self.assertFalse(report['changed'])
        self.assertEqual(report['removed'], 0)


if __name__ == '__main__':
    unittest.main()
