"""
Integration tests for Phase 4 — Time-Based Routing & Double-Entry Read Models.

ครอบคลุม:
- [ROUTER] get_transactions / get_summary / export_transactions_excel ตัดสินใจ
  ถูกต้องตามช่วงเวลา (ก่อน CUTOFF_DATE → legacy, หลัง → v2)
- [DOUBLE-ENTRY] _get_transactions_v2 แปลง Dr/Cr กลับเป็น TransactionResponse
  (income / expense / transfer / opening_balance)
- [DOUBLE-ENTRY] _get_summary_v2 รวมยอดจาก ledger (Net Worth / Income / Expense / Breakdown)
- [DOUBLE-ENTRY] get_trial_balance (Dr = Cr → is_balanced)
- [DOUBLE-ENTRY] get_income_statement (Revenue − Expense = net_income)

ใช้ service โดยตรง (ไม่ผ่าน HTTP) ตาม convention ของ test_finance.py
และพึ่ง dual-write ของ add_transaction/transfer_money/confirm_payment ที่สร้าง journal ให้เอง
"""
import os
import random
import string
import subprocess
import sys
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Optional

import pytest

from core.exceptions import ForbiddenError
from models.finance_schemas import (
    AccountCreate,
    CategoryCreate,
    FinanceExportRequest,
    TransactionCreate,
    TransferCreate,
)
from services.finance.helpers import _legacy_id_from_journal
from services.finance_service import FinanceService, CUTOFF_DATE

pytestmark = pytest.mark.asyncio

# วันที่เทียบเคียงสำหรับงวด "หลัง" cutoff (ต้องหลุดจากวันจริงของ CI เสมอ)
POST_CUTOFF = date(2026, 10, 1)
PRE_CUTOFF = date(2026, 1, 1)


# === Fixtures & Setup (ลอกจาก test_finance.py เพื่อ isolation) ===


async def _insert_user(pool, *, email=None, first_name="Test", last_name="User", username=None) -> int:
    if username is None:
        username = f"u{uuid.uuid4().hex[:12]}"
    async with pool.acquire() as conn:
        return await conn.fetchval(
            "INSERT INTO users (email, first_name, last_name, username) VALUES ($1, $2, $3, $4) RETURNING id",
            email, first_name, last_name, username,
        )


async def _insert_room(pool, owner_id: int, room_name="Test Room", server_id=None) -> int:
    async with pool.acquire() as conn:
        while True:
            code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
            if not await conn.fetchval("SELECT 1 FROM rooms WHERE room_code = $1", code):
                break
        room_id = await conn.fetchval(
            "INSERT INTO rooms (room_name, room_code, owner_id, server_id) VALUES ($1, $2, $3, $4) RETURNING id",
            room_name, code, owner_id, server_id,
        )
        await conn.execute(
            "INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions) "
            "VALUES ($1, $2, 0, 'president', 'active', TRUE, $3::jsonb)",
            room_id, owner_id, '["all"]',
        )
        return room_id


async def _insert_finance_account(pool, room_id: int, account_name="กระเป๋ากลาง", balance=0.0) -> int:
    async with pool.acquire() as conn:
        # [DUAL-WRITE] สร้างทั้ง legacy account + accounting_ledgers (asset 1xxxx)
        # เพื่อให้ dual-write (add_transaction/transfer_money) และ opening balance หา ledger เจอ
        account_id = await conn.fetchval(
            "INSERT INTO finance_accounts (room_id, account_name, balance) VALUES ($1, $2, $3) RETURNING id",
            room_id, account_name, balance,
        )
        await conn.execute(
            """INSERT INTO accounting_ledgers (room_id, account_code, account_name, account_type, legacy_account_id, description)
               VALUES ($1, $2, $3, 'asset', $4, 'test')""",
            room_id, f"1{account_id:04d}", account_name, account_id,
        )
        return account_id


async def _insert_category(pool, room_id: int, category_name="เงินบริจาค", category_type="income") -> int:
    async with pool.acquire() as conn:
        return await conn.fetchval(
            "INSERT INTO finance_categories (room_id, category_name, category_type) VALUES ($1, $2, $3) RETURNING id",
            room_id, category_name, category_type,
        )


async def _insert_legacy_only_transaction(
    pool, room_id: int, account_id: int, category_id: int,
    amount: float, transaction_type: str = "income",
    description: str = "legacy", created_at: Optional[datetime] = None,
) -> int:
    """insert เฉพาะ finance_transactions (ไม่มี journal) — จำลองข้อมูลก่อนยุคบัญชีคู่ (legacy-only)."""
    async with pool.acquire() as conn:
        tx_id = await conn.fetchval(
            """INSERT INTO finance_transactions
               (room_id, account_id, category_id, amount, description, transaction_type, recorded_by)
               VALUES ($1, $2, $3, $4, $5, $6, 'Owner') RETURNING id""",
            room_id, account_id, category_id, amount, description, transaction_type,
        )
        if created_at is not None:
            await conn.execute(
                "UPDATE finance_transactions SET created_at = $2 WHERE id = $1", tx_id, created_at
            )
        return tx_id


async def _set_tx_dates(pool, room_id: int, dates: dict):
    """ตั้ง created_at (legacy) + transaction_date (journal) ของห้องให้ตรงกับ dates.
    dates: { "mapping_key": datetime } — ใช้เรียงตาม legacy id ลำดับที่ insert"""
    async with pool.acquire() as conn:
        # ปรับ legacy finance_transactions (เรียงตาม id)
        rows = await conn.fetch(
            "SELECT id FROM finance_transactions WHERE room_id = $1 ORDER BY id", room_id
        )
        for i, r in enumerate(rows):
            dt = dates.get(f"legacy_{i}", None)
            if dt is not None:
                await conn.execute("UPDATE finance_transactions SET created_at = $2 WHERE id = $1", r["id"], dt)
        # ปรับ journal_entries (เรียงตาม created_at ของหัวบิล — ใช้ id uuid)
        jrows = await conn.fetch(
            """SELECT id, created_at FROM journal_entries
               WHERE room_id = $1 ORDER BY created_at""", room_id
        )
        for i, jr in enumerate(jrows):
            dt = dates.get(f"journal_{i}", None)
            if dt is not None:
                await conn.execute("UPDATE journal_entries SET transaction_date = $2 WHERE id = $1", jr["id"], dt)


async def _insert_opening_balance(pool, room_id: int, asset_ledger_id: int, amount: float, equity_ledger_id: int):
    """สร้าง journal 'opening_balance' ตรง ๆ (เลียนแบบ migrate_phase2_5_opening_balance.py)."""
    import json
    async with pool.acquire() as conn:
        entry_id = await conn.fetchval(
            """INSERT INTO journal_entries (room_id, reference_type, description, recorded_by, metadata)
               VALUES ($1, 'opening_balance', 'ตั้งยอดยกมา (ระบบบัญชีคู่)', 'SYSTEM', $2::jsonb)
               RETURNING id""",
            room_id, json.dumps({"note": "test"}),
        )
        await conn.execute(
            "INSERT INTO journal_lines (journal_entry_id, ledger_id, debit, credit, line_description) VALUES ($1, $2, $3, 0, 'ยอดยกมา')",
            entry_id, asset_ledger_id, amount,
        )
        await conn.execute(
            "INSERT INTO journal_lines (journal_entry_id, ledger_id, debit, credit, line_description) VALUES ($1, $2, 0, $3, 'ทุน')",
            entry_id, equity_ledger_id, amount,
        )
        await conn.execute("UPDATE journal_entries SET transaction_date = $2 WHERE id = $1", entry_id, datetime(2026, 9, 1, 0, 0, 0))
        return entry_id


# === [ROUTER] get_transactions ===


