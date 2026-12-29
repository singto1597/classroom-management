"""
เทสต์เชิงระบบ — ทุก route ต้องมี auth dependency

**ที่มา:** การตรวจระบบเมื่อ 2026-09-23 พบว่า `GET /api/classroom/{target_id}/summary`
เป็น route เดียวจาก 106 ตัวที่ไม่มี auth dependency ใด ๆ เลย และหลุดขึ้น production จริง
ทั้งที่ชุดเทสต์ 1,065 ตัวเขียวทั้งหมด — เพราะเทสต์ที่มีอยู่ตรวจ *business logic*
(เรียก service ตรง ๆ) ไม่ได้ตรวจ *route wiring* เลยสักตัว

ไฟล์นี้ปิดช่องนั้นแบบเป็นระบบ: ไล่ทุก route จาก `app.routes` แล้วยืนยันว่าทุกตัว
มี auth dependency อย่างน้อยหนึ่งตัว ยกเว้นรายชื่อที่อนุญาตซึ่งระบุเหตุผลไว้ชัด

**ทำไมตรวจแบบ static ไม่ใช่ยิง HTTP:**
การยิง HTTP จริงจะปนกันเรื่องอื่น — route ที่มี `resolve_target_to_room_id` อาจตอบ 404
ก่อนถึง auth (ซึ่งก็เป็นบั๊กอีกแบบ ดู `test_daily_summary_auth.py`), route ที่มี body
อาจตอบ 422 การตรวจ dependency graph ตรง ๆ จึงชี้เป้าได้แม่นกว่าว่า "route นี้ไม่มีด่าน"
ส่วนการยิง HTTP จริงมีเทสต์แยกต่อ endpoint อยู่แล้ว

**เมื่อเทสต์นี้ล้ม:** อย่าเพิ่งไปเพิ่มชื่อ route ลง `PUBLIC_ROUTES`
ให้ถามก่อนว่า route นั้นควรเป็น public จริงไหม — ปกติคำตอบคือไม่
"""
from fastapi.routing import APIRoute

from core.dependencies import get_current_user, get_current_user_or_bot, verify_api_key

# หมายเหตุ: ไฟล์นี้เป็นเทสต์ sync ล้วน (ตรวจ dependency graph ไม่ต้องแตะ DB/HTTP)
# จึงไม่ต้องมี `pytestmark = pytest.mark.asyncio`


# === dependency ที่นับว่าเป็น "ด่าน auth" ===
AUTH_DEPENDENCIES = {
    get_current_user,        # เว็บ (JWT) + บอท (X-API-Key + X-Discord-Id)
    get_current_user_or_bot, # บอท system identity (ไม่มีแถวใน users)
    verify_api_key,          # system RPC — บอทเท่านั้น
}


# === route ที่ตั้งใจให้เข้าได้โดยไม่ต้อง auth (allowlist) ===
# ⚠️ ทุกบรรทัดต้องมีเหตุผลกำกับ — "ลืมใส่" ไม่ใช่เหตุผล
PUBLIC_ROUTES: dict[tuple[str, str], str] = {
    ("POST", "/api/auth/discord/login"):
        "OAuth callback ของ Discord — ผู้ใช้ยังไม่มีบัญชีในระบบ ณ จุดนี้ จึงยังไม่มีอะไรให้ auth",
    ("POST", "/api/auth/google/login"):
        "OAuth callback ของ Google — เหตุผลเดียวกับ discord/login",
    ("GET", "/health"):
        "health check ของ Traefik/load balancer — ต้องไม่ต้องมี credential",
    ("GET", "/api/version"):
        "provenance ของระบบ (version + git sha) — ไม่มีข้อมูลผู้ใช้; ต้องเช็กได้จาก"
        "นอกแอปโดยไม่ต้องมี credential ทั้งตอนตรวจ deploy และตอนไล่ incident",
    ("GET", "/api/finance-files/{attachment_id}"):
        "ไฟล์หลักฐานการเงิน — auth คือ HMAC signature ใน URL (ผูก attachment+viewer+exp)"
        " เพราะ <img src>/แท็บ PDF ใหม่ส่ง Authorization header ไม่ได้; "
        "`resolve_attachment_for_serving` ตรวจลายเซ็นและสิทธิ์ viewer ซ้ำทุก GET",
}


def _collect_dep_calls(dependant) -> set:
    """ไล่ dependency graph ลงไปทั้งต้น แล้วเก็บ callable ทุกตัวที่เจอ"""
    calls = set()
    for sub in dependant.dependencies:
        if sub.call is not None:
            calls.add(sub.call)
        calls |= _collect_dep_calls(sub)
    return calls


