"""🛡️ Regression tests for SyncRoom v2 Phase 1 backend foundation fixes:
1. Inactive admin cannot self-reactivate via PATCH /students/{no}
2. GET /finance/accounts excludes soft-deleted accounts & returns is_custody/owner_person_id/is_primary
3. GET /finance/me/debts subtracts written_off_amount & returns credit_balance/ready_to_apply
4. GET /finance/dashboard/ownership returns quick_actions only for MANAGE_FINANCE
"""
import random
import uuid

import pytest

from core.config import settings
from services.finance.dashboard import QUICK_ACTIONS

pytestmark = pytest.mark.asyncio


async def _provision_user(pool, first_name: str = "User") -> tuple[int, dict]:
    discord_id = random.randint(10_000_000, 99_999_999)
    async with pool.acquire() as conn:
        user_id = await conn.fetchval(
            "INSERT INTO users (first_name, last_name, username, discord_id) "
            "VALUES ($1, 'Test', $2, $3) RETURNING id",
            first_name, f"u_{uuid.uuid4().hex[:10]}", discord_id,
        )
    return user_id, {"X-API-Key": settings.API_KEY, "X-Discord-Id": str(discord_id)}


async def test_inactive_admin_cannot_self_reactivate(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    user_id, headers = await _provision_user(db_pool, "InactiveAdmin")
    async with db_pool.acquire() as conn:
        await conn.execute(
            """INSERT INTO students
                   (room_id, user_id, student_no, class_role, status, is_admin, permissions)
               VALUES ($1, $2, 55, 'president', 'inactive', TRUE, '["MANAGE_STUDENTS"]'::jsonb)""",
            room_id, user_id,
        )

    res = client.patch(
        f"/api/classroom/{room_id}/students/55?target_type=room",
        json={"status": "active", "nickname": "Sneaky"},
        headers=headers,
    )
    # Even if profile patch returns 200 for self nickname, status MUST remain 'inactive'
    async with db_pool.acquire() as conn:
        status_after = await conn.fetchval(
            "SELECT status FROM students WHERE room_id = $1 AND student_no = 55",
            room_id,
        )
    assert status_after == "inactive", f"Inactive admin reactivated self! status={res.status_code} body={res.text}"


async def test_get_accounts_filters_deleted_and_exposes_custody_flags(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    async with db_pool.acquire() as conn:
        person_id = await conn.fetchval(
            "INSERT INTO finance_people (room_id, person_type, display_name, roles, is_active) "
            "VALUES ($1, 'teacher', 'ครูพลอย', ARRAY['receive']::text[], TRUE) RETURNING id",
            room_id,
        )
        active_id = await conn.fetchval(
            "INSERT INTO finance_accounts (room_id, account_name, balance, is_custody, is_primary) "
            "VALUES ($1, 'กระเป๋าหลัก', 1000, FALSE, TRUE) RETURNING id",
            room_id,
        )
        custody_id = await conn.fetchval(
            "INSERT INTO finance_accounts (room_id, account_name, balance, is_custody, owner_person_id) "
            "VALUES ($1, 'ครูพลอย (ถือเงิน)', 350, TRUE, $2) RETURNING id",
            room_id, person_id,
        )
        deleted_id = await conn.fetchval(
            "INSERT INTO finance_accounts (room_id, account_name, balance, deleted_at) "
            "VALUES ($1, 'กระเป๋าที่ลบแล้ว', 9999, NOW()) RETURNING id",
            room_id,
        )

    res = client.get(f"/api/classroom/{room_id}/finance/accounts?target_type=room", headers=admin_headers)
    assert res.status_code == 200, res.text
    by_id = {acc["id"]: acc for acc in res.json()}

    assert deleted_id not in by_id
    assert by_id[active_id]["is_custody"] is False
    assert by_id[active_id]["is_primary"] is True
    assert by_id[active_id]["owner_person_id"] is None

    assert by_id[custody_id]["is_custody"] is True
    assert by_id[custody_id]["owner_person_id"] == person_id
    assert by_id[custody_id]["is_primary"] is False


async def test_me_debts_subtracts_written_off_and_includes_credit(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    user_id, member_headers = await _provision_user(db_pool, "StudentA")
    async with db_pool.acquire() as conn:
        student_id = await conn.fetchval(
            """INSERT INTO students
                   (room_id, user_id, student_no, class_role, status, is_admin, permissions)
               VALUES ($1, $2, 12, 'student', 'active', FALSE, '[]'::jsonb) RETURNING id""",
            room_id, user_id,
        )
        col1 = await conn.fetchval(
            "INSERT INTO fee_collections (room_id, title, amount) VALUES ($1, 'ค่าค่าย', 250) RETURNING id",
            room_id,
        )
        await conn.execute(
            """INSERT INTO student_payments
                   (collection_id, student_id, status, paid_amount, written_off_amount)
               VALUES ($1, $2, 'pending', 50, 40)""",
            col1, student_id,
        )
        col2 = await conn.fetchval(
            "INSERT INTO fee_collections (room_id, title, amount) VALUES ($1, 'บิลยกหนี้หมด', 100) RETURNING id",
            room_id,
        )
        await conn.execute(
            """INSERT INTO student_payments
                   (collection_id, student_id, status, paid_amount, written_off_amount)
               VALUES ($1, $2, 'pending', 0, 100)""",
            col2, student_id,
        )
        await conn.execute(
            """INSERT INTO student_credits
                   (room_id, student_id, entry_type, amount, balance_after)
               VALUES ($1, $2, 'topup', 200, 200)""",
            room_id, student_id,
        )

    res = client.get(f"/api/classroom/{room_id}/finance/me/debts?target_type=room", headers=member_headers)
    assert res.status_code == 200, res.text
    body = res.json()

    # col1: 250 - 50 - 40 = 160; col2: fully written off (0) -> excluded
    assert len(body["debts"]) == 1
    assert body["debts"][0]["amount"] == 160.0
    assert body["total_pending_amount"] == 160.0
    assert body["credit_balance"] == 200.0
    assert body["ready_to_apply"] == 160.0


async def test_dashboard_ownership_quick_actions_gated_by_manage_finance(client, db_pool, admin_headers):
    room_id = admin_headers.room_id
    user_id, member_headers = await _provision_user(db_pool, "PlainMember")
    async with db_pool.acquire() as conn:
        await conn.execute(
            """INSERT INTO students
                   (room_id, user_id, student_no, class_role, status, is_admin, permissions)
               VALUES ($1, $2, 19, 'student', 'active', FALSE, '[]'::jsonb)""",
            room_id, user_id,
        )

    admin_res = client.get(
        f"/api/classroom/{room_id}/finance/dashboard/ownership?target_type=room",
        headers=admin_headers,
    )
    assert admin_res.status_code == 200
    assert admin_res.json()["quick_actions"] == list(QUICK_ACTIONS)

    member_res = client.get(
        f"/api/classroom/{room_id}/finance/dashboard/ownership?target_type=room",
        headers=member_headers,
    )
    assert member_res.status_code == 200
    assert member_res.json()["quick_actions"] == []
