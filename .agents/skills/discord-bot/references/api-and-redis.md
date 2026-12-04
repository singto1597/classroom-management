# API Client & Redis Delivery

Rules for the bot's HTTP boundary with the backend and for Redis pub/sub event delivery.

## Backend and bot must point at the same Redis instance
<!-- origin: L623 sha:30895b7950ea -->
**Trigger:** Adding or fixing a feature that publishes from the backend to the bot (e.g. CUSTOM_MESSAGE announcements); the backend logs a successful publish but the bot never receives the event.

**Rule:** Backend and bot must consume the **same Redis instance**. A compose `environment:` override that covers only the backend leaves the bot on its own default, and the two silently pass each other. Only one side having `REDIS_URL` set is the classic failure. `.env` files must contain a plain value, never a Python annotation such as `REDIS_URL: str = "redis://..."` — compose cannot parse it and fails silently. A listener must also wrap each event in its own `try/except`; one bad event must not tear down the subscription.

**Correct pattern:** Add `REDIS_URL=redis://${ENV_NAME}_infra_redis:6379/0` to `bot_discord` in `docker-compose.app.yml` as well as the backend. Make `REDIS_URL` required in `backend/core/config.py` (no default that can point at a wrong instance). In `bot_discord/core/config.py`, read the env var first, fall back by `${ENV_NAME}_infra_redis` convention for local dev, and validate the `redis://` format. Set it for `test_runner` in `docker-compose.test.yml`, and wrap `process_event` per event in `redis_listener.py`.

**Verification:** `grep -rn REDIS_URL docker-compose*.yml backend/core/config.py bot_discord/core/config.py .env*` and confirm every producer and consumer resolves to the same host/port/db. Publish one test event and watch the bot receive it.

## GET /{target_id} 404 can come from target resolution or bot identity auth
<!-- origin: L656 sha:32998f502cc0 -->
<!-- origin: L667 sha:9371999bc84b -->
**Trigger:** The bot calls `GET /api/classroom/<server_id>?target_type=server` (e.g. to find `announcement_channel_id`) and gets 404 even though the room exists and CUSTOM_MESSAGE publishing works.

**Rule:** A 404 on this endpoint has two independent layers, and both must be checked. First, resolving the target in a separate dependency and then querying `WHERE id=$1` hides which lookup failed; switch the column in the service query instead. Second, FastAPI resolves **all** dependencies before the handler, so `get_current_user` runs first. On the bot path it executes `SELECT id FROM users WHERE discord_id = $1` with `X-Discord-Id = self.bot.user.id`; the bot application is usually not in `users`, so it raises 404 **before** `server_id` is ever resolved. Endpoints meant as system RPCs for the bot must not use human-style `get_current_user`.

**Correct pattern:** In `ClassroomService.get_room_data`, choose `where_column = "server_id" if target_type == "server" else "id"` and query `WHERE {where_column} = $1 AND deleted_at IS NULL`. The router reads `target_id: int = Path(...)` and `target_type: Literal["server","room"] = Query("room")` directly and translates `RoomNotFoundError` to 404 itself. Keep `id` and `announcement_channel_id` in the response contract. For bot-only RPCs use `verify_api_key` (checks `X-API-Key` only) instead of `get_current_user`. For the fallback audit lookup, search `WHERE id = $1 OR server_id = $1` and guard the FK with a safe room id. Discord snowflakes fit in Python `int` and `BIGINT`; do not convert them to strings.

**Verification:** `test_bot_unregistered_identity_404` (bot id absent from `users`, correct server id still 404) versus `test_bot_registered_identity_200` (bot id inserted, 200). Run both: the pair proves the auth layer is what changed, not the column switch.

## Bot calls must always send target_type=server
<!-- origin: L1257 sha:7993e43b6f2d -->
**Trigger:** Any bot call to an endpoint that takes a single `target_id` whose meaning is selected by `target_type` (finance summary, debtors, collection, my-debts).

**Rule:** `target_type` defaults to `"room"` because web users are the majority. A bot that sends `interaction.guild_id` without `target_type=server` has the guild id interpreted as a `room_id`; `resolve_room_id` finds nothing and returns 404 "ไม่พบห้องเรียนนี้", which looks like "the room is not linked to Discord" even when it is. The type system cannot catch this: `target_type: Literal["server","room"] = Query("room")` says nothing about what `target_id` means. Send the kind explicitly from the client **every time**, from one place.

**Correct pattern:** Centralize in `_server_params(**extra)` in `bot_discord/services/finance_api.py`, which always includes `{"target_type": "server"}` and drops `None` values (aiohttp would serialize them as empty strings). Keep cogs dumb: `defer()` → call a service wrapper → `followup.send(embed=...)` → catch errors. All validation, Thai date formatting, embed building, and length clipping belong in `services/`, testable without Discord.

**Verification:** Backend test `test_my_debts_via_server_target_matches_the_bot_path` must assert both directions in one test: with `target_type=server` → 200, same guild id without it → 404. Also run the smoke script inside the bot image (`PYTHONPATH=/app`, `TZ=UTC` / `America/New_York` / `Asia/Bangkok` must agree) covering formatters, `validate_period`, `_server_params`, all embed builders, and Discord length caps. `format_thai_date` receives a date only and must not run timezone conversion. Remember `api_client.request` always parses JSON and never calls `raise_for_status`, so it cannot fetch binary PDFs or handle 204 without a client change.

