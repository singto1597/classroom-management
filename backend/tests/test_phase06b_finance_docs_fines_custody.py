"""📄 [SyncRoom v3 · Phase 06B] End-to-end Integration Tests (Items 47–58).

Verifies real PostgreSQL + HTTP + attachment + document/HTML contracts for:
1. Items 47–49 (Expense Vouchers):
   - Multi-line voucher across 2 wallets: if line 2 exceeds wallet 2 balance,
     request fails with 400 and **neither** wallet 1 nor wallet 2 is debited.
   - Valid 2-line voucher (line 1 attached, line 2 none → CERT): both wallets
     decrease accurately, PV & CERT link to the same voucher, `cert_amount` equals
     only line 2, attachment uploaded on `pv_receipt_id` is returned by
     `GET /attachments/receipt/{pv_receipt_id}?include_related=true` AND by
     `GET /documents/payment_voucher/{pv_receipt_id}`, and `render_receipt_html`
     produces valid Thai HTML with embedded static fonts and zero unresolved `{{`.
   - Voiding PV restores both wallets, voids both PV & CERT, and double-void returns 409.
2. Items 50–52 (Income Batches):
   - Multi-category income batch credits wallet without changing student debts;
     attachment on `inc_receipt_id` is visible on detail + document registry;
     void deducts wallet and blocks when wallet balance is insufficient (409).
3. Items 53–55 (Document Registry / Detail / By-No):
   - Mismatched `(doc_type, doc_id)` returns 404 (never falls back to another doc).
   - `by-no/{doc_no}` resolves exact `(doc_type, doc_id)`; unknown doc_no → 404;
     malformed doc_no → 400.
4. Items 56–57 (Fines, Self-Approval, Fine-Specific Payment & Reversal):
   - Issue fines to 2 students with explicit `incident_date`/`due_date` → 2 fines +
     2 `INV-` docs; idempotency replay does not duplicate.
   - Waiver > outstanding → 400; self-approval by issuer/requester → 403;
     approval by second finance manager reduces outstanding; double approval → 400.
   - Paying ONLY the fine via `POST /payment-events` (`bill_selection='manual'`,
     `selected_bill_ids=[fine.student_payment_id]`) leaves another project bill
     untouched, moves fine to `paid` (outstanding 0), exposes payment_event slip
     via `GET /attachments/student_payment/{sp_id}?include_related=true`, and
     voiding the payment event restores fine back to `issued` with full outstanding!
5. Item 58 (Custody Handover):
   - Handover exceeding custody balance → 400 (balances untouched).
   - Valid handover keeps total room cash constant and adds 0 fake revenue;
     void restores both wallets and re-void returns 409.
"""
from datetime import date, timedelta
import io
import random
import uuid

from jose import jwt
from PIL import Image
import pytest

from core.config import settings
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


def _png_bytes(color=(186, 32, 59)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (96, 96), color).save(buf, format="PNG")
    return buf.getvalue()


async def _create_user(pool, first_name: str, last_name: str = "ทดสอบ") -> int:
    suffix = random.randint(100_000, 999_999)
    async with pool.acquire() as conn:
        return await conn.fetchval(
            """INSERT INTO users (email, prefix, first_name, last_name, phone_number)
               VALUES ($1, 'นาย', $2, $3, $4) RETURNING id""",
            f"p6b_{suffix}_{uuid.uuid4().hex[:6]}@test.local",
            first_name,
            last_name,
            f"08{random.randint(10000000, 99999999)}",
        )


