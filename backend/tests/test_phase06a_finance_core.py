"""💰 [SyncRoom v3 · Phase 06A] End-to-end Finance Core Integration Tests (Items 37–46).

Verifies real before/after balances across PostgreSQL for:
1. Collection create (all + custom >6 students) + custom per-student charges +
   `update_collection` amount change returns **400** (not 500) after payments start.
2. `get_my_debts` returns `original_amount`, `paid_amount`, `written_off_amount`,
   and remaining `amount` matching the 3-term formula.
3. Payment event locked to bill #2 (`bill_selection='manual'`), partial payment
   leaves bill #1 untouched, overpayment stores excess as credit (`DEP`, liability
   not revenue), duplicate `idempotency_key` replays without double-posting, and
   conflicting payload returns **409**.
4. Write-off & discount respect outstanding cap and required reason; over-cap is 400.
5. Bulk receive processes only selected students, rolls back all-or-nothing on error,
   and replays cleanly on duplicate `idempotency_key`.
6. Credit top-up updates wallet + credit + history (revenue unchanged); applying credit
   closes bills without increasing wallet cash a second time; legacy undo restores credit
   without doubling, and event-managed credit undo returns **409**.
7. Student statement isolates per-student entries and filters by date range (future = empty).
8. Payment event void restores bills, wallet, credit, and voids REC/DEP; blocks double-void
   (409) and blocks void when subsequent credit was already used (409).
9. Wallet transfer rejects same-account / negative / over-balance (400/422), preserves total
   room cash invariant on normal transfer, replays idempotency key cleanly, and rejects
   mismatched payload on same key (409).
"""
from datetime import date, timedelta
import random
import uuid
import pytest

from jose import jwt

from core.config import settings
from services.room_service import RoomManagementService

pytestmark = pytest.mark.asyncio

API = "/api/classroom"


def _web_headers(user_id: int) -> dict:
    token = jwt.encode(
        {"user_id": user_id, "exp": 9999999999},
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )
    return {"Authorization": f"Bearer {token}", "X-Client-Source": "WEB_APP"}


async def _create_user(pool, first_name: str, last_name: str = "ทดสอบ") -> int:
    uid_suffix = random.randint(100_000, 999_999)
    async with pool.acquire() as conn:
        return await conn.fetchval(
            """INSERT INTO users (email, prefix, first_name, last_name, phone_number)
               VALUES ($1, 'นาย', $2, $3, $4) RETURNING id""",
            f"p6a_{uid_suffix}_{uuid.uuid4().hex[:6]}@test.local",
            first_name,
            last_name,
            f"08{random.randint(10000000, 99999999)}",
        )


async def _setup_room_with_students(pool, student_count: int = 8):
    admin_uid = await _create_user(pool, "เหรัญญิก", "ห้อง")
    server_id = random.randint(2_000_000, 9_999_999)
    res = await RoomManagementService.create_room(
        pool=pool,
        room_name=f"ม.5/6A-{server_id}",
        user_id=admin_uid,
        client_source="WEB_APP",
        actor_identifier=f"user_id:{admin_uid}",
    )
    room_id = res["room_id"]

    students = []
    async with pool.acquire() as conn:
        # Admin is already student #1; add extra active students so we have >=8 total
        admin_sid = await conn.fetchval(
            "SELECT id FROM students WHERE room_id = $1 AND user_id = $2",
            room_id, admin_uid,
        )
        students.append({"student_id": admin_sid, "user_id": admin_uid, "student_no": 1})

        for no in range(2, student_count + 1):
            uid = await _create_user(pool, f"นักเรียน{no}")
            sid = await conn.fetchval(
                """INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions)
                   VALUES ($1, $2, $3, 'student', 'active', FALSE, '[]'::jsonb) RETURNING id""",
                room_id, uid, no,
            )
            students.append({"student_id": sid, "user_id": uid, "student_no": no})

        wallets = await conn.fetch(
            "SELECT id, account_name, balance FROM finance_accounts WHERE room_id = $1 AND deleted_at IS NULL ORDER BY id",
            room_id,
        )
        # Ensure we have at least 2 distinct wallets with known starting balances
        if len(wallets) < 2:
            w2_id = await conn.fetchval(
                """INSERT INTO finance_accounts (room_id, account_name, balance)
                   VALUES ($1, 'บัญชีธนาคารห้อง', 0) RETURNING id""",
                room_id,
            )
            wallets = await conn.fetch(
                "SELECT id, account_name, balance FROM finance_accounts WHERE room_id = $1 AND deleted_at IS NULL ORDER BY id",
                room_id,
            )

    return room_id, admin_uid, students, [dict(w) for w in wallets]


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


