"""🧪 SyncRoom v2 Phase 2 Acceptance Suite — ครบทั้ง 14 กรณีจาก SyncRoom-Phases.md
+ Phase 2A/2C invariants:
  - Case 1: เปิดฟอร์ม (preview 250 / credit 50 → แนะนำ 200, ไม่มี DB mutation)
  - Case 2: ปิดเครดิต (250 / credit 50, use_credit=False, cash 250 → ค้าง 0, เครดิต 50, กระเป๋า +250)
  - Case 3: จ่ายบางส่วน (250 / credit 50, cash 75 → applied 125, ค้าง 125, เครดิต 0, กระเป๋า +75)
  - Case 4: จ่ายต่อจากแถวก่อน (125 / credit 0, cash 150 → ค้าง 0, เครดิตใหม่ 25, กระเป๋า +150, DEP)
  - Case 5: จ่ายเกิน cash-first (250 / credit 50, cash 230 → ค้าง 0, credit_used 20, credit_after 30, กระเป๋า +230)
  - Case 6: ยกเลิกแถวก่อนทันที (void event Case 5 → ค้างกลับ 250, เครดิตกลับ 50, กระเป๋าลด 230, ประวัติยังอยู่)
  - Case 7: ใช้เครดิตล้วน (250 / credit 350, cash 0, wallet=None → ค้าง 0, เครดิต 100, ไม่เกิดเงินเข้า/REC)
  - Case 8: ไม่มีเครดิต (150 / credit 0, cash 150 → ค้าง 0, กระเป๋า +150)
  - Case 9: คนละบิล (2 บิล 150 & 100, credit 50, manual บิล 150, cash 100 → บิล 150 ปิด, บิล 100 คง 100)
  - Case 10: ทศนิยม (250.75 / credit 50.99, cash 199.76 → ค้าง 0 เป๊ะ ไม่มีเศษสตางค์คลาดเคลื่อน)
  - Case 11: รับทั้งสี่คน (bulk 250/50, 170/100, 150/0, 200/0 → cash 620, credit 150, ค้าง 0 ทุกคน)
  - Case 12: กดซ้ำ/เน็ตหลุด + payload mismatch (replay เดิม 200 reused=True; payload ต่าง → 409)
  - Case 13: โอนภายใน + idempotency (โอน 100 → ต้นทาง -100, ปลายทาง +100, รวมห้องคงเดิม, replay reused=True)
  - Case 14: ปิดงวดแล้ว (monthly report final → ปฏิเสธรับเงิน/ยกเลิก/โอน/ธุรกรรมด้วย 409; void RPT เปิดงวดใหม่ได้)
  - Extra 2A/2C: optimistic lock (expected_outstanding stale → 409), revert v2 child guard (409),
                 written_off_amount consistency ใน get_all_debtors & credits apply
"""
import random
import uuid
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import AsyncMock, patch

import pytest

from services.finance.constants import BUDDHIST_ERA_OFFSET, THAI_TZ

pytestmark = pytest.mark.asyncio


async def _seed_room_basics(pool, room_id: int) -> dict:
    """สร้างกระเป๋าหลัก + กระเป๋าสำรอง + ผู้รับเงิน + หมวดหมู่สำหรับห้องทดสอบ"""
    async with pool.acquire() as conn:
        wallet_id = await conn.fetchval(
            """INSERT INTO finance_accounts (room_id, account_name, balance, account_kind, is_primary)
               VALUES ($1, 'กระเป๋าเงินสดห้อง', 1000.00, 'cash', TRUE) RETURNING id""",
            room_id,
        )
        bank_id = await conn.fetchval(
            """INSERT INTO finance_accounts (room_id, account_name, balance, account_kind, is_primary)
               VALUES ($1, 'บัญชีธนาคารห้อง', 500.00, 'transfer', FALSE) RETURNING id""",
            room_id,
        )
        receiver_id = await conn.fetchval(
            """INSERT INTO finance_people (room_id, person_type, display_name, roles, is_active)
               VALUES ($1, 'teacher', 'ครูเหรัญญิก', ARRAY['receive','pay','approve']::text[], TRUE)
               RETURNING id""",
            room_id,
        )
        income_cat_id = await conn.fetchval(
            """INSERT INTO finance_categories (room_id, category_name, category_type)
               VALUES ($1, 'รายรับทั่วไป', 'income') RETURNING id""",
            room_id,
        )
        await conn.execute(
            """INSERT INTO finance_settings (room_id, default_receiver_person_id, default_wallet_account_id, require_receiver)
               VALUES ($1, $2, $3, TRUE)
               ON CONFLICT (room_id) DO UPDATE
               SET default_receiver_person_id = EXCLUDED.default_receiver_person_id,
                   default_wallet_account_id = EXCLUDED.default_wallet_account_id""",
            room_id, receiver_id, wallet_id,
        )
    return {
        "wallet_id": wallet_id,
        "bank_id": bank_id,
        "receiver_id": receiver_id,
        "income_cat_id": income_cat_id,
    }


