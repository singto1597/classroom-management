# Harness honesty reference

Rules for trusting tools that report on tests, dry-runs, and cleanup.
The common failure: a tool reports success in a state where nothing ran, nothing was written, or nothing was checked.

## Do not trust an inherited failure count; A/B the failing subset

<!-- origin: L1144 sha:7afdbb3f54fc -->
**Trigger:** a previous note says "N old tests fail on main", or a full suite is expensive and you need to know whether your change caused a failure.
**Rule:** re-measure before reporting. A handed-down count often came from an incomplete run. Use a subset A/B: back up the diff as a patch, stash only the source files you changed (not tests/conftest), run the failing files, pop, and verify the patch returns. Compare exact test *names*, not just counts — equal counts with different names still hide a regression.
**Correct pattern:**
```bash
git diff > /tmp/backup.patch
git stash push -m ab -- <changed source files>
docker compose -p classroom-management -f <abs>/docker-compose.test.yml run --rm --no-deps \
  test_runner sh -c "python -m pytest -q --tb=no /app/tests/<failing file>"
git stash pop
diff -q /tmp/backup.patch <(git diff) && echo OK
```
Also check independently whether the code the test complains about already exists on HEAD.
**Verification:** the failing set matches by name before and after, not merely by number.

## A dry-run's stdout is not proof it wrote nothing

<!-- origin: L1582 sha:88564e53f9c3 -->
**Trigger:** an ops/backfill script prints "no database writes" in its default dry-run mode, or a `commit()` sits before `return`.
**Rule:** prove it at the database. In a function with dry-run and apply modes, `commit()` must live inside `if apply:`; a bare `await tx.commit()` makes dry-run write auto-provisioned rows. Take before/after snapshots plus an action-specific fingerprint (a metadata flag or a description unique to the script) so live traffic cannot be confused with your write. For production, force the session read-only at the server and prove the armor works.
**Correct pattern:**
```python
if apply:
    await tx.commit()
else:
    await tx.rollback()      # provisioned ledgers must not survive
committed = True
```
Report numbers from two sources: the script and your own read-only SQL. If they disagree, trust SQL.
**Verification:** a test must fail when the unconditional commit is reintroduced; an existing test that still passes is hollow and should be called out.

## Read-only armor proof: assert the exception type and use valid SQL

<!-- origin: L1604 sha:305cc194783e -->
**Trigger:** probing `default_transaction_read_only` with INSERT/UPDATE/DELETE/DDL and treating any exception as success.
**Rule:** Postgres parses and analyzes before execution; the read-only guard fires only at execution. Invalid SQL (for example `WHERE id = -1` when the column is `uuid`) fails at analysis with a different error, so "an exception happened" proves nothing. Assert `ReadOnlySQLTransactionError` specifically, and make every probe statement valid for the real schema (cast: `WHERE id::text = '-1'`). Other errors mean "unanswered", not "safe".
**Correct pattern:**
```python
except Exception as exc:
    blocked = type(exc).__name__
    flag = "✅" if "ReadOnly" in blocked else "⚠️"   # ⚠️ = not proven
```
**Verification:** all four statement kinds are rejected by the read-only error; if a probe is blocked by permissions, report that it was not measured rather than routing around it.

## A fixture that prepares the path makes the test never walk it

<!-- origin: L1628 sha:a8b4df21eb95 -->
**Trigger:** a test comment says "must not leave an auto-provisioned ledger" but the helper creates the ledger in advance.
**Rule:** every "must not ..." sentence in a docstring needs an assertion behind it; otherwise delete the sentence. A helper that supplies everything is useful for removing noise but poison when the mechanism under test *is* that provisioning. Force the bare path in a dedicated test that does not use the helper, and assert the resource count before/after.
**Correct pattern:** insert a finance account and category without ledgers, then assert `ledger_count == before`; add a comment forbidding the standard helper in that test.
**Verification:** reintroduce the bug and the test must fail. A test that passes against both correct and broken code is suspecting the fixture, not the assert.

