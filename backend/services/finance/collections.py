"""แคมเปญเก็บเงิน (fee_collections) + การชำระเงิน + ลูกหนี้"""
import asyncpg
import io
import json
import re
import time
from datetime import date, datetime, time as dtime, timedelta
from typing import List, Optional, Dict, Any

from core.logger import AuditLogger
from core.exceptions import (
    RoomNotFoundError, PaymentNotFoundError, TransactionNotFoundError,
    StudentNotFoundError, ForbiddenError,
)
from core.rbac import require_permission, require_member
from services.action_service import ActionService

from .constants import (
    THAI_TZ, CUTOFF_DATE, MONEY_NUM_FMT, PCT_NUM_FMT, ACCOUNT_TYPE_LABELS,
    COLLECTION_STATUS_LABELS, REFERENCE_TYPE_LABELS, MANAGEMENT_TAB_COLORS,
    ACCOUNTING_TAB_COLORS, RECONCILE_REFERENCE_TYPE, RECONCILE_EQUITY_CODE,
    RECONCILE_EQUITY_NAME, _CLAMP_START_NOTE, _CLAMP_EMPTY_NOTE,
    BATCH_SOURCE_AUTO, DOC_TYPE_RECEIPT,
    # 📒 accrual: บิลโปรเจกต์ที่สร้างจาก endpoint นี้เป็น kind `project` เสมอ
    #    (บิลค่าปรับมีเส้นทางของตัวเองใน fines service — ใช้ `_create_bills_with_accrual` เดียวกัน)
    COLLECTION_KIND_PROJECT, DOC_TYPE_INVOICE, DOC_STATUS_ACTIVE, DOC_STATUS_VOIDED,
)
from .helpers import (
    _naive_thai_dt, _clamp_to_cutoff, _ExportPeriodView, _resolve_inclusive_period,
    _legacy_id_from_journal, _as_utc, _full_name,
)
from .base import _assert_period_open, _lock_payments_in_order, _lock_room_money, service_logger
# 🧾 รับเงินรวบยอดต้องออกใบเสร็จให้ทุกรายการใน transaction เดียวกัน (F5)
# ⚠️ import ที่ระดับโมดูลได้ เพราะ `receipts.py` **ไม่** import ไฟล์นี้กลับ (ไม่มีวงจร)
#    — เทียบกับ `_attach_issuance_batch` ที่ต้อง import `receipt_batches` ในฟังก์ชัน
from .receipts import ReceiptsMixin