def _iter_api_routes():
    """คืน (method, path, route) ของทุก APIRoute ในแอป — ข้าม static mount/docs"""
    from main import app

    for route in app.routes:
        if not isinstance(route, APIRoute):
            continue
        for method in sorted(route.methods - {"HEAD", "OPTIONS"}):
            yield method, route.path, route


def test_every_route_declares_auth_dependency():
    """ทุก route ต้องมี auth dependency อย่างน้อยหนึ่งตัว ยกเว้นที่อยู่ใน allowlist"""
    offenders = []

    for method, path, route in _iter_api_routes():
        if (method, path) in PUBLIC_ROUTES:
            continue
        if _collect_dep_calls(route.dependant) & AUTH_DEPENDENCIES:
            continue
        offenders.append(f"  {method:6} {path}")

    assert not offenders, (
        f"พบ {len(offenders)} route ที่ไม่มี auth dependency ใด ๆ:\n"
        + "\n".join(offenders)
        + "\n\nถ้า route เหล่านี้ควรเป็น public จริง ให้เพิ่มลง PUBLIC_ROUTES พร้อมเหตุผล\n"
        "ถ้าเป็น system RPC ของบอท ให้ใช้ Depends(verify_api_key)\n"
        "ถ้าเป็นของเว็บ ให้ใช้ Depends(get_current_user)\n"
        "⚠️ อย่าใช้ require_member กับ system RPC — ดู .agents/skills/backend/references/rbac-and-audit.md"
    )


def test_public_allowlist_has_no_stale_entries():
    """ทุก entry ใน allowlist ต้องมี route จริงรองรับ — กัน allowlist ที่ค้างจนกลายเป็นรู"""
    live = {(m, p) for m, p, _ in _iter_api_routes()}
    stale = sorted(set(PUBLIC_ROUTES) - live)

    assert not stale, (
        "allowlist มี entry ที่ไม่มี route รองรับแล้ว (route ถูกลบ/เปลี่ยนชื่อ):\n"
        + "\n".join(f"  {m:6} {p}" for m, p in stale)
        + "\n\nลบบรรทัดเหล่านี้ออกจาก PUBLIC_ROUTES — allowlist ที่ค้างคือรูที่ไม่มีใครเห็น"
    )


def test_auth_dependency_set_matches_reality():
    """กัน auth dependency ตัวใหม่ที่เพิ่มทีหลังแล้วเทสต์นี้ไม่รู้จัก

    ถ้าเพิ่ม dependency ด้าน auth ตัวใหม่ใน core/dependencies.py แล้วไม่อัปเดต
    AUTH_DEPENDENCIES เทสต์นี้จะเตือน — ไม่งั้น route ที่ใช้ตัวใหม่จะถูกมองว่า
    "ไม่มี auth" แล้วกลายเป็น false positive ที่คนจะไปปิดด้วยการเพิ่ม allowlist
    """
    import core.dependencies as deps
    from main import app

    known = AUTH_DEPENDENCIES | {deps.get_db_pool, deps.resolve_target_to_room_id}
    unknown = set()

    for _, _, route in _iter_api_routes():
        for call in _collect_dep_calls(route.dependant):
            if getattr(call, "__module__", "") != "core.dependencies":
                continue
            if call not in known:
                unknown.add(call.__name__)

    assert not unknown, (
        f"พบ dependency จาก core.dependencies ที่เทสต์นี้ไม่รู้จัก: {sorted(unknown)}\n"
        "ถ้าตัวใดเป็นด่าน auth ให้เพิ่มเข้า AUTH_DEPENDENCIES"
    )