async def test_router_pre_cutoff_uses_legacy(db_pool):
    """ช่วงก่อน cutoff (เช่น ม.ค. 2026) → อ่านจาก finance_transactions ยังมีข้อมูลอยู่"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=100.0,
                              description="บริจาคก่อน cutoff", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    await _set_tx_dates(db_pool, room_id, {"legacy_0": datetime(2026, 1, 10, 9), "journal_0": datetime(2026, 1, 10, 9)})

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=date(2026, 1, 1), end_date=date(2026, 1, 31), room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 1
    assert data["items"][0]["transaction_type"] == "income"
    assert data["items"][0]["amount"] == pytest.approx(100.0)


async def test_router_post_cutoff_uses_v2(db_pool):
    """ช่วงหลัง cutoff (เช่น ต.ค. 2026) → อ่านจาก journal (v2) แต่ legacy ยังมีข้อมูล"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 1000.0)
    cat = await _insert_category(db_pool, room_id, "ค่าอาหาร", "expense")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=50.0,
                              description="ซื้อของ", transaction_type="expense", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    await _set_tx_dates(db_pool, room_id, {"legacy_0": datetime(2026, 10, 5, 9), "journal_0": datetime(2026, 10, 5, 9)})

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=POST_CUTOFF, end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 1
    item = data["items"][0]
    # [DOUBLE-ENTRY] จัดเป็น expense (Asset credit + Expense debit)
    assert item["transaction_type"] == "expense"
    assert item["amount"] == pytest.approx(50.0)
    assert item["account_name"] == "กองกลาง"
    assert item["category_name"] == "ค่าอาหาร"
    assert isinstance(item["id"], int)  # สังเคราะห์เป็น int (TransactionResponse.id)


async def test_router_no_filter_merges_both_eras(db_pool):
    """ไม่กรองช่วง = "ทั้งหมด" → MERGE: legacy < 1 ก.ย. + journal >= 1 ก.ย. เรียง DESC"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    # รายการก่อนวันที่ตัด (legacy-only — อยู่เฉพาะตารางเก่า)
    await _insert_legacy_only_transaction(
        db_pool, room_id, acc, cat, 100.0, "income", "legacy เก่า", datetime(2026, 8, 15, 9, 0),
    )
    # รายการหลังวันที่ตัด (dual-write → อยู่ใน journal; NOW = หลังเส้น)
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=300.0,
                              description="รายการใหม่", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test", room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 2
    assert data["items"][0]["description"] == "รายการใหม่"   # DESC → หลังเส้นก่อน
    assert data["items"][1]["description"] == "legacy เก่า"


async def test_router_cross_period_merges_both_eras(db_pool):
    """ช่วงคร่อมวันที่ตัด (start ก่อน 1 ก.ย., end หลัง) → MERGE 2 ยุค ไม่ให้ข้อมูลหาย"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    await _insert_legacy_only_transaction(
        db_pool, room_id, acc, cat, 100.0, "income", "legacy ก่อนตัด", datetime(2026, 8, 15, 9, 0),
    )
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=200.0,
                              description="journal หลังตัด", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    # 🕒 add_transaction ไม่รับวันที่ (ใช้ NOW()) ⇒ วันจริงผ่านขอบเขต end_date ไปแล้ว
    # (2026-11-01: เทสต์แดงทันทีที่วันจริงเลย 31 ต.ค.) → ยัดวันที่ยุค journal ให้ชัดแทนการพึ่ง "วันนี้"
    async with db_pool.acquire() as conn:
        await conn.execute(
            "UPDATE journal_entries SET transaction_date = $1 WHERE room_id = $2 AND description = $3",
            datetime(2026, 9, 15, 9, 0, tzinfo=timezone.utc), room_id, "journal หลังตัด",
        )

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=date(2026, 8, 1), end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    descs = [i["description"] for i in data["items"]]
    assert data["total_count"] == 2
    assert "journal หลังตัด" in descs and "legacy ก่อนตัด" in descs
    # เรียง DESC → รายการหลังเส้น (ใหม่กว่า) อยู่ก่อน
    assert data["items"][0]["description"] == "journal หลังตัด"


