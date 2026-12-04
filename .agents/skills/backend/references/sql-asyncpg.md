# SQL and asyncpg

Query construction, parameter typing, soft-delete scoping, aggregates, locking, savepoints, upserts, and jsonb handling.

## Keep SQL placeholders aligned with model fields
<!-- origin: L379 sha:f86a582ba5c4 -->
**Trigger:** Extending a profile/model with new fields read by `GET` and written by `PATCH`.
**Rule:** Expand the Pydantic model, the `SELECT`, and the `UPDATE` together. Map each `$n` to the corresponding attribute in the same order. Parameterized queries only.
**Correct pattern:** Include `nickname`, `birthday`, `phone_number`, `line_id`, address fields, and gender in the update model, then mirror them in both statements.
**Verification:** A PATCH followed by a GET returns every new field unchanged.

## Select the actual `audit_logs` columns and alias to the client contract
<!-- origin: L455 sha:a10d8f593592 -->
**Trigger:** `GET /logs` fails with `column "user_name" does not exist`.
**Rule:** The current `audit_logs` table has `actor_identifier` and `endpoint_or_command`; a legacy helper may still reference `user_name`/`detail`. Check the DDL, then alias to the names the bot already reads so no cross-layer change is needed. Remove dead legacy helpers.
**Correct pattern:** `SELECT actor_identifier AS user_name, endpoint_or_command AS detail ...`.
**Verification:** The logs endpoint returns rows, and the bot's `view_logs` cog reads `user_name`/`detail` without changes.

## Filter `deleted_at IS NULL` in summary and list queries
<!-- origin: L461 sha:385e146eca25 -->
**Trigger:** A soft-deleted note, schedule, or override still appears in a daily summary.
**Rule:** Every `SELECT` against a table with `deleted_at` filters it. This applies to all three summary queries (`default_schedules`, `schedule_overrides`, `daily_notes`), not only the one that failed.
**Correct pattern:** Add `AND deleted_at IS NULL` to each query in `get_daily_summary`.
**Verification:** Delete a note and assert the summary no longer includes its `bring` value.

## Normalize jsonb values before comparing
<!-- origin: L467 sha:6809ae97b89d -->
**Trigger:** Asserting a JSONB list fails depending on the asyncpg/Postgres build.
**Rule:** asyncpg may return jsonb as `str` or as a native `list`. Normalize before comparing: `perms = json.loads(raw) if isinstance(raw, str) else raw`. Use the same defensive parse as `_parse_permissions`.
**Correct pattern:** A small helper that accepts both shapes and returns the expected Python type.
**Verification:** The permissions test passes with both a string payload and a list payload.

## Mutations must not touch soft-deleted rows
<!-- origin: L473 sha:089f12900e3d -->
**Trigger:** `mark_task_done`/`edit_task` can mutate a task whose `deleted_at` is set; add→delete→add accumulates zombie rows.
**Rule:** Both the `SELECT` used for old values and the `UPDATE ... RETURNING` include `AND deleted_at IS NULL`. `add_task` verifies the room is alive before inserting or publishing to Redis. For delete-then-insert upserts, the `DELETE` removes all rows for the key (no `deleted_at` filter) so the insert leaves exactly one row.
**Correct pattern:** Live-row guard on every read/write of a task; unconditional key delete before re-insert for schedules, overrides, and notes.
**Verification:** Mutating a deleted task returns not-found; three add/delete/add cycles leave one live row.

## Pass `datetime` objects, not strings, to timestamp parameters
<!-- origin: L536 sha:912ab819b5a6 -->
**Trigger:** `DataError ... expected a datetime.date or datetime.datetime instance, got 'str'`.
**Rule:** asyncpg is strict; unlike psycopg2 it does not parse a string for a TIMESTAMP parameter. Use `datetime(...)`/`date(...)` objects. A literal date inside the SQL string is still fine.
**Correct pattern:** `datetime(2026, 1, i, 10, 0, 0)` for a parameterized timestamp; `date` objects for DATE columns.
**Verification:** The pagination test that updates `created_at` passes with object parameters.

