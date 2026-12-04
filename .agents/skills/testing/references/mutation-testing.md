# Mutation testing reference

How to design, run, and interpret mutation harnesses (`backend/tests/_mutation_*.py`,
frontend `.mjs`, bot tests) without reporting fake results.
The harnesses exist to answer one question: would the tests notice if this line broke?

## A regression test that passes immediately is not evidence

<!-- origin: L1555 sha:a464700f1bf6 -->
**Trigger:** closing a bug with a newly written regression test that goes green on the first run.
**Rule:** prove both directions: the test fails against the old/buggy code and passes against the fix. Choose mutants that reproduce the real bug, not random edits. Restore from a backup and `grep` for leftover mutant markers before continuing. Record the mutation result in the test's header comment so the next reader knows it has teeth.
**Correct pattern:**
```bash
cp src.py /tmp/orig
sed -i 's/^        if seq > RECEIPT_SEQ_MAX:$/        if False:  # MUTANT/' src.py
pytest -k "overflow"            # must FAIL
cp /tmp/orig src.py && grep -n MUTANT src.py   # must be empty
```
**Verification:** at least one mutant fails the test; a test written from the implementation rather than the behavior is green for both the correct and broken code.

## A surviving mutant is a hypothesis: diagnose equivalence before editing tests

<!-- origin: L1570 sha:ebaab455267b -->
<!-- origin: L2637 sha:e195cdf83b76 -->
**Trigger:** the harness reports `NOT-CAUGHT`/`SURVIVE`, especially when a nearby mutant in the same area is caught.
**Rule:** first check for an invariant that already forces the behavior: `CHECK` constraints, `ALTER TABLE ... ADD CONSTRAINT`, advisory locks that serialize the path, or an earlier lookup that always hits. If the mutant is behaviorally equivalent, do not weaken the schema or delete the defensive branch; pin the *invariant*, not the clause, and report the three states separately — `CAUGHT`, `NOT-CAUGHT (equivalent, with evidence)`, `NOT-CAUGHT (real gap)`. Never merge the last two.
**Correct pattern:** `grep -n "CHECK" backend/core/init_db.py`; if `status='voided'` already requires `deleted_at IS NOT NULL`, pin it with `pytest.raises(asyncpg.CheckViolationError)` plus the passing opposite direction. For a second `except UniqueViolationError` layer reachable only if the lock/lookup assumption breaks, keep the code and record the SURVIVE rationale in the harness file.
**Verification:** the report lists every survivor with a reason; a constraint-removal experiment is what would make the pinned test meaningful.

## Back up every file a harness mutates, outside the repo

<!-- origin: L2136 sha:7e4eb098f3a9 -->
<!-- origin: L2217 sha:2e6ec0da4454 -->
**Trigger:** running a mutation harness, especially against a new file that is not yet committed.
**Rule:** copy the original to `os.tmpdir()` (with `md5sum`) *before* the run, print the path, and restore in a `finally` block for every iteration — not only at script end. A signal handler is not enough: SIGKILL, process-group kill, or power loss skips it. Untracked files cannot be recovered with `git checkout`. If a file is left mutated, diff against the backup to find the changed lines; if it is unrecoverable, tell the user the file is damaged.
**Correct pattern:**
```js
const BACKUP = resolve(tmpdir(), '_Component.original.vue')
writeFileSync(BACKUP, original, 'utf8')
// per mutation:
writeFileSync(COMPONENT, mutated, 'utf8')
try { result = runSpec() } finally { restore() }
```
**Verification:** kill the harness mid-run and confirm the file is restored; `grep -rn MUTANT` is empty and every target anchor still exists. A backup taken after the run started is the mutant, not the original.

## A counter branch with no reachable path is not a test target

<!-- origin: L2277 sha:7aea0d6c5c48 -->
**Trigger:** about to write a test for a `reused`/fallback branch in a shared helper.
**Rule:** prove the branch is reachable from the caller under test before writing the test; read the call site, not only the helper. If every iteration creates a fresh transaction and the lookup can never match, the branch exists for other callers and is dead here. Write that fact in a comment and assert the observed invariant (`reused_count == 0`) instead of pretending to cover the branch. Do not delete the branch — it is a contract for other callers.
**Correct pattern:** read `collections.py`'s `INSERT ... RETURNING id` path, then comment: "this path always has a new `trans_id`, so `reused` is always 0".
**Verification:** the comment explains why no test enters the branch; a harness mutant for it is recorded as equivalent for the same reason.

