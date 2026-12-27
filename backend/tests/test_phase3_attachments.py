"""📎 Phase 3 Acceptance Tests — รูปหลักฐานตั้งแต่เลือกจนถึงเปิดย้อนหลัง

ครอบคลุมเกณฑ์จบ Phase 3 ใน SyncRoom-Phases.md:
1. Migration 0016 (`custody_handover` owner_type) + อัป/ดู/ลบ/เสิร์ฟ + กัน voided handover
2. กันอัปโหลดใส่ `payment_event` ที่ถูก void แล้ว (แต่ยังดูรูปเดิมได้)
3. เพดานใหม่: 12 MB / รูป และอัปโหลดได้สูงสุด 6 ไฟล์ต่อคำขอ (7 ไฟล์ต้อง 400)
4. Payment history: `attachment_count`, `has_attachments=true/false`, ค้นด้วย `receipt_no`,
   และ `include_related=true` รวมรูปที่แนบภายหลังบนใบเสร็จ (`owner_type='receipt'`)
5. สิทธิ์เสิร์ฟไฟล์: สมาชิกในห้องดูได้ (ความโปร่งใส) · คนต่างห้อง/คนนอก 403/404 ·
   สมาชิกที่ถูกตั้ง `inactive` (ถอนสิทธิ์) ถูกบล็อก 403 ทันทีทั้ง thumb, full และ download
6. Privacy บน Discord: `/finance/system/receipts/pdf` ไม่ต่อท้ายสลิปส่วนตัว (ต่างจาก web route)
7. ไฟล์รูปเสียถูกปฏิเสธ 400
"""
import io
import random
import uuid
from unittest.mock import AsyncMock, patch

import pytest
from PIL import Image
from pypdf import PdfReader, PdfWriter

from core.config import settings
from core.migrations import apply_migrations
from services.finance_service import FinanceService


def _png_bytes(width=400, height=300, color=(40, 110, 210)) -> bytes:
    im = Image.new("RGB", (width, height), color)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def _pdf_bytes(pages=1) -> bytes:
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=595, height=842)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def _page_count(pdf: bytes) -> int:
    return len(PdfReader(io.BytesIO(pdf)).pages)


async def _seed_room_basics(pool, room_id: int):
    cash_id = await pool.fetchval(
        """INSERT INTO finance_accounts
               (room_id, account_name, balance, account_kind, is_primary, is_custody)
           VALUES ($1, 'เงินสดห้อง', 5000, 'cash', TRUE, FALSE)
           RETURNING id""",
        room_id,
    )
    person_id = await pool.fetchval(
        """INSERT INTO finance_people (room_id, person_type, display_name, roles)
           VALUES ($1, 'teacher', 'ครูสมศรี', ARRAY['receive'])
           RETURNING id""",
        room_id,
    )
    custody_id = await pool.fetchval(
        """INSERT INTO finance_accounts
               (room_id, account_name, balance, account_kind, is_primary, is_custody, owner_person_id)
           VALUES ($1, 'เงินสดรอส่งมอบ (ครูสมศรี)', 1000, 'cash', FALSE, TRUE, $2)
           RETURNING id""",
        room_id, person_id,
    )
    col_id = await pool.fetchval(
        """INSERT INTO fee_collections (room_id, title, amount, status)
           VALUES ($1, 'ค่าห้องเดือน พ.ย.', 200, 'active')
           RETURNING id""",
        room_id,
    )
    return cash_id, custody_id, person_id, col_id


async def _add_student_with_bill(pool, room_id: int, col_id: int, no: int, first: str):
    discord_id = random.randint(10_000_000_000, 99_999_999_999)
    uid = await pool.fetchval(
        """INSERT INTO users (username, discord_id, first_name, last_name)
           VALUES ($1, $2, $3, 'ทดสอบ')
           RETURNING id""",
        f"u_{room_id}_{no}_{uuid.uuid4().hex[:6]}",
        discord_id,
        first,
    )
    sid = await pool.fetchval(
        """INSERT INTO students (room_id, user_id, student_no, status)
           VALUES ($1, $2, $3, 'active')
           RETURNING id""",
        room_id, uid, no,
    )
    pid = await pool.fetchval(
        """INSERT INTO student_payments (collection_id, student_id, status, paid_amount)
           VALUES ($1, $2, 'pending', 0)
           RETURNING id""",
        col_id, sid,
    )
    return uid, sid, pid


def _att_url(room_id: int, owner_type: str, owner_id: int, extra: str = "") -> str:
    return f"/api/classroom/{room_id}/finance/attachments/{owner_type}/{owner_id}?target_type=room{extra}"


