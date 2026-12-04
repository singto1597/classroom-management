# Money core

Rules that decide whether money may move, to whom it belongs, and how a money
mutation is shaped. Generic layering, transaction and enum-casting mechanics:
see [backend rules](../../../../docs/rules/backend.md) and the backend skill.

## Transfer validates both accounts in the same room
<!-- origin: L524 sha:c7958cb9ffc0 -->
**Trigger:** touching `transfer_money`, or any mutation that accepts `*_account_id` / `*_id`.
**Rule:** Validate every referenced entity against `target_room_id`; a source-only check lets money leave the room.
**Correct pattern:** After validating the source, run `SELECT 1 FROM finance_accounts WHERE id = $1 AND room_id = $2` for `to_account_id` before the transaction; raise `RoomNotFoundError` when absent. Same rule as `add_transaction` checking both account and category.
**Verification:** A test that transfers from/to an account of another room must raise.

## confirm_payment guards: RBAC, overpay, closed collection, paired date params
<!-- origin: L530 sha:ee660c441e18 -->
<!-- origin: L566 sha:28a15265a820 -->
**Trigger:** changing `confirm_payment`, `get_summary`, or any mutation reachable from both bot and web.
**Rule:** A dual-entry mutation needs an actor + `require_permission(..., "MANAGE_FINANCE")` on both paths; reject overpayment; accept money only for `status='active'` collections; paired params (`month`/`year`) must be supplied together or neither.
**Correct pattern:** Add `user_id` to service and router, check `paid_amount > total_amount - current_paid`, add `AND FC.status = 'active'` to the join, and raise on a lone `month` or `year` instead of building mismatched placeholders.
**Verification:** Plain member gets 403; overpay and closed-collection payments are 400; month-without-year returns 400, not 500.

## Only active students enter room-level money entities
<!-- origin: L554 sha:b5dc6ba396fa -->
**Trigger:** any function that adds a student to a collection, payment list, task or other room-level entity.
**Rule:** Check `status = 'active'` and `deleted_at IS NULL`, not merely room membership.
**Correct pattern:** `SELECT id FROM students WHERE id = $1 AND room_id = $2 AND status = 'active'`, mirroring `create_fee_collection`; do not copy a query that omits the status predicate.
**Verification:** Adding a `pending` or `left` student is blocked.

## Deleting an account must not orphan transaction history
<!-- origin: L560 sha:0ba180766f37 -->
**Trigger:** any parent-delete function whose child FK is `ON DELETE SET NULL` (`account_id`, `category_id`, `student_payment_id`).
**Rule:** Guard child rows before hard delete; soft delete when history exists.
**Correct pattern:** Before deleting an account, test `EXISTS (SELECT 1 FROM finance_transactions WHERE account_id = $1)` and raise `ValueError`; apply the same guard wherever a parent owns a `SET NULL` child.
**Verification:** Deleting an account with history is rejected and child rows keep their FK.

## create_room seeds default finance categories and accounts
<!-- origin: L582 sha:05e24be38a08 -->
**Trigger:** changing `create_room`, room bootstrap, or the default finance catalog.
**Rule:** Seed inside the same transaction as the room and president; never seed from `join_room` or `init_db`, which would silently populate rooms created earlier.
**Correct pattern:** Keep `DEFAULT_INCOME_CATEGORIES`, `DEFAULT_EXPENSE_CATEGORIES` and `DEFAULT_FINANCE_ACCOUNTS` in `finance_service`, call them from `RoomManagementService.create_room` via `executemany`, and write the `FINANCE_SEED` audit row in that transaction.
**Verification:** `create_room` produces the rows; `join_room` and a raw room INSERT produce zero.

## Batch payments: one transaction, one notification, one student
<!-- origin: L710 sha:99fb984cb85a -->
**Trigger:** a UI confirms several bills at once, or a batch finance endpoint is added.
**Rule:** Do not fan out single mutations with `Promise.all`; batch them in one transaction so a failure rolls back the whole set, and publish one notification.
**Correct pattern:** Extract `_confirm_single_payment` (no transaction of its own) and let both single and `batch_confirm_payments` call it; dedupe `payment_ids`, require active collections, require one `student_id`, and send `items` as an optional payload so the bot stays backward compatible.
**Verification:** One overpay item leaves every balance and status unchanged, and exactly one notification is emitted.

## Event-line uniqueness includes line_kind in the predicate
<!-- origin: L4769 sha:425b1a860f12 -->
**Trigger:** designing a unique index on a table with a kind/status column (`line_kind`, `doc_type`, `entry_type`, `role`).
**Rule:** Different kinds may legitimately reference the same parent; if so the kind belongs in the predicate. Always add a `NOT NULL` guard, because Postgres treats NULLs as distinct.
**Correct pattern:** `CREATE UNIQUE INDEX ... ON finance_payment_event_lines(event_id, student_payment_id) WHERE line_kind = 'bill' AND student_payment_id IS NOT NULL`, paired with a CHECK that enforces each kind's required columns.
**Verification:** A cash bill line plus a credit-apply line on the same bill passes; a second bill line fails; the index definition contains `line_kind`.

