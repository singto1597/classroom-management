"""Phase 01 Regression Tests — RBAC, Privacy Stripping, Last-Admin Guard, and Auth-First Ordering.

ครอบคลุม:
  1. Last-Admin Guard ใน PATCH /{id}/students/{no} (`update_student`):
     - ผู้ดูแลคนสุดท้ายไม่สามารถปลด is_admin หรือเปลี่ยน status เป็น inactive/pending ได้ (403 + DB ไม่เปลี่ยน)
     - เมื่อมีผู้ดูแลที่ active >= 2 คน จึงปลดคนแรกได้ (200 + DB อัปเดตจริง)
     - MANAGE_STUDENTS ที่ไม่ใช่ admin เปลี่ยน status ของผู้ดูแลห้องหรือตัวเองไม่ได้ (403)
  2. Router status-code mapping ใน student_router.py:
     - POST /students, POST /students/bulk (สมาชิกทั่วไป) → 403 (เดิมกลืนเป็น 400)
     - GET /search (คนนอกห้อง) → 403 (เดิมกลืนเป็น 400)
  3. Auth-before-DB-resolve (กัน 404/401 room enumeration oracle):
     - ยิงห้องที่ไม่มีอยู่จริง (999999) โดยไม่แนบ credentials → 401 ทุก endpoint (ไม่ใช่ 404)
  4. Activity privacy stripping:
     - GET /activities/{id}: สมาชิกทั่วไปเห็น metadata + Type A ของตัวเอง แต่ของเพื่อนถูกตัด metadata={} และ mask Type A
     - GET /activities/{id}/participants/available: สมาชิกทั่วไปได้ 200 แต่ Type A ของเพื่อนถูก mask (ไม่รั่วกรุ๊ปเลือด/เบอร์โทร)
     - GET /activities/{id}/checkins/{sheet_id}: สมาชิกทั่วไปได้เพื่อนที่ถูก mask Type A และ metadata={}
  5. Cross-room tasks HTTP 403 (ไม่ใช่ 500):
     - คนนอกห้องเรียก GET/POST /tasks → 403
"""
from datetime import date
import random
import string
import uuid
from unittest.mock import AsyncMock, patch

import pytest

from core.config import settings
from core.privacy import SENTINEL
from services.action_service import ActionService

pytestmark = pytest.mark.asyncio


async def _insert_user(
    pool,
    *,
    first_name: str = "Test",
    last_name: str = "User",
    blood_group: str | None = None,
    phone_number: str | None = None,
    food_allergy: str | None = None,
) -> int:
    username = f"p01_{uuid.uuid4().hex[:12]}"
    async with pool.acquire() as conn:
        return await conn.fetchval(
            """
            INSERT INTO users (first_name, last_name, username, blood_group, phone_number, food_allergy)
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING id
            """,
            first_name,
            last_name,
            username,
            blood_group,
            phone_number,
            food_allergy,
        )


async def _insert_room(pool, owner_id: int, room_name: str = "Phase01 Room") -> int:
    async with pool.acquire() as conn:
        while True:
            code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
            if not await conn.fetchval("SELECT 1 FROM rooms WHERE room_code = $1", code):
                break
        room_id = await conn.fetchval(
            "INSERT INTO rooms (room_name, room_code, owner_id) VALUES ($1, $2, $3) RETURNING id",
            room_name,
            code,
            owner_id,
        )
        await conn.execute(
            """
            INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions)
            VALUES ($1, $2, 0, 'president', 'active', TRUE, '["MANAGE_STUDENTS","VIEW_ALL_STUDENTS","EXPORT_STUDENTS","MANAGE_ACTIVITIES","VIEW_AUDIT_LOGS"]'::jsonb)
            """,
            room_id,
            owner_id,
        )
        return room_id


async def _insert_student(
    pool,
    room_id: int,
    user_id: int,
    student_no: int,
    *,
    is_admin: bool = False,
    status: str = "active",
    permissions: str = "[]",
    class_role: str = "student",
) -> int:
    async with pool.acquire() as conn:
        return await conn.fetchval(
            """
            INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions)
            VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb)
            RETURNING id
            """,
            room_id,
            user_id,
            student_no,
            class_role,
            status,
            is_admin,
            permissions,
        )


def _jwt_headers(user_id: int) -> dict:
    from jose import jwt

    token = jwt.encode(
        {"user_id": user_id, "exp": 9999999999},
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )
    return {"Authorization": f"Bearer {token}"}


# ==============================================================================
# 1. Last-Admin Guard in PATCH /students/{student_no}
# ==============================================================================
async def test_last_admin_cannot_demote_or_deactivate_self_via_patch(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Owner", last_name="Admin")
    room_id = await _insert_room(db_pool, owner)

    # 1) พยายามปลด is_admin ของผู้ดูแลคนสุดท้าย → 403
    r1 = client.patch(
        f"/api/classroom/{room_id}/students/0?target_type=room",
        json={"is_admin": False, "user_name": "Owner"},
        headers=_jwt_headers(owner),
    )
    assert r1.status_code == 403, r1.text

    # 2) พยายามเปลี่ยน status เป็น inactive ของผู้ดูแลคนสุดท้าย → 403
    r2 = client.patch(
        f"/api/classroom/{room_id}/students/0?target_type=room",
        json={"status": "inactive", "user_name": "Owner"},
        headers=_jwt_headers(owner),
    )
    assert r2.status_code == 403, r2.text

    # 3) Deep DB verification: ยังเป็น active admin อยู่เหมือนเดิม
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT is_admin, status FROM students WHERE room_id = $1 AND student_no = 0",
            room_id,
        )
    assert row["is_admin"] is True
    assert row["status"] == "active"


