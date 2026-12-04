# RBAC and audit

Permission checks, membership reads, bot/system identity, audit redaction, request context, audit viewers, and the finance money-lock harness.

## Never comment out `require_permission` in services
<!-- origin: L421 sha:5f83fce345b4 -->
**Trigger:** Reviewing mutations in `services/` and finding a permission check disabled or commented out.
**Rule:** Permission checks belong inside the service on every mutation; routers only map `ForbiddenError` to 403. A commented-out check leaves the router's 403 handler in place but opens a privilege-escalation hole. Remove dead code instead of leaving it commented.
**Correct pattern:** Call `require_permission(conn, room_id, user_id, ...)` inside each mutating service method; leave the router's existing `except ForbiddenError` mapping untouched.
**Verification:** A non-privileged room member gets 403 for every mutation (channel, notify time, schedule, override, task, note).

## Use `require_member` for transparent finance reads
<!-- origin: L427 sha:a098f98e2194 -->
**Trigger:** Finance GET endpoints are reachable by any authenticated user who guesses `room_id`/`server_id`.
**Rule:** Granular permissions are write-oriented (`MANAGE_*`). Add `require_member(conn, room_id, user_id)` in `core/rbac.py`, checking an active, non-deleted student row in that room (SUPER_ADMIN bypasses). Use it on reads where transparency is intended; keep `require_permission("MANAGE_FINANCE")` on writes. The router must map `ForbiddenError` to 403, or the check becomes a 500.
**Correct pattern:** `await require_member(conn, room_id, user_id)` at the top of each finance GET service.
**Verification:** A member of another room gets 403; a room member gets 200 on summary, accounts, transactions, collections, categories, debtors, and student debts.

## The audit fallback must not write a phantom FK
<!-- origin: L482 sha:99c0c8a53613 -->
**Trigger:** A real `RoomNotFoundError` surfaces as a 500 `ForeignKeyViolationError` on `audit_logs.room_id`.
**Rule:** The failure-path audit insert uses the same `room_id`, which is an FK to `rooms`. When the room does not exist, null the FK instead. Apply to every method that can raise `RoomNotFoundError` inside its try block.
**Correct pattern:** `safe_room_id = None if isinstance(e, RoomNotFoundError) else room_id`.
**Verification:** Requesting a nonexistent room returns 404, not 500, and the audit fallback inserts a row with a null room.

## System RPCs still need `verify_api_key`
<!-- origin: L488 sha:7fb955dd46ee -->
**Trigger:** Hardening read RPCs that bot loops, schedulers, and slash commands also call.
**Rule:** "System RPC" means no `require_member`/`get_current_user` — not "no auth". `get_daily_summary` is called by the bot loop with the bot's own user id, which is not a room member; do not add `require_member` to it or to `get_rooms_to_notify`. Both must still depend on `verify_api_key`. Audit every caller before adding a membership check.
**Correct pattern:** `api_key: str = Depends(verify_api_key)` on the system-only route; the bot already sends `X-API-Key` from `api_client.init_session`.
**Verification:** A request without credentials gets 401; the bot's request succeeds.

## Declare auth dependencies before DB-resolving dependencies
<!-- origin: L496 sha:bca41d932806 -->
**Trigger:** An endpoint has both auth and `resolve_target_to_room_id`, and a nonexistent target without credentials returns 404.
**Rule:** FastAPI resolves dependencies in signature order. A DB-resolving dependency raising `RoomNotFoundError` first creates an enumeration oracle: 404 means the room exists, 401 means it does not. Put `Depends(verify_api_key)` / `Depends(get_current_user)` before any dependency that touches the DB.
**Correct pattern:**
```python
async def get_daily_summary(
    request: Request,
    target_date: date,
    api_key: str = Depends(verify_api_key),
    room_id: int = Depends(resolve_target_to_room_id),
    pool: asyncpg.Pool = Depends(get_db_pool),
):
```
**Verification:** A request with a nonexistent target and no credential returns 401, not 404.

## Error text on member-readable routes must not leak internals
<!-- origin: L1508 sha:2fc2656cf237 -->
**Trigger:** A route protected only by `require_member` (all room members can read) fails while calling an internal service.
**Rule:** Split diagnostic detail from user-facing text. URLs, container names, upstream status, and exception strings go to `logger.error`; the user sees a constant Thai message from constants. Test the source helper, not only the router's message, and update old assertions that locked in the leak.
**Correct pattern:**
```python
logger.error("สร้าง PDF ไม่สำเร็จ: ต่อ Gotenberg ไม่ได้ (url=%s): %s", url, e)
raise PdfRenderError(PDF_RENDER_UNAVAILABLE_MSG) from e
```
**Verification:** The error detail contains no `Gotenberg`, `http`, `localhost`, or `3000`; upstream failure maps to 502 with the constant message.

## When adding a membership bypass, prove the old door stays shut
<!-- origin: L2316 sha:2bf7e43a0267 -->
**Trigger:** A new route or dependency skips `require_member` for a system bot principal.
**Rule:** The two auth dependencies have different contracts: `get_current_user` returns 404 for an unregistered bot; `get_current_user_or_bot` passes it with `user_id=None, is_bot_system=True`. Both still 403 a mapped non-member. Add twin tests — the new door opens for the bot principal, and the old route still refuses that same principal. A structural test asserts which files hold the bypass (the set, not the line count).
**Correct pattern:**
```python
assert client.get(NEW_PDF_PATH, headers=_bot_headers()).status_code == 200
assert client.get(OLD_WEB_PDF_PATH, headers=_bot_headers()).status_code == 404
```
**Verification:** Swapping the old route's dependency to the permissive one makes the twin test fail.