@pytest.mark.asyncio
async def test_migration_0016_and_custody_handover_attachments(
    client, db_pool, finance_manager_headers
):
    ctx = finance_manager_headers

    stored = await db_pool.fetchval(
        "SELECT checksum FROM schema_migrations WHERE version = '0016_finance_attachments_custody_owner'"
    )
    assert stored
    assert await apply_migrations(db_pool) == 0

    cash_id, custody_id, person_id, _col_id = await _seed_room_basics(db_pool, ctx.room_id)
    handover_res = client.post(
        f"/api/classroom/{ctx.room_id}/finance/custody/handover?target_type=room",
        headers=ctx,
        json={
            "idempotency_key": f"handover-{uuid.uuid4().hex[:12]}",
            "from_account_id": custody_id,
            "to_account_id": cash_id,
            "amount": 300,
            "handed_over_by_person_id": person_id,
            "note": "ส่งมอบค่าห้อง",
        },
    )
    assert handover_res.status_code in (200, 201), handover_res.text
    handover_id = handover_res.json()["id"]

    # อัปโหลดหลักฐานเข้า custody_handover ได้
    up = client.post(
        _att_url(ctx.room_id, "custody_handover", handover_id),
        headers=ctx,
        files=[("files", ("handover.png", _png_bytes(), "image/png"))],
    )
    assert up.status_code == 200, up.text
    body = up.json()
    assert body["limits"]["image_size_limit_mb"] == 12
    assert body["limits"]["max_per_request"] == 6
    item = body["items"][0]
    assert item["owner_type"] == "custody_handover"
    assert item["kind"] == "withdrawal_evidence"
    assert client.get(item["url"]).status_code == 200
    assert client.get(item["thumb_url"]).status_code == 200

    # ยกเลิก handover → ห้ามอัปโหลดเพิ่ม (404) แต่รูปเดิมยังเปิดดูได้
    void_res = client.post(
        f"/api/classroom/{ctx.room_id}/finance/custody/handovers/{handover_id}/void?target_type=room",
        headers=ctx,
        json={"reason": "ทดสอบยกเลิกส่งมอบ"},
    )
    assert void_res.status_code == 200, void_res.text

    up_after_void = client.post(
        _att_url(ctx.room_id, "custody_handover", handover_id),
        headers=ctx,
        files=[("files", ("late.png", _png_bytes(), "image/png"))],
    )
    assert up_after_void.status_code == 404

    listed_after_void = client.get(
        _att_url(ctx.room_id, "custody_handover", handover_id), headers=ctx
    )
    assert listed_after_void.status_code == 200
    assert len(listed_after_void.json()["items"]) == 1


@pytest.mark.asyncio
async def test_voided_payment_event_blocks_new_upload_and_6_file_limit(
    client, db_pool, finance_manager_headers
):
    ctx = finance_manager_headers
    cash_id, _custody_id, _person_id, col_id = await _seed_room_basics(db_pool, ctx.room_id)
    _uid, sid, _pid = await _add_student_with_bill(db_pool, ctx.room_id, col_id, 21, "ต้นกล้า")

    ev = client.post(
        f"/api/classroom/{ctx.room_id}/finance/payment-events?target_type=room",
        headers=ctx,
        json={
            "idempotency_key": f"ev-{uuid.uuid4().hex[:12]}",
            "student_id": sid,
            "wallet_account_id": cash_id,
            "amount_received": "200.00",
            "use_credit": False,
            "receiver_name": "เหรัญญิก",
        },
    )
    assert ev.status_code in (200, 201), ev.text
    event_id = ev.json()["event_id"]

    # 6 รูปในคำขอเดียวผ่าน (ตามสเปก SyncRoom v2)
    six_files = [("files", (f"s{i}.png", _png_bytes(), "image/png")) for i in range(6)]
    res6 = client.post(
        _att_url(ctx.room_id, "payment_event", event_id),
        headers=ctx,
        files=six_files,
    )
    assert res6.status_code == 200, res6.text
    assert len(res6.json()["items"]) == 6

    # 7 รูปในคำขอเดียวถูกปฏิเสธ 400
    seven_files = [("files", (f"x{i}.png", _png_bytes(), "image/png")) for i in range(7)]
    res7 = client.post(
        _att_url(ctx.room_id, "payment_event", event_id),
        headers=ctx,
        files=seven_files,
    )
    assert res7.status_code == 400

    # รูปเสียถูกปฏิเสธ 400
    bad = client.post(
        _att_url(ctx.room_id, "payment_event", event_id),
        headers=ctx,
        files=[("files", ("corrupt.jpg", b"not-a-valid-image-payload", "image/jpeg"))],
    )
    assert bad.status_code == 400

    # void payment event → ห้ามอัปเพิ่ม แต่ดูรูปเดิมทั้ง 6 ได้อยู่
    void_ev = client.post(
        f"/api/classroom/{ctx.room_id}/finance/payment-events/{event_id}/void?target_type=room",
        headers=ctx,
        json={"reason": "บันทึกผิดคน"},
    )
    assert void_ev.status_code == 200, void_ev.text

    blocked = client.post(
        _att_url(ctx.room_id, "payment_event", event_id),
        headers=ctx,
        files=[("files", ("after_void.png", _png_bytes(), "image/png"))],
    )
    assert blocked.status_code == 404

    listed = client.get(_att_url(ctx.room_id, "payment_event", event_id), headers=ctx)
    assert listed.status_code == 200
    assert len(listed.json()["items"]) == 6


