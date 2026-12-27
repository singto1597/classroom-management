"""Phase 5 end-to-end scenario verification (real Postgres + HTTP + media).

จำลอง 5 โจทย์ทดสอบผู้ใช้จริงจาก SyncRoom-Phases.md (เฟส 5):
  1. เพื่อนเลขที่ 1 ค้าง 250 มีเครดิต 50 มาจ่าย 75 บาท พร้อมแนบรูปหลักฐาน
     → ใช้เครดิต 50 + เงินสด 75 = ตัดบิล 125 · คงค้าง 125 · กระเป๋าเพิ่ม 75 · ไม่รับซ้ำเมื่อส่งคีย์เดิม
  2. กลับจากหน้าแรก ค้นประวัติรายการด้วยตัวกรอง "มีรูปหลักฐาน" (`has_attachments=true`)
     และเลขที่ใบเสร็จ (`q=REC-...`) → พบรายการตรงคน เปิดรูปหลักฐานผ่าน signed URL ได้
  3. เพื่อนทั้ง 4 คน (ค้าง 250/170/150/200 · เครดิต 50/100/0/0) มาจ่ายพอดีรอบเดียว (bulk)
     → เงินสดเข้ากระเป๋า 620.00 · ใช้เครดิต 150.00 · ยอดค้างเหลือ 0.00 · total_cash ตรงทุกสตางค์
  4. กิจกรรมวันพรุ่งนี้แสดงบน `/home/summary` และ `/activities` + เพิ่มผู้เข้าร่วมแล้วสถานะเป็น registered (ไม่ถือว่าเช็กอิน)
  5. นักเรียนทั่วไปดูยอดค้าง/เครดิตของตัวเอง (`/finance/me/debts`), ดูประวัติรับเงิน/ใบเสร็จ/รูปหลักฐานห้องได้
     (ความโปร่งใสทั้งห้อง) แต่ถูกปฏิเสธ 403 เมื่อพยายามรับเงิน/แนบไฟล์/ลบไฟล์/ยกเลิกรายการ
"""
from __future__ import annotations

import io
import json
import random
import uuid
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch
from zoneinfo import ZoneInfo

import pytest
from PIL import Image

from services.auth_service import create_access_token

pytestmark = pytest.mark.asyncio

BANGKOK_TZ = ZoneInfo("Asia/Bangkok")


def _png_bytes(color=(30, 120, 200)) -> bytes:
    im = Image.new("RGB", (600, 400), color)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


