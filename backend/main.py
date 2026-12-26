from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import asyncpg
import redis.asyncio as aioredis
import logging

from core.config import settings
from core.exceptions import ConflictError, PeriodLockedError
from core.heartbeat import read_heartbeat_age
from core.init_db import init_db
from core.migrations import apply_migrations
from core.request_context import (
    build_request_audit_context,
    reset_request_audit_context,
    set_request_audit_context,
)

from routers import classroom_sync_router
from routers import student_router
from routers import finance_router
from routers import finance_file_router
from routers import auth_router
from routers import room_router
from routers import action_router
from routers import activity_router
from routers import version_router
from routers import notification_router
from routers import announcement_router
from routers import home_router
from routers import academic_router
from routers import audit_router
from routers import bookmark_router
from services.notification_stream import notification_stream

logging.basicConfig(
    level=logging.INFO, 
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("API_MAIN")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    ส่วนก่อน yield = ทำตอนเปิด
    ส่วนหลัง yield = ทำตอนปิด
    """
    logger.info("🚀 Starting Central API...")
    
    # 🚦 [P6.3] Redis client ใช้ร่วมกันทั้งการจำกัดความเร็วและ heartbeat ของ worker
    #    `from_url` **ไม่ต่อจริง** จนกว่าจะสั่งคำสั่งแรก ⇒ สร้างตอนบูตได้เสมอ
    #    timeout สั้นโดยเจตนา: ถ้า Redis ล่ม คำขอล็อกอินไม่ควรรอ connection นาน
    #    (rate limit fail-open ⇒ เสียแค่ 1 วินาที ไม่ใช่ค้างทั้งคำขอ)
    app.state.redis = aioredis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        socket_connect_timeout=1,
        socket_timeout=1,
    )

    try:
        app.state.db_pool = await asyncpg.create_pool(
            settings.DATABASE_URL,
            min_size=1,
            max_size=10
        )
        logger.info("✅ Database Connection Pool Created Successfully!")
        
        # 🚀 เรียกใช้ Schema Setup จาก core.init_db (สร้างสคีมาเต็มของ DB ใหม่)
        await init_db(app.state.db_pool)

        # 🧱 ต่อด้วย migration ที่เพิ่มเข้ามาหลังจากนั้น — คนละหน้าที่กับ init_db:
        #    init_db = "DB ใหม่ต้องได้ทุกตาราง", migrations = "DB เดิมต้องได้ของใหม่"
        #    (ไฟล์ที่เคย apply แล้วถูกแก้ = MigrationDriftError ⇒ บูตไม่ขึ้นโดยเจตนา)
        applied = await apply_migrations(app.state.db_pool)
        logger.info("✅ Migrations checked — applied %d new file(s)", applied)

        # 📣 fan-out แจ้งเตือนสด (SSE) — ถ้าเริ่มไม่ได้ก็ไม่ทำให้บูตพัง:
        #    client ยัง polling ทุก 30 วิเป็น fallback และในแอปยังเห็นแจ้งเตือนครบ
        try:
            await notification_stream.start(settings.DATABASE_URL)
        except Exception:
            logger.warning("เริ่ม notification stream ไม่สำเร็จ — ใช้ polling แทน", exc_info=True)

    except Exception as e:
        logger.error(f"❌ Failed to connect to Database: {e}")
        raise e

    yield

    await notification_stream.stop()
    logger.info("🛑 Shutting down... Closing Database Pool.")
    await app.state.db_pool.close()
    logger.info("✅ Database Pool Closed.")

    # Redis ไม่ได้ถือ connection ค้างไว้ (ต่อเมื่อมีคำสั่ง) แต่ปิดให้เรียบร้อยเสมอ
    # — ถ้าไม่ปิด การ reload/dev จะทิ้ง socket ค้างไว้จนกว่าจะ GC
    try:
        await app.state.redis.aclose()
    except Exception:
        logger.warning("ปิด Redis client ไม่สำเร็จ", exc_info=True)


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="ระบบศูนย์กลางเชื่อมต่อ Database สำหรับ Discord Bot และ Web PHP",
    lifespan=lifespan
)


@app.exception_handler(PeriodLockedError)
async def _period_locked_handler(_request: Request, exc: PeriodLockedError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(ConflictError)
async def _conflict_error_handler(_request: Request, exc: ConflictError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        # 🧪 `vite preview` (พอร์ต 4173) — ใช้โดย E2E (`npm run build && npm run test:e2e`)
        #    ถ้าไม่ใส่ตรงนี้ เบราว์เซอร์จะถูก CORS บล็อกทุกคำขอ แล้วเทสต์ล้มด้วยสาเหตุที่อ่านไม่ออก
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "https://classtestts.singto1597.xyz",
        "https://classts.singto1597.xyz",
        "https://class.singto1597.xyz"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🧾 [P6.1] ตั้งบริบท audit (IP จริง / User-Agent / endpoint) ให้ทุกคำขอ
#    `AuditLogger.log()` อ่านค่าจาก contextvar นี้เอง ⇒ service ทั้ง 40+ ไฟล์
#    ไม่ต้องแก้แม้แต่บรรทัดเดียว (ค่าที่ service ส่งมาเองยังชนะเสมอ)
#    ⚠️ ต้องมาก่อน `include_router` ไม่ใช่เพื่อลำดับการทำงาน (Starlette สร้างสแตก
#       ตอน request แรก) แต่เพื่อให้อ่านไฟล์นี้แล้วเห็นลำดับเหตุผลได้ทันที
#    ⚠️ `TRUSTED_PROXY_HOPS=0` = ละเลย header ทั้งหมด ⇒ IP ที่ได้คือของ peer (Traefik)
#       ดูคำเตือนเต็มใน core/request_context.py
@app.middleware("http")
async def bind_request_audit_context(request: Request, call_next):
    ctx = build_request_audit_context(
        peer_ip=request.client.host if request.client else None,
        headers=request.headers,
        method=request.method,
        path=request.url.path,
        trusted_hops=settings.TRUSTED_PROXY_HOPS,
    )
    token = set_request_audit_context(ctx)
    try:
        return await call_next(request)
    finally:
        # 🔑 ต้อง reset เสมอ — contextvar ผูกกับ request scope แต่ถ้าไม่ reset
        # ในกรณีที่มีการ reuse context (TestClient/ASGI server บางตัว) ค่าจะค้าง
        # ข้ามคำขอ ⇒ audit บันทึก IP ของคนก่อนหน้าให้คนถัดไป
        reset_request_audit_context(token)


app.include_router(auth_router.router)
app.include_router(room_router.router, prefix="/api/classroom", tags=["Rooms"])
app.include_router(classroom_sync_router.router, prefix="/api/classroom", tags=["Classroom"])
app.include_router(student_router.router, prefix="/api/classroom", tags=["Students"])
app.include_router(finance_router.router, prefix="/api/classroom", tags=["Finance"])
# 📎 ไฟล์หลักฐานการเงิน: signed URL — **ไม่มี auth header** โดยเจตนา (ดู routers/finance_file_router.py)
app.include_router(finance_file_router.router, prefix="/api")
app.include_router(action_router.router, prefix="/api/classroom", tags=["Actions"])
app.include_router(activity_router.router, prefix="/api/classroom", tags=["Activities"])
app.include_router(notification_router.router, prefix="/api/classroom", tags=["Notifications"])
app.include_router(announcement_router.router, prefix="/api/classroom", tags=["Announcements"])
app.include_router(home_router.router, prefix="/api/classroom", tags=["Home"])
app.include_router(bookmark_router.router, prefix="/api/classroom", tags=["Bookmarks"])
app.include_router(academic_router.router, prefix="/api/classroom", tags=["Academic"])
# 🔍 P6.2 — หน้าดูบันทึกกิจกรรม (สิทธิ์ VIEW_AUDIT_LOGS)
app.include_router(audit_router.router, prefix="/api/classroom", tags=["Audit"])
app.include_router(version_router.router, prefix="/api", tags=["Version"])


@app.get("/health", tags=["Health"])
async def health_check():
    """รายงานสถานะจริงของ service — **ต้องคืน 503 เมื่อ DB ต่อไม่ได้**

    🚨 เดิมสาขา `except` คืน `{"status": "error"}` แต่ **HTTP status ยังเป็น 200**
    ⇒ `curl -f` ใน healthcheck ของ Swarm (ดู `docker-compose.app.yml`) **ผ่านตลอด**
    ⇒ task ที่ต่อ DB ไม่ได้ถูกนับว่า healthy ⇒ ระหว่าง rolling update Swarm
    อาจสลับ request ไปหาตัวที่ให้บริการไม่ได้จริง (บั๊กชนิดเดียวกับที่ frontend
    เจอตอนไม่มี healthcheck — ดู docs/domains/deploy-ops/proxy-health-and-docs.md)

    ⚠️ ผลข้างเคียงที่ตั้งใจ: task ที่ DB หลุดจะถูก Swarm ฆ่าแล้วเริ่มใหม่
    ซึ่งเป็นพฤติกรรมที่ถูกต้อง — task นั้นให้บริการไม่ได้อยู่แล้ว และการตาย
    ทำให้เห็นใน `docker service ps` แทนที่จะเงียบ ๆ คืน 200

    💓 [P6.3] เพิ่ม `redis` และ `push_worker.last_beat_seconds_ago` เป็น **ข้อมูลประกอบ**
    — ทั้งคู่ไม่มีอำนาจทำให้เป็น 503 เพราะ backend ยังให้บริการได้เต็มที่แม้ Redis ล่ม
    หรือ worker ตาย (แค่แจ้งเตือนสด/ส่ง push หยุด) ⇒ ถ้าทำ 503 ตาม Redis, Swarm
    จะฆ่า backend ที่ดีทิ้งเป็นวงจรตอน Redis มีปัญหา ซึ่งเป็นความเสียหายที่ใหญ่กว่าปัญหาเดิม
    """
    try:
        # ถ้า Pool ทำงานได้ SELECT 1 จะคืนค่า 1
        async with app.state.db_pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
    except Exception as e:
        logger.warning(f"health check ล้มเหลว: {type(e).__name__}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": "error", "database": "disconnected"},
        )

    # 💓 [P6.3] Redis + heartbeat ของ push worker — **ข้อมูลประกอบ ไม่ใช่เงื่อนไข 503**
    #    backend ให้บริการได้เต็มที่แม้ Redis/worker มีปัญหา (แจ้งเตือนสดหาย แต่ข้อมูลยังครบ)
    #    ถ้าทำ 503 ที่นี่ Swarm จะฆ่า backend ที่ดีทิ้งเป็นวงจรระหว่างที่ Redis ล่ม
    #    ⇒ สถานะที่ต้อง restart คือ DB เท่านั้น (ดู core/heartbeat.py)
    redis_status = "disabled"
    worker_age = None
    redis = getattr(app.state, "redis", None)
    if redis is not None:
        try:
            await redis.ping()
            redis_status = "connected"
            worker_age = await read_heartbeat_age(redis)
        except Exception:
            redis_status = "unavailable"

    return {
        "status": "ok",
        "database": "connected",
        "redis": redis_status,
        "push_worker": {"last_beat_seconds_ago": worker_age},
    }
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
