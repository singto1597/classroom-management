"""Phase 4 regression tests: schedules GET, deleted-user auth guard, legacy /logs RBAC, phone audit redaction."""
import random
from datetime import date, timedelta

import pytest

from core.config import settings
from core.logger import redact_sensitive
from services.auth_service import create_access_token


async def _seed_room_with_roles(db_pool):
    server_id = random.randint(10_000_000, 99_999_999)
    async with db_pool.acquire() as conn:
        room_id = await conn.fetchval(
            "INSERT INTO rooms (server_id, room_name, room_code) VALUES ($1, $2, $3) RETURNING id",
            server_id,
            f"ห้อง Phase4-{server_id % 1000}",
            f"P4{server_id % 100000:05d}",
        )
        users = {}
        for role_key, is_admin, perms, status in [
            ("admin", True, [], "active"),
            ("settings_mgr", False, ["MANAGE_CLASSROOM_SETTINGS"], "active"),
            ("audit_viewer", False, ["VIEW_AUDIT_LOGS"], "active"),
            ("member", False, [], "active"),
            ("inactive_member", False, ["MANAGE_CLASSROOM_SETTINGS"], "inactive"),
            ("deleted_user", False, [], "active"),
        ]:
            discord_id = random.randint(100_000_000_000, 999_999_999_999)
            uid = await conn.fetchval(
                """
                INSERT INTO users (discord_id, first_name, last_name, email)
                VALUES ($1, $2, 'ทดสอบ', $3)
                RETURNING id
                """,
                discord_id,
                role_key,
                f"{role_key}_{discord_id}@example.com",
            )
            student_no = len(users) + 1
            await conn.execute(
                """
                INSERT INTO students (room_id, user_id, student_no, class_role, status, is_admin, permissions)
                VALUES ($1, $2, $3, 'student', $4, $5, $6::jsonb)
                """,
                room_id,
                uid,
                student_no,
                status,
                is_admin,
                __import__("json").dumps(perms),
            )
            users[role_key] = {
                "user_id": uid,
                "discord_id": discord_id,
                "jwt_headers": {"Authorization": f"Bearer {create_access_token({'user_id': str(uid)})}"},
                "bot_headers": {
                    "X-API-Key": settings.API_KEY,
                    "X-Discord-Id": str(discord_id),
                },
            }

        # Soft-delete deleted_user
        await conn.execute(
            "UPDATE users SET deleted_at = NOW() WHERE id = $1",
            users["deleted_user"]["user_id"],
        )

    return room_id, users


@pytest.mark.asyncio
async def test_schedules_get_and_permission_enforcement(client, db_pool, clean_database):
    room_id, users = await _seed_room_with_roles(db_pool)

    # Regular member cannot set default schedule (requires MANAGE_CLASSROOM_SETTINGS)
    res_denied = client.post(
        f"/api/classroom/{room_id}/schedule/default?target_type=room",
        headers=users["member"]["jwt_headers"],
        json={
            "day_of_week": "จันทร์",
            "attire": "ชุดนักเรียน",
            "subjects": "คณิต, ไทย",
            "user_name": "นักเรียน",
        },
    )
    assert res_denied.status_code == 403

    # Settings manager CAN set default schedule and override
    res_def_wed = client.post(
        f"/api/classroom/{room_id}/schedule/default?target_type=room",
        headers=users["settings_mgr"]["jwt_headers"],
        json={
            "day_of_week": "พุธ",
            "attire": "ชุดลูกเสือ",
            "subjects": "อังกฤษ, ลูกเสือ",
            "user_name": "หัวหน้าเวร",
        },
    )
    assert res_def_wed.status_code == 200

    res_def_mon = client.post(
        f"/api/classroom/{room_id}/schedule/default?target_type=room",
        headers=users["settings_mgr"]["jwt_headers"],
        json={
            "day_of_week": "จันทร์",
            "attire": "ชุดนักเรียน",
            "subjects": "คณิต, ไทย",
            "user_name": "หัวหน้าเวร",
        },
    )
    assert res_def_mon.status_code == 200

    target_day = (date.today() + timedelta(days=2)).isoformat()
    res_ov = client.post(
        f"/api/classroom/{room_id}/schedule/override?target_type=room",
        headers=users["settings_mgr"]["jwt_headers"],
        json={
            "target_date": target_day,
            "new_attire": "ชุดพละ",
            "note": "กิจกรรมกีฬาสี",
            "user_name": "หัวหน้าเวร",
        },
    )
    assert res_ov.status_code == 200

    # Active regular member CAN read schedules, ordered จันทร์ before พุธ
    res_get = client.get(
        f"/api/classroom/{room_id}/schedules?target_type=room",
        headers=users["member"]["jwt_headers"],
    )
    assert res_get.status_code == 200
    body = res_get.json()
    assert body["today_date"]
    assert body["today_day_of_week"] in {"จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"}
    assert [d["day_of_week"] for d in body["defaults"]] == ["จันทร์", "พุธ"]
    assert len(body["overrides"]) == 1
    assert body["overrides"][0]["target_date"] == target_day
    assert body["overrides"][0]["new_attire"] == "ชุดพละ"

    # Inactive member is blocked (403)
    res_inactive = client.get(
        f"/api/classroom/{room_id}/schedules?target_type=room",
        headers=users["inactive_member"]["jwt_headers"],
    )
    assert res_inactive.status_code == 403


@pytest.mark.asyncio
async def test_deleted_user_blocked_on_jwt_and_discord_paths(client, db_pool, clean_database):
    room_id, users = await _seed_room_with_roles(db_pool)

    # JWT path rejects soft-deleted user with 404 (aligned with /auth/refresh & Discord path)
    res_jwt = client.get(
        "/api/auth/me",
        headers=users["deleted_user"]["jwt_headers"],
    )
    assert res_jwt.status_code == 404

    # Discord API-Key path rejects soft-deleted user with 404
    res_bot = client.get(
        f"/api/classroom/{room_id}/schedules?target_type=room",
        headers=users["deleted_user"]["bot_headers"],
    )
    assert res_bot.status_code == 404


@pytest.mark.asyncio
async def test_legacy_logs_requires_view_audit_logs_permission(client, db_pool, clean_database):
    room_id, users = await _seed_room_with_roles(db_pool)

    res_member = client.get(
        f"/api/classroom/{room_id}/logs?target_type=room",
        headers=users["member"]["jwt_headers"],
    )
    assert res_member.status_code == 403

    res_viewer = client.get(
        f"/api/classroom/{room_id}/logs?target_type=room",
        headers=users["audit_viewer"]["jwt_headers"],
    )
    assert res_viewer.status_code == 200
    assert isinstance(res_viewer.json(), list)


def test_audit_logger_redacts_finance_person_phone():
    payload = {
        "display_name": "ครูสมศรี",
        "phone": "0812345678",
        "nested": {"phone": "0899999999", "note": "ok"},
    }
    redacted = redact_sensitive(payload)
    assert redacted["phone"] == "[REDACTED]"
    assert redacted["nested"]["phone"] == "[REDACTED]"
    assert redacted["display_name"] == "ครูสมศรี"
    assert payload["phone"] == "0812345678"