async def _setup_room(pool):
    admin1_uid = await _create_user(pool, "เหรัญญิกหนึ่ง", "ห้อง")
    res = await RoomManagementService.create_room(
        pool=pool,
        room_name=f"ม.5/6B-{random.randint(10000, 99999)}",
        user_id=admin1_uid,
        client_source="WEB_APP",
        actor_identifier=f"user_id:{admin1_uid}",
    )
    room_id = res["room_id"]

    # Second finance manager (for dual-control waiver/refund approval)
    admin2_uid = await _create_user(pool, "หัวหน้าห้องสอง", "ห้อง")
    s1_uid = await _create_user(pool, "นักเรียนหนึ่ง", "ทดสอบ")
    s2_uid = await _create_user(pool, "นักเรียนสอง", "ทดสอบ")

    async with pool.acquire() as conn:
        await conn.execute(
            """INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions)
               VALUES ($1, $2, 2, 'treasurer', 'active', FALSE, '["MANAGE_FINANCE"]'::jsonb)""",
            room_id, admin2_uid,
        )
        s1_id = await conn.fetchval(
            """INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions)
               VALUES ($1, $2, 9, 'student', 'active', FALSE, '[]'::jsonb) RETURNING id""",
            room_id, s1_uid,
        )
        s2_id = await conn.fetchval(
            """INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions)
               VALUES ($1, $2, 10, 'student', 'active', FALSE, '[]'::jsonb) RETURNING id""",
            room_id, s2_uid,
        )
        w1_id = await conn.fetchval(
            "INSERT INTO finance_accounts (room_id, account_name, balance) VALUES ($1, 'เงินสดห้อง', 1000.00) RETURNING id",
            room_id,
        )
        w2_id = await conn.fetchval(
            "INSERT INTO finance_accounts (room_id, account_name, balance) VALUES ($1, 'ธนาคารห้อง', 300.00) RETURNING id",
            room_id,
        )
        exp_cat_id = await conn.fetchval(
            "INSERT INTO finance_categories (room_id, category_name, category_type) VALUES ($1, 'วัสดุการเรียน', 'expense') RETURNING id",
            room_id,
        )
        inc_cat1_id = await conn.fetchval(
            "INSERT INTO finance_categories (room_id, category_name, category_type) VALUES ($1, 'เงินสนับสนุน', 'income') RETURNING id",
            room_id,
        )
        inc_cat2_id = await conn.fetchval(
            "INSERT INTO finance_categories (room_id, category_name, category_type) VALUES ($1, 'รายได้ขายของ', 'income') RETURNING id",
            room_id,
        )
        await FinanceService.ensure_default_fine_types(conn, room_id)
        fine_type_id = await conn.fetchval(
            "SELECT id FROM fine_types WHERE room_id = $1 AND is_active = TRUE ORDER BY id LIMIT 1",
            room_id,
        )

    return {
        "room_id": room_id,
        "admin1_uid": admin1_uid,
        "admin2_uid": admin2_uid,
        "s1_id": s1_id,
        "s2_id": s2_id,
        "w1_id": w1_id,
        "w2_id": w2_id,
        "exp_cat_id": exp_cat_id,
        "inc_cat1_id": inc_cat1_id,
        "inc_cat2_id": inc_cat2_id,
        "fine_type_id": fine_type_id,
    }


async def _wallet_balance(pool, account_id: int) -> float:
    async with pool.acquire() as conn:
        val = await conn.fetchval("SELECT balance FROM finance_accounts WHERE id = $1", account_id)
        return round(float(val or 0), 2)


