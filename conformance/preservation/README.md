# Preservation Conformance

A Preservation Reader/Writer must pass round-trip tests that compare semantic XML information, not byte-for-byte serialization.

Required cases:
1. Unknown namespace element and nested attributes/text survive a read/write cycle.
2. Unknown namespaced attributes survive.
3. Namespace bindings used by QName-valued text/attributes remain resolvable.
4. Significant mixed-content and child order remain unchanged.
5. XML comments and processing instructions survive.
6. CDATA character content remains identical, even if serialized as escaped text.
7. Unsupported optional extension content survives edits to independent supported content.
8. Unsupported required extension blocks editing.
9. If preservation cannot be guaranteed, the writer refuses a destructive save and retains the original source.
10. DTD/external entity/XInclude payloads do not trigger external access.

The test harness must preserve original inputs and compare expanded names, values, significant text, ordering, comments, processing instructions, and CDATA character content. Prefix and insignificant formatting differences are allowed.
