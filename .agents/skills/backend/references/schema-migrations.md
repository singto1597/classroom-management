# Schema and migrations

Table-shape traps, constraint semantics, migration mechanics, and the schema rules that hold across replicas.

## Check the table DDL before writing `SET updated_at`
<!-- origin: L443 sha:08a88633540c -->
**Trigger:** Writing `UPDATE ... SET updated_at = CURRENT_TIMESTAMP`.
**Rule:** Not every table has `updated_at`. `rooms` does not; `users`, `students`, and `tasks` do. Check `core/init_db.py` and `core/migrations/` before assuming a column exists.
**Correct pattern:** Remove `updated_at` from the `rooms` update, or add the column through a new migration if the timestamp is genuinely required.
**Verification:** The statement runs against the test database, and the endpoint that owns it has a passing test.

## Confirm every `UPDATE` column exists in the schema
<!-- origin: L449 sha:e8d14188a56f -->
**Trigger:** A service `UPDATE` fails with `UndefinedColumnError`.
**Rule:** The `users` table has `discord_id` and `username`, not `discord_username`. A router may pass a header the schema never stored. `grep` the column name across `init_db.py`, `migrations/`, `services/`, `routers/`, and `models/`. For an existing deployed database, add the column through a migration; a fresh test DB is not enough evidence.
**Correct pattern:** New migration adding `discord_username TEXT` (additive), plus the matching read/write code.
**Verification:** The success-path Discord sync test returns 200 and persists the username.

## Match FK constraint semantics in application guards
<!-- origin: L1335 sha:e42774578f7a -->
**Trigger:** A delete guard filters `deleted_at IS NULL`, but the FK is `ON DELETE RESTRICT`.
**Rule:** A FK counts every child row regardless of soft-delete state. A looser guard lets the request reach the stricter constraint and produces a raw 500. Make the guard use the same semantics: no `deleted_at` filter. Read the DDL instead of guessing from names.
**Correct pattern:**
```python
if await conn.fetchval("SELECT 1 FROM finance_budgets WHERE category_id = $1 LIMIT 1", category_id):
    raise ValueError("ไม่สามารถลบได้ เนื่องจากมีงบประมาณผูกอยู่!")
```
**Verification:** Test the real business order — soft-delete the budget, then delete the category — and assert it is still blocked and the category remains.

## Bare `DECIMAL` has no scale; validate the rounded value
<!-- origin: L1653 sha:abafcf7146be -->
**Trigger:** An amount guard such as `paid_amount <= 0` passes, but a `CHECK (amount > 0)` constraint fires as HTTP 500.
**Rule:** `DECIMAL` without `(p,s)` is unrestricted `numeric` and can store `0.004`. Round first, validate the rounded value, and write that same variable. The reverse direction silently creates un reconcilable decimals (`100.004` printed as `100.00`). `CheckViolationError` is not translated by routers.
**Correct pattern:**
```python
document_amount = round(event["amount"], 2)
if document_amount <= 0:
    raise ValueError("ยอดรับเงินน้อยกว่า 0.01 บาท จึงออกเอกสารไม่ได้ ...")
# ... INSERT the same document_amount and rounded paid_total_after
```
**Verification:** Sub-satang parametrized cases return 400 with a Thai message, create no document row, and burn no sequence number.

## `IF NOT EXISTS` is existence-only, not schema convergence
<!-- origin: L1717 sha:c2b5330f3e1d -->
**Trigger:** Adding columns, constraints, or indexes to a table that already ships.
**Rule:** `CREATE TABLE IF NOT EXISTS` checks only the name, not the structure; it is a silent no-op on an existing database, while `init_db` still prints success. Under the current policy, change shipped tables through a new migration. Add columns with `ADD COLUMN IF NOT EXISTS`, replace constraints with `DROP CONSTRAINT IF EXISTS` + `ADD CONSTRAINT`, and note that a partial index predicate cannot be changed in place with `IF NOT EXISTS` — redesign around it or `DROP INDEX` + `CREATE INDEX` in a migration.
**Correct pattern:** Fresh installs get the full `CREATE TABLE`; existing databases get an additive migration that produces the same shape.
**Verification:** Apply the change to a database that already has the old schema, then call the endpoint. A fresh per-test database cannot catch this trap.

## Encode paired-column invariants as CHECK constraints
<!-- origin: L1766 sha:b47ebd97d3f5 -->
**Trigger:** A status such as `voided` must also set `deleted_at`; otherwise the row creates a dead-end state.
**Rule:** A comment or docstring does not enforce an invariant. Encode it at the DB:
```sql
CHECK (status = 'active' OR deleted_at IS NOT NULL)
```
This is separate from the domain check `CHECK (status IN (...))`. Before adding the constraint to a populated table, prove no existing row violates it.
**Correct pattern:** Add the constraint in a migration; new void paths inherit the enforcement automatically.
**Verification:** A test rejects `status='voided'` with `deleted_at IS NULL` and accepts the paired state.

## Non-idempotent DDL in bootstrap races across replicas
<!-- origin: L1810 sha:b114dfd67b49 -->
**Trigger:** Running `DROP CONSTRAINT IF EXISTS` + `ADD CONSTRAINT` from the `init_db` lifespan.
**Rule:** Every backend replica runs bootstrap concurrently. `CREATE TABLE IF NOT EXISTS` tolerates the race; a DROP+ADD pair is two statements and can interleave (constraint briefly missing, or boot failure). Prefer the migration runner, which holds an advisory lock. If the idiom is unavoidable, keep DROP and ADD adjacent, document the accepted millisecond race and its self-healing restart, and do not convert the whole bootstrap protocol as a side task.
**Correct pattern:** Put constraint changes in a migration (`core/migrations/NNNN_*.py`) so only the lock holder applies them.
**Verification:** A real multi-replica deploy is the only true check; record it as a known gap when it cannot be exercised in tests.

