# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Classroom Management System (ระบบบริหารจัดการห้องเรียน) — a Thai-language monorepo with 3 services. All business logic lives in the backend; the frontend and Discord bot are thin clients that **must never touch the database directly** — they talk to the backend API only.

- `backend/` — FastAPI (Python 3.12+), asyncpg raw SQL. The only service allowed to touch PostgreSQL/Redis.
- `frontend/` — Vue 3 + Vite + TypeScript SPA for students/teachers.
- `bot_discord/` — discord.py bot (slash commands) that reads/writes everything through the backend API.

The `docs/` directory contains the project's authoritative engineering rules:
- `docs/system_prompt.md` — global rules for all layers.
- `docs/rules/backend.md`, `docs/rules/frontend.md`, `docs/rules/discord-bot.md`, `docs/rules/testing.md` — per-layer rules (originally Cursor rules).
- `.agents/skills/` — per-layer engineering rules (`backend`, `frontend`, `testing`, `discord-bot`, `finance`) in `SKILL.md` + `references/*.md`. Read the owning skill before fixing/adding in that area; add new lessons there.
- `docs/domains/` — business/domain specs (finance, activities, roster, notifications, deploy/ops).
- `docs/archive/legacy-skills.md` — frozen 305-lesson history; **do not edit/append**. `docs/archive/skills-migration-manifest.json` maps every old heading to its new destination.
- `docs/versioning.md` — version policy: `VERSION` as the single source, release/tag rules, backfill, and the `GIT_SHA` → `/api/version` provenance chain.
- `docs/glossary.md` — the single Thai vocabulary users see (นักเรียน · งาน · โน้ต · การเงิน · ใบเสร็จ · กิจกรรม · ประกาศ · ห้อง) and the DB-value → Thai-label tables. Use these words in UI copy, route titles, and docs; add new terms there in the same PR.

## Commands

### Backend (run from repo root)
```bash
# Integration tests (PostgreSQL on port 5433, pytest inside a Docker container)
docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/"
```
- The `test_runner` service mounts `./backend` into `/app` and overrides `DATABASE_URL` to point at the throwaway `test_db` (Postgres 16 on host port 5433). `conftest.py` creates a fresh random-named database per session, runs `init_db` to build the full schema, and drops it afterward.
- Run a single test file: append the path, e.g. `... -v /app/tests/test_room.py`.
- Run one test by node id: `... -v /app/tests/test_room.py::test_something`.
- There is no separate lint/type-check for the backend; Python correctness is enforced by the test suite.

### Frontend (from `frontend/`)
```bash
npm install
npm run dev          # Vite dev server (default http://localhost:5173)
npm run type-check   # vue-tsc --build (required — TypeScript is strict, no `any`)
npm run build        # type-check + build
npm run lint         # oxlint --fix + eslint --fix (both auto-fix)
npm run format       # ⚠️ ห้ามรันทั้ง repo — ดูหมายเหตุข้างล่าง
npm run test:unit    # vitest (jsdom environment)
npm run test:e2e     # playwright (browsers must be installed first: npx playwright install)
```

> ⚠️ **`npm run format` ใช้ไม่ได้กับ repo นี้** — `src/` ทั้งหมด**ไม่เคยถูกจัดฟอร์มด้วย Prettier**
> ภายใต้ config ใดเลย ⇒ รันแล้วจะ rewrite **67 ไฟล์ / ~4,000 บรรทัด** ที่ไม่เกี่ยวกับงานที่ทำ
> (ไม่ใช่แค่เรื่อง `semi` — วัดแล้วทั้ง `semi: true` และ `semi: false` ต่างกัน 67 ไฟล์เท่ากัน)
> และ **ไม่มี CI gate** ตรวจ `prettier --check` ⇒ ไม่มีอะไรพังถ้าไม่จัดฟอร์ม
>
> - ต้องจัดฟอร์ม**ไฟล์เดียว** → `npx prettier --write <file>` แล้ว **override flag ให้ตรงสไตล์ repo** เช่น `--semi true`
> - ยึด **สไตล์ของโค้ดข้าง ๆ** เป็นหลัก (repo นี้ใช้เซมิโคลอน)
> - ถ้าจำเป็นต้องจัดฟอร์มทั้ง repo จริง ๆ ให้ทำเป็น **คอมมิตแยก** ตอนไม่มีงานค้าง และขออนุญาตก่อน
> - รายละเอียดเต็ม: `docs/domains/deploy-ops/proxy-health-and-docs.md` (หัวข้อ `npm run format`)

