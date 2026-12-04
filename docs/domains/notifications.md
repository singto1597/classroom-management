# การแจ้งเตือน (Notifications)

ขอบเขต: การ publish จาก backend ไป Discord · mention/category · ช่องแจ้งเตือนระดับห้อง · สถานะอ่านแล้ว
กฎกลางของ repo อยู่ที่ [`CLAUDE.md`](../../CLAUDE.md) และคำศัพท์ที่ผู้ใช้เห็นอยู่ที่ [`docs/glossary.md`](../glossary.md)

## Web to Discord announcements

<!-- origin: L635 sha:ae3aade526ec -->

**Trigger:** เพิ่ม action endpoint ที่ทั้งเว็บและ bot เรียกใช้ หรือแก้การส่งข้อความประกาศเข้า Discord

**Rule:**
- request/response schema อยู่ใน `backend/models/action_schemas.py` (เช่น `CustomMessageRequest` + `Response`)
- business logic + RBAC อยู่ใน service ไม่ใช่ router: ตรวจห้อง `deleted_at IS NULL`, `require_permission(..., "MANAGE_CLASSROOM_SETTINGS")` เพราะเป็นการประกาศถึงทั้งห้อง, เขียน audit `entity_type="MESSAGE"` ใน transaction เดียวกัน แล้วค่อย publish `CUSTOM_MESSAGE`
- ห้องที่ยังไม่มี `server_id` (สร้างผ่านเว็บ ยังไม่ผูก Discord) → endpoint ตอบ success แต่ข้าม publish; เทสต์ที่ต้องการ `assert_awaited_once` ต้องสร้างห้องพร้อม `server_id`
- router เป็น thin layer: map `RoomNotFoundError → 404`, `ForbiddenError → 403`, ประกาศ `response_model` เสมอ, mount ใต้ `/api/classroom`
- route ต้องรับได้ทั้ง `target_type=room` (JWT) และ `target_type=server` (X-API-Key)
- เทสต์ต้อง mock `ActionService`/`aioredis.from_url` ไม่แตะ Redis จริง และต้องมีเคสทั้งสอง auth path

**Correct pattern:**
```python
async with conn.transaction():
    await require_permission(conn, room_id, user_id, "MANAGE_CLASSROOM_SETTINGS")
    await service_logger.log(conn, ..., entity_type="MESSAGE", ...)
await cls.notify_custom_message(pool, room_id, ...)   # หลัง commit
```

**Verification:** ยิงด้วย JWT ที่ไม่มีสิทธิ์ได้ 403; ยิงด้วย X-API-Key ของ bot ได้ 200; ห้องไม่มี `server_id` ได้ 200 และ publish ไม่ถูกเรียก; audit มีแถว `MESSAGE`

## Mention and category in the payload

<!-- origin: L675 sha:ae21d72df9f4 -->

**Trigger:** เพิ่ม event แจ้งเตือนใหม่ หรือตัดสินใจว่า event ไหนควร ping `@everyone`

**Rule:**
- `ActionService._publish` รับ `mention: bool = False` และ `category: str` แล้วใส่ลง payload ทุก event; `notify_*` แต่ละตัวกำหนดค่าเอง
- bot ใช้ `_build_content(data, fallback)` เป็นจุดเดียวที่ตัดสิน content prefix: `"{category} @everyone"` เมื่อ `mention` จริง, ไม่งั้น `"{category}"` — ส่งเป็น `content=` ก่อน embed
- event ที่ควร mention: งานใหม่ (`NEW_TASK`), ประกาศ (`CUSTOM_MESSAGE`), แคมเปญเก็บเงิน (`FINANCE_COLLECTION`)
- event ที่แจ้งเฉย ๆ: ส่งงาน (`TASK_DONE`), โน้ต (`NEW_NOTE`), รายรับ-จ่าย (`FINANCE_TRANSACTION`), ยืนยันจ่าย (`FINANCE_PAYMENT`), สมาชิกใหม่ (`NEW_STUDENT`)
- ต้อง fetch `server_id` ของห้องจาก DB; ห้องที่ยังไม่ผูก Discord → ข้าม publish
- publish หลัง commit transaction เท่านั้น

**Correct pattern:**
```python
await cls._publish(pool, room_id, "NEW_TASK", payload,
                   mention=True, category="งาน")
```
```python
content = f"{category} @everyone" if data.get("mention") else category
```

**Verification:** เทสต์ service อ่าน JSON จาก `publish` — อยู่ที่ `args[1]` ไม่ใช่ `args[0]`; event ที่ mention=True ต้องมี `@everyone` ใน content, event ที่ False ต้องไม่มี; ห้องไม่มี `server_id` ต้องไม่เรียก publish

## Birthday and minor notification channels

<!-- origin: L699 sha:4c772084d17c -->

**Trigger:** เพิ่มช่อง Discord ระดับห้อง หรือเพิ่ม bot loop ที่ส่งข้อความตามเวลา

