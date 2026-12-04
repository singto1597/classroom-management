---
name: testing
description: >
  Test design and verification gates for the classroom-management monorepo.
  Covers pytest + asyncpg integration tests, Vitest and vue-tsc checks for the
  frontend, stdlib unittest for the Discord bot, mutation-testing harnesses, and
  harness honesty (a tool that reports success while nothing ran). Use when
  writing or fixing tests, interpreting green/red results, adding a validation
  gate, changing an export layout or shared template, designing or reviewing a
  mutation harness, or deciding which checks to run before closing a task.
---

# Testing

## Scope

Owns test design, harness honesty, mutation testing, and gate selection across
backend, frontend, and bot. Feature behavior belongs to the layer skills
(`backend`, `frontend`, `discord-bot`, `finance`); base test conventions belong
to `docs/rules/testing.md`. This skill only adds the traps those documents miss.

## When to use

- Writing or repairing a pytest integration test in `backend/tests/`.
- A frontend unit test, `npm run type-check`, or `npm run lint` is red.
- Adding tests for `bot_discord` or choosing how to run them.
- Designing, running, or interpreting a `_mutation_*` harness.
- Adding a validation gate, changing an Excel/PDF layout, or editing a shared template.
- Deciding whether a suite result is trustworthy before reporting it.

## Non-obvious rules

- Service-layer tests cannot prove a route is protected; every protected endpoint needs an HTTP test. See [pytest backend](references/pytest-backend.md).
- `require_member` has no `is_admin` bypass, and `clean_database` does not reset sequences: never hardcode IDs, always use the header's room. See [pytest backend](references/pytest-backend.md).
- Date windows must be derived from `date.today()`, not hardcoded; the finance legacy/v2 cutoff makes unspecified months rot. See [pytest backend](references/pytest-backend.md).
- Export tests bind to labels (`in` / `startswith`), never to cell indices; fix structural gates one layer at a time. See [pytest backend](references/pytest-backend.md).
- A 404 assertion must include the domain `detail`, or it passes when the route prefix is missing. See [pytest backend](references/pytest-backend.md).
- Test files are type-checked: `noUncheckedIndexedAccess` affects specs; use a throwing `at()` helper, not `!`. `type-check` green does not mean `lint` green. See [vitest frontend](references/vitest-frontend.md).
- jsdom lacks `innerText`, and `.click()` does nothing on a disabled control — both produce green tests that never exercised the code. See [vitest frontend](references/vitest-frontend.md).
- A surviving mutant is a hypothesis: check for an equivalent invariant before editing tests. See [mutation testing](references/mutation-testing.md).
- A harness must prove tests ran via the runner's summary line; exit code and piped `tail` lie. See [harness honesty](references/harness-honesty.md).
- Harnesses need `EQUIV` / `SURPRISE` states and a backup of every mutated file outside the repo. See [mutation testing](references/mutation-testing.md).
- `git diff`, `grep`, or a preflight check run during a live harness reads the mutant, not the baseline. See [mutation testing](references/mutation-testing.md).
- "No SQL in this router" needs AST (docstrings mention the forbidden words); "dry-run wrote nothing" needs database proof, not stdout. See [verification gates](references/verification-gates.md) and [harness honesty](references/harness-honesty.md).
- A reported bug is a sample: grep the mechanism and enumerate sibling sites before declaring done. See [verification gates](references/verification-gates.md).
- E2E must hit the real API with a seeded JWT, and bot tests use stdlib `unittest` in the existing production image. See [verification gates](references/verification-gates.md).

## Reference routing

| Task | Read |
|---|---|
| pytest integration tests, fixtures, DB assertions, export/date traps | [references/pytest-backend.md](references/pytest-backend.md) |
| Vitest, vue-tsc/tsconfig, jsdom, frontend mutation harness | [references/vitest-frontend.md](references/vitest-frontend.md) |
| Designing mutants, classifying survivors, EQUIV/SURPRISE, backup safety | [references/mutation-testing.md](references/mutation-testing.md) |
| Trusting tool output, dry-run proof, pipes/tail, STALE, cleanup checks | [references/harness-honesty.md](references/harness-honesty.md) |
| Structural checks, message contracts, bot runner, byte-identical templates, E2E | [references/verification-gates.md](references/verification-gates.md) |

## Intentionally not repeated

- Architecture, isolation, mocking, parametrization, and test-file layout: `docs/rules/testing.md`.
- Exact test commands, ports, and compose entrypoints: root `CLAUDE.md`.
- Layer-specific behavior and schemas: `.agents/skills/backend/`, `.agents/skills/frontend/`, `.agents/skills/discord-bot/`, `.agents/skills/finance/`.
- Generic PostgreSQL/asyncpg syntax: the backend SQL reference.

## Pre-close checklist

- [ ] New regression test fails on the old/buggy code and passes on the fix (mutation proves it).
- [ ] Backend: the relevant file or full suite passes with no warnings or teardown errors; no hardcoded IDs or dates.
- [ ] Frontend: `npm run type-check`, `npm run lint`, and `npm run test:unit` all pass; new specs are included in the tsconfig project.
- [ ] Bot: `python -m unittest` in the existing image; no test dependency added to the production image.
- [ ] Harness: summary line separates caught / survived / equivalent / infra; no `MUTANT` marker or `git status` residue remains.
- [ ] Ops tool or dry-run: "wrote nothing" proven by database state or read-only armor, not by its own message.
- [ ] Structural claims verified by AST; template byte-stability checked manually when relevant.
- [ ] Report distinguishes measured facts from inferred ones, and every intentional survivor has a written reason.