class CollectionsMixin:
    @classmethod
    async def create_fee_collection(cls, pool: asyncpg.Pool, req, user_id: int, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                async with conn.transaction():
                    target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                    await require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")

                    # 🔒 ล็อกห้องก่อนแตะแถวใด ๆ (protocol เดียวกันทั้งระบบ — ดู `_lock_room_money`)
                    await _lock_room_money(conn, target_room_id)

                    collection_id = await conn.fetchval(
                        """INSERT INTO fee_collections
                               (room_id, title, amount, due_date, collection_kind,
                                late_fee_mode, late_fee_amount, late_fee_grace_days)
                           VALUES ($1, $2, $3, $4, $5, $6, $7, $8) RETURNING id""",
                        target_room_id, req.title, req.amount, req.due_date,
                        COLLECTION_KIND_PROJECT,
                        # ⏰ ค่าปรับล่าช้า (P6.5) — default 'none' ⇒ พฤติกรรมเดิมทุกประการ
                        getattr(req, "late_fee_mode", "none") or "none",
                        float(getattr(req, "late_fee_amount", 0.0) or 0.0),
                        int(getattr(req, "late_fee_grace_days", 0) or 0),
                    )
                    
                    target_students = []
                    if req.student_ids is not None:
                        if len(req.student_ids) == 0:
                            raise ValueError("ไม่สามารถสร้างรายการได้ เนื่องจากไม่ได้เลือกนักเรียนเลยแม้แต่คนเดียว")

                        # 💡 กรอง id ซ้ำก่อน query + INSERT กัน UniqueViolationError (student_payments มี UNIQUE(collection_id, student_id))
                        unique_ids = list(dict.fromkeys(req.student_ids))
                        valid_students = await conn.fetch(
                            "SELECT id FROM students WHERE room_id = $1 AND id = ANY($2) AND status = 'active'",
                            target_room_id, unique_ids
                        )
                        target_students = [s['id'] for s in valid_students]
                    else:
                        all_students = await conn.fetch("SELECT id FROM students WHERE room_id = $1 AND status = 'active'", target_room_id)
                        target_students = [s['id'] for s in all_students]

                    if target_students:
                        # 🛡️ กัน id ซ้ำใน target_students (ป้องกัน UniqueViolation ถ้า query คืนค่าซ้ำ)
                        target_students = list(dict.fromkeys(target_students))
                        # 📒 เกณฑ์คงค้าง: สร้างบิลทีละใบ + ลง Dr ผู้ค้างชำระ / Cr รายได้
                        #    ต่อใบ (helper เป็น idempotent ต่อบิลและอยู่ใน transaction นี้)
                        await cls._create_bills_with_accrual(
                            conn,
                            room_id=target_room_id,
                            collection_id=collection_id,
                            student_ids=target_students,
                            amount=float(req.amount),
                            collection_kind=COLLECTION_KIND_PROJECT,
                            recorded_by=actor_identifier,
                        )
                    
                    new_values = cls._extract_req_data(req)
                    new_values["resolved_target_students"] = target_students
                    msg = f"สร้างแคมเปญสำเร็จ เรียกเก็บเพื่อน {len(target_students)} คน"

                    exec_time = int((time.time() - start_time) * 1000)
                    await service_logger.log(
                        conn=conn, action="CREATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FEE_COLLECTION", entity_id=str(collection_id), status="success",
                        new_values=new_values, endpoint_or_command="FinanceService.create_fee_collection", execution_time_ms=exec_time
                    )
                    # 📢 แจ้งเตือน Discord: สร้างแคมเปญเก็บเงินใหม่ → @everyone (ทุกคนต้องรู้)
                    room_server_id = await cls._get_room_server_id(conn, target_room_id)
            if room_server_id:
                await ActionService.notify_new_collection(
                    server_id=room_server_id,
                    title=req.title,
                    amount=float(req.amount),
                    due_date=req.due_date,
                    user_name=req.user_name,
                )
            return {"status": "success", "message": msg}
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="CREATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FEE_COLLECTION", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.create_fee_collection", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def _void_aggregate_invoices_for_students(
        cls, conn: asyncpg.Connection, *, room_id: int,
        student_ids: List[int], reason: str, voided_by: Optional[int] = None,
    ) -> int:
        """void ใบแจ้งหนี้ **แบบรวมยอด** ที่ยัง active ของนักเรียนกลุ่มนี้

        ใบรวมยอดเป็น snapshot ณ เวลาที่ออก ⇒ พอองค์ประกอบของหนี้เปลี่ยน
        (เพิ่ม/ลบ/แก้ยอด) ใบเดิมจะค้างยอดเก่า ระบบจึงยกเลิกให้แล้วให้ผู้ใช้
        ออกใบใหม่เอง (ไม่ auto-reissue — นโยบายใบรวม)
        ⚠️ ใบรายบิล (`student_payment_id IS NOT NULL`) ไม่อยู่ในขอบเขตนี้
        """
        if not student_ids:
            return 0
        rows = await conn.fetch(
            """UPDATE finance_receipts
               SET status = $4, voided_at = CURRENT_TIMESTAMP,
                   voided_by = $5, void_reason = $6, deleted_at = NOW()
               WHERE room_id = $1 AND student_id = ANY($2::int[])
                 AND doc_type = $3 AND student_payment_id IS NULL
                 AND status = $7 AND deleted_at IS NULL
               RETURNING id""",
            room_id, list(student_ids), DOC_TYPE_INVOICE,
            DOC_STATUS_VOIDED, voided_by, reason, DOC_STATUS_ACTIVE,
        )
        return len(rows)

    @classmethod
    async def _confirm_single_payment(
        cls, conn: asyncpg.Connection, target_room_id: int,
        payment_id: int, paid_amount: float, paid_to_account_id: int,
        slip_image_url: Optional[str], user_name: str,
    ) -> dict:
        """[SHARED] รับเงิน 1 บิล (student_payment) — ใช้ร่วมโดย confirm_payment (บิลเดียว)
        และ batch_confirm_payments (รวบยอด). ต้องถูกเรียกภายใน `async with conn.transaction():`
        ของ caller เสมอ (batch จะได้ atomic ทั้งชุด). คืนข้อมูลสำหรับ audit log + publish."""
        valid_account = await conn.fetchval("SELECT id FROM finance_accounts WHERE id = $1 AND room_id = $2", paid_to_account_id, target_room_id)
        if not valid_account: raise ValueError("กระเป๋าเงินไม่มีอยู่ หรือไม่ใช่ของห้องนี้!")

        old_sp_data = await conn.fetchrow("SELECT * FROM student_payments WHERE id = $1 FOR UPDATE", payment_id)
        old_values = dict(old_sp_data) if old_sp_data else {}

        payment_info = await conn.fetchrow(
            """SELECT FC.amount as total_amount, SP.paid_amount as current_paid,
                      COALESCE(SP.written_off_amount, 0) AS written_off_amount,
                      FC.title, FC.collection_kind AS collection_kind,
                      U.prefix, U.first_name, U.last_name, U.first_name_en, U.last_name_en
               FROM student_payments SP
               JOIN fee_collections FC ON SP.collection_id = FC.id
               JOIN students S ON SP.student_id = S.id
               LEFT JOIN v_student_profiles U ON U.student_id = S.id
               WHERE SP.id = $1 AND FC.room_id = $2 AND FC.status = 'active'""",
            payment_id, target_room_id
        )
        if not payment_info: raise PaymentNotFoundError("ไม่พบรายการนี้ หรือแคมเปญถูกปิดไปแล้ว")

        current_paid = float(payment_info['current_paid'])
        written_off = float(payment_info['written_off_amount'] or 0)
        total_amount = float(payment_info['total_amount'])
        remaining = round(total_amount - current_paid - written_off, 2)

        await cls._assert_no_pending_fine_requests(conn, [payment_id])

        if remaining <= 0.005: raise ValueError("บิลนี้จ่ายครบไปเรียบร้อยแล้วครับ!")

        # 🛡️ กัน overpay: ห้ามรับเงินเกินยอดที่เหลือค้าง (หัก paid_amount และ written_off_amount แล้ว)
        if round(float(paid_amount), 2) > round(remaining + 0.005, 2):
            raise ValueError(
                f"จำนวนเงินที่รับเกินยอดที่เหลือค้าง! "
                f"เหลือค้าง {remaining:.2f} บาท แต่ส่งมา {paid_amount:.2f} บาท"
            )

        new_total_paid = round(current_paid + float(paid_amount), 2)
        new_remaining = round(total_amount - new_total_paid - written_off, 2)
        new_status = 'paid' if new_remaining <= 0.005 else 'pending'
        status_msg = "จ่ายครบแล้ว" if new_status == 'paid' else f"ทยอยจ่าย (ขาดอีก {new_remaining:.2f} ฿)"

        stu_name = _full_name(payment_info) or "Unknown"
        dynamic_desc = f"รับเงิน: {payment_info['title']} จาก {stu_name} [{status_msg}]"

        trans_id = await conn.fetchval(
            """INSERT INTO finance_transactions
               (room_id, account_id, amount, description, transaction_type, slip_image_url, recorded_by, student_payment_id)
               VALUES ($1, $2, $3, $4, 'income', $5, $6, $7) RETURNING id""",
            target_room_id, paid_to_account_id, paid_amount, dynamic_desc, slip_image_url, user_name, payment_id
        )

        await conn.execute("UPDATE finance_accounts SET balance = balance + $1 WHERE id = $2", paid_amount, paid_to_account_id)
        await conn.execute(
            """UPDATE student_payments
               SET status = $1, paid_amount = $2, paid_to_account_id = $3, slip_image_url = $4, recorded_by = $5, paid_at = NOW(), transaction_id = $6
               WHERE id = $7""",
            new_status, new_total_paid, paid_to_account_id, slip_image_url, user_name, trans_id, payment_id
        )

        # [DUAL-WRITE] เขียนฝั่ง Double-Entry: รับชำระเงินจากนักเรียน
        # 📒 เกณฑ์คงค้าง: รายได้ถูกรับรู้แล้วตอนออกบิล (`student_payment_issue`) ⇒ การรับเงิน
        #    เป็น Dr สินทรัพย์ / **Cr ผู้ค้างชำระ** ไม่ใช่ Cr รายได้ (ถ้าลงรายได้ซ้ำงบจะพอง)
        asset_ledger_id = await cls._resolve_asset_ledger(conn, target_room_id, paid_to_account_id)
        collection_kind = cls._normalize_collection_kind(payment_info["collection_kind"])
        ar_ledger_id = await cls._resolve_ar_ledger(
            conn, room_id=target_room_id, collection_kind=collection_kind
        )
        await cls._insert_journal_entry(
            conn, target_room_id,
            reference_type="student_payment",
            reference_id=str(payment_id),
            description=dynamic_desc,
            slip_image_url=slip_image_url,
            recorded_by=user_name,
            metadata={
                "student_payment_id": payment_id,
                "legacy_transaction_id": trans_id,
                "collection_kind": collection_kind,
                "accrual": "payment",
            },
            lines=[
                {"ledger_id": asset_ledger_id, "debit": paid_amount, "credit": 0, "line_description": f"รับเงินจากนักเรียน (student_payment #{payment_id})"},
                {"ledger_id": ar_ledger_id, "debit": 0, "credit": paid_amount, "line_description": f"ตัดผู้ค้างชำระ: {payment_info['title']}"},
            ],
        )

        # ⚖️ สถานะค่าปรับเป็นเจ้าของเดียวของ `_sync_fine_status` — บิลโปรเจกต์จะไม่มีแถว fines
        #    จึงเป็นการ query ว่าง (ต้นทุนน้อย) แต่บิลค่าปรับจะเปลี่ยน issued → partially_paid/paid
        await cls._sync_fine_status(conn, [payment_id])

        return {
            "payment_id": payment_id,
            "student_payment_id": payment_id,
            "trans_id": trans_id,
            "payer_name": stu_name,
            "title": payment_info['title'],
            "amount": paid_amount,
            "status_msg": status_msg,
            "old_values": old_values,
            "new_values": {
                "payment_id": payment_id,
                "paid_amount": paid_amount,
                "paid_to_account_id": paid_to_account_id,
                "slip_image_url": slip_image_url,
                "user_name": user_name,
            },
        }

    @classmethod
    async def confirm_payment(cls, pool: asyncpg.Pool, payment_id: int, req, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None, user_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                async with conn.transaction():
                    target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                    # 🛡️ RBAC: มีแค่ผู้ดูแลการเงิน (MANAGE_FINANCE) ถึงจะรับเงินได้
                    if user_id is not None:
                        await require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")

                    # 🔒 ล็อกห้องก่อนแตะแถวใด ๆ (protocol เดียวกันทั้งระบบ — ดู `_lock_room_money`)
                    await _lock_room_money(conn, target_room_id)
                    await _assert_period_open(conn, target_room_id)

                    result = await cls._confirm_single_payment(
                        conn=conn, target_room_id=target_room_id,
                        payment_id=payment_id,
                        paid_amount=req.paid_amount,
                        paid_to_account_id=req.paid_to_account_id,
                        slip_image_url=req.slip_image_url,
                        user_name=req.user_name,
                    )

                    exec_time = int((time.time() - start_time) * 1000)
                    await service_logger.log(
                        conn=conn, action="UPDATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=None, entity_type="STUDENT_PAYMENT", entity_id=str(payment_id), status="success",
                        old_values=result["old_values"], new_values=result["new_values"], endpoint_or_command="FinanceService.confirm_payment", execution_time_ms=exec_time
                    )
                    # 📢 แจ้งเตือน Discord: มีคนจ่ายเงินแล้ว (ไม่ @everyone — โชว์ความโปร่งใส)
                    room_server_id = await cls._get_room_server_id(conn, target_room_id)
            if room_server_id:
                await ActionService.notify_payment_confirmed(
                    server_id=room_server_id,
                    payer_name=result["payer_name"],
                    title=result["title"],
                    amount=float(result["amount"]),
                    user_name=req.user_name,
                )
            return {"status": "success", "message": f"รับเงินสำเร็จ! สถานะ: {result['status_msg']}"}
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="UPDATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=None, entity_type="STUDENT_PAYMENT", entity_id=str(payment_id), status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.confirm_payment", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def batch_confirm_payments(cls, pool: asyncpg.Pool, req, user_id: int, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None) -> dict:
        """✨ รับเงินรวบยอด (Batch): ปลดหนี้หลายบิลของนักเรียนคนเดียวกันใน transaction เดียว
        → publish แจ้งเตือน Discord แค่รอบเดียว (ไม่เด้งหลาย embed เหมือนยิงทีละบิล).
        ถ้าบิลใดบิลหนึ่ง error → rollback ทั้งชุด (atomic)."""
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                async with conn.transaction():
                    target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                    # 🛡️ RBAC: มีแค่ผู้ดูแลการเงิน (MANAGE_FINANCE) ถึงจะรับเงินได้
                    await require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")

                    # 🔒 กันรายการซ้ำใน request (จ่ายบิลเดียวกันเบิ้ล) — เอาแค่ตัวแรก
                    seen_ids, items = set(), []
                    for item in req.items:
                        if item.payment_id in seen_ids:
                            continue
                        seen_ids.add(item.payment_id)
                        items.append(item)

                    payment_ids = [item.payment_id for item in items]

                    # 🔒 ลำดับการล็อก: ห้อง → บิลทั้งชุดตาม id → รายใบ (เหมือนเส้นทางออกเอกสาร)
                    #    - ล็อกห้องก่อน ⇒ ตัดวงรอบรอ ABBA ทั้งคลาส (ดู `_lock_room_money`)
                    #      รวมถึงวง `student_payments` ↔ `finance_accounts` กับ `revert_transaction`
                    #    - แล้วล็อกบิลทั้งชุด **ตามลำดับ id** ⇒ คำขอที่ส่งบิลชุดเดียวกันสลับลำดับกัน
                    #      ก็ไม่วนรอกัน (เหตุผลเต็มอยู่ใน `_lock_payments_in_order`)
                    #    - และเพราะล็อกครบ **ก่อน** แตะกระเป๋าเงิน ⇒ บิลเดียวที่กำลังรับอยู่
                    #      จะไม่กลายเป็นอีกครึ่งหนึ่งของวงรอบ
                    await _lock_room_money(conn, target_room_id)
                    await _assert_period_open(conn, target_room_id)
                    await _lock_payments_in_order(conn, payment_ids)

                    rows = await conn.fetch(
                        """SELECT SP.id, SP.student_id
                           FROM student_payments SP
                           JOIN fee_collections FC ON SP.collection_id = FC.id
                           WHERE SP.id = ANY($1) AND FC.room_id = $2 AND FC.status = 'active'""",
                        payment_ids, target_room_id
                    )
                    found_ids = {r['id'] for r in rows}
                    for item in items:
                        if item.payment_id not in found_ids:
                            raise PaymentNotFoundError(f"ไม่พบรายการ #{item.payment_id} หรือแคมเปญถูกปิดไปแล้ว")

                    # 🛡️ Batch ต้องเป็นบิลของนักเรียนคนเดียวกัน (มิฉะนั้นแจ้งเตือนรวมจะงง + จ่ายข้ามคน)
                    student_ids = {r['student_id'] for r in rows}
                    if len(student_ids) > 1:
                        raise ValueError("รายการชำระเงินต้องเป็นของนักเรียนคนเดียวกัน!")

                    # 🔎 [F5] ด่านล่วงหน้าของเลขเอกสาร — **ต้องอยู่ตรงนี้ คือก่อนลูป**
                    #    เพราะหลังลูปเงินถูกเขียนไปแล้ว (จะ rollback ก็จริง แต่ครูจะได้ข้อความ
                    #    ที่ไม่บอกว่าติดอะไร) ⇒ ที่นี่ทำให้ "ยังไม่มีรายการใดถูกบันทึก" เป็นจริง
                    #    ⚠️ ไม่ใช่ด่านความปลอดภัย — ด่านจริงยังอยู่ที่ `_issue_one` (ดู docstring
                    #       ของ `_assert_receipt_seq_budget`)
                    if req.issue_receipts:
                        await cls._assert_receipt_seq_budget(
                            conn, target_room_id, DOC_TYPE_RECEIPT, len(items),
                        )

                    results = []
                    for item in items:
                        result = await cls._confirm_single_payment(
                            conn=conn, target_room_id=target_room_id,
                            payment_id=item.payment_id,
                            paid_amount=item.paid_amount,
                            paid_to_account_id=req.paid_to_account_id,
                            slip_image_url=req.slip_image_url,
                            user_name=req.user_name,
                        )
                        results.append(result)

                        exec_time = int((time.time() - start_time) * 1000)
                        await service_logger.log(
                            conn=conn, action="UPDATE", actor_identifier=actor_identifier, client_source=client_source,
                            room_id=target_room_id, user_id=None, entity_type="STUDENT_PAYMENT", entity_id=str(item.payment_id), status="success",
                            old_values=result["old_values"], new_values=result["new_values"], endpoint_or_command="FinanceService.batch_confirm_payments", execution_time_ms=exec_time
                        )

                    # ═══════════════════════════════════════════════════════════════════
                    # 🧾 [F5] ออกใบเสร็จให้ **ทุกรายการที่เพิ่งรับเงินไป** — ในธุรกรรมเดียวกัน
                    # ═══════════════════════════════════════════════════════════════════
                    #
                    # 🔴 ทำไมต้องอยู่ใน `conn.transaction()` นี้ ไม่ใช่หลัง commit:
                    #    ทางเลือก "commit เงินก่อน แล้วค่อยออกใบเสร็จ" สร้างสถานะที่
                    #    **แก้ย้อนหลังไม่ได้** — ครูเห็น "รับเงินสำเร็จ" บนจอ แต่ไม่มีใบเสร็จ
                    #    และไม่มีอะไรบนจอฟ้องว่าขาด (จะรู้ตัวอีกทีตอนผู้ปกครองทวงเอกสาร)
                    #    ⇒ ที่นี่คือ "ได้ทั้งเงินและใบเสร็จ หรือไม่ได้ทั้งคู่"
                    #
                    # 🔒 ลำดับล็อกตรง protocol แล้วก่อนเข้าลูป: `_lock_room_money` (ห้อง) →
                    #    `_lock_payments_in_order` (บิลทั้งชุดตาม id) ⇒ ตอนที่ `_issue_one`
                    #    จองเลข `receipt_sequences` บิลทุกใบถูกยึดไว้แล้ว ไม่มีช่องให้ batch
                    #    อื่นแทรกกลางทาง · การเรียก `_lock_room_money` ซ้ำข้างใน `_issue_one`
                    #    ไม่บล็อก (advisory lock เป็น re-entrant ต่อ session)
                    #
                    # ⚠️ เรียก `ReceiptsMixin._issue_one` **ไม่ใช่ `cls._issue_one`**:
                    #    MRO ของ `FinanceService` วาง `ReceiptsMixin` ก่อน `CollectionsMixin`
                    #    ⇒ `cls.` ให้ผลเหมือนกัน แต่อ่านไม่ออกว่าตั้งใจเรียกตัวไหน และจะพัง
                    #    เงียบ ๆ ถ้ามีคนเรียก `CollectionsMixin.batch_confirm_payments` ตรง ๆ
                    #
                    # ⚠️ ส่ง `r["trans_id"]` **เจาะจง** ห้ามปล่อยเป็น `None`:
                    #    `_resolve_event` จะถอยไปหยิบ "งวดล่าสุด" ซึ่งบังเอิญถูกในเส้นทางนี้
                    #    แต่การระบุงวดที่เพิ่งสร้างตรง ๆ คือสัญญาที่ตรงกับความจริง
                    #
                    # ⚠️ **ห้ามเรียก `notify_payments_confirmed` เพิ่มที่นี่** — เงินก้อนนี้
                    #    แจ้งเตือนไปแล้วรอบเดียวด้านล่าง (การเพิ่ม embed = ping ซ้ำ ซึ่งเป็น
                    #    ความผิดพลาดที่โปรเจกต์นี้แก้ไปครั้งหนึ่งแล้ว — ดูหัวไฟล์ `receipts.py`)
                    issued, reused, batch_id = [], 0, None
                    if req.issue_receipts:
                        new_ids = []
                        for r in results:
                            out = await ReceiptsMixin._issue_one(
                                conn, target_room_id, r["payment_id"], DOC_TYPE_RECEIPT,
                                r["trans_id"], user_id, req.user_name or "—", None,
                            )
                            issued.append(out["receipt"])
                            # ⚠️ `reused` เป็น 0 **ตลอดกาลในเส้นทางนี้** และนี่คือเหตุผล:
                            #    ทุกรอบของลูปข้างบนเรียก `_confirm_single_payment` ซึ่ง
                            #    `INSERT INTO finance_transactions (...) RETURNING id` **ใหม่เสมอ**
                            #    ⇒ `trans_id` ไม่มีทางซ้ำ ⇒ `_find_existing(...)` ใน `_issue_one`
                            #    ไม่มีทาง match ⇒ สาขา `reused` ตายในเส้นทางนี้
                            #    🔒 **ห้ามลบสาขาทิ้ง** — `_issue_one` เป็นฟังก์ชันกลางที่ผู้เรียกอื่น
                            #    (เช่นออกซ้ำจากทะเบียน) reuse ได้จริง ⇒ มันเป็นสัญญาของฟังก์ชันกลาง
                            #    ไม่ใช่โค้ดตายของที่นี่ (ดู lesson ใน `.agents/skills/finance/references/money-core.md`)
                            if out["reused"]:
                                reused += 1
                            else:
                                new_ids.append(out["receipt"]["id"])

                        # 📚 จัดชุดให้ "ใบที่ออกรอบนี้" (ใบที่ reuse ไม่ถูกย้าย — ดู
                        #    `_attach_issuance_batch`) ⇒ "ออกให้ทั้งหนี้ในครั้งเดียว"
                        #    กลายเป็นชุดเดียวที่โหลดรวมเป็น PDF ได้ในคลิกเดียว
                        batch_id = await cls._attach_issuance_batch(
                            conn, room_id=target_room_id, issued=issued, new_ids=new_ids,
                            source=BATCH_SOURCE_AUTO, user_id=user_id,
                            user_name=req.user_name or "—",
                        )

                    # audit log ระดับ batch (ยืนยันว่ารับกี่รายการ + ออกใบเสร็จเลขไหนไปบ้าง)
                    await service_logger.log(
                        conn=conn, action="UPDATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=None, entity_type="STUDENT_PAYMENT_BATCH", status="success",
                        new_values={**cls._extract_req_data(req),
                                    "receipt_nos": [x["receipt_no"] for x in issued],
                                    "reused_count": reused, "batch_id": batch_id},
                        endpoint_or_command="FinanceService.batch_confirm_payments", execution_time_ms=exec_time
                    )

                    # 📢 publish ครั้งเดียว หลัง commit (รวบรวมบิลทั้งหมด)
                    room_server_id = await cls._get_room_server_id(conn, target_room_id)
            if room_server_id and results:
                await ActionService.notify_payments_confirmed(
                    server_id=room_server_id,
                    payer_name=results[0]["payer_name"],
                    items=[{"title": r["title"], "amount": float(r["amount"])} for r in results],
                    total_amount=float(sum(r["amount"] for r in results)),
                    user_name=req.user_name,
                    # 🧾 เลขที่ใบเสร็จที่เพิ่งออก (F5/PR-3) — ให้บอทขอ PDF มาแนบกับข้อความนี้
                    # ⚠️ `issued` ถูกสร้าง **ใน** transaction ที่ commit ไปแล้ว (บรรทัดบน)
                    #    และ publish อยู่นอก `async with pool.acquire()` ⇒ อ่านค่าตรงนี้ปลอดภัย
                    #    ไม่ต้องย้ายบรรทัดใด ๆ ⇒ `None` เมื่อติ๊กปิด/ไม่มีใบ ⇒ payload เดิม
                    receipt_nos=[r["receipt_no"] for r in issued],
                )
            # 🧾 ต่อท้ายด้วยจำนวนใบเสร็จ **โดยไม่ตัดทอนข้อความเดิม** — ข้อความ
            #    "รับเงินรวบยอด N รายการสำเร็จ" มีเทสต์เดิมผูกอยู่ และเป็นข้อความที่บอท
            #    Discord/หน้าจออื่นอ่าน ⇒ เติมต่อท้ายเท่านั้น
            issued_count = len(issued) - reused
            receipt_note = (
                f" · ออกใบเสร็จ {issued_count} ใบ"
                + (f" (มีอยู่แล้ว {reused} ใบ)" if reused else "")
                if issued else ""
            )
            return {
                "status": "success",
                "message": f"รับเงินรวบยอด {len(results)} รายการสำเร็จ" + receipt_note,
                "receipts": issued,
                "issued_count": issued_count,
                "reused_count": reused,
                "batch_id": batch_id,
            }
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="UPDATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=None, entity_type="STUDENT_PAYMENT_BATCH", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.batch_confirm_payments", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def get_collection_status(cls, pool: asyncpg.Pool, collection_id: int, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None, user_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                # 🛡️ สมาชิกห้องดูได้ (transparency) แต่ต้องเป็นสมาชิกห้องนี้เท่านั้น (กันข้ามห้อง)
                await require_member(conn, target_room_id, user_id)
                col_row = await conn.fetchrow(
                    """SELECT id, title, amount, due_date, status
                       FROM fee_collections
                       WHERE id = $1 AND room_id = $2 AND deleted_at IS NULL""",
                    collection_id, target_room_id,
                )
                if not col_row:
                    raise RoomNotFoundError("ไม่พบรายการเก็บเงินนี้")
                sql = """
                    SELECT
                        SP.id as payment_id, SP.student_id, SP.status, SP.paid_amount, SP.paid_at, SP.slip_image_url,
                        -- ✂️ [FIN-V2 / P6.2→P6.3] ยอดที่ถูกตัดจำหน่าย/ให้ส่วนลด + ชนิดบิล
                        --    🔴 **อ่านเท่านั้น** — ไม่ได้แก้สูตรยอดค้างของไฟล์นี้ (ดู Gotcha 1 ของ P6.2)
                        --    จำเป็นเพราะหน้าจอ CollectionDetail ต้องแสดง "ตัดหนี้ไปแล้ว" และ
                        --    ซ่อนปุ่มตัดหนี้บนบิลค่าปรับ ⇒ ถ้าไม่มีสองฟิลด์นี้ หน้าจอต้องเดา
                        SP.written_off_amount, FC.collection_kind as collection_kind,
                        S.student_no, U.prefix, U.first_name, U.last_name,
                        U.nickname, U.first_name_en, U.last_name_en, U.nickname_en,
                        FC.amount as total_amount
                    FROM student_payments SP
                    JOIN students S ON SP.student_id = S.id
                    LEFT JOIN v_student_profiles U ON U.student_id = S.id
                    JOIN fee_collections FC ON SP.collection_id = FC.id
                    WHERE SP.collection_id = $1 AND S.room_id = $2 AND SP.deleted_at IS NULL
                    ORDER BY S.student_no ASC
                """
                rows = await conn.fetch(sql, collection_id, target_room_id)
                total = len(rows)
                paid_count = sum(
                    1 for r in rows
                    if r['status'] in ('paid', 'waived')
                    or (float(r['total_amount']) - float(r['paid_amount'] or 0) - float(r['written_off_amount'] or 0)) <= 0.005
                )
                # [TIMEZONE] `paid_at` เป็น TIMESTAMP (naive) ที่เก็บเวลา UTC (เขียนด้วย NOW())
                # ต้องเติม tzinfo ก่อนส่งออก API ไม่งั้น JS จะตีเป็นเวลาเบราว์เซอร์ ⇒ เพี้ยน 7 ชม.
                # (ดู helpers._as_utc) — เป็นคู่เดียวกับ created_at ของฝั่ง legacy
                students = []
                for r in rows:
                    d = dict(r)
                    d["paid_at"] = _as_utc(d.get("paid_at"))
                    students.append(d)
                result = {
                    "collection_id": collection_id,
                    "title": col_row["title"],
                    "amount": round(float(col_row["amount"]), 2),
                    "due_date": col_row["due_date"],
                    "status": col_row["status"],
                    "summary": {"total": total, "paid": paid_count, "pending": total - paid_count},
                    "students": students,
                }

                exec_time = int((time.time() - start_time) * 1000)
                await service_logger.log(
                    conn=conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                    room_id=target_room_id, user_id=None, entity_type="STUDENT_PAYMENT", entity_id=str(collection_id), status="success",
                    endpoint_or_command="FinanceService.get_collection_status", execution_time_ms=exec_time
                )
                return result
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=None, entity_type="STUDENT_PAYMENT", entity_id=str(collection_id), status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.get_collection_status", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def remove_student_from_collection(cls, pool: asyncpg.Pool, collection_id: int, student_id: int, user_id: int, client_source: str, actor_identifier: str, user_name: str = "—", server_id: Optional[int] = None, room_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                async with conn.transaction():
                    target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                    await require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")

                    # 🔒 ล็อกห้องก่อนแตะแถวใด ๆ (protocol เดียวกันทั้งระบบ — ดู `_lock_room_money`)
                    #    จำเป็นเป็นพิเศษที่นี่เพราะเส้นทางนี้ **ลบบิลจริง** (hard delete) ซึ่ง
                    #    แข่งกับเส้นทางรับเงิน/ออกเอกสารที่กำลังถือบิลใบเดียวกันอยู่
                    await _lock_room_money(conn, target_room_id)

                    payment = await conn.fetchrow("""
                        SELECT SP.*, FC.title, FC.amount AS collection_amount,
                               FC.collection_kind AS collection_kind
                        FROM student_payments SP
                        JOIN fee_collections FC ON SP.collection_id = FC.id
                        WHERE SP.collection_id = $1 AND SP.student_id = $2 AND FC.room_id = $3
                        FOR UPDATE OF SP
                    """, collection_id, student_id, target_room_id)

                    if not payment:
                        raise PaymentNotFoundError("ไม่พบข้อมูลการเรียกเก็บเงินของนักเรียนคนนี้")

                    kind = cls._normalize_collection_kind(payment['collection_kind'])
                    if kind != COLLECTION_KIND_PROJECT:
                        # บิลค่าปรับมีวงจรของตัวเอง (แก้/ยกเลิกผ่านหน้าค่าปรับ) — ห้ามลบตรง ๆ
                        # ไม่งั้น fine/waiver/refund จะค้างชี้บิลที่หายไป
                        raise ValueError("รายการนี้เป็นค่าปรับ — ใช้วิธียกเลิกผ่านหน้าค่าปรับแทน")

                    old_values = dict(payment)
                    if payment['paid_amount'] > 0:
                        raise ValueError("ไม่สามารถลบได้ เนื่องจากนักเรียนมีการจ่ายเงิน (หรือทยอยจ่าย) เข้ามาแล้ว ให้ใช้วิธียกเลิกธุรกรรมการเงินแทน")

                    # 📒 กลับ accrual ก่อนลบบิล — source-aware (issue → รายได้, opening → equity 31002)
                    #    ยอดที่กลับ = ยอดที่ยังไม่ได้จ่าย (ที่นี่ paid_amount = 0 ⇒ เต็มจำนวน)
                    await cls._post_bill_reversal(
                        conn,
                        target_room_id,
                        payment['id'],
                        amount=float(payment['collection_amount'] or 0)
                        - float(payment['paid_amount'] or 0),
                        collection_kind=kind,
                        description=f"ลบรายชื่อนักเรียนออกจากรายการ: {payment['title']}",
                        recorded_by=actor_identifier,
                        metadata={
                            "collection_id": collection_id,
                            "student_id": student_id,
                        },
                    )

                    await conn.execute("DELETE FROM student_payments WHERE id = $1", payment['id'])

                    # 🧾 ใบแจ้งหนี้รวมยอดของนักเรียนคนนี้เป็น snapshot เก่า ⇒ void
                    #    (ให้ผู้ใช้ออกใบใหม่เอง — ไม่ auto-reissue ตามนโยบายใบรวม)
                    await cls._void_aggregate_invoices_for_students(
                        conn,
                        room_id=target_room_id,
                        student_ids=[student_id],
                        reason="ลบบิลออกจากรายการเรียกเก็บเงิน (ออกใบแจ้งหนี้ใหม่ได้)",
                        voided_by=user_id,
                    )

                    exec_time = int((time.time() - start_time) * 1000)
                    await service_logger.log(
                        conn=conn, action="DELETE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="STUDENT_PAYMENT", entity_id=str(payment['id']), status="success",
                        old_values=old_values, endpoint_or_command="FinanceService.remove_student_from_collection", execution_time_ms=exec_time
                    )
                    return {"status": "success", "message": "ลบรายชื่อนักเรียนออกจากรายการนี้สำเร็จ"}
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="DELETE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="STUDENT_PAYMENT", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.remove_student_from_collection", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def get_student_debts(cls, pool: asyncpg.Pool, student_id: int, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None, user_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                # 🛡️ สมาชิกห้องดูได้ (transparency) แต่ต้องเป็นสมาชิกห้องนี้เท่านั้น (กันข้ามห้อง)
                await require_member(conn, target_room_id, user_id)
                student = await conn.fetchrow("SELECT S.id, U.prefix, U.first_name, U.last_name, U.first_name_en, U.last_name_en FROM students S LEFT JOIN v_student_profiles U ON U.student_id = S.id WHERE S.id = $1 AND S.room_id = $2", student_id, target_room_id)
                if not student: raise RoomNotFoundError("ไม่พบข้อมูลนักเรียนคนนี้ในห้อง")

                # 📌 ใช้ predicate "บิลเปิด" มาตรฐานเดียวทั้งระบบ (ดู accrual.py)
                #    ไม่กรอง FC.status — ปิดแคมเปญไม่ใช่ล้างหนี้ · หัก written_off_amount ด้วย
                rows = await conn.fetch(f"""
                    SELECT SP.id as payment_id, FC.id as collection_id, FC.title,
                           (FC.amount - COALESCE(SP.paid_amount, 0) - COALESCE(SP.written_off_amount, 0)) AS amount,
                           FC.amount AS original_amount,
                           COALESCE(SP.paid_amount, 0) AS paid_amount,
                           COALESCE(SP.written_off_amount, 0) AS written_off_amount,
                           FC.due_date, FC.status AS collection_status,
                           FC.collection_kind AS collection_kind,
                           F.id AS fine_id
                    FROM student_payments SP
                    JOIN fee_collections FC ON SP.collection_id = FC.id
                    LEFT JOIN fines F
                           ON F.student_payment_id = SP.id AND F.deleted_at IS NULL
                    WHERE SP.student_id = $1 AND FC.room_id = $2
                      AND {cls._open_bill_predicate()}
                      AND (FC.amount - COALESCE(SP.paid_amount, 0) - COALESCE(SP.written_off_amount, 0)) > 0.005
                    ORDER BY FC.due_date ASC, FC.id ASC
                """, student_id, target_room_id)

                formatted_debts, total_pending = [], 0.0
                for r in rows:
                    row_dict = dict(r)
                    row_dict['amount'] = round(float(row_dict['amount']), 2)
                    row_dict['original_amount'] = round(float(row_dict['original_amount']), 2)
                    row_dict['paid_amount'] = round(float(row_dict['paid_amount']), 2)
                    row_dict['written_off_amount'] = round(float(row_dict['written_off_amount']), 2)
                    formatted_debts.append(row_dict)
                    total_pending += row_dict['amount']
                total_pending = round(total_pending, 2)

                credit_row = await conn.fetchval(
                    """SELECT balance_after
                       FROM student_credits
                       WHERE room_id = $1 AND student_id = $2 AND deleted_at IS NULL
                       ORDER BY id DESC LIMIT 1""",
                    target_room_id, student_id,
                )
                credit_balance = round(float(credit_row or 0), 2)
                ready_to_apply = round(min(credit_balance, total_pending), 2)

                formatted_name = _full_name(student) or "Unknown"

                result = {
                    "student_id": student_id,
                    "student_name": formatted_name,
                    "total_pending_amount": total_pending,
                    "credit_balance": credit_balance,
                    "ready_to_apply": ready_to_apply,
                    "debts": formatted_debts,
                }

                exec_time = int((time.time() - start_time) * 1000)
                await service_logger.log(
                    conn=conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                    room_id=target_room_id, user_id=None, entity_type="STUDENT_DEBT", entity_id=str(student_id), status="success",
                    endpoint_or_command="FinanceService.get_student_debts", execution_time_ms=exec_time
                )
                return result
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=None, entity_type="STUDENT_DEBT", entity_id=str(student_id), status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.get_student_debts", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def get_my_debts(cls, pool: asyncpg.Pool, user_id: int, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None) -> dict:
        """หนี้ค้างของ **ตัวเอง** — `GET /{target_id}/finance/me/debts` (บอท Discord ใช้)

        ทำไมต้องมีตัวนี้: `get_student_debts` รับ `student_id` ซึ่งบอทไม่รู้ — บอทรู้แค่
        `X-Discord-Id` ⇒ ต้องมีจุดที่แปลง "ตัวผู้เรียก" เป็น `students.id` ให้ก่อน

        **ทำไมต้องเช็ค 2 ชั้น (ทั้งสองชั้นจำเป็น — ลบชั้นไหนออกจะได้รหัสผิด):**

        1. `require_member` = แหล่งความจริงเดียวของ "เป็นสมาชิกห้องนี้ไหม" → คนนอกห้อง **403**
        2. ถ้าไม่ผ่าน แต่ผู้ใช้ **ไม่เคยมีแถว `students` เลยไม่ว่าห้องไหน** → แปลว่า "ยังไม่ได้ผูกบัญชี"
           ไม่ใช่ "ไม่มีสิทธิ์" ⇒ เปลี่ยนเป็น **404** พร้อมบอกให้ไป `/sync_room`

        ถ้าไม่มีชั้นที่ 2: นักเรียนที่ยังไม่รัน `/sync_room` (เคสที่พบบ่อยที่สุดของคำสั่งนี้) จะได้
        ข้อความ "คุณไม่ได้เป็นสมาชิกของห้องนี้" ซึ่ง **ชี้ทางแก้ผิด** — ทั้งที่ทางแก้คือผูกบัญชี
        ไม่ใช่ขอสิทธิ์ และถ้าตัดชั้นที่ 1 ออกแล้วหาแถวเองแทน (กรองด้วย room_id) คนนอกห้องจะได้ 404
        ซึ่งขัดกับพี่น้องของมัน (`get_student_debts` ตอบ 403)

        ⚠️ ชั้นที่ 2 **จงใจไม่กรอง `deleted_at`** — ผู้ใช้ที่เคยมีโปรไฟล์แล้วถูกถอดออกจากห้อง
        ต้องได้ 403 ("ไม่ใช่สมาชิกแล้ว") ไม่ใช่ 404 ("ยังไม่เคยผูกบัญชี") เพราะการเชิญให้เขา
        ไป `/sync_room` ซ้ำจะสร้างแถวซ้ำหรือล้มเหลวโดยไม่บอกสาเหตุ

        🛡️ ปลอดภัยเพราะ `student_id` ถูกกรองด้วย `user_id` ของผู้เรียกเอง → ไม่มีเส้นทาง
        อ่านหนี้คนอื่นผ่าน endpoint นี้เลย
        """
        async with pool.acquire() as conn:
            target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
            try:
                await require_member(conn, target_room_id, user_id)
            except ForbiddenError:
                # แยก "ไม่ใช่สมาชิกห้องนี้" (403) ออกจาก "ยังไม่เคยผูกโปรไฟล์นักเรียน" (404)
                has_profile = await conn.fetchval(
                    "SELECT 1 FROM students WHERE user_id = $1 LIMIT 1", int(user_id)
                )
                if not has_profile:
                    raise StudentNotFoundError(
                        "ไม่พบรายชื่อนักเรียนของคุณในระบบ (ถ้ายังไม่ได้ผูกบัญชี ลองพิมพ์ /sync_room ก่อนนะ)"
                    )
                raise

            student_id = await conn.fetchval(
                """SELECT id FROM students
                   WHERE room_id = $1 AND user_id = $2 AND status = 'active' AND deleted_at IS NULL
                   ORDER BY id LIMIT 1""",
                target_room_id, int(user_id),
            )

        if student_id is None:
            raise StudentNotFoundError("ไม่พบรายชื่อนักเรียนของคุณในห้องนี้ (ลองพิมพ์ /sync_room ก่อนนะ)")

        return await cls.get_student_debts(
            pool, student_id=student_id, client_source=client_source, actor_identifier=actor_identifier,
            server_id=server_id, room_id=target_room_id, user_id=user_id,
        )

    @classmethod
    async def add_student_to_collection(cls, pool: asyncpg.Pool, collection_id: int, student_id: int, user_id: int, client_source: str, actor_identifier: str, user_name: str = "—", server_id: Optional[int] = None, room_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                async with conn.transaction():
                    target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                    await require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")

                    # 🔒 ล็อกห้องก่อนแตะแถวใด ๆ (protocol เดียวกันทั้งระบบ — ดู `_lock_room_money`)
                    await _lock_room_money(conn, target_room_id)

                    # 🛡️ ต้องเป็นสมาชิก active เท่านั้น (กัน pending/left student เข้ารายการเก็บเงิน)
                    if not await conn.fetchval("SELECT id FROM students WHERE id = $1 AND room_id = $2 AND status = 'active'", student_id, target_room_id):
                        raise RoomNotFoundError("ไม่พบเด็กคนนี้ในห้อง")
                    collection = await conn.fetchrow(
                        """SELECT id, amount, collection_kind FROM fee_collections
                           WHERE id = $1 AND room_id = $2 AND status = 'active'""",
                        collection_id, target_room_id,
                    )
                    if not collection:
                        raise ValueError("ไม่พบรายการเรียกเก็บเงินนี้ หรือแคมเปญถูกปิดไปแล้ว!")
                    kind = cls._normalize_collection_kind(collection['collection_kind'])
                    if kind != COLLECTION_KIND_PROJECT:
                        # ค่าปรับออกบิลผ่านหน้าค่าปรับเท่านั้น (ต้องมี fine row + INV- ผูกกัน)
                        raise ValueError("รายการนี้เป็นค่าปรับ — ออกบิลผ่านหน้าค่าปรับแทน")

                    try:
                        # 📒 สร้างบิล + ลง accrual ใน transaction เดียวกัน
                        await cls._create_bills_with_accrual(
                            conn,
                            room_id=target_room_id,
                            collection_id=collection_id,
                            student_ids=[student_id],
                            amount=float(collection['amount']),
                            collection_kind=kind,
                            recorded_by=actor_identifier,
                        )
                    except asyncpg.exceptions.UniqueViolationError:
                        raise ValueError("เพื่อนคนนี้มีชื่อในรายการนี้อยู่แล้ว")

                    # 🧾 หนี้ของนักเรียนคนนี้เพิ่มขึ้น ⇒ ใบแจ้งหนี้รวมยอดเดิมเป็น snapshot เก่า
                    await cls._void_aggregate_invoices_for_students(
                        conn,
                        room_id=target_room_id,
                        student_ids=[student_id],
                        reason="เพิ่มบิลเข้ารายการเรียกเก็บเงิน (ออกใบแจ้งหนี้ใหม่ได้)",
                        voided_by=user_id,
                    )

                    exec_time = int((time.time() - start_time) * 1000)
                    await service_logger.log(
                        conn=conn, action="CREATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="STUDENT_PAYMENT", status="success",
                        new_values={"collection_id": collection_id, "student_id": student_id}, endpoint_or_command="FinanceService.add_student_to_collection", execution_time_ms=exec_time
                    )
                    return {"status": "success", "message": "เพิ่มเพื่อนเข้าสู่การเก็บเงินแล้ว"}
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="CREATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="STUDENT_PAYMENT", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.add_student_to_collection", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def get_all_collections(cls, pool: asyncpg.Pool, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None, user_id: Optional[int] = None) -> List[dict]:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                # 🛡️ สมาชิกห้องดูได้ (transparency) แต่ต้องเป็นสมาชิกห้องนี้เท่านั้น (กันข้ามห้อง)
                await require_member(conn, target_room_id, user_id)
                # 🚫 โปรเจกต์ซ่อนของค่าปรับ (`collection_kind='fine'`) ต้องไม่โผล่ในหน้าแคมเปญ
                rows = await conn.fetch(
                    """SELECT FC.id, FC.title, FC.amount, FC.due_date, FC.status, FC.collection_kind,
                              FC.late_fee_mode, FC.late_fee_amount, FC.late_fee_grace_days,
                              COUNT(SP.id)::int AS total_students,
                              COUNT(SP.id) FILTER (
                                  WHERE SP.status IN ('paid', 'waived')
                                     OR (FC.amount - COALESCE(SP.paid_amount, 0) - COALESCE(SP.written_off_amount, 0)) <= 0.005
                              )::int AS paid_students,
                              COALESCE(BOOL_OR(COALESCE(SP.paid_amount, 0) > 0), FALSE) AS has_payments
                       FROM fee_collections FC
                       LEFT JOIN student_payments SP
                              ON SP.collection_id = FC.id AND SP.deleted_at IS NULL
                       WHERE FC.room_id = $1 AND FC.collection_kind = $2 AND FC.deleted_at IS NULL
                       GROUP BY FC.id
                       ORDER BY FC.id DESC""",
                    target_room_id, COLLECTION_KIND_PROJECT,
                )
                result = [dict(row) for row in rows]

                exec_time = int((time.time() - start_time) * 1000)
                await service_logger.log(
                    conn=conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                    room_id=target_room_id, user_id=None, entity_type="FEE_COLLECTION", status="success",
                    endpoint_or_command="FinanceService.get_all_collections", execution_time_ms=exec_time
                )
                return result
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=None, entity_type="FEE_COLLECTION", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.get_all_collections", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def update_collection(cls, pool: asyncpg.Pool, collection_id: int, req, user_id: int, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                async with conn.transaction():
                    target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                    await require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")
                    # 🔒 ล็อกห้องก่อนแตะแถวใด ๆ (protocol เดียวกันทั้งระบบ — ดู `_lock_room_money`)
                    #    ⚠️ เส้นนี้ "แตะเงิน" แม้ไม่เขียนตารางการเงินตรง ๆ: `fee_collections.amount`
                    #       คือยอดที่ทุกบิลในแคมเปญใช้คำนวณ ⇒ ต้องไม่ถูกแก้พร้อมกับที่
                    #       confirm_payment กำลังรับเงินเข้าบิลของแคมเปญเดียวกัน
                    #       (guard "มีเงินโอนเข้ามาแล้ว" ข้างล่างจะอ่านค่าเก่าไปตัดสินใจ ถ้าไม่มีล็อก)
                    await _lock_room_money(conn, target_room_id)
                    current_data = await conn.fetchrow("SELECT * FROM fee_collections WHERE id = $1 AND room_id = $2", collection_id, target_room_id)
                    if not current_data: raise RoomNotFoundError("ไม่พบแคมเปญนี้")

                    kind = cls._normalize_collection_kind(current_data['collection_kind'])
                    if kind != COLLECTION_KIND_PROJECT:
                        # ค่าปรับแก้ยอดผ่านหน้าค่าปรับ (ต้องปรับ fines.amount + INV- ด้วย)
                        raise ValueError("รายการนี้เป็นค่าปรับ — แก้ไขผ่านหน้าค่าปรับแทน")

                    old_values = dict(current_data)

                    updates, values, idx, changed_labels = [], [], 1, []

                    if req.title is not None:
                        updates.append(f"title = ${idx}"); values.append(req.title); idx += 1; changed_labels.append("title")
                    amount_changed = req.amount is not None and float(req.amount) != float(current_data['amount'])
                    if amount_changed:
                        if await conn.fetchval("SELECT 1 FROM student_payments WHERE collection_id = $1 AND paid_amount > 0 LIMIT 1", collection_id):
                            raise ValueError("ไม่สามารถแก้จำนวนเงินได้ เนื่องจากมีเงินโอนเข้ามาแล้ว!")
                        updates.append(f"amount = ${idx}"); values.append(req.amount); idx += 1; changed_labels.append("amount")
                    if req.due_date is not None:
                        updates.append(f"due_date = ${idx}"); values.append(req.due_date); idx += 1; changed_labels.append("due_date")
                    if req.status is not None:
                        updates.append(f"status = ${idx}"); values.append(req.status); idx += 1; changed_labels.append("status")

                    # ⏰ นโยบายค่าปรับล่าช้า (P6.5) — ส่งเฉพาะคีย์ที่จะแก้ (`None` = ไม่แตะ)
                    #    ตรวจความถูกต้องจากค่าที่ **จะมีผลจริง** หลัง merge กับค่าเดิม
                    #    (เช่น เปลี่ยนโหมดเป็น `percent` โดยไม่ส่งอัตรามา = ใช้ค่าเดิม)
                    late_fee_sent = any(
                        getattr(req, k, None) is not None
                        for k in ("late_fee_mode", "late_fee_amount", "late_fee_grace_days")
                    )
                    if late_fee_sent:
                        new_mode = req.late_fee_mode or current_data["late_fee_mode"]
                        new_fee = (
                            float(req.late_fee_amount)
                            if req.late_fee_amount is not None
                            else float(current_data["late_fee_amount"] or 0)
                        )
                        if new_mode != "none" and new_fee <= 0:
                            raise ValueError("ต้องระบุจำนวน/เปอร์เซ็นต์ค่าปรับล่าช้าให้มากกว่า 0")
                        if new_mode == "percent" and new_fee > 100:
                            raise ValueError("เปอร์เซ็นต์ค่าปรับล่าช้าต้องไม่เกิน 100")
                        for column in ("late_fee_mode", "late_fee_amount", "late_fee_grace_days"):
                            val = getattr(req, column, None)
                            if val is not None:
                                updates.append(f"{column} = ${idx}")
                                values.append(val)
                                idx += 1
                                changed_labels.append(column)

                    if not updates: return {"status": "success", "message": "ไม่มีข้อมูลให้เปลี่ยนแปลง"}

                    values.extend([collection_id, target_room_id])
                    res = await conn.execute(f"UPDATE fee_collections SET {', '.join(updates)} WHERE id = ${idx} AND room_id = ${idx + 1}", *values)
                    if res == "UPDATE 0": raise RoomNotFoundError("ไม่พบแคมเปญนี้")

                    if amount_changed:
                        # 📒 เกณฑ์คงค้าง: บิลที่ยัง pending ต้องปรับยอด AR ตามส่วนต่าง
                        #    source-aware — บิลยุค issue → ปรับรายได้, บิลยุค opening → ปรับ equity 31002
                        delta = round(float(req.amount) - float(current_data['amount']), 2)
                        pending_ids = await conn.fetch(
                            """SELECT id FROM student_payments
                               WHERE collection_id = $1 AND status = 'pending' AND deleted_at IS NULL""",
                            collection_id,
                        )
                        for row in pending_ids:
                            await cls._post_bill_adjustment(
                                conn, target_room_id, row['id'],
                                delta=delta,
                                collection_kind=kind,
                                description=f"แก้ยอดแคมเปญ: {req.title or current_data['title']}",
                                recorded_by=actor_identifier,
                                metadata={"collection_id": collection_id},
                            )

                    if amount_changed or req.title is not None:
                        # 🧾 ใบแจ้งหนี้รวมเป็น snapshot — ข้อมูลบนใบเปลี่ยน ⇒ void ใบเดิม
                        affected = await conn.fetch(
                            "SELECT DISTINCT student_id FROM student_payments WHERE collection_id = $1",
                            collection_id,
                        )
                        await cls._void_aggregate_invoices_for_students(
                            conn,
                            room_id=target_room_id,
                            student_ids=[r['student_id'] for r in affected],
                            reason="แก้ไขรายการเรียกเก็บเงิน (ออกใบแจ้งหนี้ใหม่ได้)",
                            voided_by=user_id,
                        )

                    new_values = cls._extract_req_data(req)
                    exec_time = int((time.time() - start_time) * 1000)
                    await service_logger.log(
                        conn=conn, action="UPDATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FEE_COLLECTION", entity_id=str(collection_id), status="success",
                        old_values=old_values, new_values=new_values, endpoint_or_command="FinanceService.update_collection", execution_time_ms=exec_time
                    )
                return {"status": "success", "message": "อัปเดตข้อมูลสำเร็จ"}
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="UPDATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FEE_COLLECTION", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.update_collection", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def get_all_debtors(cls, pool: asyncpg.Pool, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None, user_id: Optional[int] = None) -> List[dict]:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                # 🛡️ สมาชิกห้องดูได้ (transparency) แต่ต้องเป็นสมาชิกห้องนี้เท่านั้น (กันข้ามห้อง)
                await require_member(conn, target_room_id, user_id)
                # 💳 [F4] `credit_balance` มาจาก LATERAL บนแถวล่าสุดของ `student_credits`
                #    ⚠️ **ห้ามใช้ `JOIN student_credits` ตรง ๆ** — จะกลายเป็น join กับ
                #    *ทุกแถว* ของเครดิต (topup/apply/reverse) ⇒ ยอดค้างถูกคูณตามจำนวนรายการ
                #    และบิลที่ `SP.status='pending'` ของคนเดียวกันจะถูกนับซ้ำหลายรอบ
                #    (และจะทำให้ `overdue_count` เพี้ยนไปด้วย ซึ่งเป็นฟิลด์เดิมที่มีเทสต์อยู่)
                # 📌 predicate "บิลเปิด" มาตรฐานเดียว (ไม่กรอง FC.status) — ยอดนี้ต้องตรงกับ
                #    `get_student_debts`, `_load_open_bills`, AR ledger และใบแจ้งหนี้รวม
                rows = await conn.fetch(f"""
                    SELECT S.id as student_id, S.student_no, U.prefix, U.first_name, U.last_name, U.first_name_en, U.last_name_en,
                           COUNT(SP.id) as overdue_count,
                           SUM(FC.amount - COALESCE(SP.paid_amount, 0) - COALESCE(SP.written_off_amount, 0)) as total_pending_amount,
                           COALESCE(CR.balance_after, 0) as credit_balance
                    FROM students S LEFT JOIN v_student_profiles U ON U.student_id = S.id
                    JOIN student_payments SP ON S.id = SP.student_id JOIN fee_collections FC ON SP.collection_id = FC.id
                    LEFT JOIN LATERAL (
                        SELECT balance_after FROM student_credits
                        WHERE room_id = S.room_id AND student_id = S.id AND deleted_at IS NULL
                        ORDER BY id DESC LIMIT 1
                    ) CR ON TRUE
                    WHERE S.room_id = $1 AND {cls._open_bill_predicate()}
                    GROUP BY S.id, S.student_no, U.prefix, U.first_name, U.last_name, U.first_name_en, U.last_name_en, CR.balance_after
                    HAVING SUM(FC.amount - COALESCE(SP.paid_amount, 0) - COALESCE(SP.written_off_amount, 0)) > 0.005
                    ORDER BY S.student_no ASC
                """, target_room_id)
                debtors = []
                for r in rows:
                    name = _full_name(r) or "Unknown"
                    # 💰 `total_pending_amount` = ยอด **ดิบ** คงความหมายเดิมไว้เป๊ะ
                    #    (`DebtorList.vue` และบอท `finance_api.py` อ่านฟิลด์นี้อยู่)
                    #    ส่วนยอดที่ต้องเก็บจริงส่งมาเป็นฟิลด์ใหม่ `net_pending_amount`
                    pending = float(r['total_pending_amount'])
                    credit = float(r['credit_balance'])
                    debtors.append({
                        "student_id": r['student_id'], "student_no": r['student_no'],
                        "student_name": name, "overdue_count": r['overdue_count'],
                        "total_pending_amount": pending,
                        "credit_balance": round(credit, 2),
                        # 🎯 ชื่อฟิลด์บอกเองว่าหักเครดิตแล้ว — ไม่ต้องให้ผู้ใช้ไปเดา
                        #    ว่า "pending" อันไหนหักแล้ว (และ max(...,0) กันยอดติดลบ
                        #    ในกรณีที่เครดิตเหลือมากกว่ายอดค้าง ซึ่งเป็นเรื่องปกติ)
                        "net_pending_amount": round(max(pending - credit, 0.0), 2),
                    })
                
                exec_time = int((time.time() - start_time) * 1000)
                await service_logger.log(
                    conn=conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                    room_id=target_room_id, user_id=None, entity_type="DEBTOR_LIST", status="success",
                    endpoint_or_command="FinanceService.get_all_debtors", execution_time_ms=exec_time
                )
                return debtors
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=None, entity_type="DEBTOR_LIST", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.get_all_debtors", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e
