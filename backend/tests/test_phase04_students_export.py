"""Phase 04 integration tests (ข้อ 13–18): สมาชิก เพิ่มคนเดียว/หลายคน ตรวจซ้ำ รหัสขึ้นต้นศูนย์ ชื่อยาว และสิทธิ์ส่งออกข้อมูลสุขภาพ."""
import io
import json
import random
import string
import uuid

import openpyxl
import pytest
from jose import jwt

from core.config import settings

pytestmark = pytest.mark.asyncio


async def _insert_user(
    pool,
    *,
    prefix: str | None = None,
    first_name: str = "Test",
    last_name: str = "User",
    blood_group: str | None = None,
    food_allergy: str | None = None,
    phone_number: str | None = None,
) -> int:
    username = f"p4_{uuid.uuid4().hex[:12]}"
    async with pool.acquire() as conn:
        return await conn.fetchval(
            """
            INSERT INTO users (prefix, first_name, last_name, username, blood_group, food_allergy, phone_number)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING id
            """,
            prefix, first_name, last_name, username, blood_group, food_allergy, phone_number,
        )


async def _insert_room(pool, owner_id: int, room_name: str = "ห้อง ม.5/1") -> int:
    async with pool.acquire() as conn:
        while True:
            code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
            if not await conn.fetchval("SELECT 1 FROM rooms WHERE room_code = $1", code):
                break
        room_id = await conn.fetchval(
            "INSERT INTO rooms (room_name, room_code, owner_id) VALUES ($1, $2, $3) RETURNING id",
            room_name, code, owner_id,
        )
        await conn.execute(
            """
            INSERT INTO students (room_id, user_id, student_no, student_id, class_role, status, is_admin, permissions)
            VALUES ($1, $2, 0, '00000', 'president', 'active', TRUE, $3::jsonb)
            """,
            room_id, owner_id, json.dumps(["all"]),
        )
        return room_id


async def _insert_student(
    pool,
    room_id: int,
    user_id: int,
    student_no: int,
    *,
    student_id: str | None = None,
    status: str = "active",
    is_admin: bool = False,
    permissions: list[str] | None = None,
) -> int:
    async with pool.acquire() as conn:
        return await conn.fetchval(
            """
            INSERT INTO students (room_id, user_id, student_no, student_id, class_role, status, is_admin, permissions)
            VALUES ($1, $2, $3, $4, 'student', $5, $6, $7::jsonb)
            RETURNING id
            """,
            room_id, user_id, student_no, student_id, status, is_admin, json.dumps(permissions or []),
        )


def _web_headers(user_id: int) -> dict[str, str]:
    token = jwt.encode(
        {"user_id": user_id, "exp": 9999999999},
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )
    return {"Authorization": f"Bearer {token}"}


async def test_single_add_preserves_leading_zero_student_id_prefix_and_long_thai_name(client, db_pool):
    owner = await _insert_user(db_pool, prefix="นาย", first_name="ผู้ดูแล", last_name="ห้องเรียน")
    room_id = await _insert_room(db_pool, owner)

    long_first = "วิชญาดาพิชญาภรณ์รัตนกูล"
    long_last = "วงศ์สุวรรณพิพัฒน์เจริญกิจ"

    resp = client.post(
        f"/api/classroom/{room_id}/students?target_type=room",
        json={
            "student_no": 7,
            "student_id": "00123",
            "prefix": "นางสาว",
            "first_name": long_first,
            "last_name": long_last,
            "nickname": "พลอย",
            "user_name": "ผู้ดูแล",
        },
        headers=_web_headers(owner),
    )
    assert resp.status_code == 200

    # Deep DB + HTTP summary verification: รหัสขึ้นต้นศูนย์และคำนำหน้าอยู่ครบ
    list_resp = client.get(
        f"/api/classroom/{room_id}/students?target_type=room",
        headers=_web_headers(owner),
    )
    assert list_resp.status_code == 200
    found = [s for s in list_resp.json() if s["student_no"] == 7]
    assert len(found) == 1
    assert found[0]["student_id"] == "00123"
    assert found[0]["prefix"] == "นางสาว"
    assert found[0]["first_name"] == long_first
    assert found[0]["last_name"] == long_last

    # รหัสนักเรียนซ้ำต้องถูกกันด้วย 400 และไม่เพิ่มแถวใหม่
    dup_resp = client.post(
        f"/api/classroom/{room_id}/students?target_type=room",
        json={
            "student_no": 8,
            "student_id": "00123",
            "first_name": "คนใหม่",
            "last_name": "รหัสซ้ำ",
            "user_name": "ผู้ดูแล",
        },
        headers=_web_headers(owner),
    )
    assert dup_resp.status_code == 400
    async with db_pool.acquire() as conn:
        count = await conn.fetchval(
            "SELECT COUNT(*) FROM students WHERE room_id = $1 AND deleted_at IS NULL",
            room_id,
        )
        assert count == 2  # owner + student 7 only