### Discord bot (from `bot_discord/`)
```bash
python main.py
```
Requires `.env` with `DISCORD_TOKEN`, `API_BASE_URL`, `API_KEY`.

Tests use **stdlib `unittest`** (not pytest — the bot image has no pytest, and installing
it needs network). Run them in the existing bot image, no new image needed:
```bash
docker run --rm -e API_KEY=test-api-key -v "$PWD/bot_discord:/app:z" -w /app \
    classroom-classroom-bot:latest python -m unittest discover -s tests -t . -v
```
- `-e API_KEY=...` is **required**: `core/config.py` deliberately has no fallback for
  `API_KEY` (it used to ship a hardcoded key). Without it, `import core.config` raises
  at collection time and every test errors even though the code under test is fine.
- The value can be fake — the suite never talks to a real backend (the whole
  `api_client` stack is stubbed).

### Infra / deploy (repo root)
```bash
cp .env.example .env            # single root .env consumed by everything
docker stack deploy -c docker-compose.infra.yml ${ENV_NAME}_infra   # Postgres + Redis
./pull_all.sh                   # fetch → build images tagged by git commit hash → zero-downtime deploy
./oh_shit.sh                    # emergency rollback to previous commit's images
./rollback.sh <image-tag>       # roll back several PRs to a known-good image tag (does not touch git)
./release.sh [--dry-run]        # sync VERSION→code, commit chore(release), annotated tag, push, GitHub Release
curl -s http://localhost:8000/api/version   # {version, git_sha, service} — proof of what is running
```
- **Never hardcode/commit real secrets.** `.env` is gitignored; everything reads from the root `.env`.
- `docker-compose.app.yml` runs backend ×3 replicas behind Traefik; the bot runs as 1 replica (stop-first).
- **Version bumps touch 5 places** (`VERSION`, `backend/core/config.py`, `frontend/package.json`, `frontend/package-lock.json` ×2) — never edit by hand, use `release.sh`; `ci-version.yml` fails the PR if they drift. Rules: `docs/versioning.md`.

## Architecture

### Backend (FastAPI) — strict MVC-like layering
```
backend/
  main.py            # entrypoint: creates asyncpg pool in lifespan, runs init_db, mounts routers
  core/
    config.py        # pydantic-settings; loads root .env
    init_db.py       # ALL table DDL lives here (schema setup)
    dependencies.py  # get_db_pool, verify_api_key, get_current_user, resolve_target_to_room_id
    rbac.py          # require_permission (granular permission check, is_admin bypasses)
    exceptions.py    # domain exceptions (StudentNotFoundError, ForbiddenError, ...)
    logger.py        # AuditLogger — inserts into audit_logs
    audit.py         # legacy log_action helper (see note below)
    utils.py         # resolve_room_id helper
  routers/           # HTTP layer only: DI, header extraction, exception→HTTPException
  services/          # ALL business logic + raw SQL + transactions
  models/            # Pydantic v2 request/response schemas
  config/roles.json  # available roles
  tests/             # pytest integration tests (conftest.py + per-module suites)
```

Layering rules (from `docs/rules/backend.md`) that must be followed:
- **Routers:** no SQL, no business logic. Extract `x_discord_id: str = Header(...)` (and use `get_audit_context(request, user_ctx)` to get `client_source` / `actor_identifier`), call a service, and translate domain exceptions into `HTTPException` with correct status codes (400/403/404). Always declare `response_model=...` to filter secret fields.
- **Services:** own all raw SQL via `asyncpg`. Receive `pool: asyncpg.Pool` via DI. Wrap multi-statement mutations in `async with conn.transaction():`. Use parameterized queries (`$1, $2, ...`) — never f-string SQL. For PATCH, use `req.model_dump(exclude_unset=True)`.
- **Models:** Pydantic v2 (`model_dump()`, not `dict()`). Date params must be typed `date`/`datetime`, never `str` (prevents `toordinal()` bugs).
- **Soft delete is mandatory** for important data (`UPDATE ... SET deleted_at = NOW()`); hard delete only in `permanent` functions after checking FK dependencies.
- **Audit logging:** every create/update/delete must write to `audit_logs` inside the same transaction, with `old_values` and `new_values`.
- **`NUMERIC/DECIMAL` columns** come back from asyncpg as `decimal.Decimal` — cast `float(row['amount'])` before arithmetic, never add/subtract a float directly.

