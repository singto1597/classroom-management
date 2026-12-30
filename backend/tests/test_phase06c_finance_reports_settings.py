"""📊 [SyncRoom v3 · Phase 06C] End-to-end Integration Tests (Items 59–67).

Verifies real PostgreSQL + HTTP + ledger/snapshot/PDF-HTML contracts for:
1. Item 59 (Budgets):
   - Create budget for current Thai month, reject exact duplicate (400), reject
     reversed dates (400), count real expenses + flag `is_over=True`, overlap
     query works on 1-day slice, empty future period returns 0, soft delete sets
     `deleted_at IS NOT NULL`.
2. Item 60 (Receivables Aging):
   - Project + fine bills split accurately; `as_of` changes `overdue_days` and
     buckets accurately; `due_date == as_of` is `not_due` (0 overdue);
     non-member receives 403.
3. Item 61 (Financial Statements):
   - Trial Balance `total_debit == total_credit` & `is_balanced=True` matching
     direct SQL sum of `journal_lines`.
   - Income Statement `net_income == total_revenue - total_expense`, excluding
     transfers, opening balances, and advance-payment credit top-ups.
   - Balance Sheet `assets_total == liability_total + equity_total + retained_earnings`
     including advance-payment liability (`2099`), `is_balanced=True`.
   - Pre-cutoff (`2026-08-31`) clamps to empty + Thai note; empty future period
     returns 0 gracefully.
4. Items 62–63 (Acknowledgements):
   - 0 selected students rejected (400); 2 selected students issued with
     `include_invoice=True`; idempotency replay reuses same ACK; replay with
     different `student_ids` returns 409.
   - Paying student 1 AFTER issuing ACK does NOT change the ACK snapshot amount.
   - Unknown receipt_no returns 404 (never falls back); non-member returns 403.
   - Void requires reason, keeps `finance_ack_entries` intact, blocks double void (409).
5. Items 64–66 (Monthly Reports):
   - Create draft with `closing_cash == opening_cash + total_income - total_expense`.
   - Duplicate active period returns 409; empty period without baseline succeeds cleanly.
   - Finalize with mismatched cash (`closing - 100`) returns 400; exact match
     transitions to `final` (`variance == 0`); re-finalize returns 409.
   - Next month inherits `closing_cash` from previous `final` report; void latest
     allows creating `-v2`; unknown report ID returns 404; HTML render embeds
     static Thai fonts with zero unresolved `{{`.
6. Item 67 (Finance Settings & Payment Channels):
   - Create wallet & category (immediately visible in `/finance/categories`).
   - Sync students into `finance_people`; update `receipt_note` & defaults.
   - Create PromptPay + Bank Transfer channels (masked IDs only — raw secrets
     never leak), toggle primary channel, render real PromptPay QR SVG.
"""
import calendar
from datetime import date, datetime, timedelta
import random
import uuid

from jose import jwt
import pytest

from core.config import settings
from services.finance.constants import THAI_TZ
from services.finance.pdf import render_receipt_html
from services.finance_service import FinanceService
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
    suffix = random.randint(100_000, 999_999)
    async with pool.acquire() as conn:
        return await conn.fetchval(
            """INSERT INTO users (email, prefix, first_name, last_name, phone_number)
               VALUES ($1, 'นาย', $2, $3, $4) RETURNING id""",
            f"p6c_{suffix}_{uuid.uuid4().hex[:6]}@test.local",
            first_name,
            last_name,
            f"08{random.randint(10000000, 99999999)}",
        )


