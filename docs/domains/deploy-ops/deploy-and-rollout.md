# Deploy and Rollout

> ขอบเขต: การ deploy stack, image tag/provenance, การตรวจ rollout และ rollback ของ service ที่เพิ่มใหม่
> รวมวินัยของสคริปต์ deploy/backup ที่รันบนเครื่องจริง — คำสั่งพื้นฐานดู `CLAUDE.md`, นโยบายเลขเวอร์ชันดู `docs/versioning.md`

## Health check must return 503 when the database is down
<!-- origin: L3324 sha:9252df4d429c -->
**Trigger:** แก้ `/health`, แก้ healthcheck ใน `docker-compose.app.yml`, หรือ backend ต่อ DB ไม่ได้แต่ยังขึ้น `healthy`
**Rule:** `except` ที่ `return {"status": "error"}` เฉย ๆ ทำให้ FastAPI ตอบ **200** ⇒ `curl -f` ผ่าน ⇒ Swarm มองว่า task ใหม่พร้อม แล้วฆ่า task เก่าที่ใช้งานได้จริงทิ้ง. ต้อง `raise HTTPException(status_code=503, ...)` ให้ status ตรงกับความจริง และ `try` ต้องคร่อมทั้ง `acquire()` และ `fetchval()` เพราะ connection ตายกลางทางพบบ่อยกว่า. body ของ `/health` เป็น public route (ไม่มี auth) ⇒ ห้ามให้ exception ต้นทางรั่ว (ข้อความ asyncpg อาจพา host/port/user ติดมา) — คืนค่าคงที่เท่านั้น. เทสต์ต้องยืนยันทั้ง "ได้ 503" และ "มีคนใช้ status นั้นจริง" (compose ยังใช้ `curl -f .../health`)
**Correct pattern:**
```python
try:
    async with pool.acquire() as conn:
        await conn.fetchval("SELECT 1")
except Exception:
    raise HTTPException(
        status_code=503,
        detail={"status": "error", "database": "disconnected"},
    )
```
เทสต์ที่แกะ `docker-compose.app.yml` ต้องเมานต์ไฟล์เข้า container แบบ read-only (`./docker-compose.app.yml:/repo/docker-compose.app.yml:ro`) เพราะ `test_runner` เมานต์แค่ `./backend:/app`; และห้าม `import yaml` (`PyYAML` ไม่อยู่ใน `requirements.txt`) — แยกด้วย indent แทน
**Verification:** `pytest backend/tests/test_health_check.py` (ปกติ 200, acquire พัง 503, query พัง 503, ไม่รั่ว exception, compose ใช้ `curl -f`). Mutation test: ใส่ `return {"status": "error"}` กลับ ⇒ ต้องมีเทสต์ fail พร้อมเห็น `200 OK` คู่กับ `ConnectionRefusedError`

## IMAGE_TAG must be exported for every stack deploy
<!-- origin: L3339 sha:64788fd71c18 -->
<!-- origin: L3725 sha:2661ca89509f -->
**Trigger:** รัน `docker stack deploy` มือ (แก้ `.env`/compose อย่างเดียว), rebuild image ด้วย tag เดิม, หรือสงสัยว่าโค้ดที่รันอยู่คือ commit ไหน
**Rule:** compose อ้าง `${IMAGE_TAG}` ซึ่ง **ไม่มีใคร export ให้** ⇒ ตกไป `:latest` ที่ในเครื่องนี้คือ image เก่า (`docker stack deploy` สำเร็จ, `3/3` เขียว, แต่รันโค้ดย้อนหลัง). ใช้ `${IMAGE_TAG:?"..."}` ให้ "ลืม export" = deploy ล้มดัง ๆ. ข้อความ error **ห้ามมีขีด `-` ที่ตำแหน่งใดก็ได้** เพราะ parser อ่านเป็นไวยากรณ์ `:-` แล้วเอาเศษหลังขีดไปเป็น tag เงียบ ๆ (`${IMAGE_TAG:?run pull-all now}` ได้ tag `all now`); เครื่องหมายคำพูดไม่ใช่ข้อบังคับ. ห้าม `git reset --hard` repo ที่สคริปต์กำลังรันอยู่ (bash อ่านสำเนาเก่าจนจบ ⇒ build ด้วยคำสั่งเก่า). Image tag เดิม ≠ deploy ใหม่: Swarm เทียบ spec ไม่เทียบ digest ⇒ ต้อง `docker service update --force`
**Correct pattern:**
```bash
export IMAGE_TAG=$(git rev-parse --short HEAD)
docker stack deploy -c docker-compose.app.yml ${ENV_NAME}_app
```
ถ้าต้อง reset checkout ให้ทำ **ก่อน** เรียกสคริปต์:
```bash
cd ~/ops/deploy/classroom-staging
git fetch origin && git reset --hard origin/main
./pull_all.sh
# rebuild tag เดิม = ต้องบังคับ recreate
docker service update --force --image classroom-${ENV_NAME}-backend:${IMAGE_TAG} ${ENV_NAME}_app_backend
```
ทดสอบ compose ต้องใช้ `docker stack config` (production ใช้ตัวนี้) — `docker compose config` อ่าน `.env` ต่างกัน จึง "ผ่านในเครื่อง แต่ล้มบนเครื่องจริง"
**Verification:** `docker service inspect <svc> --format '{{.Spec.TaskTemplate.ContainerSpec.Image}}'` เทียบ `git rev-parse --short HEAD`; `curl -s .../api/version` ต้องได้ `git_sha` ไม่ใช่ `unknown`; `docker inspect <container> --format '{{json .Config.Env}}' | grep GIT_SHA`

