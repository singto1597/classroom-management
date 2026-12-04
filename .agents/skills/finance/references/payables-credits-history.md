# Payables, credits and history

Rules for what a student owes, how advance money and credits are classified,
how reminders and automatic fines behave, and how payables documents and
vouchers are issued. Core money movement lives in [money-core](money-core.md).

## Document amount must use the same predicate as the debtor screen
<!-- origin: L1818 sha:d5504f3ab2e1 -->
<!-- origin: L5202 sha:989337fc29d9 -->
**Trigger:** issuing an invoice/acknowledgement for an outstanding total, or changing the debtor predicate.
**Rule:** The amount printed on the document and the amount shown on the debtor/individual screen must come from the same predicate. Do not filter `collection_kind` only on the document side; fines are part of what a student owes.
**Correct pattern:** Share the outstanding predicate between `get_all_debtors` / individual account and `_load_student_outstanding` / `_list_room_debtors`; remove `collection_kind = 'project'` from both the aggregate invoice and ACK collection. Fines keep their own per-fine invoice, while the aggregate is the whole outstanding at issue time. Change the aggregate title to "N รายการ" because rows may be fines.
**Verification:** The invoice amount equals `GET /finance/debtors` for the same student and also matches a literal expected total; a room-wide issue includes students who owe only fines.

## Advance payment is a liability, not revenue
<!-- origin: L1886 sha:bb9b9a7ee997 -->
**Trigger:** implementing prepayment, credit top-up, or any money received before a bill exists.
**Rule:** Money not yet tied to a delivered service is a liability. Recognise revenue only when the credit is applied. Do not credit revenue on receipt.
**Correct pattern:** Top-up = Dr asset / Cr liability 2099 (revenue +0); apply = Dr liability 2099 / Cr revenue (revenue here only). Ledger 2099 has `legacy_account_id IS NULL` so it is invisible to account-diff scanning, while the Dr leg always posts to the real wallet's asset ledger. Never use `_resolve_category_ledger` for the holding leg, because it returns revenue/expense.
**Verification:** After a 1000 top-up, revenue `SUM(credit-debit)` is unchanged and liability is +1000; applying 500 moves revenue +500 and liability -500; reconcile sees no fake diff; the balance-sheet equation holds.

## Read a snapshot balance before soft-deleting the row it came from
<!-- origin: L1948 sha:487e705af523 -->
**Trigger:** undoing a credit application or any operation that reads a snapshot and deletes/changes that row.
**Rule:** `student_credits.balance_after` is a snapshot, not a running total. Reading the current balance after soft-deleting the entry returns the already-restored value, so adding again doubles the refund.
**Correct pattern:** Load `balance_before` first, compute `balance_after = round(balance_before + applied, 2)`, then soft-delete the credit entry. This also works when undoing a non-latest entry, because the reversing row becomes the new latest.
**Verification:** 800 top-up → 800 apply → undo yields 800, not 1600; reverting a top-up voids both the deposit and the credit row.

## Once-per-day sending is claimed in the database
<!-- origin: L4669 sha:bfe849e7d2d4 -->
**Trigger:** adding a scheduled reminder worker or any at-most-once external notification.
**Rule:** In-process state resets on restart and is not shared across replicas. Claim the send in the DB with a unique key and `ON CONFLICT DO NOTHING RETURNING`. A loop may wake late, so compare `(hour, minute) >= target`, never `==`.
**Correct pattern:** `INSERT INTO reminder_dispatch_log ... ON CONFLICT (...) DO NOTHING RETURNING id`; return when no id. Queue external publishes and fire them after commit. Catch a missing table by SQLSTATE `42P01`, not `isinstance`. Namespace config as `FINANCE_REMINDER_TZ`, not `TZ`. For Discord, long lists go in `description` (4096), not a field (1024), with a length test.
**Verification:** Reminder tests cover due/not-due, per-channel dedupe, 20+5 splitting, and `42P01`; bot tests cap description length and cover missing payload fields.

## Automatic late fees: unique on the source bill, amount from FC.amount
<!-- origin: L4700 sha:f69379424598 -->
**Trigger:** adding automatic fines or any "happens once forever" financial record.
**Rule:** A `NOT EXISTS` check is not a duplicate guard: two workers can both see nothing. Use a unique index on the business key (source payment), and deliberately do not include `status <> 'cancelled'`, or a cancelled fine is reissued every morning.
**Correct pattern:** `CREATE UNIQUE INDEX ... ON fines(source_payment_id) WHERE source_payment_id IS NOT NULL AND deleted_at IS NULL`; insert under a per-bill savepoint and treat `UniqueViolationError` as another worker winning. Per-student amounts require one `fee_collections` row per student, because the whole system computes outstanding as `FC.amount - SP.paid_amount`. Late fees do not compound (filter `collection_kind = 'project'`); system-issued documents use `user_id=NULL`, never `0`.
**Verification:** Re-running issues no duplicate; cancel is not resurrected; fixed/percent/cap/accrual, per-student totals and all-or-nothing behavior are tested.