async def _add_student(pool, room_id: int, student_no: int, name: str) -> int:
    discord_id = random.randint(10_000_000, 99_999_999)
    async with pool.acquire() as conn:
        uid = await conn.fetchval(
            """INSERT INTO users (first_name, last_name, username, discord_id)
               VALUES ($1, 'ทดสอบ', $2, $3) RETURNING id""",
            name, f"s_{uuid.uuid4().hex[:10]}", discord_id,
        )
        sid = await conn.fetchval(
            """INSERT INTO students (room_id, user_id, student_no, status)
               VALUES ($1, $2, $3, 'active') RETURNING id""",
            room_id, uid, student_no,
        )
    return sid


def _create_bill(client, room_id: int, headers: dict, title: str, amount: float, student_ids: list[int], due: str = "2026-12-30"):
    with patch("services.action_service.ActionService.notify_new_collection", new=AsyncMock()):
        res = client.post(
            f"/api/classroom/{room_id}/finance/collections?target_type=room",
            json={
                "title": title,
                "amount": amount,
                "due_date": due,
                "student_ids": student_ids,
                "user_name": "ครูเหรัญญิก",
            },
            headers=headers,
        )
    assert res.status_code == 200, res.text


def _top_up_credit(client, room_id: int, headers: dict, student_id: int, amount: float, wallet_id: int):
    res = client.post(
        f"/api/classroom/{room_id}/finance/credits?target_type=room",
        json={
            "student_id": student_id,
            "amount": amount,
            "paid_to_account_id": wallet_id,
            "user_name": "ครูเหรัญญิก",
            "idempotency_key": f"topup-{uuid.uuid4().hex[:16]}",
        },
        headers=headers,
    )
    assert res.status_code == 200, res.text
    return res.json()


async def _wallet_balance(pool, account_id: int) -> float:
    async with pool.acquire() as conn:
        val = await conn.fetchval("SELECT balance FROM finance_accounts WHERE id = $1", account_id)
    return round(float(val or 0), 2)


async def _credit_balance(pool, room_id: int, student_id: int) -> float:
    async with pool.acquire() as conn:
        val = await conn.fetchval(
            """SELECT balance_after FROM student_credits
               WHERE room_id = $1 AND student_id = $2 AND deleted_at IS NULL
               ORDER BY id DESC LIMIT 1""",
            room_id, student_id,
        )
    return round(float(val or 0), 2)


async def _payment_ids_for_student(pool, room_id: int, student_id: int) -> list[dict]:
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """SELECT SP.id, FC.title, FC.amount, SP.paid_amount,
                      COALESCE(SP.written_off_amount, 0) AS written_off_amount, SP.status
               FROM student_payments SP
               JOIN fee_collections FC ON FC.id = SP.collection_id
               WHERE SP.student_id = $1 AND FC.room_id = $2
               ORDER BY FC.due_date ASC NULLS LAST, FC.id ASC""",
            student_id, room_id,
        )
    return [dict(r) for r in rows]