## Slow work in the Redis listener changes the contract for every notification
<!-- origin: L2396 sha:e1d9f954d6fe -->
**Trigger:** Adding a slow step (PDF attachment via Gotenberg, external call) to `cogs/redis_listener.py`.

**Rule:** `listen_to_redis` is the shared bottleneck for **all** bot notifications. The original loop is sequential: `await` on one event blocks every other event for the full duration (Gotenberg timeout is 60s, server-side 120s). Adding concurrency to a sequential loop changes a contract other features rely on — ordering, and the guarantee that the next event does not start early — even if the edited branch looks local. Keep any change to the narrowest branch, and make the concurrency change visible in review.

**Correct pattern:** Wrap only the branch that can be slow (`data.get("receipt_nos")`) in `asyncio.create_task`, leaving the single-bill path sequential. Add an `asyncio.Semaphore` to bound queued work and retain a reference to each task so it is not garbage-collected mid-flight. Comment **why** at that point, not just what. Publish only **after** the DB transaction commits (`add_transaction`); publishing earlier lets the bot request a PDF with an uncommitted number and get a 404 that looks like "Gotenberg is down". If the shared path expands to every finance entry, re-evaluate the semaphore size and the "attachment failed but message must still go out" rule as **new work**, not a switch flip.

**Verification:** `bot_discord/tests/test_pdf_attach.py::ProcessEventConcurrencyTest::test_payment_with_receipts_is_not_awaited_inline` proves non-blocking (an observable different from correctness). Mutation `_mutation_pdf_attach.py` BM4 (revert to `await`) and BM7 (publish before commit) must both be caught.

## Read the response body only after checking status
<!-- origin: L3139 sha:1bfa05ae955c -->
**Trigger:** Editing `bot_discord/services/api_client.py`; a command fails while the backend is down and the user sees only "ใช้คำสั่งไม่ได้" with no cause.

**Rule:** Never call `response.json()` before knowing the status. When the backend is down and a proxy returns an HTML 502, the JSON parse raises `aiohttp.ContentTypeError`, which is **not** a subclass of `APIException`; every `except APIException` in the bot misses it and the failure escapes as a stack trace or silence. Every failure path must surface as the single exception type callers catch. Also set an explicit timeout: aiohttp's default is 5 minutes while a Discord interaction dies at 3 seconds, so a hung request produces "The application did not respond" with no hint that the backend hung.

**Correct pattern:** Define `DEFAULT_TIMEOUT = aiohttp.ClientTimeout(total=15, connect=5)` and `PDF_TIMEOUT = aiohttp.ClientTimeout(total=180, connect=5)`; apply with `kwargs.setdefault("timeout", DEFAULT_TIMEOUT)`. Wrap both the request and body read in `try/except APIException: raise` and `except (aiohttp.ClientError, asyncio.TimeoutError) as e: raise APIException(_describe_transport_error(e)) from e`. Decode bytes via a `_parse_json(raw, status)` helper that converts `ValueError` into `APIException` rather than relying on `response.json()` content-type checks. `_describe_transport_error` returns Thai text; never let `str(exc)` reach Discord.

**Verification:** `bot_discord/tests/test_api_client.py` (`BackendErrorTest`, `TransportErrorTest`, `RequestTimeoutTest`). Stubs must raise `aiohttp.ContentTypeError` for non-JSON, not omit `.json()` and produce `AttributeError` — otherwise the test catches a real failure for the wrong reason. Against the old client the suite must fail (9/21), including cases failing with the real `ContentTypeError`.

## A reconnect loop without finally leaks connections
<!-- origin: L3242 sha:bbe06efb9763 -->
**Trigger:** Editing `RedisListener.listen_to_redis`; the bot goes quiet after a Redis blip or after a deploy where Redis and the bot start together.

**Rule:** A `while True` loop that creates a new `aioredis.from_url(...)` each iteration and has no `finally` leaks the previous connection pool and pubsub on every disconnect. Reconnecting then exhausts Redis connections and the symptom is "the bot is silent" with nothing in the bot log pointing at its own leak. Variables declared **inside** `try` are invisible to `except`/`finally`, so a half-created resource is never closed. This happens on boot too: if Redis is not awake, `ping()` fails and the loop retries every 5 seconds — deploy is the guaranteed case, not a random network event.

**Correct pattern:** Declare `redis_client = None` and `pubsub = None` **outside** `try`, then close them in `finally`. Close best-effort: wrap each resource in its own `try/except` and log a warning, because a failed cleanup must not kill the loop and stop reconnection. On redis>=5 use `await pubsub.aclose()` (`close()` is deprecated). `except Exception` does not catch `CancelledError`, so `finally` must still run correctly during shutdown.

**Verification:** `bot_discord/tests/test_redis_listener_resources.py` (3 tests). Count loop iterations rather than only asserting no exception; drive exit with a `CancelledError` raised from `from_url` so `finally` runs. Removing the `finally` block must fail all 3.