## Invoice v2 wording is a contract; response_model fills optional fields
<!-- origin: L4910 sha:c47bdd42ad0e -->
**Trigger:** changing invoice layout, line-item shape, or the legacy registry filter.
**Rule:** Pydantic `response_model` both filters and adds defaults; widening a model for two shapes changes the narrow shape. Wording on the paper must follow the A4 form: "ผู้รับแจ้ง" (notified party) is not "ผู้รับเงิน" (payee).
**Correct pattern:** `line_items` as `Optional[List[Union[ReceiptInvoiceLineItem, ReceiptLineItem]]]`, narrow model (`extra="forbid"`, three keys) first. Registry filter `(layout_version = 1 OR doc_type = 'invoice')` so invoices remain findable. Re-hydrate real legacy context values for v2 rather than leaving `None`. Keep "เรียกเก็บจาก" and the A4 closing line; do not add a payee signature.
**Verification:** Invoice line items still expose exactly three keys; a newly issued v2 invoice appears in the registry; the invoice PDF uses billing wording and never "ผู้รับเงิน".

## Credit rows are born with payment_event_id; manual+[] means close no bill
<!-- origin: L4965 sha:40f32293e1ce -->
**Trigger:** topping up or applying credit through the payment-event path.
**Rule:** `student_credits` is append-only, so its origin id belongs in the INSERT, not a later UPDATE. `bill_selection='manual'` with an empty list is valid and means "apply to no bill", not an error. An event-managed credit row cannot be undone from the legacy credit screen.
**Correct pattern:** `_apply_plan_locked(..., payment_event_id=...)` writes the id in the same INSERT and returns each `credit_entry_id`; `_top_up_credit_locked` and excess-credit creation do the same. Manual+empty yields zero applied and all open bills unselected; excess policy still blocks silent swallowing. `_undo_credit_locked` raises `CreditEventManagedError` when the id is set, mapped to 409 before the generic `ValueError` 400. Return `payment_event_id` and `source_label` to the UI.
**Verification:** Event top-up yields a DEP without a REC; event apply yields no transaction/REC; undo returns 409 while legacy undo still works; `manual+[]` top-up and apply semantics are covered.

## Multi-line payment vouchers: journal per line, one PV per voucher
<!-- origin: L5001 sha:5ff8b221dc57 -->
**Trigger:** issuing a payment voucher with more than one expense line.
**Rule:** Budgets track usage per category, so one aggregated journal entry destroys the dimension and prevents line-level reversal. The PV's idempotency key must identify the voucher, not a transaction. Validate everything before the first write.
**Correct pattern:** Validate 1..50 lines, positive amounts, expense categories of the room, matching budgets, room wallets and pass-through custody; sum per wallet and compare balances before insert. Lock wallets by ascending id after `_lock_room_money`. Journal per line (`expense_voucher`, metadata with `line_no`). One PV with `idempotency_key=f"pv:{voucher_id}"`, `layout_version=2`, anchor transaction = first line, JSON-string snapshot and `document_meta` including `request_hash`; replay compares the hash (same => `reused=true`, different => 409 caught before `ValueError`). Insert the PV under a savepoint and read the winner on conflict.
**Verification:** Two lines produce two balanced journals and one PV; budget used is the line sum, not double; a different payload returns 409; insufficient funds leave no trace; rollback at line two is clean.

## Legacy PV snapshots have no lines; the new design must not lose data
<!-- origin: L5102 sha:0f7913fa7ca7 -->
**Trigger:** printing an old payment voucher with the new template.
**Rule:** Pre-P4.1 snapshots are flat (category, account, channel, approver, attachment count, budgets) and have no `lines` / `signatures`. The v2 template must fill those slots from the old keys, not print dashes or drop sections.
**Correct pattern:** Detect legacy by `bool(snapshot) and "lines" not in snapshot`; fill preparer from `issued_by_name`, approver from `approver_name`, payee, category/account, attachment count and channel from existing helpers; show the budget block only for old snapshots (new ones carry per-line budgets) and keep the existing budget warnings.
**Verification:** An old PV prints category, channel, budget, signatures and attachments; the legacy PDF regression digest does not move.