async def test_bulk_add_strict_mode_is_atomic_and_never_inserts_half_batch(client, db_pool):
    owner = await _insert_user(db_pool, first_name="หัวหน้า", last_name="ห้อง")
    room_id = await _insert_room(db_pool, owner)
    existing = await _insert_user(db_pool, first_name="สมาชิก", last_name="เดิม")
    await _insert_student(db_pool, room_id, existing, 5, student_id="00005")

    # 1) ซ้ำภายในชุดนำเข้าเอง → ต้องได้ 400 และไม่มีใครถูกเพิ่มเลย
    resp_intra = client.post(
        f"/api/classroom/{room_id}/students/bulk?target_type=room",
        json={
            "strict_no_duplicates": True,
            "user_name": "หัวหน้า",
            "students": [
                {"student_no": 11, "student_id": "00011", "first_name": "กิตติ", "last_name": "ดีมาก"},
                {"student_no": 11, "student_id": "00012", "first_name": "มานะ", "last_name": "ใจดี"},
            ],
        },
        headers=_web_headers(owner),
    )
    assert resp_intra.status_code == 400
    assert "ซ้ำกันเองในชุดนำเข้า" in resp_intra.json()["detail"]

    # 2) ซ้ำสมาชิกเดิมในห้อง → ต้องได้ 400 และต้องไม่เพิ่มคนที่ 12 (ไม่เพิ่มครึ่งชุด!)
    resp_existing = client.post(
        f"/api/classroom/{room_id}/students/bulk?target_type=room",
        json={
            "strict_no_duplicates": True,
            "user_name": "หัวหน้า",
            "students": [
                {"student_no": 12, "student_id": "00012", "first_name": "คนผ่าน", "last_name": "แต่ต้องรอ"},
                {"student_no": 5, "student_id": "00099", "first_name": "คนซ้ำ", "last_name": "เลขที่เดิม"},
            ],
        },
        headers=_web_headers(owner),
    )
    assert resp_existing.status_code == 400
    assert "ซ้ำกับสมาชิกเดิม" in resp_existing.json()["detail"]

    # 3) ซ้ำรหัสนักเรียนเดิม → ต้องได้ 400 และไม่มีใครถูกเพิ่ม
    resp_sid = client.post(
        f"/api/classroom/{room_id}/students/bulk?target_type=room",
        json={
            "strict_no_duplicates": True,
            "user_name": "หัวหน้า",
            "students": [
                {"student_no": 13, "student_id": "00013", "first_name": "คนใหม่", "last_name": "หนึ่ง"},
                {"student_no": 14, "student_id": "00005", "first_name": "คนใหม่", "last_name": "รหัสซ้ำ"},
            ],
        },
        headers=_web_headers(owner),
    )
    assert resp_sid.status_code == 400
    assert "รหัสนักเรียน" in resp_sid.json()["detail"]

    async with db_pool.acquire() as conn:
        nos = [
            r["student_no"]
            for r in await conn.fetch(
                "SELECT student_no FROM students WHERE room_id = $1 AND deleted_at IS NULL ORDER BY student_no",
                room_id,
            )
        ]
        assert nos == [0, 5]

    # 4) ชุดถูกต้องทั้งหมด → เพิ่มครบพร้อมรหัสขึ้นต้นศูนย์
    resp_ok = client.post(
        f"/api/classroom/{room_id}/students/bulk?target_type=room",
        json={
            "strict_no_duplicates": True,
            "user_name": "หัวหน้า",
            "students": [
                {"student_no": 11, "student_id": "00011", "first_name": "กิตติ", "last_name": "ดีมาก"},
                {"student_no": 12, "student_id": "00012", "first_name": "มานะ", "last_name": "ใจดี"},
            ],
        },
        headers=_web_headers(owner),
    )
    assert resp_ok.status_code == 200
    async with db_pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT student_no, student_id FROM students WHERE room_id = $1 AND deleted_at IS NULL ORDER BY student_no",
            room_id,
        )
        assert [(r["student_no"], r["student_id"]) for r in rows] == [
            (0, "00000"),
            (5, "00005"),
            (11, "00011"),
            (12, "00012"),
        ]