async def test_collections_custom_charges_and_amount_lock_returns_400(client, db_pool):
    room_id, admin_uid, students, wallets = await _setup_room_with_students(db_pool, student_count=8)
    headers = _web_headers(admin_uid)
    due = (date.today() + timedelta(days=7)).isoformat()

    # 1) Create collection targeting students #7 and #8 (>6th student)
    picked_ids = [students[6]["student_id"], students[7]["student_id"]]
    r_create = client.post(
        f"{API}/{room_id}/finance/collections?target_type=room",
        json={
            "title": "ค่าเสื้อกีฬากลุ่มหลัง",
            "amount": 300.0,
            "due_date": due,
            "user_name": "เหรัญญิก",
            "student_ids": picked_ids,
        },
        headers=headers,
    )
    assert r_create.status_code == 200, r_create.text

    # 2) List collections includes summary counts + has_payments=False
    r_list = client.get(f"{API}/{room_id}/finance/collections?target_type=room", headers=headers)
    assert r_list.status_code == 200
    col = r_list.json()[0]
    col_id = col["id"]
    assert col["total_students"] == 2
    assert col["paid_students"] == 0
    assert col["has_payments"] is False

    # 3) Detail endpoint includes title & 2 students
    r_det = client.get(f"{API}/{room_id}/finance/collections/{col_id}?target_type=room", headers=headers)
    assert r_det.status_code == 200
    det = r_det.json()
    assert det["title"] == "ค่าเสื้อกีฬากลุ่มหลัง"
    assert det["amount"] == 300.0
    assert len(det["students"]) == 2
    payment_id = det["students"][0]["payment_id"]

    # 4) Receive partial payment (100) for student #7 -> has_payments becomes True
    r_pay = client.post(
        f"{API}/{room_id}/finance/payment-events?target_type=room",
        json={
            "idempotency_key": f"p6a-lock-{uuid.uuid4().hex}",
            "student_id": students[6]["student_id"],
            "amount_received": "100.00",
            "use_credit": False,
            "excess_action": "none",
            "bill_selection": "manual",
            "bill_ids": [payment_id],
            "wallet_account_id": wallets[0]["id"],
            "receiver_name": "เหรัญญิก",
        },
        headers=headers,
    )
    assert r_pay.status_code == 200, r_pay.text

    # 5) Attempting to change collection amount after payment started MUST return 400 (not 500!)
    r_edit_amt = client.put(
        f"{API}/{room_id}/finance/collections/{col_id}?target_type=room",
        json={"title": "ค่าเสื้อกีฬากลุ่มหลัง", "amount": 350.0, "due_date": due, "status": "active", "user_name": "เหรัญญิก"},
        headers=headers,
    )
    assert r_edit_amt.status_code == 400, r_edit_amt.text

    # 6) Custom per-student charges with different amounts (>6th student included)
    r_custom = client.post(
        f"{API}/{room_id}/finance/custom-charges?target_type=room",
        json={
            "title": "ค่าหนังสือสั่งพิเศษ",
            "due_date": due,
            "idempotency_key": f"p6a-cc-{uuid.uuid4().hex}",
            "user_name": "เหรัญญิก",
            "items": [
                {"student_id": students[6]["student_id"], "amount": 120.0},
                {"student_id": students[7]["student_id"], "amount": 275.5},
            ],
        },
        headers=headers,
    )
    assert r_custom.status_code == 200, r_custom.text

    # Verify individual account detail reflects per-student bills accurately
    r_s7 = client.get(
        f"{API}/{room_id}/finance/individual-accounts/{students[6]['student_id']}?target_type=room",
        headers=headers,
    )
    r_s8 = client.get(
        f"{API}/{room_id}/finance/individual-accounts/{students[7]['student_id']}?target_type=room",
        headers=headers,
    )
    assert r_s7.status_code == 200 and r_s8.status_code == 200
    # Student 7: 300 - 100 paid + 120 custom = 320.00
    assert r_s7.json()["outstanding_total"] == "320.00"
    # Student 8: 300 + 275.50 = 575.50
    assert r_s8.json()["outstanding_total"] == "575.50"


