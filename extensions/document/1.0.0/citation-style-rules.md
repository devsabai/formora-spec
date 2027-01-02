# Formora Document Citation Model and Style Rules 1.0.0

**Status:** Draft normative companion to Document Extension 1.0.0  
**Scope:** APA 7, MLA 8, and Chicago 17 Author-Date only. This document does not define Chicago Notes and Bibliography or custom citation templates.

## 1. Canonical source model

A Citation Source is canonical bibliographic metadata. In-text citation markers and generated bibliography entries are derived projections and MUST NOT be persisted as authoritative formatted text.

The eight source types are: `book`, `journal-article`, `webpage`, `conference-paper`, `report`, `thesis`, `dataset`, and `other`.

### 1.1 Authors and editors

Each `author` and `editor` element MUST use exactly one representation:

- **Legacy literal:** non-empty character data and no child element. This representation is retained for compatibility and lossless round-trip. A consumer MUST treat the literal as an opaque display name and MUST NOT guess given/family components.
- **Structured personal name:** one `person-name` child containing optional `given`, required `family`, optional `suffix`. `given` and `family` are trimmed non-empty strings when present. `suffix` is a trimmed non-empty string when present.
- **Structured corporate name:** one `corporate-name` child containing trimmed non-empty text. Corporate names MUST NOT be inverted or abbreviated unless the selected style rule explicitly requires it.

A structured person MUST provide at least one of given or family; family is required for style formatting that sorts by family name. A consumer MUST diagnose an invalid or incomplete structured name rather than infer missing components.

Author/editor order is source order and is significant. Authors take precedence over editors for citation identity. Editors are used as the primary names only when no author is supplied. If neither exists, the title is the citation identity.

Legacy literal names remain usable as a single display unit. Style-specific initials, inversion, and surname sorting MUST NOT be synthesized from ambiguous legacy strings. The output MUST include a diagnostic that a legacy name was rendered literally.

### 1.2 Dates

The `issued` and `accessed` values use XML Schema `xs:date` lexical form for full dates. The canonical model additionally permits year-only (`YYYY`) and year-month (`YYYY-MM`) values in the 1.0 draft; validators MUST accept exactly these three precisions and reject invalid calendar dates.

Date precision is preserved. Style renderers MUST NOT invent missing month/day values. APA 7 and Chicago 17 Author-Date render the year component for in-text citation. MLA 8 does not use publication date as the default in-text key. Bibliography rendering uses only the date components required by the selected source type and style. Missing issued date is represented according to each style's explicit no-date rule; a consumer MUST NOT invent a date.

Bibliography date display is normative:
- **APA 7 webpage:** full date renders `(YYYY, Month D)`; year-month renders `(YYYY, Month)`; year-only renders `(YYYY)`. Other APA 7 source types render the year component only.
- **MLA 8:** a full date renders `D Month YYYY`; year-month renders `Month YYYY`; year-only renders `YYYY`.
- **Chicago 17 Author-Date webpage:** a full date renders `Month D, YYYY`; year-month renders `Month YYYY`; year-only renders `YYYY`. A supplied accessed date uses the same precision-preserving `Month D, YYYY` / `Month YYYY` / `YYYY` display after the label `Accessed`. Other Chicago 17 Author-Date source types render the year component only.

Month names are English full month names. Day numbers are unpadded. Any same-author/year disambiguation suffix is attached directly to the year component before the month/day. These display rules do not change the canonical XML date value.

### 1.3 Citation field keys

The canonical `fields` map uses these keys when the corresponding value is available:
- `thesis-type`: thesis designation such as `Doctoral dissertation` or `Master's thesis`; do not substitute `edition`.
- `repository`: repository or data repository name.
- `version`: dataset or source version label.
- `other-contributors`: other contributors in the citation's display order, as a single preserved string.
- `number`: a source/container number when the selected style requires one.

These keys supplement source-specific keys such as `publisher`, `institution`, `report-number`, `container-title`, `volume`, `issue`, `pages`, `edition`, `doi`, `url`, `issued`, and `accessed`. Consumers MUST preserve unknown field keys for lossless round-trip.

### 1.4 Source type matrix

The following table is normative. “Supported” means the renderer has a defined entry template and in-text behavior. “Diagnostic only” means the source remains valid canonical data but MUST NOT produce a fabricated formatted entry.