## Special enum values must be handled by the query
<!-- origin: L542 sha:af20fa2ba243 -->
**Trigger:** A `status=all` filter returns zero rows.
**Rule:** Adding an enum value does not teach the query what it means. Branch in the service: for `"all"`, drop the status predicate while keeping `deleted_at IS NULL` and the ordering; `pending`/`done` keep filtering. The bot's existing values continue to work, and the web filters client-side.
**Correct pattern:** `if status == "all":` build the WHERE without `status = $2`.
**Verification:** The web task list shows all tasks; bot `pending`/`done` results are unchanged.

## Cast both sides to `float` for money comparisons
<!-- origin: L548 sha:4d442cff453a -->
**Trigger:** `Decimal` from the DB compared to `float` from a Pydantic request blocks an amount that is actually equal.
**Rule:** DECIMAL columns come back as `decimal.Decimal`; request fields are `float`. Compare with `float()` on both sides. Do not use `Decimal(str(...))`: asyncpg may have stored binary float noise, so the constructed Decimal will not equal the stored one. Never compare across types.
**Correct pattern:** `float(current_balance) < float(req.amount)` and `float(req.amount) != float(current_data["amount"])`.
**Verification:** Edge tests for `Decimal('1.1')` vs `1.1` cover add expense, transfer, revert, and update collection.

## Put exclusion filters in WHERE, not LEFT JOIN ON, for aggregates
<!-- origin: L931 sha:40b48816829e -->
**Trigger:** An exported account balance is higher than the web balance because voided/deleted journal entries are included.
**Rule:** A condition in a `LEFT JOIN ... ON` only nulls the joined columns; the base rows remain and `SUM` still counts them. Use a correlated subquery (or LATERAL) with an inner join and the filter in `WHERE`, with `COALESCE(..., 0)` for accounts that have no rows.
**Correct pattern:**
```sql
(SELECT COALESCE(SUM(L.debit - L.credit), 0)
   FROM journal_lines L JOIN journal_entries JE ON L.journal_entry_id = JE.id
  WHERE L.ledger_id = AL.id
    AND JE.deleted_at IS NULL AND JE.status <> 'voided') AS net_balance
```
**Verification:** An export containing one real 300 entry and one void 500 entry reports 300, and trial balance agrees.

## Handle naive-UTC and timestamptz columns with different expressions
<!-- origin: L1319 sha:602a8425bea5 -->
**Trigger:** A budget query combines `finance_transactions.created_at` (naive UTC) and `journal_entries.transaction_date` (timestamptz).
**Rule:** A naive column storing UTC needs two `AT TIME ZONE` operations: `(x AT TIME ZONE 'Asia/Bangkok' AT TIME ZONE 'UTC')`. A timestamptz column needs one: `(x AT TIME ZONE 'Asia/Bangkok')`. Use half-open bounds (`< next day start`) and clamp ranges with `GREATEST`/`LEAST` in SQL.
**Correct pattern:** Both expressions in one `LEFT JOIN LATERAL`; `col::date` is never used.
**Verification:** Entries on the start and end dates are counted, and one day outside is excluded; Thai-day helper tests cover the boundaries.

## Lock multiple resources in one canonical order
<!-- origin: L1459 sha:1fd0cfc27edc -->
**Trigger:** Receipt issuance locks a payment row and a shared sequence row; deadlocks surface as HTTP 500.
**Rule:** Take `pg_advisory_xact_lock(namespace, room_id)` as the first action on every money path that touches multiple rows, before any row lock. A fixed namespace per module removes the whole class of inverted lock orders; `_xact_` releases at commit and re-acquiring in the same transaction does not block. `DeadlockDetectedError` is not in the router's exception map, so it becomes 500.
**Correct pattern:**
```python
_ISSUE_LOCK_NAMESPACE = 0x52454350
await conn.execute("SELECT pg_advisory_xact_lock($1, $2)", _ISSUE_LOCK_NAMESPACE, target_room_id)
```
**Verification:** Batch and single-issuance paths both take the lock first; a true concurrent deadlock test is inherently flaky, so design review plus comments cover the mechanism.

