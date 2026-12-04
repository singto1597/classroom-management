# Journal and reports

Read-side rules across the legacy single-entry table, the double-entry journal,
exports, statements, budgets and the money timeline. Mutation mechanics live in
[money-core](money-core.md); document rendering in
[documents-and-pdf](documents-and-pdf.md).

## Excel export consolidates transfer legs before writing
<!-- origin: L572 sha:ba85e6c66168 -->
**Trigger:** exporting transaction history to Excel, or changing transfer shape.
**Rule:** A transfer writes two rows (out + in) sharing `transfer_group_id`; writing both makes income and expense look larger than the money that actually left the room.
**Correct pattern:** `_consolidate_transfers` pairs legs by group id and keeps the expense leg as the representative; strip `โอนออก:` / `รับโอน:` prefixes once. Helper builders must return `(where_sql, params, label)` with placeholders starting at `$2` when `$1` is already `room_id`; never split SQL from its params.
**Verification:** A 400 transfer leaves summary income/expense unchanged while detail rows still show the movement; timestamps are passed as `datetime`, not strings.

## Time-based routing between single-entry and double-entry (strangler)
<!-- origin: L587 sha:d9c8f987fe4a -->
**Trigger:** adding or changing a read path that spans the `CUTOFF_DATE` era boundary.
**Rule:** Choose by the whole requested range: entirely before cutoff => legacy, entirely at/after => journal, crossing/open-ended => merged. Merge reads legacy only up to the day before cutoff and journal from cutoff on, normalizes time zones before sorting, and never counts the same movement twice. Accounting statements are journal-native and clamp to the cutoff.
**Correct pattern:** Three-way router; `_get_transactions_merged` slices the combined window; journal entries translate back to `TransactionResponse` with integer synthetic ids (journal UUIDs are not reusable); opening balances are excluded from period revenue but included in net worth; revenue ledgers are auto-provisioned on write; reverts of pre-cutoff rows are frozen.
**Verification:** Pre-cutoff, post-cutoff and straddling queries return legacy, journal and merged results respectively with no double count; boundary rows (31 Aug / 1 Sep) are covered; statements clamp with a Thai note.

## Excel summaries exclude transfers; journal export has its own period helper
<!-- origin: L894 sha:fea185fa7c11 -->
**Trigger:** changing summary totals or adding a general-journal export.
**Rule:** Transfers are internal asset movement, not income or expense; include them in detail but exclude them from summary totals and category sheets. Do not reuse the transaction period resolver for journal export.
**Correct pattern:** Tag transfers in both formatters (`is_transfer`, or `transfer_group_id is not None` and `type="โอนเงินระหว่างบัญชี"`); compute `income_total`/`expense_total`/`net` from non-transfer rows; add `_resolve_inclusive_period` using `DATE(col) BETWEEN`, rejecting month/year mixed with start/end or start > end; journal rows print header fields only on the first line of an entry and debit total equals credit total.
**Verification:** Legacy and v2 summaries both ignore a 400 transfer; the journal file is balanced; month/range filters and validation return the expected statuses.

## Reconciliation treats finance_accounts.balance as truth and mirrors into equity
<!-- origin: L916 sha:4fe74394a779 -->
**Trigger:** building or running the legacy-vs-journal reconciliation tool.
**Rule:** Direction is journal <- legacy. Measure each account's difference with the same filters as summary v2, then post an adjustment whose mirror leg is equity `3001` (separate from opening-balance `3000`), never revenue or expense.
**Correct pattern:** One `LEFT JOIN LATERAL` per asset ledger (`ORDER BY id LIMIT 1`), filtering `JE.deleted_at IS NULL AND JE.status <> 'voided'`; positive diff = asset Dr / equity Cr, negative = reverse; one `adjustment` entry per account with metadata; round and threshold to 0.01; auto-provision missing ledgers; CLI is dry-run by default with `--apply` in one transaction and an audit row.
**Verification:** Apply makes journal net equal legacy; a second run produces zero; an over-state produces a Cr asset adjustment; missing ledger is provisioned; server-id resolution and room scope are tested.

## Enterprise export separates data fetch from workbook building
<!-- origin: L949 sha:eae1871c7791 -->
**Trigger:** adding sheets or columns to the Excel export.
**Rule:** Fetch data into dicts first, build the workbook second. Sheet tab names must be <= 31 characters or openpyxl raises. Receivables/collection data are real-time as of export, not cut off by era.
**Correct pattern:** Async `_fetch_*` helpers returning dicts (collection register, receivables, GL, trial balance, income statement, balance sheet); exclude void/deleted entries everywhere; normalize JSONB metadata before `.get`; short tab names with the full title in A1; tab colors, filters, freeze panes and money formats; no pandas for styled export.
**Verification:** Enterprise tests compare sheet counts and deep SQL numbers; GL/TB/PL/BS balance; audit trail columns populate; voided rows are excluded; sheet-name assertions are updated with layout changes.