## Session lifetime is decided by the deployed .env, not the code default
<!-- origin: L3395 sha:af2d352f2e1c -->
**Trigger:** ผู้ใช้ต้องล็อกอินใหม่บ่อย หรือจะเปลี่ยน `ACCESS_TOKEN_EXPIRE_MINUTES`
**Rule:** `default` ใน `backend/core/config.py` ถูก `.env` ทับเสมอ ⇒ ค่าที่มีผลจริงคือ `.env` ของ checkout ที่รันอยู่ ต้องเปิดไฟล์นั้นดู ห้ามสรุปจากโค้ด. แก้ค่าจริงแล้วต้องแก้ `.env.example` ในงานเดียวกัน ไม่งั้นเครื่องถัดไปรับค่าผิดต่อ และค่าที่ "ดูสมเหตุสมผล" (เช่น 24 ชม.) จะไม่มีใครสงสัย. อายุ token ที่ยาวขึ้นโดยไม่มี refresh = แค่ยืดเวลาตาย. auto-refresh ที่ล้มเหลว **ต้องเงียบและไม่ล้าง session** — แยก "ต่ออายุไม่ได้" ออกจาก "ไม่ได้ล็อกอิน"
**Correct pattern:**
```python
# POST /api/auth/refresh — รับเฉพาะ token ที่ยังไม่หมดอายุ
async def refresh_access_token(pool: asyncpg.Pool, user_id: int) -> str:
    exists = await conn.fetchval(
        "SELECT 1 FROM users WHERE id = $1 AND deleted_at IS NULL", user_id)
    if not exists:
        raise HTTPException(status_code=404, detail="User not found")
    return create_access_token(data={"user_id": str(user_id)})
```
frontend `refreshSession()` throttle ~12 ชม. และกลืน error โดยไม่ล้าง token
**Verification:** `pytest backend/tests/test_auth_refresh.py` — token ใหม่ต้องใช้ยิง `/api/auth/me` ได้จริง, `exp` ยาวขึ้น, `user_id` เป็น `str`, token หมดอายุได้ 401 (ไม่มี grace window); `docker inspect <container> | grep ACCESS_TOKEN_EXPIRE_MINUTES` ตรงกับ `.env`