async def test_router_spanning_no_double_count(db_pool):
    """ข้อมูล dual-write ที่ย้อนไปก่อน 1 ก.ย. ต้องโผล่จากฝั่ง legacy เพียงครั้งเดียว (กันเบิ้ล)"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    # 3 รายการก่อนวันที่ตัด: 2 legacy-only + 1 dual-write (ย้อนทั้ง 2 ตารางไป 08-15)
    await _insert_legacy_only_transaction(db_pool, room_id, acc, cat, 10.0, "income", "legacy1", datetime(2026, 8, 1, 9))
    await _insert_legacy_only_transaction(db_pool, room_id, acc, cat, 20.0, "income", "legacy2", datetime(2026, 8, 2, 9))
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=30.0,
                              description="dual ก่อนตัด", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        dual_legacy_id = await conn.fetchval(
            "SELECT id FROM finance_transactions WHERE room_id = $1 AND description = 'dual ก่อนตัด'", room_id
        )
        await conn.execute(
            "UPDATE finance_transactions SET created_at = '2026-08-15 09:00:00' WHERE id = $1", dual_legacy_id
        )
        dual_journal_id = await conn.fetchval(
            """SELECT id FROM journal_entries
               WHERE room_id = $1 AND metadata->>'legacy_transaction_id' = $2""", room_id, str(dual_legacy_id)
        )
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-08-15 09:00:00' WHERE id = $1", dual_journal_id)
    # 1 รายการหลังวันที่ตัด (NOW)
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=40.0,
                              description="post หลังตัด", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test", room_id=room_id, user_id=owner,
    )
    descs = [i["description"] for i in data["items"]]
    # 3 (ก่อนเส้น) + 1 (หลังเส้น) = 4 — dual ก่อนตัด ต้องไม่เบิ้ล (ไม่งั้นได้ 5)
    assert data["total_count"] == 4
    assert len(descs) == len(set(descs))
    assert descs.count("dual ก่อนตัด") == 1
    assert data["items"][0]["description"] == "post หลังตัด"


async def test_router_boundary_aug31_vs_sep01(db_pool):
    """ขอบเขตแม่นยำระดับวินาที: "วินาทีสุดท้ายของ 31 ส.ค. ไทย" กับ "วินาทีแรกของ 1 ก.ย. ไทย"

    [TIMEZONE] สองฝั่งของเส้นตัดเก็บคนละรูปแบบ (ดู helpers บล็อก [TIMEZONE]):
      - legacy `finance_transactions.created_at` = TIMESTAMP **naive ที่เก็บเวลา UTC**
        → 31 ส.ค. 23:59:59 เวลาไทย = `2026-08-31 16:59:59` UTC
      - journal `journal_entries.transaction_date` = timestamptz
        → 1 ก.ย. 00:00:00 เวลาไทย = `2026-08-31 17:00:00+00`
    ขอบเขตของสองผู้อ่านชนกันพอดีที่จุดนี้ (legacy cap = 16:59:59.999999 / journal floor = 17:00:00)
    ⇒ ต้องเห็น **ทั้งคู่** และเรียงตามเวลาไทย

    (เทสต์นี้เคยตั้ง legacy เป็น `datetime(2026,8,31,23,59,59)` ซึ่งอ่านแบบ naive-UTC
     → ตรงกับ 1 ก.ย. 06:59:59 เวลาไทย ⇒ ตกไปอยู่ฝั่ง ก.ย. แต่ไม่มี journal ⇒ หายไปทั้งคู่)
    """
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    legacy_id = await _insert_legacy_only_transaction(
        db_pool, room_id, acc, cat, 1.0, "income", "สุดท้าย ส.ค.",
    )
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=2.0,
                              description="เริ่ม ก.ย.", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        jid = await conn.fetchval(
            """SELECT id FROM journal_entries
               WHERE room_id = $1 AND description = 'เริ่ม ก.ย.'""", room_id
        )
        # TIMESTAMP literal (naive) → เขียนลงคอลัมน์ TIMESTAMP ตรง ๆ ไม่ผ่าน codec/การแปลง tz
        # ⇒ ค่าที่เก็บคือ UTC wall-clock ตามที่เขียนไว้ ไม่ขึ้นกับ TimeZone ของเครื่องที่รันเทสต์
        await conn.execute(
            "UPDATE finance_transactions SET created_at = TIMESTAMP '2026-08-31 16:59:59' WHERE id = $1",
            legacy_id,
        )
        # timestamptz literal ที่มี offset ชัดเจน → วินาทีแรกของ 1 ก.ย. เวลาไทย
        await conn.execute(
            "UPDATE journal_entries SET transaction_date = '2026-08-31 17:00:00+00' WHERE id = $1",
            jid,
        )
        # ล็อกกติกาการเก็บ: legacy เก็บ **UTC** ไม่ใช่เวลาไทย (ถ้าเป็นเวลาไทย เลขชั่วโมงต้องเป็น 23)
        stored = await conn.fetchval(
            "SELECT created_at FROM finance_transactions WHERE id = $1", legacy_id
        )
        assert stored == datetime(2026, 8, 31, 16, 59, 59)
        assert stored.hour == 16

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test", room_id=room_id, user_id=owner,
    )
    descs = [i["description"] for i in data["items"]]
    assert data["total_count"] == 2
    assert descs.count("สุดท้าย ส.ค.") == 1
    assert descs.count("เริ่ม ก.ย.") == 1
    assert data["items"][0]["description"] == "เริ่ม ก.ย."  # DESC → 1 ก.ย. ไทย มาก่อน 31 ส.ค. ไทย


async def test_known_gap_legacy_only_row_in_thai_september_is_invisible(db_pool):
    """[KNOWN GAP] แถว legacy-only ที่ **วันที่ไทย** ตั้งแต่ 1 ก.ย. เป็นต้นไป มองไม่เห็นจากทั้ง 2 ผู้อ่าน

    ช่องนี้อยู่ในช่วงเปลี่ยนผ่านเท่านั้น (~7 ชั่วโมงก่อน dual-write เริ่มทำงานจริง):
    แถวที่ถูกเขียนลง `finance_transactions` แต่ **ยังไม่มี journal คู่กัน** และเวลาไทยของมันข้ามเส้นไปแล้ว
      - ผู้อ่าน legacy ถูก cap ที่ `_thai_day_end(31 ส.ค. ไทย)` → ตัดออก
      - ผู้อ่าน journal ไม่มีแถวให้อ่าน (แถวนี้ไม่มี journal) → ไม่มีอะไรคืน
    ⇒ ยอดรวมของรายการนี้หายไปจากประวัติ (แต่ยังอยู่ใน DB)

    ⚠️ เทสต์นี้ **ล็อกพฤติกรรมที่รู้อยู่** ไม่ได้ยืนยันว่าถูกต้อง — ถ้ามีการ backfill journal
       ให้แถวกลุ่มนี้ หรือเปลี่ยนผู้อ่าน legacy ไปใช้ `NOT EXISTS` บน journal แล้ว
       ตัวเลข `total_count` จะกลายเป็น 1 → **ให้ลบ/เขียนเทสต์นี้ใหม่** อย่าไปงัดให้กลับเป็น 0
    """
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    legacy_id = await _insert_legacy_only_transaction(
        db_pool, room_id, acc, cat, 5.0, "income", "legacy ข้ามเส้น",
    )
    async with db_pool.acquire() as conn:
        # 02:00 UTC = 09:00 เวลาไทย ของวันที่ 1 ก.ย. → "วันที่ไทย" อยู่หลังเส้นตัดแล้ว
        await conn.execute(
            "UPDATE finance_transactions SET created_at = TIMESTAMP '2026-09-01 02:00:00' WHERE id = $1",
            legacy_id,
        )
        # ยืนยันเงื่อนไขของช่องนี้: แถวยังอยู่จริง และห้องนี้ไม่มี journal เลย (แถวนี้ legacy-only)
        assert await conn.fetchval(
            "SELECT COUNT(*) FROM finance_transactions WHERE id = $1 AND deleted_at IS NULL",
            legacy_id,
        ) == 1
        assert await conn.fetchval(
            "SELECT COUNT(*) FROM journal_entries WHERE room_id = $1", room_id
        ) == 0

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test", room_id=room_id, user_id=owner,
    )
    # 🔴 พฤติกรรมที่ล็อกไว้: หายจากประวัติทั้งสองฝั่ง (ดู docstring ด้านบน)
    assert data["total_count"] == 0
    assert data["items"] == []


# === [DOUBLE-ENTRY] _get_transactions_v2: ประเภทต่าง ๆ ===


async def test_v2_reads_income_expense_transfer(db_pool):
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc1 = await _insert_finance_account(db_pool, room_id, "กระเป๋าหลัก", 1000.0)
    acc2 = await _insert_finance_account(db_pool, room_id, "กระเป๋ารอง", 0.0)
    inc_cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")
    exp_cat = await _insert_category(db_pool, room_id, "ค่าอาหาร", "expense")

    # income
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc1, category_id=inc_cat, amount=500.0,
                              description="รับบริจาค", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    # expense
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc1, category_id=exp_cat, amount=200.0,
                              description="ซื้อของ", transaction_type="expense", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    # transfer
    await FinanceService.transfer_money(
        pool=db_pool,
        req=TransferCreate(from_account_id=acc1, to_account_id=acc2, amount=100.0,
                           description="ฝาก", user_name="Owner"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    # ปรับทุกวันที่ให้อยู่หลัง cutoff
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id)

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=POST_CUTOFF, end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 3

    by_type = {item["transaction_type"]: item for item in data["items"]}
    # income 500
    assert by_type["income"]["amount"] == pytest.approx(500.0)
    assert by_type["income"]["category_name"] == "เงินบริจาค"
    # expense จริง 200 (รายจ่ายจากหมวดค่าอาหาร) — transfer ก็นับเป็น expense ด้วย
    expense_item = next(i for i in data["items"] if i["category_name"] == "ค่าอาหาร")
    assert expense_item["amount"] == pytest.approx(200.0)
    # transfer แสดงเป็น expense + transfer_group_id
    transfer_items = [i for i in data["items"] if i.get("transfer_group_id") is not None]
    assert len(transfer_items) == 1
    assert transfer_items[0]["category_name"] == "โอนเงิน"


async def test_v2_reads_accrual_payment_as_income_not_transfer(db_pool):
    """[BUG 2026-11-26] 🔴 รับชำระหนี้ (Dr กระเป๋า / Cr ลูกหนี้) ต้องเป็น **income +ยอดคงเหลือ**

    อาการที่ผู้ใช้เจอ: ประวัติขึ้น "รับเงิน: ..." พร้อมยอดติดลบ `-฿40.00` และชิป
    "ผู้ค้างชำระค่าโครงการ · โอนเงิน" — เพราะลูกหนี้ (11001/11002) ก็เป็น
    `account_type = 'asset'` ⇒ journal มี asset 2 ขา ⇒ classifier เดิมตีเป็น "โอนเงิน"
    (ขาออก) ⇒ amount = ฝั่ง credit ของลูกหนี้ ⇒ frontend ใส่เครื่องหมายลบให้ expense

    เทสต์นี้ล็อกว่า: ยอด = **เงินที่เข้าจริง** (Dr กระเป๋า), ประเภท income,
    account = กระเป๋าเงิน, category = ชื่อบัญชีลูกหนี้ และไม่มี transfer_group_id
    """
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กระเป๋าเงินสด", 0.0)
    async with db_pool.acquire() as conn:
        cash_ledger_id = await conn.fetchval(
            "SELECT id FROM accounting_ledgers WHERE room_id = $1 AND legacy_account_id = $2", room_id, acc
        )
        ar_ledger_id = await conn.fetchval(
            """INSERT INTO accounting_ledgers (room_id, account_code, account_name, account_type, description)
               VALUES ($1, '11001', 'ผู้ค้างชำระค่าโครงการ', 'asset', 'test') RETURNING id""",
            room_id,
        )
        rev_ledger_id = await conn.fetchval(
            """INSERT INTO accounting_ledgers (room_id, account_code, account_name, account_type, description)
               VALUES ($1, '40006', 'เก็บเงินห้องปกติ', 'revenue', 'test') RETURNING id""",
            room_id,
        )
        # บิลที่ออกไว้แล้ว (Dr AR / Cr revenue) — ต้องไม่โผล่ในประวัติ
        await FinanceService._insert_journal_entry(
            conn, room_id,
            reference_type="student_payment_issue",
            reference_id="11",
            description="ออกบิล: ค่าโครงการ",
            recorded_by="Owner",
            transaction_date=datetime(2026, 10, 2, 3, 0, tzinfo=timezone.utc),
            lines=[
                {"ledger_id": ar_ledger_id, "debit": 40, "credit": 0},
                {"ledger_id": rev_ledger_id, "debit": 0, "credit": 40},
            ],
        )
        # รับชำระหนี้จริง (Dr กระเป๋า / Cr AR)
        await FinanceService._insert_journal_entry(
            conn, room_id,
            reference_type="student_payment",
            reference_id="9001",
            description="รับเงิน: เก็บเงินห้องครั้งที่ 20",
            recorded_by="Owner",
            transaction_date=datetime(2026, 10, 3, 3, 0, tzinfo=timezone.utc),
            metadata={"legacy_transaction_id": 9001},
            lines=[
                {"ledger_id": cash_ledger_id, "debit": 40, "credit": 0},
                {"ledger_id": ar_ledger_id, "debit": 0, "credit": 40},
            ],
        )

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=POST_CUTOFF, end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 1, "ออกบิลไม่ใช่เงินเคลื่อนไหว — ต้องไม่ถูกนับ"
    item = data["items"][0]
    assert item["transaction_type"] == "income"
    assert item["amount"] == pytest.approx(40.0)
    assert item["account_name"] == "กระเป๋าเงินสด"
    assert item["category_name"] == "ผู้ค้างชำระค่าโครงการ"
    assert item["transfer_group_id"] is None
    assert item["id"] == 9001


async def test_v2_reads_opening_balance_as_income(db_pool):
    """ยอดยกมา → income โดยยอด = เดบิตฝั่ง Asset"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กระเป๋ากลาง", 5000.0)
    # หา ledger ของ asset + equity
    async with db_pool.acquire() as conn:
        asset_ledger_id = await conn.fetchval(
            "SELECT id FROM accounting_ledgers WHERE room_id = $1 AND legacy_account_id = $2", room_id, acc
        )
        equity_ledger_id = await conn.fetchval(
            "SELECT id FROM accounting_ledgers WHERE room_id = $1 AND account_code = '3000'", room_id
        )
        if not equity_ledger_id:
            equity_ledger_id = await conn.fetchval(
                """INSERT INTO accounting_ledgers (room_id, account_code, account_name, account_type, description)
                   VALUES ($1, '3000', 'ทุน-ยอดยกมา', 'equity', 'test') RETURNING id""", room_id
            )
    await _insert_opening_balance(db_pool, room_id, asset_ledger_id, 5000.0, equity_ledger_id)

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=CUTOFF_DATE, end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 1
    item = data["items"][0]
    assert item["transaction_type"] == "income"
    assert item["amount"] == pytest.approx(5000.0)
    assert "ยอดยกมา" in item["category_name"]


