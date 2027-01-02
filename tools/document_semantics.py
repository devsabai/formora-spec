"""Document 1.0 semantic checks that cannot be expressed in XSD 1.0 alone."""
from __future__ import annotations

from pathlib import PurePosixPath
from datetime import date
import re
from typing import Any

DOC = "{urn:formora:document:1}"
CORE = "{urn:formora:core:1}"

PAPER = {
    "A0": (841.0, 1189.0), "A1": (594.0, 841.0), "A2": (420.0, 594.0),
    "A3": (297.0, 420.0), "A4": (210.0, 297.0), "A5": (148.0, 210.0), "A6": (105.0, 148.0),
    "B0": (1000.0, 1414.0), "B1": (707.0, 1000.0), "B2": (500.0, 707.0),
    "B3": (353.0, 500.0), "B4": (250.0, 353.0), "B5": (176.0, 250.0), "B6": (125.0, 176.0),
    "Letter": (215.9, 279.4), "Legal": (215.9, 355.6), "Tabloid": (279.4, 431.8),
}
BUILTIN_STYLES = {
    "builtin:normal", "builtin:title", "builtin:subtitle",
    "builtin:heading-1", "builtin:heading-2", "builtin:heading-3",
    "builtin:heading-4", "builtin:heading-5", "builtin:heading-6",
}
ADDRESSABLE = {
    "section", "paragraph", "heading", "list", "list-item", "image",
    "text-box", "table", "bookmark", "page-break",
}
CROSS_REFERENCEABLE = {"section", "heading", "list-item", "image", "table", "bookmark"}
STYLE_KIND = {
    "paragraph": "paragraph", "heading": "paragraph", "list": "paragraph",
    "table-of-contents": "paragraph", "index": "paragraph", "table": "table",
    "cell": "cell", "bold": "character", "italic": "character", "underline": "character",
    "code": "character", "hyperlink": "character", "reference": "character",
    "cross-reference": "character", "index-entry": "character",
}
CHARACTER_FORMAT = {
    "font-family", "font-fallback", "font-size-pt", "font-weight", "font-style",
    "color", "highlight-color", "underline", "letter-spacing-pt", "word-spacing-pt",
}
PARAGRAPH_FORMAT = {
    "alignment", "line-height", "spacing-before-mm", "spacing-after-mm",
    "indent-first-line-mm", "indent-left-mm", "indent-right-mm",
    "keep-with-next", "keep-lines-together",
}
TABLE_FORMAT = {"background", "border-color", "border-width-mm", "border-style", "padding-mm"}


def _name(element: Any) -> str:
    tag = element.tag
    if isinstance(tag, str) and tag.startswith(DOC):
        return tag[len(DOC):]
    return ''


def _children(element: Any, name: str) -> list[Any]:
    return [child for child in list(element) if _name(child) == name]


def _descendants(element: Any, name: str) -> list[Any]:
    return [node for node in element.iter() if _name(node) == name]