### Backend request flow & auth
`get_current_user` (`core/dependencies.py`) normalizes every request to a `{"user_id": int}`:
1. **Discord bot path:** `X-API-Key` header matching `settings.API_KEY` + `X-Discord-Id` header → looks up `users.discord_id` → returns the mapped `user_id`.
2. **Web path:** JWT Bearer token → decodes `user_id` claim.
- `resolve_target_to_room_id` normalizes `target_id` + `target_type` (`room` for web, `server` for bot) into a canonical `room_id` so services never care about the platform.
- `require_permission(conn, room_id, user_id, permission)` (`core/rbac.py`): `SUPER_ADMIN_ID` and `is_admin` bypass; otherwise checks the `permissions` JSONB array on the `students` row.

### Frontend (Vue 3 SPA) — 4-layer structure
```
frontend/src/
  types/       # Interfaces for all data models
  services/    # axios API calls only — views never call api.get/post directly
  views/       # pages: UI logic, lifecycle, rendering
  components/  # reusable UI pieces
  stores/      # Pinia (auth store)
  layouts/     # MainLayout (authed app), GlobalLayout (lobby)
  router/      # vue-router with auth + onboarding guards
```
- `services/api.ts` is the single axios instance: attaches `Bearer` token from `localStorage`, unwraps `response.data`, redirects to `/login` on 401, and re-formats Pydantic 422 `detail` arrays into readable Thai messages.
- Auth state lives in the Pinia `stores/auth.ts`, persisted to `localStorage` (token, user profile, current room, RBAC flags). `isOnboarded` requires `prefix` + `phoneNumber`.
- Router `beforeEach` guard: requires auth → requires onboarding → requires a selected room (`currentRoomId`/`currentRole`) unless on `/lobby`, `/login`, `/onboarding`.
- UI rules: `const isLoading = ref(true)` + spinner/skeleton for every fetch; **SweetAlert2 (`Swal.fire`) only** for notifications (never `alert()`/toast); times shown in Thai and `Asia/Bangkok`. No `any` anywhere.

