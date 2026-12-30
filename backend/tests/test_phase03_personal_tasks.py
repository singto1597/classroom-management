"""
Phase 03 Integration Tests — งานส่วนตัวแยกตามผู้ใช้ & เปิดงานส่วนกลางอีกครั้ง

ล็อกพฤติกรรมจริงใน PostgreSQL + FastAPI:
  1. สมาชิก A ติ๊กเสร็จส่วนตัว (`PUT /tasks/{id}/my-status`) → บันทึกใน `user_task_completions`
     เฉพาะ user A, `tasks.status` ยังเป็น `'pending'`, สมาชิก B ยังเห็น `my_completed=False`
     ทั้งใน `/tasks` และ `/home/summary`
  2. สมาชิก A ยกเลิกติ๊ก (`completed=False`) → แถวใน `user_task_completions` ถูกลบจริง
  3. คนนอกห้องเรียก `/my-status` → HTTP 403 และไม่เขียนลง DB
  4. ไม่ล็อกอินเรียกห้องไม่มีอยู่จริง → HTTP 401 (auth-first ไม่มี 404 oracle)
  5. ผู้ดูแลเปิดงานส่วนกลางที่ `status='done'` กลับเป็น `'pending'` ด้วย `PATCH /tasks/{id}/pending`
     ได้จริง (แก้บั๊กเดิมที่หน้าเว็บเรียก `/restore`) ส่วนสมาชิกทั่วไปได้ 403
"""

import random
import string
import uuid
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from jose import jwt

from core.config import settings

pytestmark = pytest.mark.asyncio

THAI_TZ = ZoneInfo("Asia/Bangkok")


def _today() -> date:
    return datetime.now(THAI_TZ).date()


async def _insert_user(pool, first_name: str, last_name: str) -> int:
    async with pool.acquire() as conn:
        return await conn.fetchval(
            """
            INSERT INTO users (email, first_name, last_name, username)
            VALUES ($1, $2, $3, $4)
            RETURNING id
            """,
            f"{uuid.uuid4().hex[:12]}@example.com",
            first_name,
            last_name,
            f"u{uuid.uuid4().hex[:12]}",
        )


async def _insert_room(pool, owner_id: int) -> int:
    async with pool.acquire() as conn:
        while True:
            code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
            if not await conn.fetchval("SELECT 1 FROM rooms WHERE room_code = $1", code):
                break
        room_id = await conn.fetchval(
            "INSERT INTO rooms (room_name, room_code, owner_id) VALUES ('Phase03 Room', $1, $2) RETURNING id",
            code,
            owner_id,
        )
        await conn.execute(
            """
            INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions)
            VALUES ($1, $2, 1, 'president', 'active', TRUE, '[]'::jsonb)
            """,
            room_id,
            owner_id,
        )
        return room_id


async def _insert_student(pool, room_id: int, user_id: int, student_no: int) -> int:
    async with pool.acquire() as conn:
        return await conn.fetchval(
            """
            INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions)
            VALUES ($1, $2, $3, 'student', 'active', FALSE, '[]'::jsonb)
            RETURNING id
            """,
            room_id,
            user_id,
            student_no,
        )


async def _insert_task(pool, room_id: int, name: str, due: date, status: str = "pending") -> int:
    async with pool.acquire() as conn:
        return await conn.fetchval(
            "INSERT INTO tasks (room_id, task_name, task_detail, due_date, status) VALUES ($1, $2, 'รายละเอียด', $3, $4) RETURNING id",
            room_id,
            name,
            due,
            status,
        )


def _auth_headers(user_id: int) -> dict:
    token = jwt.encode(
        {"user_id": user_id, "exp": 9999999999},
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )
    return {"Authorization": f"Bearer {token}"}