| Source type | APA 7 | MLA 8 | Chicago 17 Author-Date |
|---|---|---|---|
| book | Supported | Supported | Supported |
| journal-article | Supported | Supported | Supported |
| webpage | Supported | Supported | Supported |
| conference-paper | Supported | Supported | Supported |
| report | Supported | Supported | Supported |
| thesis | Supported | Supported | Supported |
| dataset | Supported | Supported | Diagnostic only |
| other | Diagnostic only | Supported using core elements | Diagnostic only |

An implementation MUST report the exact unsupported style/source-type combination and MUST NOT fall back to a different style or a generic punctuation template.

## 2. Shared rendering model

A generated bibliography uses only sources referenced by at least one in-text `citation` marker in the same Document. Each source appears once unless the style's disambiguation rules require a distinct entry. Duplicate source IDs are invalid.

In-text rendering resolves the source identity as follows:

1. Structured personal names use the family component.
2. Structured corporate names use the full corporate name.
3. Legacy literal names are emitted as one opaque literal and generate a diagnostic.
4. If no author/editor exists, use a shortened title according to the style rule.
5. A locator is appended only when present. The consumer MUST NOT invent page numbers or locator labels.
6. Prefix and suffix are preserved verbatim around the generated citation, separated from the generated core by one space when non-empty.
7. With `suppress-author=true`, omit the author identity from the generated core; do not omit the year/title or locator.
8. A citation's `source-ref` MUST resolve to exactly one source.

## 3. APA 7

### 3.1 In-text citations

- One author: `(Family, Year)`.
- Two authors: `(Family1 & Family2, Year)`.
- Three or more authors: `(Family1 et al., Year)`.
- Corporate author: use the corporate name; no abbreviation is inferred.
- No author: use a shortened title in quotation marks for a webpage/article-like work, or italic-title treatment for a standalone work.
- No issued year: use `n.d.`.
- Locator: append `, p. {locator}` when the locator is a single page token; append `, pp. {locator}` for a page range; otherwise append `, {locator}` unchanged.
- Suppressed author: `(Year, locator)`, omitting the author identity.

### 3.2 Reference entries

APA 7 entries use author, date, title and source in that order. Structured personal names render as Family, Initials. (Suffix follows initials, separated by a comma.) Corporate names render in full. Two authors are joined by `&`; three through twenty authors list all names, with `&` before the final name. More than twenty authors list the first nineteen, an ellipsis, and the final author.

- **book:** Author. (Year). *Title* (edition when present). Publisher. DOI/URL when present.
- **journal-article:** Author. (Year). Article title. *Container Title, Volume*(Issue), pages. DOI/URL when present.
- **webpage:** Author. (Full date when available; otherwise year or n.d.). Page title. Site name when distinct from author. URL. Access date is omitted unless the content is designed to change over time.
- **conference-paper:** Author. (Year). Paper title. In *Proceedings title* (pages when present). Publisher/organizer when present. DOI/URL when present.
- **report:** Author or institution. (Year). *Report title* (report number when present). Publisher only when distinct from author. DOI/URL when present.
- **thesis:** Author. (Year). *Title* [thesis type, Institution]. Repository when present. URL when present. The optional `thesis-type` field supplies the designation (for example, `Doctoral dissertation` or `Master's thesis`); when absent, use `Thesis`. The `edition` field MUST NOT be used as a thesis designation.
- **dataset:** Author. (Year). *Dataset title* [Data set]. Repository/publisher. DOI/URL when present.
- **other:** unsupported; emit a diagnostic and no formatted entry.

Missing elements are omitted. Do not output empty punctuation placeholders. Publisher place is not rendered. DOI is rendered as an https://doi.org/ URL. When both DOI and URL exist, DOI takes precedence. If the final source element is a DOI/URL, APA 7 MUST NOT append a terminal period after that URL.

## 4. MLA 8

### 4.1 In-text citations

- Structured personal author: `(Family)`; two authors: `(Family1 and Family2)`; three or more: `(Family1 et al.)`.
- Corporate author: `(Corporate Name)`.
- No author: use a shortened title matching the Works Cited entry.
- Publication date is not part of the default in-text key.
- Locator is appended after the name/title with a separating space; page numbers are emitted without a label. Other locators are preserved verbatim.
- Suppressed author omits the author key but retains title/locator only when required to disambiguate the source.

### 4.2 Works Cited entries

MLA 8 uses core elements in this order when applicable: author, title of source, title of container, other contributors, version, number, publisher, publication date, location. Missing elements are omitted; no `n.d.` placeholder is emitted. Titles of self-contained works and containers are italicized; titles of parts/articles are quoted. A trailing period terminates each entry. A container title is followed by a comma.

