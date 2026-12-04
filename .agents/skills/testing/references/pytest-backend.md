# pytest backend reference

Traps and rules for the integration-style pytest suite in `backend/tests/`
(FastAPI + `asyncpg`, real Postgres via `docker-compose.test.yml`).
Base conventions live in `docs/rules/testing.md`; this file holds the non-obvious parts.

## Auth endpoint tests: mock every provider, then verify the DB

<!-- origin: L351 sha:9c356e3ae01b -->
**Trigger:** testing OAuth login/link flows or any endpoint whose service calls Discord/Google/Redis.
**Rule:** the test must exercise the HTTP layer with async fixtures while every external network call is mocked; after the response, query the DB directly to prove the provider column or soft-delete changed. Never hardcode IDs and never rely on pre-existing rows.
**Correct pattern:** `@pytest.mark.asyncio` + `db_pool`/`client`/`admin_headers`; `AsyncMock` for `exchange_code_for_token`, `get_discord_user_profile`, `get_google_user_info`; insert users with explicit `google_id`/`discord_id`; use `clean_database` for isolation; let the fixture mock `require_permission` so RBAC logic is not under test.
**Verification:** the auth suite passes with no network access, and a DB read proves the linked provider column / `deleted_at` value.

## Service-level tests cannot prove a route is protected

<!-- origin: L512 sha:db03c3556506 -->
**Trigger:** an endpoint with auth is covered only by tests that call the service method directly.
**Rule:** a green service test proves business logic, not route protection. Every protected endpoint needs at least one test through `client`; prefer an audit test that enumerates every route and asserts 401/403, with an explicit allowlist for public routes.
**Correct pattern:** keep the service tests, add an HTTP test per endpoint (or a route-auth audit such as `tests/test_route_auth_audit.py`), and treat the allowlist as a reviewed contract.
**Verification:** remove the auth dependency from the route and confirm the HTTP test fails; service tests alone will not.

## Wall-clock date windows and the legacy/v2 finance cutoff rot silently

<!-- origin: L906 sha:6d07c8123c78 -->
<!-- origin: L3546 sha:c7a7a58e05f5 -->
**Trigger:** a summary/export/overview test omits `month`/`year`, hardcodes a month window, or seeds rows created with `NOW()` while the code routes on `CUTOFF_DATE`.
**Rule:** (1) never hardcode a date range when rows are created at `NOW()` — derive it from `date.today()`; (2) an unspecified month means "current month" and moves with the wall clock, so pick the era deliberately; (3) for the dual-entry system, seed an opening balance in the journal and mutate through the service, not by inserting legacy rows; (4) error text must describe the symptom, not guess the cause.
**Correct pattern:**
```python
window_start = (date.today() - timedelta(days=7)).isoformat()
window_end   = (date.today() + timedelta(days=7)).isoformat()
```
For v2: `_provision_opening_balance(...)` creates an asset ledger + equity ledger `'3000'` and an `opening_balance` pair (asset Dr / equity Cr); income/expense go through `FinanceService.add_transaction`, transfers through `transfer_money`. For legacy tests, pass an explicit pre-cutoff `month`/`year` and backdate `created_at`.
**Verification:** run the suite on a clock outside the original window; net worth must still match. Remove the journal dual-write and the v2 assertion must fail.

## Export tests must anchor on labels, not cell indices

<!-- origin: L1100 sha:1c77c6c19d7e -->
<!-- origin: L1188 sha:a9bcae72566a -->
**Trigger:** a test reads generated Excel/PDF and asserts sheet names, row order, or `row[0]`/`row[3]`.
**Rule:** (1) bind to labels, not cell indices; (2) labels may gain suffixes, so use `in` / `startswith`, not `==`; (3) a helper that asserts the whole sheet-name/order list hides deeper failures — fix one layer, rerun, and read the next failure; (4) the label is not always in column A; check which `column=` the writer uses; (5) short openpyxl rows raise `IndexError`, not `AssertionError`; (6) when an untouched branch fails, prove it with `git stash` A/B before calling it your regression, and report the assert-vs-code decision to the user.
**Correct pattern:** keep `_find_row(rows, col, needle)` for stable labels and `_find_row_containing(rows, col, fragment)` for labels with suffixes; confirm a column index with its own assertion before reading values.
**Verification:** move the label to another column or add a suffix and the test must turn red; a reintroduced unconditional commit / renamed sheet must fail at the specific assertion.

