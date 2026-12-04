# Documents and PDF

Contracts for finance documents rendered through Gotenberg/Chromium and Jinja:
fonts, snapshots, templates, merging, A4 layout, attachments and void dispatch.
Numbering rules live in [receipts-and-numbering](receipts-and-numbering.md).

## Embed static per-weight Thai fonts in the request
<!-- origin: L1421 sha:dae13a024169 -->
**Trigger:** rendering Thai finance PDFs or changing `@font-face` / PDF infrastructure.
**Rule:** Do not use `reportlab` (no harfbuzz shaping). Send fonts with the request as base64 data URIs, and use static per-weight files; a variable font makes Chromium fall back to Type 3 glyph drawings.
**Correct pattern:** One constants map (`{"regular": ("NotoSansThai-Regular.ttf", 400), "bold": (...700)}`), one `@font-face` per file with the same family and a fixed `font-weight`, `font-display: block`, and Gotenberg margins set to `0` so the template owns spacing.
**Verification:** `pdffonts` shows an embedded CID TrueType font (`emb yes sub yes`), not `Type 3`; the rendered HTML contains two `data:font/ttf;base64,` URIs and no unresolved `{{`.

## Grepping compressed PDF bytes gives false negatives
<!-- origin: L1443 sha:e197dbbc5529 -->
**Trigger:** writing a test or script that asserts an embedded font or text in a PDF.
**Rule:** PDF 1.5+ puts dictionaries in Flate-compressed object streams; decompress before searching. Prefer `pdffonts` / `pdftotext` as the arbiter, and do not judge embedding by file size (Chromium subsets fonts).
**Correct pattern:** Inflate every stream before looking for `/FontFile2`; parse both `bfchar` and `bfrange` in `ToUnicode`; assert Thai text with `pdftotext -enc UTF-8`.
**Verification:** The test helper finds the embedded TrueType font and the expected Thai text, including U+0E33.

## Snapshot line items at issue time; never recompute at print time
<!-- origin: L1835 sha:3f481f4c7db2 -->
**Trigger:** building an invoice/acknowledgement with an itemised breakdown.
**Rule:** The breakdown is part of the stored amount, so it must be a snapshot. Recomputing after partial payment produces a document whose rows disagree with its own headline total.
**Correct pattern:** Store `line_items JSONB` when issuing; keep `due_date` as an ISO string; `json.loads` it on read (asyncpg returns jsonb as `str`) and accept only a list of dicts; define `collection_amount = amount + paid_total_after` so the three meta rows agree; when truncating to N rows, print the stored headline `amount`, not the sum of visible rows.
**Verification:** Reprint after a partial payment is byte-for-byte the same breakdown; 15 bills print 12 rows plus "และอีก 3 โครงการ" while the total stays the stored amount.

## PDF page padding belongs to each document element, not body
<!-- origin: L1849 sha:36cad1e8894c -->
**Trigger:** combining multiple documents into one PDF with page breaks.
**Rule:** When a box fragments across pages, `padding-top` applies only to its first fragment and `padding-bottom` only to its last. Padding on `body` therefore disappears on pages 2..N.
**Correct pattern:** `body { margin: 0; padding: 0; }` and `.doc { padding: 14mm 14mm 10mm; }`, with `break-after: page` (plus the legacy `page-break-after`). Measure the real PDF, because a Chromium screenshot renders continuous flow and hides the loss.
**Verification:** The top margin is identical on every page; a combined PDF has one `.doc` per document and N-1 page-break divs.

## Jinja key contracts: set every key, and do not default required keys
<!-- origin: L1963 sha:f528ffc16f64 -->
<!-- origin: L2671 sha:4aa905f159cc -->
<!-- origin: L2680 sha:14bde005665d -->
**Trigger:** adding a document type, splitting a template into partials, or adding `{% include %}` / formatter usage.
**Rule:** `{{ Undefined }}` renders empty, but `"{:,.2f}".format(Undefined)` and `{% include Undefined %}` raise. A missing key is not the same as a key set to `None`, and `Undefined is not none` is true. Never add a default to a key the code is required to set; it turns a loud failure into a wrong document.
**Correct pattern:** `_document_context` sets every key unconditionally (as `None` / `[]`) and then overwrites real values; set `keep_trailing_newline=True` in `_get_template`; for partial selection let a missing `body_template` fail loudly, and grep every caller that renders the template without the builder.
**Verification:** Deposit/receipt/voucher contexts all render; tests call the real `_document_context`, not a hand-built context with all keys; removing a pinned `None` key makes the test fail.