# ─────────────────────────────────────────────────────────────────────────────
# Cases 1–4: เปิดฟอร์ม → ปิดเครดิต → จ่ายบางส่วน → จ่ายต่อเกินเป็นเครดิต
# ─────────────────────────────────────────────────────────────────────────────
async def test_cases_1_to_4_preview_credit_optout_partial_and_followup_excess(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    ctx = await _seed_room_basics(db_pool, room_id)

    # Case 1: เปิดฟอร์ม (ค้าง 250 เครดิต 50 → preview แนะนำ 200, ไม่เขียน DB)
    s1 = await _add_student(db_pool, room_id, 21, "หนึ่ง")
    _create_bill(client, room_id, admin_headers, "ค่าห้อง", 250.00, [s1])
    _top_up_credit(client, room_id, admin_headers, s1, 50.00, ctx["wallet_id"])
    bal_before = await _wallet_balance(db_pool, ctx["wallet_id"])

    prev = client.post(
        f"/api/classroom/{room_id}/finance/payment-events/preview?target_type=room",
        json={
            "student_id": s1,
            "amount_received": "200.00",
            "use_credit": True,
            "excess_action": "credit",
            "bill_selection": "auto",
        },
        headers=admin_headers,
    )
    assert prev.status_code == 200, prev.text
    p = prev.json()
    assert p["total_applied"] == "250.00"
    assert p["credit_used"] == "50.00"
    assert p["credit_added"] == "0.00"
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == bal_before  # ยังไม่มีรายการเกิดขึ้น

    # Case 2: ปิดเครดิต (ค้าง 250 เครดิต 50, use_credit=False, รับ 250 → บิลครบ เครดิตเหลือ 50 กระเป๋า +250)
    s2 = await _add_student(db_pool, room_id, 22, "สอง")
    _create_bill(client, room_id, admin_headers, "ค่าห้อง", 250.00, [s2])
    _top_up_credit(client, room_id, admin_headers, s2, 50.00, ctx["wallet_id"])
    w2_before = await _wallet_balance(db_pool, ctx["wallet_id"])

    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        r2 = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"case2-{uuid.uuid4().hex[:16]}",
                "student_id": s2,
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "250.00",
                "use_credit": False,
                "excess_action": "credit",
                "bill_selection": "auto",
            },
            headers=admin_headers,
        )
    assert r2.status_code == 200, r2.text
    assert r2.json()["credit_used"] == "0.00"
    assert r2.json()["total_applied"] == "250.00"
    assert await _credit_balance(db_pool, room_id, s2) == 50.00
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w2_before + 250.00, 2)

    # Case 3: จ่ายบางส่วน (ค้าง 250 เครดิต 50, รับ 75 → ตัดบิล 125 ค้าง 125 เครดิต 0 กระเป๋า +75)
    w3_before = await _wallet_balance(db_pool, ctx["wallet_id"])
    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        r3 = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"case3-{uuid.uuid4().hex[:16]}",
                "student_id": s1,
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "75.00",
                "use_credit": True,
                "excess_action": "credit",
                "bill_selection": "auto",
            },
            headers=admin_headers,
        )
    assert r3.status_code == 200, r3.text
    d3 = r3.json()
    assert d3["total_applied"] == "125.00"
    assert d3["credit_used"] == "50.00"
    assert d3["credit_added"] == "0.00"
    assert await _credit_balance(db_pool, room_id, s1) == 0.00
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w3_before + 75.00, 2)
    bills_s1 = await _payment_ids_for_student(db_pool, room_id, s1)
    assert round(float(bills_s1[0]["amount"]) - float(bills_s1[0]["paid_amount"]), 2) == 125.00

    # Case 4: จ่ายต่อจากแถวก่อน (ค้าง 125 เครดิต 0, รับ 150 → ค้าง 0 เครดิตใหม่ 25 กระเป๋า +150 + DEP)
    w4_before = await _wallet_balance(db_pool, ctx["wallet_id"])
    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        r4 = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"case4-{uuid.uuid4().hex[:16]}",
                "student_id": s1,
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "150.00",
                "use_credit": True,
                "excess_action": "credit",
                "bill_selection": "auto",
            },
            headers=admin_headers,
        )
    assert r4.status_code == 200, r4.text
    d4 = r4.json()
    assert d4["total_applied"] == "125.00"
    assert d4["credit_added"] == "25.00"
    assert d4["deposit_no"] is not None
    assert await _credit_balance(db_pool, room_id, s1) == 25.00
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w4_before + 150.00, 2)
    bills_s1_after = await _payment_ids_for_student(db_pool, room_id, s1)
    assert bills_s1_after[0]["status"] == "paid"