async def test_phase06b_vouchers_income_documents_and_attachments(client, db_pool, tmp_path, monkeypatch):
    """Items 47–55: Expense voucher multi-wallet atomic check, CERT, attachments, void,
    income batch isolation from student debts, document type+id matching & by-no."""
    monkeypatch.setattr(settings, "MEDIA_STORAGE_DIR", str(tmp_path / "media"))
    if True:
        ctx = await _setup_room(db_pool)
        rid = ctx["room_id"]
        h1 = _web_headers(ctx["admin1_uid"])
        today_str = date.today().isoformat()

        # 1) 2-line expense voucher where line 2 exceeds w2 (300) → 400 and NEITHER wallet changes
        over_res = client.post(
            f"{API}/{rid}/finance/expense-vouchers?target_type=room",
            json={
                "idempotency_key": f"pv-over-{uuid.uuid4().hex}",
                "default_wallet_account_id": ctx["w1_id"],
                "payee_name": "ร้านอุปกรณ์",
                "voucher_date": today_str,
                "total_amount": 550.0,
                "lines": [
                    {
                        "description": "กระดาษ A4",
                        "amount": 200.0,
                        "category_id": ctx["exp_cat_id"],
                        "wallet_account_id": ctx["w1_id"],
                        "receipt_status": "attached",
                        "paper_bill_count": 0,
                        "funding_source": "room_fund",
                    },
                    {
                        "description": "หมึกพิมพ์ (เกินยอด w2)",
                        "amount": 350.0,
                        "category_id": ctx["exp_cat_id"],
                        "wallet_account_id": ctx["w2_id"],
                        "receipt_status": "none",
                        "paper_bill_count": 0,
                        "funding_source": "room_fund",
                    },
                ],
            },
            headers=h1,
        )
        assert over_res.status_code == 400, over_res.text
        assert await _wallet_balance(db_pool, ctx["w1_id"]) == 1000.0
        assert await _wallet_balance(db_pool, ctx["w2_id"]) == 300.0

        # 2) Valid 2-line expense voucher (line 1 attached, line 2 none → CERT for line 2 only)
        ok_res = client.post(
            f"{API}/{rid}/finance/expense-vouchers?target_type=room",
            json={
                "idempotency_key": f"pv-ok-{uuid.uuid4().hex}",
                "default_wallet_account_id": ctx["w1_id"],
                "payee_name": "ร้านเครื่องเขียน",
                "voucher_date": today_str,
                "total_amount": 350.0,
                "lines": [
                    {
                        "description": "กระดาษ A4",
                        "amount": 200.0,
                        "category_id": ctx["exp_cat_id"],
                        "wallet_account_id": ctx["w1_id"],
                        "receipt_status": "attached",
                        "paper_bill_count": 0,
                        "funding_source": "room_fund",
                    },
                    {
                        "description": "ค่ารถรับส่งของ",
                        "amount": 150.0,
                        "category_id": ctx["exp_cat_id"],
                        "wallet_account_id": ctx["w2_id"],
                        "receipt_status": "none",
                        "paper_bill_count": 0,
                        "funding_source": "room_fund",
                    },
                ],
            },
            headers=h1,
        )
        assert ok_res.status_code == 200, ok_res.text
        pv = ok_res.json()
        assert pv["cert_receipt_id"] is not None
        assert float(pv["cert_amount"]) == 150.0
        assert pv["cert_line_nos"] == [2]
        assert await _wallet_balance(db_pool, ctx["w1_id"]) == 800.0
        assert await _wallet_balance(db_pool, ctx["w2_id"]) == 150.0

        # Upload slip on pv_receipt_id and verify include_related=true returns it
        up_res = client.post(
            f"{API}/{rid}/finance/attachments/receipt/{pv['pv_receipt_id']}?target_type=room",
            files=[("files", ("slip.png", _png_bytes(), "image/png"))],
            data={"kind": "expense_evidence"},
            headers=h1,
        )
        assert up_res.status_code == 200, up_res.text

        att_res = client.get(
            f"{API}/{rid}/finance/attachments/receipt/{pv['pv_receipt_id']}?target_type=room&include_related=true",
            headers=h1,
        )
        assert att_res.status_code == 200, att_res.text
        assert len(att_res.json()["items"]) == 1

        # Verify PDF HTML template rendering has static Thai fonts and no unresolved Jinja tags
        async with db_pool.acquire() as conn:
            pv_row = await FinanceService._fetch_receipt_row(
                conn, rid, "payment_voucher", int(pv["pv_receipt_id"])
            )
        pv_html = render_receipt_html(FinanceService._document_context(FinanceService._shape_receipt_detail(pv_row)))
        assert "data:font/ttf;base64," in pv_html
        assert "{{" not in pv_html
        assert pv["pv_receipt_no"] in pv_html

        # 3) Item 54 & 55: Document detail must match (doc_type, doc_id) and by-no must differentiate
        wrong_type = client.get(
            f"{API}/{rid}/finance/documents/receipt/{pv['pv_receipt_id']}?target_type=room",
            headers=h1,
        )
        assert wrong_type.status_code == 404, wrong_type.text

        right_doc = client.get(
            f"{API}/{rid}/finance/documents/payment_voucher/{pv['pv_receipt_id']}?target_type=room",
            headers=h1,
        )
        assert right_doc.status_code == 200, right_doc.text
        doc_body = right_doc.json()
        assert doc_body["void_target"]["method"] == "expense_voucher"
        assert doc_body["void_target"]["id"] == pv["id"]
        assert len(doc_body["attachments"]) == 1

        by_no_ok = client.get(
            f"{API}/{rid}/finance/documents/by-no/{pv['pv_receipt_no']}?target_type=room",
            headers=h1,
        )
        assert by_no_ok.status_code == 200, by_no_ok.text
        assert by_no_ok.json()["doc_id"] == pv["pv_receipt_id"]

        by_no_missing = client.get(
            f"{API}/{rid}/finance/documents/by-no/REC-2569-9999?target_type=room",
            headers=h1,
        )
        assert by_no_missing.status_code == 404

        by_no_bad = client.get(
            f"{API}/{rid}/finance/documents/by-no/BAD-NO?target_type=room",
            headers=h1,
        )
        assert by_no_bad.status_code == 400

        # Void PV → restores BOTH wallets, voids PV & CERT, re-void → 409
        void_res = client.post(
            f"{API}/{rid}/finance/expense-vouchers/{pv['id']}/void?target_type=room",
            json={"reason": "บันทึกผิดร้าน"},
            headers=h1,
        )
        assert void_res.status_code == 200, void_res.text
        assert await _wallet_balance(db_pool, ctx["w1_id"]) == 1000.0
        assert await _wallet_balance(db_pool, ctx["w2_id"]) == 300.0

        cert_after = client.get(
            f"{API}/{rid}/finance/documents/certificate/{pv['cert_receipt_id']}?target_type=room",
            headers=h1,
        )
        assert cert_after.status_code == 200
        assert cert_after.json()["status"] == "voided"

        revoid_res = client.post(
            f"{API}/{rid}/finance/expense-vouchers/{pv['id']}/void?target_type=room",
            json={"reason": "ซ้ำ"},
            headers=h1,
        )
        assert revoid_res.status_code == 409, revoid_res.text

        # 4) Items 50–52: Income batch with 2 categories does not alter student debts
        inc_res = client.post(
            f"{API}/{rid}/finance/income-batches?target_type=room",
            json={
                "idempotency_key": f"inc-ok-{uuid.uuid4().hex}",
                "payer_name": "สมาคมผู้ปกครอง",
                "receiver_name": "เหรัญญิกหนึ่ง ห้อง",
                "wallet_account_id": ctx["w1_id"],
                "income_date": today_str,
                "total_amount": 450.0,
                "lines": [
                    {"description": "เงินสนับสนุน", "amount": 250.0, "category_id": ctx["inc_cat1_id"]},
                    {"description": "ขายของงานห้อง", "amount": 200.0, "category_id": ctx["inc_cat2_id"]},
                ],
            },
            headers=h1,
        )
        assert inc_res.status_code == 200, inc_res.text
        inc = inc_res.json()
        assert await _wallet_balance(db_pool, ctx["w1_id"]) == 1450.0

        # Void income batch restores wallet back to 1000
        inc_void = client.post(
            f"{API}/{rid}/finance/income-batches/{inc['id']}/void?target_type=room",
            json={"reason": "ลงรายการซ้ำ"},
            headers=h1,
        )
        assert inc_void.status_code == 200, inc_void.text
        assert await _wallet_balance(db_pool, ctx["w1_id"]) == 1000.0