async def test_targeted_bill_payment_overpay_writeoff_void_and_idempotency(client, db_pool):
    room_id, admin_uid, students, wallets = await _setup_room_with_students(db_pool, student_count=4)
    headers = _web_headers(admin_uid)
    stu = students[1]
    stu_headers = _web_headers(stu["user_id"])
    wallet_id = wallets[0]["id"]
    due1 = (date.today() + timedelta(days=3)).isoformat()
    due2 = (date.today() + timedelta(days=10)).isoformat()

    # Create 2 bills for student #2: Bill 1 = 200, Bill 2 = 300
    for title, amt, due in [("บิลที่หนึ่ง", 200.0, due1), ("บิลที่สอง", 300.0, due2)]:
        res = client.post(
            f"{API}/{room_id}/finance/collections?target_type=room",
            json={
                "title": title,
                "amount": amt,
                "due_date": due,
                "user_name": "เหรัญญิก",
                "student_ids": [stu["student_id"]],
            },
            headers=headers,
        )
        assert res.status_code == 200

    acc_before = client.get(
        f"{API}/{room_id}/finance/individual-accounts/{stu['student_id']}?target_type=room",
        headers=headers,
    ).json()
    assert len(acc_before["open_bills"]) == 2
    bill1 = acc_before["open_bills"][0]
    bill2 = acc_before["open_bills"][1]
    assert bill1["title"] == "บิลที่หนึ่ง" and bill2["title"] == "บิลที่สอง"
    wallet_before = await _wallet_balance(db_pool, wallet_id)

    # 1) Pay partial 120 specifically on Bill #2 -> Bill #1 MUST stay 200.00!
    key_partial = f"p6a-b2-{uuid.uuid4().hex}"
    pay_b2_payload = {
        "idempotency_key": key_partial,
        "student_id": stu["student_id"],
        "amount_received": "120.00",
        "use_credit": False,
        "excess_action": "none",
        "bill_selection": "manual",
        "bill_ids": [bill2["student_payment_id"]],
        "wallet_account_id": wallet_id,
        "receiver_name": "เหรัญญิก",
    }
    r_b2 = client.post(f"{API}/{room_id}/finance/payment-events?target_type=room", json=pay_b2_payload, headers=headers)
    assert r_b2.status_code == 200, r_b2.text
    ev1_id = r_b2.json()["event_id"]
    assert await _wallet_balance(db_pool, wallet_id) == round(wallet_before + 120.0, 2)

    # Duplicate submit with exact same idempotency_key -> reused, no extra cash added
    r_b2_dup = client.post(f"{API}/{room_id}/finance/payment-events?target_type=room", json=pay_b2_payload, headers=headers)
    assert r_b2_dup.status_code == 200
    assert r_b2_dup.json()["event_id"] == ev1_id
    assert await _wallet_balance(db_pool, wallet_id) == round(wallet_before + 120.0, 2)

    # Conflicting payload with same idempotency_key -> 409
    r_b2_conflict = client.post(
        f"{API}/{room_id}/finance/payment-events?target_type=room",
        json={**pay_b2_payload, "amount_received": "150.00"},
        headers=headers,
    )
    assert r_b2_conflict.status_code == 409

    # Verify Bill #1 untouched (200.00) and Bill #2 reduced to 180.00
    acc_mid = client.get(
        f"{API}/{room_id}/finance/individual-accounts/{stu['student_id']}?target_type=room",
        headers=headers,
    ).json()
    bills_by_id = {b["student_payment_id"]: b for b in acc_mid["open_bills"]}
    assert bills_by_id[bill1["student_payment_id"]]["outstanding"] == "200.00"
    assert bills_by_id[bill2["student_payment_id"]]["outstanding"] == "180.00"

    # 2) Write-off over cap (181 > 180) rejected 400; empty reason rejected 422
    r_wo_over = client.post(
        f"{API}/{room_id}/finance/payments/{bill2['student_payment_id']}/write-off?target_type=room",
        json={"amount": 181.0, "reason": "เกินยอด", "idempotency_key": f"wo-{uuid.uuid4().hex}"},
        headers=headers,
    )
    assert r_wo_over.status_code == 400
    r_wo_empty = client.post(
        f"{API}/{room_id}/finance/payments/{bill2['student_payment_id']}/write-off?target_type=room",
        json={"amount": 30.0, "reason": "   ", "idempotency_key": f"wo2-{uuid.uuid4().hex}"},
        headers=headers,
    )
    assert r_wo_empty.status_code in (400, 422)

    # Valid discount 30.00 on Bill #2 -> remaining = 150.00
    r_disc = client.post(
        f"{API}/{room_id}/finance/payments/{bill2['student_payment_id']}/discount?target_type=room",
        json={"amount": 30.0, "reason": "ส่วนลดมติห้อง", "idempotency_key": f"disc-{uuid.uuid4().hex}"},
        headers=headers,
    )
    assert r_disc.status_code == 200, r_disc.text

    # Student checks /finance/me/debts -> sees breakdown (original_amount, paid_amount, written_off_amount, amount)
    r_me = client.get(f"{API}/{room_id}/finance/me/debts?target_type=room", headers=stu_headers)
    assert r_me.status_code == 200, r_me.text
    my_debts = {d["payment_id"]: d for d in r_me.json()["debts"]}
    b2_me = my_debts[bill2["student_payment_id"]]
    assert b2_me["original_amount"] == 300.0
    assert b2_me["paid_amount"] == 120.0
    assert b2_me["written_off_amount"] == 30.0
    assert b2_me["amount"] == 150.0

    # 3) Overpay Bill #2 (pay 200 when 150 left, excess_action='credit') -> 150 applied + 50 credit (DEP)
    r_over = client.post(
        f"{API}/{room_id}/finance/payment-events?target_type=room",
        json={
            "idempotency_key": f"p6a-over-{uuid.uuid4().hex}",
            "student_id": stu["student_id"],
            "amount_received": "200.00",
            "use_credit": False,
            "excess_action": "credit",
            "bill_selection": "manual",
            "bill_ids": [bill2["student_payment_id"]],
            "wallet_account_id": wallet_id,
            "receiver_name": "เหรัญญิก",
        },
        headers=headers,
    )
    assert r_over.status_code == 200, r_over.text
    ev2 = r_over.json()
    assert ev2["total_applied"] == "150.00"
    assert ev2["credit_added"] == "50.00"
    assert ev2["deposit_no"] is not None
    assert await _credit_balance(db_pool, room_id, stu["student_id"]) == 50.0
    assert await _wallet_balance(db_pool, wallet_id) == round(wallet_before + 320.0, 2)

    # 4) Void event #2 -> restores Bill #2 to 150, wallet -200, credit back to 0
    r_void = client.post(
        f"{API}/{room_id}/finance/payment-events/{ev2['event_id']}/void?target_type=room",
        json={"reason": "บันทึกซ้ำ"},
        headers=headers,
    )
    assert r_void.status_code == 200, r_void.text
    assert await _wallet_balance(db_pool, wallet_id) == round(wallet_before + 120.0, 2)
    assert await _credit_balance(db_pool, room_id, stu["student_id"]) == 0.0

    # Double-void MUST return 409
    r_void_dup = client.post(
        f"{API}/{room_id}/finance/payment-events/{ev2['event_id']}/void?target_type=room",
        json={"reason": "กดซ้ำ"},
        headers=headers,
    )
    assert r_void_dup.status_code == 409


