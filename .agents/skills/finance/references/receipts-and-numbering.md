# Receipts and numbering

How finance documents are numbered, when reissue is allowed, and which clock a
document's year and printed date come from. PDF/template mechanics live in
[documents-and-pdf](documents-and-pdf.md).

## Document numbers come from upsert RETURNING and are stored, not derived
<!-- origin: L1375 sha:e243c1bdb756 -->
**Trigger:** adding a numbered document type or changing the sequence allocator.
**Rule:** Allocate with `INSERT ... ON CONFLICT DO UPDATE ... RETURNING`; never `MAX(seq)+1` or a preceding `SELECT ... FOR UPDATE`. Persist the counter, because a derived number changes retroactively when an earlier payment is reverted.
**Correct pattern:** Upsert on the composite key `(room_id, year_be, doc_type)`, increment `last_seq`, and return it in one statement. Losing the race may burn a number; a gap is acceptable, a duplicate is not.
**Verification:** Five concurrent issues get five sequential distinct numbers; separate Buddhist years each restart at `0001`.

## Receipts are idempotent; invoices are point-in-time
<!-- origin: L1392 sha:78b24b5f472b -->
**Trigger:** changing reissue behavior or the unique index for a document type.
**Rule:** Reissuing a receipt returns the original number (HTTP 200); reissuing an invoice burns a new number because it reflects a different outstanding balance. Encode the difference in the index predicate, not only in service code.
**Correct pattern:** `CREATE UNIQUE INDEX ... ON finance_receipts(student_payment_id, COALESCE(legacy_transaction_id, 0), doc_type) WHERE deleted_at IS NULL AND doc_type = 'receipt'`. Normalize nullable keys with `COALESCE(..., 0)` so pre-dual-write bills still participate; also keep both service checks (read-before-write, then catch `UniqueViolationError` and read the winner).
**Verification:** Reissue returns `reused: true` with the same number; an instalment bill yields one receipt per payment event; invoices get a new number each time.

## Buddhist-era year comes from the payment event, converted to Thai time
<!-- origin: L1408 sha:b99bc28f22a4 -->
**Trigger:** computing `year_be` for a receipt or document number.
**Rule:** Use the `finance_transactions.created_at` of the payment event being receipted, not `student_payments.paid_at`, which is overwritten by every instalment. Convert naive UTC to Asia/Bangkok before taking the year.
**Correct pattern:** `aware = naive_utc.replace(tzinfo=timezone.utc)`, then `aware.astimezone(THAI_TZ).year + BUDDHIST_ERA_OFFSET`, in one helper such as `_thai_year_be`. Never call `.astimezone()` on a naive value.
**Verification:** `2026-12-31 16:59 UTC` maps to 2569 and `17:00 UTC` maps to 2570; mid-year and next-year controls pass.

## A receipt belongs to a payment event, not a bill
<!-- origin: L1451 sha:fa053bf01abb -->
**Trigger:** wiring an "issue all receipts" action or deciding whether to send `transaction_id`.
**Rule:** One receipt covers one payment event; a bill may have several events. Omitting `transaction_id` silently issues only the latest event's receipt.
**Correct pattern:** Send `transaction_id` when the user picks an event. Until an event-list endpoint exists, document the known limitation at the call site (for example in `CollectionDetail.vue`) rather than leaving it implicit; idempotent reissue keeps the remaining error mode "missing receipt" rather than "duplicate receipt".
**Verification:** A 500 + 500 instalment bill produces two receipts, one per event; reissue returns the same number.

## Format width is not a limit; enforce sequence max with a named ceiling
<!-- origin: L1472 sha:1cd4a366b6c3 -->
**Trigger:** defining a document template, its route pattern, or the sequence ceiling.
**Rule:** `f"{seq:04d}"` expands past 9999 instead of erroring, while a 4-digit path regex then rejects the document forever. Define one named maximum, raise inside the numbering transaction so the number is not burned, and test the real route at the boundary.
**Correct pattern:** `RECEIPT_SEQ_MAX = 9999` with an actionable message; `if seq > RECEIPT_SEQ_MAX: raise ValueError(...)`. Pair it with a test that opens the last valid number through `GET`, not only a regex check.
**Verification:** Seq 10000 is rejected and `last_seq` stays 9999; seq 9999 is still openable by its document number.

## Point-in-time documents use the issue date, not last paid_at
<!-- origin: L1489 sha:1c214d0ad57f -->
**Trigger:** computing the year of an invoice or any document tied to an outstanding amount.
**Rule:** Receipts use the payment event's time; invoices use the issue time. `paid_at` is the last instalment's time and must not decide an invoice's year.
**Correct pattern:** Pass `event_at = None` for invoices and compute `year_be` from `now(THAI_TZ)`; for receipts use the event's `event_at`. Comment the forbidden `pay["paid_at"]` at the branch.
**Verification:** A bill paid last year and invoiced this year gets this year's sequence; a paid and an unpaid bill issued on the same day share a sequential block.