async def _seed_phase5_room(db_pool):
    """สร้างห้อง + เหรัญญิก (MANAGE_FINANCE) + หัวหน้าห้อง (admin) + นักเรียน 4 คน (เลขที่ 1–4)."""
    server_id = random.randint(10_000_000, 99_999_999)
    async with db_pool.acquire() as conn:
        room_id = await conn.fetchval(
            "INSERT INTO rooms (server_id, room_name, room_code) VALUES ($1, $2, $3) RETURNING id",
            server_id,
            f"ห้อง Phase5-{server_id % 1000}",
            f"P5{server_id % 100000:05d}",
        )

        async def _make_member(first_name: str, student_no: int, *, is_admin: bool, perms: list[str]):
            discord_id = random.randint(100_000_000_000, 999_999_999_999)
            uid = await conn.fetchval(
                """
                INSERT INTO users (discord_id, first_name, last_name, email)
                VALUES ($1, $2, 'ทดสอบ', $3)
                RETURNING id
                """,
                discord_id,
                first_name,
                f"{first_name}_{discord_id}@example.com",
            )
            sid = await conn.fetchval(
                """
                INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions, identity_claimed)
                VALUES ($1, $2, $3, 'student', 'active', $4, $5::jsonb, TRUE)
                RETURNING id
                """,
                room_id,
                uid,
                student_no,
                is_admin,
                json.dumps(perms),
            )
            return {
                "user_id": uid,
                "student_id": sid,
                "student_no": student_no,
                "name": f"{first_name} ทดสอบ",
                "headers": {"Authorization": f"Bearer {create_access_token({'user_id': str(uid)})}"},
            }

        president = await _make_member("หัวหน้า", 90, is_admin=True, perms=["all"])
        treasurer = await _make_member("เหรัญญิก", 91, is_admin=False, perms=["MANAGE_FINANCE"])
        s1 = await _make_member("เพื่อนหนึ่ง", 1, is_admin=False, perms=[])
        s2 = await _make_member("เพื่อนสอง", 2, is_admin=False, perms=[])
        s3 = await _make_member("เพื่อนสาม", 3, is_admin=False, perms=[])
        s4 = await _make_member("เพื่อนสี่", 4, is_admin=False, perms=[])

        wallet_id = await conn.fetchval(
            "INSERT INTO finance_accounts (room_id, account_name, balance) VALUES ($1, 'กระเป๋าห้องหลัก', 0) RETURNING id",
            room_id,
        )

        # ตั้งบิล + เครดิตตามชุดทดสอบมาตรฐานของ Phase 5:
        # s1: ค้าง 250 / เครดิต 50
        # s2: ค้าง 170 / เครดิต 100
        # s3: ค้าง 150 / เครดิต 0
        # s4: ค้าง 200 / เครดิต 0
        bills = {}
        for key, student, bill_amount, credit_amount in [
            ("s1", s1, 250.0, 50.0),
            ("s2", s2, 170.0, 100.0),
            ("s3", s3, 150.0, 0.0),
            ("s4", s4, 200.0, 0.0),
        ]:
            col_id = await conn.fetchval(
                """
                INSERT INTO fee_collections
                    (room_id, title, amount, due_date, status, fund_type, collection_kind)
                VALUES ($1, $2, $3, NULL, 'active', 'room_fund', 'project')
                RETURNING id
                """,
                room_id,
                f"ค่าห้อง-{key}",
                bill_amount,
            )
            pay_id = await conn.fetchval(
                """
                INSERT INTO student_payments (collection_id, student_id, status, paid_amount, written_off_amount)
                VALUES ($1, $2, 'pending', 0, 0)
                RETURNING id
                """,
                col_id,
                student["student_id"],
            )
            bills[key] = pay_id
            if credit_amount > 0:
                await conn.execute(
                    """
                    INSERT INTO student_credits (room_id, student_id, entry_type, amount, balance_after)
                    VALUES ($1, $2, 'topup', $3, $3)
                    """,
                    room_id,
                    student["student_id"],
                    credit_amount,
                )

    return {
        "room_id": room_id,
        "wallet_id": wallet_id,
        "president": president,
        "treasurer": treasurer,
        "s1": s1,
        "s2": s2,
        "s3": s3,
        "s4": s4,
        "bills": bills,
    }