# ─────────────────────────────────────────────────────────────────────────────
# Cases 5 & 6: จ่ายเกิน cash-first + ยกเลิกทันที (คืนบิล/เครดิต/กระเป๋าครบ)
# ─────────────────────────────────────────────────────────────────────────────
async def test_cases_5_and_6_overpay_cash_first_and_immediate_void(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    ctx = await _seed_room_basics(db_pool, room_id)
    s = await _add_student(db_pool, room_id, 5, "ห้า")
    _create_bill(client, room_id, admin_headers, "ค่าห้อง", 250.00, [s])
    _top_up_credit(client, room_id, admin_headers, s, 50.00, ctx["wallet_id"])
    w_before = await _wallet_balance(db_pool, ctx["wallet_id"])

    # Case 5: ค้าง 250 เครดิต 50 รับ 230 → cash-first: cash 230 + credit_used 20 → เครดิตหลังรับ 30, กระเป๋า +230
    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        r5 = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"case5-{uuid.uuid4().hex[:16]}",
                "student_id": s,
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "230.00",
                "use_credit": True,
                "excess_action": "credit",
                "bill_selection": "auto",
            },
            headers=admin_headers,
        )
    assert r5.status_code == 200, r5.text
    d5 = r5.json()
    assert d5["total_applied"] == "250.00"
    assert d5["credit_used"] == "20.00"
    assert d5["credit_added"] == "0.00"
    assert await _credit_balance(db_pool, room_id, s) == 30.00
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w_before + 230.00, 2)

    # Guard (2C): ห้ามลบ child transaction ของ payment event ผ่าน DELETE /finance/transactions/{id}
    async with db_pool.acquire() as conn:
        child_tx_id = await conn.fetchval(
            "SELECT id FROM finance_transactions WHERE payment_event_id = $1 AND deleted_at IS NULL LIMIT 1",
            d5["event_id"],
        )
    assert child_tx_id is not None
    bad_del = client.delete(
        f"/api/classroom/{room_id}/finance/transactions/{child_tx_id}?target_type=room",
        headers=admin_headers,
    )
    assert bad_del.status_code == 409, bad_del.text

    # Case 6: ยกเลิกแถวก่อนทันที → ค้างกลับเป็น 250, เครดิตกลับเป็น 50, กระเป๋าลด 230, ประวัติยังอยู่
    r6 = client.post(
        f"/api/classroom/{room_id}/finance/payment-events/{d5['event_id']}/void?target_type=room",
        json={"reason": "บันทึกผิดคน"},
        headers=admin_headers,
    )
    assert r6.status_code == 200, r6.text
    assert await _credit_balance(db_pool, room_id, s) == 50.00
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == w_before
    bills = await _payment_ids_for_student(db_pool, room_id, s)
    assert bills[0]["status"] == "pending"
    assert round(float(bills[0]["paid_amount"]), 2) == 0.00

    # ประวัติ event ยังอยู่ (ไม่ hard delete) และติดสถานะ voided
    ev_detail = client.get(
        f"/api/classroom/{room_id}/finance/payment-events/{d5['event_id']}?target_type=room",
        headers=admin_headers,
    )
    assert ev_detail.status_code == 200
    assert ev_detail.json()["status"] == "voided"