## Count PDF pages by the full page-break class, not a prefix
<!-- origin: L2358 sha:ef08829a1bb8 -->
**Trigger:** asserting page count in generated HTML.
**Rule:** `<div class="doc-title">` also starts with `<div class="doc`, so a prefix count doubles a one-page document. Use an unambiguous full token and suspect the counter when the result is exactly twice the expectation.
**Correct pattern:** `DOC_BREAK = '<div class="doc doc-break">'` and `return html.count(DOC_BREAK) + 1`, with the trap recorded in the helper docstring.
**Verification:** A deduped one-page bundle counts as one page and the audit records one receipt number.

## Merge by student_id, never by a human-readable name string
<!-- origin: L2468 sha:8d880d4dd996 -->
<!-- origin: L2485 sha:75bcd71a884e -->
**Trigger:** combining several documents into one file.
**Rule:** A name snapshot is not identity: nicknames change and two students may share one. Nullable keys from `ON DELETE SET NULL` must not be merged at all. Grouping must also preserve the user's selection order, including ungrouped documents.
**Correct pattern:** Merge key `(student_id, doc_type, status)`, returning `None` when `student_id` is null or the type is not mergeable. Build an ordered list of first-seen keys and buckets; do not sort or use `itertools.groupby`. Keep invoices out of the mergeable set. Pin bill-only context keys to `None`.
**Verification:** Two students with identical names never merge; null-student documents stay separate; voided and active never mix; `[A1, B1, A2]` produces A1, A2 then B1 in first-seen order.

## Jinja whitespace control: choose the side, and never echo comment delimiters
<!-- origin: L2517 sha:5b691a21bd9b -->
**Trigger:** editing a template that must keep the existing branch byte-identical.
**Rule:** A tag on its own line always contributes newline and indentation. `{%-` trims the left side and `-%}` the right; use the side that matches. A Jinja comment closes at the first `#}`, so writing a comment delimiter inside the comment body can terminate it early and leak text onto the page with no error.
**Correct pattern:** Compare full rendered strings, not visual diffs, and count blank lines before/after. Describe delimiters in prose inside comments instead of printing them.
**Verification:** The new branch leaves the legacy single-document output byte-identical, and template mutants are re-run after any text shift.

## v2 dispatch lives in one context builder and reads snapshots only
<!-- origin: L4842 sha:1675c46d7b12 -->
**Trigger:** adding a template version or document layout for receipts.
**Rule:** Choose the template in `_document_context` only, so single and combined printing cannot diverge. v2 documents print from `line_items` + `document_meta` and never JOIN a live bill. The legacy registry filters `layout_version = 1`; the detail endpoint must not filter, or v2 documents cannot be reopened.
**Correct pattern:** Dispatch on `layout_version >= 2` at one point; set every legacy key as `None`/`[]` plus v2 keys; choose the partial with `body_template`, falling back with a warning for unsupported v2 types; declare every response field in the Pydantic model.
**Verification:** Renaming a live collection does not change a reprinted v2 receipt; legacy HTML stays byte-stable; the registry hides v2 but `get_receipt` returns it.

## Two document eras use different shells; select by body_template
<!-- origin: L5063 sha:18654572b660 -->
**Trigger:** adding a shell for new layout documents or changing the shared A4 shell.
**Rule:** Select the shell from `body_template` ending in `_v2.html`, not from `layout_version`, because RPT has no layout version. VOID chrome belongs to the shell only, so partials must not draw their own banner. Keep v2 shell CSS comments in English, since tests scan rendered HTML for Thai strings.
**Correct pattern:** New `receipt_v2.html` with one `<style>`, `@page { size: A4; margin: 0; }`, and `.doc` padding 13/15/11; `.v2-doc` flex wrapper versus `.legacy-doc` block; `{% import ... as m with context %}` for shared macros.
**Verification:** Legacy bundles produce the exact old digest; every one of the eight partials contains zero `void-banner`; mixed bundles keep legacy styling; assert CSS with regex, not substring.