async def test_v2_returns_empty_when_room_has_no_journal(db_pool):
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=POST_CUTOFF, end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 0
    assert data["items"] == []


# === [BUG 2026-09-14] id ของแถวฝั่ง journal ต้องเป็น legacy id จริง (ไม่ใช่ค่าลบ) ===
#
# อาการที่ผู้ใช้เจอ: กด "ยกเลิกรายการ" บนแถวที่มาจาก journal → "ไม่พบรายการธุรกรรมนี้"
#
# สาเหตุ: `journal_entries.metadata` (jsonb) ถูก asyncpg คืนกลับมาเป็น **str** ไม่ใช่ dict
#   (ทั้ง repo ไม่มี `set_type_codec` ผูกกับ pool เลย) แต่ `_legacy_id_from_journal` เดิม
#   เขียนว่า `if not isinstance(metadata, dict): metadata = {}` ⇒ **ทิ้ง id จริงไปทั้งก้อน**
#   แล้วตกไปใช้ fallback ที่คืน **id ติดลบ** ซึ่งไม่มีอยู่ใน `finance_transactions`
#   ⇒ `SELECT ... WHERE id = <ติดลบ>` ไม่เจอ → `TransactionNotFoundError`
#
# ⚠️ เทสต์กลุ่มนี้ต้องเป็น integration test กับ Postgres จริงเท่านั้น — ถ้า mock pool
#    แล้วป้อน dict เข้าไปจะ **ไม่จับบั๊กนี้เลย** เพราะ asyncpg ต่างหากที่เป็นคนคืนสตริง
#    (เทสต์จะเขียวทั้งที่ของจริงพัง — ตรงกับกับดักที่ `.agents/skills/testing/references/pytest-backend.md` เตือนไว้)


async def test_metadata_to_dict_accepts_both_str_and_dict():
    """สัญญาของ helper: รับได้ทั้งสตริงจาก asyncpg และ dict — และไม่ระเบิดกับขยะ.

    ฝั่ง str คือของจริงที่ไหลเข้ามาเสมอในโปรดักชัน ฝั่ง dict คือรูปร่างที่โค้ดเดิม
    เข้าใจผิดว่ามันเป็น ⇒ เทสต์นี้ล็อกทั้งสองทางไม่ให้ใครเผลอตัดสาขาใดสาขาหนึ่งทิ้ง
    """
    assert _legacy_id_from_journal('{"legacy_transaction_id": 502}', "u") == 502
    assert _legacy_id_from_journal({"legacy_transaction_id": 502}, "u") == 502
    # ค่าที่เก็บมาเป็นสตริงก็ต้องใช้ได้ (int() แปลงให้)
    assert _legacy_id_from_journal('{"legacy_transaction_id": "77"}', "u") == 77
    # ขยะทุกแบบต้องตกไป fallback (ค่าลบ) — ไม่ใช่ raise
    for junk in ("not json", "[1,2]", "null", None, 42, [], "{}"):
        assert _legacy_id_from_journal(junk, "u") < 0, f"ขยะ {junk!r} ต้องตกไป fallback"


async def test_legacy_id_prefers_legacy_transaction_id_over_transfer_group_id():
    """metadata ของการโอนมี **สองคีย์** — ต้องเลือก `legacy_transaction_id` (id ของแถวจริง).

    `transfer_group_id` มาจาก `transfer_group_id_seq` ซึ่งไม่ใช่ id ของแถวไหนใน
    `finance_transactions` ⇒ ถ้าเลือกตัวนั้น `revert_transaction` จะหาแถวไม่เจอ
    """
    both = {"transfer_group_id": 9, "legacy_transaction_id": 12}
    assert _legacy_id_from_journal(both, "u") == 12
    assert _legacy_id_from_journal('{"transfer_group_id": 9, "legacy_transaction_id": 12}', "u") == 12
    # ไม่มี legacy_transaction_id → ค่อยใช้ transfer_group_id
    assert _legacy_id_from_journal('{"transfer_group_id": 9}', "u") == 9


