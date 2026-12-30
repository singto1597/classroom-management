"""รายการรับ-จ่าย / โอนเงิน / revert + time-based routing legacy/v2/merged"""
import asyncpg
import io
import json
import re
import time
from datetime import date, datetime, time as dtime, timedelta
from typing import List, Optional, Dict, Any

from core.logger import AuditLogger
from core.exceptions import (
    ConflictError, RoomNotFoundError, PaymentNotFoundError, TransactionNotFoundError,
)
from core.rbac import require_permission, require_member
from services.action_service import ActionService

from .constants import (
    THAI_TZ, CUTOFF_DATE, MONEY_NUM_FMT, PCT_NUM_FMT, ACCOUNT_TYPE_LABELS,
    COLLECTION_STATUS_LABELS, REFERENCE_TYPE_LABELS, MANAGEMENT_TAB_COLORS,
    ACCOUNTING_TAB_COLORS, RECONCILE_REFERENCE_TYPE, RECONCILE_EQUITY_CODE,
    RECONCILE_EQUITY_NAME, _CLAMP_START_NOTE, _CLAMP_EMPTY_NOTE,
    DOC_TYPE_RECEIPT, DOC_TYPE_DEPOSIT, DOC_TYPE_INCOME, DOC_TYPE_PAYMENT_VOUCHER,
    DOC_TYPE_LABELS,
    DOC_STATUS_ACTIVE, DOC_STATUS_VOIDED,
    CREDIT_ENTRY_TOPUP, CREDIT_ENTRY_REVERSE,
)
from .helpers import (
    _naive_thai_dt, _clamp_to_cutoff, _ExportPeriodView, _resolve_inclusive_period,
    _legacy_id_from_journal, _thai_day_start, _thai_day_end, _as_utc,
)
from .base import _assert_period_open, _lock_room_money, service_logger


