"""
Integration tests for SyncRoom v3 Phase 05 (ข้อ 31–36 กิจกรรม)

ครอบคลุม:
  1. ข้อ 32: สมาชิกทั่วไปเห็นบันทึกหน้าที่ (`: note`) และ metadata ของตัวเองเท่านั้น
     ของเพื่อนถูกตัดเหลือเฉพาะชื่อตำแหน่ง + metadata={} · ผู้ดูแลส่งออก Excel ได้จริงและตรวจข้อมูลในชีต
  2. ข้อ 33–34: สร้างกิจกรรมพร้อมหน้าที่ 2 แบบและผู้ร่วม 2 คน → เปิดใหม่ได้ครบ ·
     แก้เฉพาะชื่อกิจกรรม (ไม่ส่ง participants) ต้องรักษาผู้เข้าร่วม ผลเช็กชื่อ และ dynamic_fields เดิม
  3. ข้อ 35: batch_add_participants ใช้ base_hours ของกิจกรรมเป็นค่าเริ่มต้นเมื่อไม่ส่ง earned_hours
     และปฏิเสธ earned_hours ติดลบ (422)
  4. ข้อ 36: เปรียบเทียบ 2 และ 3 กิจกรรม + export รวมเฉพาะกลุ่มที่เลือก → ไม่มีชื่อซ้ำและได้คนตรงกลุ่ม
"""
from datetime import date, timedelta
import io
import random
from unittest.mock import AsyncMock, patch

import pytest
from openpyxl import load_workbook

from core.config import settings
from services.action_service import ActionService

pytestmark = pytest.mark.asyncio


def _jwt_headers(user_id: int) -> dict:
    from jose import jwt

    token = jwt.encode(
        {"user_id": user_id, "exp": 9999999999},
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )
    return {"Authorization": f"Bearer {token}"}


async def _seed_room_with_students(db_pool, count: int = 4):
    """สร้างห้อง + แอดมิน (user แรก) + นักเรียน active ตามจำนวนที่ต้องการ"""
    server_id = random.randint(1_000_000, 9_999_999)
    async with db_pool.acquire() as conn:
        owner_id = await conn.fetchval(
            "INSERT INTO users (discord_id, first_name, last_name, nickname, blood_group, phone_number) "
            "VALUES ($1, 'แอดมิน', 'กิจกรรม', 'มิน', 'O', '0811111111') RETURNING id",
            random.randint(10**16, 10**17 - 1),
        )
        room_id = await conn.fetchval(
            "INSERT INTO rooms (server_id, room_name, owner_id, room_code) "
            "VALUES ($1, 'ม.5/5 ทดสอบกิจกรรม', $2, $3) RETURNING id",
            server_id, owner_id, f"ACT{random.randint(1000, 9999)}",
        )
        await conn.execute(
            "INSERT INTO students (room_id, user_id, student_no, is_admin, status, permissions) "
            "VALUES ($1, $2, 1, TRUE, 'active', '[\"MANAGE_ACTIVITIES\"]'::jsonb)",
            room_id, owner_id,
        )
        student_users = [owner_id]
        names = [
            ("สมชาย", "ใจดี", "ชาย"),
            ("สมหญิง", "รักเรียน", "หญิง"),
            ("กิตติ", "มานะ", "กิต"),
            ("พิมพ์", "สดใส", "พิมพ์"),
        ]
        for idx in range(1, count):
            fn, ln, nick = names[(idx - 1) % len(names)]
            uid = await conn.fetchval(
                "INSERT INTO users (discord_id, first_name, last_name, nickname, blood_group, phone_number) "
                "VALUES ($1, $2, $3, $4, 'A', $5) RETURNING id",
                random.randint(10**16, 10**17 - 1),
                fn,
                ln,
                nick,
                f"089000000{idx}",
            )
            await conn.execute(
                "INSERT INTO students (room_id, user_id, student_no, is_admin, status, permissions) "
                "VALUES ($1, $2, $3, FALSE, 'active', '[]'::jsonb)",
                room_id, uid, idx + 1,
            )
            student_users.append(uid)
    return room_id, owner_id, student_users