## Finance documents print the formal full name, not a nickname
<!-- origin: L5079 sha:986d67131d0e -->
**Trigger:** changing a name shown on a bill, receipt, invoice or PDF.
**Rule:** Use the formal full name (prefix + first + last), never nickname. Do not assemble names separately in each SQL query or Vue view.
**Correct pattern:** Backend `_full_name(row)` in `services/finance/helpers.py`; frontend `displayName()` includes `prefix` and no nickname parentheses; finance response types carry `prefix: string | null`. Nicknames remain allowed only in informal contexts.
**Verification:** `issued_to_name` is the full name; frontend name tests lock the policy; every finance type that prints a name includes `prefix`.

## Every document issuer must write layout_version = 2 itself
<!-- origin: L5090 sha:78f47b8b4397 -->
**Trigger:** issuing a new document type or changing the design of existing documents.
**Rule:** The column default is 1, so an issuer that omits `layout_version` keeps printing the legacy design. Set it explicitly in every issuer. Never backfill old documents, because their reprint must match the paper already distributed.
**Correct pattern:** Add `layout_version = 2` to each INSERT in `receipts.py`; pin legacy rows in tests with a fixture (`_pin_legacy_layout`) instead of weakening the legacy registry; keep dates and Thai words out of v2 shell CSS comments.
**Verification:** PV/DEP/INC/INV print the new design; legacy-filter tests still see their expected rows; the regression digest for legacy documents does not move.

## Wide A4 tables use table-layout: fixed
<!-- origin: L5126 sha:c0a5b50fbd3c -->
**Trigger:** adding a table with more than six columns to a PDF template.
**Rule:** Auto layout plus `nowrap` headers can exceed the content width and push the frame past the right margin. Use fixed layout and allow headers to wrap.
**Correct pattern:** A `pv-items` class with `table-layout: fixed; width: 100%`, reduced horizontal padding, `white-space: normal` headers, and a flexible detail column; hide a row that has no snapshot data rather than printing "-".
**Verification:** Render the real Gotenberg PDF and measure the longest horizontal line (it should end at the content edge); HTML-only tests cannot catch this.

## Finance attachments: signed URLs, atomic writes, sanitized PDFs
<!-- origin: L5151 sha:5f5a726c6eb3 -->
**Trigger:** adding or changing evidence attachments on finance documents.
**Rule:** Private files are served by HMAC signed URL, not static or Bearer. Write the file before inserting the row, sanitize uploaded PDFs, and check permission on every GET. Declare every response field (`transaction_id` included) or FastAPI silently drops it.
**Correct pattern:** HMAC over `finance-file:v1:{id}:{variant}:{viewer}:{exp}`; `tmp/*.part` → fsync → `os.replace`; containment via `os.path.commonpath`; `PdfWriter` rewrite with page limit; append attachments after Gotenberg in a threadpool; batch uploads of five.
**Verification:** Storage/signing/attachment tests cover unauthorized GET, traversal attempts, sanitized PDFs, and create-then-upload; the uploader spec covers the frontend.

## Document registry: backend decides void_target, frontend never guesses
<!-- origin: L5189 sha:10f0e4bd74e3 -->
**Trigger:** adding a void action for a document type in the registry.
**Rule:** `doc_type` alone does not identify the source table or id, so the backend computes `void_target` and the frontend dispatches on its method. Declare `void_target` on both list and detail models.
**Correct pattern:** Pure `resolve_void_target()` (event before legacy, CERT never falls back to legacy, RPT uses draft/final, voided/deleted => `None`); include `legacy_transaction_id`, voucher/batch ids and `deleted_at` in both UNION branches; one frontend dispatcher; use `Boolean(void_target)` during rolling deploy; legacy revert takes no reason.
**Verification:** Per-doc-type target tests pass; a 409/400 keeps the modal open; after a successful void, rows sharing the same method+id are removed.