## Close the whole multi-row-lock class, not the reported path
<!-- origin: L1669 sha:ed6ab36a7fa0 -->
**Trigger:** One issuance path gained an advisory lock, but batch payment confirmation still locks rows in caller order.
**Rule:** Deadlock is a property of every function that locks more than one row. `grep -n "FOR UPDATE"` and enumerate all of them. Add a helper that sorts and dedupes ids in Python, locks each row, and is called before the loop on every path. Re-locking the same row inside the transaction does not block. Do not rely on `ORDER BY` plus a locking clause — the planner may return rows in another order. Document any remaining inverted orders in the docstring.
**Correct pattern:**
```python
ids = sorted({int(p) for p in payment_ids if p is not None})
for pid in ids:
    await conn.fetchval("SELECT id FROM student_payments WHERE id = $1 FOR UPDATE", pid)
```
**Verification:** A helper test with a fake connection records lock order `[3, 7, 9]` for inputs `[7,3,9,3,None]`; `FOR UPDATE NOWAIT` from another connection proves real locks; a structural test pins the canonical-order call.

## Catching a DB error and continuing needs a SAVEPOINT
<!-- origin: L1729 sha:bb0247cca690 -->
**Trigger:** A `UniqueViolationError` handler reads the same connection again and gets `InFailedSQLTransactionError`.
**Rule:** A failed statement aborts the whole Postgres transaction; the client catching the exception does not clear that state. Wrap only the statement that may fail in `async with conn.transaction():` (a savepoint inside an existing transaction), then read the winning row on the same connection. If the handler only raises, no savepoint is needed.
**Correct pattern:**
```python
try:
    async with conn.transaction():  # savepoint
        row = await conn.fetchrow("INSERT INTO finance_receipts ... RETURNING ...")
except asyncpg.UniqueViolationError:
    raced = await cls._find_existing(conn, ...)
    if raced:
        return {"receipt": raced, "reused": True}
    raise ValueError(...)
```
**Verification:** The race-loser test returns the winning receipt, not 500; removing the savepoint produces 25P02 and fails the test.

## Decode jsonb; never blank non-dict values silently
<!-- origin: L2035 sha:11d452ffe37a -->
**Trigger:** A revert reports "transaction not found" for journal-era rows even though `metadata` contains the real legacy id.
**Rule:** Without a pool codec, asyncpg returns jsonb as `str`. `if not isinstance(x, dict): x = {}` discards real data and falls back to a synthetic negative id. Decode strings with `json.loads`, require a dict, and use the shared helper (`_metadata_to_dict`). Do not install a global jsonb codec without sweeping every existing `json.loads` site.
**Correct pattern:**
```python
def _metadata_to_dict(raw: Any) -> dict:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
        except (ValueError, TypeError):
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}
```
**Verification:** The helper accepts str and dict; an id from the transaction list round-trips into a successful revert; a mutation suite covers untested branches.

## Window counts lie under UI filters; count the full set separately
<!-- origin: L2169 sha:75504e5051f4 -->
**Trigger:** Showing "12 of 20" when date or `include_voided` filters are active.
**Rule:** Window functions run after `WHERE`, so they count only visible rows. The full batch size must come from a second query without the screen's filters. Voided receipts still count as batch members; removing a member would rewrite history. Return both the true size and the visible count.
**Correct pattern:**
```sql
SELECT batch_id,
       COUNT(*) FILTER (WHERE deleted_at IS NULL AND status = 'active') AS active_cnt,
       COUNT(*) FILTER (WHERE deleted_at IS NOT NULL OR status <> 'active') AS voided_cnt
FROM finance_receipts WHERE room_id = $1 AND batch_id = ANY($2::int[]) GROUP BY batch_id
```
**Verification:** A three-receipt batch spanning months, filtered to one month, still reports `batch_size == 3` while returning one row.

## Pass `date` objects to DATE parameters
<!-- origin: L2624 sha:6a25ac3defdf -->
**Trigger:** `DataError ... ('str' object has no attribute 'toordinal')` from a INSERT/UPDATE helper.
**Rule:** Postgres infers a parameter's type from the destination column. For a DATE parameter, asyncpg encodes a `date` and calls `.toordinal()`, which strings lack. Use `date.fromisoformat(...)`. Adding `::date` in SQL does not help because encoding happens first.
**Correct pattern:** `date.fromisoformat("2020-01-01")`, not `"2020-01-01"`.
**Verification:** Test helpers insert budgets with `date` objects; the same statement against a TEXT column is not a valid counterexample.

