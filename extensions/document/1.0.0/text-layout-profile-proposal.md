# Document Text Layout Profile — Draft Proposal

**Status: Non-normative design proposal.** The Document Extension 1.0.0 artifacts remain Draft. This proposal is not yet referenced by `spec-index.json` and MUST NOT be treated as an implemented or conformant requirement. It records the Product Owner's selection of a bundled deterministic shaping/layout engine and the normative work needed before release.

## 1. Product decision and objective

The Product Owner selected **Option C — Bundled Shaping/Layout Engine** on 2027-01-02.

The objective is that the same `.fdocument` content, layout profile, font pack and engine build produce the same line breaks, glyph advances, line boxes, Text Box exclusion behavior and page placements on supported operating systems. Operating-system font discovery and browser-native measurement MUST NOT determine canonical layout.

## 2. Proposed Unicode and shaping baseline

The initial implementation baseline evaluated in the Application proof of concept is:

| Concern | Candidate baseline | Role |
|---|---|---|
| Grapheme boundaries | Unicode 18.0 / UAX #29 | Keep combining sequences and extended grapheme clusters intact |
| Bidirectional layout | Unicode 18.0 / UAX #9 | Resolve paragraph levels and visual run order |
| Line-break opportunities | Unicode 18.0 / UAX #14 | Determine legal line-break boundaries |
| Complex-script line segmentation | ICU4X 2.4.0, `LineSegmenter.createAuto()` | Dictionary-backed segmentation for Thai, Lao, Khmer and Myanmar, as well as standard Unicode line breaks |
| OpenType shaping | HarfBuzz 15.0.0 | Resolve glyph substitutions, positioning, advances and offsets for each script/language/direction run |
| Initial font assets | Noto Sans 2.015, Noto Sans Thai 2.002, Noto Sans Arabic 2.013 and Noto Sans Hebrew 3.001 | Versioned font registry candidates; all SIL OFL 1.1 |

The Application proof of concept verified English and Thai break opportunities, Latin ligature shaping, Arabic RTL shaping, Hebrew mixed-run bidi order, Devanagari shaping, missing-glyph diagnostics and non-zero positioned glyph advances. This is feasibility evidence only; it does not establish Document conformance or complete script coverage.

## 3. Proposed normative model

### 3.1 Logical text and shaped runs

- XML character content remains the canonical logical Unicode text. Shaping MUST NOT reorder, normalize, replace or rewrite the XML text.
- The layout engine segments each paragraph into extended grapheme clusters, resolves paragraph bidi levels, identifies script/language/font runs, and shapes each run with the specified font and OpenType feature set.
- Each shaped glyph record contains glyph ID, logical source cluster offset, x/y advance and x/y offset. Runs are presented in visual order while retaining source offsets into logical text.
- Script and language selection MUST be deterministic. Common and inherited script characters use the specified script-resolution rules; implementations MUST NOT infer script solely from a platform font.

### 3.2 Font registry and fallback

- A Document layout profile references a versioned font registry. Every font entry records family/PostScript identity, version, source revision, SHA-256, supported scripts, variation axes and redistribution license.
- Font resolution MUST use the registry's explicit ordered fallback chain. Operating-system fonts, browser-installed fonts and network font downloads MUST NOT be implicit fallback sources.
- Fallback is resolved at grapheme-cluster boundaries so combining marks are not detached from their base. If no registered font covers a cluster, emit a stable missing-glyph diagnostic; do not silently substitute a platform font.
- Variable font axes MUST be set from specified document style values or documented defaults. Unspecified axes MUST NOT inherit platform settings.

### 3.3 Line breaking and measurement

- Candidate break opportunities come from the pinned Unicode line-break data and locale tailoring. Complex-script dictionary segmentation is part of the profile, not an optional platform behavior.
- The line fitter chooses the last legal break opportunity whose shaped advance fits the available interval. It MUST reshape the selected line after choosing the break so contextual shaping at line boundaries is correct.
- An unbreakable segment wider than every available interval remains intact and produces a stable overflow diagnostic. Implementations MUST NOT split an extended grapheme cluster.
- Line-height derives from the selected font's ascent, descent and line-gap metrics scaled by the requested font size, subject to the profile's baseline/leading rules. The current Application's `1.2 × font size` estimate is not normative.
- All layout coordinates, advances, offsets and line metrics use integer micrometres (1/1000 mm). Conversion from font units uses round-to-nearest with ties away from zero. Intermediate calculations MUST retain sufficient precision and MUST NOT accumulate per-glyph rounding drift.