# ─────────────────────────────────────────────────────────────────────────────
# Cases 7, 8, 9, 10: เครดิตล้วน (wallet=None) / ไม่มีเครดิต / คนละบิล / ทศนิยม
# ─────────────────────────────────────────────────────────────────────────────
async def test_cases_7_to_10_credit_only_no_credit_manual_bill_and_decimals(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    ctx = await _seed_room_basics(db_pool, room_id)

    # Case 7: ใช้เครดิตล้วน (ค้าง 250 เครดิต 350, cash=0, wallet_account_id=None → ค้าง 0, เครดิต 100, ไม่มี REC)
    s7 = await _add_student(db_pool, room_id, 7, "เจ็ด")
    _create_bill(client, room_id, admin_headers, "ค่าห้อง", 250.00, [s7])
    _top_up_credit(client, room_id, admin_headers, s7, 350.00, ctx["wallet_id"])
    w7_before = await _wallet_balance(db_pool, ctx["wallet_id"])

    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        r7 = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"case7-{uuid.uuid4().hex[:16]}",
                "student_id": s7,
                "wallet_account_id": None,  # ซ่อนกระเป๋าเมื่อรับจริงเป็น 0
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "0.00",
                "use_credit": True,
                "excess_action": "credit",
                "bill_selection": "auto",
            },
            headers=admin_headers,
        )
    assert r7.status_code == 200, r7.text
    d7 = r7.json()
    assert d7["receipt_no"] is None
    assert d7["deposit_no"] is None
    assert d7["credit_used"] == "250.00"
    assert await _credit_balance(db_pool, room_id, s7) == 100.00
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == w7_before  # ไม่สร้างเงินเข้าเพิ่ม

    # Case 8: ไม่มีเครดิต (ค้าง 150 เครดิต 0, รับ 150)
    s8 = await _add_student(db_pool, room_id, 8, "แปด")
    _create_bill(client, room_id, admin_headers, "ค่าเอกสาร", 150.00, [s8])
    w8_before = await _wallet_balance(db_pool, ctx["wallet_id"])

    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        r8 = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"case8-{uuid.uuid4().hex[:16]}",
                "student_id": s8,
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "150.00",
                "use_credit": False,
                "excess_action": "credit",
                "bill_selection": "auto",
            },
            headers=admin_headers,
        )
    assert r8.status_code == 200, r8.text
    assert r8.json()["receipt_no"] is not None
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w8_before + 150.00, 2)

    # Case 9: คนละบิล (2 บิล 150 และ 100, เครดิต 50 → manual เฉพาะบิล 150 รับ 100 → บิล 150 ปิด, บิล 100 คง 100)
    s9 = await _add_student(db_pool, room_id, 9, "เก้า")
    _create_bill(client, room_id, admin_headers, "บิล 150", 150.00, [s9], due="2026-12-20")
    _create_bill(client, room_id, admin_headers, "บิล 100", 100.00, [s9], due="2026-12-25")
    _top_up_credit(client, room_id, admin_headers, s9, 50.00, ctx["wallet_id"])
    bills_s9 = await _payment_ids_for_student(db_pool, room_id, s9)
    bill_150_id = next(b["id"] for b in bills_s9 if b["title"] == "บิล 150")

    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        r9 = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"case9-{uuid.uuid4().hex[:16]}",
                "student_id": s9,
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "100.00",
                "use_credit": True,
                "excess_action": "credit",
                "bill_selection": "manual",
                "bill_ids": [bill_150_id],
            },
            headers=admin_headers,
        )
    assert r9.status_code == 200, r9.text
    bills_s9_after = {b["title"]: b for b in await _payment_ids_for_student(db_pool, room_id, s9)}
    assert bills_s9_after["บิล 150"]["status"] == "paid"
    assert bills_s9_after["บิล 100"]["status"] == "pending"
    assert round(float(bills_s9_after["บิล 100"]["paid_amount"]), 2) == 0.00
    assert await _credit_balance(db_pool, room_id, s9) == 0.00

    # Case 10: ทศนิยม (ค้าง 250.75 เครดิต 50.99, รับยอดพอดี 199.76 → ค้าง 0 เป๊ะ)
    s10 = await _add_student(db_pool, room_id, 10, "สิบ")
    _create_bill(client, room_id, admin_headers, "ค่าทศนิยม", 250.75, [s10])
    _top_up_credit(client, room_id, admin_headers, s10, 50.99, ctx["wallet_id"])
    w10_before = await _wallet_balance(db_pool, ctx["wallet_id"])

    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        r10 = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"case10-{uuid.uuid4().hex[:16]}",
                "student_id": s10,
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "199.76",
                "use_credit": True,
                "excess_action": "credit",
                "bill_selection": "auto",
            },
            headers=admin_headers,
        )
    assert r10.status_code == 200, r10.text
    d10 = r10.json()
    assert d10["amount_received"] == "199.76"
    assert d10["credit_used"] == "50.99"
    assert d10["total_applied"] == "250.75"
    assert await _credit_balance(db_pool, room_id, s10) == 0.00
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w10_before + 199.76, 2)