## `3/3` is not proof the new version is serving
<!-- origin: L3439 sha:50b2c0e81fa0 -->
**Trigger:** deploy จบแล้วจะสรุปว่าสำเร็จ หรือกำลังตัดสินใจ rollback
**Rule:** `update_config: {order: start-first}` สร้าง task ใหม่ก่อนปิดตัวเก่า ⇒ ช่วง rollout มี replica เก่า+ใหม่ปนกัน (เช่น 4 ตัว) และ Traefik ยังส่งคำขอไปตัวเก่า. `docker service ls` ขึ้น `3/3` ตั้งแต่ต้นเพราะนับจำนวน task ไม่ได้บอกเวอร์ชัน; `{{.Image}}` อ่านจาก spec ที่อัปเดตแล้ว. `exit 0` ของสคริปต์ไม่ใช่หลักฐานว่าโค้ดใหม่รับงาน. ผลตรวจที่ "ดูเหมือนพัง" ต้องตรวจซ้ำก่อนสั่ง rollback (rollback ตอนของใหม่กำลังขึ้น = ถอยหลังโดยไม่รู้สาเหตุ)
**Correct pattern:** รอจาก `docker ps` (ของจริง) ไม่ใช่ `docker service ls`:
```bash
for i in $(seq 1 60); do
  n_new=0; n_old=0
  for c in $(docker ps --filter "name=production_app_backend" --format '{{.ID}}'); do
    if docker inspect "$c" --format '{{range .Config.Env}}{{println .}}{{end}}' \
       | grep -q '^ACCESS_TOKEN_EXPIRE_MINUTES=43200'; then n_new=$((n_new+1)); else n_old=$((n_old+1)); fi
  done
  [ "$n_new" -ge 3 ] && [ "$n_old" -eq 0 ] && break
  sleep 10
done
```
**Verification:** ยิง endpoint ที่ "ก่อน deploy ต้อง 404" ซ้ำหลายครั้ง — ระหว่าง rollout จะได้ 404 สลับ 401 พอได้ค่าติดกันหมดจึงสรุปได้; env ใหม่ครบ 3/3, `/health` 200, bot ต่อ gateway สำเร็จ

## Deploy scripts must fail fast and prove the image exists
<!-- origin: L4733 sha:6d36b81fac00 -->
**Trigger:** แก้ `pull_all.sh` หรือเพิ่ม service แล้ว build/deploy ล้มแต่สคริปต์ยังรายงานสำเร็จ
**Rule:** สคริปต์ deploy ต้องมี `set -euo pipefail` — ไม่มีข้อยกเว้น; ถ้า build ล้มแล้วยัง `docker stack deploy` ต่อ service spec จะชี้ image ที่ไม่มีอยู่ ขณะที่ task เก่ายังรัน (ดูปกติ) และ service ใหม่ขึ้น `No such image` วนไม่หยุด. ก่อน deploy ต้อง `docker image inspect` ให้ครบทุก image. หลัง deploy ต้องรอ **ทั้ง** `UpdateStatus.State ∈ {completed, none}` **และ** task นิ่ง `x/x` (เห็นพร้อมกัน 2 ครั้งติดกัน) — `x/x` เดี่ยว ๆ หลอกได้. ระวัง `FailureAction: pause`: task ใหม่ขึ้นไม่ได้, `UpdateStatus=paused`, แต่ task เก่ายัง `3/3` + ตอบ 200 ⇒ สคริปต์ต้อง fail-fast ไม่รอจนหมดเวลา. เครื่องที่ container resolve DNS ไม่ได้ให้ build ด้วย `--network=host`
**Correct pattern:**
```bash
set -euo pipefail
BUILD_NETWORK="--network=${DOCKER_BUILD_NETWORK:-host}"
docker build $BUILD_NETWORK --build-arg GIT_SHA=$IMAGE_TAG -t ... ./backend
docker image inspect classroom-${ENV_NAME}-backend:${IMAGE_TAG} >/dev/null
# หลัง deploy
docker service inspect <svc> --format \
  '{{if .UpdateStatus}}{{.UpdateStatus.State}}{{else}}none{{end}}'   # completed = จบจริง
```
ระหว่าง deploy ให้ยิง `/api/version` ตรง `curl -H "Host: <api domain>" http://127.0.0.1/api/version` (ผ่าน Cloudflare จะได้ cache เก่า) แล้วยืนยันผ่านโดเมนจริงด้วย `?t=$(date +%s)`
**Verification:** `docker service ps <svc>` (failed → running), `docker stack services` นิ่ง `x/x`, `/health` ok, log backend มี `✅ apply migration ...` และ `Application startup complete.` ก่อนประกาศเสร็จ