class TransactionsMixin:
    @classmethod
    async def add_transaction(cls, pool: asyncpg.Pool, req, user_id: int, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                async with conn.transaction():
                    target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                    await require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")

                    # 🧾 [F6] "อีกฝ่าย" ของรายการ — บังคับ **ก่อน** คำสั่งเขียนใด ๆ
                    #    ⇒ คำขอที่ไม่ผ่านได้ 400 โดยไม่ทิ้งร่องรอยอะไรลงฐานข้อมูลเลย
                    #    🔴 บังคับที่นี่ **ไม่ใช่ที่ Pydantic** (`TransactionCreate` ปล่อยเป็น
                    #       Optional โดยเจตนา): อยากได้ข้อความไทยที่บอกทางออก ไม่ใช่ 422 ดิบ
                    #       และการบังคับที่ชั้น schema จะทำให้เทสต์ที่ POST รายจ่ายโดยคาด 400
                    #       จากเหตุอื่น **ผ่านเพราะด่านใหม่นี้แทน** = false positive เงียบ ๆ
                    #
                    #    ทำไมบังคับทั้งสองทิศ: ทั้งใบสำคัญจ่ายและใบรับเงินพิมพ์ชื่ออีกฝ่าย
                    #    ลงบนกระดาษจริง · ปล่อยว่าง = เอกสารการเงินที่ไม่มีคู่กรณี
                    #    (เทมเพลตจะพิมพ์ "-" ซึ่งอ่านได้ว่า "ข้อมูลหาย" ไม่ใช่ "ไม่ระบุ")
                    payee_name = (req.payee_name or "").strip()
                    if not payee_name:
                        raise ValueError(
                            "ต้องระบุผู้เบิก/ผู้รับเงิน (ฝั่งรายจ่าย) หรือผู้จ่ายเงิน "
                            "(ฝั่งรายรับ) เพราะชื่อนี้พิมพ์ลงบนเอกสารที่ออกให้"
                        )

                    # 🔒 ล็อกห้องก่อนแตะแถวใด ๆ (protocol เดียวกันทั้งระบบ — ดู `_lock_room_money`)
                    await _lock_room_money(conn, target_room_id)
                    await _assert_period_open(conn, target_room_id)

                    current_balance = await conn.fetchval(
                        "SELECT balance FROM finance_accounts WHERE id = $1 AND room_id = $2 AND deleted_at IS NULL FOR UPDATE",
                        req.account_id, target_room_id
                    )
                    if current_balance is None: raise ValueError("ไม่พบบัญชีนี้ในห้องของคุณ")
                    # 💡 balance กลับมาจาก DECIMAL เป็น Decimal (มี binary noise จาก float ที่เก็บเข้า)
                    # ต้อง cast float() ทั้งสองฝั่งก่อนเปรียบเทียบ (ตาม CLAUDE.md: cast float ก่อนเสมอ)
                    if req.transaction_type == 'expense' and float(current_balance) < float(req.amount):
                        raise ValueError(f"เงินไม่พอ! ยอดคงเหลือคือ {current_balance} บาท")

                    cat = await conn.fetchrow("SELECT room_id, category_type FROM finance_categories WHERE id = $1 AND deleted_at IS NULL", req.category_id)
                    if not cat or cat['room_id'] != target_room_id: raise ValueError("หมวดหมู่นี้ไม่มีอยู่ หรือไม่ใช่ของห้องคุณ!")
                    if cat['category_type'] != req.transaction_type:
                        raise ValueError(f"ประเภทหมวดหมู่ ({cat['category_type']}) ไม่ตรงกับประเภทการบันทึก ({req.transaction_type})!")

                    # [DUAL-WRITE] ดึง id ของ legacy transaction เพื่อเก็บลง journal metadata (สำหรับ revert)
                    # 🆕 [F6] `RETURNING id, created_at` — `created_at` คือ **เวลาของเหตุการณ์**
                    #    ที่จะกลายเป็นปี พ.ศ. บนเลขเอกสาร (ท่าเดียวกับ `credits.py:356-363`)
                    #    ⚠️ ห้ามใช้เวลาของแอป: 3 replica มีนาฬิกาคนละเรือน และค่า DEFAULT
                    #       ของคอลัมน์คือ `CURRENT_TIMESTAMP` = transaction_timestamp
                    new_tx = await conn.fetchrow(
                        """INSERT INTO finance_transactions
                           (room_id, account_id, category_id, amount, description, transaction_type, slip_image_url, recorded_by,
                            payee_name, approver_name, attachment_count)
                           VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11) RETURNING id, created_at""",
                        target_room_id, req.account_id, req.category_id, req.amount,
                        req.description, req.transaction_type, req.slip_image_url, req.user_name,
                        payee_name, (req.approver_name or "").strip() or None, req.attachment_count,
                    )
                    new_tx_id = new_tx["id"]
                    # ⏱️ `created_at` เป็น TIMESTAMP **naive ที่เก็บเวลา UTC** ⇒ ต้องติดป้าย
                    #    UTC ก่อน ห้ามเรียก `.astimezone()` กับค่าดิบ (จะเงียบ ๆ ใช้ TZ ของเครื่อง)
                    event_at = _as_utc(new_tx["created_at"])

                    if req.transaction_type == 'income':
                        await conn.execute("UPDATE finance_accounts SET balance = balance + $1 WHERE id = $2", req.amount, req.account_id)
                    elif req.transaction_type == 'expense':
                        await conn.execute("UPDATE finance_accounts SET balance = balance - $1 WHERE id = $2", req.amount, req.account_id)

                    # [DUAL-WRITE] เขียนฝั่ง Double-Entry (หัวบิล + 2 บรรทัด เดบิต/เครดิต) ใน transaction เดียวกัน
                    asset_ledger_id = await cls._resolve_asset_ledger(conn, target_room_id, req.account_id)
                    category_ledger_id = await cls._resolve_category_ledger(conn, target_room_id, req.category_id, req.transaction_type)
                    if req.transaction_type == 'income':
                        lines = [
                            {"ledger_id": asset_ledger_id, "debit": req.amount, "credit": 0, "line_description": f"รับเงินเข้าบัญชี: {req.account_id}"},
                            {"ledger_id": category_ledger_id, "debit": 0, "credit": req.amount, "line_description": f"รายได้: {req.description}"},
                        ]
                    else:  # expense
                        lines = [
                            {"ledger_id": category_ledger_id, "debit": req.amount, "credit": 0, "line_description": f"ค่าใช้จ่าย: {req.description}"},
                            {"ledger_id": asset_ledger_id, "debit": 0, "credit": req.amount, "line_description": f"เงินออกจากบัญชี: {req.account_id}"},
                        ]
                    await cls._insert_journal_entry(
                        conn, target_room_id,
                        reference_type="manual_transaction",
                        reference_id=str(new_tx_id),
                        description=req.description,
                        slip_image_url=req.slip_image_url,
                        recorded_by=req.user_name,
                        metadata={"legacy_transaction_id": new_tx_id},
                        lines=lines,
                    )

                    # ──────────────────────────────── 🧾 [F6] เอกสารประกอบของรายการ
                    # 🔑 ออก **ภายใน transaction นี้** ไม่เปิด transaction ของตัวเอง ⇒
                    #    เอกสารไม่มีทางอยู่โดยไม่มีรายการ และกลับกัน (atomic) · ไม่มี entry
                    #    point สาธารณะใหม่ ⇒ **ไม่ต้องแก้ `_MONEY_PATHS`** เพราะ issuer
                    #    ไม่ได้เรียก `require_permission` และไม่ได้เปิด transaction เอง
                    # 🔒 `_lock_room_money` ถูกยึดไปแล้วข้างบน ⇒ ไม่มีจุดล็อกใหม่ให้ดูแล
                    document = None
                    if req.transaction_type == "income":
                        issued_at = await conn.fetchval("SELECT CURRENT_TIMESTAMP")
                        document = await cls._issue_income_doc(
                            conn, target_room_id, new_tx_id, req.amount,
                            payee_name, user_id, req.user_name,
                            # 📝 คำอธิบายรายการกลายเป็น "หมายเหตุ" บนใบ — บรรทัดรายการ
                            #    ของใบรับเงินเป็นถ้อยคำประจำชนิด (เหมือนใบ DEP) ไม่ใช่ชื่อแคมเปญ
                            note=req.description,
                            event_at_db=event_at, issued_at_db=issued_at,
                        )
                    else:  # expense — ใบสำคัญจ่าย (สเปก 5 ส่วนของผู้ใช้)
                        issued_at = await conn.fetchval("SELECT CURRENT_TIMESTAMP")
                        document = await cls._issue_payment_voucher(
                            conn, target_room_id, new_tx_id, req.amount,
                            payee_name, user_id, req.user_name,
                            note=req.description,
                            event_at_db=event_at, issued_at_db=issued_at,
                            # 📸 snapshot ข้างในดึง "ช่องทางจ่าย" จากกระเป๋า + "งบที่ครอบ"
                            #    จาก `finance_budgets` เอง ⇒ ผู้เรียกส่งแค่ id ที่ชี้เป้า
                            account_id=req.account_id, category_id=req.category_id,
                            approver_name=(req.approver_name or "").strip() or None,
                            attachment_count=req.attachment_count or 0,
                        )

                    new_values = cls._extract_req_data(req)
                    exec_time = int((time.time() - start_time) * 1000)
                    await service_logger.log(
                        conn=conn, action="CREATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FINANCE_TRANSACTION", status="success",
                        new_values=new_values, endpoint_or_command="FinanceService.add_transaction", execution_time_ms=exec_time
                    )
                    # 📢 แจ้งเตือน Discord: มีรายรับ/รายจ่ายใหม่ (ไม่ @everyone — แค่โชว์ความโปร่งใส)
                    room_server_id = await cls._get_room_server_id(conn, target_room_id)

            # 🧾 เลขเอกสารต้องรอดถึงหน้าจอ — `response_model` เป็นคนตัดสิน (ดู
            #    `TransactionCreateResponse`) · คีย์พวกนี้เป็น `None` เมื่อไม่มีเอกสาร
            doc_row = document["receipt"] if document else None
            if room_server_id:
                # 🧾 [F6/PR-6] แนบ PDF ของเอกสารที่เพิ่งออก (ใบสำคัญจ่าย/ใบรับเงิน) เข้ากับ
                #    **ข้อความเดิม** — ไม่ส่ง event ใหม่ เพราะเงินก้อนนี้แจ้งเตือนไปแล้ว
                #    🔑 จุดนี้อยู่ **หลัง** `async with conn.transaction()` ออกไปแล้ว ⇒ เลข
                #       เอกสารถูก commit จริงบนฐานข้อมูลก่อน publish เสมอ (บอทขอ PDF ผ่าน
                #       API ได้ทันที ไม่มี race กับ commit)
                #    ⚠️ `document` เป็น `None` เมื่อไม่มีเอกสาร ⇒ ส่ง `receipt_nos=None`
                #       ⇒ `notify_new_finance` **ไม่ใส่คีย์นั้นลง payload เลย**
                await ActionService.notify_new_finance(
                    server_id=room_server_id,
                    txn_type=req.transaction_type,
                    amount=float(req.amount),
                    description=req.description,
                    user_name=req.user_name,
                    receipt_nos=[doc_row["receipt_no"]] if doc_row else None,
                )
            return {
                "status": "success",
                "message": (
                    f"บันทึกรายการสำเร็จ — ออก{document['receipt']['doc_type_label']} "
                    f"เลขที่ {document['receipt']['receipt_no']} แล้ว"
                    if document else "บันทึกรายการสำเร็จ"
                ),
                "receipt_no": doc_row["receipt_no"] if doc_row else None,
                "doc_type": doc_row["doc_type"] if doc_row else None,
                "doc_type_label": doc_row["doc_type_label"] if doc_row else None,
                # 📎 ให้หน้าจอแนบไฟล์หลักฐานได้ทันทีหลังบันทึก (ต้องอยู่ใน response_model ด้วย)
                "transaction_id": new_tx_id,
            }
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="CREATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FINANCE_TRANSACTION", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.add_transaction", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def transfer_money(cls, pool: asyncpg.Pool, req, user_id: int, client_source: str, actor_identifier: str, server_id: Optional[int] = None, room_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        if req.from_account_id == req.to_account_id: raise ValueError("โอนเงินเข้าบัญชีเดิมไม่ได้!")

        try:
            async with pool.acquire() as conn:
                async with conn.transaction():
                    target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                    await require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")

                    # 🔒 ล็อกห้องก่อนแตะแถวใด ๆ (protocol เดียวกันทั้งระบบ — ดู `_lock_room_money`)
                    #    ⚠️ เส้นทางนี้ยึด `from` แล้วค่อยยึด `to` ⇒ ลำดับขึ้นกับ **ทิศทางที่ผู้ใช้ส่ง**
                    #    ⇒ โอนสองรายการทิศตรงข้ามบนบัญชีคู่เดียวกันจะวนรอกันเอง ถ้าไม่มีล็อกห้อง
                    await _lock_room_money(conn, target_room_id)
                    await _assert_period_open(conn, target_room_id)

                    # 🔁 idempotency (optional) — ตรวจใต้ล็อกห้องผ่าน journal metadata
                    idem_key = (getattr(req, "idempotency_key", None) or "").strip() or None
                    if idem_key:
                        existing_je = await conn.fetchrow(
                            """SELECT reference_id, metadata FROM journal_entries
                               WHERE room_id = $1 AND reference_type = 'transfer'
                                 AND status <> 'voided' AND deleted_at IS NULL
                                 AND metadata->>'idempotency_key' = $2
                               ORDER BY id LIMIT 1""",
                            target_room_id, idem_key,
                        )
                        if existing_je:
                            meta = existing_je["metadata"]
                            if isinstance(meta, str):
                                try:
                                    meta = json.loads(meta)
                                except (TypeError, ValueError):
                                    meta = {}
                            meta = meta if isinstance(meta, dict) else {}
                            tx_ids = meta.get("legacy_transaction_ids") or []
                            if (
                                meta.get("from_account_id") not in (None, req.from_account_id)
                                or meta.get("to_account_id") not in (None, req.to_account_id)
                                or (
                                    meta.get("amount") is not None
                                    and round(float(meta["amount"]), 2) != round(float(req.amount), 2)
                                )
                            ):
                                raise ConflictError(
                                    "รหัสกันโอนซ้ำนี้ถูกใช้กับรายการโอนอื่นแล้ว — กรุณาใช้รหัสใหม่"
                                )
                            return {
                                "status": "success",
                                "message": "โอนเงินสำเร็จ (รายการเดิม)",
                                "transfer_group_id": meta.get("transfer_group_id") or int(existing_je["reference_id"]),
                                "tx_from_id": meta.get("legacy_transaction_id") or (tx_ids[0] if len(tx_ids) > 0 else None),
                                "tx_to_id": tx_ids[1] if len(tx_ids) > 1 else None,
                                "reused": True,
                            }

                    current_balance = await conn.fetchval(
                        "SELECT balance FROM finance_accounts WHERE id = $1 AND room_id = $2 AND deleted_at IS NULL FOR UPDATE",
                        req.from_account_id, target_room_id
                    )
                    if current_balance is None: raise RoomNotFoundError("ไม่พบบัญชีต้นทาง")
                    # Decimal vs float — cast float() ทั้งสองฝั่ง (ลบ binary noise) ก่อนเทียบ
                    if float(current_balance) < float(req.amount): raise ValueError("ยอดเงินในบัญชีต้นทางไม่เพียงพอ!")

                    # 🛡️ กันการโอนเงินข้ามห้อง (cross-room leak): ต้องเช็คบัญชีปลายทางด้วย
                    if not await conn.fetchval(
                        "SELECT 1 FROM finance_accounts WHERE id = $1 AND room_id = $2 AND deleted_at IS NULL",
                        req.to_account_id, target_room_id
                    ):
                        raise RoomNotFoundError("ไม่พบบัญชีปลายทาง")

                    group_id = await conn.fetchval("SELECT nextval('transfer_group_id_seq')")
                    
                    await conn.execute("UPDATE finance_accounts SET balance = balance - $1 WHERE id = $2", req.amount, req.from_account_id)
                    # [DUAL-WRITE] ดึง id ของ legacy transaction ขาออก เพื่อเก็บใน journal metadata
                    tx_from_id = await conn.fetchval(
                        """INSERT INTO finance_transactions (room_id, account_id, amount, description, transaction_type, transfer_group_id, recorded_by)
                           VALUES ($1, $2, $3, $4, 'expense', $5, $6) RETURNING id""",
                        target_room_id, req.from_account_id, req.amount, f"โอนออก: {req.description}", group_id, req.user_name
                    )

                    await conn.execute("UPDATE finance_accounts SET balance = balance + $1 WHERE id = $2", req.amount, req.to_account_id)
                    # [DUAL-WRITE] ดึง id ของ legacy transaction ขาเข้า เพื่อเก็บใน journal metadata
                    tx_to_id = await conn.fetchval(
                        """INSERT INTO finance_transactions (room_id, account_id, amount, description, transaction_type, transfer_group_id, recorded_by)
                           VALUES ($1, $2, $3, $4, 'income', $5, $6) RETURNING id""",
                        target_room_id, req.to_account_id, req.amount, f"รับโอน: {req.description}", group_id, req.user_name
                    )

                    # [DUAL-WRITE] เขียนฝั่ง Double-Entry: ย้ายเงินระหว่างบัญชีสินทรัพย์ (Dr ปลายทาง / Cr ต้นทาง)
                    # เก็บ transfer_group_id + legacy_transaction_id ทั้งสองข้างไว้ใน metadata → revert ยกเลิกได้ทั้งกลุ่ม
                    ledger_id_from = await cls._resolve_asset_ledger(conn, target_room_id, req.from_account_id)
                    ledger_id_to = await cls._resolve_asset_ledger(conn, target_room_id, req.to_account_id)
                    await cls._insert_journal_entry(
                        conn, target_room_id,
                        reference_type="transfer",
                        reference_id=str(group_id),
                        description=req.description or "Transfer",
                        recorded_by=req.user_name,
                        metadata={
                            "transfer_group_id": group_id,
                            "legacy_transaction_id": tx_from_id,
                            "legacy_transaction_ids": [tx_from_id, tx_to_id],
                            "from_account_id": req.from_account_id,
                            "to_account_id": req.to_account_id,
                            "amount": round(float(req.amount), 2),
                            **({"idempotency_key": idem_key} if idem_key else {}),
                        },
                        lines=[
                            {"ledger_id": ledger_id_to, "debit": req.amount, "credit": 0, "line_description": f"รับโอนเข้าบัญชี: {req.to_account_id}"},
                            {"ledger_id": ledger_id_from, "debit": 0, "credit": req.amount, "line_description": f"โอนออกจากบัญชี: {req.from_account_id}"},
                        ],
                    )

                    new_values = cls._extract_req_data(req)
                    exec_time = int((time.time() - start_time) * 1000)
                    await service_logger.log(
                        conn=conn, action="CREATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FINANCE_TRANSFER", entity_id=str(group_id), status="success",
                        new_values=new_values, endpoint_or_command="FinanceService.transfer_money", execution_time_ms=exec_time
                    )
                    return {
                        "status": "success",
                        "message": "โอนเงินสำเร็จ",
                        "transfer_group_id": int(group_id),
                        "tx_from_id": int(tx_from_id),
                        "tx_to_id": int(tx_to_id),
                        "reused": False,
                    }
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="CREATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FINANCE_TRANSFER", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.transfer_money", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def get_transactions(
        cls, pool: asyncpg.Pool, client_source: str, actor_identifier: str, limit: int = 50, offset: int = 0,
        start_date: Optional[date] = None, end_date: Optional[date] = None,
        account_id: Optional[int] = None, category_id: Optional[int] = None, transaction_type: Optional[str] = None,
        server_id: Optional[int] = None, room_id: Optional[int] = None, user_id: Optional[int] = None
    ) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                # 🛡️ สมาชิกห้องดูได้ (transparency) แต่ต้องเป็นสมาชิกห้องนี้เท่านั้น (กันข้ามห้อง)
                await require_member(conn, target_room_id, user_id)

                # [ROUTER] แบ่งอ่านตามยุคของช่วงที่ขอ (CUTOFF_DATE = 2026-09-01):
                #   - ทั้งช่วงก่อนเส้นตัด        → legacy (finance_transactions)
                #   - เริ่มที่/หลังเส้นตัด        → บัญชีคู่ (journal) 100%
                #   - "ทั้งหมด" (ไม่กรอง) / คร่อมเส้น → MERGE: legacy < 1 ก.ย. + journal >= 1 ก.ย.
                # (เหตุผล: หลังวันที่ตัด ข้อมูลมีใน journal เป็นหลัก — อ่าน legacy เฉพาะข้อมูลเก่า)
                if start_date is None and end_date is None:
                    return await cls._get_transactions_merged(
                        conn=conn, room_id=target_room_id,
                        limit=limit, offset=offset,
                        start_date=start_date, end_date=end_date,
                        account_id=account_id, category_id=category_id,
                        transaction_type=transaction_type,
                        client_source=client_source, actor_identifier=actor_identifier,
                        start_time=start_time,
                    )

                period_start = start_date or date.min
                if period_start >= CUTOFF_DATE:
                    # [ROUTER] ขอข้อมูลหลังวันที่ตัด → อ่านจาก journal_entries/journal_lines
                    return await cls._get_transactions_v2(
                        conn=conn, room_id=target_room_id,
                        limit=limit, offset=offset,
                        start_date=start_date, end_date=end_date,
                        account_id=account_id, category_id=category_id,
                        transaction_type=transaction_type,
                        client_source=client_source, actor_identifier=actor_identifier,
                        start_time=start_time,
                    )
                if end_date is not None and end_date < CUTOFF_DATE:
                    # [ROUTER] ทั้งช่วงก่อนวันที่ตัด → อ่านจากตารางเก่า
                    return await cls._get_transactions_legacy(
                        conn=conn, room_id=target_room_id,
                        limit=limit, offset=offset,
                        start_date=start_date, end_date=end_date,
                        account_id=account_id, category_id=category_id,
                        transaction_type=transaction_type,
                        client_source=client_source, actor_identifier=actor_identifier,
                        start_time=start_time,
                    )
                # [ROUTER] ช่วงคร่อมเส้นตัด / ระบุแค่ start_date (ปลายเปิด) → MERGE 2 ยุค
                return await cls._get_transactions_merged(
                    conn=conn, room_id=target_room_id,
                    limit=limit, offset=offset,
                    start_date=start_date, end_date=end_date,
                    account_id=account_id, category_id=category_id,
                    transaction_type=transaction_type,
                    client_source=client_source, actor_identifier=actor_identifier,
                    start_time=start_time,
                )
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=None, entity_type="FINANCE_TRANSACTION", status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.get_transactions", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e

    @classmethod
    async def _fetch_legacy_items(
        cls, conn: asyncpg.Connection, *, room_id: int,
        start_date: Optional[date] = None, end_date: Optional[date] = None,
        account_id: Optional[int] = None, category_id: Optional[int] = None, transaction_type: Optional[str] = None,
        max_date_cap: Optional[date] = None,
    ) -> List[dict]:
        """[ROUTER-LEGACY] ดึงแถว finance_transactions ของห้องแบบไม่จำกัดหน้า (LIMIT) —
        ใช้ร่วมกันโดย legacy worker (แล้ว slice เอง) และ merge (บังคับ cap ก่อนเส้นตัด).
        max_date_cap: ถ้าตั้ง → บังคับวันที่ไทยของ T.created_at <= cap
        (merge ใช้ cap = วันก่อน CUTOFF_DATE)

        [TIMEZONE] `T.created_at` เป็น TIMESTAMP (naive) ที่เก็บ **เวลา UTC** ไม่ใช่เวลาไทย
        จึงต้อง unwrap ฝั่ง parameter ด้วย `AT TIME ZONE 'UTC'` แล้วเทียบกับขอบเขตเวลาไทย
        (ห้ามใช้ `DATE(T.created_at)` — จะได้ปฏิทิน UTC ซึ่งไม่ตรงกับงบการเงิน; ดู helpers)
        """
        where_clause = "WHERE T.room_id = $1 AND T.deleted_at IS NULL"
        params = [room_id]
        param_idx = 2

        if start_date:
            where_clause += f" AND T.created_at >= (${param_idx}::timestamptz AT TIME ZONE 'UTC')"
            params.append(_thai_day_start(start_date)); param_idx += 1
        effective_end = end_date
        if max_date_cap is not None and (effective_end is None or max_date_cap < effective_end):
            effective_end = max_date_cap
        if effective_end is not None:
            where_clause += f" AND T.created_at <= (${param_idx}::timestamptz AT TIME ZONE 'UTC')"
            params.append(_thai_day_end(effective_end)); param_idx += 1
        if account_id:
            where_clause += f" AND T.account_id = ${param_idx}"
            params.append(account_id); param_idx += 1
        if category_id:
            where_clause += f" AND T.category_id = ${param_idx}"
            params.append(category_id); param_idx += 1
        if transaction_type:
            where_clause += f" AND T.transaction_type = ${param_idx}"
            params.append(transaction_type); param_idx += 1

        rows = await conn.fetch(f"""
            SELECT
                T.id, T.amount, T.description, T.transaction_type, T.created_at,
                T.slip_image_url, T.recorded_by, T.transfer_group_id,
                A.account_name, C.category_name,
                -- 📎 จำนวนไฟล์หลักฐาน (รูป + PDF) ที่ยังไม่ถูกลบ — badge ในประวัติ
                (SELECT COUNT(*) FROM finance_attachments FA
                  WHERE FA.owner_type = 'transaction'
                    AND FA.owner_id = T.id
                    AND FA.deleted_at IS NULL) AS attachment_file_count
            FROM finance_transactions T
            LEFT JOIN finance_accounts A ON T.account_id = A.id
            LEFT JOIN finance_categories C ON T.category_id = C.id
            {where_clause}
            ORDER BY T.created_at DESC, T.id DESC
        """, *params)
        # [TIMEZONE] เติม tzinfo=UTC ให้ created_at ก่อนส่งออก API (ดู helpers._as_utc)
        # ไม่งั้นฝั่ง legacy จะคืน naive (JS ตีเป็นเวลาเบราว์เซอร์ ⇒ เพี้ยน 7 ชม.)
        # ขณะที่ฝั่ง journal คืน aware → สัญญา API ไม่สม่ำเสมอ
        items = []
        for row in rows:
            d = dict(row)
            d["created_at"] = _as_utc(d.get("created_at"))
            items.append(d)
        return items

    @classmethod
    async def _get_transactions_legacy(
        cls, conn: asyncpg.Connection, *, room_id: int,
        limit: int = 50, offset: int = 0,
        start_date: Optional[date] = None, end_date: Optional[date] = None,
        account_id: Optional[int] = None, category_id: Optional[int] = None, transaction_type: Optional[str] = None,
        client_source: str = "", actor_identifier: str = "", start_time: Optional[float] = None,
    ) -> dict:
        """[ROUTER-LEGACY] ประวัติฝั่ง Single-Entry — ดึงทั้งชุดแล้ว slice ที่ฝั่ง Python
        (volume ห้องเรียนเล็ก; ทำให้ legacy/v2/merge ใช้ pagination แบบเดียวกัน)"""
        items = await cls._fetch_legacy_items(
            conn=conn, room_id=room_id,
            start_date=start_date, end_date=end_date,
            account_id=account_id, category_id=category_id,
            transaction_type=transaction_type,
        )
        result = {"total_count": len(items), "items": items[offset:offset + limit]}

        if start_time is not None:
            exec_time = int((time.time() - start_time) * 1000)
            await service_logger.log(
                conn=conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                room_id=room_id, user_id=None, entity_type="FINANCE_TRANSACTION", status="success",
                endpoint_or_command="FinanceService.get_transactions", execution_time_ms=exec_time
            )
        return result

    @classmethod
    async def _get_transactions_v2(
        cls, conn: asyncpg.Connection, *, room_id: int,
        limit: int = 50, offset: int = 0,
        start_date: Optional[date] = None, end_date: Optional[date] = None,
        account_id: Optional[int] = None, category_id: Optional[int] = None, transaction_type: Optional[str] = None,
        client_source: str = "", actor_identifier: str = "", start_time: Optional[float] = None,
    ) -> dict:
        """อ่านประวัติจากระบบบัญชีคู่ (journal_entries + journal_lines) แล้วจัดรูป
        ให้เหมือน legacy (TransactionResponse) เพื่อ frontend ไม่ต้องแก้เลย.

        หลักการจัดประเภท (ตามสเปค Phase 4):
        - income  : สินทรัพย์ เดบิต>0  + บัญชีรายได้ เครดิต>0  (รับเงินเข้า)
        - expense : สินทรัพย์ เครดิต>0 + บัญชีค่าใช้จ่าย เดบิต>0 (เงินออก)
        - transfer: สินทรัพย์ 2 บัญชี (ฝั่งหนึ่ง เดบิต>0 / อีกฝั่ง เครดิต>0)
        - opening_balance: แสดงเป็น income (เงินเข้า Asset) — ยอด = เดบิตฝั่ง Asset
        """
        where_cond, params = ["JE.room_id = $1 AND JE.deleted_at IS NULL"], [room_id]
        idx = 2
        # [TIMEZONE] JE.transaction_date เป็น timestamptz ⇒ ต้องเทียบด้วยขอบเขต tz-aware
        # เวลาไทย (ดู helpers._thai_day_start) ห้ามใช้ DATE() เพราะจะตัดตาม TimeZone ของ
        # session (= UTC) ⇒ ได้คนละปฏิทินกับงบการเงิน แล้วรายการเช้ามืดวันที่ 1 จะหายไป
        if start_date:
            where_cond.append(f"JE.transaction_date >= ${idx}"); params.append(_thai_day_start(start_date)); idx += 1
        if end_date:
            where_cond.append(f"JE.transaction_date <= ${idx}"); params.append(_thai_day_end(end_date)); idx += 1
        if account_id:
            # [DOUBLE-ENTRY] กรองด้วยบัญชีสินทรัพย์: journal ใดก็ตามที่ asset ledger นี้มีบทบาท (Dr หรือ Cr)
            where_cond.append(f"""
                EXISTS (
                    SELECT 1 FROM journal_lines JLx
                    JOIN accounting_ledgers ALx ON JLx.ledger_id = ALx.id
                    WHERE JLx.journal_entry_id = JE.id AND ALx.room_id = $1
                      AND ALx.legacy_account_id = ${idx} AND (JLx.debit > 0 OR JLx.credit > 0)
                )""")
            params.append(account_id); idx += 1
        if category_id:
            # [DOUBLE-ENTRY] กรองด้วยหมวดหมู่ (revenue/expense): journal ที่ ledger นั้นมีบทบาท
            where_cond.append(f"""
                EXISTS (
                    SELECT 1 FROM journal_lines JLx2
                    JOIN accounting_ledgers ALx2 ON JLx2.ledger_id = ALx2.id
                    WHERE JLx2.journal_entry_id = JE.id AND ALx2.room_id = $1
                      AND ALx2.legacy_category_id = ${idx} AND (JLx2.debit > 0 OR JLx2.credit > 0)
                )""")
            params.append(category_id); idx += 1

        # [DOUBLE-ENTRY] ยกทุกบรรทัดของ journal ที่ผ่าน filter ขึ้นมา (หลายบรรทัดต่อ 1 บิล)
        # แล้วจัดประเภทที่ฝั่ง Python (อ่านง่ายกว่า SQL หลายชั้น)
        data_sql = f"""
            SELECT
                JE.id AS journal_entry_id,
                JE.reference_type, JE.reference_id,
                JE.description AS entry_description,
                JE.transaction_date, JE.recorded_by,
                JE.slip_image_url, JE.metadata,
                L.id AS line_id, L.debit, L.credit, L.line_description,
                AL.id AS ledger_id, AL.account_code, AL.account_name, AL.account_type,
                AL.legacy_account_id, AL.legacy_category_id
            FROM journal_entries JE
            JOIN journal_lines L ON L.journal_entry_id = JE.id
            JOIN accounting_ledgers AL ON L.ledger_id = AL.id
            WHERE {' AND '.join(where_cond)}
              AND JE.status <> 'voided'
            ORDER BY JE.transaction_date DESC, JE.id DESC
        """
        rows = await conn.fetch(data_sql, *params)

        # [DOUBLE-ENTRY] กลุ่มบรรทัดตามหัวบิล
        entries: Dict[str, dict] = {}
        for r in rows:
            entry_id = str(r["journal_entry_id"])
            if entry_id not in entries:
                entries[entry_id] = {
                    "journal_entry_id": entry_id,
                    "reference_type": r["reference_type"],
                    "reference_id": r["reference_id"],
                    "description": r["entry_description"],
                    "transaction_date": r["transaction_date"],
                    "recorded_by": r["recorded_by"],
                    "slip_image_url": r["slip_image_url"],
                    "metadata": r["metadata"] or {},
                    "lines": [],
                }
            entries[entry_id]["lines"].append(r)

        # [DOUBLE-ENTRY] แปลงแต่ละบิล → TransactionResponse
        # 📌 หมายเหตุเรื่อง id: TransactionResponse.id เป็น int และ frontend ใช้เรียก
        # revert_transaction (ซึ่งค้นจาก finance_transactions.id) → สังเคราะห์จาก legacy
        # transaction id ใน metadata; ถ้าไม่มี (เช่น opening_balance) ใช้ค่าลบจาก UUID
        # เพื่อให้คอลัมน์มีค่าไม่ซ้ำกัน (เป็น id ที่ "ไม่ใช้ได้จริง" กับ revert)
        items: List[dict] = []
        for entry in entries.values():
            txn = cls._classify_journal_entry(entry, transaction_type)
            if txn is None:
                continue  # ถูกกรองด้วย transaction_type ด้านบนแล้ว
            items.append(txn)

        # 📎 เติมจำนวนไฟล์หลักฐาน **เฉพาะ id จริง (> 0)** — entry ที่ไม่มี legacy
        #    transaction (opening balance ฯลฯ) ใช้ id ติดลบสังเคราะห์ ⇒ ส่งเข้าคิวรีไม่ได้
        real_ids = [
            it["id"] for it in items
            if isinstance(it.get("id"), int) and it["id"] > 0
        ]
        count_map: Dict[int, int] = {}
        if real_ids:
            count_rows = await conn.fetch(
                """SELECT owner_id, COUNT(*) AS n
                   FROM finance_attachments
                   WHERE owner_type = 'transaction'
                     AND owner_id = ANY($1::int[])
                     AND deleted_at IS NULL
                   GROUP BY owner_id""",
                real_ids,
            )
            count_map = {int(r["owner_id"]): int(r["n"]) for r in count_rows}
        for it in items:
            it["attachment_file_count"] = count_map.get(it.get("id"), 0)

        # [DOUBLE-ENTRY] จำลอง pagination ฝั่ง application (ชุดข้อมูลนี้เล็ก —
        # ต่อบิลมีแค่ 2-3 บรรทัด) เพื่อคง API เดิม (limit/offset + total_count)
        total_count = len(items)
        paged = items[offset:offset + limit]

        if start_time is not None:
            exec_time = int((time.time() - start_time) * 1000)
            await service_logger.log(
                conn=conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                room_id=room_id, user_id=None, entity_type="FINANCE_TRANSACTION", status="success",
                endpoint_or_command="FinanceService.get_transactions", execution_time_ms=exec_time
            )
        return {"total_count": total_count, "items": paged}

    @classmethod
    async def _get_transactions_merged(
        cls, conn: asyncpg.Connection, *, room_id: int,
        limit: int = 50, offset: int = 0,
        start_date: Optional[date] = None, end_date: Optional[date] = None,
        account_id: Optional[int] = None, category_id: Optional[int] = None, transaction_type: Optional[str] = None,
        client_source: str = "", actor_identifier: str = "", start_time: Optional[float] = None,
    ) -> dict:
        """[ROUTER-MERGE] ประวัติที่ครอบ 2 ยุค (ขอ "ทั้งหมด" หรือช่วงคร่อมเส้นตัด):
        legacy < CUTOFF_DATE + journal >= CUTOFF_DATE นำมารวม เรียง created_at DESC.

        แบ่งที่เส้นกัน dual-write เบิ้ล: legacy ถูก cap ที่ DATE <= วันก่อน 1 ก.ย.,
        journal ถูก floor ที่ DATE >= 1 ก.ย. (dual-write ใช้ timestamp เดียวกันทั้ง 2 ตาราง
        → แต่ละรายการจะโผล่จากฝั่งเดียวเท่านั้น)
        """
        # [MERGE] ฝั่ง legacy: เฉพาะวันที่ < CUTOFF_DATE (DATE <= 2026-08-31)
        legacy_res = await cls._get_transactions_legacy(
            conn=conn, room_id=room_id,
            limit=1_000_000, offset=0,
            start_date=start_date, end_date=CUTOFF_DATE - timedelta(days=1),
            account_id=account_id, category_id=category_id,
            transaction_type=transaction_type,
            client_source=client_source, actor_identifier=actor_identifier,
            start_time=None,  # ไม่ log ที่ worker (log รวมที่ merged)
        )
        # [MERGE] ฝั่ง journal: วันที่ >= CUTOFF_DATE (floor start ที่ 1 ก.ย.)
        journal_start = start_date if (start_date is not None and start_date >= CUTOFF_DATE) else CUTOFF_DATE
        v2_res = await cls._get_transactions_v2(
            conn=conn, room_id=room_id,
            limit=1_000_000, offset=0,
            start_date=journal_start, end_date=end_date,
            account_id=account_id, category_id=category_id,
            transaction_type=transaction_type,
            client_source=client_source, actor_identifier=actor_identifier,
            start_time=None,
        )
        # [MERGE] รวม + เรียง DESC (Python stable → ลำดับภายในฝั่งเดียวกันคงเดิม),
        # normalize tz ก่อน sort (legacy naive ↔ journal aware)
        merged = sorted(
            legacy_res["items"] + v2_res["items"],
            key=lambda it: _naive_thai_dt(it["created_at"]),
            reverse=True,
        )
        paged = merged[offset:offset + limit]

        if start_time is not None:
            exec_time = int((time.time() - start_time) * 1000)
            await service_logger.log(
                conn=conn, action="VIEW", actor_identifier=actor_identifier, client_source=client_source,
                room_id=room_id, user_id=None, entity_type="FINANCE_TRANSACTION", status="success",
                endpoint_or_command="FinanceService.get_transactions", execution_time_ms=exec_time
            )
        return {"total_count": len(merged), "items": paged}

    @classmethod
    async def revert_transaction(cls, pool: asyncpg.Pool, transaction_id: int, user_id: int, client_source: str, actor_identifier: str, user_name: str = "—", server_id: Optional[int] = None, room_id: Optional[int] = None) -> dict:
        start_time = time.time()
        target_room_id = room_id
        try:
            async with pool.acquire() as conn:
                async with conn.transaction():
                    target_room_id = await cls.resolve_room_id(conn, server_id, room_id)
                    await require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")

                    # 🔒 ล็อกห้องก่อนแตะแถวใด ๆ (protocol เดียวกันทั้งระบบ — ดู `_lock_room_money`)
                    #    ⚠️ เส้นทางนี้คือ **ครึ่งหนึ่งของวงรอบรอ ABBA ทั้งสามวง**:
                    #      (1) ยึด `finance_accounts` ก่อน `student_payments` — กลับทางกับ `_confirm_single_payment`
                    #      (2) ยึด `finance_transactions` ก่อน `student_payments` — กลับทางกับ `_load_payment`
                    #          ที่ INSERT `finance_receipts` แล้วได้ KEY SHARE บนแถว FT
                    #      (3) ล็อกกลุ่มโอนโดยไม่มี ORDER BY ⇒ ลำดับแถว/บัญชีขึ้นกับ plan
                    #    ล็อกห้องเป็นอย่างแรกทำให้ทั้งสามวงหายไปพร้อมกัน
                    await _lock_room_money(conn, target_room_id)

                    t = await conn.fetchrow(
                        "SELECT * FROM finance_transactions WHERE id = $1 AND room_id = $2 AND deleted_at IS NULL FOR UPDATE",
                        transaction_id, target_room_id
                    )
                    if not t: raise TransactionNotFoundError("ไม่พบรายการธุรกรรมนี้")

                    # 🔒 Server-Side Period Lock — ห้ามยกเลิกรายการในงวดที่ปิดงบแล้ว
                    await _assert_period_open(conn, target_room_id, t["created_at"])

                    # 🛡️ ห้ามย้อนรายการลูกของเอกสาร v2 ตรง ๆ — ต้องยกเลิกที่เอกสารแม่ (void engine)
                    if t.get("payment_event_id") is not None:
                        raise ConflictError(
                            "รายการนี้เป็นส่วนหนึ่งของรายการรับเงิน — "
                            "กรุณายกเลิกผ่านรายการรับเงิน (void payment event) แทน"
                        )
                    if t.get("expense_voucher_id") is not None:
                        raise ConflictError(
                            "รายการนี้เป็นส่วนหนึ่งของใบสำคัญจ่าย — "
                            "กรุณายกเลิกผ่านใบสำคัญจ่ายแทน"
                        )
                    if t.get("income_batch_id") is not None:
                        raise ConflictError(
                            "รายการนี้เป็นส่วนหนึ่งของใบรับเงิน — "
                            "กรุณายกเลิกผ่านใบรับเงินแทน"
                        )

                    # 🚫 คืนเงินค่าปรับ (PV-) เป็นธุรกรรมที่ผูกกับ `fine_refunds` —
                    #    การย้อนมันตรง ๆ จะทำให้ `fines.refunded_amount` ไม่ตรงกับเงินที่จ่ายจริง
                    #    และไม่มีทางแก้ย้อนหลังได้ ⇒ บังคับให้ใช้หน้าค่าปรับเท่านั้น
                    if t['transaction_type'] == 'refund':
                        raise ValueError(
                            "รายการคืนเงินค่าปรับห้ามยกเลิกจากหน้ารายการธุรกรรม — "
                            "ให้ใช้คืนเงินผ่านหน้าค่าปรับแทน"
                        )

                    # [FIX B] Freeze Legacy: รายการที่สร้างก่อนวันที่ขึ้นระบบบัญชีคู่ (CUTOFF_DATE)
                    # ไม่มี journal ให้ void ได้ → ห้ามยกเลิกเด็ดขาด (ให้บันทึกรายจ่ายปรับปรุงยอดแทน)
                    # กันการ "ย้อน legacy ฝั่งเดียว" จนยอด 2 ระบบเบี้ยวซ้ำอีก (guard ก่อนแตะ balance)
                    cutoff_dt = datetime.combine(CUTOFF_DATE, dtime.min)
                    freeze_msg = ("ไม่สามารถยกเลิกรายการก่อนขึ้นระบบบัญชีคู่ได้ "
                                  "ให้ใช้วิธีบันทึกรายจ่ายปรับปรุงยอดแทน")
                    if t['transfer_group_id']:
                        earliest = await conn.fetchval(
                            """SELECT MIN(created_at) FROM finance_transactions
                               WHERE transfer_group_id = $1 AND room_id = $2 AND deleted_at IS NULL""",
                            t['transfer_group_id'], target_room_id,
                        )
                        if earliest is not None and _naive_thai_dt(earliest) < cutoff_dt:
                            raise ValueError(freeze_msg)
                    elif _naive_thai_dt(t['created_at']) < cutoff_dt:
                        raise ValueError(freeze_msg)

                    old_values = dict(t)

                    # ─────────────────────────────── 💰 [F4] guard: รายการนี้เป็น "เงินรับล่วงหน้า" ไหม
                    # เติมเครดิต = รับเงินเข้ามาพัก ⇒ การยกเลิกคือ "คืนเงินให้ผู้ปกครอง"
                    # ซึ่งทำได้ **ก็ต่อเมื่อเงินก้อนนั้นยังไม่ถูกใช้ไปปิดบิล**
                    #
                    # 🔴 ถ้าปล่อยให้ยกเลิกทั้งที่เครดิตถูกหักใช้ไปแล้ว:
                    #    เงินในกระเป๋าถูกหักคืนเต็มจำนวน แต่รายได้ที่เกิดจากการหักบิล
                    #    **ยังอยู่ใน P&L** ⇒ งบดุลพัง (สินทรัพย์หาย แต่กำไรยังอยู่)
                    #    และไม่มีอะไรฟ้อง เพราะยอด Dr=Cr ของแต่ละใบยังครบ
                    #
                    # 🎯 เกณฑ์ที่ใช้: **ต้องไม่มีแถวเครดิตใด ๆ ของนักเรียนคนนี้ที่ id มากกว่าแถวเติมนี้**
                    #    (เข้มกว่านั้นคือ "ยอดคงเหลือ ≥ ยอดเติม" แต่สองเกณฑ์ให้คำตอบเดียวกันในทุก
                    #     กรณีที่เกิดจริง และเกณฑ์นี้ **พิสูจน์ได้ทันทีว่า chain ของ `balance_after`
                    #     ยังต่อกันถูก** หลังเติมแถว reverse กลับไป — ซึ่งเป็นสิ่งที่เราต้องการจริง ๆ)
                    #
                    # 💡 รายการที่ไม่ใช่การเติมเครดิตจะไม่พบแถวใน `student_credits` เลย
                    #    ⇒ guard นี้เป็น no-op กับทุกเส้นทางเดิม (รับเงิน / รายจ่าย / โอน)
                    credit_row = await conn.fetchrow(
                        """SELECT id, student_id, amount, balance_after
                           FROM student_credits
                           WHERE room_id = $1 AND finance_transaction_id = $2
                             AND entry_type = $3 AND deleted_at IS NULL
                           ORDER BY id LIMIT 1""",
                        target_room_id, transaction_id, CREDIT_ENTRY_TOPUP,
                    )
                    credit_reversal = None
                    if credit_row:
                        # 🔁 ยกเลิกซ้ำไม่ได้ — แถว reverse ที่ผูก transaction เดียวกันคือร่องรอย
                        #    (ไม่ใช้การลบแถว topup ทิ้ง เพราะต้องการให้ประวัติยังตรวจสอบได้)
                        already = await conn.fetchval(
                            """SELECT id FROM student_credits
                               WHERE room_id = $1 AND finance_transaction_id = $2
                                 AND entry_type = $3 AND deleted_at IS NULL
                               ORDER BY id LIMIT 1""",
                            target_room_id, transaction_id, CREDIT_ENTRY_REVERSE,
                        )
                        if already is not None:
                            raise ValueError("รายการเติมเงินล่วงหน้านี้ถูกยกเลิกไปแล้ว")
                        later_id = await conn.fetchval(
                            """SELECT id FROM student_credits
                               WHERE room_id = $1 AND student_id = $2 AND id > $3
                                 AND deleted_at IS NULL
                               ORDER BY id LIMIT 1""",
                            target_room_id, credit_row["student_id"], credit_row["id"],
                        )
                        if later_id is not None:
                            raise ValueError(
                                "ยกเลิกไม่ได้: เครดิตของนักเรียนคนนี้ถูกหักใช้ไปแล้ว (หรือถูกเติมเพิ่ม) "
                                "หลังรายการนี้ — กรุณายกเลิก 'การหักปิดบิล' ที่เกี่ยวข้องก่อน "
                                "แล้วจึงยกเลิกรายการรับเงินนี้"
                            )
                        credit_reversal = credit_row

                    # 🧾 เก็บ id ของ "ทุกแถวที่กำลังจะถูกยกเลิก" ไว้ void ใบเสร็จทีหลัง
                    #    (โอนเงิน 1 ครั้ง = หลายแถวในกลุ่ม ⇒ ต้องเก็บทั้งกลุ่ม ไม่ใช่แค่แถวที่รับมา)
                    voided_tx_ids = [transaction_id]

                    if t['transfer_group_id']:
                        group_trans = await conn.fetch("SELECT * FROM finance_transactions WHERE transfer_group_id = $1 AND room_id = $2 AND deleted_at IS NULL FOR UPDATE", t['transfer_group_id'], target_room_id)
                        for gt in group_trans:
                            if gt['transaction_type'] == 'expense': 
                                await conn.execute("UPDATE finance_accounts SET balance = balance + $1 WHERE id = $2", gt['amount'], gt['account_id'])
                            elif gt['transaction_type'] == 'income':
                                curr_bal = await conn.fetchval("SELECT balance FROM finance_accounts WHERE id = $1 FOR UPDATE", gt['account_id'])
                                if float(curr_bal) < float(gt['amount']): raise ValueError("เงินในบัญชีรับโอนไม่พอหักคืน")
                                await conn.execute("UPDATE finance_accounts SET balance = balance - $1 WHERE id = $2", gt['amount'], gt['account_id'])
                        await conn.execute("UPDATE finance_transactions SET deleted_at = NOW() WHERE transfer_group_id = $1 AND room_id = $2", t['transfer_group_id'], target_room_id)
                        # [DUAL-WRITE] ยกเลิก journal ของรายการโอนเงิน (หาด้วย metadata.transfer_group_id)
                        # 💡 ถ้ายังไม่มี journal (ข้อมูลเก่าที่ไม่ได้ผ่าน dual-write) → no-op ไม่พัง
                        await conn.execute(
                            """UPDATE journal_entries
                               SET status = 'voided', deleted_at = NOW(), updated_at = CURRENT_TIMESTAMP
                               WHERE room_id = $1 AND status <> 'voided' AND deleted_at IS NULL
                                 AND metadata->>'transfer_group_id' = $2""",
                            target_room_id, str(t['transfer_group_id']),
                        )
                        action_detail = "ยกเลิกรายการโอนเงิน"
                        voided_tx_ids = [gt['id'] for gt in group_trans]
                    else:
                        if t['transaction_type'] == 'income':
                            curr_bal = await conn.fetchval("SELECT balance FROM finance_accounts WHERE id = $1 FOR UPDATE", t['account_id'])
                            if float(curr_bal) < float(t['amount']): raise ValueError("เงินในบัญชีไม่พอหักคืน")
                            await conn.execute("UPDATE finance_accounts SET balance = balance - $1 WHERE id = $2", t['amount'], t['account_id'])
                            
                            if t['student_payment_id']:
                                sp_id = t['student_payment_id']
                                # ⚖️ ค่าปรับที่ถูกยกเว้น/ยกเลิก/คืนเงินแล้ว หรือมีคำขอรออนุมัติ
                                #    ห้ามย้อนการชำระ — ยอดที่คำนวณตอนอนุมัติจะเป็นโมฆะ
                                await cls._assert_fine_cashflow_reversible(conn, [sp_id])
                                await cls._assert_no_pending_fine_requests(conn, [sp_id])
                                # ✂️ [P6.2] ต้องอ่าน `written_off_amount` ด้วย — บิลที่ถูกตัดจำหน่ายไปแล้ว
                                #    ส่วนหนึ่งไม่ควรกลับเป็น `pending` ทั้งก้อนหลังยกเลิกการชำระ
                                sp_info = await conn.fetchrow("SELECT paid_amount, written_off_amount, FC.amount as total_amount FROM student_payments SP JOIN fee_collections FC ON SP.collection_id = FC.id WHERE SP.id = $1 FOR UPDATE", sp_id)
                                new_paid = float(sp_info['paid_amount']) - float(t['amount'])
                                written = float(sp_info['written_off_amount'] or 0)
                                total = float(sp_info['total_amount'])
                                # ยอดค้างหลังหักทั้งเงินที่จ่ายและยอดที่ตัดจำหน่าย (เศษ ≤ 0.005 = ปิดบิล)
                                remaining = round(total - new_paid - written, 2)
                                new_status = (
                                    'paid' if new_paid >= total
                                    else ('waived' if remaining <= 0.005 else 'pending')
                                )
                                # 💡 ถ้ายกเลิกจน paid_amount กลับเป็น 0 ให้ล้าง field การชำระทั้งหมด
                                # (กันสถานะ "จ่ายครบ" ค้างทั้งที่ยอดโดนหักคืนแล้ว)
                                if new_paid <= 0:
                                    zero_status = (
                                        'waived' if round(total - written, 2) <= 0.005
                                        else 'pending'
                                    )
                                    await conn.execute(
                                        """UPDATE student_payments
                                           SET paid_amount = 0, status = $2, paid_to_account_id = NULL,
                                               slip_image_url = NULL, recorded_by = NULL, paid_at = NULL, transaction_id = NULL
                                           WHERE id = $1""", sp_id, zero_status
                                    )
                                else:
                                    await conn.execute("UPDATE student_payments SET paid_amount = $1, status = $2 WHERE id = $3", new_paid, new_status, sp_id)
                                # ⚖️ สถานะค่าปรับถอยกลับตามยอดจริง (no-op กับบิลโปรเจกต์)
                                await cls._sync_fine_status(conn, [sp_id])

                        elif t['transaction_type'] == 'expense': 
                            await conn.execute("UPDATE finance_accounts SET balance = balance + $1 WHERE id = $2", t['amount'], t['account_id'])
                        
                        await conn.execute("UPDATE finance_transactions SET deleted_at = NOW() WHERE id = $1", transaction_id)
                        # [DUAL-WRITE] ยกเลิก journal ของรายการปกติ (หาด้วย metadata.legacy_transaction_id)
                        # 💡 ถ้ายังไม่มี journal (ข้อมูลเก่า/จาก test ที่ insert ตรง) → no-op ไม่พัง
                        await conn.execute(
                            """UPDATE journal_entries
                               SET status = 'voided', deleted_at = NOW(), updated_at = CURRENT_TIMESTAMP
                               WHERE room_id = $1 AND status <> 'voided' AND deleted_at IS NULL
                                 AND metadata->>'legacy_transaction_id' = $2""",
                            target_room_id, str(transaction_id),
                        )
                        action_detail = f"ยกเลิกรายการ {t['transaction_type']}"

                    # ─────────────────────────────────────────── 🧾 ยกเลิกใบเสร็จที่เกี่ยวข้อง
                    # 🚨 ใบเสร็จที่ผูกกับรายการนี้ **ต้องไม่ค้างสถานะ active** เด็ดขาด
                    #    ถ้าปล่อยไว้ ฐานข้อมูลบอก "บิลนี้ยังไม่ถูกจ่าย" แต่กระดาษที่ผู้ปกครอง
                    #    ถืออยู่ยังอ้างว่ารับเงินแล้ว ⇒ สองหลักฐานขัดกันเองในระบบบัญชี
                    #    และตรวจสอบย้อนหลังไม่ได้ว่าอันไหนถูก
                    #
                    # ⚠️ ตั้ง `deleted_at` **คู่กับ** `status = 'voided'` โดยเจตนา:
                    #    ทุกจุดอ่านที่มีอยู่เดิม (get_receipt / get_receipts / _find_existing /
                    #    idx_finance_receipts_tx_active) กรอง `deleted_at IS NULL` อยู่แล้ว
                    #    ⇒ ใบที่ void แล้วหลุดออกจากทุกเส้นทางโดยอัตโนมัติ **โดยไม่ต้องแก้
                    #      predicate ของ index** ซึ่งแก้บน DB ที่ deploy แล้วไม่ได้จริง
                    #      (`CREATE UNIQUE INDEX IF NOT EXISTS` ที่ predicate เปลี่ยน = no-op เงียบ)
                    #    ส่วน `status` เก็บไว้เพื่อ "บอกความตั้งใจ" และเป็นด่านของมุมมองตรวจสอบ
                    # ⚠️ `doc_type = ANY($5::text[])` **ไม่ใช่** `doc_type = $5` เดี่ยว ๆ:
                    #    ต้องยกเลิก **ทั้งใบเสร็จและใบรับเงินล่วงหน้า** ที่ผูกกับรายการนี้
                    #    (เติมเครดิต ⇒ ออกใบ DEP ⇒ ถ้ายกเลิกรายการแล้วไม่ void ใบ DEP
                    #     เอกสารจะค้าง `active` ตลอดกาล ทั้งที่เงินถูกคืนไปแล้ว —
                    #     คือ "เอกสารขัดกับฐานข้อมูล" ตรงตามเหตุผลที่คอมเมนต์ด้านบนอธิบาย)
                    voided_receipts = await conn.fetch(
                        """UPDATE finance_receipts
                           SET status = $7, voided_at = CURRENT_TIMESTAMP,
                               voided_by = $3, void_reason = $4, deleted_at = NOW()
                           WHERE room_id = $1 AND legacy_transaction_id = ANY($2::int[])
                             AND doc_type = ANY($5::text[])
                             AND status = $6 AND deleted_at IS NULL
                           RETURNING receipt_no, doc_type""",
                        target_room_id, voided_tx_ids, user_id,
                        f"ยกเลิกรายการธุรกรรม #{transaction_id}",
                        # 🔴 [F6] ต้องมี `income`/`payment_voucher` ด้วย: รายรับ-รายจ่ายที่
                        #    บันทึกเองก็ออกเอกสารผูกกับ `legacy_transaction_id` เดียวกันนี้
                        #    ⇒ ถ้าไม่ยกเลิกใบด้วย เอกสารจะค้าง `active` ตลอดกาลทั้งที่เงิน
                        #       ถูกคืนไปแล้ว = "เอกสารขัดกับฐานข้อมูล" ตรง ๆ
                        #    (ข้ามข้อนี้ = ใบสำคัญจ่ายของรายการที่ถูกรับคืนยังโหลดได้และ
                        #     ดูเหมือนใช้ได้ — บั๊กที่ไม่มีอะไรฟ้องนอกจากเทสต์นี้)
                        [DOC_TYPE_RECEIPT, DOC_TYPE_DEPOSIT,
                         DOC_TYPE_INCOME, DOC_TYPE_PAYMENT_VOUCHER],
                        DOC_STATUS_ACTIVE, DOC_STATUS_VOIDED,
                    )
                    voided_nos = [r["receipt_no"] for r in voided_receipts]

                    # ───────────────────────── 💰 [F4] คืนเครดิตในบัญชีแยกประเภทรายคน
                    # 🔴 **ไม่ลบแถว topup ทิ้ง** แต่ **เติมแถว `reverse`** ต่อท้าย ⇒
                    #    (ก) ประวัติยังตรวจสอบได้ว่าเคยเติมเท่าไรแล้วถูกยกเลิก
                    #    (ข) แถว reverse เป็น "แถวล่าสุด" ⇒ ยอดคงเหลือที่อ่านจาก
                    #        `balance_after` กลับไปเป็นยอดก่อนเติมโดยอัตโนมัติ
                    #        โดยไม่ต้องไล่แก้อดีต (ตารางนี้เป็น append-only โดยเจตนา)
                    # 💡 `finance_transaction_id` ของแถว reverse ชี้ไปที่ **เหตุการณ์รับเงินเดิม**
                    #    ไม่ใช่แถวใหม่ — เพราะไม่มีแถวใหม่ (การยกเลิกไม่สร้าง transaction)
                    #    และค่านี้เองที่ทำให้ "ยกเลิกซ้ำ" ถูกจับได้ใน guard ด้านบน
                    if credit_reversal is not None:
                        current_balance = await conn.fetchval(
                            """SELECT balance_after FROM student_credits
                               WHERE room_id = $1 AND student_id = $2 AND deleted_at IS NULL
                               ORDER BY id DESC LIMIT 1""",
                            target_room_id, credit_reversal["student_id"],
                        )
                        restored = round(float(current_balance) - float(credit_reversal["amount"]), 2)
                        if restored < 0:
                            # ควรเป็นไปไม่ได้หลัง guard ข้างบน — ถ้าเกิด แปลว่ามีคนแก้ DB ตรง
                            # ⇒ หยุดดีกว่าเขียนยอดติดลบลงไปแล้วปล่อยให้เพี้ยนกว่านี้
                            raise ValueError(
                                "ยอดเครดิตคงเหลือน้อยกว่ายอดที่จะคืน — ข้อมูลไม่สอดคล้อง "
                                "กรุณาตรวจสอบก่อนยกเลิกรายการ"
                            )
                        await conn.execute(
                            """INSERT INTO student_credits
                                   (room_id, student_id, entry_type, amount, balance_after,
                                    finance_transaction_id, note, recorded_by)
                               VALUES ($1, $2, $3, $4, $5, $6, $7, $8)""",
                            target_room_id, credit_reversal["student_id"], CREDIT_ENTRY_REVERSE,
                            float(credit_reversal["amount"]), restored, transaction_id,
                            f"ยกเลิกรายการรับเงินล่วงหน้า #{transaction_id}", actor_identifier,
                        )

                    exec_time = int((time.time() - start_time) * 1000)
                    await service_logger.log(
                        conn=conn, action="UPDATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FINANCE_TRANSACTION", entity_id=str(transaction_id), status="success",
                        old_values=old_values,
                        new_values={"action": action_detail, "voided_receipts": voided_nos},
                        endpoint_or_command="FinanceService.revert_transaction", execution_time_ms=exec_time
                    )
                    if voided_nos:
                        # 🏷️ เรียกเอกสารด้วย **ชื่อจริงของมัน** — ของเดิมฮาร์ดโค้ดคำว่า
                        #    "ใบเสร็จ" ซึ่งจริงตอนที่ทะเบียนมีแต่ใบเสร็จ/ใบ DEP เท่านั้น
                        #    [F6] มีใบสำคัญจ่ายกับใบรับเงินแล้ว ⇒ ประโยคเดิมจะกลายเป็น
                        #    "ยกเลิกใบเสร็จ 1 ใบ: PV-2569-0001" = เรียก **ใบสั่งจ่าย** ว่า
                        #    ใบเสร็จ · ผู้ใช้ที่ตรวจสอบย้อนหลังจะเข้าใจผิดว่าเงินเข้า
                        #    ทั้งที่ความจริงคือเงินออก — ผิดแบบไม่มี error ให้เห็น
                        voided_labels = sorted({
                            DOC_TYPE_LABELS.get(t, t) for t in
                            (r["doc_type"] for r in voided_receipts)
                        })
                        action_detail += (
                            f" (ยกเลิก{'/'.join(voided_labels)} "
                            f"{len(voided_nos)} ใบ: {', '.join(voided_nos)})"
                        )
                    return {"status": "success", "message": action_detail,
                            "voided_receipts": voided_nos}
        except Exception as e:
            exec_time = int((time.time() - start_time) * 1000)
            try:
                async with pool.acquire() as log_conn:
                    await service_logger.log(
                        conn=log_conn, action="UPDATE", actor_identifier=actor_identifier, client_source=client_source,
                        room_id=target_room_id, user_id=user_id, entity_type="FINANCE_TRANSACTION", entity_id=str(transaction_id), status="failed", error_detail=str(e),
                        endpoint_or_command="FinanceService.revert_transaction", execution_time_ms=exec_time
                    )
            except Exception:
                pass
            raise e