## Printed document date and number year must share one source
<!-- origin: L1774 sha:f95215a7af71 -->
**Trigger:** changing the printed date, date filtering, or the year source on a document.
**Rule:** The date printed on paper and the year encoded in the number must come from the same expression, not two columns that happen to agree. Use the DB's `CURRENT_TIMESTAMP` for transaction-stable time, not application `now()` across replicas.
**Correct pattern:** Store `event_at` and use `_DOC_DATE = "COALESCE(R.event_at, R.issued_at)"` for filtering, ordering and printing; derive `year_be` from the same `event_at`. Fall back to `issued_at` only for legacy rows and invoices.
**Verification:** Payment-event time and printed date cross the Buddhist year together; filtering by date follows `event_at`; an invoice's `event_at` equals its `issued_at`; legacy fallback works.

## Documents with NULL student_payment_id need their own partial unique index
<!-- origin: L1919 sha:1a9e57c9bc89 -->
**Trigger:** adding a document type that has no bill (deposit, top-up, other standalone evidence).
**Rule:** A unique index containing a nullable column does not prevent duplicates among NULL rows. Give the new type its own partial unique index keyed on something always present, and remember `CREATE UNIQUE INDEX IF NOT EXISTS` cannot change an existing predicate under the same name.
**Correct pattern:** `CREATE UNIQUE INDEX ... ON finance_receipts(legacy_transaction_id, doc_type) WHERE deleted_at IS NULL AND doc_type = 'deposit'`, plus read-before-write and a `UniqueViolationError` catch.
**Verification:** Reissuing the same standalone document returns one row; the deposit sequence is separate from the receipt sequence.

## No-bill documents need their own wording branch
<!-- origin: L1983 sha:eb3e2dbbea3f -->
**Trigger:** adding a `doc_type` that does not reference a bill.
**Rule:** A generic fallback such as "รายการชำระเงิน" implies a bill exists. Add an explicit branch anywhere the document branches on `doc_type` / `is_receipt`, in both backend and frontend copies.
**Correct pattern:** In the template, branch `deposit` to wording such as "รับเงินล่วงหน้า (ยังไม่หักปิดบิลใด)" before the generic fallback; update `receipt.html`, `_document_context` and `ReceiptDetail.vue` together.
**Verification:** The deposit PDF contains none of "เรียกเก็บจาก", "ยอดค้างชำระ" or "ผู้รับแจ้ง", and does contain the no-bill wording; receipts still compute `remaining` from the bill.

## Event-level documents: RETURNING has no alias; key idempotency by payment_event_id
<!-- origin: L4815 sha:26f6d2871fa1 -->
**Trigger:** issuing a receipt/deposit for a payment event rather than a bill.
**Rule:** `INSERT ... RETURNING` has no FROM clause, so a shared column list with a table alias fails there. A `student_payment_id IS NULL` document is not protected by the bill/legacy indexes; key it by `payment_event_id`.
**Correct pattern:** Keep `_EVENT_DOC_COLUMNS` for `SELECT ... FROM ... R` and a stripped `_EVENT_DOC_RETURNING` without `R.`; add a partial unique index on `(payment_event_id, doc_type) WHERE payment_event_id IS NOT NULL AND deleted_at IS NULL`; use a savepoint around the INSERT and read the winner on `UniqueViolationError`.
**Verification:** One event produces one receipt with `student_payment_id IS NULL`; replay returns the same documents with `reused=true`; the event year comes from `event_at`.

## Paginate long acknowledgement documents in the backend (20 rows per page)
<!-- origin: L5214 sha:bb501f3d7dcc -->
**Trigger:** an acknowledgement or any document whose row count is unbounded.
**Rule:** Split pages in the backend/context, not by letting Chromium break the flow, or headers and page numbers disappear. The `.doc` padding applies only to the first page; pages 2+ need their own top padding.
**Correct pattern:** `_ACK_ROWS_PER_PAGE = 20`; build `ack_pages` with page number and `start_index`; repeat `doc_header` and continuation meta on later pages; render totals, notes and signatures only in the last page (`loop.last`); use `break-before: page` and `break-inside: avoid` for signature/summary bands.
**Verification:** 21 rows produce two pages, 20 + 1, with "หน้า 2 / 2", one signature block and one total; a single-page document has no page number. Confirm the rendered Gotenberg A4 PDF, not just the HTML.