**Rule:**
- คอลัมน์ช่องแจ้งเตือน (`rooms.birthday_channel_id`, `rooms.minor_notify_channel_id`) ต้องประกาศทั้งใน `CREATE TABLE` และ `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` เพื่อให้ห้องที่ deploy แล้วได้คอลัมน์ตอนรีสตาร์ท
- `set_channel` รับ `channel_type` (default `"announcement"`) และเลือกคอลัมน์ผ่าน whitelist `CHANNEL_TYPE_COLUMNS` (`announcement`/`birthday`/`minor`) — ห้าม interpolate ชื่อคอลัมน์จาก input ผู้ใช้
- birthday RPC `GET /api/classroom/birthdays/today?target_date=YYYY-MM-DD` ใช้ `verify_api_key` (system-only) ไม่ใช่ `get_current_user`; เทียบ `date_part('month'/'day', birthday)` กับ target date เพื่อกัน leap year 29 ก.พ.
- bot loop ที่รันทุกนาทีต้องมี guard ระดับวัน (`self._last_birthday_check != now.date()`) ไม่งั้นอวยพรซ้ำ 1440 ครั้ง/วัน
- event ความสำคัญต่ำ (`TASK_DONE`, `NEW_FINANCE`, `PAYMENT_CONFIRMED`, `NEW_STUDENT`) ส่ง `channel="minor"`; bot เลือก `minor_notify_channel_id` ก่อนแล้ว fallback `announcement_channel_id`
- bot เดิมที่ยังไม่ส่ง `channel_type` ต้องทำงานเหมือนเดิม (ถือเป็น announcement)

**Correct pattern:**
```python
CHANNEL_TYPE_COLUMNS = {
    "announcement": "announcement_channel_id",
    "birthday": "birthday_channel_id",
    "minor": "minor_notify_channel_id",
}
col = CHANNEL_TYPE_COLUMNS[req.channel_type]   # KeyError → 400
await conn.execute(f"UPDATE rooms SET {col} = $1 WHERE id = $2", channel_id, room_id)
```

**Verification:** เทสต์ service-level ตรวจ routing โดยไม่แตะ Redis และ HTTP-level ด้วย X-API-Key; loop ที่รันหลายรอบในวันเดียวต้องส่งครั้งเดียว; ห้องที่ไม่มี `minor_notify_channel_id` ต้องตกไปช่อง announcement

## Read state is the notification row

<!-- origin: L3906 sha:d8c8ec4db908 -->

**Trigger:** ทำ unread badge หรือปุ่ม "ทำเครื่องหมายว่าอ่านแล้ว" ของประกาศ

**Rule:**
- สถานะอ่านเป็นข้อมูลรายคู่ (ผู้ใช้ × ประกาศ) ไม่ใช่รายประกาศ — ห้ามเพิ่มคอลัมน์ `read_at` บน `announcements`
- ตอน fan-out ประกาศจะสร้าง `notifications` หนึ่งแถวต่อสมาชิกอยู่แล้ว ⇒ ใช้ `notifications.read_at` เป็นแหล่งเดียวกับกระดิ่ง ห้ามสร้างตาราง `announcement_reads`
- `is_unread` คำนวณด้วย `EXISTS (... n.entity_type='announcement' AND n.entity_id = a.id::text AND n.read_at IS NULL)`; `entity_id` เป็น `text` ต้อง cast `a.id::text`
- mark read = `UPDATE notifications SET read_at = COALESCE(read_at, NOW())` ⇒ กดซ้ำไม่เปลี่ยนเวลาอ่าน (idempotent)
- ถ้าไม่มีแถวแจ้งเตือน (สมาชิกเข้าร่วมห้องทีหลัง) ต้องคืน `marked: false` ไม่ใช่ 404 — การอ่านประกาศเก่าไม่ควร error
- fan-out ต้องอยู่ใน transaction เดียวกับการสร้างประกาศ ไม่งั้นมีช่วงที่ประกาศมองเห็นได้แต่ไม่มีแจ้งเตือน
- เทสต์ unread ต้องสร้างสมาชิกให้ครบ **ก่อน** สร้างประกาศ; สมาชิกที่ถูกเพิ่มทีหลังจะ `is_unread = false` เสมอ

**Correct pattern:**
```sql
UPDATE notifications
   SET read_at = COALESCE(read_at, NOW())
 WHERE room_id = $1 AND user_id = $2
   AND entity_type = 'announcement' AND entity_id = $3
RETURNING read_at IS NOT NULL AS marked;
```

**Verification:** `test_announcement_router.py` — สมาชิก 2 คนก่อนประกาศ, คนหนึ่งอ่านแล้วอีกคนยัง unread; mark read ซ้ำได้ 200 และเวลาเดิม; สมาชิกใหม่ที่ไม่มีแถวได้ `marked:false`; audit `new_values` อ่านด้วย `json.loads()` เพราะ asyncpg คืน JSONB เป็น `str`