## `clean_database` is autouse; `require_member` has no admin bypass

<!-- origin: L1113 sha:ae7966af434b -->
**Trigger:** a new HTTP test uses an auth header fixture plus a DB fixture.
**Rule:** `clean_database` truncates before every test but does not reset sequences, so never hardcode IDs. `require_member` needs a real `students` row with `status='active'` — `is_admin` does not bypass it (unlike `require_permission`). Use the room carried by the header fixture instead of creating a second room. DB fixtures must be function-scoped because `clean_database` is autouse.
**Correct pattern:** a function-scoped `_provision_auth_context` creates the user, room, and membership row, and tests target `admin_headers.room_id`.
**Verification:** assert 403 for a non-member; keep a test that proves `is_admin` does not bypass `require_member`; assert 404 for an unknown room.

## A passing 404 test can pass for the wrong reason

<!-- origin: L1281 sha:aacaa9136d43 -->
**Trigger:** most tests in a new file return 404, especially when the one "expected 404" test passes.
**Rule:** FastAPI's "no such route" 404 and a domain "not found" 404 share a status code. Suspect a missing router prefix before suspecting the service. Assert the domain `detail` text, and declare the URL as a module-level constant so the prefix is written once.
**Correct pattern:**
```python
API_PREFIX = "/api/classroom"          # from main.py's include_router
MY_DEBTS_PATH = API_PREFIX + "/{room}/finance/me/debts"
assert res.status_code == 404, res.text
assert res.json()["detail"] == "ไม่พบห้องเรียนนี้"
```
**Verification:** a wrong URL must fail on the `detail` assertion, not merely on the status.

## Every SQL clause needs a data shape where removing it changes the answer

<!-- origin: L1348 sha:e9b52b1f92bc -->
**Trigger:** testing filters/joins in an aggregate query (`IS NULL`, `legacy_category_id = ...`, `reference_type = ...`).
**Rule:** normal data often satisfies a clause incidentally, so a test can stay green with the clause deleted. For each clause, build the single shape where it matters; assert the premise against the DB before asserting the result; derive time boundaries from DB rows, not hardcoded months.
**Correct pattern:** for `transfer_group_id IS NULL`, seed a legacy row that has both a category and a transfer group; for the ledger-category join, run a leak test against another category and assert `used == 0`; for `reference_type`, use an adjustment on the exact mapped ledger. Add premise assertions such as "this row has `category_id IS NULL`" so future dual-write changes fail loudly.
**Verification:** delete the clause and the dedicated test must fail; if no such shape exists, write a comment that it is unproven rather than implying coverage.

## Tests that claim a value's source need inputs that actually differ

<!-- origin: L1793 sha:68bdf7528da8 -->
<!-- origin: L2571 sha:613450861ea5 -->
**Trigger:** moving the source of truth (`issued_at` → `event_at`) or asserting "year/day comes from the event, not the issue time".
**Rule:** if both candidate sources hold the same value, swapping the source is invisible — the test is a tautology. Force the values to differ across the boundary being measured (Thai day / Buddhist year), assert the correct value is present and the wrong one absent, and add a guard proving the test itself still has teeth. One test, one claim; cover sibling issuer functions separately because one does not test the other.
**Correct pattern:**
```python
event_utc = datetime(2000, 5, 20, 3, 0)       # event day, different from issue day
ft_id = await _seed_payment_event(..., created_at=event_utc)
assert "20 พ.ค. 2543 10:00 น." in html
assert issued_text not in html
assert issued_at.astimezone(THAI_TZ).date() != event_utc.astimezone(THAI_TZ).date()
```
**Verification:** swap the implementation to the wrong source and the test must fail; a mutation harness catches this class of tautology when a normal suite cannot.