async def test_journal_fallback_id_is_unique_per_row():
    """🔴 L5: fallback ต้องให้ id **ต่างกัน** ต่อแถว — เดิมคืน `-1` ให้ทุกแถวที่ล้มเหลว

    คอมเมนต์เหนือ fallback เขียนไว้ชัดว่าเป้าหมายคือ "กันหน้าจอ key ซ้ำ" แต่สาขา
    `except Exception: return -1` ให้ **ค่าคงที่ตัวเดียว** กับทุกแถวที่เข้ารหัสไม่ผ่าน
    ⇒ กลับกลายเป็นสร้าง key ซ้ำเอง ซึ่งเป็นอาการที่แย่กว่าไม่มี fallback
    """
    junk = "{}"  # metadata ที่ไม่มี legacy id ⇒ ตกไปใช้ fallback ทุกแถว
    ids = {_legacy_id_from_journal(junk, f"3f2504e0-4f89-11d3-9a0c-{i:012d}") for i in range(500)}

    assert len(ids) == 500, f"fallback ให้ id ซ้ำ: {len(ids)} ค่าจาก 500 แถว"


async def test_journal_fallback_id_handles_lone_surrogate():
    """🔴 L5 ตัวจริง: สตริงที่มี lone surrogate คือเส้นทาง **เดียว** ที่เข้ารหัสล้มเหลว

    `.encode("utf-8")` ตรง ๆ โยน `UnicodeEncodeError: surrogates not allowed`
    ⇒ เดิมตกไปที่ `except Exception: return -1` ⇒ ได้ id **-1** ซึ่งเป็นค่าที่แถวอื่น
      ที่ล้มเหลวก็ได้เหมือนกัน

    ตอนนี้ใช้ `errors="replace"` ⇒ เข้ารหัสไม่มีทางล้ม ⇒ ได้ id ที่แตกต่างจริง
    """
    other_uuid = "3f2504e0-4f89-11d3-9a0c-0305e82c3301"
    weird = _legacy_id_from_journal({}, "uuid-\ud800-bad")
    normal = _legacy_id_from_journal({}, other_uuid)

    assert weird < 0, "id สำรองต้องติดลบเสมอ"
    # 🔑 ประเด็นของ L5: ต้อง **ไม่เท่ากับ** ค่าคงที่ที่ทุกแถวเคยได้
    assert weird != -1, "lone surrogate ต้องไม่ได้ค่า -1 แบบเดิม"
    assert weird != normal, "คนละ UUID ต้องได้คนละ id"


async def test_journal_fallback_id_is_stable_across_processes():
    """🔴 fallback ต้องให้ค่าเดิม **ทุกโปรเซส** — ห้ามพึ่ง `hash()` ของ Python.

    `hash()` ของ str ถูกใส่ salt แบบสุ่มต่อโปรเซส (PYTHONHASHSEED) ⇒ โค้ดเดิมให้ id
    ต่างกันในแต่ละ replica / หลัง restart ทุกครั้ง ⇒ เลขบนหน้าจอเปลี่ยนเองโดยที่ข้อมูล
    ไม่เปลี่ยน (วัดบน staging จาก UUID เดียวกันได้ 3 ค่า: 1376437036645411758 ·
    -4318364185880035763 · -3882699260063488080)

    เทสต์นี้รันโค้ดจริงในโปรเซสลูก 3 ตัวที่ seed ต่างกัน แล้วเทียบผล
    """
    jid = "3f2504e0-4f89-11d3-9a0c-0305e82c3301"
    backend_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def run(snippet: str, seed: str) -> str:
        out = subprocess.run(
            [sys.executable, "-c", snippet],
            cwd=backend_root, capture_output=True, text=True,
            env={**os.environ, "PYTHONHASHSEED": seed},
        )
        assert out.returncode == 0, f"โปรเซสลูกพัง (seed={seed}):\n{out.stderr}"
        return out.stdout.strip()

    seeds = ("0", "1", "12345")

    # (ก) พิสูจน์ว่ากับดักยังมีจริง — ถ้าวันหนึ่ง `hash()` กลายเป็นคงที่ เทสต์นี้จะล้ม
    #     ⇒ เป็นสัญญาณว่ากลับไปใช้ `hash()` ได้อย่างปลอดภัย (และลบ zlib ทิ้งได้)
    hashes = {run(f"print(hash({jid!r}))", s) for s in seeds}
    assert len(hashes) > 1, "เทสต์เขียวหลอก: hash() ให้ค่าเดิมทุก seed ⇒ ไม่ได้พิสูจน์อะไร"

    # (ข) ตัวจริง — fallback ของเราต้องคงที่
    ours = {
        run(
            "from services.finance.helpers import _legacy_id_from_journal as f;"
            f"print(f({{}}, {jid!r}))",
            s,
        )
        for s in seeds
    }
    assert len(ours) == 1, f"fallback ไม่คงที่ข้ามโปรเซส: {sorted(ours)}"
    assert int(ours.pop()) < 0, "id สำรองต้องติดลบเสมอ (กันชนกับ id จริงที่เป็นบวก)"


async def test_v2_transaction_id_is_the_real_legacy_id(db_pool):
    """🔴 เทสต์ถดถอยหลัก — id ที่หน้าจอได้รับต้อง = `finance_transactions.id` จริง."""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 1000.0)
    inc_cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")
    exp_cat = await _insert_category(db_pool, room_id, "ค่าอาหาร", "expense")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=inc_cat, amount=500.0,
                              description="รับบริจาค", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=exp_cat, amount=200.0,
                              description="ซื้อของ", transaction_type="expense", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )

    async with db_pool.acquire() as conn:
        await conn.execute(
            "UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id
        )
        # ยอดเงินไม่ซ้ำกัน ⇒ ใช้เป็นกุญแจจับคู่ (id บนหน้าจอต้องตรงกับแถวจริงของยอดนั้น)
        real_by_amount = {
            float(r["amount"]): r["id"]
            for r in await conn.fetch(
                "SELECT id, amount FROM finance_transactions WHERE room_id = $1 AND deleted_at IS NULL",
                room_id,
            )
        }
        # ยืนยันก่อนว่าข้อมูลตั้งต้นมี id จริงอยู่จริง — ไม่งั้นเทสต์นี้พิสูจน์ผิดเรื่อง
        meta_raw = await conn.fetchval(
            "SELECT metadata FROM journal_entries WHERE room_id = $1 AND status <> 'voided' LIMIT 1", room_id
        )
        assert "legacy_transaction_id" in str(meta_raw)

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=POST_CUTOFF, end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 2

    for item in data["items"]:
        assert item["id"] > 0, (
            f"🔴 id ติดลบ ({item['id']}) ⇒ ปุ่ม 'ยกเลิกรายการ' จะยิงไปหาแถวที่ไม่มีอยู่ "
            f"แล้วขึ้น 'ไม่พบรายการธุรกรรมนี้' — ดู [BUG 2026-09-14] ด้านบน"
        )
        assert item["id"] == real_by_amount[item["amount"]], \
            "id ต้องเป็น id ของ legacy จริง ไม่ใช่ค่าที่สังเคราะห์ขึ้นมา"


