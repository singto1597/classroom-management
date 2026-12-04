# Layering and HTTP contracts

Router/service/model boundaries, response serialization, error translation, bot identity, and shared-helper traps.

## OAuth linking must validate provider and existing link
<!-- origin: L338 sha:abd242ac1a00 -->
**Trigger:** Editing `link_oauth_account`, or writing tests that build OAuth profiles.
**Rule:** Discord profiles expose the account id under `id`; Google uses `sub`. Fetch the current user's provider-specific column, reject a different id for the same provider with `ForbiddenError`, and validate `provider` with a `Literal["google", "discord"]` sub-model instead of constructing `ValidationError.from_exception_data()` by hand.
**Correct pattern:** `SELECT id, email, phone_number, birthday, {provider_id_col} FROM users WHERE id = $1`; compare the incoming provider id to that column; raise `ForbiddenError` on mismatch.
**Verification:** Tests supply `id` for Discord and `sub` for Google; a duplicate link with a different id is rejected, and re-linking the same id is idempotent.

## Bot system identity needs `get_current_user_or_bot`
<!-- origin: L646 sha:67884c7cef38 -->
**Trigger:** A route is called by the bot application itself, whose `X-Discord-Id` is not present in `users`.
**Rule:** `get_current_user` returns 404 for an unregistered bot id. Add `get_current_user_or_bot`: bot path with a mapped user returns `{"user_id": id, "is_bot_system": False}`; an unmapped bot application returns `{"user_id": None, "is_bot_system": True}` instead of 404. Do not change `get_current_user` itself — many call sites assume `user_ctx["user_id"]` is non-null.
**Correct pattern:** Route uses the new dependency and passes `user_id=None if is_bot_system else user_ctx["user_id"]`; a real bot user who is not a room member still hits `require_member` and gets 403.
**Verification:** System bot principal gets 200 on the system route; the old web route still returns 404 for that same principal.

## Adding `__all__` breaks wildcard-import consumers
<!-- origin: L1092 sha:5e2aa191940a -->
**Trigger:** Adding `__all__` to `models/finance_schemas.py` or any module imported with `from ... import *`.
**Rule:** With `__all__`, a wildcard import stops re-exporting names the module happened to expose, including stdlib names such as `date`/`datetime` that routers used accidentally. Adding `__all__` is therefore a breaking change. `grep` for `import \*` first; convert consumers to explicit imports before adding it.
**Correct pattern:** Leave `__all__` out, or migrate every wildcard consumer to explicit names in a separate change.
**Verification:** Both finance routers import successfully and the finance statement HTTP tests pass.

## Validate external ids against the destination column width
<!-- origin: L1297 sha:83cee3abb146 -->
**Trigger:** A path/body id is compared to `rooms.id` (a `SERIAL`/int4 column), especially when `target_type` is missing.
**Rule:** Python `int` is unbounded but int4 is not; asyncpg raises `OverflowError` while binding a snowflake-sized id, producing HTTP 500 instead of a diagnosable 404. Guard before the query. A symptom of "large values fail, small values work" points at int4/int8 width before logic.
**Correct pattern:**
```python
if not (0 < room_id <= 2_147_483_647):
    raise RoomNotFoundError("ไม่พบห้องเรียนนี้")
```
**Verification:** A guild-id-sized value sent without `target_type` yields 404/400, never 500; tests that intentionally exercise the `target_type` trap use an int32-safe value.

## `response_model` is an allowlist: declare every returned field
<!-- origin: L1753 sha:ea81e7e2df68 -->
**Trigger:** A service gains a new response key, but a body-level test still gets `KeyError` while the route returns 200.
**Rule:** FastAPI filters out keys not declared by `response_model` with no warning, no log, and a 200 status. Add the field to the response model or a subclass. Do not add endpoint-specific fields to a shared model used elsewhere.
**Correct pattern:**
```python
class TransactionRevertResponse(SuccessResponse):
    voided_receipts: List[str] = []
```
Change `response_model` at that one route.
**Verification:** The test asserts the HTTP body, not only the status code.