## A pre-check gate can silently defang an atomicity test

<!-- origin: L2292 sha:b291cf94007f -->
**Trigger:** adding an early validation before a transaction, while an atomicity test still passes.
**Rule:** if the early gate rejects the same condition the test used to distinguish rollback, the test now proves only that the gate works. To test atomicity, make the failure happen *after* the first write, via fault injection, and assert the injected failure actually occurred. Use an exception the router maps to a known 4xx, not a 500 that hides the meaning. A mutant that survives here is a gift — close the gap before merge.
**Correct pattern:**
```python
real = ReceiptsMixin._issue_one
calls = {"n": 0}
async def flaky(*a, **kw):
    calls["n"] += 1
    if calls["n"] == 2:
        raise ValueError("จำลอง: ใบที่ 2 ล้ม")
    return await real(*a, **kw)
monkeypatch.setattr(ReceiptsMixin, "_issue_one", flaky)
...
assert calls["n"] == 2
# deep verify: bill pending · balance unchanged · 0 transactions · 0 receipts
```
**Verification:** moving issuance outside the transaction must turn the test red; before the fault-injection test it stayed green across the whole file.

## Negative DOM assertions must not guess the surrounding markup

<!-- origin: L2450 sha:796997c0c118 -->
**Trigger:** `assert ">None<" not in html` or a similar guessed-context absence check.
**Rule:** `>None<` assumes `None` is the entire content of an element; in `เลขที่ {{ x }}` the real output is `เลขที่ None</div>`, which the pattern never matches. Search for the forbidden token directly and pair it with a positive assertion describing the correct output. `grep` the template first to ensure the word does not appear legitimately (Jinja comments are stripped, CSS may contain the lowercase form).
**Correct pattern:**
```python
assert "None" not in html, "ห้ามมี None หลุดขึ้นกระดาษ"
assert "เลขที่ รวม 2 ฉบับ" in html
```
**Verification:** a mutant that prints a raw `None` header must fail; if the only assertion is `>None<`, the mutant survives 24 other tests.

## A mutant that does not compile is INFRA, not CATCH

<!-- origin: L2532 sha:2f8782844ea9 -->
<!-- origin: L2756 sha:d6ab59ab4f17 -->
**Trigger:** the harness summary shows `infra`, or reports "11/12 caught" while one row is INFRA.
**Rule:** a mutant must be a valid program. Replacing part of an expression with a non-expression creates `SyntaxError`, so no test runs at all. Replace the whole statement with `pass`, including its closing `)`. A multi-line anchor must consume its closing bracket. Every harness needs a summary regex (`N passed/failed`, or `^(OK|FAILED)` for unittest); no summary = `infra` regardless of exit code. Never count a language error as a caught mutant.
**Correct pattern:** for an audit-log call, replace `await service_logger.log(...)` entirely with `pass  # MUTANT`; run `python -m py_compile` on the mutated file or require `CATCH`/`SURVIVE`, never `INFRA`.
**Verification:** the mutated file imports; the summary reports zero INFRA. A repeated INFRA means that mutant never proved anything, not that the infrastructure is flaky.

## A misplaced mutant is dead code and reports a fake SURVIVE