@patch("services.finance.payment_events.ActionService.notify_payments_confirmed", new_callable=AsyncMock)
async def test_phase5_scenario1_and_2_partial_pay_with_credit_attachment_and_history_search(
    _mock_notify, client, db_pool, clean_database
):
    """โจทย์ 1 + โจทย์ 2: เลขที่ 1 ค้าง 250 เครดิต 50 จ่าย 75 + แนบรูป → เหลือ 125 · ค้นจากประวัติแล้วเปิดรูปได้ตรงคน."""
    env = await _seed_phase5_room(db_pool)
    room_id = env["room_id"]
    treasurer = env["treasurer"]
    s1 = env["s1"]

    idem_key = uuid.uuid4().hex
    payload = {
        "idempotency_key": idem_key,
        "student_id": s1["student_id"],
        "amount_received": "75.00",
        "use_credit": True,
        "excess_action": "credit",
        "bill_selection": "auto",
        "bill_ids": [],
        "wallet_account_id": env["wallet_id"],
        "receiver_name": treasurer["name"],
        "payer_name": s1["name"],
        "expected_outstanding": "250.00",
    }

    # 1) รับเงิน 75 บาท + ใช้เครดิต 50 บาท → ตัดบิล 125 บาท · ค้างเหลือ 125 บาท
    res = client.post(
        f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
        headers=treasurer["headers"],
        json=payload,
    )
    assert res.status_code == 200, res.text
    ev = res.json()
    assert ev["amount_received"] == "75.00"
    assert ev["credit_used"] == "50.00"
    assert ev["total_applied"] == "125.00"
    assert ev["receipt_no"]
    assert ev["reused"] is False
    event_id = ev["event_id"]
    receipt_no = ev["receipt_no"]

    # 2) ส่งซ้ำด้วย idempotency_key เดิม → ไม่รับซ้ำ
    res_dup = client.post(
        f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
        headers=treasurer["headers"],
        json=payload,
    )
    assert res_dup.status_code == 200, res_dup.text
    assert res_dup.json()["reused"] is True
    assert res_dup.json()["event_id"] == event_id

    # Deep DB verification: กระเป๋าเพิ่ม 75 (ไม่ใช่ 125) · บิลเหลือ 125 · เครดิตเหลือ 0
    async with db_pool.acquire() as conn:
        wallet_bal = await conn.fetchval(
            "SELECT balance FROM finance_accounts WHERE id = $1", env["wallet_id"]
        )
        paid_amt = await conn.fetchval(
            "SELECT paid_amount FROM student_payments WHERE id = $1", env["bills"]["s1"]
        )
        credit_bal = await conn.fetchval(
            """
            SELECT balance_after FROM student_credits
            WHERE room_id = $1 AND student_id = $2
            ORDER BY id DESC LIMIT 1
            """,
            room_id,
            s1["student_id"],
        )
    assert float(wallet_bal) == pytest.approx(75.0)
    assert float(paid_amt) == pytest.approx(125.0)
    assert float(credit_bal) == pytest.approx(0.0)

    # 3) แนบสลิปรูปภาพเข้า payment_event นี้
    up = client.post(
        f"/api/classroom/{room_id}/finance/attachments/payment_event/{event_id}?target_type=room",
        headers=treasurer["headers"],
        files=[("files", ("slip-s1.png", _png_bytes(), "image/png"))],
    )
    assert up.status_code == 200, up.text
    uploaded = up.json()["items"][0]
    assert uploaded["file_kind"] == "image"

    # 4) โจทย์ 2: กลับจากหน้าแรก → ค้นใน payment-history ด้วย has_attachments=true และ q=receipt_no
    hist = client.get(
        f"/api/classroom/{room_id}/finance/payment-history?target_type=room&has_attachments=true&q={receipt_no}",
        headers=treasurer["headers"],
    )
    assert hist.status_code == 200, hist.text
    items = hist.json()["items"]
    assert len(items) == 1
    assert items[0]["id"] == event_id
    assert items[0]["attachment_count"] == 1
    assert items[0]["event"]["student_id"] == s1["student_id"]

    # เปิดดูไฟล์ผ่าน list + signed URL → 200 OK image/webp
    att_list = client.get(
        f"/api/classroom/{room_id}/finance/attachments/payment_event/{event_id}?target_type=room&include_related=true",
        headers=treasurer["headers"],
    )
    assert att_list.status_code == 200
    assert len(att_list.json()["items"]) == 1
    img_res = client.get(att_list.json()["items"][0]["url"])
    assert img_res.status_code == 200
    assert img_res.headers["content-type"] == "image/webp"