## Build response dicts with every required field
<!-- origin: L1933 sha:743e562921b3 -->
**Trigger:** An endpoint returns 500 on every call with `ResponseValidationError: ... 'type': 'missing'` after the service succeeds.
**Rule:** A `response_model` that requires fields is a contract on the dict source. When two builders produce the same dict shape, both must fill the same identity keys. `ResponseValidationError` means serialization failed after correct DB work — do not chase the SQL.
**Correct pattern:** Fill the identity fields at the point where the response dict is assembled, copying the sibling path exactly:
```python
plan = cls._build_plan(balance=balance, bills=bills)
plan["student_id"] = student_id
plan["student_no"] = stu["student_no"]
plan["student_name"] = stu["display_name"]
```
**Verification:** Tests exercise both construction paths and compare their key sets.

## Never use `hash()` for values clients reference
<!-- origin: L2059 sha:3f9836ac27bc -->
**Trigger:** Generating stable ids, cache keys, filenames, or signatures from strings.
**Rule:** CPython salts `str` hashing per process (`PYTHONHASHSEED`); the same input yields different values across replicas and restarts. Use a deterministic function: `zlib.crc32` for speed, `hashlib.blake2b`/`sha256` for collision resistance, and `hmac`/`hashlib` when the value is security-relevant.
**Correct pattern:**
```python
return -(zlib.crc32(str(journal_uuid).encode("utf-8")) % (2**31 - 1) + 1)
```
**Verification:** Run the value-generating code in child processes with different `PYTHONHASHSEED` values; pair it with a test proving `hash()` really differs, so the stability test cannot pass vacuously.

## Use `@classmethod` only when the body uses `cls`
<!-- origin: L2609 sha:be0ede2c4854 -->
**Trigger:** `TypeError: ... takes 1 positional argument but 2 were given` raised when a helper is called, not when the module is imported.
**Rule:** A classmethod binds its first argument regardless of its name. A helper declared `@classmethod` with a dict parameter and no `cls` usage passes import, lint, and type-check but fails when called as `cls.helper(d)`. Use `@staticmethod` for pure helpers.
**Correct pattern:** Pure formatting helpers take `@staticmethod`; anything called from document rendering gets a render-path test.
**Verification:** Call the helper directly in a unit test and render the document type at least once.

## Change `response_model` whenever a service return shape changes
<!-- origin: L2663 sha:52c74f038a7d -->
**Trigger:** The frontend receives `undefined` while the backend log shows the value was returned.
**Rule:** Service-level tests bypass serialization and cannot see this class of bug. Update the router's `response_model` in the same change as the service shape. New response schemas should inherit `SuccessResponse` so `status`/`message` do not disappear.
**Correct pattern:** `response_model=TransactionCreateResponse` where the model declares `receipt_no`, `doc_type`, and `doc_type_label`.
**Verification:** An HTTP test (`client.post(...)`) asserts the document number reaches the client.

## Parameterize user-facing labels in shared functions
<!-- origin: L2728 sha:a68fe79e57fd -->
**Trigger:** Reusing a helper written for one domain on a second domain with different vocabulary.
**Rule:** Reusable logic does not imply reusable wording. A Thai label tied to the item type ("ใบเสร็จ" vs "เอกสาร") must be a parameter whose default preserves the original caller's behavior. Adding a second caller is new work, not flipping a switch.
**Correct pattern:**
```python
async def _deliver_payment_message(self, channel, content, embed, files,
                                   attach_label: str = "🧾 ใบเสร็จ"):
```
The new caller passes `attach_label="🧾 เอกสาร"`.
**Verification:** A test asserts the new caller's wording, and another confirms the message still sends when Discord rejects the attachment.

## Generic functions take their handler as a parameter
<!-- origin: L2741 sha:d117d5186507 -->
**Trigger:** A generic spawner/runner hardcodes which notification or action it calls.
**Rule:** Hardcoding a single destination discards knowledge only the caller has, and choosing the wrong handler fails silently. Take the callback as a required parameter (no default). Tests must inject their own fake handler; "some call happened" passes even when the wrong target was chosen.
**Correct pattern:**
```python
def _spawn_pdf_task(self, handler, server_id: int, data: dict) -> None:
    async def runner():
        async with self._pdf_semaphore:
            await handler(server_id, data)
```
**Verification:** The fake handler is asserted to have been called, and a concurrency test proves two document events never cross wires.

## Missing response fields can blank a Vue page
<!-- origin: L2783 sha:e847fab528a2 -->
**Trigger:** A mobile page shows a white screen or a permanent skeleton with clean server logs and no 5xx.
**Rule:** Keys dropped by `response_model` become `undefined`; a template accessing `.length` or `[0]` on them throws and Vue discards the subtree. Declare every field the payload sets. "No value" is `null`/`[]`, never a missing key. JSON and PDF routes sharing a service have different serialization, so PDF tests prove nothing about the JSON contract.
**Correct pattern:** Extract shared fields into `VoucherFields` and inherit it in every response model that carries vouchers; verify the `SELECT` also includes every source column.
**Verification:** HTTP JSON tests cover every route returning that model (receipt detail and batch detail), asserting each snapshot key.