## Pass `None`, not `{"user_id": None}`, to the audit context
<!-- origin: L2337 sha:e3fd603dce81 -->
**Trigger:** A bot-system actor produces `actor_identifier = "user_id:None"` in `audit_logs`.
**Rule:** `get_audit_context` tests key presence with `in`, not value truthiness, so a dict containing `user_id: None` stringifies `None` into the actor. Pass `None` for the whole context on the bot-system branch. Fix at the call site; the helper has other callers relying on its current behavior.
**Correct pattern:** `client_source, actor = get_audit_context(request, None if is_bot_system else user_ctx)`.
**Verification:** Read the DB row: `user_id IS NULL`, `actor_identifier == "discord-bot:auto-attach"`, and an explicit assertion that `"None"` is absent.

## Low-privilege read endpoints need a service-side allowlist
<!-- origin: L2892 sha:fa777d3c676b -->
**Trigger:** A `require_member` endpoint returns joined participant/student records that include PII.
**Rule:** `response_model` is an output contract, not a security boundary; a PII field added later for another endpoint can flow out here. Build slim copies in the service with an explicit field allowlist. Low-privilege routes must not echo `str(e)`. Pure reads should not write audit rows — that only adds noise.
**Correct pattern:**
```python
COMPARE_MEMBER_FIELDS = ("student_id", "student_no", "first_name", "last_name",
                         "nickname", "first_name_en", "last_name_en", "nickname_en")
```
**Verification:** The response body has no PII keys and contains all allowed name keys after serialization.

## Redact centrally in `AuditLogger`, and avoid `SELECT *` on audit paths
<!-- origin: L3047 sha:ce268c453889 -->
**Trigger:** A login or mutation path copies a full row (including health, parent phone, birthday, address) into `audit_logs`.
**Rule:** Name columns explicitly on any path whose values reach audit. Enforce privacy at the single `AuditLogger.log()` boundary, not at each caller (there are many callers, and new ones will appear). Redact dicts/lists recursively, keep keys and replace values with `"[REDACTED]"`, and match patterns (`password|secret|token|api_?key|_hash$`) as well as known keys. Never mutate the caller's payload. The purge script must reuse the same redactor, not duplicate the rules in SQL.
**Correct pattern:**
```python
old_values = redact_sensitive(old_values)
new_values = redact_sensitive(new_values)
```
**Verification:** A logger test feeds a whole user row without going through `auth_service` and still sees `[REDACTED]`; a paired test proves the real `users` row received the new value.

## Audit request context: middleware fills IP/UA; trust no spoofable header by default
<!-- origin: L4387 sha:0955a915e057 -->
**Trigger:** Implementing or changing `audit_logs.ip_address`/`user_agent` capture.
**Rule:** Columns existing does not mean they are written. Set a request audit context once in middleware and reset it in `finally`, so `AuditLogger` can fall back without touching every caller. Default `TRUSTED_PROXY_HOPS` to 0 (no forwarded header trust); read `X-Forwarded-For` from the right edge; allow `CF-Connecting-IP` only with at least two trusted hops. Validate with `ipaddress.ip_address()`, truncate `User-Agent` at 512 characters, strip query strings, and mask long token segments. A second `TestClient` in one test must borrow the running client's portal to stay on the same event loop.
**Correct pattern:**
```python
token = set_request_audit_context(build_request_audit_context(...))
try:
    return await call_next(request)
finally:
    reset_request_audit_context(token)
```
**Verification:** HTTP tests read `ip_address`, `user_agent`, and `endpoint_or_command` from the DB; spoofed headers, IPv6, uppercase headers, context reset, and caller-supplied values are covered.

## Growing audit tables need keyset pagination and permission backfill
<!-- origin: L4424 sha:4519682a45bd -->
**Trigger:** Adding an audit-log viewer or introducing a new permission.
**Rule:** `students.permissions` is a snapshot written when a role is assigned; adding a permission to `roles.json` only affects future assignments. Ship an additive, idempotent migration that appends the permission to existing president/vice-president/secretary rows. Paginate a continuously growing table with keyset `(created_at, id)` plus a matching index, never `OFFSET`. Drop empty filter strings on the client; an empty string is not "no filter". Encode cursors opaquely and return 400 for a bad cursor. Write one VIEW audit row when a page opens, not on every request. Keep `AVAILABLE_PERMISSIONS` in `EditStudent.vue` in sync.
**Correct pattern:**
```sql
UPDATE students SET permissions = COALESCE(permissions, '[]'::jsonb) || '["VIEW_AUDIT_LOGS"]'::jsonb
 WHERE deleted_at IS NULL AND class_role IN ('president','vice_president','secretary')
   AND NOT COALESCE(permissions, '[]'::jsonb) ? 'VIEW_AUDIT_LOGS';
```
**Verification:** A page walk under concurrent inserts has no duplicates or gaps; the migration is idempotent; an empty filter still returns all rows.

## Register money-writing methods in the lock harness
<!-- origin: L4830 sha:af3457e27dbf -->
**Trigger:** Adding or changing finance write methods, or moving RBAC plus locking into a helper.
**Rule:** Every finance write takes `await _lock_room_money(conn, target_room_id)` as the first statement inside the transaction after RBAC, and is registered in `_MONEY_PATHS` in the same change. If the method delegates to a helper that holds RBAC and the lock, add that helper to `_LOCKING_HELPERS`. `_confirm_single_payment` receives a lock rather than taking one, so it must not be listed. The structural checker matches helper names by substring, so a new helper must not start with an existing helper's name.
**Correct pattern:** Register `(module, Class, method)` entries and the locking helper together with the new method; add the lock before the money-write marker.
**Verification:** `test_money_path_list_covers_every_manage_finance_entry_point` and the locking-helper ordering tests pass for the whole suite.