## Balance sheet must compute liabilities; never hardcode zero
<!-- origin: L1084 sha:b941dc02fed2 -->
**Trigger:** changing the balance sheet or its equation.
**Rule:** The printed equation is `assets = liabilities + equity + retained`; comparing only equity + retained flags a false imbalance as soon as a liability ledger exists. Include every component the document prints.
**Correct pattern:** Sum `tb["ledgers"]` with `account_type == 'liability'` (their balance is already `Cr - Dr`, so do not negate); add `total_liabilities_and_equity`; compare `is_balanced` to that. Unknown account types should surface as unbalanced rather than be silently folded into an expense.
**Verification:** A `Dr expense / Cr liability` ledger yields `liability_total > 0` and `is_balanced is True`; the BS sheet lists liabilities and a real break still flags false.

## Legacy-only rows at the era boundary need backfill; do not change the reader
<!-- origin: L1200 sha:eaac79522bac -->
<!-- origin: L1227 sha:b223dc8f1372 -->
**Trigger:** a row exists in `finance_transactions` but is invisible to both readers around the cutoff.
**Rule:** Visibility is decided by the row's Thai date, but journal existence depends on whether dual-write code was running; rows written in the first hours of 1 Sep Thai can fall through both. Migrating with dual-write requires a backfill step, not just a reader change.
**Correct pattern:** Candidate rows are `deleted_at IS NULL`, Thai date >= cutoff, and `NOT EXISTS` any journal (including voided) matching `legacy_transaction_id` or `transfer_group_id`. Backfill in dry-run-by-default, rollback the dry-run transaction (ledger provisioning can write), group transfer legs into one journal, use the original `created_at` as `transaction_date`, and copy the same metadata keys as live dual-write. Never backfill pre-cutoff rows. Report prior reconcile adjustments, because those already compensated for the missing rows and will double assets after backfill.
**Verification:** The straddling row is invisible before and visible once after backfill, with no double count in merged reads; pre-cutoff rows are never touched; backfill is idempotent; reverts void backfilled journals; the Thai month is preserved.

## Budgets read finance_transactions only, with no cutoff clamp
<!-- origin: L1310 sha:0cbeae72e306 -->
**Trigger:** changing budget usage queries or sharing a helper with statements.
**Rule:** `finance_transactions` is a dual-write mirror that has rows from both eras, so budgets read it alone and do not clamp at the cutoff; reading it together with the journal double-counts. This is deliberately the opposite of the statement rule.
**Correct pattern:** Budget usage from `finance_transactions`, excluding transfers with `transfer_group_id IS NULL`; opening-balance and reconcile-adjustment entries have no rows there, which is correct. Comment the intentional difference and do not refactor the two paths into one helper.
**Verification:** Pre-cutoff legacy rows count; post-cutoff rows count once even though a journal row also exists; a straddling period equals `X + Y`; add then revert returns to zero with both `deleted_at` and `voided` set.

## A new reference_type must be added to every budget/report filter
<!-- origin: L1902 sha:4e9e27f473c0 -->
**Trigger:** adding a journal `reference_type`, especially a new revenue path.
**Rule:** Post-cutoff budgets filter on a hardcoded list of reference types. A missing type is silently excluded from the report with no error. Revenue from credit application must be counted, while advance receipts must remain liabilities.
**Correct pattern:** Grep every `reference_type` predicate in `backend/services/finance/` and update them together. Mirror rows for advance receipts keep `category_id = NULL` so legacy expenditure clauses do not count the receipt as revenue. Add a test that calls the budget endpoint, not one that reads the journal directly.
**Verification:** Removing `student_credit_apply` from the filter makes the budget-overview test fail.

## Money timeline: keep both UNION branches and use a three-key cursor
<!-- origin: L4983 sha:56525f87d73d -->
**Trigger:** building a combined payment-event / custody / transaction history.
**Rule:** Never drop a UNION branch that holds a parameter, or asyncpg cannot infer its type. `occurred_at` is not unique, so a single-key cursor skips or duplicates rows. Voided rows stay visible with their status.
**Correct pattern:** Keep both branches and filter kind with a parameter (`AND $n::text <> 'handover'`); cursor is `base64url("{iso}|{kind}|{id}")` with `(occurred_at, kind, id) < (...)`; use the same `COALESCE(event_at, created_at)` in SELECT, date filter and cursor; compare Thai-day bounds via `AT TIME ZONE 'Asia/Bangkok'`; do not JOIN lines/documents in the main query, batch-load them after pagination.
**Verification:** Equal timestamps neither skip nor repeat; Thai-day edges convert correctly; voided rows render; malformed cursors return 400; the service remains read-only with no money lock or audit.

## Receiving a debt is Dr wallet / Cr receivable, not a transfer
<!-- origin: L5114 sha:47c31f658c1a -->
**Trigger:** classifying journal entries for the money history.
**Rule:** Receivables are assets but not wallets. Counting every asset line as a wallet makes a debt payment look like a transfer with a negative amount.
**Correct pattern:** Split `asset_lines` into `ar_lines` (codes in `AR_LEDGER_CODES`) and `cash_lines`; decide income/expense/transfer from cash lines; add an AR-payment branch before transfer (`cash_dr > 0 and ar_cr > 0` => income, amount = `cash_dr`); AR-only journals return `None` because no money moved.
**Verification:** An accrual payment classifies as income, not transfer; issuing an invoice does not appear in the money movement registry; credit top-up alone remains visible.