@pytest.mark.asyncio
async def test_payment_history_has_attachments_counts_search_and_include_related(
    client, db_pool, finance_manager_headers
):
    ctx = finance_manager_headers
    cash_id, custody_id, person_id, col_id = await _seed_room_basics(db_pool, ctx.room_id)
    _, sid1, _ = await _add_student_with_bill(db_pool, ctx.room_id, col_id, 31, "เมษา")
    _, sid2, _ = await _add_student_with_bill(db_pool, ctx.room_id, col_id, 32, "กันยา")
    _, sid3, _ = await _add_student_with_bill(db_pool, ctx.room_id, col_id, 33, "ธันวา")

    # Event 1: แนบ 2 รูปตรงที่ payment_event
    e1 = client.post(
        f"/api/classroom/{ctx.room_id}/finance/payment-events?target_type=room",
        headers=ctx,
        json={
            "idempotency_key": f"e1-{uuid.uuid4().hex[:10]}",
            "student_id": sid1,
            "wallet_account_id": cash_id,
            "amount_received": "200.00",
            "use_credit": False,
            "receiver_name": "เหรัญญิก",
        },
    ).json()
    assert client.post(
        _att_url(ctx.room_id, "payment_event", e1["event_id"]),
        headers=ctx,
        files=[
            ("files", ("a.png", _png_bytes(), "image/png")),
            ("files", ("b.png", _png_bytes(), "image/png")),
        ],
    ).status_code == 200

    # Event 2: ไม่มีรูปเลย
    e2 = client.post(
        f"/api/classroom/{ctx.room_id}/finance/payment-events?target_type=room",
        headers=ctx,
        json={
            "idempotency_key": f"e2-{uuid.uuid4().hex[:10]}",
            "student_id": sid2,
            "wallet_account_id": cash_id,
            "amount_received": "200.00",
            "use_credit": False,
            "receiver_name": "เหรัญญิก",
        },
    ).json()

    # Event 3: แนบ 1 รูปภายหลังเข้าที่ receipt (เหมือนหน้า DocumentDetail)
    e3 = client.post(
        f"/api/classroom/{ctx.room_id}/finance/payment-events?target_type=room",
        headers=ctx,
        json={
            "idempotency_key": f"e3-{uuid.uuid4().hex[:10]}",
            "student_id": sid3,
            "wallet_account_id": cash_id,
            "amount_received": "200.00",
            "use_credit": False,
            "receiver_name": "เหรัญญิก",
        },
    ).json()
    receipt3_id = await db_pool.fetchval(
        "SELECT id FROM finance_receipts WHERE payment_event_id = $1 AND deleted_at IS NULL LIMIT 1",
        e3["event_id"],
    )
    assert receipt3_id is not None
    assert client.post(
        _att_url(ctx.room_id, "receipt", receipt3_id),
        headers=ctx,
        files=[("files", ("later.png", _png_bytes(), "image/png"))],
    ).status_code == 200

    # Handover 1: แนบ 1 รูปเข้า custody_handover
    h1 = client.post(
        f"/api/classroom/{ctx.room_id}/finance/custody/handover?target_type=room",
        headers=ctx,
        json={
            "idempotency_key": f"h1-{uuid.uuid4().hex[:10]}",
            "from_account_id": custody_id,
            "to_account_id": cash_id,
            "amount": 150,
            "handed_over_by_person_id": person_id,
            "note": "ส่งมอบพิเศษ",
        },
    ).json()
    assert client.post(
        _att_url(ctx.room_id, "custody_handover", h1["id"]),
        headers=ctx,
        files=[("files", ("h.png", _png_bytes(), "image/png"))],
    ).status_code == 200

    # 1) ตรวจ attachment_count ทั้งหมด
    hist_all = client.get(
        f"/api/classroom/{ctx.room_id}/finance/payment-history?target_type=room",
        headers=ctx,
    )
    assert hist_all.status_code == 200, hist_all.text
    by_key = {(it["kind"], it["id"]): it for it in hist_all.json()["items"]}
    assert by_key[("event", e1["event_id"])]["attachment_count"] == 2
    assert by_key[("event", e2["event_id"])]["attachment_count"] == 0
    assert by_key[("event", e3["event_id"])]["attachment_count"] == 1
    assert by_key[("handover", h1["id"])]["attachment_count"] == 1

    # 2) กรอง has_attachments=true → ต้องได้ e1, e3, h1 (ไม่ติด e2)
    hist_with = client.get(
        f"/api/classroom/{ctx.room_id}/finance/payment-history?target_type=room&has_attachments=true",
        headers=ctx,
    )
    assert hist_with.status_code == 200
    keys_with = {(it["kind"], it["id"]) for it in hist_with.json()["items"]}
    assert keys_with == {
        ("event", e1["event_id"]),
        ("event", e3["event_id"]),
        ("handover", h1["id"]),
    }

    # 3) กรอง has_attachments=false → ต้องได้เฉพาะ e2
    hist_without = client.get(
        f"/api/classroom/{ctx.room_id}/finance/payment-history?target_type=room&has_attachments=false",
        headers=ctx,
    )
    assert hist_without.status_code == 200
    keys_without = {(it["kind"], it["id"]) for it in hist_without.json()["items"]}
    assert keys_without == {("event", e2["event_id"])}

    # 4) ค้นด้วยเลขใบเสร็จ receipt_no → เจอเฉพาะ e3 (ไม่ปน handover)
    hist_q = client.get(
        f"/api/classroom/{ctx.room_id}/finance/payment-history?target_type=room&q={e3['receipt_no']}",
        headers=ctx,
    )
    assert hist_q.status_code == 200
    items_q = hist_q.json()["items"]
    assert len(items_q) == 1
    assert items_q[0]["kind"] == "event"
    assert items_q[0]["id"] == e3["event_id"]

    # 5) include_related=true บน payment_event → เห็นรูปที่แนบบน receipt ด้วย
    direct_only = client.get(
        _att_url(ctx.room_id, "payment_event", e3["event_id"]), headers=ctx
    )
    assert direct_only.json()["items"] == []
    with_related = client.get(
        _att_url(ctx.room_id, "payment_event", e3["event_id"], "&include_related=true"),
        headers=ctx,
    )
    assert with_related.status_code == 200
    assert len(with_related.json()["items"]) == 1