## Allocation arithmetic is integer satang; rounding residue becomes credit
<!-- origin: L4803 sha:fd2c798e051a -->
**Trigger:** changing the allocation engine, its preview endpoint, or how cash/credit is split across bills.
**Rule:** Every amount inside the engine is `int` satang; preview and commit call the same pure function; commit reloads under `_lock_room_money`; never emit a policy surprise silently.
**Correct pattern:** Convert with `to_satang()` (`ROUND_HALF_UP`), iterate bills by `due_date ASC NULLS LAST, collection_id ASC`, spend cash before credit in a bill, and send any residue to `credit_added` (or fail with `EXCESS_NOT_ALLOWED`). End with `assert_plan_equation()`.
**Verification:** 333.33 × 3 with 1000.00 yields applied 999.99 + credit 0.01; the API preview matches `build_allocation_plan` line by line and writes nothing.

## PromptPay QR: CRC includes 6304, canonical IDs, strip invisible characters
<!-- origin: L4870 sha:be8724dedf38 -->
**Trigger:** touching `services/finance/qr.py`, payment channels, or PromptPay ID handling.
**Rule:** EMVCo CRC covers the payload including its own `"6304"` tag; mobile numbers become 13-digit `0066...`; masked IDs are the only form returned or audited; strip Unicode category `Cf` from pasted input (`strip()` does not remove ZWSP).
**Correct pattern:** `crc16_ccitt((payload + "6304").encode("ascii"))`, `normalize_promptpay_id` (Cf removal, Thai/fullwidth digits, 10/11/13/15-digit rules), mask on every response and audit value, `segno.make_qr` (no `micro` kwarg), and return only `{"svg": ...}` from preview.
**Verification:** CRC of `b"123456789"` is `0x29B1`; a 15-digit e-wallet containing ZWSP/BOM normalizes to one canonical value; no response or audit row contains the full ID.

## Bulk receive: core is RBAC/lock/notify-free; the caller owns all three
<!-- origin: L4922 sha:1cfcf4726764 -->
**Trigger:** extracting shared money logic, or adding a bulk receive path.
**Rule:** The extracted core performs no RBAC, no room lock and no notification; every caller does those itself. Replay is valid only when the complete key set, reference and active status all match; a partial match is a conflict, not a replay.
**Correct pattern:** `_commit_payment_event_locked` returns `(result, notify_payload)`; `_create_locked` keeps RBAC → lock → idempotency → core; `create_bulk_payment_events` locks once, iterates the core, publishes once after commit, and derives per-student keys from the bulk key. `reference_no` is not unique, so replay checks run under the room lock.
**Verification:** All-or-nothing behavior, one notification, duplicate-student rejection and partial-key 409 are covered; patch mixin methods through `FinanceService`, never the mixin class.

## Custody cash is a normal finance account; idempotency lives in journal metadata
<!-- origin: L4945 sha:43ae6df27a36 -->
**Trigger:** implementing cash custody, handovers, or their void flow.
**Rule:** Custody is a normal `finance_accounts` row (`is_custody`, `owner_person_id`), not a new ledger or table; handovers do not write `finance_transactions`; idempotency is stored in `journal_entries.metadata` under the room lock; void must void the original journal and write a reversing entry.
**Correct pattern:** `_ensure_custody_account_locked` reactivates a zero-balance soft-deleted row or inserts; handover is RBAC → lock → idempotency → lock wallets by id → balance guard → updates → handover row → Dr/Cr journal; register every write method in `_MONEY_PATHS`.
**Verification:** One custody account per person, balanced journal, no `finance_transactions` rows, idempotent replay, and void restores balances while voiding the original journal.

## Cash autofill subtracts ready_to_apply, not the raw credit balance
<!-- origin: L5139 sha:850e92e645d2 -->
**Trigger:** changing the receive-money modal's opening amount or credit toggle.
**Rule:** Autofill cash with `outstanding_total - ready_to_apply`; do not subtract credit that has no open bill to apply to; leave the field blank when credit covers everything; never overwrite a value the user typed during a refresh.
**Correct pattern:** Use the backend-provided `ready_to_apply = min(credit_balance, outstanding_total)`; fill only in `initialize()` (open sheet / change student), and preserve user input across `refreshAccount()` after a 409.
**Verification:** Modal tests cover no credit, partial credit and full-credit coverage; a refresh after 409 does not replace typed input.