@patch("services.finance.bulk_receive.ActionService.notify_payments_confirmed", new_callable=AsyncMock)
async def test_phase5_scenario3_bulk_receive_four_students_exact_math(
    _mock_notify, client, db_pool, clean_database
):
    """โจทย์ 3: 4 คนค้าง 250/170/150/200 เครดิต 50/100/0/0 จ่ายพอดีรอบเดียว → เงินสดเข้า 620 · เครดิตใช้ 150 · ค้างเหลือ 0."""
    env = await _seed_phase5_room(db_pool)
    room_id = env["room_id"]
    treasurer = env["treasurer"]

    res = client.post(
        f"/api/classroom/{room_id}/finance/payment-events/bulk?target_type=room",
        headers=treasurer["headers"],
        json={
            "idempotency_key": uuid.uuid4().hex,
            "reference_no": f"BULK-P5-{uuid.uuid4().hex[:8]}",
            "wallet_account_id": env["wallet_id"],
            "receiver_name": treasurer["name"],
            "items": [
                {"student_id": env["s1"]["student_id"], "amount_received": "200.00", "use_credit": True, "excess_action": "none"},
                {"student_id": env["s2"]["student_id"], "amount_received": "70.00", "use_credit": True, "excess_action": "none"},
                {"student_id": env["s3"]["student_id"], "amount_received": "150.00", "use_credit": True, "excess_action": "none"},
                {"student_id": env["s4"]["student_id"], "amount_received": "200.00", "use_credit": True, "excess_action": "none"},
            ],
        },
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["total_amount_received"] == "620.00"
    assert len(body["events"]) == 4

    total_credit_used = sum(float(e["event"]["credit_used"]) for e in body["events"])
    total_applied = sum(float(e["event"]["total_applied"]) for e in body["events"])
    assert total_credit_used == pytest.approx(150.0)
    assert total_applied == pytest.approx(770.0)

    # ตรวจ dashboard/ownership API: เงินห้อง = 620.00, ลูกหนี้ = 0.00 (ตรงทุกสตางค์)
    own = client.get(
        f"/api/classroom/{room_id}/finance/dashboard/ownership?target_type=room",
        headers=treasurer["headers"],
    )
    assert own.status_code == 200, own.text
    own_body = own.json()
    assert float(own_body["total_cash"]) == pytest.approx(620.0)
    assert float(own_body["receivable_total"]) == pytest.approx(0.0)

    # Deep DB check
    async with db_pool.acquire() as conn:
        wallet_bal = await conn.fetchval(
            "SELECT balance FROM finance_accounts WHERE id = $1", env["wallet_id"]
        )
        unpaid_count = await conn.fetchval(
            """
            SELECT COUNT(*) FROM student_payments sp
            JOIN fee_collections fc ON fc.id = sp.collection_id
            WHERE fc.room_id = $1 AND sp.status != 'paid'
            """,
            room_id,
        )
    assert float(wallet_bal) == pytest.approx(620.0)
    assert unpaid_count == 0


async def test_phase5_scenario4_tomorrow_activity_visible_on_home_and_confirmed_not_attended(
    client, db_pool, clean_database
):
    """โจทย์ 4: กิจกรรมวันพรุ่งนี้โผล่บน /home/summary และ /activities · สมัครแล้วสถานะคือ confirmed ไม่ใช่ attended."""
    env = await _seed_phase5_room(db_pool)
    room_id = env["room_id"]
    president = env["president"]
    s1 = env["s1"]
    tomorrow = (datetime.now(BANGKOK_TZ).date() + timedelta(days=1)).isoformat()

    with patch("services.action_service.ActionService.notify_new_activity", new_callable=AsyncMock):
        created = client.post(
            f"/api/classroom/{room_id}/activities?target_type=room",
            headers=president["headers"],
            json={
                "title": "จิตอาสาจัดห้องสมุดพรุ่งนี้",
                "description": "เจอกันหน้าห้องสมุด 08:30 น.",
                "activity_date": tomorrow,
                "base_hours": 2.0,
                "status": "upcoming",
                "category": "volunteer",
                "participants": [],
                "user_name": president["name"],
            },
        )
    assert created.status_code == 200, created.text

    # 1) นักเรียนเปิดหน้าแรก (/home/summary) → เห็นกิจกรรมวันพรุ่งนี้
    home = client.get(
        f"/api/classroom/{room_id}/home/summary?target_type=room",
        headers=s1["headers"],
    )
    assert home.status_code == 200, home.text
    activities = home.json()["activities"]
    assert any(a["title"] == "จิตอาสาจัดห้องสมุดพรุ่งนี้" and a["activity_date"] == tomorrow for a in activities)
    activity_id = next(a["id"] for a in activities if a["title"] == "จิตอาสาจัดห้องสมุดพรุ่งนี้")

    # 2) เพิ่มผู้เข้าร่วม (สมัครเข้าร่วม) → DB ต้องเป็น status='confirmed' (ไม่ถือว่า attended / เช็กชื่อแล้ว)
    added = client.post(
        f"/api/classroom/{room_id}/activities/{activity_id}/participants?target_type=room",
        headers=president["headers"],
        json={
            "student_no": s1["student_no"],
            "user_name": president["name"],
            "role_type": "participant",
            "status": "confirmed",
        },
    )
    assert added.status_code == 200, added.text

    async with db_pool.acquire() as conn:
        status = await conn.fetchval(
            """
            SELECT status FROM activity_participants
            WHERE activity_id = $1 AND student_id = $2 AND deleted_at IS NULL
            """,
            activity_id,
            s1["student_id"],
        )
    assert status == "confirmed"


@patch("services.finance.payment_events.ActionService.notify_payments_confirmed", new_callable=AsyncMock)
async def test_phase5_scenario5_student_reads_own_debts_and_room_transparency_but_cannot_write(
    _mock_notify, client, db_pool, clean_database
):
    """โจทย์ 5: นักเรียนดูยอดค้างของตัวเอง + ประวัติรับเงิน/ใบเสร็จ/รูปห้องได้ แต่ถูกปฏิเสธ 403 เมื่อพยายามเขียนหรือลบ."""
    env = await _seed_phase5_room(db_pool)
    room_id = env["room_id"]
    treasurer = env["treasurer"]
    s1 = env["s1"]
    s2 = env["s2"]

    # เหรัญญิกรับเงินให้ s1 พร้อมแนบรูปหลักฐาน
    pay = client.post(
        f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
        headers=treasurer["headers"],
        json={
            "idempotency_key": uuid.uuid4().hex,
            "student_id": s1["student_id"],
            "amount_received": "100.00",
            "use_credit": True,
            "excess_action": "credit",
            "bill_selection": "auto",
            "bill_ids": [],
            "wallet_account_id": env["wallet_id"],
            "receiver_name": treasurer["name"],
            "payer_name": s1["name"],
        },
    )
    assert pay.status_code == 200, pay.text
    event_id = pay.json()["event_id"]

    up = client.post(
        f"/api/classroom/{room_id}/finance/attachments/payment_event/{event_id}?target_type=room",
        headers=treasurer["headers"],
        files=[("files", ("receipt-slip.png", _png_bytes(), "image/png"))],
    )
    assert up.status_code == 200, up.text
    attachment_id = up.json()["items"][0]["id"]

    # 1) s1 ดูบิลของตัวเอง (/finance/me/debts) → เหลือค้าง 100 (250 - 50 เครดิต - 100 เงินสด)
    me_debts = client.get(
        f"/api/classroom/{room_id}/finance/me/debts?target_type=room",
        headers=s1["headers"],
    )
    assert me_debts.status_code == 200, me_debts.text
    assert float(me_debts.json()["total_pending_amount"]) == pytest.approx(100.0)

    # 2) ความโปร่งใสทั้งห้อง: s2 (นักเรียนทั่วไปอีกคน) อ่านประวัติรับเงิน + สลิปหลักฐานได้
    hist_s2 = client.get(
        f"/api/classroom/{room_id}/finance/payment-history?target_type=room",
        headers=s2["headers"],
    )
    assert hist_s2.status_code == 200, hist_s2.text
    assert len(hist_s2.json()["items"]) == 1

    att_s2 = client.get(
        f"/api/classroom/{room_id}/finance/attachments/payment_event/{event_id}?target_type=room",
        headers=s2["headers"],
    )
    assert att_s2.status_code == 200, att_s2.text
    assert len(att_s2.json()["items"]) == 1

    # 3) นักเรียนทั่วไปต้องถูกบล็อก 403 เมื่อพยายามรับเงิน แนบไฟล์ ลบไฟล์ หรือยกเลิกรายการ
    assert client.post(
        f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
        headers=s2["headers"],
        json={
            "idempotency_key": uuid.uuid4().hex,
            "student_id": s2["student_id"],
            "amount_received": "10.00",
            "use_credit": False,
            "excess_action": "none",
            "bill_selection": "auto",
            "bill_ids": [],
            "wallet_account_id": env["wallet_id"],
            "receiver_name": s2["name"],
        },
    ).status_code == 403

    assert client.post(
        f"/api/classroom/{room_id}/finance/attachments/payment_event/{event_id}?target_type=room",
        headers=s2["headers"],
        files=[("files", ("fake.png", _png_bytes(), "image/png"))],
    ).status_code == 403

    assert client.delete(
        f"/api/classroom/{room_id}/finance/attachments/{attachment_id}?target_type=room",
        headers=s2["headers"],
    ).status_code == 403

    assert client.post(
        f"/api/classroom/{room_id}/finance/payment-events/{event_id}/void?target_type=room",
        headers=s2["headers"],
        json={"reason": "ลองยกเลิกเอง"},
    ).status_code == 403