async def test_personal_task_completion_isolated_per_user(client, db_pool):
    owner = await _insert_user(db_pool, "หัวหน้า", "ห้อง")
    student_a = await _insert_user(db_pool, "นักเรียน", "กอ")
    student_b = await _insert_user(db_pool, "นักเรียน", "ขอ")
    room_id = await _insert_room(db_pool, owner)
    await _insert_student(db_pool, room_id, student_a, 2)
    await _insert_student(db_pool, room_id, student_b, 3)

    task_id = await _insert_task(db_pool, room_id, "การบ้านฟิสิกส์", _today() + timedelta(days=1))

    # 1) Student A ติ๊กเสร็จส่วนตัว
    res = client.put(
        f"/api/classroom/{room_id}/tasks/{task_id}/my-status?target_type=room",
        json={"completed": True},
        headers=_auth_headers(student_a),
    )
    assert res.status_code == 200
    assert res.json() == {"status": "success", "task_id": task_id, "my_completed": True}

    # Deep DB check: ตาราง user_task_completions มีเฉพาะ student_a และ tasks.status ยัง pending
    async with db_pool.acquire() as conn:
        task_status = await conn.fetchval("SELECT status FROM tasks WHERE id = $1", task_id)
        assert task_status == "pending"
        done_users = await conn.fetch(
            "SELECT user_id FROM user_task_completions WHERE room_id = $1 AND task_id = $2",
            room_id,
            task_id,
        )
        assert [r["user_id"] for r in done_users] == [student_a]

    # 2) GET /tasks + /home/summary: A เห็น my_completed=True, B เห็น my_completed=False
    tasks_a = client.get(
        f"/api/classroom/{room_id}/tasks?target_type=room&status=all",
        headers=_auth_headers(student_a),
    )
    tasks_b = client.get(
        f"/api/classroom/{room_id}/tasks?target_type=room&status=all",
        headers=_auth_headers(student_b),
    )
    assert tasks_a.status_code == 200
    assert tasks_b.status_code == 200
    assert tasks_a.json()[0]["my_completed"] is True
    assert tasks_b.json()[0]["my_completed"] is False

    home_a = client.get(
        f"/api/classroom/{room_id}/home/summary?target_type=room",
        headers=_auth_headers(student_a),
    )
    home_b = client.get(
        f"/api/classroom/{room_id}/home/summary?target_type=room",
        headers=_auth_headers(student_b),
    )
    assert home_a.status_code == 200
    assert home_b.status_code == 200
    assert home_a.json()["tasks"]["items"][0]["my_completed"] is True
    assert home_b.json()["tasks"]["items"][0]["my_completed"] is False

    # 3) Student A ยกเลิกติ๊ก → ลบออกจาก DB จริง
    res_undo = client.put(
        f"/api/classroom/{room_id}/tasks/{task_id}/my-status?target_type=room",
        json={"completed": False},
        headers=_auth_headers(student_a),
    )
    assert res_undo.status_code == 200
    assert res_undo.json()["my_completed"] is False

    async with db_pool.acquire() as conn:
        count = await conn.fetchval(
            "SELECT COUNT(*) FROM user_task_completions WHERE task_id = $1 AND user_id = $2",
            task_id,
            student_a,
        )
        assert count == 0


async def test_personal_task_status_blocks_outsider_and_unauthenticated(client, db_pool):
    owner_a = await _insert_user(db_pool, "หัวหน้า", "เอ")
    outsider = await _insert_user(db_pool, "คนนอก", "ห้อง")
    room_a = await _insert_room(db_pool, owner_a)
    await _insert_room(db_pool, outsider)
    task_id = await _insert_task(db_pool, room_a, "งานลับห้องเอ", _today())

    # คนนอกห้อง → 403
    res_forbidden = client.put(
        f"/api/classroom/{room_a}/tasks/{task_id}/my-status?target_type=room",
        json={"completed": True},
        headers=_auth_headers(outsider),
    )
    assert res_forbidden.status_code == 403

    # ไม่ล็อกอิน + ห้องไม่มีอยู่จริง → 401 (ไม่หลุด 404 oracle)
    res_unauth = client.put(
        "/api/classroom/999999/tasks/1/my-status?target_type=room",
        json={"completed": True},
    )
    assert res_unauth.status_code == 401

    # งานไม่มีอยู่จริง → 404
    res_missing = client.put(
        f"/api/classroom/{room_a}/tasks/999999/my-status?target_type=room",
        json={"completed": True},
        headers=_auth_headers(owner_a),
    )
    assert res_missing.status_code == 404

    async with db_pool.acquire() as conn:
        count = await conn.fetchval("SELECT COUNT(*) FROM user_task_completions WHERE task_id = $1", task_id)
        assert count == 0


async def test_mark_task_pending_reopens_done_task_for_manager_and_blocks_plain_student(client, db_pool):
    owner = await _insert_user(db_pool, "แอดมิน", "ห้อง")
    student = await _insert_user(db_pool, "สมาชิก", "ทั่วไป")
    room_id = await _insert_room(db_pool, owner)
    await _insert_student(db_pool, room_id, student, 5)
    task_id = await _insert_task(db_pool, room_id, "งานที่ปิดแล้ว", _today(), status="done")

    # สมาชิกทั่วไปไม่สามารถเปิดงานส่วนกลางทั้งห้องได้ → 403
    res_student = client.patch(
        f"/api/classroom/{room_id}/tasks/{task_id}/pending?target_type=room",
        json={"user_name": "สมาชิก"},
        headers=_auth_headers(student),
    )
    assert res_student.status_code == 403

    # ผู้ดูแลเปิดงานส่วนกลางกลับเป็น pending ได้จริง
    res_admin = client.patch(
        f"/api/classroom/{room_id}/tasks/{task_id}/pending?target_type=room",
        json={"user_name": "แอดมิน"},
        headers=_auth_headers(owner),
    )
    assert res_admin.status_code == 200
    assert res_admin.json()["task_name"] == "งานที่ปิดแล้ว"

    async with db_pool.acquire() as conn:
        status = await conn.fetchval("SELECT status FROM tasks WHERE id = $1", task_id)
        assert status == "pending"