async def _setup_room(pool):
    admin_uid = await _create_user(pool, "เหรัญญิก", "หกซี")
    res = await RoomManagementService.create_room(
        pool=pool,
        room_name=f"ม.6/6C-{random.randint(10000, 99999)}",
        user_id=admin_uid,
        client_source="WEB_APP",
        actor_identifier=f"user_id:{admin_uid}",
    )
    room_id = res["room_id"]

    s1_uid = await _create_user(pool, "นักเรียนหนึ่ง", "ทดสอบ")
    s2_uid = await _create_user(pool, "นักเรียนสอง", "ทดสอบ")
    s3_uid = await _create_user(pool, "นักเรียนสาม", "ทดสอบ")
    outsider_uid = await _create_user(pool, "คนนอก", "ห้องอื่น")

    async with pool.acquire() as conn:
        s1_id = await conn.fetchval(
            """INSERT INTO students (room_id, user_id, student_no, student_id, status, is_admin, permissions)
               VALUES ($1, $2, 1, '66001', 'active', FALSE, '[]'::jsonb) RETURNING id""",
            room_id, s1_uid,
        )
        s2_id = await conn.fetchval(
            """INSERT INTO students (room_id, user_id, student_no, student_id, status, is_admin, permissions)
               VALUES ($1, $2, 2, '66002', 'active', FALSE, '[]'::jsonb) RETURNING id""",
            room_id, s2_uid,
        )
        s3_id = await conn.fetchval(
            """INSERT INTO students (room_id, user_id, student_no, student_id, status, is_admin, permissions)
               VALUES ($1, $2, 3, '66003', 'active', FALSE, '[]'::jsonb) RETURNING id""",
            room_id, s3_uid,
        )

    admin_hdr = _web_headers(admin_uid)
    member_hdr = _web_headers(s1_uid)
    outsider_hdr = _web_headers(outsider_uid)
    return {
        "room_id": room_id,
        "admin_uid": admin_uid,
        "admin_hdr": admin_hdr,
        "member_hdr": member_hdr,
        "outsider_hdr": outsider_hdr,
        "s1_id": s1_id,
        "s2_id": s2_id,
        "s3_id": s3_id,
    }


def _month_range(d: date) -> tuple[date, date]:
    last = calendar.monthrange(d.year, d.month)[1]
    return date(d.year, d.month, 1), date(d.year, d.month, last)