## Multi-root history: ancestry answers order only after the monorepo
<!-- origin: L3643 sha:9919693cca6b -->
**Trigger:** backfill tag/CHANGELOG ย้อนยุคก่อน monorepo หรือตรวจว่า commit A มาก่อน B
**Rule:** `git merge-base --is-ancestor` ตอบ "A เป็นบรรพบุรุษของ B ใน DAG นี้ไหม" ไม่ใช่ "A เกิดก่อน B ตามปฏิทิน" — ประวัติช่วงต้นมีหลาย root ที่ import ด้วย `git subtree` ⇒ commit ของ component ต่าง root ไม่เคยเป็นบรรพบุรุษของกัน. จำกัดด่าน linearity ไว้เฉพาะคู่หลังจุดที่ประวัติรวมเป็นเส้นเดียว. เลข PR ไม่ unique ข้าม repo (ทั้ง repo ย่อยและ monorepo เริ่มนับที่ 1) ⇒ ต้องใส่ prefix ของ component ทุกครั้ง (`bot PR #<n>`, `backend PR #<n>`) และ regex coverage นับเฉพาะ `/^PR #(\d+)/`. tag ย้อนหลังที่ชี้ commit ของ component เดียวต้องบอกว่าเป็น snapshot บางส่วน
**Correct pattern:** ตรวจทุก cut ด้วย `git cat-file -e <cut>^{commit}` + `merge-base --is-ancestor <cut> HEAD`; ตรวจ linearity เฉพาะ major ≥ 1 (ดู `scripts/version-manifest.mjs`); เมื่อเลข PR ขัดกันให้ยืนยันกับ GitHub (`gh pr view <n> --json title,mergedAt,body`) ไม่เชื่อไฟล์ dump
**Verification:** `node scripts/version-manifest.mjs` → วันที่เรียงขึ้น, cut reachable, จำนวนคู่ linear ตรง, PR coverage นับครบครั้งเดียว; CHANGELOG มี section ครบทุก version

## GIT_SHA build arg belongs after COPY
<!-- origin: L3655 sha:450164b77136 -->
**Trigger:** เพิ่ม provenance ให้ image หรือแก้ Dockerfile ของ backend
**Rule:** `ARG`/`ENV` ที่ประกาศก่อนคำสั่งใดเป็นส่วนหนึ่งของ cache key ของคำสั่งนั้น — commit hash เปลี่ยนทุก commit ⇒ วาง `ARG GIT_SHA` ไว้ต้นไฟล์จะ invalidate `COPY` + `pip install` ทุกครั้ง. ต้องวาง **หลัง** `COPY . .`. endpoint บอกเวอร์ชันต้อง `Cache-Control: no-store` ไม่งั้น Cloudflare/Traefik ตอบ sha เก่าข้าม deploy. ค่า default ต้องเป็นค่าที่ระบบยังรันได้ (`unknown`) ไม่ใช่ `""`
**Correct pattern:**
```dockerfile
COPY --chown=appuser:appuser . .

# provenance — หลัง COPY เพื่อไม่ให้ cache พังทุก commit
ARG GIT_SHA=unknown
ENV GIT_SHA=$GIT_SHA
```
`backend/core/config.py` อ่าน `os.getenv("GIT_SHA", "unknown")`; `backend/routers/version_router.py` ตอบ `{version, git_sha, service}` พร้อม `no-store`
**Verification:** build สองรอบโดยไม่เปลี่ยนโค้ด → layer ใต้ `ARG` ยัง `CACHED`; `curl /api/version` ได้ sha ตรง; `pytest backend/tests/test_version.py` assert ทั้งค่าและ header

## Backfill releases need `--verify-tag` and `--latest=false`
<!-- origin: L3673 sha:ec76495dac68 -->
**Trigger:** สร้าง GitHub Release ย้อนหลังจาก tag ที่มีอยู่แล้ว หรือรันสคริปต์ backfill ซ้ำ
**Rule:** `gh release create` สร้าง tag ใหม่ที่ HEAD ถ้าไม่พบ tag ⇒ release อาจผูก commit ผิดโดยไม่มี error. ต้อง `--verify-tag` ให้ล้มแทน. GitHub ตัดสิน "Latest" จากวันที่สร้าง release ไม่ใช่วันที่ tag ⇒ release ย้อนหลังต้อง `--latest=false` ทั้งหมด แล้วให้ `--latest` เฉพาะตัวล่าสุดจริง. v0.x ใส่ `--prerelease`. `createdAt` เป็นค่าฝั่งเซิร์ฟเวอร์ แก้ย้อนหลังไม่ได้และไม่ควรแก้ — เขียนวันที่เดิมในหัวข้อ/body แทน. สคริปต์ต้อง idempotent
**Correct pattern:**
```bash
gh release create "$tag" \
  --verify-tag \
  --title "v$version — $theme" \
  --notes-file "$notes" \
  --latest=false \
  ${is_zero_major:+--prerelease}
```
เช็ค `git rev-parse -q --verify "refs/tags/$tag"` และ `gh release view "$tag"` ก่อนสร้าง
**Verification:** รันซ้ำสองครั้งจำนวน tag เท่าเดิม; `gh release view <tag> --json tagName,isPrerelease` ชี้ commit ถูก; `gh release list --limit 200 --json tagName,isLatest` มี `isLatest` = 1 ตัว (`gh release view --json isLatest` ไม่มี field นี้)

