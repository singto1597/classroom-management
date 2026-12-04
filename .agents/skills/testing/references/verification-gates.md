# Verification gates reference

How to choose and build the checks that close a task: sibling enumeration, structural
tests, message observables, bot tests, byte-identical templates, and real E2E.

## A reported bug is a sample, not a census

<!-- origin: L1639 sha:0fb32cfc3450 -->
**Trigger:** fixing one location named by a review or bug report.
**Rule:** the report points at the spot someone happened to see; the mechanism usually repeats. Grep for the mechanism, not the symptom, and enumerate every site before declaring done. Extracting a helper does not migrate existing callers by itself — grep proves a single caller remains. The number of test branches should match the number of fixed sites; a single-branch test leaves the others unguarded. Re-audit finished work with "where else does this mechanism live?", not "do tests pass?".
**Correct pattern:**
```bash
grep -rn "createObjectURL\|revokeObjectURL" frontend/src/
grep -n "PdfRenderError(" backend/services/finance/pdf.py
grep -n "FOR UPDATE" backend/services/finance/*.py
```
**Verification:** the leak test has one branch per site and each mutation fails at a different assertion line; grep shows one remaining caller.

## An equivalent gate needs a message observable

<!-- origin: L2264 sha:626f5d4209ae -->
**Trigger:** removing an early pre-check leaves the final DB state identical, so no test can catch the mutant.
**Rule:** such a gate is a UX gate, not a security gate — it changes what a human reads while holding cash, not the database. Declare that in the docstring and lock its message as the contract: the shortfall numbers and the promise that nothing was recorded. Do not add assertions on state that is equal either way. An equivalent mutant here is not a weak test.
**Correct pattern:**
```python
assert "(ต้องใช้ 3 เลข แต่เหลือ 1 เลข)" in detail
assert "ยังไม่มีรายการใดถูกบันทึก" in detail
```
Compute the numbers from real values so a hardcoded message is caught.
**Verification:** the message test is the only one that fails when the pre-check is removed; the DB-state test for the same path still passes.

## Structural rules about SQL require AST, not grep

<!-- origin: L2374 sha:09dcaada9602 -->
**Trigger:** writing a test that a router contains no database access.
**Rule:** the router's docstring explains the rule and therefore contains `INSERT`/`UPDATE`, so grep flags correct code and pressures authors to delete the safety explanation. A behavioral HTTP test also cannot see a write on a path it never calls. Walk the AST, exclude docstrings, and assert both "no executable SQL literal" and "no DB method call".
**Correct pattern:**
```python
docstrings = {n.body[0].value.value for n in ast.walk(tree)
              if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
              and n.body and isinstance(n.body[0], ast.Expr)
              and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str)}
literals = [n.value for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value not in docstrings]
assert not [s for s in literals if re.search(r"\b(INSERT|UPDATE|DELETE)\b", s, re.I)]
assert not [n for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr in {"execute", "fetch", "fetchrow", "fetchval", "executemany"}]
```
**Verification:** a mutant that smuggles `UPDATE finance_receipts` into the router is caught; if the test is never mutated, it can remain a ritual forever.

## Bot tests run stdlib `unittest` in the production image

<!-- origin: L2414 sha:237d70072352 -->
**Trigger:** adding tests under `bot_discord/`.
**Rule:** the bot image is a production image and has no pytest; do not add test dependencies to it. The suite needs neither Postgres nor Discord (both mocked), so run `python -m unittest` in the existing image via a volume mount. The "tests actually ran" gate is `^(OK|FAILED)` at line start with `re.MULTILINE`, never a substring search for `OK`. Bot harnesses can run concurrently with backend harnesses because they contend for no database.
**Correct pattern:**
```bash
docker run --rm -v "$PWD/bot_discord:/app:z" -w /app \
  classroom-classroom-bot:latest python -m unittest discover -s tests -t . -v
```
```python
UNITTEST_SUMMARY_RE = re.compile(r"^(?:OK|FAILED)\b", re.MULTILINE)
```
**Verification:** mutants are caught without pytest; a broken import shows as INFRA, not CATCH.

## Prove legacy output byte-identical with `git show HEAD:` by hand

<!-- origin: L2502 sha:7d27052adbe6 -->
**Trigger:** editing a shared document template that every financial document renders.
**Rule:** the old template still exists in git; render it in a second Jinja environment with the same context and compare full strings. The payload must match the keys the real renderer passes (`documents`, `page_title`, `font_family`, `font_faces`), or the diff comes from missing keys. This comparison is a manual check, not a CI test — it depends on git and on what the base commit is. Automated coverage should instead assert behavior: an unmerged document shows no trace of the new branch. Use `{%-` / `-%}` to keep whitespace byte-stable.
**Correct pattern:**
```python
old_src = subprocess.run(["git", "show", "HEAD:backend/templates/finance/receipt.html"], ...).stdout
(Path(tmp) / "receipt.html").write_text(old_src, encoding="utf-8")
old_tpl = jinja2.Environment(loader=jinja2.FileSystemLoader(tmp),
                             autoescape=jinja2.select_autoescape(["html"])).get_template("receipt.html")
assert old_tpl.render(**payload) == render_receipts_html([ctx])
```
**Verification:** full-string equality on the manual check; the committed test asserts `"รวมเอกสาร" not in html` for the unmerged path.

## E2E must hit the real API; do not redirect docker stdout

<!-- origin: L3493 sha:95be04bc3090 -->
**Trigger:** adding or trusting a Playwright e2e suite.
**Rule:** skip only OAuth: seed the user/room/membership in the E2E database and mint a JWT with the same `create_access_token` the login uses, then inject storage via `page.addInitScript` so guards, bootstrap, API calls, and forms all run for real. Do not redirect `docker compose run` stdout into a JSON file — the legacy builder prints build logs to stdout and corrupts it while the exit code can still be 0. Write the file through a bind mount instead, validate it, and give each compose file in the same folder a distinct `name:` so `down --remove-orphans` cannot delete the other stack. A test with no data must skip with a reason, not pass hollowly.
**Correct pattern:**
```yaml
name: classroom-e2e
e2e_seed:
  profiles: ["seed"]
  command: ["python", "/app/scripts/e2e_seed.py", "/out/session.json"]
  volumes: ["./frontend/e2e/.auth:/out"]
```
```bash
docker compose -f docker-compose.e2e.yml --profile seed run --rm --no-deps \
  --user "$(id -u):$(id -g)" e2e_seed
node -e "const s=require('./frontend/e2e/.auth/session.json'); if(!s.token) process.exit(1)"
```
**Verification:** both smoke cases pass against a real Postgres/backend image; a missing session file aborts before Playwright runs.