- **book:** Author. *Title*. Publisher, date. DOI/URL when available.
- **journal-article:** Author. “Article Title.” *Journal Title*, vol. Volume, no. Issue, date, pp. Pages. DOI/URL.
- **webpage:** Author. “Page Title.” *Website*, publisher when distinct, date, URL. Access date only when needed to identify an unstable or undated page.
- **conference-paper:** Author. “Paper Title.” *Proceedings/Conference Title*, other contributors when supplied, publisher, date, pages, DOI/URL.
- **report:** Author/institution. *Report Title*. Publisher, report number, date, URL.
- **thesis:** Author. *Title*. Institution, year. The optional `thesis-type` field supplies the designation; when present, it and the repository are included as other contributor/container information. The `edition` field MUST NOT be used as a thesis designation.
- **dataset:** Author. *Dataset Title*. Repository, version when supplied, date, DOI/URL.
- **other:** assemble supplied core elements in the defined order; if title is absent (the schema requires it) or no meaningful source/container identity can be formed, emit a diagnostic.

Structured personal names render as Family, Given. Only the first author is inverted; subsequent authors remain Given Family. Two authors are joined by `, and`; three or more use first author followed by `et al.`. Corporate names remain unchanged. Legacy literal names are emitted as supplied and diagnosed.

## 5. Chicago 17 Author-Date

### 5.1 In-text citations

- One author: `(Family Year)`.
- Two authors: `(Family1 and Family2 Year)`.
- Three authors: `(Family1, Family2, and Family3 Year)`.
- Four or more authors: `(Family1 et al. Year)`.
- Corporate author: `(Corporate Name Year)`.
- No author: use a shortened title and year.
- No issued year: use `n.d.`.
- Locator follows the year after a comma: `(Family Year, locator)`.
- Suppressed author omits the author identity and retains year/locator.

### 5.2 Reference list entries

- **book:** Author. Year. *Title*. Publisher.
- **journal-article:** Author. Year. “Article Title.” *Journal Title* Volume (Issue): Pages. DOI/URL.
- **webpage:** Author. Year. “Page Title.” *Website*. Month Day, Year when available. URL. If no date is available, use `n.d.` and include accessed date when supplied.
- **conference-paper:** Author. Year. “Paper Title.” Paper presented at Conference Name, location/date when supplied. Proceedings/publisher and DOI/URL when available.
- **report:** Institution/author. Year. *Report Title*. Report number. Publisher. URL.
- **thesis:** Author. Year. “Title.” Thesis type, Institution. Repository/URL when available. The optional `thesis-type` field supplies the designation; when absent, use `Thesis`. The `edition` field MUST NOT be used as a thesis designation.
- **dataset:** diagnostic only.
- **other:** diagnostic only.

Structured personal names render Family, Given. Two authors list both; three authors list all; four or more list the first author followed by `et al.`. Corporate names remain unchanged. Legacy literal names are emitted as supplied and diagnosed. Publisher place is omitted.

## 6. Sorting and disambiguation

Bibliography/Works Cited entries are sorted by the first author/editor family name or corporate name, case-insensitive using the document locale; title is the secondary key. No-author entries sort by title. The source document order MUST NOT affect the result.

When multiple works share the same author identity and year in APA 7 or Chicago 17 Author-Date, assign year suffixes `a`, `b`, `c` in title sort order and use the suffixed year in both in-text citations and bibliography. MLA 8 does not append year suffixes; distinguish same-author entries by shortened title in-text.

## 7. Diagnostics and conformance

A renderer MUST emit a stable diagnostic when:
- a legacy literal name prevents style-specific name inversion or initials;
- a source type/style combination is marked diagnostic-only;
- a required style field is absent and no style-defined omission rule applies;
- a date value is invalid or has unsupported precision;
- an author/editor structured name is incomplete;
- a citation references a missing source.

Unsupported entries are omitted from generated output, but their canonical source records and citation markers remain intact. Generated formatting MUST NOT mutate canonical XML metadata.

A conformance suite MUST include, at minimum, personal and corporate authors, one/two/three-plus authors, editors, each of the eight source types, partial and missing dates, DOI and URL precedence, missing optional fields, locators, suppress-author, prefix/suffix, repeated author/year disambiguation, legacy literal names, and every diagnostic-only matrix cell.