## Version lives in five places; use `release.sh` and the CI gate
<!-- origin: L3694 sha:929dd86a5d88 -->
**Trigger:** bump version, ออก release, หรือแก้ `VERSION`
**Rule:** `VERSION` ที่ root เป็นแหล่งเดียว — ห้ามแก้มือทั้ง 5 จุด (`VERSION`, `backend/core/config.py`, `frontend/package.json`, `frontend/package-lock.json` สองที่: `version` และ `packages[""].version`) ให้ใช้ `release.sh` sync. ต้องมี `## [<version>]` ใน `CHANGELOG.md` ก่อน tag — tag ที่ release notes ว่างแก้ไม่ได้โดยไม่ลบ tag. `release.sh` ตรวจ SemVer/อยู่บน `main`/tree สะอาด/`HEAD == origin/main`/มี CHANGELOG section/tag ยังไม่มี. รายละเอียดและนโยบายเต็มดู `docs/versioning.md`
**Correct pattern:** `echo <version> > VERSION` แล้ว `./release.sh --dry-run` เพื่อ sync + ตรวจโดยไม่เขียนไฟล์/ไม่ push; ตัวจริงคือ `./release.sh`. CI `.github/workflows/ci-version.yml` เทียบทั้ง 5 จุด + CHANGELOG + `version-manifest.mjs`
**Verification:** dry-run sync ครบ 4 ไฟล์โดยไม่ commit/tag; แก้ `VERSION` โดยไม่มี CHANGELOG section ต้องล้มทันที; PR ต้องเขียว `ci-version.yml`

## Compose gates must count named services, not "at least one"
<!-- origin: L3881 sha:41f6e6a2de6e -->
**Trigger:** เพิ่ม service ที่ใช้ `image:` ใน `docker-compose.app.yml` หรือแก้ gate `ci-compose`
**Rule:** ตัวเลข "สัญญา" ต้องเป็นค่าคงที่ที่มีชื่อ + comment ว่าประกอบด้วย service อะไร และ **เพิ่ม service = แก้ค่านั้นใน PR เดียวกัน**. ห้ามเช็ค "มีอย่างน้อยหนึ่งใน N" ด้วย regex alternation — service ที่สอง/สามจะหายเงียบ ๆ. service ที่ใช้ image ร่วม (worker/cron) ต้องตรวจด้วยจำนวนครั้งที่เจอ ไม่ใช่ `grep -q`
**Correct pattern:**
```python
EXPECTED_IMAGE_LINES = 4  # backend · frontend · bot_discord · push_worker
if len(img_lines) != EXPECTED_IMAGE_LINES:
    sys.exit(1)
```
```bash
for svc in backend frontend bot; do
  grep -qE "image: classroom-ci-${svc}:ci00000" /tmp/rendered.yml || { echo "❌ ${svc} ไม่ติด tag"; exit 1; }
done
[ "$(grep -cE 'image: classroom-ci-backend:ci00000' /tmp/rendered.yml)" -lt 2 ] && exit 1
```
**Verification:** ทดสอบกับไฟล์ที่จงใจพัง (ลบกับดัก, ใส่ขีดในข้อความ error, เพิ่ม service ที่ยังไม่มีกับดัก) แล้วดู `gh pr checks` — ต้องล้มครบและผ่านเมื่อต้นฉบับถูก