async def test_phase06c_budgets_aging_and_statements(client, db_pool, clean_database):
    """Items 59, 60, 61: Budgets, Receivables Aging, Financial Statements vs real journal."""
    ctx = await _setup_room(db_pool)
    room_id = ctx["room_id"]
    admin_hdr = ctx["admin_hdr"]
    outsider_hdr = ctx["outsider_hdr"]
    s1_id, s2_id = ctx["s1_id"], ctx["s2_id"]

    # Ensure two wallets and categories exist
    r = client.post(
        f"{API}/{room_id}/finance/accounts?target_type=room",
        json={"account_name": "เงินสดห้องหลัก", "initial_balance": 2000.0, "account_kind": "cash", "user_name": "เหรัญญิก"},
        headers=admin_hdr,
    )
    assert r.status_code == 200, r.text
    r = client.post(
        f"{API}/{room_id}/finance/accounts?target_type=room",
        json={"account_name": "บัญชีธนาคารห้อง", "initial_balance": 1000.0, "account_kind": "transfer", "user_name": "เหรัญญิก"},
        headers=admin_hdr,
    )
    assert r.status_code == 200, r.text
    accounts = client.get(f"{API}/{room_id}/finance/accounts?target_type=room", headers=admin_hdr).json()
    w1 = next(a for a in accounts if a["account_name"] == "เงินสดห้องหลัก")
    w2 = next(a for a in accounts if a["account_name"] == "บัญชีธนาคารห้อง")

    r = client.post(
        f"{API}/{room_id}/finance/categories?target_type=room",
        json={"category_name": "ค่าอุปกรณ์กิจกรรม6C", "category_type": "expense", "user_name": "เหรัญญิก"},
        headers=admin_hdr,
    )
    assert r.status_code == 200, r.text
    cats = client.get(f"{API}/{room_id}/finance/categories?target_type=room", headers=admin_hdr).json()
    exp_cat = next(c for c in cats if c["category_name"] == "ค่าอุปกรณ์กิจกรรม6C")

    # ── Item 59: Budgets ────────────────────────────────────────────────
    today_thai = datetime.now(THAI_TZ).date()
    m_start, m_end = _month_range(today_thai)

    # Reversed date range → 400 or 422 (Pydantic model validator rejects before service)
    r_rev = client.post(
        f"{API}/{room_id}/finance/budgets?target_type=room",
        json={
            "category_id": exp_cat["id"],
            "amount": 500.0,
            "start_date": m_end.isoformat(),
            "end_date": m_start.isoformat(),
            "user_name": "เหรัญญิก",
        },
        headers=admin_hdr,
    )
    assert r_rev.status_code in (400, 422)

    # Valid monthly budget 500 THB
    r_ok = client.post(
        f"{API}/{room_id}/finance/budgets?target_type=room",
        json={
            "category_id": exp_cat["id"],
            "amount": 500.0,
            "start_date": m_start.isoformat(),
            "end_date": m_end.isoformat(),
            "note": "งบอุปกรณ์",
            "user_name": "เหรัญญิก",
        },
        headers=admin_hdr,
    )
    assert r_ok.status_code == 200, r_ok.text

    # Exact duplicate range → 400
    r_dup = client.post(
        f"{API}/{room_id}/finance/budgets?target_type=room",
        json={
            "category_id": exp_cat["id"],
            "amount": 800.0,
            "start_date": m_start.isoformat(),
            "end_date": m_end.isoformat(),
            "user_name": "เหรัญญิก",
        },
        headers=admin_hdr,
    )
    assert r_dup.status_code == 400

    # Spend 650 THB in that category → exceeds 500 budget
    r_exp = client.post(
        f"{API}/{room_id}/finance/transactions?target_type=room",
        json={
            "account_id": w1["id"],
            "category_id": exp_cat["id"],
            "transaction_type": "expense",
            "amount": 650.0,
            "description": "ซื้อกระดาษและสี",
            "payee_name": "ร้านเครื่องเขียน 6C",
            "user_name": "เหรัญญิก",
        },
        headers=admin_hdr,
    )
    assert r_exp.status_code == 200, r_exp.text

    # Overview for full month & 1-day overlapping slice
    ov = client.get(
        f"{API}/{room_id}/finance/budgets/overview?target_type=room"
        f"&start_date={m_start.isoformat()}&end_date={m_end.isoformat()}",
        headers=admin_hdr,
    )
    assert ov.status_code == 200, ov.text
    ov_body = ov.json()
    assert ov_body["over_count"] == 1
    assert ov_body["total_budget"] == pytest.approx(500.0)
    assert ov_body["total_used"] == pytest.approx(650.0)
    b_item = ov_body["items"][0]
    assert b_item["is_over"] is True
    assert b_item["remaining"] == pytest.approx(-150.0)
    budget_id = b_item["budget_id"]

    # Overlap check: 1-day slice on today_thai still includes the monthly budget
    ov_slice = client.get(
        f"{API}/{room_id}/finance/budgets/overview?target_type=room"
        f"&start_date={today_thai.isoformat()}&end_date={today_thai.isoformat()}",
        headers=admin_hdr,
    )
    assert ov_slice.status_code == 200
    assert len(ov_slice.json()["items"]) == 1

    # Empty future period
    ov_empty = client.get(
        f"{API}/{room_id}/finance/budgets/overview?target_type=room"
        f"&start_date=2029-05-01&end_date=2029-05-31",
        headers=admin_hdr,
    )
    assert ov_empty.status_code == 200
    assert ov_empty.json()["items"] == []
    assert ov_empty.json()["total_budget"] == 0.0

    # Soft delete budget and verify DB
    r_del = client.request(
        "DELETE",
        f"{API}/{room_id}/finance/budgets/{budget_id}?target_type=room",
        json={"user_name": "เหรัญญิก"},
        headers=admin_hdr,
    )
    assert r_del.status_code == 200, r_del.text
    async with db_pool.acquire() as conn:
        del_at = await conn.fetchval(
            "SELECT deleted_at FROM finance_budgets WHERE id = $1", budget_id
        )
    assert del_at is not None

    # ── Item 60: Receivables Aging ──────────────────────────────────────
    proj_due = today_thai - timedelta(days=15)
    r_col = client.post(
        f"{API}/{room_id}/finance/collections?target_type=room",
        json={
            "title": "ค่าบำรุงห้อง6C",
            "amount": 200.0,
            "due_date": proj_due.isoformat(),
            "student_ids": [s1_id, s2_id],
            "user_name": "เหรัญญิก",
        },
        headers=admin_hdr,
    )
    assert r_col.status_code == 200, r_col.text

    # Create fine type + issue 1 fine due in +5 days
    r_ft = client.post(
        f"{API}/{room_id}/finance/fine-types?target_type=room",
        json={"name": "มาสาย6C", "default_amount": 100.0, "due_days": 5},
        headers=admin_hdr,
    )
    assert r_ft.status_code == 200, r_ft.text
    ft_id = r_ft.json()["id"]
    fine_due = today_thai + timedelta(days=5)
    r_fine = client.post(
        f"{API}/{room_id}/finance/fines?target_type=room",
        json={
            "fine_type_id": ft_id,
            "students": [{"student_id": s1_id, "amount": 100.0}],
            "incident_date": today_thai.isoformat(),
            "due_date": fine_due.isoformat(),
            "reason": "ทดสอบอายุหนี้ค่าปรับ",
            "idempotency_key": str(uuid.uuid4()),
            "user_name": "เหรัญญิก",
        },
        headers=admin_hdr,
    )
    assert r_fine.status_code == 200, r_fine.text

    # Aging as of today_thai
    r_age = client.get(
        f"{API}/{room_id}/finance/receivables/aging?target_type=room&as_of={today_thai.isoformat()}",
        headers=admin_hdr,
    )
    assert r_age.status_code == 200, r_age.text
    age = r_age.json()
    assert age["project_total"] == pytest.approx(400.0)
    assert age["fine_total"] == pytest.approx(100.0)
    assert age["grand_total"] == pytest.approx(500.0)
    fine_rows = [row for row in age["rows"] if row["collection_kind"] == "fine"]
    proj_rows = [row for row in age["rows"] if row["collection_kind"] != "fine"]
    assert len(fine_rows) == 1
    assert fine_rows[0]["overdue_days"] == 0
    assert fine_rows[0]["bucket"] == "not_due"
    assert len(proj_rows) == 2
    assert all(p["overdue_days"] == 15 and p["bucket"] == "1_30" for p in proj_rows)

    # Boundary: as_of == fine.due_date → still not_due (0 overdue)
    r_age_due = client.get(
        f"{API}/{room_id}/finance/receivables/aging?target_type=room&as_of={fine_due.isoformat()}",
        headers=admin_hdr,
    )
    assert r_age_due.status_code == 200
    f_row_due = next(r for r in r_age_due.json()["rows"] if r["collection_kind"] == "fine")
    assert f_row_due["overdue_days"] == 0
    assert f_row_due["bucket"] == "not_due"

    # Advance as_of by +40 days → fine becomes 35 days overdue (31_60), project becomes 55 days (31_60)
    later = today_thai + timedelta(days=40)
    r_age_later = client.get(
        f"{API}/{room_id}/finance/receivables/aging?target_type=room&as_of={later.isoformat()}",
        headers=admin_hdr,
    )
    assert r_age_later.status_code == 200
    later_rows = r_age_later.json()["rows"]
    f_later = next(r for r in later_rows if r["collection_kind"] == "fine")
    assert f_later["overdue_days"] == 35
    assert f_later["bucket"] == "31_60"

    # Non-member cannot access aging
    assert client.get(
        f"{API}/{room_id}/finance/receivables/aging?target_type=room",
        headers=outsider_hdr,
    ).status_code == 403

    # ── Item 61: Financial Statements ───────────────────────────────────
    # Add advance-payment credit top-up (liability 2099) + internal wallet transfer (not revenue/expense)
    r_topup = client.post(
        f"{API}/{room_id}/finance/credits?target_type=room",
        json={
            "student_id": s1_id,
            "amount": 300.0,
            "paid_to_account_id": w1["id"],
            "note": "ฝากล่วงหน้าทดสอบงบดุล",
            "user_name": "เหรัญญิก",
            "idempotency_key": str(uuid.uuid4()),
        },
        headers=admin_hdr,
    )
    assert r_topup.status_code == 200, r_topup.text

    r_tr = client.post(
        f"{API}/{room_id}/finance/transfer?target_type=room",
        json={
            "from_account_id": w1["id"],
            "to_account_id": w2["id"],
            "amount": 100.0,
            "description": "โอนระหว่างกระเป๋าทดสอบงบ",
            "user_name": "เหรัญญิก",
        },
        headers=admin_hdr,
    )
    assert r_tr.status_code == 200, r_tr.text

    # Trial Balance: Dr == Cr and matches direct SQL on journal_lines
    r_tb = client.get(
        f"{API}/{room_id}/finance/trial-balance?target_type=room&as_of_date={today_thai.isoformat()}",
        headers=admin_hdr,
    )
    assert r_tb.status_code == 200, r_tb.text
    tb = r_tb.json()
    assert tb["is_balanced"] is True
    assert tb["total_debit"] == pytest.approx(tb["total_credit"])
    assert tb["total_debit"] > 0

    async with db_pool.acquire() as conn:
        sql_totals = await conn.fetchrow(
            """SELECT COALESCE(SUM(L.debit), 0) AS dr, COALESCE(SUM(L.credit), 0) AS cr
                 FROM journal_lines L
                 JOIN journal_entries JE ON L.journal_entry_id = JE.id
                 JOIN accounting_ledgers AL ON L.ledger_id = AL.id
                WHERE AL.room_id = $1 AND AL.is_active = TRUE
                  AND JE.deleted_at IS NULL AND JE.status <> 'voided'""",
            room_id,
        )
    assert tb["total_debit"] == pytest.approx(float(sql_totals["dr"]))
    assert tb["total_credit"] == pytest.approx(float(sql_totals["cr"]))

    # Income Statement: net_income == revenue - expense, transfer/topup excluded
    r_is = client.get(
        f"{API}/{room_id}/finance/income-statement?target_type=room"
        f"&start_date={m_start.isoformat()}&end_date={m_end.isoformat()}",
        headers=admin_hdr,
    )
    assert r_is.status_code == 200, r_is.text
    inc_stmt = r_is.json()
    assert inc_stmt["total_revenue"] == pytest.approx(500.0)  # 400 project + 100 fine (no 300 topup, no 100 transfer)
    assert inc_stmt["total_expense"] == pytest.approx(650.0)  # 650 expense (no 100 transfer)
    assert inc_stmt["net_income"] == pytest.approx(inc_stmt["total_revenue"] - inc_stmt["total_expense"])

    # Balance Sheet: assets == liabilities + equity + retained_earnings, includes 300 advance liability
    r_bs = client.get(
        f"{API}/{room_id}/finance/balance-sheet?target_type=room&as_of_date={today_thai.isoformat()}",
        headers=admin_hdr,
    )
    assert r_bs.status_code == 200, r_bs.text
    bs = r_bs.json()
    assert bs["is_balanced"] is True
    assert bs["liability_total"] == pytest.approx(300.0)
    assert bs["assets_total"] == pytest.approx(bs["total_liabilities_and_equity"])
    assert bs["total_liabilities_and_equity"] == pytest.approx(
        bs["liability_total"] + bs["equity_total"] + bs["retained_earnings"]
    )

    # Pre-cutoff date (2026-08-31) returns empty + clamp note across all 3 statements
    for url in (
        f"{API}/{room_id}/finance/trial-balance?target_type=room&as_of_date=2026-08-31",
        f"{API}/{room_id}/finance/balance-sheet?target_type=room&as_of_date=2026-08-31",
        f"{API}/{room_id}/finance/income-statement?target_type=room&start_date=2026-08-01&end_date=2026-08-31",
    ):
        resp = client.get(url, headers=admin_hdr)
        assert resp.status_code == 200
        body = resp.json()
        assert body.get("note") and "2026-09-01" in body["note"]

    # Empty future period in Income Statement
    r_is_empty = client.get(
        f"{API}/{room_id}/finance/income-statement?target_type=room"
        f"&start_date=2029-05-01&end_date=2029-05-31",
        headers=admin_hdr,
    )
    assert r_is_empty.status_code == 200
    assert r_is_empty.json()["revenues"] == []
    assert r_is_empty.json()["expenses"] == []
    assert r_is_empty.json()["net_income"] == 0.0