async def test_v2_transfer_id_points_at_a_real_transaction_row(db_pool):
    """โอนเงิน — metadata มีทั้ง `transfer_group_id` และ `legacy_transaction_id`.

    id ที่คืนต้องเป็นแถวจริงใน `finance_transactions` (ไม่ใช่ค่าจาก sequence)
    ไม่งั้นกดยกเลิกแล้วได้ "ไม่พบรายการธุรกรรมนี้"
    """
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc1 = await _insert_finance_account(db_pool, room_id, "กระเป๋าหลัก", 1000.0)
    acc2 = await _insert_finance_account(db_pool, room_id, "กระเป๋ารอง", 0.0)

    await FinanceService.transfer_money(
        pool=db_pool,
        req=TransferCreate(from_account_id=acc1, to_account_id=acc2, amount=100.0,
                           description="ฝาก", user_name="Owner"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )

    async with db_pool.acquire() as conn:
        await conn.execute(
            "UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id
        )
        real_ids = {
            r["id"] for r in await conn.fetch(
                "SELECT id FROM finance_transactions WHERE room_id = $1 AND deleted_at IS NULL", room_id
            )
        }

    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=POST_CUTOFF, end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 1
    assert data["items"][0]["id"] in real_ids, \
        f"id {data['items'][0]['id']} ไม่ใช่ id ของแถวจริงใน finance_transactions"


async def test_revert_transaction_accepts_the_id_from_the_transaction_list(db_pool):
    """🎯 จำลองการกดปุ่มจริงของผู้ใช้: เอา id จากรายการ → ยิงเข้า revert.

    นี่คือเส้นทางที่พังจริงบน staging (audit_logs: `entity_id` ติดลบ +
    `error_detail='ไม่พบรายการธุรกรรมนี้'`) — เทสต์นี้ **ไม่รู้ id ล่วงหน้า**
    ใช้สิ่งที่หน้าจอได้เท่านั้น ⇒ ถ้า id ที่ส่งออกไปกดไม่ได้ เทสต์นี้ล้มทันที
    """
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 1000.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=500.0,
                              description="รับบริจาค", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute(
            "UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id
        )

    # 1) หน้าจอขอรายการ
    data = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=POST_CUTOFF, end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    assert data["total_count"] == 1
    listed_id = data["items"][0]["id"]

    # 2) ครูกด "ยกเลิกรายการ" ด้วย id ที่เพิ่งเห็นบนจอ
    result = await FinanceService.revert_transaction(
        pool=db_pool, transaction_id=listed_id,
        user_id=owner, client_source="test", actor_identifier="test",
        user_name="Owner", room_id=room_id,
    )
    # 🧾 [F6] ข้อความยาวขึ้นเพราะรายรับที่บันทึกเองออก **ใบรับเงิน** (`INC-…`) ผูกกับ
    #    รายการนี้ ⇒ การยกเลิกรายการต้องยกเลิกใบนั้นด้วย (เว้นไว้ = เอกสารค้าง `active`
    #    ทั้งที่เงินถูกคืนไปแล้ว) และข้อความต้องบอกผู้ใช้ให้ครบ
    #    ⚠️ ของเดิม assert แบบเท่ากับทั้งสตริง ⇒ เปราะต่อ *ข้อความ* ไม่ใช่ต่อ *พฤติกรรม*
    #    ที่เทสต์นี้ตั้งใจพิสูจน์ (id ที่หน้าจอเห็น → ยิง revert ได้จริง) ⇒ ตรวจแบบ
    #    ต้นทาง + รูปพรรณของเลขเอกสาร แล้วยกการตรวจ "ยกเลิกจริง" ให้ข้อ 3 ข้างล่าง
    assert result["message"].startswith("ยกเลิกรายการ income")
    assert result["voided_receipts"], "รายรับที่ออกใบรับเงินแล้วต้องมีใบถูกยกเลิกตาม"
    assert all(no.startswith("INC-") for no in result["voided_receipts"])
    assert "INC-" in result["message"]

    # 3) ต้องหายจากรายการจริง — ไม่ใช่แค่ "ไม่ throw"
    after = await FinanceService.get_transactions(
        pool=db_pool, client_source="test", actor_identifier="test",
        start_date=POST_CUTOFF, end_date=date(2026, 10, 31), room_id=room_id, user_id=owner,
    )
    assert after["total_count"] == 0
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT deleted_at FROM finance_transactions WHERE id = $1", listed_id
        )
    assert row is not None and row["deleted_at"] is not None


# === [DOUBLE-ENTRY] _get_summary_v2 ===


async def test_summary_v2_aggregates_from_ledgers(db_pool):
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc1 = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    acc2 = await _insert_finance_account(db_pool, room_id, "เงินสด", 0.0)
    inc_cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")
    exp_cat = await _insert_category(db_pool, room_id, "ค่าอาหาร", "expense")

    # income 500 ไป กองกลาง, expense 200 จาก กองกลาง, income 300 ไป เงินสด
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc1, category_id=inc_cat, amount=500.0,
                              description="รับ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc1, category_id=exp_cat, amount=200.0,
                              description="จ่าย", transaction_type="expense", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc2, category_id=inc_cat, amount=300.0,
                              description="รับ2", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id)

    summary = await FinanceService.get_summary(
        pool=db_pool, client_source="test", actor_identifier="test",
        month=10, year=2026, room_id=room_id, user_id=owner,
    )
    # Net Worth = สินทรัพย์สะสม = 500 − 200 + 300 = 600
    assert float(summary["net_worth"]) == pytest.approx(600.0)
    # รายได้รวมในงวด = 500 + 300
    assert float(summary["total_income"]) == pytest.approx(800.0)
    # รายจ่ายรวมในงวด = 200
    assert float(summary["total_expense"]) == pytest.approx(200.0)
    assert summary["period"] == "2026-10"
    # expense breakdown ตาม ledger
    assert summary["expense_breakdown"][0]["category_name"] == "ค่าอาหาร"
    assert float(summary["expense_breakdown"][0]["total_amount"]) == pytest.approx(200.0)