def test_route_count_is_not_silently_shrinking():
    """กัน router ถูกถอดออกจาก main.py โดยไม่มีใครรู้

    ตัวเลขนี้ *ตั้งใจ* ให้ต้องอัปเดตมือเมื่อเพิ่ม/ลบ route — เป็นสัญญาณเตือน
    ไม่ใช่ภาระ ถ้าเทสต์ล้มเพราะเพิ่งเพิ่ม route จริง ให้ปรับตัวเลขแล้ว commit มาด้วยกัน
    """
    # 127 → 128 (2026-09-27): เพิ่ม `POST /api/auth/refresh` (ต่ออายุ session)
    #   route ใหม่มี `Depends(get_current_user)` ⇒ ผ่าน `test_every_route_declares_auth_dependency`
    #   ไม่ต้องเพิ่มลง PUBLIC_ROUTES (และไม่ควร — ต้องล็อกอินอยู่เท่านั้นจึงต่ออายุได้)
    # 128 → 129 (2026-10-31): เพิ่ม `GET /api/version` (provenance — version + git sha)
    #   route นี้ **ตั้งใจให้ public** ⇒ อยู่ใน PUBLIC_ROUTES พร้อมเหตุผล
    #   (ใช้ตรวจ deploy และไล่ incident ได้โดยไม่ต้องมี credential)
    # 129 → 136 (2026-11-01): แพลตฟอร์มแจ้งเตือน (P2.2) — 7 route ใต้ `/api/classroom`
    #   list · unread-count · read-all · read หนึ่งใบ · preferences GET/PUT · stream (SSE)
    #   ทุกตัวมี `Depends(get_current_user)` และตรวจสมาชิกห้องใน service ชั้นล่าง
    #   ⇒ ไม่ต้องเพิ่มลง PUBLIC_ROUTES
    # 136 → 139 (2026-11-01): Web Push (P2.3) — `push/config` · `push/subscribe` · `push/unsubscribe`
    #   ทั้งสามมี `Depends(get_current_user)` และ subscribe/unsubscribe ผูกกับเจ้าของอุปกรณ์
    # 139 → 147 (2026-11-01): quiet hours GET/PUT + ประกาศ 6 route (P2.4)
    #   อ่านประกาศ = สมาชิกห้อง; สร้าง/แก้/เก็บถาวร = MANAGE_CLASSROOM_SETTINGS (ตรวจใน service)
    # 147 → 148 (2026-11-01): `GET /{target_id}/home/summary` (P3.1)
    #   มี `Depends(get_current_user)` + `require_member` ใน service (คนนอกห้องได้ 403)
    # 148 → 150 (2026-11-01): ช่อง Discord ของบอท (P7)
    #   `POST /{target_id}/channels/auto` มี `Depends(verify_api_key)` (system RPC ของบอท)
    #   `PUT /{target_id}/channel/mute` มี `Depends(get_current_user)` +
    #   `require_permission(MANAGE_CLASSROOM_SETTINGS)` ใน service
    # 150 → 152 (2026-11-01): "ของฉัน" (P3.3) — `GET /{target_id}/me/activity` +
    #   `GET /{target_id}/me/stats` ทั้งคู่มี `Depends(get_current_user)` และ
    #   `require_member` ใน service (คนนอกห้องได้ 403 ไม่ใช่ลิสต์ว่าง)
    # 152 → 156 (2026-11-01): บุ๊กมาร์ก "บันทึกไว้" (P3.4) — `bookmarks` list/create/
    #   delete/state ทั้งสี่มี `Depends(get_current_user)` และตรวจสมาชิกห้องใน service
    #   (ลบของคนอื่นได้ 404 ไม่ใช่ 204 — ไม่บอกว่ามีอยู่)
    # 156 → 158 (2026-11-01): เช็คอินด้วย QR (P4.2) — `GET/POST …/checkin/qr`
    #   ทั้งคู่มี `Depends(get_current_user)`; ออกบัตรต้องมี MANAGE_ACTIVITIES
    #   และการสแกนก็เรียก `require_permission(MANAGE_ACTIVITIES)` ใน service
    # 158 → 161 (2026-11-01): ลิงก์แชร์กิจกรรม (P4.3) — POST/DELETE …/activities/{id}/share
    #   (มี `Depends(get_current_user)` + MANAGE_ACTIVITIES ใน service) และ
    #   `GET /api/shared/activity/{token}` ที่ **ตั้งใจให้ public** ⇒ อยู่ใน PUBLIC_ROUTES
    # 161 → 169 (2026-11-01): ปีการศึกษา/เทอม (P5) — 8 route ใต้ `/api/classroom`
    #   `academic/periods` (อ่าน, สมาชิก) · years CREATE/PATCH/DELETE ·
    #   years/{id}/terms CREATE · terms PATCH/DELETE · `academic/current` PUT
    #   ทั้งแปดมี `Depends(get_current_user)`; เขียนทุกตัวเรียก
    #   `require_permission(MANAGE_CLASSROOM_SETTINGS)` ใน service (403 ไม่ออกที่ route)
    # 169 → 171 (2026-11-01): หน้าดูบันทึกกิจกรรม (P6.2) — `audit-logs` + `audit-logs/options`
    #   ทั้งคู่มี `Depends(get_current_user)` และเรียก `require_permission(VIEW_AUDIT_LOGS)`
    #   ใน service (ไม่ออกที่ route เพื่อให้ตรวจในทรานแซกชันเดียวกับการอ่าน)
    # 171 → 172 (2026-11-01): สถิติการส่ง push (P6.5) — `notifications/push/stats`
    #   มี `Depends(get_current_user)` และเรียก
    #   `require_permission(MANAGE_CLASSROOM_SETTINGS)` ใน service (403 ไม่ออกที่ route)
    # 172 → 167 (2026-11-02): ถอนฟีเจอร์ที่ผิด concept ของกิจกรรม — ลบ QR 2 route
    #   (`GET/POST …/checkin/qr`), ลิงก์แชร์ 2 route (`POST/DELETE …/share`) และ
    #   หน้าสาธารณะ `GET /api/shared/activity/{token}` (PUBLIC_ROUTES ว่างลงหนึ่งรายการ)
    # 167 → 186 (2026-11-24): ระบบค่าปรับ — 19 route ใต้ `/api/classroom` (routers/finance/fines.py)
    #   · fine-types 4 (GET/POST/PATCH/DELETE) · ออกค่าปรับ 1 · fines อ่าน/แก้/ยกเลิก 4
    #   · คำขอยกเว้น 5 (POST ขอ · GET · approve/reject/cancel) · คำขอคืนเงิน 5 (ชุดเดียวกัน)
    #   ทุกตัวมี `Depends(get_current_user)`; การเขียนตรวจ `MANAGE_FINANCE` ใน service
    # 186 → 188 (2026-11-24): รายงาน Phase 5 — `finance/fines/summary` + `finance/receivables/aging`
    #   ทั้งคู่มี `Depends(get_current_user)` และ `require_member` ใน service
    #   ⚠️ `fines/summary` **ต้องประกาศก่อน** `fines/{fine_id}` (มีเทสต์กันไว้แล้ว)
    # 188 → 189 (2026-11-24): P6.5 — `POST /finance/custom-charges` (เรียกเก็บเองรายคน)
    #   มี `Depends(get_current_user)` และ `require_permission(MANAGE_FINANCE)` ใน service
    # 189 → 250 (2026-11-25): การเงิน v2 (P1.1–P6.5) — 61 route ใต้ `/api/classroom`
    #   · people 7 · บัญชีรายบุคคล 3 · payment events 4 + bulk 1 + allocation preview 1
    #   · payment channels 6 (รวม `qr.svg`) · custody 5 · expense vouchers 5
    #   · income batches 5 · documents 5 (registry/by-no/detail/pdf/print-bundle)
    #   · acknowledgements 4 · monthly reports 6 · bill adjustments 5
    #   · voids 1 · credit rounds 1 · dashboard 1 · payment history 1
    #   ทุกตัวมี `Depends(get_current_user)` (path ที่บอทเรียกใช้ get_current_user_or_bot)
    #   และการเขียนตรวจสิทธิ์ (MANAGE_FINANCE) ใน service ⇒ ไม่มีรายการใหม่ใน PUBLIC_ROUTES
    # 250 → 254 (2026-11-26): ไฟล์หลักฐานการเงิน — attachments 3 route
    #   (POST/GET/DELETE ใต้ `/api/classroom/{id}/finance/attachments`) +
    #   `GET /api/finance-files/{attachment_id}` (signed URL — อยู่ใน PUBLIC_ROUTES พร้อมเหตุผล)
    # 254 → 255 (2026-12-27): SyncRoom v2 Phase 4B — `GET /api/classroom/{target_id}/schedules`
    #   มี `Depends(get_current_user)` และ `require_member` ใน service
    # 255 → 257 (2026-12-29): SyncRoom v3 Phase 03 — งานส่วนตัวแยกตามผู้ใช้และเปิดงานกลับเป็น pending
    #   · `PUT /api/classroom/{target_id}/tasks/{task_id}/my-status` (`Depends(get_current_user)`, `require_member`)
    #   · `PATCH /api/classroom/{target_id}/tasks/{task_id}/pending` (`Depends(get_current_user)`, `MANAGE_CLASSROOM_TASKS`)
    expected = 257

    actual = len(list(_iter_api_routes()))
    assert actual == expected, (
        f"จำนวน route เปลี่ยนจาก {expected} เป็น {actual}\n"
        "ถ้าเพิ่ม/ลบ route จริง ให้ปรับ `expected` ในไฟล์นี้ในคอมมิตเดียวกัน\n"
        "ถ้าไม่ได้ตั้งใจ ให้ตรวจว่า router ถูกถอดออกจาก main.py หรือเปล่า"
    )