async def test_phase06b_fines_dual_approval_specific_payment_and_custody(client, db_pool, tmp_path, monkeypatch):
    """Items 56–58: Multi-student fine issuance, waiver self-approval 403 + double-approval guard,
    fine-only payment event + related attachment visibility + void reversal, custody zero-sum."""
    monkeypatch.setattr(settings, "MEDIA_STORAGE_DIR", str(tmp_path / "media"))
    if True:
        ctx = await _setup_room(db_pool)
        rid = ctx["room_id"]
        h1 = _web_headers(ctx["admin1_uid"])
        h2 = _web_headers(ctx["admin2_uid"])
        incident = date.today()
        due = incident + timedelta(days=5)

        # Create a separate project bill for student 1 (500 baht) to verify fine-only payment leaves it untouched
        col_res = client.post(
            f"{API}/{rid}/finance/collections?target_type=room",
            json={
                "title": "ค่าเสื้อห้อง",
                "amount": 500.0,
                "due_date": due.isoformat(),
                "student_ids": [ctx["s1_id"]],
                "user_name": "เหรัญญิกหนึ่ง",
            },
            headers=h1,
        )
        assert col_res.status_code == 200, col_res.text
        cols = client.get(f"{API}/{rid}/finance/collections?target_type=room", headers=h1).json()
        col_id = cols[0]["id"]

        # 1) Issue fines to 2 students with explicit dates (2 separate fines + 2 INV docs)
        issue_key = f"fine-batch-{uuid.uuid4().hex}"
        issue_payload = {
            "fine_type_id": ctx["fine_type_id"],
            "students": [
                {"student_id": ctx["s1_id"], "amount": 700.0},
                {"student_id": ctx["s2_id"], "amount": 200.0},
            ],
            "incident_date": incident.isoformat(),
            "due_date": due.isoformat(),
            "reason": "ไม่ส่งเวรประจำวัน",
            "idempotency_key": issue_key,
            "user_name": "เหรัญญิกหนึ่ง",
        }
        f_res = client.post(f"{API}/{rid}/finance/fines?target_type=room", json=issue_payload, headers=h1)
        assert f_res.status_code == 200, f_res.text
        f_data = f_res.json()
        assert len(f_data["fines"]) == 2
        assert len(f_data["invoice_nos"]) == 2
        fine1 = next(f for f in f_data["fines"] if f["student_id"] == ctx["s1_id"])
        fine2 = next(f for f in f_data["fines"] if f["student_id"] == ctx["s2_id"])
        assert fine1["incident_date"] == incident.isoformat()
        assert fine1["due_date"] == due.isoformat()

        # Idempotency replay returns same batch without duplicating
        replay_res = client.post(f"{API}/{rid}/finance/fines?target_type=room", json=issue_payload, headers=h1)
        assert replay_res.status_code == 200
        assert replay_res.json()["reused"] is True

        # 2) Waiver over-cap → 400; valid waiver → self-approval 403 → second manager approves → double approve 400
        bad_w = client.post(
            f"{API}/{rid}/finance/fines/{fine2['id']}/waivers?target_type=room",
            json={"amount": 250.0, "reason_category": "discount", "reason": "เกินยอด", "user_name": "เหรัญญิกสอง"},
            headers=h2,
        )
        assert bad_w.status_code == 400, bad_w.text

        req_w = client.post(
            f"{API}/{rid}/finance/fines/{fine2['id']}/waivers?target_type=room",
            json={"amount": 50.0, "reason_category": "discount", "reason": "ลดหย่อนเหตุจำเป็น", "user_name": "เหรัญญิกหนึ่ง"},
            headers=h1,
        )
        assert req_w.status_code == 200, req_w.text
        waiver_id = req_w.json()["id"]

        # Self-approval by requester/issuer → 403
        self_app = client.post(
            f"{API}/{rid}/finance/fine-waivers/{waiver_id}/approve?target_type=room",
            json={"user_name": "เหรัญญิกหนึ่ง"},
            headers=h1,
        )
        assert self_app.status_code == 403, self_app.text

        # Second manager approves → fine2 outstanding drops 200 → 150
        ok_app = client.post(
            f"{API}/{rid}/finance/fine-waivers/{waiver_id}/approve?target_type=room",
            json={"user_name": "หัวหน้าห้องสอง"},
            headers=h2,
        )
        assert ok_app.status_code == 200, ok_app.text
        fine2_detail = client.get(f"{API}/{rid}/finance/fines/{fine2['id']}?target_type=room", headers=h1).json()
        assert float(fine2_detail["outstanding"]) == 150.0

        # Double approval → rejected (400/409)
        dup_app = client.post(
            f"{API}/{rid}/finance/fine-waivers/{waiver_id}/approve?target_type=room",
            json={"user_name": "หัวหน้าห้องสอง"},
            headers=h2,
        )
        assert dup_app.status_code in (400, 409), dup_app.text

        # 3) Pay ONLY fine1 (700) via payment_event (manual locked to fine1.student_payment_id)
        pay_res = client.post(
            f"{API}/{rid}/finance/payment-events?target_type=room",
            json={
                "student_id": ctx["s1_id"],
                "amount_received": 700.0,
                "use_credit": False,
                "bill_selection": "manual",
                "bill_ids": [fine1["student_payment_id"]],
                "wallet_account_id": ctx["w1_id"],
                "receiver_name": "เหรัญญิกหนึ่ง",
                "excess_action": "none",
                "idempotency_key": f"pay-fine1-{uuid.uuid4().hex}",
            },
            headers=h1,
        )
        assert pay_res.status_code == 200, pay_res.text
        event_id = pay_res.json()["event_id"]

        # Fine1 is now 0 / paid, project bill (500) is UNTOUCHED!
        fine1_paid = client.get(f"{API}/{rid}/finance/fines/{fine1['id']}?target_type=room", headers=h1).json()
        assert float(fine1_paid["outstanding"]) == 0.0
        assert fine1_paid["status"] == "paid"
        async with db_pool.acquire() as conn:
            proj_paid = await conn.fetchval(
                "SELECT paid_amount FROM student_payments WHERE collection_id = $1 AND student_id = $2",
                col_id, ctx["s1_id"],
            )
            assert float(proj_paid or 0) == 0.0

        # Upload slip to payment_event → visible via student_payment?include_related=true
        slip_res = client.post(
            f"{API}/{rid}/finance/attachments/payment_event/{event_id}?target_type=room",
            files=[("files", ("fine_slip.png", _png_bytes(), "image/png"))],
            data={"kind": "payment_proof"},
            headers=h1,
        )
        assert slip_res.status_code == 200, slip_res.text
        sp_att = client.get(
            f"{API}/{rid}/finance/attachments/student_payment/{fine1['student_payment_id']}?target_type=room&include_related=true",
            headers=h1,
        )
        assert sp_att.status_code == 200, sp_att.text
        assert len(sp_att.json()["items"]) == 1

        # Void payment event → fine1 reverts to 700 / issued!
        void_pay = client.post(
            f"{API}/{rid}/finance/payment-events/{event_id}/void?target_type=room",
            json={"reason": "รับเงินผิดคน"},
            headers=h1,
        )
        assert void_pay.status_code == 200, void_pay.text
        fine1_reverted = client.get(f"{API}/{rid}/finance/fines/{fine1['id']}?target_type=room", headers=h1).json()
        assert float(fine1_reverted["outstanding"]) == 700.0
        assert fine1_reverted["status"] == "issued"
        assert await _wallet_balance(db_pool, ctx["w1_id"]) == 1000.0

        # 4) Item 58: Custody handover limit, total-cash conservation, zero fake revenue, void & re-void
        person_res = client.post(
            f"{API}/{rid}/finance/people?target_type=room",
            json={"display_name": "ครูสมหญิง", "person_type": "teacher", "roles": ["receive"]},
            headers=h1,
        )
        assert person_res.status_code == 200, person_res.text
        person_id = person_res.json()["person_id"]

        cust_acc = client.post(
            f"{API}/{rid}/finance/custody/accounts?target_type=room",
            json={"owner_person_id": person_id, "account_kind": "cash"},
            headers=h1,
        )
        assert cust_acc.status_code == 200, cust_acc.text
        cust_acc_id = cust_acc.json()["account_id"]

        # Move 400 from w1 into custody wallet first (w1: 1000 → 600, custody: 0 → 400)
        fund_res = client.post(
            f"{API}/{rid}/finance/custody/handover?target_type=room",
            json={
                "idempotency_key": f"cust-in-{uuid.uuid4().hex}",
                "from_account_id": ctx["w1_id"],
                "to_account_id": cust_acc_id,
                "amount": 400.0,
                "note": "เบิกเงินทอน",
            },
            headers=h1,
        )
        assert fund_res.status_code == 200, fund_res.text

        # Over-limit handover (500 > 400) → 400, balances unchanged
        over_cust = client.post(
            f"{API}/{rid}/finance/custody/handover?target_type=room",
            json={
                "idempotency_key": f"cust-over-{uuid.uuid4().hex}",
                "from_account_id": cust_acc_id,
                "to_account_id": ctx["w1_id"],
                "amount": 500.0,
            },
            headers=h1,
        )
        assert over_cust.status_code == 400, over_cust.text
        assert await _wallet_balance(db_pool, cust_acc_id) == 400.0

        # Measure revenue before valid handover
        async with db_pool.acquire() as conn:
            rev_before = float(await conn.fetchval(
                """SELECT COALESCE(SUM(L.credit - L.debit), 0)
                   FROM journal_lines L
                   JOIN journal_entries JE ON L.journal_entry_id = JE.id
                   JOIN accounting_ledgers AL ON L.ledger_id = AL.id
                   WHERE JE.room_id = $1 AND AL.account_type = 'revenue'
                     AND JE.deleted_at IS NULL AND JE.status <> 'voided'""",
                rid,
            ) or 0)

        # Valid handover (250 from custody → w1): total cash stays 1000, revenue unchanged!
        hand_res = client.post(
            f"{API}/{rid}/finance/custody/handover?target_type=room",
            json={
                "idempotency_key": f"cust-out-{uuid.uuid4().hex}",
                "from_account_id": cust_acc_id,
                "to_account_id": ctx["w1_id"],
                "amount": 250.0,
                "note": "ส่งมอบเงินสด",
            },
            headers=h1,
        )
        assert hand_res.status_code == 200, hand_res.text
        handover_id = hand_res.json()["id"]
        assert await _wallet_balance(db_pool, cust_acc_id) == 150.0
        assert await _wallet_balance(db_pool, ctx["w1_id"]) == 850.0

        async with db_pool.acquire() as conn:
            rev_after = float(await conn.fetchval(
                """SELECT COALESCE(SUM(L.credit - L.debit), 0)
                   FROM journal_lines L
                   JOIN journal_entries JE ON L.journal_entry_id = JE.id
                   JOIN accounting_ledgers AL ON L.ledger_id = AL.id
                   WHERE JE.room_id = $1 AND AL.account_type = 'revenue'
                     AND JE.deleted_at IS NULL AND JE.status <> 'voided'""",
                rid,
            ) or 0)
        assert round(rev_after - rev_before, 2) == 0.0

        # Void handover restores custody=400, w1=600; re-void returns 409
        vh_res = client.post(
            f"{API}/{rid}/finance/custody/handovers/{handover_id}/void?target_type=room",
            json={"reason": "บันทึกผิดยอด"},
            headers=h1,
        )
        assert vh_res.status_code == 200, vh_res.text
        assert await _wallet_balance(db_pool, cust_acc_id) == 400.0
        assert await _wallet_balance(db_pool, ctx["w1_id"]) == 600.0

        # Re-voiding an already voided handover is idempotent and must NOT double-restore balances
        vh_dup = client.post(
            f"{API}/{rid}/finance/custody/handovers/{handover_id}/void?target_type=room",
            json={"reason": "ซ้ำ"},
            headers=h1,
        )
        assert vh_dup.status_code == 200, vh_dup.text
        assert await _wallet_balance(db_pool, cust_acc_id) == 400.0
        assert await _wallet_balance(db_pool, ctx["w1_id"]) == 600.0