# ─────────────────────────────────────────────────────────────────────────────
# Case 11: รับทั้งสี่คน (bulk: 250/50, 170/100, 150/0, 200/0 → เงินเข้า 620, เครดิต 150, ค้าง 0)
# ─────────────────────────────────────────────────────────────────────────────
async def test_case_11_bulk_four_students_exact_totals(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    ctx = await _seed_room_basics(db_pool, room_id)

    specs = [
        (31, "คนหนึ่ง", 250.00, 50.00, "200.00"),
        (32, "คนสอง", 170.00, 100.00, "70.00"),
        (33, "คนสาม", 150.00, 0.00, "150.00"),
        (34, "คนสี่", 200.00, 0.00, "200.00"),
    ]
    items = []
    student_ids = []
    for no, name, bill_amt, cred_amt, cash_str in specs:
        sid = await _add_student(db_pool, room_id, no, name)
        student_ids.append(sid)
        _create_bill(client, room_id, admin_headers, f"บิล-{no}", bill_amt, [sid])
        if cred_amt > 0:
            _top_up_credit(client, room_id, admin_headers, sid, cred_amt, ctx["wallet_id"])
        items.append({
            "student_id": sid,
            "amount_received": cash_str,
            "use_credit": True,
            "excess_action": "none",
        })

    w_before = await _wallet_balance(db_pool, ctx["wallet_id"])
    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        res = client.post(
            f"/api/classroom/{room_id}/finance/payment-events/bulk?target_type=room",
            json={
                "idempotency_key": f"bulk11-{uuid.uuid4().hex[:16]}",
                "reference_no": f"BULK-{uuid.uuid4().hex[:8].upper()}",
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "receiver_name": "ครูเหรัญญิก",
                "items": items,
            },
            headers=admin_headers,
        )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["total_amount_received"] == "620.00"
    total_credit = sum(Decimal(e["event"]["credit_used"]) for e in body["events"])
    assert total_credit == Decimal("150.00")
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w_before + 620.00, 2)
    for sid in student_ids:
        bills = await _payment_ids_for_student(db_pool, room_id, sid)
        assert all(b["status"] == "paid" for b in bills)


# ─────────────────────────────────────────────────────────────────────────────
# Case 12 + Optimistic Lock: idempotency replay, payload mismatch (409), stale expected_outstanding (409)
# ─────────────────────────────────────────────────────────────────────────────
async def test_case_12_idempotency_replay_mismatch_and_optimistic_lock(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    ctx = await _seed_room_basics(db_pool, room_id)
    s = await _add_student(db_pool, room_id, 12, "สิบสอง")
    _create_bill(client, room_id, admin_headers, "ค่าเสื้อ", 300.00, [s])
    w_before = await _wallet_balance(db_pool, ctx["wallet_id"])

    idem_key = f"idem12-{uuid.uuid4().hex[:16]}"
    payload = {
        "idempotency_key": idem_key,
        "student_id": s,
        "wallet_account_id": ctx["wallet_id"],
        "receiver_person_id": ctx["receiver_id"],
        "amount_received": "100.00",
        "use_credit": False,
        "excess_action": "credit",
        "bill_selection": "auto",
        "expected_outstanding": "300.00",
    }

    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        first = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json=payload, headers=admin_headers,
        )
        replay = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json=payload, headers=admin_headers,
        )
    assert first.status_code == 200, first.text
    assert replay.status_code == 200, replay.text
    assert replay.json()["reused"] is True
    assert replay.json()["receipt_no"] == first.json()["receipt_no"]
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w_before + 100.00, 2)

    # ส่งคีย์เดิมแต่เปลี่ยนยอดเงิน → 409 Conflict!
    mismatch = client.post(
        f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
        json={**payload, "amount_received": "200.00"},
        headers=admin_headers,
    )
    assert mismatch.status_code == 409, mismatch.text

    # Optimistic lock: หน้าจอที่สองยังนึกว่ายอดค้าง 300.00 (จริง ๆ เหลือ 200.00 แล้ว) → 409 Conflict!
    stale = client.post(
        f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
        json={
            **payload,
            "idempotency_key": f"stale12-{uuid.uuid4().hex[:16]}",
            "expected_outstanding": "300.00",
        },
        headers=admin_headers,
    )
    assert stale.status_code == 409, stale.text
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w_before + 100.00, 2)