async def test_phase06c_ack_monthly_reports_and_settings(client, db_pool, clean_database):
    """Items 62–67: Acknowledgements, Monthly Reports, and Finance Settings/Channels."""
    ctx = await _setup_room(db_pool)
    room_id = ctx["room_id"]
    admin_hdr = ctx["admin_hdr"]
    member_hdr = ctx["member_hdr"]
    outsider_hdr = ctx["outsider_hdr"]
    s1_id, s2_id, s3_id = ctx["s1_id"], ctx["s2_id"], ctx["s3_id"]

    # Create wallet + 3 debtors (200 THB each)
    r = client.post(
        f"{API}/{room_id}/finance/accounts?target_type=room",
        json={"account_name": "กระเป๋าเงินสด6C", "initial_balance": 1000.0, "account_kind": "cash", "user_name": "เหรัญญิก"},
        headers=admin_hdr,
    )
    assert r.status_code == 200
    accounts = client.get(f"{API}/{room_id}/finance/accounts?target_type=room", headers=admin_hdr).json()
    wallet = next(a for a in accounts if a["account_name"] == "กระเป๋าเงินสด6C")

    r_col = client.post(
        f"{API}/{room_id}/finance/collections?target_type=room",
        json={
            "title": "ค่าเสื้อห้อง6C",
            "amount": 250.0,
            "due_date": (datetime.now(THAI_TZ).date() + timedelta(days=7)).isoformat(),
            "student_ids": [s1_id, s2_id, s3_id],
            "user_name": "เหรัญญิก",
        },
        headers=admin_hdr,
    )
    assert r_col.status_code == 200, r_col.text

    # ── Items 62–63: Acknowledgements ───────────────────────────────────
    # 0 selected students → 400
    r_zero = client.post(
        f"{API}/{room_id}/finance/acknowledgements?target_type=room",
        json={
            "scope": "selected",
            "student_ids": [],
            "include_invoice": True,
            "idempotency_key": str(uuid.uuid4()),
        },
        headers=admin_hdr,
    )
    assert r_zero.status_code == 400

    # Issue for 2 selected students (s1, s2) out of 3
    ack_key = str(uuid.uuid4())
    r_ack = client.post(
        f"{API}/{room_id}/finance/acknowledgements?target_type=room",
        json={
            "scope": "selected",
            "student_ids": [s1_id, s2_id],
            "include_invoice": True,
            "note": "แจ้งยอดค้าง 2 คน",
            "idempotency_key": ack_key,
        },
        headers=admin_hdr,
    )
    assert r_ack.status_code == 200, r_ack.text
    ack_data = r_ack.json()
    ack_no = ack_data["receipt"]["receipt_no"]
    assert len(ack_data["entries"]) == 2
    assert ack_data["receipt"]["amount"] == pytest.approx(500.0)
    assert all(e["invoice_receipt_no"] for e in ack_data["entries"])

    # Idempotency replay with same payload → reused=True, same receipt_no
    r_replay = client.post(
        f"{API}/{room_id}/finance/acknowledgements?target_type=room",
        json={
            "scope": "selected",
            "student_ids": [s1_id, s2_id],
            "include_invoice": True,
            "note": "แจ้งยอดค้าง 2 คน",
            "idempotency_key": ack_key,
        },
        headers=admin_hdr,
    )
    assert r_replay.status_code == 200
    assert r_replay.json()["reused"] is True
    assert r_replay.json()["receipt"]["receipt_no"] == ack_no

    # Same key with different student_ids → 409
    r_conflict = client.post(
        f"{API}/{room_id}/finance/acknowledgements?target_type=room",
        json={
            "scope": "selected",
            "student_ids": [s1_id, s3_id],
            "include_invoice": True,
            "idempotency_key": ack_key,
        },
        headers=admin_hdr,
    )
    assert r_conflict.status_code == 409

    # Pay student 1's bill AFTER issuing ACK → ACK snapshot MUST stay 500.00!
    r_sync_p = client.post(
        f"{API}/{room_id}/finance/people/sync-students?target_type=room",
        headers=admin_hdr,
    )
    assert r_sync_p.status_code == 200
    people_resp = client.get(f"{API}/{room_id}/finance/people?target_type=room", headers=admin_hdr).json()
    receiver_person_id = people_resp["people"][0]["person_id"]

    r_pay = client.post(
        f"{API}/{room_id}/finance/payment-events?target_type=room",
        json={
            "student_id": s1_id,
            "amount_received": 250.0,
            "wallet_account_id": wallet["id"],
            "receiver_person_id": receiver_person_id,
            "receiver_name": "เหรัญญิก",
            "use_credit": False,
            "excess_action": "none",
            "bill_selection": "auto",
            "idempotency_key": str(uuid.uuid4()),
        },
        headers=admin_hdr,
    )
    assert r_pay.status_code == 200, r_pay.text

    r_ack_after = client.get(
        f"{API}/{room_id}/finance/acknowledgements/{ack_no}?target_type=room",
        headers=member_hdr,
    )
    assert r_ack_after.status_code == 200, r_ack_after.text
    after_body = r_ack_after.json()
    assert after_body["receipt"]["amount"] == pytest.approx(500.0)
    assert after_body["entry_count"] == 2
    s1_entry = next(e for e in after_body["entries"] if e["student_id"] == s1_id)
    assert s1_entry["outstanding_amount"] == pytest.approx(250.0)

    # Wrong receipt_no → 404 (never falls back to existing ACK); outsider → 403
    assert client.get(
        f"{API}/{room_id}/finance/acknowledgements/ACK-2569-9999?target_type=room",
        headers=admin_hdr,
    ).status_code == 404
    assert client.get(
        f"{API}/{room_id}/finance/acknowledgements/{ack_no}?target_type=room",
        headers=outsider_hdr,
    ).status_code == 403

    # Void ACK requires reason, keeps entries intact, blocks double void (409)
    r_void_ok = client.post(
        f"{API}/{room_id}/finance/acknowledgements/{ack_no}/void?target_type=room",
        json={"reason": "ออกใหม่หลังแก้ไขรายการ"},
        headers=admin_hdr,
    )
    assert r_void_ok.status_code == 200, r_void_ok.text
    assert client.post(
        f"{API}/{room_id}/finance/acknowledgements/{ack_no}/void?target_type=room",
        json={"reason": "ซ้ำ"},
        headers=admin_hdr,
    ).status_code == 409
    r_ack_voided = client.get(
        f"{API}/{room_id}/finance/acknowledgements/{ack_no}?target_type=room",
        headers=member_hdr,
    )
    assert r_ack_voided.status_code == 200
    assert r_ack_voided.json()["receipt"]["status"] == "voided"
    assert r_ack_voided.json()["entry_count"] == 2

    # ── Items 64–66: Monthly Reports ────────────────────────────────────
    today_thai = datetime.now(THAI_TZ).date()
    cur_year_be = today_thai.year + 543
    cur_month = today_thai.month

    # Create draft for current Thai month
    r_rpt = client.post(
        f"{API}/{room_id}/finance/monthly-reports?target_type=room",
        json={"year_be": cur_year_be, "month": cur_month, "note": "ปิดงบเดือนนี้"},
        headers=admin_hdr,
    )
    assert r_rpt.status_code == 200, r_rpt.text
    rpt = r_rpt.json()["report"]
    assert rpt["status"] == "draft"
    assert rpt["counted_cash"] is None
    assert rpt["variance"] is None
    assert rpt["closing_cash"] == pytest.approx(
        round(rpt["opening_cash"] + rpt["total_income"] - rpt["total_expense"], 2)
    )

    # Duplicate active period → 409
    r_rpt_dup = client.post(
        f"{API}/{room_id}/finance/monthly-reports?target_type=room",
        json={"year_be": cur_year_be, "month": cur_month},
        headers=admin_hdr,
    )
    assert r_rpt_dup.status_code == 409

    # Finalize with mismatched counted cash → 400 (stays draft)
    wrong_cash = max(0.0, rpt["closing_cash"] - 100.0)
    if abs(wrong_cash - rpt["closing_cash"]) < 0.01:
        wrong_cash = rpt["closing_cash"] + 100.0
    r_fin_bad = client.post(
        f"{API}/{room_id}/finance/monthly-reports/{rpt['id']}/finalize?target_type=room",
        json={"counted_cash": f"{wrong_cash:.2f}"},
        headers=admin_hdr,
    )
    assert r_fin_bad.status_code == 400

    # Finalize with exact closing_cash → final + variance 0.00
    r_fin_ok = client.post(
        f"{API}/{room_id}/finance/monthly-reports/{rpt['id']}/finalize?target_type=room",
        json={"counted_cash": f"{rpt['closing_cash']:.2f}", "note": "นับตรงครบ"},
        headers=admin_hdr,
    )
    assert r_fin_ok.status_code == 200, r_fin_ok.text
    final_rpt = r_fin_ok.json()["report"]
    assert final_rpt["status"] == "final"
    assert final_rpt["variance"] == pytest.approx(0.0)

    # Re-finalize → 409
    assert client.post(
        f"{API}/{room_id}/finance/monthly-reports/{rpt['id']}/finalize?target_type=room",
        json={"counted_cash": f"{rpt['closing_cash']:.2f}"},
        headers=admin_hdr,
    ).status_code == 409

    # Create draft for NEXT month (no transactions yet) → inherits opening_cash == prev closing_cash
    next_month = 1 if cur_month == 12 else cur_month + 1
    next_year_be = cur_year_be + 1 if cur_month == 12 else cur_year_be
    r_next = client.post(
        f"{API}/{room_id}/finance/monthly-reports?target_type=room",
        json={"year_be": next_year_be, "month": next_month},
        headers=admin_hdr,
    )
    assert r_next.status_code == 200, r_next.text
    next_rpt = r_next.json()["report"]
    assert next_rpt["opening_cash"] == pytest.approx(final_rpt["closing_cash"])
    assert next_rpt["total_income"] == pytest.approx(0.0)
    assert next_rpt["closing_cash"] == pytest.approx(final_rpt["closing_cash"])

    # Void next month draft → create again → gets version 2 (-v2)
    r_void_rpt = client.post(
        f"{API}/{room_id}/finance/monthly-reports/{next_rpt['id']}/void?target_type=room",
        json={"reason": "ทดสอบออกเวอร์ชันสอง"},
        headers=admin_hdr,
    )
    assert r_void_rpt.status_code == 200, r_void_rpt.text
    r_v2 = client.post(
        f"{API}/{room_id}/finance/monthly-reports?target_type=room",
        json={"year_be": next_year_be, "month": next_month},
        headers=admin_hdr,
    )
    assert r_v2.status_code == 200, r_v2.text
    assert r_v2.json()["report"]["version"] == 2
    assert r_v2.json()["report"]["report_no"].endswith("-v2")

    # Unknown report ID → 404
    assert client.get(
        f"{API}/{room_id}/finance/monthly-reports/999999?target_type=room",
        headers=admin_hdr,
    ).status_code == 404

    # Render HTML context for PDF (static Thai fonts embedded, no unrendered Jinja tokens)
    async with db_pool.acquire() as conn:
        row = await FinanceService._fetch_report(conn, room_id, final_rpt["id"])
        sigs = await FinanceService._load_report_signatures(conn, final_rpt["id"])
        room_row = await conn.fetchrow("SELECT room_name, room_code FROM rooms WHERE id = $1", room_id)
    html = render_receipt_html(FinanceService._monthly_report_context(row, sigs, room_row))
    assert "data:font/ttf;base64," in html
    assert "{{" not in html
    assert final_rpt["report_no"] in html

    # ── Item 67: Finance Settings & Payment Channels ────────────────────
    r_cat_new = client.post(
        f"{API}/{room_id}/finance/categories?target_type=room",
        json={"category_name": "หมวดตั้งค่าใหม่6C", "category_type": "expense", "user_name": "เหรัญญิก"},
        headers=admin_hdr,
    )
    assert r_cat_new.status_code == 200
    all_cats = client.get(f"{API}/{room_id}/finance/categories?target_type=room", headers=admin_hdr).json()
    assert any(c["category_name"] == "หมวดตั้งค่าใหม่6C" for c in all_cats)

    r_set = client.patch(
        f"{API}/{room_id}/finance/settings?target_type=room",
        json={
            "default_wallet_account_id": wallet["id"],
            "default_receiver_person_id": receiver_person_id,
            "require_receiver": True,
            "receipt_note": "ขอบคุณที่ชำระตรงเวลา 6C",
        },
        headers=admin_hdr,
    )
    assert r_set.status_code == 200, r_set.text
    got_set = client.get(f"{API}/{room_id}/finance/settings?target_type=room", headers=admin_hdr).json()
    assert got_set["receipt_note"] == "ขอบคุณที่ชำระตรงเวลา 6C"
    assert got_set["default_wallet_account_id"] == wallet["id"]

    # Create PromptPay + Bank Transfer channels; raw secret numbers must never leak
    r_pp = client.post(
        f"{API}/{room_id}/finance/payment-channels?target_type=room",
        json={
            "channel_type": "promptpay",
            "label": "พร้อมเพย์ห้อง6C",
            "wallet_account_id": wallet["id"],
            "account_name": "ครูเหรัญญิก",
            "promptpay_id": "0812345678",
            "qr_mode": "open",
            "is_primary": True,
            "is_active": True,
        },
        headers=admin_hdr,
    )
    assert r_pp.status_code == 200, r_pp.text
    pp = r_pp.json()
    assert "0812345678" not in r_pp.text
    assert pp["has_qr"] is True
    assert pp["is_primary"] is True

    r_bk = client.post(
        f"{API}/{room_id}/finance/payment-channels?target_type=room",
        json={
            "channel_type": "bank_transfer",
            "label": "กรุงไทยห้อง6C",
            "wallet_account_id": wallet["id"],
            "bank_name": "ธนาคารกรุงไทย",
            "account_name": "ห้อง ม.6/6C",
            "account_number": "1234567890",
            "is_primary": False,
            "is_active": True,
        },
        headers=admin_hdr,
    )
    assert r_bk.status_code == 200, r_bk.text
    bk = r_bk.json()
    assert "1234567890" not in r_bk.text

    # Switch primary to Bank Transfer
    r_sw = client.patch(
        f"{API}/{room_id}/finance/payment-channels/{bk['id']}?target_type=room",
        json={"is_primary": True},
        headers=admin_hdr,
    )
    assert r_sw.status_code == 200, r_sw.text
    channels_resp = client.get(
        f"{API}/{room_id}/finance/payment-channels?target_type=room", headers=member_hdr
    ).json()
    channels = channels_resp["channels"]
    assert next(c for c in channels if c["id"] == bk["id"])["is_primary"] is True
    assert next(c for c in channels if c["id"] == pp["id"])["is_primary"] is False

    # Real PromptPay QR SVG generation
    r_qr = client.get(
        f"{API}/{room_id}/finance/payment-channels/{pp['id']}/qr.svg?target_type=room",
        headers=member_hdr,
    )
    assert r_qr.status_code == 200, r_qr.text
    assert "image/svg+xml" in r_qr.headers["content-type"]
    assert "<svg" in r_qr.text