async def test_phase05_create_edit_preserves_checkins_and_masks_duty_note(db_pool, client):
    """ข้อ 32–34: สร้างกิจกรรม 2 หน้าที่ 2 ผู้ร่วม, เช็กชื่อ, แก้เฉพาะชื่อต้องคงผลเดิม, สมาชิกไม่เห็นโน้ตหน้าที่เพื่อน"""
    room_id, owner_id, users = await _seed_room_with_students(db_pool, count=3)
    alice_id, bob_id = users[1], users[2]

    with patch.object(ActionService, "notify_new_activity", new_callable=AsyncMock):
        create_resp = client.post(
            f"/api/classroom/{room_id}/activities?target_type=room",
            json={
                "title": "ค่ายวิทยาศาสตร์",
                "activity_date": str(date.today() + timedelta(days=5)),
                "base_hours": 4.5,
                "status": "upcoming",
                "category": "camp",
                "metadata": {
                    "positions": ["หัวหน้ากลุ่ม", "ฝ่ายทะเบียน"],
                    "required_fields": ["bus_number"],
                    "dynamic_fields": [{"key": "df_1", "label": "เต็นท์", "type": "input"}],
                },
                "participants": [
                    {
                        "student_no": 2,
                        "role_type": "leader",
                        "role_detail": "หัวหน้ากลุ่ม: ดูแลกล่องยาส่วนตัว",
                        "earned_hours": 4.5,
                        "status": "confirmed",
                        "metadata": {"bus_number": "คันที่ 1", "df_1": "T-01"},
                    },
                    {
                        "student_no": 3,
                        "role_type": "participant",
                        "role_detail": "ฝ่ายทะเบียน: เก็บเบอร์ผู้ปกครอง",
                        "earned_hours": 4.5,
                        "status": "confirmed",
                        "metadata": {"bus_number": "คันที่ 2", "df_1": "T-02"},
                    },
                ],
                "user_name": "แอดมิน",
            },
            headers=_jwt_headers(owner_id),
        )
    assert create_resp.status_code == 200, create_resp.text

    async with db_pool.acquire() as conn:
        activity_id = await conn.fetchval(
            "SELECT id FROM activities WHERE room_id = $1 ORDER BY id DESC LIMIT 1", room_id
        )

    # 1) ตรวจเปิดใหม่ต้องได้ 2 หน้าที่ + 2 ผู้ร่วมครบ
    admin_detail = client.get(
        f"/api/classroom/{room_id}/activities/{activity_id}?target_type=room",
        headers=_jwt_headers(owner_id),
    )
    assert admin_detail.status_code == 200
    body = admin_detail.json()
    assert body["metadata"]["positions"] == ["หัวหน้ากลุ่ม", "ฝ่ายทะเบียน"]
    assert len(body["participants"]) == 2
    alice_pid = next(p["id"] for p in body["participants"] if p["student_no"] == 2)

    # 2) สร้างแผ่นเช็กชื่อและเช็ก alice มาแล้ว + เปลี่ยนสถานะเป็น attended
    sheet_resp = client.post(
        f"/api/classroom/{room_id}/activities/{activity_id}/checkins?target_type=room",
        json={"title": "เช็กขึ้นรถ", "user_name": "แอดมิน"},
        headers=_jwt_headers(owner_id),
    )
    assert sheet_resp.status_code == 200
    sheets = client.get(
        f"/api/classroom/{room_id}/activities/{activity_id}/checkins?target_type=room",
        headers=_jwt_headers(owner_id),
    ).json()
    sheet_id = sheets[0]["id"]

    rec_resp = client.put(
        f"/api/classroom/{room_id}/activities/{activity_id}/checkins/{sheet_id}/records/{alice_pid}?target_type=room",
        json={"is_present": True, "user_name": "แอดมิน"},
        headers=_jwt_headers(owner_id),
    )
    assert rec_resp.status_code == 200

    att_resp = client.patch(
        f"/api/classroom/{room_id}/activities/{activity_id}/participants/{alice_pid}/status?target_type=room",
        json={"status": "attended", "user_name": "แอดมิน"},
        headers=_jwt_headers(owner_id),
    )
    assert att_resp.status_code == 200

    # 3) ข้อ 34: แก้เฉพาะชื่อกิจกรรม (ไม่ส่ง participants) → ต้องรักษาผู้เข้าร่วม, ผลเช็กชื่อ, checked_in_at และ dynamic_fields
    edit_resp = client.patch(
        f"/api/classroom/{room_id}/activities/{activity_id}?target_type=room",
        json={"title": "ค่ายวิทยาศาสตร์ (ปรับชื่อ)", "user_name": "แอดมิน"},
        headers=_jwt_headers(owner_id),
    )
    assert edit_resp.status_code == 200, edit_resp.text
    edited = edit_resp.json()
    assert edited["title"] == "ค่ายวิทยาศาสตร์ (ปรับชื่อ)"
    assert len(edited["participants"]) == 2
    edited_alice = next(p for p in edited["participants"] if p["student_no"] == 2)
    assert edited_alice["status"] == "attended"
    assert edited_alice["checked_in_at"] is not None
    assert edited_alice["metadata"]["df_1"] == "T-01"
    assert edited["metadata"]["dynamic_fields"][0]["label"] == "เต็นท์"

    # ยืนยันแผ่นเช็กชื่อใน DB ยังอยู่ครบ
    sheet_detail = client.get(
        f"/api/classroom/{room_id}/activities/{activity_id}/checkins/{sheet_id}?target_type=room",
        headers=_jwt_headers(owner_id),
    ).json()
    assert sheet_detail["sheet"]["checked_count"] == 1

    # 4) ข้อ 32: สมาชิกทั่วไป (Alice) อ่านกิจกรรม → เห็นโน้ตหน้าที่+metadata ของตัวเอง แต่ของ Bob ถูกตัดเหลือเฉพาะตำแหน่ง
    alice_view = client.get(
        f"/api/classroom/{room_id}/activities/{activity_id}?target_type=room",
        headers=_jwt_headers(alice_id),
    )
    assert alice_view.status_code == 200
    parts = {p["student_no"]: p for p in alice_view.json()["participants"]}
    assert parts[2]["role_detail"] == "หัวหน้ากลุ่ม: ดูแลกล่องยาส่วนตัว"
    assert parts[2]["metadata"]["df_1"] == "T-01"
    assert parts[3]["role_detail"] == "ฝ่ายทะเบียน"
    assert "เบอร์ผู้ปกครอง" not in (parts[3]["role_detail"] or "")
    assert parts[3]["metadata"] == {}

    # 5) ข้อ 32: สมาชิกส่งออกไม่ได้ (403) · ผู้ดูแลส่งออกได้จริงและข้อมูลในไฟล์ Excel ครบถ้วน
    member_export = client.post(
        f"/api/classroom/{room_id}/activities/export?target_type=room",
        json={"activity_id": activity_id, "metadata_keys": [], "user_name": "สมชาย"},
        headers=_jwt_headers(alice_id),
    )
    assert member_export.status_code == 403

    admin_export = client.post(
        f"/api/classroom/{room_id}/activities/export?target_type=room",
        json={"activity_id": activity_id, "metadata_keys": ["bus_number"], "user_name": "แอดมิน"},
        headers=_jwt_headers(owner_id),
    )
    assert admin_export.status_code == 200
    wb = load_workbook(io.BytesIO(admin_export.content))
    ws_data = wb["รายชื่อผู้เข้าร่วม"]
    headers_row = [c.value for c in ws_data[1]]
    assert "เต็นท์" in headers_row
    data_rows = [[c.value for c in ws_data[r]] for r in range(2, 4)]
    assert len(data_rows) == 2
    assert any("T-01" in row for row in data_rows)
    assert any("T-02" in row for row in data_rows)