## Copy the correct sibling: new issuers must include the SAVEPOINT
<!-- origin: L2648 sha:a7b48572c0af -->
**Trigger:** Adding a receipt issuer by copying an existing handler.
**Rule:** `_issue_one` is the reference implementation with the savepoint; `_issue_deposit` still catches `UniqueViolationError` without one and is technical debt. Copy the most correct sibling, not the nearest one, and check for savepoint, guards, and locking. A written lesson without a test does not enforce itself.
**Correct pattern:** New issuers wrap the risky INSERT in `async with conn.transaction():`; ideally add a structural test that asserts the savepoint exists.
**Verification:** Each issuer has a savepoint, and a mutation removing it fails a structural or behavioral test.

## Partial unique plus soft delete: revive before insert
<!-- origin: L4184 sha:30b494501cda -->
**Trigger:** A save/bookmark button can be pressed repeatedly or from two tabs.
**Rule:** A partial unique index covers only live rows, so a soft-deleted row does not block a new insert. On save, first `UPDATE ... SET deleted_at = NULL, created_at = NOW()` for the deleted row; if none, return the existing live row; only then insert. Return a `created` flag and 200 vs 201 accordingly. Hydrate lists with `LEFT JOIN`, keep unavailable targets visible with an `available` flag, scope targets to the room (404 cross-room), and make deleting another user's bookmark 404. Index the list's keyset `(created_at, id)`.
**Correct pattern:**
```python
restored = await conn.fetchrow(
    """UPDATE bookmarks SET deleted_at = NULL, created_at = NOW()
        WHERE user_id = $1 AND room_id = $2 AND entity_type = $3 AND entity_id = $4
          AND deleted_at IS NOT NULL
        RETURNING id, created_at""", ...)
```
**Verification:** Repeated save yields 201 then 200 with one row; delete then save restores the same row; a deleted target remains in the list as unavailable.

## Worker stats: separate the last round from queue state; null is not 0
<!-- origin: L4527 sha:cff89bb2e5d1 -->
**Trigger:** Building a dashboard card for the push worker.
**Rule:** A deferral (quiet hours) is deliberately not a DB status, so it can only come from the worker's last-round report. `gone` is stored as `stale`, so that distinction also comes from the report. "Never ran" and "ran with no work" must not both render as 0. `last_round` is global, not per-room, and needs a TTL so a dead worker does not look healthy. A disabled worker reports `enabled=false`. Redis failure must not fail the card; fall back to DB queue counts.
**Correct pattern:** Store `{at, enabled, ...counts}` with an expiry; parse the payload completely or return `None`; keep queue counts in a separate DB query.
**Verification:** Tests distinguish a missing report (`null`) from an all-zero report, keep the endpoint at 200 when Redis is down, and use distinct UI text for stale heartbeat, disabled, and never-reported.

## `ON CONFLICT` must repeat the partial index predicate
<!-- origin: L4784 sha:5cd02a0d5bff -->
**Trigger:** An upsert fails with "no unique or exclusion constraint matching the ON CONFLICT specification", or the fix overwrites teacher-edited names.
**Rule:** Matching column names is not enough for a partial index; repeat its `WHERE` predicate verbatim. `DO UPDATE` may touch only columns the system owns — for a user-editable name, update `updated_at` only. Count inserts with `RETURNING (xmax = 0)`, not `conn.status` or a loop.
**Correct pattern:**
```sql
INSERT INTO finance_people (...)
SELECT ... FROM students S ...
WHERE S.room_id = $1 AND S.status = 'active' AND S.deleted_at IS NULL
ON CONFLICT (room_id, student_id) WHERE student_id IS NOT NULL AND deleted_at IS NULL
DO UPDATE SET updated_at = NOW()
RETURNING (xmax = 0) AS inserted;
```
**Verification:** A three-round test: first sync creates rows, second creates none and updates all, and a teacher-edited `display_name` survives a third sync.