async def test_export_excludes_inactive_preserves_leading_zeros_and_enforces_health_privacy(client, db_pool):
    owner = await _insert_user(
        db_pool, prefix="นาย", first_name="ผู้ดูแล", last_name="ระบบ",
        blood_group="O", food_allergy="ไม่มี", phone_number="0811112222",
    )
    room_id = await _insert_room(db_pool, owner)

    active_u = await _insert_user(
        db_pool, prefix="นางสาว", first_name="ศิริพรกัญญารัตน์", last_name="ตั้งใจเรียนดีมาก",
        blood_group="AB", food_allergy="ถั่วลิสง", phone_number="0890001234",
    )
    await _insert_student(db_pool, room_id, active_u, 2, student_id="00123", status="active")

    inactive_u = await _insert_user(db_pool, first_name="พ้นสภาพ", last_name="ย้ายออก")
    await _insert_student(db_pool, room_id, inactive_u, 3, student_id="00999", status="inactive")

    pending_u = await _insert_user(db_pool, first_name="รออนุมัติ", last_name="ยังไม่เข้า")
    await _insert_student(db_pool, room_id, pending_u, 4, student_id="00888", status="pending")

    # ผู้ที่มีเฉพาะ EXPORT_STUDENTS (ไม่มี VIEW_ALL_STUDENTS / MANAGE_STUDENTS / is_admin)
    export_only_u = await _insert_user(db_pool, first_name="ผู้ช่วย", last_name="ส่งออก")
    await _insert_student(
        db_pool, room_id, export_only_u, 6, student_id="00006",
        status="active", permissions=["EXPORT_STUDENTS"],
    )

    # 1) ผู้ช่วยส่งออก (ไม่มีสิทธิ์ดูข้อมูลส่วนตัว) ขอคอลัมน์สุขภาพ → 403 Forbidden
    resp_health_denied = client.post(
        f"/api/classroom/{room_id}/export?target_type=room",
        json={"fields": ["student_no", "blood_group", "food_allergy"], "user_name": "ผู้ช่วย"},
        headers=_web_headers(export_only_u),
    )
    assert resp_health_denied.status_code == 403

    # 2) ผู้ช่วยส่งออกขอคอลัมน์ทั่วไปสลับลำดับ 3 ช่อง → 200 + ลำดับตรง + รหัสขึ้นต้นศูนย์เป็นข้อความ + ไม่รวมพ้นสภาพ/รออนุมัติ
    resp_public = client.post(
        f"/api/classroom/{room_id}/export?target_type=room",
        json={"fields": ["first_name", "student_id", "student_no"], "user_name": "ผู้ช่วย"},
        headers=_web_headers(export_only_u),
    )
    assert resp_public.status_code == 200
    wb = openpyxl.load_workbook(io.BytesIO(resp_public.content))
    ws = wb["รายชื่อ"]
    rows = list(ws.values)
    assert rows[0] == ("ชื่อจริง", "รหัสนักเรียน", "เลขที่")
    exported_nos = [r[2] for r in rows[1:]]
    assert exported_nos == [0, 2, 6]  # ไม่รวมเลขที่ 3 (inactive) และ 4 (pending)
    by_no = {r[2]: r for r in rows[1:]}
    assert by_no[2] == ("ศิริพรกัญญารัตน์", "00123", 2)
    # เช็ก number_format เป็น "@" เพื่อกัน Excel ตัดเลข 0 นำหน้า
    assert ws.cell(row=3, column=2).number_format == "@"

    # 3) ผู้ดูแลห้องส่งออกข้อมูลสุขภาพและเบอร์โทรได้ครบ
    resp_admin = client.post(
        f"/api/classroom/{room_id}/export?target_type=room",
        json={"fields": ["student_no", "blood_group", "food_allergy", "phone_number"], "user_name": "ผู้ดูแล"},
        headers=_web_headers(owner),
    )
    assert resp_admin.status_code == 200
    wb_admin = openpyxl.load_workbook(io.BytesIO(resp_admin.content))
    rows_admin = list(wb_admin["รายชื่อ"].values)
    admin_by_no = {r[0]: r for r in rows_admin[1:]}
    assert admin_by_no[2] == (2, "AB", "ถั่วลิสง", "0890001234")