## Substring counts include comments, CSS, and the template shell

<!-- origin: L1872 sha:8051fd3f5b56 -->
<!-- origin: L5021 sha:b127a5f39e4e -->
**Trigger:** `assert html.count("...") == N` or `assert "..." not in html` on rendered HTML/PDF.
**Rule:** a count measures the whole file, including comments the user never sees; a comment that mentions the literal is counted too. A shell template (CSS comments, base64 font data) is rendered into every document, so "not in" can be false before the feature runs. Count structural markers that only real rendering produces, and assert absence structurally (a class or tag), not by guessing prose.
**Correct pattern:** count `html.count("@page { size: A4;") == 1` or `data:font/...` for the shell; assert `'<table class="items"' not in html` for a missing table; for byte-stability hashes, mask base64 fonts with `re.sub(r"url\('data:font/[^']+'\)", "url('<FONT>')", html)`; write comments that describe the literal without spelling it, and warn the next editor.
**Verification:** add a comment containing the counted literal and the count changes; a mutant that prints `None` must be caught by the direct `"None" not in html` assertion.

## In an async-marked module, write every test as `async def`

<!-- origin: L2432 sha:613e0abfce51 -->
**Trigger:** adding a sync test (file read, AST walk) to a file that sets `pytestmark = pytest.mark.asyncio` at module level.
**Rule:** the module marker is injected into every function, so a plain `def` produces a `PytestWarning` under strict mode. Convert it to `async def` even without `await`, and comment why. Do not suppress with `filterwarnings` — that hides warnings for the whole file — and do not remove the module-wide mark just to fix one test.
**Correct pattern:** `async def test_...():` with a docstring noting the module marker; grep the repo first: if no other file writes sync tests under this mark, this is an anomaly to fix, not a style choice.
**Verification:** the file runs with 0 warnings, not merely all tests passed.

## A new validation gate turns old negative tests into false positives

<!-- origin: L2697 sha:19d0c36e6773 -->
**Trigger:** adding an earlier validation layer (a required field, a new permission) to an endpoint that already has negative tests.
**Rule:** a test asserting only `status == 400` can be satisfied by the new gate. Search every test that posts that payload and expects an error, and give it data that passes the new gate so it still exercises the intended one. Assert the reason text or error code, not just the status. Place the new gate after existing ones when practical, but choose deliberately.
**Correct pattern:** add the new required field in the shared helper (`_create_tx_api`) so all callers clear the new gate; assert the domain message for the gate under test.
**Verification:** disable the intended gate and the test must still fail for the intended reason; "green" must mean "green for the right reason".

## Do not monkeypatch Starlette `State`; pin the test toolchain

<!-- origin: L3706 sha:234f6b67690e -->
**Trigger:** swapping `app.state.db_pool` in a health/outage test, or a test summary showing `PASSED ... ERROR` and `KeyError` at teardown.
**Rule:** Starlette `State` stores attributes behind `__getattr__`; newer pytest records the old value with `inspect.getattr_static`, cannot see it, and deletes the real attribute on undo. Save and restore the attribute yourself. Separately, an unpinned `pip install pytest` lets CI change under your feet, so pin pytest/pytest-asyncio/httpx in the test image.
**Correct pattern:**
```python
@pytest.fixture
def swap_db_pool():
    original = app.state.db_pool
    def _swap(pool): app.state.db_pool = pool
    yield _swap
    app.state.db_pool = original    # restore directly, not via monkeypatch
```
**Verification:** the summary shows `5 passed` and no `ERROR`; `grep -rn "monkeypatch.setattr(app.state" backend/tests` is empty.