async def test_phase05_batch_add_uses_activity_base_hours_and_rejects_negative(db_pool, client):
    """ข้อ 35: เพิ่มคนเข้ากิจกรรมใช้ base_hours ของกิจกรรม (ไม่ใช่ 0 หรือค่าตายตัว 6) และปฏิเสธชั่วโมงติดลบ"""
    room_id, owner_id, _ = await _seed_room_with_students(db_pool, count=4)

    with patch.object(ActionService, "notify_new_activity", new_callable=AsyncMock):
        create_resp = client.post(
            f"/api/classroom/{room_id}/activities?target_type=room",
            json={
                "title": "กิจกรรมจิตอาสา 3.5 ชม.",
                "activity_date": str(date.today() + timedelta(days=2)),
                "base_hours": 3.5,
                "participants": [{"student_no": 1, "earned_hours": 3.5}],
                "user_name": "แอดมิน",
            },
            headers=_jwt_headers(owner_id),
        )
    assert create_resp.status_code == 200
    async with db_pool.acquire() as conn:
        activity_id = await conn.fetchval(
            "SELECT id FROM activities WHERE room_id = $1 ORDER BY id DESC LIMIT 1", room_id
        )

    # ปฏิเสธค่าติดลบ
    bad_resp = client.post(
        f"/api/classroom/{room_id}/activities/{activity_id}/participants/batch?target_type=room",
        json={"items": [{"student_no": 2, "earned_hours": -2}], "user_name": "แอดมิน"},
        headers=_jwt_headers(owner_id),
    )
    assert bad_resp.status_code == 422

    # ไม่ส่ง earned_hours → ต้องได้ base_hours = 3.5 (ไม่ใช่ 0 หรือ 6)
    add_resp = client.post(
        f"/api/classroom/{room_id}/activities/{activity_id}/participants/batch?target_type=room",
        json={"items": [{"student_no": 2}, {"student_no": 3, "earned_hours": 5.0}], "user_name": "แอดมิน"},
        headers=_jwt_headers(owner_id),
    )
    assert add_resp.status_code == 200, add_resp.text

    async with db_pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT s.student_no, ap.earned_hours
            FROM activity_participants ap
            JOIN students s ON s.id = ap.student_id
            WHERE ap.activity_id = $1 AND ap.deleted_at IS NULL
            ORDER BY s.student_no ASC
            """,
            activity_id,
        )
    hours_by_no = {r["student_no"]: float(r["earned_hours"]) for r in rows}
    assert hours_by_no[2] == 3.5
    assert hours_by_no[3] == 5.0


async def test_phase05_compare_three_activities_and_deduplicated_export(db_pool, client):
    """ข้อ 36: เปรียบเทียบ 3 กิจกรรมและส่งออกหลายกลุ่มพร้อมกัน → รายชื่อในไฟล์ต้องไม่มีคนซ้ำ"""
    room_id, owner_id, _ = await _seed_room_with_students(db_pool, count=4)
    act_ids = []
    specs = [
        ("กิจกรรม A", [1, 2, 3]),
        ("กิจกรรม B", [2, 3, 4]),
        ("กิจกรรม C", [3, 4]),
    ]
    with patch.object(ActionService, "notify_new_activity", new_callable=AsyncMock):
        for title, nos in specs:
            resp = client.post(
                f"/api/classroom/{room_id}/activities?target_type=room",
                json={
                    "title": title,
                    "activity_date": str(date.today()),
                    "base_hours": 2.0,
                    "participants": [{"student_no": no, "earned_hours": 2.0} for no in nos],
                    "user_name": "แอดมิน",
                },
                headers=_jwt_headers(owner_id),
            )
            assert resp.status_code == 200
            async with db_pool.acquire() as conn:
                aid = await conn.fetchval(
                    "SELECT id FROM activities WHERE room_id = $1 ORDER BY id DESC LIMIT 1", room_id
                )
            act_ids.append(aid)

    cmp_resp = client.post(
        f"/api/classroom/{room_id}/activities/compare?target_type=room",
        json={"activity_ids": act_ids},
        headers=_jwt_headers(owner_id),
    )
    assert cmp_resp.status_code == 200
    regions = cmp_resp.json()["regions"]
    all_keys = [r["key"] for r in regions]
    # 4 คนกระจายอยู่ 4 กลุ่มไม่ทับกัน: {1}→A, {2}→A+B, {3}→A+B+C, {4}→B+C
    assert len(all_keys) == 4

    export_resp = client.post(
        f"/api/classroom/{room_id}/activities/export/combined?target_type=room",
        json={
            "activity_ids": act_ids,
            "region_keys": all_keys,
            "metadata_keys": [],
            "include_activity_fields": False,
            "user_name": "แอดมิน",
        },
        headers=_jwt_headers(owner_id),
    )
    assert export_resp.status_code == 200, export_resp.text
    wb = load_workbook(io.BytesIO(export_resp.content))
    ws_roster = wb["รายชื่อรวม"]
    student_nos = [ws_roster.cell(row=r, column=1).value for r in range(2, 6)]
    assert student_nos == [1, 2, 3, 4]
    assert len(set(student_nos)) == 4