### Discord bot (discord.py)
```
bot_discord/
  main.py        # Bot subclass; setup_hook opens aiohttp session + loads cogs + syncs slash commands
  cogs/          # command groups (classroom_cmd, student_cmd) + redis_listener
  ui/            # discord.ui.Modal / View classes, kept separate from cogs
  services/      # api_client (singleton aiohttp session, X-API-Key header) + action_service (Redis consumer)
```
- **No DB policy:** the bot never connects to PostgreSQL. All data flows through `services/api_client.py` → backend API with `X-API-Key` and `X-Discord-Id` headers.
- Respond within 3 seconds (use `defer()` for slow API calls); always render results as `discord.Embed`; errors and personal data use `ephemeral=True`.
- `cogs/redis_listener.py` subscribes to the `classroom_events` Redis channel that the backend publishes to (via `services/action_service.py`'s `ActionService`), which is how web-triggered notifications reach Discord.

### Cross-service event flow
Backend writes to DB and publishes to Redis channel `classroom_events` (`ActionService._publish` in `backend/services/action_service.py`) → the bot's `redis_listener` cog consumes and posts to Discord. This is the only async notification path; **in backend tests, mock `ActionService` / `aioredis.from_url`** to avoid real Redis pub/sub.

## Testing conventions

The test suite is **integration-style** (real Postgres via `test_db` container). Rules from `docs/rules/testing.md`:
- Absolute state isolation: never hardcode IDs; use randomized `server_id` (`random.randint(1_000_000, 9_999_999)`) per test; rely on the `clean_database` fixture (truncates `users, rooms CASCADE`) before each test.
- **Deep DB verification is mandatory:** after asserting the HTTP status, query the DB directly through the `db_pool` fixture to prove the mutation (e.g. `deleted_at IS NOT NULL` for soft deletes).
- Mock all external side effects: `require_permission` is mocked globally (Discord ID `999` = Admin via `admin_headers` fixture); mock `ActionService._publish` or `aioredis.from_url` for anything that would hit Redis.
- Use `@pytest.mark.parametrize` for validation/boundary edge cases.
- Tests are async: `@pytest.mark.asyncio` with async fixtures (`db_pool`, `clean_database`). The `client` fixture is a sync `TestClient` wrapping the FastAPI app.

The frontend and bot follow the same conventions documented in their respective `docs/rules/*.md` files.

## Agent Skills & Knowledge Retention

- **Source of truth:** layer rules live in `.agents/skills/<skill>/SKILL.md` + `references/*.md`; business/domain specs live in `docs/domains/`; `docs/archive/legacy-skills.md` is frozen history only.
- **Read before work:** open the owning skill's `SKILL.md` and the relevant reference before changing that layer.
- **Write new lessons:** add to the owning skill's `references/*.md` or the matching `docs/domains/` doc. Never append to the archive.
- **Format:** each entry = `## <title>` + `**Trigger:**` + `**Rule:**` + `**Correct pattern:**` + `**Verification:**`; no `Date Added`, no incident narrative.

### Repo-wide invariants

1. Frontend/bot never touch the DB; routers contain no SQL or business logic.
2. Schema change = new migration; never edit an applied migration or add columns inside `CREATE TABLE IF NOT EXISTS`.
3. Time is `Asia/Bangkok`; never compare `date` with `timestamptz` without an explicit cast.
4. Every endpoint declares `response_model`; every field the UI needs must be in the model.
5. Money is integer satang at boundaries; treat `NUMERIC/DECIMAL` as `Decimal` and cast explicitly before float arithmetic.
6. Every mutation uses a transaction, the required soft-delete guard, audit logging, and correct locking on money paths.
7. Tests must be red-first and honest: deep DB verification, no green test that asserts nothing, mutation evidence for regression tests.
8. New lessons go to `.agents/skills/<skill>/references/*.md` or `docs/domains/*.md`; the archive is frozen.
9. Deploy only from the production checkout; use `pull_all.sh`/`rollback.sh`; never commit secrets or hardcode versions.
10. Docs have one source of truth: `docs/glossary.md` for vocabulary, `docs/archive/` for frozen history; references use `path#anchor`, never line numbers.

### Anti-bloat contract (CI-enforced)

- `SKILL.md` ≤200 lines (target ≤150); `references/*.md` ≤400 (target ≤250); `docs/domains/**/*.md` ≤400; `CLAUDE.md` ≤220.
- `name` matches the folder and `^[a-z0-9]+(-[a-z0-9]+)*$`, ≤64 chars; `description` ≤1,024 chars.
- One lesson = one primary destination; cross-link instead of copying.
- `docs/archive/**` is frozen; CI verifies its sha256 against the manifest.
- No line-number references into the archived knowledge base; use `path#anchor`.
- New skills require approval; a new reference needs ≥5 lessons or a distinct trigger.
- No `Date Added` or incident stories in skills/domains; each rule states trigger + correct pattern + verification.
- CI: `node scripts/check-agent-skills.mjs --strict` validates frontmatter, caps, manifest 305/305, archive hash, symlink, and origin markers.

## Notes

- The codebase and docs are primarily written in Thai; keep messages/identifiers consistent with surrounding code.
- All time handling is `Asia/Bangkok` (UTC+7).
- `.agents/skills/` holds accumulated non-obvious rules (e.g. OAuth profile key shapes — Discord uses `id`, Google uses `sub`; SQL placeholder ordering in `UPDATE`; autocomplete debounce patterns). Read the owning skill before starting work on a known area. New lessons go to that skill's `references/*.md` or the matching `docs/domains/` doc — never append to the archive.

## 🔔 การแจ้งเตือน (n8n Webhook — ยกเลิกแล้ว)

> ⛔ **webhook ของ n8n ใช้งานไม่ได้แล้วตั้งแต่ 2026-10-24** — อย่าเรียกอีก
> (`http://localhost:5678/...` = connection refused · `https://n8n.singto1597.xyz/...` = HTTP 530 จาก Cloudflare)

เดิมไฟล์นี้สั่งให้ agent `curl` แจ้งเตือนทุกความคืบหน้า (type: `success` / `question` / `info` / `error`)
ผ่าน URL `.../webhook/7158145d-...` — **กฎนั้นถูกยกเลิกแล้ว** เพราะปลายทางตาย
การยิงซ้ำมีแต่ทำให้เสียเวลาและหลอกตัวเองว่าผู้ใช้ได้รับข้อความ

**สิ่งที่ต้องทำแทน:** รายงานความคืบหน้า/คำถาม/อุปสรรค **ในแชทกับผู้ใช้โดยตรง**
ถ้าวันหนึ่งมีช่องทางแจ้งเตือนใหม่ ให้แก้หัวข้อนี้ก่อนแล้วจึงใช้