def _num(value: str | None, default: float = 0.0) -> float:
    try:
        return float(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def _int(value: str | None, default: int = 0) -> int:
    try:
        return int(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def validate_document_semantics(root: Any) -> list[tuple[str, str]]:
    """Return stable (diagnostic code, message) pairs; empty means no semantic errors."""
    errors: list[tuple[str, str]] = []
    nodes = list(root.iter())
    parents = {child: parent for parent in nodes for child in list(parent)}

    def add(code: str, message: str) -> None:
        item = (code, message)
        if item not in errors:
            errors.append(item)

    if _name(root) != "document":
        add("DOC-ROOT-002", "Semantic Document validator requires a Document root.")
    sections_containers = _children(root, "sections")
    if len(sections_containers) != 1 or not _children(sections_containers[0], "section"):
        add("DOC-ROOT-002", "Document requires exactly one sections container with at least one Section.")
    for section_node in _descendants(root, "section"):
        if len(_children(section_node, "body")) != 1:
            add("DOC-SEC-001", "Each Section requires exactly one body.")

    def ancestor(node: Any, wanted: str) -> Any | None:
        current = parents.get(node)
        while current is not None:
            if _name(current) == wanted:
                return current
            current = parents.get(current)
        return None

    ids: dict[str, Any] = {}
    for node in nodes:
        value = node.get("id")
        if value:
            if value in ids:
                add("DOC-ID-001", f"Duplicate id {value!r}.")
            else:
                ids[value] = node

    styles = {node.get("id"): node for node in _descendants(root, "style") if node.get("id")}
    definitions = {node.get("id"): node for node in _descendants(root, "definition") if node.get("id")}
    sources = {node.get("id"): node for node in _descendants(root, "source") if node.get("id")}
    lists = [node for node in _descendants(root, "list")]
    list_positions = {node: index for index, node in enumerate(lists)}

    # Style identity, type compatibility, and acyclic inheritance.
    for style in _descendants(root, "style"):
        style_id = style.get("id", "")
        base = style.get("based-on")
        if base:
            if base in styles:
                if styles[base].get("kind") != style.get("kind"):
                    add("DOC-STYLE-005", f"Style {style_id!r} inherits from a different style kind.")
            elif base in BUILTIN_STYLES:
                if style.get("kind") != "paragraph":
                    add("DOC-STYLE-005", f"Only paragraph styles may inherit from a built-in style: {style_id!r}.")
            else:
                add("DOC-STYLE-002", f"Unresolved based-on style {base!r}.")
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit_style(style_id: str) -> None:
        if style_id in visiting:
            add("DOC-STYLE-007", f"Style inheritance cycle includes {style_id!r}.")
            return
        if style_id in visited or style_id not in styles:
            return
        visiting.add(style_id)
        base = styles[style_id].get("based-on")
        if base in styles:
            visit_style(base)
        visiting.remove(style_id)
        visited.add(style_id)

    for style_id in styles:
        visit_style(style_id)

    for node in nodes:
        tag = _name(node)
        style_ref = node.get("style-ref")
        if style_ref:
            expected = STYLE_KIND.get(tag)
            if style_ref in BUILTIN_STYLES:
                if expected != "paragraph":
                    add("DOC-STYLE-006", f"Built-in paragraph style used on {tag}.")
            elif style_ref not in styles:
                add("DOC-STYLE-004", f"Unresolved style-ref {style_ref!r}.")
            elif expected and styles[style_ref].get("kind") != expected:
                add("DOC-STYLE-006", f"Style {style_ref!r} has the wrong kind for {tag}.")

        if tag == "format":
            owner = parents.get(node)
            owner_tag = _name(owner) if owner is not None else ""
            if owner_tag == "style":
                kind = owner.get("kind")
            elif owner_tag in ("paragraph", "heading"):
                kind = "paragraph"
            elif owner_tag == "cell":
                kind = "cell"
            else:
                kind = None
            if kind:
                allowed = CHARACTER_FORMAT
                if kind == "paragraph":
                    allowed = CHARACTER_FORMAT | PARAGRAPH_FORMAT
                elif kind == "table":
                    allowed = TABLE_FORMAT
                elif kind == "cell":
                    allowed = CHARACTER_FORMAT | {"alignment"} | TABLE_FORMAT
                invalid = {key for key in node.attrib if not key.startswith("{") and key not in allowed}
                if invalid:
                    add("DOC-STYLE-008", f"Unsupported {kind} format properties: {', '.join(sorted(invalid))}.")

        if tag in ("reference", "cross-reference", "hyperlink") and node.get("target-ref"):
            target = ids.get(node.get("target-ref", ""))
            target_tag = _name(target) if target is not None else ""
            allowed = CROSS_REFERENCEABLE if tag == "cross-reference" else ADDRESSABLE
            if target is None or target_tag not in allowed:
                add("DOC-REF-001" if tag != "cross-reference" else "DOC-REF-002",
                    f"{tag} target-ref {node.get('target-ref')!r} is unresolved or not an allowed target.")
        if tag == "hyperlink":
            href, target_ref = node.get("href"), node.get("target-ref")
            if bool(href) == bool(target_ref):
                add("DOC-REF-003", "A hyperlink MUST specify exactly one of href or target-ref.")
            if href and not href.startswith(("http://", "https://", "mailto:")):
                add("DOC-REF-004", f"External hyperlink scheme is not allowed: {href!r}.")
        if tag == "footnote" and _descendants(node, "text-box"):
            add("DOC-FOOTNOTE-003", "Footnote content MUST NOT contain Text Boxes.")
        if tag in ("header", "footer") and _descendants(node, "footnote-ref"):
            add("DOC-HEADER-006", "Header/Footer content MUST NOT contain footnote references.")
        if tag == "footnote-ref":
            section = ancestor(node, "section")
            target_ref = node.get("target-ref", "")
            footnotes = _children(_children(section, "footnotes")[0], "footnote") if section is not None and _children(section, "footnotes") else []
            if sum(1 for item in footnotes if item.get("id") == target_ref) != 1:
                add("DOC-FOOTNOTE-001", f"Footnote reference {target_ref!r} does not resolve in its Section.")
        if tag in ("author", "editor") and ancestor(node, "source") is not None:
            children = list(node)
            if not children:
                if not (node.text or "").strip():
                    add("DOC-CITATION-002", "Legacy author/editor literal MUST NOT be empty.")
            elif (len(children) != 1 or _name(children[0]) not in ("person-name", "corporate-name")
                  or (node.text or "").strip() or any((child.tail or "").strip() for child in children)):
                add("DOC-CITATION-002", "Author/editor MUST contain one structured name and no mixed literal text.")
            elif _name(children[0]) == "person-name":
                person = children[0]
                family = _children(person, "family")
                given = _children(person, "given")
                suffix = _children(person, "suffix")
                if len(family) != 1 or not (family[0].text or "").strip() or len(given) > 1 or len(suffix) > 1:
                    add("DOC-CITATION-002", "Structured personal names require one non-empty family name and at most one given name and suffix.")
                elif any(not (part.text or "").strip() for part in given + suffix):
                    add("DOC-CITATION-002", "Structured given name and suffix values MUST NOT be empty.")
            elif not (children[0].text or "").strip() or list(children[0]):
                add("DOC-CITATION-002", "Structured corporate names MUST contain non-empty text only.")
        if tag == "source":
            for field in ("issued", "accessed"):
                values = _children(node, field)
                for value_node in values:
                    raw = (value_node.text or "").strip()
                    if not re.fullmatch(r"[0-9]{4}(-[0-9]{2}(-[0-9]{2})?)?", raw):
                        add("DOC-CITATION-003", f"{field} MUST use YYYY, YYYY-MM, or YYYY-MM-DD precision.")
                        continue
                    try:
                        parts = [int(part) for part in raw.split("-")]
                        if parts[0] < 1:
                            raise ValueError
                        if len(parts) == 2:
                            date(parts[0], parts[1], 1)
                        elif len(parts) == 3:
                            date(parts[0], parts[1], parts[2])
                    except ValueError:
                        add("DOC-CITATION-003", f"{field} contains an invalid calendar date.")
        if tag == "citation" and node.get("source-ref") not in sources:
            add("DOC-CITATION-001", f"Citation source {node.get('source-ref')!r} is not declared.")

        if tag == "list":
            definition_ref = node.get("definition-ref", "")
            if definition_ref not in definitions:
                add("DOC-NUM-001", f"List definition-ref {definition_ref!r} does not resolve.")
            else:
                depth = 1
                parent = parents.get(node)
                while parent is not None:
                    if _name(parent) == "list":
                        depth += 1
                    parent = parents.get(parent)
                available_levels = _children(definitions[definition_ref], "level")
                if depth > len(available_levels):
                    add("DOC-NUM-009", f"List depth {depth} exceeds the {len(available_levels)} numbering levels in its definition.")
            if node.get("continue-from"):
                prior = next((item for item in lists if item.get("id") == node.get("continue-from")), None)
                if prior is None or list_positions[prior] >= list_positions[node]:
                    add("DOC-NUM-002", "continue-from MUST identify an earlier List instance.")
                else:
                    def list_depth(item: Any) -> int:
                        depth_value = 1
                        parent_value = parents.get(item)
                        while parent_value is not None:
                            if _name(parent_value) == "list":
                                depth_value += 1
                            parent_value = parents.get(parent_value)
                        return depth_value
                    if prior.get("definition-ref") != definition_ref or list_depth(prior) != list_depth(node):
                        add("DOC-NUM-008", "continue-from MUST target an earlier List with the same numbering definition and structural depth.")
                if node.get("restart") == "true" or node.get("start-at"):
                    add("DOC-NUM-007", "continue-from is mutually exclusive with restart and start-at.")
        if tag == "level":
            fmt = node.get("format")
            if fmt == "custom" and not (node.get("marker-text") or "").strip():
                add("DOC-NUM-005", "Custom numbering level requires marker-text.")
            if fmt != "custom" and node.get("marker-text") is not None:
                add("DOC-NUM-006", "marker-text is reserved for custom numbering levels.")

        if tag == "image":
            asset = node.get("asset", "")
            path = PurePosixPath(asset)
            if (not asset.startswith("images/") or path.is_absolute() or "\\" in asset or ":" in asset
                    or "?" in asset or "#" in asset or any(part in ("", ".", "..") for part in asset.split("/"))):
                add("DOC-ASSET-001", f"Image asset path is not a safe Project-relative images path: {asset!r}.")
            if node.get("decorative") != "true" and not (node.get("alt") or "").strip():
                add("DOC-ASSET-002", "A non-decorative Image requires non-empty alt text.")
            anchor_value = node.get("anchor", "inline")
            wrap_value = node.get("wrap", "inline")
            if (anchor_value == "inline" and wrap_value != "inline") or (anchor_value != "inline" and wrap_value == "inline"):
                add("DOC-IMAGE-001", "Image anchor and wrap modes are incompatible.")
            rotation = node.get("rotation-deg")
            if rotation is not None and not (0 <= _num(rotation, -1) < 360):
                add("DOC-IMAGE-002", "rotation-deg MUST be between 0 inclusive and 360 exclusive.")

        if tag == "text-box" and any(_name(child) == "text-box" for child in node.iter() if child is not node):
            add("DOC-TEXTBOX-001", "Nested Text Boxes are not supported.")
        if tag == "section-break":
            body = parents.get(node)
            if body is not None and _name(body) == "body" and list(body)[-1] is not node:
                add("DOC-SEC-006", "section-break MUST be the final block in its Section body.")
            section = ancestor(node, "section")
            sections = _children(_children(root, "sections")[0], "section") if _children(root, "sections") else []
            if section in sections and sections.index(section) == len(sections) - 1:
                add("DOC-SEC-007", "section-break MUST precede a following Section.")

        if tag == "page-size":
            preset = node.get("preset")
            width, height = node.get("width-mm"), node.get("height-mm")
            orientation = node.get("orientation", "portrait")
            if preset == "custom":
                if width is None or height is None or _num(width) <= 0 or _num(height) <= 0:
                    add("DOC-PAGE-002", "Custom page-size requires positive width-mm and height-mm.")
            elif preset in PAPER:
                expected_width, expected_height = PAPER[preset]
                if orientation == "landscape":
                    expected_width, expected_height = expected_height, expected_width
                if (width is None) != (height is None):
                    add("DOC-PAGE-002", "A preset page-size must specify both dimensions or neither.")
                elif width is not None and (abs(_num(width) - expected_width) > 0.01 or abs(_num(height) - expected_height) > 0.01):
                    add("DOC-PAGE-011", f"Dimensions do not match preset {preset} in {orientation} orientation.")
            else:
                add("DOC-PAGE-002", "page-size requires a supported preset or preset=custom.")

        if tag == "page-setup":
            if not list(node) and not any(key in node.attrib for key in ("header-distance-mm", "footer-distance-mm")):
                add("DOC-PAGE-010", "page-setup MUST override at least one property.")
            numbering = _children(node, "page-numbering")
            if numbering:
                mode, start = numbering[0].get("mode", "continue"), numbering[0].get("start-at")
                if (mode == "restart" and not start) or (mode == "continue" and start):
                    add("DOC-PAGE-004", "page-numbering mode and start-at are inconsistent.")

        if tag == "page-rule":
            selector, boundary_ref = node.get("selector"), node.get("boundary-ref")
            section = ancestor(node, "section")
            prior_rules = [item for item in _descendants(section, "page-rule") if item is not node] if section is not None else []
            if selector == "boundary":
                if not boundary_ref or not any(item.get("id") == boundary_ref for item in _descendants(section, "page-break")):
                    add("DOC-PAGE-007", "Boundary page-rule must target an identified page-break in the same Section.")
            elif boundary_ref:
                add("DOC-PAGE-006", "Only boundary page-rules may have boundary-ref.")
            if any(item.get("selector") == selector and (selector != "boundary" or item.get("boundary-ref") == boundary_ref) for item in prior_rules):
                add("DOC-PAGE-008", "Page-rule selector or boundary target is duplicated.")

        if tag in ("headers", "footers"):
            variants = [_name(item) + ":" + item.get("variant", "") for item in list(node)]
            if len(variants) != len(set(variants)):
                add("DOC-HEADER-001" if tag == "headers" else "DOC-HEADER-002", f"Duplicate {tag} variant.")
        if tag in ("header", "footer") and node.get("link-to-previous") == "true":
            section = ancestor(node, "section")
            if list(node) or (node.text or "").strip():
                add("DOC-HEADER-003", "Linked Header/Footer MUST NOT contain local content.")
            sections = _children(root.find(f".//{DOC}sections"), "section") if root.find(f".//{DOC}sections") is not None else []
            try:
                index = sections.index(section)
            except ValueError:
                index = 0
            if index == 0:
                add("DOC-HEADER-004", "The first Section cannot link to a previous Header/Footer.")
            else:
                container_name = "headers" if tag == "header" else "footers"
                previous = _children(sections[index - 1], container_name)
                matches = [item for container in previous for item in _children(container, tag) if item.get("variant") == node.get("variant")]
                if not matches:
                    add("DOC-HEADER-005", "Linked Header/Footer requires the same variant in the immediately preceding Section.")

        if tag == "table-of-contents":
            low, high = _num(node.get("min-level"), 1), _num(node.get("max-level"), 6)
            if low > high:
                add("DOC-GENERATED-001", "TOC min-level MUST NOT exceed max-level.")
        if tag in ("page-number", "total-pages") and ancestor(node, "header") is None and ancestor(node, "footer") is None:
            add("DOC-GENERATED-002", "Page-number fields are allowed only in Header/Footer content.")

    # Numbering level sequence and duplicate IDs are validated after gathering all definitions.
    for definition in _descendants(root, "definition"):
        try:
            levels = [int(item.get("level", "0")) for item in _children(definition, "level")]
        except ValueError:
            levels = []
        if levels != list(range(1, len(levels) + 1)):
            add("DOC-NUM-003", "Numbering levels MUST be unique and contiguous from level 1.")

    # Table-grid occupancy: spans reserve a rectangle across subsequent rows.
    for table in _descendants(root, "table"):
        rows = _children(table, "row")
        if not rows:
            add("DOC-TABLE-001", "Table requires at least one row.")
            continue
        kinds = [row.get("kind", "body") for row in rows]
        if "body" not in kinds:
            add("DOC-TABLE-001", "Table requires at least one body row.")
        rank = {"header": 0, "body": 1, "footer": 2}
        if any(rank.get(kinds[i], 1) > rank.get(kinds[i + 1], 1) for i in range(len(kinds) - 1)):
            add("DOC-TABLE-002", "Table row groups MUST be ordered header, body, footer.")
        for row in rows:
            if row.get("repeat-on-pages") == "true" and row.get("kind") != "header":
                add("DOC-TABLE-005", "Only header rows may repeat on pages.")
        columns = _children(_children(table, "columns")[0], "column") if _children(table, "columns") else []
        explicit_count = len(columns)
        if columns:
            indexes = [_int(col.get("index"), 0) for col in columns]
            if indexes != list(range(1, len(columns) + 1)):
                add("DOC-TABLE-008", "Table column indexes MUST be valid, unique, and consecutive from 1.")
        props = _children(table, "table-properties")
        if props and props[0].get("layout") == "fixed" and not columns:
            add("DOC-TABLE-003", "Fixed-layout Table requires explicit columns.")
        max_possible = explicit_count or sum(max(1, _int(cell.get("column-span"), 1)) for row in rows for cell in _children(row, "cell"))
        grid: list[list[Any | None]] = [[None for _ in range(max_possible)] for _ in rows]
        for row_index, row in enumerate(rows):
            cursor = 0
            for cell in _children(row, "cell"):
                try:
                    row_span = int(cell.get("row-span", "1"))
                    col_span = int(cell.get("column-span", "1"))
                except ValueError:
                    add("DOC-TABLE-010", "Cell spans MUST be positive integers.")
                    continue
                if row_span < 1 or col_span < 1 or row_index + row_span > len(rows):
                    add("DOC-TABLE-010", "Cell span exceeds table bounds.")
                    continue
                placed = False
                for start_col in range(cursor, max_possible - col_span + 1):
                    slots = [(rr, cc) for rr in range(row_index, row_index + row_span) for cc in range(start_col, start_col + col_span)]
                    if any(grid[rr][cc] is not None for rr, cc in slots):
                        continue
                    if any(kinds[rr] != kinds[row_index] for rr in range(row_index, row_index + row_span)):
                        add("DOC-TABLE-011", "A row-span MUST NOT cross header/body/footer row groups.")
                        placed = True
                        break
                    for rr, cc in slots:
                        grid[rr][cc] = cell
                    cursor = start_col + col_span
                    placed = True
                    break
                if not placed:
                    add("DOC-TABLE-010", "Cell spans overlap or exceed the table grid.")
        occupied_width = max((index + 1 for row in grid for index, cell in enumerate(row) if cell is not None), default=0)
        for row in grid:
            if any(cell is None for cell in row[:occupied_width]):
                add("DOC-TABLE-010", "Table grid contains an unoccupied cell.")
                break
        if explicit_count and occupied_width != explicit_count:
            add("DOC-TABLE-010", "Table grid width does not match the explicit column count.")

    # Extension wrappers are restricted to namespaces declared by the Core manifest.
    manifest = next((node for node in list(root) if node.tag == CORE + "extensions"), None)
    declared = {node.get("namespace") for node in list(manifest) if node.get("namespace")} if manifest is not None else set()
    for wrapper in [node for node in nodes if _name(node) in ("extension-content", "extension-inline")]:
        for child in list(wrapper):
            if isinstance(child.tag, str) and child.tag.startswith("{") and child.tag.split("}", 1)[0][1:] not in declared:
                add("DOC-EXT-001", f"Extension namespace {child.tag.split('}', 1)[0][1:]!r} is not declared in core:extensions.")

    # Effective page geometry follows Document defaults, then Section, then page-rule overrides.
    def page_size(setup, inherited):
        sizes = _children(setup, "page-size") if setup is not None else []
        if not sizes:
            return inherited
        size = sizes[0]
        preset = size.get("preset")
        if preset == "custom":
            return (_num(size.get("width-mm")), _num(size.get("height-mm")))
        if preset in PAPER:
            width, height = PAPER[preset]
            if size.get("orientation", "portrait") == "landscape":
                width, height = height, width
            return (width, height)
        return inherited

    def margins_for(setup, inherited):
        result = dict(inherited)
        margins = _children(setup, "margins") if setup is not None else []
        if margins:
            for key in ("top-mm", "right-mm", "bottom-mm", "left-mm", "gutter-mm"):
                if margins[0].get(key) is not None:
                    result[key] = _num(margins[0].get(key))
        return result

    def check_area(size, margins, setup):
        if size is None:
            return
        width, height = size
        content_width = width - margins["left-mm"] - margins["right-mm"] - margins["gutter-mm"]
        content_height = height - margins["top-mm"] - margins["bottom-mm"]
        if content_width <= 0 or content_height <= 0:
            add("DOC-PAGE-012", "Effective page margins leave no positive content area.")
            return
        layouts = _children(setup, "column-layout") if setup is not None else []
        if layouts:
            count = _int(layouts[0].get("count"), 1)
            spacing = _num(layouts[0].get("spacing-mm"))
            if (content_width - spacing * (count - 1)) / count <= 0:
                add("DOC-PAGE-013", "Effective page width cannot accommodate the declared columns.")

    root_properties = _children(root, "properties")
    root_setups = _children(root_properties[0], "page-setup") if root_properties else []
    root_setup = root_setups[0] if root_setups else None
    root_size = page_size(root_setup, None)
    zero = {"top-mm": 0.0, "right-mm": 0.0, "bottom-mm": 0.0, "left-mm": 0.0, "gutter-mm": 0.0}
    root_margins = margins_for(root_setup, zero)
    check_area(root_size, root_margins, root_setup)
    for section in _descendants(root, "section"):
        properties = _children(section, "properties")
        setups = _children(properties[0], "page-setup") if properties else []
        section_setup = setups[0] if setups else None
        section_size = page_size(section_setup, root_size)
        section_margins = margins_for(section_setup, root_margins)
        check_area(section_size, section_margins, section_setup)
        rules = _children(properties[0], "page-rules") if properties else []
        if rules:
            for rule in _children(rules[0], "page-rule"):
                rule_setups = _children(rule, "page-setup")
                rule_setup = rule_setups[0] if rule_setups else None
                check_area(page_size(rule_setup, section_size), margins_for(rule_setup, section_margins), rule_setup)

    return errors