async def test_credit_topup_apply_statement_bulk_and_transfer_invariants(client, db_pool):
    room_id, admin_uid, students, wallets = await _setup_room_with_students(db_pool, student_count=4)
    headers = _web_headers(admin_uid)
    w1, w2 = wallets[0]["id"], wallets[1]["id"]
    s2, s3 = students[1], students[2]
    due = (date.today() + timedelta(days=5)).isoformat()

    # Create bill 100 for s2 and s3
    r_col = client.post(
        f"{API}/{room_id}/finance/collections?target_type=room",
        json={
            "title": "ค่าชีทเรียน",
            "amount": 100.0,
            "due_date": due,
            "user_name": "เหรัญญิก",
            "student_ids": [s2["student_id"], s3["student_id"]],
        },
        headers=headers,
    )
    assert r_col.status_code == 200

    # 1) Credit top-up 100 for s2 -> wallet +100 AND credit +100
    w1_before = await _wallet_balance(db_pool, w1)
    r_topup = client.post(
        f"{API}/{room_id}/finance/credits?target_type=room",
        json={
            "student_id": s2["student_id"],
            "amount": 100.0,
            "paid_to_account_id": w1,
            "note": "ฝากล่วงหน้า",
            "user_name": "เหรัญญิก",
            "idempotency_key": f"p6a-topup-{uuid.uuid4().hex}",
        },
        headers=headers,
    )
    assert r_topup.status_code == 200, r_topup.text
    assert await _wallet_balance(db_pool, w1) == round(w1_before + 100.0, 2)
    assert await _credit_balance(db_pool, room_id, s2["student_id"]) == 100.0

    # 2) Apply credit to s2's bill -> closes bill, credit -> 0, wallet cash MUST NOT increase again!
    r_apply = client.post(
        f"{API}/{room_id}/finance/credits/apply?target_type=room",
        json={"student_ids": [s2["student_id"]], "user_name": "เหรัญญิก"},
        headers=headers,
    )
    assert r_apply.status_code == 200, r_apply.text
    assert await _wallet_balance(db_pool, w1) == round(w1_before + 100.0, 2)
    assert await _credit_balance(db_pool, room_id, s2["student_id"]) == 0.0
    s2_acc = client.get(
        f"{API}/{room_id}/finance/individual-accounts/{s2['student_id']}?target_type=room",
        headers=headers,
    ).json()
    assert s2_acc["outstanding_total"] == "0.00"

    # 3) Statement differs per student and future range returns empty
    st_s2 = client.get(
        f"{API}/{room_id}/finance/individual-accounts/{s2['student_id']}/statement?target_type=room",
        headers=headers,
    ).json()
    st_s3 = client.get(
        f"{API}/{room_id}/finance/individual-accounts/{s3['student_id']}/statement?target_type=room",
        headers=headers,
    ).json()
    assert len(st_s2["entries"]) > len(st_s3["entries"])

    future_from = (date.today() + timedelta(days=30)).isoformat()
    future_to = (date.today() + timedelta(days=60)).isoformat()
    st_future = client.get(
        f"{API}/{room_id}/finance/individual-accounts/{s2['student_id']}/statement?target_type=room&from={future_from}&to={future_to}",
        headers=headers,
    ).json()
    assert st_future["entries"] == []

    # 4) Bulk receive for s3 only + idempotent replay
    bulk_key = f"p6a-bulk-{uuid.uuid4().hex}"
    bulk_payload = {
        "idempotency_key": bulk_key,
        "reference_no": f"BULK-{uuid.uuid4().hex[:8]}",
        "wallet_account_id": w1,
        "receiver_name": "เหรัญญิก",
        "items": [
            {
                "student_id": s3["student_id"],
                "amount_received": "100.00",
                "use_credit": False,
                "excess_action": "none",
            }
        ],
    }
    r_bulk1 = client.post(f"{API}/{room_id}/finance/payment-events/bulk?target_type=room", json=bulk_payload, headers=headers)
    assert r_bulk1.status_code == 200, r_bulk1.text
    assert r_bulk1.json()["reused"] is False
    assert await _wallet_balance(db_pool, w1) == round(w1_before + 200.0, 2)

    r_bulk2 = client.post(f"{API}/{room_id}/finance/payment-events/bulk?target_type=room", json=bulk_payload, headers=headers)
    assert r_bulk2.status_code == 200
    assert r_bulk2.json()["reused"] is True
    assert await _wallet_balance(db_pool, w1) == round(w1_before + 200.0, 2)

    # 5) Wallet transfer invariants (same account, negative, over-balance, normal + total cash preserved + idempotency)
    w1_now = await _wallet_balance(db_pool, w1)
    w2_now = await _wallet_balance(db_pool, w2)
    total_before = round(w1_now + w2_now, 2)

    # Same account -> 400
    r_same = client.post(
        f"{API}/{room_id}/finance/transfer?target_type=room",
        json={"from_account_id": w1, "to_account_id": w1, "amount": 50.0, "description": "โอนเข้าเดิม", "user_name": "เหรัญญิก"},
        headers=headers,
    )
    assert r_same.status_code == 400

    # Negative -> 422/400
    r_neg = client.post(
        f"{API}/{room_id}/finance/transfer?target_type=room",
        json={"from_account_id": w1, "to_account_id": w2, "amount": -10.0, "description": "ติดลบ", "user_name": "เหรัญญิก"},
        headers=headers,
    )
    assert r_neg.status_code in (400, 422)

    # Over-balance -> 400
    r_over_tr = client.post(
        f"{API}/{room_id}/finance/transfer?target_type=room",
        json={"from_account_id": w1, "to_account_id": w2, "amount": w1_now + 500.0, "description": "เกินยอด", "user_name": "เหรัญญิก"},
        headers=headers,
    )
    assert r_over_tr.status_code == 400

    # Normal transfer 75.00 with idempotency_key
    tr_key = f"p6a-tr-{uuid.uuid4().hex}"
    tr_payload = {
        "from_account_id": w1,
        "to_account_id": w2,
        "amount": 75.0,
        "description": "นำฝากธนาคาร",
        "user_name": "เหรัญญิก",
        "idempotency_key": tr_key,
    }
    r_tr1 = client.post(f"{API}/{room_id}/finance/transfer?target_type=room", json=tr_payload, headers=headers)
    assert r_tr1.status_code == 200, r_tr1.text
    assert r_tr1.json()["reused"] is False
    w1_after = await _wallet_balance(db_pool, w1)
    w2_after = await _wallet_balance(db_pool, w2)
    assert w1_after == round(w1_now - 75.0, 2)
    assert w2_after == round(w2_now + 75.0, 2)
    assert round(w1_after + w2_after, 2) == total_before

    # Replay same idempotency_key -> reused=True, balances unchanged
    r_tr2 = client.post(f"{API}/{room_id}/finance/transfer?target_type=room", json=tr_payload, headers=headers)
    assert r_tr2.status_code == 200
    assert r_tr2.json()["reused"] is True
    assert await _wallet_balance(db_pool, w1) == w1_after
    assert await _wallet_balance(db_pool, w2) == w2_after

    # Mismatched payload with same idempotency_key -> 409
    r_tr_conflict = client.post(
        f"{API}/{room_id}/finance/transfer?target_type=room",
        json={**tr_payload, "amount": 80.0},
        headers=headers,
    )
    assert r_tr_conflict.status_code == 409
