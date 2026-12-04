---
name: backend
description: Backend engineering rules for this FastAPI + asyncpg service. Covers router/service/model layering, response_model allowlists and HTTP serialization traps, OAuth linking and bot identity, RBAC and audit logging (redaction, request context, audit viewer), schema migrations and constraint semantics, asyncpg SQL (parameter typing, jsonb, soft delete, aggregates, advisory locks, savepoints, upserts), and Bangkok timezone/date boundaries. Use when changing backend routers, services, models, SQL, migrations, permissions, or audit code; when debugging 500s, missing response fields, cross-room data leaks, deadlocks, or reports that disagree across screens or shift by seven hours.
---

# Backend skill

## Scope

This skill is the distilled, non-obvious backend knowledge for `backend/` — FastAPI with asyncpg raw SQL, no ORM. It covers the traps that survive code review and green test suites: response serialization that silently drops fields, permission checks that exist but are disabled, schema changes that no-op on deployed databases, asyncpg type behavior, lock ordering, and Bangkok day boundaries. It points to authoritative architecture rules rather than restating them.

## When to use

- Editing a router, service, model, or response schema.
- Adding or changing a SQL query, transaction, lock, or upsert.
- Adding a column, index, constraint, or migration; touching `core/init_db.py`.
- Changing permissions, membership checks, bot/system identity, or `require_member`.
- Adding or changing audit logging, PII handling, or the audit-log viewer.
- Debugging an endpoint that returns 500, omits a field, leaks another room's data, or deadlocks.
- Debugging date ranges, month boundaries, or screens that disagree by seven hours.
- Reviewing finance code that moves money or issues documents.

## Non-obvious rules

- `response_model` is an allowlist: extra keys are dropped with HTTP 200 and no warning. Test through HTTP and update the model whenever a service shape changes ([layering-and-api](references/layering-and-api.md)).
- A router that rebuilds its response field-by-field also drops new service keys; `response_model` cannot warn about keys never forwarded ([layering-and-api](references/layering-and-api.md)).
- `HTTPException` subclasses `Exception`: catch and re-raise it before any broad handler, and never put `str(e)` from unknown exceptions into `detail` ([layering-and-api](references/layering-and-api.md)).
- Bare `except:` swallows `CancelledError`; `except Exception` still hides project bugs. Catch expected types silently and log the unexpected ([layering-and-api](references/layering-and-api.md)).
- A system bot id is absent from `users`, so `get_current_user` 404s. Use `get_current_user_or_bot` for bot-system RPCs and prove the old route still refuses that principal ([rbac-and-audit](references/rbac-and-audit.md)).
- "System RPC" means no `require_member`, not no auth: it still needs `verify_api_key`. Declare auth dependencies before DB-resolving ones to avoid a 404/401 enumeration oracle ([rbac-and-audit](references/rbac-and-audit.md)).
- Audit privacy is enforced once in `AuditLogger`, never at each caller: redact recursively, keep keys, replace values with `[REDACTED]`, and never mutate the caller's payload ([rbac-and-audit](references/rbac-and-audit.md)).
- Adding a permission is three changes: `AVAILABLE_PERMISSIONS`, `roles.json`, and an idempotent migration that backfills existing role holders; permissions are snapshots ([rbac-and-audit](references/rbac-and-audit.md)).
- `CREATE TABLE IF NOT EXISTS` never adds a column to an existing table. Change shipped tables through a migration, and keep an added column's index after the `ADD COLUMN` ([schema-migrations](references/schema-migrations.md)).
- FK constraints count soft-deleted rows; an application guard must use the same semantics as the constraint. Composite FKs need `UNIQUE (id, room_id)` and must never use `ON DELETE SET NULL` ([schema-migrations](references/schema-migrations.md)).
- asyncpg is strict about parameter types: use `datetime`/`date` objects, and cast both sides of money comparisons to `float` ([sql-asyncpg](references/sql-asyncpg.md)).
- jsonb may return as `str`; decode it and never blank a non-dict value silently. Do not add a global codec without sweeping existing `json.loads` sites ([sql-asyncpg](references/sql-asyncpg.md)).
- Catching a DB error and then touching the connection requires a SAVEPOINT; otherwise the aborted transaction rejects the next statement ([sql-asyncpg](references/sql-asyncpg.md)).
- Never send a naive datetime against `timestamptz`, and never use `date AT TIME ZONE` without casting to `timestamp` first. Use the shared Thai-day helpers ([timezone-dates](references/timezone-dates.md)).

## Reference routing

| Topic | File |
|---|---|
| Router/service/model layering, response models, OAuth linking, bot identity, MRO helpers, HTTP error translation | [references/layering-and-api.md](references/layering-and-api.md) |
| `require_permission` / `require_member`, bot/system auth, audit redaction, request IP/UA, audit viewer, money-lock registration | [references/rbac-and-audit.md](references/rbac-and-audit.md) |
| Table DDL quirks, FK/CHECK semantics, `init_db` vs migrations, migration runner, composite FKs | [references/schema-migrations.md](references/schema-migrations.md) |
| asyncpg parameter types, soft-delete scoping, jsonb, aggregates, advisory locks, savepoints, upserts, worker stats | [references/sql-asyncpg.md](references/sql-asyncpg.md) |
| Bangkok day boundaries, naive vs aware datetimes, `date` casts, academic-period windows | [references/timezone-dates.md](references/timezone-dates.md) |

## Intentionally not repeated

- Repo-wide architecture, commands, and service inventory: `CLAUDE.md` at the repo root.
- Layering rules, transaction/audit requirements, migration policy, and error-handling standards: `docs/rules/backend.md`.
- Finance business semantics (what a receipt, credit, fine, waiver, or collection means): the `finance` skill. This skill keeps only the backend mechanics those rules depend on.
- Accumulated general bug lessons (frozen history) and project vocabulary: `docs/archive/legacy-skills.md` and `docs/glossary.md`.

## Pre-close checklist

- [ ] Every new or changed response key is declared in the `response_model` used by **every** route returning it.
- [ ] New tests assert HTTP bodies/values, not only status codes, for contracts the frontend consumes.
- [ ] Permission checks are active in the service, and the router maps `ForbiddenError` to 403.
- [ ] Auth dependencies are declared before DB-resolving dependencies.
- [ ] Audit writes name their columns, and new sensitive fields are covered by central redaction.
- [ ] Schema changes for shipped tables are additive migrations, applied after the column exists; no in-place index-predicate edits.
- [ ] SQL parameters use `date`/`datetime` objects; money comparisons cast both sides to `float`; jsonb is decoded.
- [ ] Multi-row money paths take the canonical lock (advisory or sorted row locks) before the loop and are registered in the money-path harness.
- [ ] Date ranges use the shared Thai-day helpers with half-open upper bounds; API output datetimes are timezone-aware.
- [ ] No bare `except:` and no `detail=str(e)` from an unknown exception.