### 3.4 Text Box exclusions

- Existing Text Box anchor, wrap mode, page clipping, z-index, source-order tie-break and 2 mm expanded exclusion geometry remain the geometry inputs.
- For each candidate line band, subtract all active expanded exclusion rectangles from the page/column content interval to obtain zero or more available horizontal intervals.
- Intervals are consumed in the paragraph's logical reading direction. A line may contain multiple visual fragments at the same baseline when an exclusion divides the available width; each fragment records its interval and source-text range. The line fitter continues at the next interval only at a legal break opportunity.
- `top-bottom` excludes the full content width for every line band intersecting the expanded rectangle. `behind-text` and `in-front-of-text` do not exclude normal text. `inline` remains normal block flow.
- If no interval can fit the next unbreakable segment, advance to the next line band; if the segment is wider than the full content width, preserve it and emit overflow.
- Editor, Page canvas, Print Preview and PDF MUST consume the same immutable resolved line/glyph/fragment geometry. They MUST NOT independently wrap the same text.

### 3.5 Rendering and semantic preservation

- Glyph outlines/paths may be used for deterministic visible rendering, but they are presentation output only. The renderer MUST retain the logical text for editing, accessibility, copy/paste and PDF text extraction/search.
- A vector-only PDF that loses searchable/selectable text is not conformant.
- Font embedding/subsetting and text extraction order MUST preserve the logical source text and required font licensing notices.

## 4. Proposed profile identity and versioning

Proposed profile identifier: `formora-document-text-layout-1`.

The profile is bound to the Document Extension version rather than a per-file operating-system setting. A future incompatible change to Unicode data, font registry, shaping behavior, line fitting, units or rounding requires a new profile and the corresponding Document Extension compatibility/versioning decision. The final normative text must state the exact reference engine/data/font versions and the conformance equivalence expected from alternative implementations.

## 5. Required conformance vectors

The final suite must include at least:

1. Latin kerning, ligatures, punctuation and variable-font axes.
2. Thai dictionary word breaks and mixed Thai/Latin paragraphs.
3. Arabic joining, mark positioning and RTL punctuation.
4. Hebrew/Arabic mixed with Latin, digits, brackets and isolates; paragraph and line-level bidi rules.
5. Combining marks, variation selectors, emoji modifiers and ZWJ emoji sequences.
6. CJK punctuation and line-start/line-end restrictions.
7. Font fallback at grapheme boundaries and missing-glyph diagnostics.
8. Different line widths on successive lines, one or multiple Text Box exclusion intervals, overlapping Text Boxes, all wrap modes and 2 mm expansion boundaries.
9. Exact integer micrometre metrics, tie rounding, page breaks, columns, clipping and multi-page output.
10. Identical layout hashes and PDF text extraction on Windows and Linux.

## 6. Application integration requirements

- Main owns initialization of the pinned ICU data, HarfBuzz runtime and font registry. Core defines renderer-neutral layout contracts and receives an initialized engine by dependency injection; Core MUST NOT load files or WASM itself.
- The current synchronous DocumentModel snapshot path must be reconciled with asynchronous engine initialization before pagination uses the engine. Production document open/create MUST fail closed if the required profile cannot be loaded; it MUST NOT silently use the old character-width estimate.
- Pagination must return line boxes, visual runs, glyph positions, source ranges, interval fragments and stable diagnostics. Page canvas, Print Preview and PDF consume that same snapshot.
- A separate rendering proof must demonstrate deterministic visual output plus selectable/accessibility text before replacing the current HTML text renderer.

## 7. Open questions before this proposal becomes normative

- Final script/font-pack coverage and the policy for user-supplied fonts.
- Exact OpenType feature defaults and variable-axis mapping from Document styles.
- Paragraph base-direction defaults and line-level UAX #9 L1 handling.
- Text interval traversal and reading order when a line is split around one or more exclusions.
- Justification, tabs, indents, first-line/hanging indents, hyphenation and overflow behavior.
- Whether the ICU4X runtime/data package size is acceptable or a minimal reproducible ICU4X build is required.
- A PDF strategy that preserves selectable/searchable text while matching the same shaped glyph positions.

Do not publish this proposal as normative until the Application's line/glyph snapshot, PDF semantics and cross-platform golden vectors pass.