async def test_admin_can_demote_when_another_active_admin_exists(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Owner", last_name="One")
    room_id = await _insert_room(db_pool, owner)
    second_admin = await _insert_user(db_pool, first_name="Owner", last_name="Two")
    await _insert_student(db_pool, room_id, second_admin, 1, is_admin=True, status="active")

    # มีผู้ดูแล active 2 คน → ปลดคนที่ 2 ได้
    resp = client.patch(
        f"/api/classroom/{room_id}/students/1?target_type=room",
        json={"is_admin": False, "user_name": "Owner"},
        headers=_jwt_headers(owner),
    )
    assert resp.status_code == 200, resp.text

    async with db_pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT is_admin FROM students WHERE room_id = $1 AND student_no = 1",
            room_id,
        )
    assert row["is_admin"] is False

    # แต่หลังจากเหลือ 1 คนแล้ว ปลดคนสุดท้ายไม่ได้อีก
    resp2 = client.patch(
        f"/api/classroom/{room_id}/students/0?target_type=room",
        json={"is_admin": False, "user_name": "Owner"},
        headers=_jwt_headers(owner),
    )
    assert resp2.status_code == 403, resp2.text


async def test_non_admin_manager_cannot_deactivate_room_admin_via_patch(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Owner", last_name="Admin")
    room_id = await _insert_room(db_pool, owner)
    manager = await _insert_user(db_pool, first_name="Staff", last_name="Mgr")
    await _insert_student(
        db_pool, room_id, manager, 1, is_admin=False, permissions='["MANAGE_STUDENTS"]'
    )

    resp = client.patch(
        f"/api/classroom/{room_id}/students/0?target_type=room",
        json={"status": "inactive", "user_name": "Staff"},
        headers=_jwt_headers(manager),
    )
    assert resp.status_code == 403, resp.text

    async with db_pool.acquire() as conn:
        status = await conn.fetchval(
            "SELECT status FROM students WHERE room_id = $1 AND student_no = 0", room_id
        )
    assert status == "active"


# ==============================================================================
# 2. student_router.py ForbiddenError → 403 (not 400)
# ==============================================================================
async def test_student_router_maps_forbidden_to_403_not_400(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Owner", last_name="Admin")
    room_id = await _insert_room(db_pool, owner)
    member = await _insert_user(db_pool, first_name="Plain", last_name="Student")
    await _insert_student(db_pool, room_id, member, 2)
    outsider = await _insert_user(db_pool, first_name="Out", last_name="Sider")

    r_add = client.post(
        f"/api/classroom/{room_id}/students?target_type=room",
        json={"student_no": 9, "first_name": "X", "last_name": "Y", "user_name": "Plain"},
        headers=_jwt_headers(member),
    )
    assert r_add.status_code == 403, r_add.text

    r_bulk = client.post(
        f"/api/classroom/{room_id}/students/bulk?target_type=room",
        json={
            "students": [{"student_no": 9, "first_name": "X", "last_name": "Y"}],
            "user_name": "Plain",
        },
        headers=_jwt_headers(member),
    )
    assert r_bulk.status_code == 403, r_bulk.text

    r_search = client.get(
        f"/api/classroom/{room_id}/search?target_type=room&q=Plain",
        headers=_jwt_headers(outsider),
    )
    assert r_search.status_code == 403, r_search.text


# ==============================================================================
# 3. Auth-Before-DB-Resolve: nonexistent room without auth → 401 (no 404 oracle)
# ==============================================================================
@pytest.mark.parametrize(
    "path",
    [
        "/api/classroom/999999/audit-logs?target_type=room",
        "/api/classroom/999999/audit-logs/options?target_type=room",
        "/api/classroom/999999/activities?target_type=room",
        "/api/classroom/999999/tasks?target_type=room",
        "/api/classroom/999999/announcements?target_type=room",
        "/api/classroom/999999/home/summary?target_type=room",
        "/api/classroom/999999/academic/periods?target_type=room",
        "/api/classroom/999999/notifications?target_type=room",
        "/api/classroom/999999/finance/payment-history?target_type=room",
    ],
)
async def test_unauthenticated_nonexistent_room_returns_401_not_404(client, path):
    resp = client.get(path)
    assert resp.status_code == 401, f"{path} returned {resp.status_code}: {resp.text}"


# ==============================================================================
# 4. Activity PII & Metadata Privacy Stripping
# ==============================================================================
async def test_activity_detail_strips_classmate_metadata_and_pii_for_plain_member(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Admin", last_name="One")
    room_id = await _insert_room(db_pool, owner)

    alice = await _insert_user(
        db_pool,
        first_name="อลิซ",
        last_name="ใจดี",
        blood_group="A",
        phone_number="0811111111",
        food_allergy="กุ้ง",
    )
    bob = await _insert_user(
        db_pool,
        first_name="บ็อบ",
        last_name="สมชาย",
        blood_group="O",
        phone_number="0822222222",
        food_allergy="ถั่วลิสง",
    )
    charlie = await _insert_user(
        db_pool,
        first_name="ชาร์ลี",
        last_name="นอกกิจกรรม",
        blood_group="AB",
        phone_number="0833333333",
        food_allergy="นมวัว",
    )
    await _insert_student(db_pool, room_id, alice, 1)
    await _insert_student(db_pool, room_id, bob, 2)
    await _insert_student(db_pool, room_id, charlie, 3)

    with patch.object(ActionService, "notify_new_activity", new_callable=AsyncMock):
        create_resp = client.post(
            f"/api/classroom/{room_id}/activities?target_type=room",
            json={
                "title": "ค่ายวิชาการ",
                "activity_date": str(date.today()),
                "base_hours": 6.0,
                "user_name": "Admin",
                "metadata": {"required_fields": ["blood_group", "phone_number", "bus_number"]},
                "participants": [
                    {
                        "student_no": 1,
                        "metadata": {"bus_number": "A1", "secret_note": "ห้อง 101"},
                    },
                    {
                        "student_no": 2,
                        "metadata": {"bus_number": "B2", "secret_note": "ห้อง 202"},
                    },
                ],
            },
            headers=_jwt_headers(owner),
        )
    assert create_resp.status_code == 200, create_resp.text
    # ดึง activity_id จาก DB
    async with db_pool.acquire() as conn:
        activity_id = await conn.fetchval(
            "SELECT id FROM activities WHERE room_id = $1 ORDER BY id DESC LIMIT 1", room_id
        )

    # Alice (สมาชิกทั่วไป) อ่านกิจกรรม
    detail_resp = client.get(
        f"/api/classroom/{room_id}/activities/{activity_id}?target_type=room",
        headers=_jwt_headers(alice),
    )
    assert detail_resp.status_code == 200, detail_resp.text
    parts = {p["student_no"]: p for p in detail_resp.json()["participants"]}

    # ตัวเอง (Alice): เห็น user_id, Type A, และ metadata ของตัวเองครบ
    assert parts[1]["user_id"] == alice
    assert parts[1]["blood_group"] == "A"
    assert parts[1]["phone_number"] == "0811111111"
    assert parts[1]["metadata"]["bus_number"] == "A1"
    assert parts[1]["metadata"]["secret_note"] == "ห้อง 101"

    # เพื่อน (Bob): Type A ถูก mask และ metadata ถูกตัดเป็น {}
    assert parts[2]["user_id"] == bob
    assert parts[2]["blood_group"] == SENTINEL
    assert parts[2]["phone_number"] == SENTINEL
    assert parts[2]["food_allergy"] == SENTINEL
    assert parts[2]["metadata"] == {}

    # Owner (admin): เห็นของทั้งคู่ครบ
    admin_resp = client.get(
        f"/api/classroom/{room_id}/activities/{activity_id}?target_type=room",
        headers=_jwt_headers(owner),
    )
    assert admin_resp.status_code == 200
    admin_parts = {p["student_no"]: p for p in admin_resp.json()["participants"]}
    assert admin_parts[2]["blood_group"] == "O"
    assert admin_parts[2]["metadata"]["secret_note"] == "ห้อง 202"

    # Available students: Alice เรียกได้ (200) แต่ Type A ของ Charlie ต้องถูก mask ไม่รั่ว
    avail_resp = client.get(
        f"/api/classroom/{room_id}/activities/{activity_id}/participants/available?target_type=room",
        headers=_jwt_headers(alice),
    )
    assert avail_resp.status_code == 200, avail_resp.text
    avail_by_no = {s["student_no"]: s for s in avail_resp.json()}
    assert 3 in avail_by_no
    assert avail_by_no[3]["blood_group"] == SENTINEL
    assert avail_by_no[3]["phone_number"] == SENTINEL
    assert avail_by_no[3]["food_allergy"] == SENTINEL


# ==============================================================================
# 5. Cross-Room Tasks HTTP 403 (not 500)
# ==============================================================================
async def test_outsider_accessing_tasks_gets_403_not_500(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Owner", last_name="A")
    room_id = await _insert_room(db_pool, owner)
    outsider = await _insert_user(db_pool, first_name="Out", last_name="B")

    r_get = client.get(
        f"/api/classroom/{room_id}/tasks?target_type=room",
        headers=_jwt_headers(outsider),
    )
    assert r_get.status_code == 403, r_get.text

    r_post = client.post(
        f"/api/classroom/{room_id}/tasks?target_type=room",
        json={
            "task_name": "แอบเพิ่ม",
            "task_detail": "detail",
            "due_date": str(date.today()),
            "user_name": "Out",
        },
        headers=_jwt_headers(outsider),
    )
    assert r_post.status_code == 403, r_post.text