# ─────────────────────────────────────────────────────────────────────────────
# Case 13: โอนภายใน + idempotency + คืน tx_from_id
# ─────────────────────────────────────────────────────────────────────────────
async def test_case_13_internal_transfer_and_idempotency(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    ctx = await _seed_room_basics(db_pool, room_id)
    from_before = await _wallet_balance(db_pool, ctx["wallet_id"])
    to_before = await _wallet_balance(db_pool, ctx["bank_id"])

    transfer_key = f"xfer13-{uuid.uuid4().hex[:16]}"
    body = {
        "from_account_id": ctx["wallet_id"],
        "to_account_id": ctx["bank_id"],
        "amount": 100.0,
        "description": "นำเงินฝากธนาคาร",
        "user_name": "ครูเหรัญญิก",
        "idempotency_key": transfer_key,
    }
    r1 = client.post(
        f"/api/classroom/{room_id}/finance/transfer?target_type=room",
        json=body, headers=admin_headers,
    )
    assert r1.status_code == 200, r1.text
    d1 = r1.json()
    assert d1["tx_from_id"] is not None
    assert d1["tx_to_id"] is not None
    assert d1["reused"] is False

    # Replay ด้วยคีย์เดิม → 200 reused=True ไม่โอนซ้ำ
    r2 = client.post(
        f"/api/classroom/{room_id}/finance/transfer?target_type=room",
        json=body, headers=admin_headers,
    )
    assert r2.status_code == 200, r2.text
    assert r2.json()["reused"] is True
    assert r2.json()["tx_from_id"] == d1["tx_from_id"]

    from_after = await _wallet_balance(db_pool, ctx["wallet_id"])
    to_after = await _wallet_balance(db_pool, ctx["bank_id"])
    assert from_after == round(from_before - 100.0, 2)
    assert to_after == round(to_before + 100.0, 2)
    assert round(from_after + to_after, 2) == round(from_before + to_before, 2)


# ─────────────────────────────────────────────────────────────────────────────
# Case 14: Server-Side Period Lock (งวดปิดแล้ว → ปฏิเสธรับเงิน/ยกเลิก/โอน/ธุรกรรม ด้วย 409)
# ─────────────────────────────────────────────────────────────────────────────
async def test_case_14_server_side_period_lock_blocks_writes_and_voids(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    ctx = await _seed_room_basics(db_pool, room_id)
    s = await _add_student(db_pool, room_id, 14, "สิบสี่")
    _create_bill(client, room_id, admin_headers, "ค่าห้อง", 200.00, [s])

    # รับเงิน 1 รายการก่อนปิดงวด เพื่อทดสอบว่าการยกเลิกรายการในงวดปิดต้องถูกปฏิเสธด้วย
    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        ev_res = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"prelock-{uuid.uuid4().hex[:16]}",
                "student_id": s,
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "100.00",
                "use_credit": False,
                "excess_action": "credit",
                "bill_selection": "auto",
            },
            headers=admin_headers,
        )
    assert ev_res.status_code == 200, ev_res.text
    event_id = ev_res.json()["event_id"]
    w_locked = await _wallet_balance(db_pool, ctx["wallet_id"])

    # ปิดงบเดือนปัจจุบัน (status='final') ใน DB
    now_thai = datetime.now(THAI_TZ)
    year_be = now_thai.year + BUDDHIST_ERA_OFFSET
    month = now_thai.month
    async with db_pool.acquire() as conn:
        rpt_id = await conn.fetchval(
            """INSERT INTO finance_monthly_reports
                   (room_id, year_be, month, version, report_no, status,
                    snapshot, total_income, total_expense, opening_cash,
                    closing_cash, counted_cash, variance, finalized_at)
               VALUES ($1, $2, $3, 1, $4, 'final', '{}'::jsonb, 100, 0, 1500, 1600, 1600, 0, NOW())
               RETURNING id""",
            room_id, year_be, month, f"RPT-{year_be}-{month:02d}",
        )

    # 1) รับเงินใหม่ในงวดที่ปิดแล้ว → 409
    r_pay = client.post(
        f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
        json={
            "idempotency_key": f"locked-pay-{uuid.uuid4().hex[:16]}",
            "student_id": s,
            "wallet_account_id": ctx["wallet_id"],
            "receiver_person_id": ctx["receiver_id"],
            "amount_received": "100.00",
            "use_credit": False,
            "excess_action": "credit",
            "bill_selection": "auto",
        },
        headers=admin_headers,
    )
    assert r_pay.status_code == 409, r_pay.text

    # 2) ยกเลิกรายการในงวดที่ปิดแล้ว → 409
    r_void = client.post(
        f"/api/classroom/{room_id}/finance/payment-events/{event_id}/void?target_type=room",
        json={"reason": "ขอลองย้อนในงวดปิด"},
        headers=admin_headers,
    )
    assert r_void.status_code == 409, r_void.text

    # 3) โอนเงินในงวดที่ปิดแล้ว → 409
    r_xfer = client.post(
        f"/api/classroom/{room_id}/finance/transfer?target_type=room",
        json={
            "from_account_id": ctx["wallet_id"],
            "to_account_id": ctx["bank_id"],
            "amount": 50.0,
            "description": "โอนในงวดปิด",
            "user_name": "ครูเหรัญญิก",
        },
        headers=admin_headers,
    )
    assert r_xfer.status_code == 409, r_xfer.text

    # 4) บันทึกธุรกรรมในงวดที่ปิดแล้ว → 409
    r_tx = client.post(
        f"/api/classroom/{room_id}/finance/transactions?target_type=room",
        json={
            "account_id": ctx["wallet_id"],
            "category_id": ctx["income_cat_id"],
            "amount": 50.0,
            "description": "รายรับในงวดปิด",
            "transaction_type": "income",
            "user_name": "ครูเหรัญญิก",
            "payee_name": "ผู้บริจาค",
        },
        headers=admin_headers,
    )
    assert r_tx.status_code == 409, r_tx.text

    # ยืนยันว่ายอดกระเป๋าไม่มีการเปลี่ยนแปลงแม้แต่สตางค์เดียว
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == w_locked

    # เมื่อ void รายงานปิดงบ → งวดเปิดกลับมาบันทึกได้ตามปกติ
    r_reopen = client.post(
        f"/api/classroom/{room_id}/finance/monthly-reports/{rpt_id}/void?target_type=room",
        json={"reason": "เปิดงวดเพื่อแก้ไขรายการ"},
        headers=admin_headers,
    )
    assert r_reopen.status_code == 200, r_reopen.text

    with patch("services.action_service.ActionService.notify_payments_confirmed", new=AsyncMock()):
        r_after = client.post(
            f"/api/classroom/{room_id}/finance/payment-events?target_type=room",
            json={
                "idempotency_key": f"reopened-pay-{uuid.uuid4().hex[:16]}",
                "student_id": s,
                "wallet_account_id": ctx["wallet_id"],
                "receiver_person_id": ctx["receiver_id"],
                "amount_received": "100.00",
                "use_credit": False,
                "excess_action": "credit",
                "bill_selection": "auto",
            },
            headers=admin_headers,
        )
    assert r_after.status_code == 200, r_after.text
    assert await _wallet_balance(db_pool, ctx["wallet_id"]) == round(w_locked + 100.00, 2)