## A router that rebuilds the response drops new keys
<!-- origin: L2817 sha:133d7f515f57 -->
**Trigger:** A router constructs `SomeResponse(...)` field-by-field instead of returning the service dict.
**Rule:** A rebuilt response pins the key set at the router, and `response_model` cannot warn about keys that were never forwarded. Add the field to both the model and the construction (use `.get()` for optional paths), or refactor the router to `return result` — but only as a separate tested change. A non-optional TypeScript field with no test is an unchecked lie.
**Correct pattern:** `JoinRoomResponse(room_name=result.get("room_name"), ...)` plus `room_name` declared on the model.
**Verification:** An HTTP join test asserts `room_name` is present in the body.

## Never use bare `except` in async code
<!-- origin: L3075 sha:0ca794d9ebbf -->
**Trigger:** Reviewing autocomplete/parser handlers; deploys or Ctrl-C leave tasks hanging.
**Rule:** Bare `except:` swallows `asyncio.CancelledError`, `KeyboardInterrupt`, and `SystemExit`. `except Exception` fixes cancellation but still hides project bugs such as `KeyError`/`AttributeError`. Catch the expected type silently; catch `Exception` separately and call `logger.exception`. Validate the return type as well.
**Correct pattern:**
```python
except APIException:
    return []
except Exception:
    logger.exception("autocomplete failed")
    return []
```
For parsers, catch `json.JSONDecodeError` and return `parsed if isinstance(parsed, list) else []`.
**Verification:** Tests force `CancelledError`/`KeyboardInterrupt` and assert they escape; a JSON string stored in `permissions` yields `[]`, not a string.

## Order `except` clauses narrow to wide; re-raise `HTTPException` first
<!-- origin: L3105 sha:1acbf3f09c69 -->
**Trigger:** An auth endpoint returns 500 for an expired code, or monitoring cannot separate user error from an outage.
**Rule:** `HTTPException` subclasses `Exception`, so a catch-all converts intended 400s into 500s. Always catch `HTTPException` first and re-raise it. Never put `str(e)` from unknown exceptions into `detail`; log it and return a generic message. Business-facing messages belong to a project exception class (for example `ForbiddenError`) with its own `except` clause. SQL never lives in a router.
**Correct pattern:**
```python
except HTTPException:
    raise
except ForbiddenError as e:
    raise HTTPException(400, detail=str(e))
except Exception:
    logger.exception("...")
    raise HTTPException(500, detail="... ไม่สำเร็จ กรุณาลองใหม่อีกครั้ง")
```
**Verification:** HTTP contract tests cover each branch; mutants that remove the `HTTPException` or `ForbiddenError` handler fail.

## Give mixin helpers domain-specific names
<!-- origin: L4643 sha:2ba73a6a915a -->
**Trigger:** Adding a mixin to `FinanceService`, then an unrelated test file fails with `KeyError` or `TypeError`.
**Rule:** `cls.helper(...)` resolves through the MRO, not lexically. A same-named helper in an earlier mixin silently overrides the later one. Name helpers per domain (`_shape_fine_batch`, not `_shape_batch`); when a conflict appears, rename to a longer, more specific name rather than trying to remember a banned list.
**Correct pattern:** Run a duplicate-def-name check over `services/finance/` before merge; keep a docstring warning on the new helper.
**Verification:** The duplicate-name check reports none, and both mixins' test suites pass together.

## Adding a SQL column is not enough; update the response model
<!-- origin: L4656 sha:3bf6fd972856 -->
**Trigger:** A UI navigation or chip needs a new field from an existing endpoint.
**Rule:** `response_model` serializes only declared fields. A column added to the `SELECT` reaches a direct service call but not HTTP. Add the field to the model with a safe default for old rows, and test the value the UI actually consumes.
**Correct pattern:** `collection_kind: str = "project"` and `fine_id: Optional[int] = None`, then the Vue picks the route from `item.fine_id`.
**Verification:** An HTTP test asserts `collection_kind`/`fine_id` for both a project bill and a fine bill; `npm run type-check` passes.