async def test_summary_v2_net_worth_includes_opening_balance(db_pool):
    """Net Worth ต้องรวมยอดยกมา (Asset Dr) แต่ยอดยกมาไม่นับเป็นรายได้งวด"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 5000.0)
    async with db_pool.acquire() as conn:
        asset_ledger_id = await conn.fetchval(
            "SELECT id FROM accounting_ledgers WHERE room_id = $1 AND legacy_account_id = $2", room_id, acc
        )
        equity_ledger_id = await conn.fetchval(
            "SELECT id FROM accounting_ledgers WHERE room_id = $1 AND account_code = '3000'", room_id
        )
        if not equity_ledger_id:
            equity_ledger_id = await conn.fetchval(
                """INSERT INTO accounting_ledgers (room_id, account_code, account_name, account_type, description)
                   VALUES ($1, '3000', 'ทุน-ยอดยกมา', 'equity', 'test') RETURNING id""", room_id
            )
    await _insert_opening_balance(db_pool, room_id, asset_ledger_id, 5000.0, equity_ledger_id)
    # เพิ่มรายได้งวดถัดมา (ต.ค.)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=700.0,
                              description="รับ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1 AND reference_type <> 'opening_balance'", room_id)

    summary = await FinanceService.get_summary(
        pool=db_pool, client_source="test", actor_identifier="test",
        month=10, year=2026, room_id=room_id, user_id=owner,
    )
    # Net Worth = 5000 (ยกมา) + 700 (รายได้)
    assert float(summary["net_worth"]) == pytest.approx(5700.0)
    # รายได้งวด = 700 เท่านั้น (ไม่รวมยอดยกมา 5000)
    assert float(summary["total_income"]) == pytest.approx(700.0)
    assert float(summary["total_expense"]) == pytest.approx(0.0)


# === [ROUTER] export_transactions_excel ===


async def test_export_router_post_cutoff_uses_v2(db_pool):
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    inc_cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")
    exp_cat = await _insert_category(db_pool, room_id, "ค่าอาหาร", "expense")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=inc_cat, amount=100.0,
                              description="รับ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=exp_cat, amount=30.0,
                              description="จ่าย", transaction_type="expense", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id)

    import io
    excel_file = await FinanceService.export_transactions_excel(
        pool=db_pool, req=FinanceExportRequest(month=10, year=2026),
        client_source="test", actor_identifier="test", room_id=room_id, user_id=owner,
    )
    assert isinstance(excel_file, io.BytesIO)

    import openpyxl
    wb = openpyxl.load_workbook(excel_file)
    assert wb.sheetnames == [
        "สรุปยอด", "ประวัติรายการ", "สรุปรายหมวดหมู่",
        "สรุปโปรเจคเก็บเงิน (Fee)", "ทะเบียนลูกหนี้ (AR)",
        # ⚖️ [P5] ชีตอายุหนี้แทรกก่อนรายเดือน (ตามลำดับที่ export.py สร้าง)
        "รายงานอายุหนี้",
        "สรุปรายเดือน (Monthly)",
    ]

    ws_summary = wb["สรุปยอด"]
    by_label = {row[0]: row[1] for row in ws_summary.values if row[0] and isinstance(row[1], (int, float))}
    assert by_label["รายรับรวม"] == 100.0
    assert by_label["รายจ่ายรวม"] == 30.0

    ws_data = wb["ประวัติรายการ"]
    rows = list(ws_data.values)
    assert len(rows) == 3  # header + 2 rows
    data_rows = rows[1:]
    income_rows = [r for r in data_rows if r[3] == "รายรับ"]
    expense_rows = [r for r in data_rows if r[3] == "รายจ่าย"]
    assert len(income_rows) == 1 and income_rows[0][4] == 100.0
    assert len(expense_rows) == 1 and expense_rows[0][5] == 30.0


async def test_export_router_no_filter_uses_legacy(db_pool):
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=100.0,
                              description="รายการ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    excel_file = await FinanceService.export_transactions_excel(
        pool=db_pool, req=FinanceExportRequest(),
        client_source="test", actor_identifier="test", room_id=room_id, user_id=owner,
    )
    import openpyxl
    wb = openpyxl.load_workbook(excel_file)
    rows = list(wb["ประวัติรายการ"].values)
    assert len(rows) == 2  # header + 1 row


# === [DOUBLE-ENTRY] get_trial_balance ===


async def test_trial_balance_is_balanced_and_lists_ledgers(db_pool):
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=250.0,
                              description="รับ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )

    tb = await FinanceService.get_trial_balance(
        pool=db_pool, room_id=room_id, user_id=owner, client_source="test", actor_identifier="test",
    )
    assert tb["is_balanced"] is True
    # Dr รวม = Cr รวม (250 ทั้งคู่)
    assert float(tb["total_debit"]) == pytest.approx(250.0)
    assert float(tb["total_credit"]) == pytest.approx(250.0)

    ledgers = tb["ledgers"]
    types = {l["account_type"] for l in ledgers}
    assert "asset" in types and "revenue" in types
    asset = next(l for l in ledgers if l["account_type"] == "asset")
    revenue = next(l for l in ledgers if l["account_type"] == "revenue")
    assert asset["balance"] == pytest.approx(250.0)   # Dr − Cr
    assert revenue["balance"] == pytest.approx(250.0)  # Cr − Dr


async def test_trial_balance_as_of_date(db_pool):
    """as_of_date ก่อนรายการ → ยอดเป็น 0"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=250.0,
                              description="รับ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id)

    tb = await FinanceService.get_trial_balance(
        pool=db_pool, room_id=room_id, user_id=owner, client_source="test", actor_identifier="test",
        as_of_date=date(2026, 9, 30),
    )
    assert float(tb["total_debit"]) == pytest.approx(0.0)
    assert float(tb["total_credit"]) == pytest.approx(0.0)
    assert tb["is_balanced"] is True


async def test_trial_balance_excludes_voided_journal(db_pool):
    """งบทดลอง (ไม่ระบุ as_of — มองทั้งช่วง) ต้องไม่รวมบิลที่ void แล้ว.
    เดิม SUM รวมเส้นของบิล void (LEFT JOIN JE + เงื่อนไขใน ON) → Dr/Cr รวมเกินจริง"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    async def _add(amount: float, desc: str) -> None:
        await FinanceService.add_transaction(
            pool=db_pool,
            req=TransactionCreate(account_id=acc, category_id=cat, amount=amount,
                                  description=desc, transaction_type="income", user_name="Owner",
                                  payee_name="คู่กรณีทดสอบ"),
            user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
        )

    await _add(300.0, "รับจริง")          # ยังใช้งาน → ต้องนับ
    await _add(500.0, "รับแล้วยกเลิก")    # โดน void → ต้องไม่นับ
    async with db_pool.acquire() as conn:
        await conn.execute(
            "UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id
        )
        # ยกเลิกบิลที่ 2 (จำลอง Revert → status='voided' แต่ journal_lines ยังอยู่)
        await conn.execute(
            """UPDATE journal_entries SET status = 'voided'
               WHERE room_id = $1 AND description = 'รับแล้วยกเลิก'""", room_id
        )

    # 🐛 เดิม: total_debit/credit = 800 (เส้น 500 ของบิล void ยังถูกบวก) — หลังแก้ต้องเป็น 300
    tb = await FinanceService.get_trial_balance(
        pool=db_pool, room_id=room_id, user_id=owner, client_source="test", actor_identifier="test",
    )
    assert float(tb["total_debit"]) == pytest.approx(300.0)
    assert float(tb["total_credit"]) == pytest.approx(300.0)
    assert tb["is_balanced"] is True
    asset = next(l for l in tb["ledgers"] if l["account_type"] == "asset")
    assert asset["balance"] == pytest.approx(300.0)

    # as_of หลังงวด — หลัง rewrite ยังคงกรอง void + ตัดรายการหลังวันเดียวกันถูกต้อง
    tb_asof = await FinanceService.get_trial_balance(
        pool=db_pool, room_id=room_id, user_id=owner, client_source="test", actor_identifier="test",
        as_of_date=date(2026, 10, 31),
    )
    assert float(tb_asof["total_debit"]) == pytest.approx(300.0)
    assert float(tb_asof["total_credit"]) == pytest.approx(300.0)
    assert tb_asof["is_balanced"] is True


# === [DOUBLE-ENTRY] get_income_statement ===


async def test_income_statement_calculates_net_income(db_pool):
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    inc_cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")
    exp_cat = await _insert_category(db_pool, room_id, "ค่าอาหาร", "expense")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=inc_cat, amount=500.0,
                              description="รับ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=exp_cat, amount=120.0,
                              description="จ่าย", transaction_type="expense", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id)

    stmt = await FinanceService.get_income_statement(
        pool=db_pool, room_id=room_id, start_date=POST_CUTOFF, end_date=date(2026, 10, 31),
        client_source="test", actor_identifier="test", user_id=owner,
    )
    assert float(stmt["total_revenue"]) == pytest.approx(500.0)
    assert float(stmt["total_expense"]) == pytest.approx(120.0)
    assert float(stmt["net_income"]) == pytest.approx(380.0)
    assert stmt["revenues"][0]["account_name"] == "เงินบริจาค"
    assert stmt["expenses"][0]["account_name"] == "ค่าอาหาร"


async def test_income_statement_excludes_opening_balance(db_pool):
    """ยอดยกมาไม่นับเป็นรายได้"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 5000.0)
    async with db_pool.acquire() as conn:
        asset_ledger_id = await conn.fetchval(
            "SELECT id FROM accounting_ledgers WHERE room_id = $1 AND legacy_account_id = $2", room_id, acc
        )
        equity_ledger_id = await conn.fetchval(
            "SELECT id FROM accounting_ledgers WHERE room_id = $1 AND account_code = '3000'", room_id
        )
        if not equity_ledger_id:
            equity_ledger_id = await conn.fetchval(
                """INSERT INTO accounting_ledgers (room_id, account_code, account_name, account_type, description)
                   VALUES ($1, '3000', 'ทุน-ยอดยกมา', 'equity', 'test') RETURNING id""", room_id
            )
    await _insert_opening_balance(db_pool, room_id, asset_ledger_id, 5000.0, equity_ledger_id)

    stmt = await FinanceService.get_income_statement(
        pool=db_pool, room_id=room_id, start_date=POST_CUTOFF, end_date=date(2026, 10, 31),
        client_source="test", actor_identifier="test", user_id=owner,
    )
    assert float(stmt["total_revenue"]) == pytest.approx(0.0)
    assert float(stmt["net_income"]) == pytest.approx(0.0)