@pytest.mark.asyncio
async def test_member_transparency_and_revoked_or_cross_room_blocked(
    client, db_pool, finance_manager_headers
):
    ctx = finance_manager_headers
    cash_id, _custody_id, _person_id, col_id = await _seed_room_basics(db_pool, ctx.room_id)
    member_uid, member_sid, _ = await _add_student_with_bill(
        db_pool, ctx.room_id, col_id, 41, "เพื่อนร่วมห้อง"
    )
    member_discord = await db_pool.fetchval(
        "SELECT discord_id FROM users WHERE id = $1", member_uid
    )
    member_hdr = {
        "X-API-Key": settings.API_KEY,
        "X-Discord-Id": str(member_discord),
    }

    # สร้างห้องอื่น + คนต่างห้อง
    other_room_id = await db_pool.fetchval(
        """INSERT INTO rooms (server_id, room_name, room_code)
           VALUES ($1, 'ห้องอื่น', $2) RETURNING id""",
        random.randint(100_000_000, 999_999_999), f"OTH{uuid.uuid4().hex[:5]}",
    )
    outsider_discord = random.randint(10_000_000_000, 99_999_999_999)
    outsider_uid = await db_pool.fetchval(
        """INSERT INTO users (username, discord_id, first_name, last_name)
           VALUES ($1, $2, 'คนนอก', 'ต่างห้อง') RETURNING id""",
        f"out_{uuid.uuid4().hex[:6]}", outsider_discord,
    )
    await db_pool.execute(
        "INSERT INTO students (room_id, user_id, student_no, status) VALUES ($1, $2, 1, 'active')",
        other_room_id, outsider_uid,
    )
    outsider_hdr = {
        "X-API-Key": settings.API_KEY,
        "X-Discord-Id": str(outsider_discord),
    }

    ev = client.post(
        f"/api/classroom/{ctx.room_id}/finance/payment-events?target_type=room",
        headers=ctx,
        json={
            "idempotency_key": f"priv-{uuid.uuid4().hex[:10]}",
            "student_id": member_sid,
            "wallet_account_id": cash_id,
            "amount_received": "200.00",
            "use_credit": False,
            "receiver_name": "เหรัญญิก",
        },
    ).json()

    up = client.post(
        _att_url(ctx.room_id, "payment_event", ev["event_id"]),
        headers=ctx,
        files=[("files", ("slip.png", _png_bytes(), "image/png"))],
    )
    assert up.status_code == 200

    # สมาชิกในห้องดูรายการ + เปิดรูป thumb/full/download ได้ (นโยบายโปร่งใส)
    member_list = client.get(
        _att_url(ctx.room_id, "payment_event", ev["event_id"]),
        headers=member_hdr,
    )
    assert member_list.status_code == 200
    member_item = member_list.json()["items"][0]
    assert client.get(member_item["thumb_url"]).status_code == 200
    assert client.get(member_item["url"]).status_code == 200
    assert client.get(member_item["url"] + "&download=1").status_code == 200

    # คนต่างห้องเรียก list → 403
    outsider_list = client.get(
        _att_url(ctx.room_id, "payment_event", ev["event_id"]),
        headers=outsider_hdr,
    )
    assert outsider_list.status_code == 403

    # ถอนสิทธิ์สมาชิก (inactive) → ลิงก์เดิมทั้ง thumb, full, download ต้องโดน 403 ทันที
    await db_pool.execute(
        "UPDATE students SET status = 'inactive' WHERE id = $1",
        member_sid,
    )
    assert client.get(member_item["thumb_url"]).status_code == 403
    assert client.get(member_item["url"]).status_code == 403
    assert client.get(member_item["url"] + "&download=1").status_code == 403


