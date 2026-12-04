---
name: finance
description: Finance business semantics for the classroom-management monorepo. Covers money movement and same-room validation, receipt/invoice/acknowledgement/voucher documents, document numbering and Buddhist-era years, PDF and Jinja template contracts, journal vs legacy reads around the double-entry cutoff, exports and statements, budgets, student credits and advance-payment liabilities, custody cash, PromptPay QR, late fees, payment reminders and money history. Use when changing finance services, routers or models; receipt/invoice/PDF templates or layout_version; numbering, reissue or document dates; journal reads, reports, exports, reconciliation or budgets; credits, payables, fines or reminders; or when a total on a document, screen and report must agree.
---

# Finance

This skill owns finance **business semantics**: whether money may move, what a
document means, which clock a number uses, and which table a report must read.
Pure SQL/DDL mechanics, transactions and asyncpg quirks belong to the backend
skill; do not restate them here.

## Scope

Finance only: accounts and transfers, fee collections, payment events, receipts,
invoices, acknowledgements, payment vouchers, deposits, document numbering,
journal/ledger reads, reports and budgets, student credits, custody, payables,
fines, reminders, PromptPay channels, finance attachments and the document
registry.

## When to use

- Changing a finance service, router, model or any code that moves money.
- Adding or altering a receipt, invoice, acknowledgement, voucher, deposit or PDF template.
- Touching numbering, reissue, Buddhist-era year, printed dates or document registry filters.
- Changing journal reads, exports, statements, budgets, reconciliation or the era cutoff.
- Changing credits, advance payments, custody, late fees or payment reminders.
- Touching PromptPay QR, payment channels, attachments or finance void actions.
- Investigating a total that differs between a document, a screen and a report.

## Non-obvious rules

- Validate **both** sides of a transfer, and every entity a money mutation references, against `target_room_id` — not only the source. [ref](references/money-core.md#transfer-validates-both-accounts-in-the-same-room)
- `confirm_payment` needs an actor + `MANAGE_FINANCE`, must reject overpay and must filter `FC.status = 'active'`. [ref](references/money-core.md#confirm_payment-guards-rbac-overpay-closed-collection-paired-date-params)
- A unique index on an event-line table must include the **kind** column (`line_kind`, `doc_type`) in its predicate. [ref](references/money-core.md#event-line-uniqueness-includes-line_kind-in-the-predicate)
- Allocation is integer **satang**; preview and commit call the same pure function, and residue becomes credit. [ref](references/money-core.md#allocation-arithmetic-is-integer-satang-rounding-residue-becomes-credit)
- Receipts are **idempotent** on reissue and invoices are **point-in-time**; the Buddhist year comes from the payment event converted to Asia/Bangkok. [receipts](references/receipts-and-numbering.md#receipts-are-idempotent-invoices-are-point-in-time); [year](references/receipts-and-numbering.md#buddhist-era-year-comes-from-the-payment-event-converted-to-thai-time)
- A nullable key in a unique index does not prevent duplicates; standalone documents need their own partial unique index. [ref](references/receipts-and-numbering.md#documents-with-null-student_payment_id-need-their-own-partial-unique-index)
- Thai PDFs need **static per-weight fonts embedded in the request**; a variable font becomes Type 3 drawings. [ref](references/documents-and-pdf.md#embed-static-per-weight-thai-fonts-in-the-request)
- Itemised amounts and document context are **snapshots**; never recompute them at print time. [ref](references/documents-and-pdf.md#snapshot-line-items-at-issue-time-never-recompute-at-print-time)
- In Jinja, a missing key is not `None`, and `Undefined is not none` is true; set every key and do not default required ones. [ref](references/documents-and-pdf.md#jinja-key-contracts-set-every-key-and-do-not-default-required-keys)
- Merge documents by `student_id`, never by a printed name, and preserve the user's selection order. [ref](references/documents-and-pdf.md#merge-by-student_id-never-by-a-human-readable-name-string)
- Budgets read `finance_transactions` only with **no cutoff clamp** (statements clamp the journal), and a new `reference_type` must be added to every report/budget filter. [budgets](references/journal-and-reports.md#budgets-read-finance_transactions-only-with-no-cutoff-clamp); [reference type](references/journal-and-reports.md#a-new-reference_type-must-be-added-to-every-budgetreport-filter)
- Advance payment is a **liability**; revenue is recognised only when credit is applied. [ref](references/payables-credits-history.md#advance-payment-is-a-liability-not-revenue)
- "Once per day" is claimed in the **database** (`ON CONFLICT DO NOTHING RETURNING`); the loop clock check is `>=`. [ref](references/payables-credits-history.md#once-per-day-sending-is-claimed-in-the-database)
- Automatic late fees use a unique index on the **source bill**; per-student amounts require one `fee_collections` row per student. [ref](references/payables-credits-history.md#automatic-late-fees-unique-on-the-source-bill-amount-from-fcamount)
- Read a snapshot balance **before** soft-deleting the row it came from, or refunds double. [ref](references/payables-credits-history.md#read-a-snapshot-balance-before-soft-deleting-the-row-it-came-from)
- Multi-line vouchers need **one journal per line** and **one PV per voucher** with its own idempotency key. [ref](references/payables-credits-history.md#multi-line-payment-vouchers-journal-per-line-one-pv-per-voucher)

## Reference routing

| If the change is about | Read |
|---|---|
| Transfers, validation, RBAC, batch receive, allocation, QR, custody | [money-core](references/money-core.md) |
| Numbering, reissue, Buddhist year, document dates, pagination | [receipts-and-numbering](references/receipts-and-numbering.md) |
| Fonts, snapshots, Jinja, merging, A4 layout, attachments, void registry | [documents-and-pdf](references/documents-and-pdf.md) |
| Journal vs legacy reads, exports, statements, budgets, timeline | [journal-and-reports](references/journal-and-reports.md) |
| Payables, credits, advance liability, reminders, fines, vouchers | [payables-credits-history](references/payables-credits-history.md) |

## Intentionally not repeated

- Layering, DI, soft delete, audit logging and `response_model` basics: [CLAUDE.md](../../../CLAUDE.md) and [docs/rules/backend.md](../../../docs/rules/backend.md).
- Raw SQL, transactions, row locking, `Decimal` casting and migration mechanics: [docs/rules/backend.md](../../../docs/rules/backend.md) and the backend skill ([../backend/SKILL.md](../backend/SKILL.md)).
- User-facing Thai vocabulary: [docs/glossary.md](../../../docs/glossary.md). Use its words on paper and screen.
- Generic frontend reactivity, forms and downloads: the frontend skill.

## Pre-close checklist

- [ ] Money is conserved: wallet balance, journal lines and the document total agree after the change.
- [ ] A document total and the screen total use the same predicate; a test compares them directly.
- [ ] Boundary tests exist: Thai midnight / Buddhist new year, sequence max (9999), cutoff day, duplicate replay.
- [ ] PDF changes were rendered through Gotenberg and inspected; fonts checked with `pdffonts`, text with `pdftotext`.
- [ ] New document type has `layout_version`, a template branch, registry behavior, correct wording and its own idempotency index.
- [ ] New `reference_type` was added to every report/budget filter, with an endpoint-level test.
- [ ] No full PromptPay ID or account number leaks into a response, preview payload or audit row.
- [ ] Reissue/void paths are idempotent; a failure leaves no partial credit, balance or document row.