## Rate limiting must fail open; `/health` must not kill the service
<!-- origin: L4455 sha:376d1008ebe7 -->
**Trigger:** เพิ่ม rate limit ให้ endpoint สาธารณะ หรือให้ `/health` รายงาน Redis/worker
**Rule:** ชั้นลดโหลดต้อง **fail-open** (Redis ล่ม = ปล่อยผ่าน + เตือนครั้งเดียวต่อ scope) — fail-closed ทำให้ Redis ล่มครั้งเดียว = ไม่มีใครล็อกอินได้. ตัวนับใน Redis ต้องมี TTL ทุกเส้นทาง: `INCR` เดี่ยว ๆ ที่สร้าง key หลังตัวก่อนหน้าหมดอายุพอดีจะไม่มี TTL ⇒ ผู้ใช้ถูกบล็อกถาวร. `/health` เป็น 503 เฉพาะเมื่อ "ให้บริการไม่ได้จริง" (DB) — Redis/worker ที่ตายเป็นแค่ข้อมูลประกอบ ยัง 200 ไม่งั้น Swarm ฆ่า backend ที่ดีทิ้งเป็นวงจร. route ที่ path เดียวกันมี GET+POST ต้องเช็ค `method in route.methods`. `RATE_LIMIT_ENABLED=false` เป็นทางปิดฉุกเฉิน ไม่ต้องแก้โค้ด
**Correct pattern:**
```python
try:
    allowed, _remaining, retry_after = await consume(redis, ...)
except Exception:
    if scope not in _warned_scopes:
        _warned_scopes.add(scope); logger.warning("Redis ล่ม — ข้าม rate limit", exc_info=True)
    return  # ผ่าน

created = await redis.set(key, 1, ex=window, nx=True)
count = 1 if created else int(await redis.incr(key))
ttl = int(await redis.ttl(key))
if ttl < 0:
    await redis.expire(key, window); ttl = window
if count > limit:
    raise HTTPException(429, headers={"Retry-After": str(max(1, ttl))})
```
`rate_limit_per_user(...)` ต้องประกาศ **หลัง** `get_current_user`; FakeRedis ใน `tests/_fake_redis.py` รองรับเฉพาะคำสั่งที่ใช้จริง
**Verification:** `pytest backend/tests/test_rate_limit.py` — เพดาน/remaining/ไม่ปนบัคเก็ต/TTL หายแล้วตั้งคืน, 429 + `Retry-After` ≥ 1, นับตาม `user_id`, ปิดด้วย setting, Redis ล่ม = ผ่าน, route จริงมี dependency ครบ (กรองตาม method), `/health` ยัง 200 เมื่อ Redis ล่ม

## A new service that reads a new table must wait for schema; rollback carries it to an old image
<!-- origin: L4600 sha:2d96be79e36e -->
**Trigger:** เพิ่ม service ที่อ่านตารางจาก migration ใหม่ หรือ rollback ไป tag ก่อน service นั้นเกิด
**Rule:** `docker stack deploy` สร้าง task ทุก service พร้อมกัน ⇒ worker อาจเริ่มก่อน backend apply migration เสร็จ (`UndefinedTableError`). service ที่พึ่งสคีมาของอีกตัวต้อง **รอ/retry เอง** อย่าพึ่ง restart backoff (log เต็ม traceback, health แดงก่อนฟื้น). rollback = สลับ *image* ไม่ได้สลับ *compose*: `rollback.sh <tag>` deploy compose ของ HEAD ด้วย image เก่า ⇒ service ที่เกิดหลัง tag ปลายทางจะรัน image ที่ไม่มีโมดูลนั้น (`ModuleNotFoundError` วนไม่หยุด) ต้อง `docker service rm` service นั้นก่อน. migration ต้อง additive จริงจึงถอย image โดยไม่ถอย DB ได้
**Correct pattern:**
```python
while not await pool.fetchval("SELECT to_regclass('public.push_outbox') IS NOT NULL"):
    logger.warning("push_outbox ยังไม่มี — รอ migration ของ backend")
    await asyncio.sleep(2)
```
```bash
docker service rm production_app_push_worker
./rollback.sh <tag-ก่อน-service-ใหม่> --yes
docker service ls | grep push_worker   # ต้องไม่มีตกค้าง
```
**Verification:** `docker service ps <svc>` เห็น failed → running; `docker service logs --since 10m <svc>` ไม่มี traceback ใหม่; `/health` → `push_worker.last_beat_seconds_ago` ≤ 5; ซ้อม rollback บน staging ก่อน