@pytest.mark.asyncio
async def test_system_bot_pdf_does_not_append_personal_slips(
    client, db_pool, finance_manager_headers
):
    """เส้นทางบอทระบบ (/finance/system/receipts/pdf) ต้องไม่ต่อท้ายสลิปส่วนตัวลง PDF"""
    ctx = finance_manager_headers
    cash_id, _custody_id, _person_id, col_id = await _seed_room_basics(db_pool, ctx.room_id)
    _, sid, _ = await _add_student_with_bill(db_pool, ctx.room_id, col_id, 51, "บอทเทสต์")

    ev = client.post(
        f"/api/classroom/{ctx.room_id}/finance/payment-events?target_type=room",
        headers=ctx,
        json={
            "idempotency_key": f"botpdf-{uuid.uuid4().hex[:10]}",
            "student_id": sid,
            "wallet_account_id": cash_id,
            "amount_received": "200.00",
            "use_credit": False,
            "receiver_name": "เหรัญญิก",
        },
    ).json()
    receipt_no = ev["receipt_no"]
    assert receipt_no

    assert client.post(
        _att_url(ctx.room_id, "payment_event", ev["event_id"]),
        headers=ctx,
        files=[("files", ("personal_slip.png", _png_bytes(), "image/png"))],
    ).status_code == 200

    base_1page = _pdf_bytes(pages=1)
    with patch(
        "services.finance.pdf.html_to_pdf",
        new=AsyncMock(return_value=base_1page),
    ):
        # ฝั่งเว็บ (render_documents_pdf) ต่อท้ายสลิป → 2 หน้า (1 ใบเสร็จ + 1 สลิป)
        web_pdf, _ = await FinanceService.render_documents_pdf(
            pool=db_pool,
            receipt_nos=[receipt_no],
            client_source="WEB_APP",
            actor_identifier=f"user_id:{ctx.user_id}",
            room_id=ctx.room_id,
            user_id=ctx.user_id,
        )
        assert _page_count(web_pdf) == 2

        # ฝั่งบอทระบบ (render_documents_pdf_for_system) ไม่ต่อท้ายสลิป → คง 1 หน้า
        bot_pdf, _ = await FinanceService.render_documents_pdf_for_system(
            pool=db_pool,
            receipt_nos=[receipt_no],
            client_source="DISCORD_BOT",
            actor_identifier="discord:bot_system",
            room_id=ctx.room_id,
        )
        assert _page_count(bot_pdf) == 1