## Never judge a harness through a pipe or `tail`

<!-- origin: L2226 sha:c3e3038b1902 -->
<!-- origin: L2586 sha:3238038a3f35 -->
**Trigger:** a mutation/run command ends with `2>&1 | tail -25`, reports 100% caught, or shows only a traceback instead of the summary table.
**Rule:** in POSIX `sh` (dash), a pipeline's exit code is the last command's — `tail` returns 0 even when pytest failed; there is no `PIPESTATUS`. Capture output in Python (`subprocess.run(capture_output=True)`) and slice it there. Accept only exit 1 as "tests failed" and require the runner's summary line; treat 0 as pass, everything else as `infra`. Full harness output must be written to a file: the summary table is printed *before* per-mutant details, so `tail` can cut it off entirely and make a completed run look broken.
**Correct pattern:**
```python
if not PYTEST_SUMMARY_RE.search(out):   # \b\d+ (?:passed|failed)\b
    return "infra", f"exit={rc} · no pytest summary\n{tail}"
if rc == 0: return "pass", tail
if rc == 1: return "fail", tail
return "infra", f"exit={rc}\n{tail}"
```
Run `> /tmp/harness.txt 2>&1` and read the file; if slicing is unavoidable, cut from the header or grep the summary block.
**Verification:** run one mutant manually and read raw output; `grep -rn '| tail' backend/tests bot_discord frontend` finds no remaining harness. The summary line (`จับได้ N/M | รอด ... | infra ...`) is the only trustworthy signal.

## Mutation harnesses do not share one run method; read the docstring

<!-- origin: L2601 sha:199e4abc7476 -->
**Trigger:** running `python3 backend/tests/_mutation_*.py` from the host.
**Rule:** some harnesses must run inside the container (`subprocess.run(..., cwd="/app")`), while others orchestrate `docker compose ... test_runner` from the host. A `FileNotFoundError` for `/app` or `/repo` means "wrong place", not "your code broke". Read the first 16 lines of the docstring, copy the full command including `-T` and `PYTHONDONTWRITEBYTECODE=1`, and check `git status` afterward because container harnesses write through a volume mount.
**Correct pattern:** follow the harness docstring verbatim; do not infer one method from a sibling script.
**Verification:** the harness finishes, files are restored, and `git status` is clean.

## Moving or splitting a template silently makes anchors STALE

<!-- origin: L2704 sha:35634827f3f8 -->
**Trigger:** refactoring/moving a template or source file that mutation harnesses anchor into.
**Rule:** every move or split requires `grep -n "<old filename>" backend/tests/_mutation_*.py`. An indent-preserving move leaves the anchor text valid but the path wrong, so fix the path only. STALE means the harness did not do its job — not "not applicable". A single constant such as `TEMPLATE` can invalidate every mutant at once, so check it first. Run older harnesses after edits to shared files; otherwise nobody learns the anchors rotted.
**Correct pattern:** repoint `TEMPLATE` to the new partial; leave the anchor bytes untouched.
**Verification:** all anchors are found and the run reports the expected caught count (for example 17/17).

## `cmd || echo success` cannot distinguish "nothing to do" from "command broken"

<!-- origin: L2721 sha:97551926ce58 -->
**Trigger:** verifying a deletion or cleanup with `ls <path> || echo "deleted"`.
**Rule:** `A || B` knows only that A failed, not why. A wrong cwd, a broken shell, and an absent file all produce the same success message. Confirmations must have a shape that can fail: use `if [ -e path ]; then ...; else ...; fi`, `cd` to a known root first, and never treat `rm -f` returning 0 as proof. This is the same trap as reading STALE as "passed": the tool reports "done" in a state where nothing happened.
**Correct pattern:**
```bash
cd /known/repo/root || exit 1
if [ -e "$path" ]; then echo "ยังอยู่"; else echo "ลบแล้ว"; fi
```
**Verification:** the check reports the file's actual existence; rerun after fixing the cwd and the result changes.