# ─────────────────────────────────────────────────────────────────────────────
# Extra Phase 2A: written_off_amount consistency ใน get_all_debtors & credits apply
# ─────────────────────────────────────────────────────────────────────────────
async def test_phase2a_written_off_consistency_in_debtors_and_credits(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    ctx = await _seed_room_basics(db_pool, room_id)
    s = await _add_student(db_pool, room_id, 20, "ยี่สิบ")
    _create_bill(client, room_id, admin_headers, "ค่าโครงการ", 300.00, [s])
    _top_up_credit(client, room_id, admin_headers, s, 250.00, ctx["wallet_id"])

    bills = await _payment_ids_for_student(db_pool, room_id, s)
    pid = bills[0]["id"]

    # ตัดจำหน่าย 100 บาท → ค้างจริงต้องเหลือ 200 บาท
    wo = client.post(
        f"/api/classroom/{room_id}/finance/payments/{pid}/write-off?target_type=room",
        json={
            "amount": 100.00,
            "reason": "ช่วยเหลือนักเรียน",
            "idempotency_key": f"wo-{uuid.uuid4().hex[:16]}",
        },
        headers=admin_headers,
    )
    assert wo.status_code == 200, wo.text

    # 1) get_all_debtors ต้องเห็นยอดค้าง 200.00 (ไม่ใช่ 300.00)
    debtors = client.get(
        f"/api/classroom/{room_id}/finance/debtors?target_type=room",
        headers=admin_headers,
    )
    assert debtors.status_code == 200, debtors.text
    row = next(d for d in debtors.json() if d["student_id"] == s)
    assert round(float(row["total_pending_amount"]), 2) == 200.00

    # 2) apply_credit ต้องหักแค่ 200.00 (ไม่หัก 250.00 เกินยอดหลังตัดจำหน่าย!) และปิดบิลเป็น paid
    applied = client.post(
        f"/api/classroom/{room_id}/finance/credits/apply?target_type=room",
        json={"student_ids": [s], "user_name": "ครูเหรัญญิก"},
        headers=admin_headers,
    )
    assert applied.status_code == 200, applied.text
    assert round(float(applied.json()["total_applied"]), 2) == 200.00
    assert await _credit_balance(db_pool, room_id, s) == 50.00
    bills_after = await _payment_ids_for_student(db_pool, room_id, s)
    assert bills_after[0]["status"] == "paid"