<!-- origin: L2546 sha:ba58c4356dbc -->
**Trigger:** a mutant survives while another mutant touching the same behavior is caught.
**Rule:** check *where* the mutation landed before concluding the tests are weak. If the line is unreachable — inserted after the conversion it means to remove, or on an argument copy while the source variable still holds the right value — it changes nothing. Mutate the source of truth (the real `json.loads`, the `year_be` computation), not a downstream argument. Never rewrite tests based on an unchecked survivor.
**Correct pattern:** move the mutant to the actual `json.loads` call / the `year_be` assignment; keep the anchor `old` unique (the harness's AMBIG gate) and after any earlier conversion that would make the mutant condition always false.
**Verification:** the corrected mutant becomes `CATCH`; the test does not change.

## Do not run static checks while a harness is live

<!-- origin: L2593 sha:5d6916efe730 -->
**Trigger:** running `git diff`, `git status`, `grep`, or a pre-flight script while `_mutation_*` is executing.
**Rule:** the harness mutates real files on disk and restores them in `finally`; during the run, those files are not the baseline. Any static result from that window is void, not "suspicious". Confirm `pgrep -af "_mutation_"` is empty and `grep -rn MUTANT` finds nothing before reading state. Inspect a copy outside the repo if you must check mid-run. Never commit or deploy while a harness is running.
**Correct pattern:** wait for completion, then rerun the check; unexpected `git diff` rows are the mutant, not a human edit.
**Verification:** after the harness finishes, `git status` is clean and grep finds no `MUTANT`.

## Ambiguous anchors make the harness mutate nothing

<!-- origin: L2764 sha:0e575aee5aca -->
**Trigger:** a copied block appears identically in two functions; the harness reports `AMBIG`.
**Rule:** grep the anchor before writing it; if it occurs more than once, include differentiating context (the event name, function name, or adjacent call) so it is unique. `AMBIG` means "found but cannot prove what was mutated" and `STALE` means "no longer present" — both are failures, not "skip". Deliberately copying a shape from an existing function is correct, but it creates naturally duplicate anchors; feature-specific harnesses must add context.
**Correct pattern:**
```python
_INSERT_KEY  = '        if receipt_nos:\n            payload["receipt_nos"] = receipt_nos\n'
_PUBLISH_TXN = '        await cls._publish("FINANCE_TRANSACTION", ...'
anchor = _INSERT_KEY + _PUBLISH_TXN      # now unique
```
**Verification:** `count == 1` before the run; the mutant is caught instead of skipped.

## Two guards with identical API output: assert the side effect that differs

<!-- origin: L2827 sha:4a429130f96b -->
**Trigger:** removing the first idempotency/duplicate guard leaves every test green because a second guard returns the same response.
**Rule:** when both paths are API-equivalent, find an observable they do not share — audit rows, rows written, or sequence consumed. An `except UniqueViolationError` without a savepoint rolls back the whole transaction, including audit rows written earlier. Assert both audit rows and the `reused` flag, not just the response. A survivor can mean "equivalent in what the test can see", not "tests are weak".
**Correct pattern:**
```python
rows = await conn.fetch(
    """SELECT new_values->>'reused' AS reused FROM audit_logs
       WHERE room_id = $1 AND entity_type = 'STUDENT_CREDIT'
       ORDER BY created_at, id""", room_id)
assert [r["reused"] for r in rows] == ["false", "true"]   # two rows, two layers
```
`audit_logs.new_values` is JSONB, so `->>` works directly.
**Verification:** the first-guard mutant becomes `CATCH`; a response-only test stays green for both layers.

## A harness needs an EQUIV expectation state and a SURPRISE failure

<!-- origin: L2852 sha:1af6ca582234 -->
**Trigger:** an equivalent mutant is printed as `รอด` / failure, or the file contains a comment claiming equivalence that no code enforces.
**Rule:** every harness must let a mutant declare `expect=equiv`; EQUIV is counted separately from SURVIVE and is not a failure. A declared-equivalent mutant that is caught is a `SURPRISE` — the claim was wrong (or new tests now cover it) — and must exit non-zero. Bind verdict text to the status, never to the raw `caught_by` boolean, and normalize tuple defaults instead of editing every row by hand. Comments proving equivalence without an enforcing flag are unbacked claims.
**Correct pattern:**
```python
MUTATIONS = [m if len(m) == 6 else (*m, "catch") for m in MUTATIONS]
if infra:                 status, icon = "INFRA", "🛑"
elif expect == "equiv":   status, icon = ("SURPRISE", "⚠️") if caught_by else ("EQUIV", "🟡")
else:                     status, icon = ("CATCH", "✅") if caught_by else ("SURVIVE", "❌")
```
**Verification:** the summary has separate columns for caught / survived / equivalent / refuted-equivalence / infra, and exits 0 only when there is no SURVIVE, SURPRISE, INFRA, STALE, or AMBIG.