async def test_join_room_blocks_duplicate_student_no_and_approves_valid_request(client, db_pool):
    owner = await _insert_user(db_pool, first_name="หัวหน้า", last_name="ห้อง")
    room_id = await _insert_room(db_pool, owner)
    async with db_pool.acquire() as conn:
        room_code = await conn.fetchval("SELECT room_code FROM rooms WHERE id = $1", room_id)

    # สมาชิกเดิมเลขที่ 9 ที่เป็นบัญชีจริง (มี email)
    active_u = await _insert_user(db_pool, first_name="สมาชิก", last_name="เดิม", phone_number="0810000009")
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE users SET email = $1 WHERE id = $2", f"dup_{active_u}@test.local", active_u)
    await _insert_student(db_pool, room_id, active_u, 9, status="active")

    # ผู้ขอเข้าห้องเลือกเลขที่ 9 ซ้ำกับบัญชีจริง → 400 และไม่สร้างแถว pending
    joiner = await _insert_user(db_pool, first_name="ผู้ขอ", last_name="เลขที่ซ้ำ")
    resp_dup = client.post(
        "/api/classroom/join",
        json={
            "room_code": room_code,
            "student_no": 9,
            "first_name": "ผู้ขอ",
            "last_name": "เลขที่ซ้ำ",
        },
        headers=_web_headers(joiner),
    )
    assert resp_dup.status_code == 400
    assert "เลขที่ 9" in resp_dup.json()["detail"]

    # ขอเข้าด้วยเลขที่ 19 ที่ว่าง → รออนุมัติ → อนุมัติสำเร็จและเป็น active ใน DB
    resp_ok = client.post(
        "/api/classroom/join",
        json={
            "room_code": room_code,
            "student_no": 19,
            "first_name": "ผู้ขอ",
            "last_name": "เลขที่ว่าง",
        },
        headers=_web_headers(joiner),
    )
    assert resp_ok.status_code == 200

    resp_approve = client.put(
        f"/api/classroom/{room_id}/requests/19/approve",
        headers=_web_headers(owner),
    )
    assert resp_approve.status_code == 200
    async with db_pool.acquire() as conn:
        approved_status = await conn.fetchval(
            "SELECT status FROM students WHERE room_id = $1 AND user_id = $2 AND deleted_at IS NULL",
            room_id, joiner,
        )
        assert approved_status == "active"


async def test_update_student_blocks_duplicate_student_id_and_preserves_leading_zeros(client, db_pool):
    owner = await _insert_user(db_pool, first_name="หัวหน้า", last_name="ห้อง")
    room_id = await _insert_room(db_pool, owner)
    u1 = await _insert_user(db_pool, first_name="สมชาย", last_name="หนึ่ง")
    u2 = await _insert_user(db_pool, first_name="สมหญิง", last_name="สอง")
    await _insert_student(db_pool, room_id, u1, 1, student_id="00101")
    await _insert_student(db_pool, room_id, u2, 2, student_id="00102")

    # แก้เลขที่ 2 ให้ใช้รหัสซ้ำกับเลขที่ 1 → 400
    dup = client.patch(
        f"/api/classroom/{room_id}/students/2?target_type=room",
        json={"student_id": "00101"},
        headers=_web_headers(owner),
    )
    assert dup.status_code == 400

    # แก้เลขที่ 2 ให้เป็นรหัสขึ้นต้นศูนย์ใหม่ → 200 และค่าใน DB ยังเป็น '00202'
    ok = client.patch(
        f"/api/classroom/{room_id}/students/2?target_type=room",
        json={"student_id": "00202"},
        headers=_web_headers(owner),
    )
    assert ok.status_code == 200
    async with db_pool.acquire() as conn:
        sid = await conn.fetchval(
            "SELECT student_id FROM students WHERE room_id = $1 AND student_no = 2 AND deleted_at IS NULL",
            room_id,
        )
        assert sid == "00202"