# === RBAC: v2 methods ต้องเช็คสมาชิกเหมือนเดิม ===


async def test_v2_reads_require_membership(db_pool):
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    outsider = await _insert_user(db_pool, first_name="Outsider", last_name="User")

    with pytest.raises(ForbiddenError):
        await FinanceService.get_transactions(
            pool=db_pool, client_source="test", actor_identifier="test",
            start_date=POST_CUTOFF, end_date=date(2026, 10, 31), room_id=room_id, user_id=outsider,
        )
    with pytest.raises(ForbiddenError):
        await FinanceService.get_trial_balance(
            pool=db_pool, room_id=room_id, user_id=outsider, client_source="test", actor_identifier="test",
        )
    with pytest.raises(ForbiddenError):
        await FinanceService.get_income_statement(
            pool=db_pool, room_id=room_id, start_date=POST_CUTOFF, end_date=date(2026, 10, 31),
            client_source="test", actor_identifier="test", user_id=outsider,
        )


# =====================================================================
# HTTP layer — trial-balance & income-statement endpoints
# =====================================================================
from fastapi.testclient import TestClient
from core.config import settings


async def test_income_statement_start_before_cutoff_clamps(db_pool):
    """[CLAMP] ช่วงเริ่มก่อน 1 ก.ย. → ดัน start ขึ้นเป็น 1 ก.ย. + note (ยังเห็นข้อมูลหลังเส้น)"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=500.0,
                              description="รายได้ ต.ค.", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute(
            """UPDATE journal_entries SET transaction_date = '2026-10-10 09:00:00'
               WHERE room_id = $1 AND reference_type = 'manual_transaction'""", room_id
        )

    data = await FinanceService.get_income_statement(
        pool=db_pool, room_id=room_id, start_date=date(2026, 8, 1), end_date=date(2026, 10, 31),
        client_source="test", actor_identifier="test", user_id=owner,
    )
    # ยังคงตอบ start/end เดิม (สำหรับ frontend) แต่มี note แจ้งว่าถูก clamp
    assert data["start_date"] == "2026-08-01"
    assert data["total_revenue"] == pytest.approx(500.0)
    assert data["note"]
    assert data["revenues"][0]["amount"] == pytest.approx(500.0)


async def test_income_statement_entirely_before_cutoff_empty(db_pool):
    """[CLAMP] ทั้งช่วงก่อน 1 ก.ย. → งบเป็นศูนย์ + note (journal ยังไม่มีข้อมูล)"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)

    data = await FinanceService.get_income_statement(
        pool=db_pool, room_id=room_id, start_date=date(2026, 8, 1), end_date=date(2026, 8, 31),
        client_source="test", actor_identifier="test", user_id=owner,
    )
    assert data["revenues"] == []
    assert data["expenses"] == []
    assert data["total_revenue"] == 0.0
    assert data["total_expense"] == 0.0
    assert data["net_income"] == 0.0
    assert data["note"]


async def test_trial_balance_as_of_before_cutoff_empty(db_pool):
    """[CLAMP] trial balance ณ วันที่ก่อน 1 ก.ย. → ว่าง + note (งบทดลองเป็นบัญชีคู่)"""
    owner = await _insert_user(db_pool)
    room_id = await _insert_room(db_pool, owner)

    data = await FinanceService.get_trial_balance(
        pool=db_pool, room_id=room_id, client_source="test", actor_identifier="test",
        user_id=owner, as_of_date=date(2026, 8, 31),
    )
    assert data["ledgers"] == []
    assert data["total_debit"] == 0.0
    assert data["total_credit"] == 0.0
    assert data["is_balanced"] is True
    assert data["note"]


def _room_api(target_id: int, path: str) -> str:
    return f"/api/classroom/{target_id}{path}?target_type=room"


def _web_headers(user_id: int) -> dict:
    from jose import jwt
    token = jwt.encode(
        {"user_id": user_id, "exp": 9999999999},
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )
    return {"Authorization": f"Bearer {token}"}


async def test_http_trial_balance_endpoint_200(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Admin", last_name="Owner")
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=250.0,
                              description="รับ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id)

    resp = client.get(_room_api(room_id, "/finance/trial-balance"), headers=_web_headers(owner))
    assert resp.status_code == 200
    body = resp.json()
    assert body["is_balanced"] is True
    assert float(body["total_debit"]) == pytest.approx(250.0)
    assert float(body["total_credit"]) == pytest.approx(250.0)
    assert any(l["account_type"] == "asset" for l in body["ledgers"])
    assert any(l["account_type"] == "revenue" for l in body["ledgers"])


async def test_http_trial_balance_as_of_query_200(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Admin", last_name="Owner")
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=cat, amount=250.0,
                              description="รับ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id)

    resp = client.get(
        _room_api(room_id, "/finance/trial-balance") + "&as_of_date=2026-09-30",
        headers=_web_headers(owner),
    )
    assert resp.status_code == 200
    assert float(resp.json()["total_debit"]) == pytest.approx(0.0)


async def test_http_income_statement_endpoint_200(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Admin", last_name="Owner")
    room_id = await _insert_room(db_pool, owner)
    acc = await _insert_finance_account(db_pool, room_id, "กองกลาง", 0.0)
    inc_cat = await _insert_category(db_pool, room_id, "เงินบริจาค", "income")
    exp_cat = await _insert_category(db_pool, room_id, "ค่าอาหาร", "expense")

    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=inc_cat, amount=500.0,
                              description="รับ", transaction_type="income", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    await FinanceService.add_transaction(
        pool=db_pool,
        req=TransactionCreate(account_id=acc, category_id=exp_cat, amount=120.0,
                              description="จ่าย", transaction_type="expense", user_name="Owner",
                              payee_name="คู่กรณีทดสอบ"),
        user_id=owner, client_source="test", actor_identifier="test", room_id=room_id,
    )
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE journal_entries SET transaction_date = '2026-10-10' WHERE room_id = $1", room_id)

    resp = client.get(
        _room_api(room_id, "/finance/income-statement") + "&start_date=2026-10-01&end_date=2026-10-31",
        headers=_web_headers(owner),
    )
    assert resp.status_code == 200
    body = resp.json()
    assert float(body["total_revenue"]) == pytest.approx(500.0)
    assert float(body["total_expense"]) == pytest.approx(120.0)
    assert float(body["net_income"]) == pytest.approx(380.0)


async def test_http_income_statement_requires_membership_403(client, db_pool):
    owner = await _insert_user(db_pool, first_name="Admin", last_name="Owner")
    room_id = await _insert_room(db_pool, owner)
    outsider = await _insert_user(db_pool, first_name="Outsider", last_name="User")

    resp = client.get(
        _room_api(room_id, "/finance/income-statement") + "&start_date=2026-10-01&end_date=2026-10-31",
        headers=_web_headers(outsider),
    )
    assert resp.status_code == 403