## Put indexes for migrated columns after the column exists
<!-- origin: L2152 sha:282f944c5a20 -->
**Trigger:** Adding a column plus index plus FK to a shipped table.
**Rule:** A fresh test database runs the `CREATE TABLE` block and hides the problem. On an existing database the block is skipped, and an index placed there fails or is skipped too. In the migration, order statements: add column, then create its index, then add the FK. Do not move these into the `CREATE TABLE` block for tidiness.
**Correct pattern:**
```sql
ALTER TABLE finance_receipts ADD COLUMN IF NOT EXISTS batch_id INTEGER;
CREATE INDEX IF NOT EXISTS idx_finance_receipts_batch
    ON finance_receipts(batch_id) WHERE batch_id IS NOT NULL AND deleted_at IS NULL;
-- then DROP/ADD the FK constraint
```
**Verification:** Run the migration against a database with pre-existing data, then boot the backend.

## Composite FK enforces same-room children; never `ON DELETE SET NULL`
<!-- origin: L2184 sha:202b1bbfb533 -->
**Trigger:** Child rows must belong to the same room as their parent.
**Rule:** Use a composite FK `(child_id, room_id) REFERENCES parent(id, room_id)` and add `UNIQUE (id, room_id)` on the parent, even when `id` is already the PK. Default `MATCH SIMPLE` lets a row with a NULL child id skip the check, which is the desired behavior for "not yet grouped". `ON DELETE SET NULL` on a composite FK nulls every column, including a `NOT NULL` `room_id`, so unlinking must be an explicit `UPDATE ... SET child_id = NULL` in the service.
**Correct pattern:** Keep the FK without an `ON DELETE` action; scope reads with `WHERE room_id = $1` as well.
**Verification:** Creating a batch with another room's receipt is rejected; the batch listing is room-scoped; unlinking leaves documents intact.

## `students` stores membership, not person names
<!-- origin: L3206 sha:1a0860d11e2a -->
**Trigger:** Writing an integration test that inserts `first_name`/`last_name` into `students`.
**Rule:** `students` holds room membership (`room_id`, `student_no`, `class_role`, `status`, `is_admin`, `permissions`, `identity_claimed`, `added_by`). Names come from `users` via `v_student_profiles` in `BASE_STUDENT_SELECT`. A student row without a `user_id` yields NULL names, so test helpers must create both rows.
**Correct pattern:** One helper creates `users` and `students` together and returns `(user_id, discord_id)`; `added_by` must be a real user id, not a constant.
**Verification:** The roster tests use the paired helper and assert names from the joined profile.

## Dropping a module requires removing DDL, fixtures, and docs
<!-- origin: L3306 sha:90c63fd60551 -->
**Trigger:** Deleting tables that belong to a removed module.
**Rule:** `init_db` recreates tables on every boot, so a one-off `DROP TABLE` only lasts until restart. Remove the DDL first, deploy, then drop the table. Also remove references from the test fixtures — an autouse `TRUNCATE` naming a dropped table fails the whole suite, not just related tests. `grep` the table names across Python, TypeScript, Vue, and Markdown before concluding nothing uses them.
**Correct pattern:** Order: code/DDL removal → deploy → data drop. Keep the `grep` evidence with the change.
**Verification:** The full backend suite passes after DDL removal, and a repo-wide grep finds only historical mentions.

## Migrations need a lock, checksums, and a loader test
<!-- origin: L3468 sha:68b317b08bad -->
**Trigger:** Adding or changing the schema migration system.
**Rule:** `init_db()` builds a fresh database; `apply_migrations()` upgrades an existing one; call them in that order at startup. The runner must take `pg_try_advisory_lock` before reading state, apply each file in its own transaction, and raise on checksum drift. The loader must reject destructive SQL (`DROP TABLE`, `DROP COLUMN`, `TRUNCATE`) and duplicate numbers before touching the DB. A file-name regex that does not match real names silently yields an empty list, so a loader test must assert the sorted file list.
**Correct pattern:**
```python
await conn.execute("SELECT pg_try_advisory_lock($1)", APPLY_LOCK_KEY)
applied = {r["version"]: r["checksum"] for r in await conn.fetch(...)}
for m in pending:
    if stored := applied.get(m.version):
        if stored != m.checksum:
            raise MigrationDriftError(...)
        continue
    async with conn.transaction():
        for stmt in m.statements:
            await conn.execute(stmt)
        await conn.execute("INSERT INTO schema_migrations ...")
```
**Verification:** Two pools applying concurrently yield `[0, 1]`; drift fails; repeated runs are idempotent; the loader test catches a wrong file glob.

## Do not assume finance tables have `created_at`
<!-- origin: L5033 sha:493b533f3cde -->
**Trigger:** Ordering a query on `fee_collections` or another early finance table.
**Rule:** The schema has two generations: tables created by `init_db.py` and columns added later by migrations. `fee_collections` has no `created_at`; newer siblings may. Open that table's DDL and migrations before selecting a column. If insertion order is needed, use `id DESC` (SERIAL reflects insert order) and do not return a field that does not exist. Fields that may exist later should be `Optional[...] = None`.
**Correct pattern:** `grep -n "CREATE TABLE IF NOT EXISTS <table>" -A 30 core/init_db.py` plus `grep -rn "<table>" core/migrations/`.
**Verification:** Every new endpoint has at least one HTTP test; tests that only import or call helpers will not catch an `UndefinedColumnError`.
