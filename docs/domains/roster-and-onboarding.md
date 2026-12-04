# รายชื่อนักเรียนและการเริ่มใช้งาน (Roster and Onboarding)

ขอบเขต: ห้องและรายชื่อ · โปรไฟล์นักเรียน · การยืนยันตัวตน · ชื่อและ Unicode · export รายชื่อ
กฎกลางของ repo อยู่ที่ [`CLAUDE.md`](../../CLAUDE.md) และคำศัพท์ที่ผู้ใช้เห็นอยู่ที่ [`docs/glossary.md`](../glossary.md)

## Room creation is web-first

<!-- origin: L433 sha:e19524b71574 -->

**Trigger:** แก้ `POST /api/classroom/setup`, การสร้างห้อง หรือการผูก Discord server เข้ากับห้อง

**Rule:**
- การสร้างห้องเป็นของเว็บที่ผ่าน auth (`POST /api/classroom/create` → `RoomManagementService.create_room`) เท่านั้น
- bot `/setup` เป็น adapter ที่ผูก server เข้ากับห้องที่มีอยู่แล้ว — ไม่สร้างห้องใหม่
- `setup_room` ต้องบังคับ `server_id`; ถ้า server ผูกห้องแล้วให้อัปเดตชื่อห้อง; ถ้ายังไม่ผูกให้หา room ที่เว็บสร้าง (`server_id IS NULL`) ตามชื่อแล้ว bind
- ไม่มี `server_id` หรือหา room ไม่เจอ → `ValueError` → 400 ไม่ใช่สร้างห้องเปล่า
- path ที่ไม่มี auth สร้างห้องไม่ได้ เพราะจะกลายเป็นช่องทางเลี่ยง RBAC

**Correct pattern:**
```python
if not server_id:
    raise ValueError("server_id is required")
room = await conn.fetchrow(
    "SELECT id FROM rooms WHERE room_name = $1 AND server_id IS NULL AND deleted_at IS NULL",
    room_name)
if room is None:
    raise ValueError("no web-created room with this name")
```

**Verification:** เรียก `/setup` โดยไม่มี `server_id` ต้องได้ 400 และจำนวนห้องไม่เพิ่ม; เรียกด้วยชื่อห้องที่ไม่มีอยู่ต้อง 400; ชื่อห้องที่มีอยู่ต้องถูก bind ไม่สร้างแถวใหม่

## Student Excel export

<!-- origin: L686 sha:2573956808a8 -->

**Trigger:** แก้ `StudentService.export_students_excel` หรือรูปแบบไฟล์รายชื่อ

**Rule:**
- ใช้ `openpyxl` ตรง ๆ (`Workbook`, `PatternFill`, `Font`, `Alignment`, `get_column_letter`) ไม่ใช้ pandas `to_excel` เมื่อต้องการ style
- ไฟล์มี 2 แผ่น: สรุป และ รายชื่อ; คีย์ภายใน (`_status`, `_completion_percent`) ใช้เฉพาะแผ่นสรุป — แผ่นรายชื่อ iter เฉพาะ `fields`
- ลำดับคอลัมน์ต้องตาม list `fields` ที่ผู้ใช้ส่งมาทั้ง header และทุกแถว ห้ามพึ่ง dict ordering; กันซ้ำด้วย `seen` set โดยรักษาลำดับ
- วันเกิดแสดงแบบไทย พ.ศ. `"{day} {THAI_MONTH_NAMES[month-1]} {year + 543}"`; ถ้าเป็น `datetime` ต้อง `.date()` ก่อน
- แปลง enum (`class_role`, `status`) เป็นไทยใน backend ด้วย map ของ backend เอง ห้าม import จาก frontend
- style มาตรฐาน: header fill `1D4ED8`, ตัวอักษรขาว bold, `freeze_panes="A2"`, `showGridLines=False`, กำหนดความกว้างคอลัมน์, สลับสีแถว `F8FAFC`

**Correct pattern:**
```python
for col, field in enumerate(fields, 1):
    ws.cell(row=1, column=col, value=EXPORT_HEADER_LABELS.get(field, field))
    for row_idx, student in enumerate(rows, 2):
        ws.cell(row=row_idx, column=col, value=_cell_value(field, student))
```

**Verification:** เปิดไฟล์ที่ได้แล้วตรวจว่า header เรียงตาม `fields`, วันเกิดเป็น พ.ศ., ไม่มีคีย์ที่ขึ้นต้นด้วย `_` ในแผ่นรายชื่อ, และสี/ freeze pane ตรงสเปก

## Name identity and Unicode

<!-- origin: L817 sha:dfbe4a68e390 -->

**Trigger:** เขียน/ค้นหา/dedupe ชื่อ หรือเพิ่มฟิลด์ชื่อใหม่

**Rule:**
- ชื่ออังกฤษ (`first_name_en`, `last_name_en`, `nickname_en`) เป็นกุญแจ identity/dedupe/search; ชื่อไทย (`first_name`, `last_name`) ใช้แสดงผล
- ชื่อไทยมีปัญหา Unicode composition: `อำ` (U+0E33) กับ `อา` + นิคหิต (U+0E32 + U+0E4D) เป็นคนละ codepoint แต่ความหมายเดียวกัน ⇒ ทุกจุดที่เขียนชื่อไทยต้อง `normalize_nfc()`
- จุดเขียนที่ต้อง normalize: `auth_service` (OAuth insert + update profile), `student_service` (add/bulk/update), `room_service` (create/join), `migrate_users.py`
- dedupe ใช้ `identity_pair()`: ชอบชื่ออังกฤษก่อน ถ้าไม่มี fallback ไทยที่ NFC แล้ว; `display_name()` = ไทยก่อน → อังกฤษ
- `_find_or_create_user` ต้องใช้เส้นทางเดียวกันทั้ง `add_student` และ `bulk_add_students`; `join_room` ghost-merge ใช้ `identity_pair()` ไม่ใช่ concat+lower
- response model ต้องคง key เดิม `first_name`/`last_name` ไว้ + เพิ่ม `_en` แบบ Optional เพื่อไม่ให้ bot/เทมเพลต/เทสต์เดิมพัง
- `_en` เป็น optional และ **ไม่นับ** ใน `_calculate_completion` เพื่อไม่เปลี่ยน % ความครบถ้วนของโปรไฟล์เดิม
- ใน DDL อย่าใส่คอมเมนต์แบบ Python `#` — Postgres ใช้ `--`; พลาดแล้ว `init_db` สร้างตารางไม่ได้และเทสต์ error ทั้งชุด
- ชื่อที่เป็นกุญแจควรเป็นคอลัมน์แยก ไม่ใช่ JSONB (ค้นหา/index ยาก และ asyncpg คืน type ไม่คงที่)

**Correct pattern:**
```python
def identity_pair(first_th, last_th, first_en=None, last_en=None):
    if first_en or last_en:
        return (normalize_en(first_en or ""), normalize_en(last_en or ""))
    return (normalize_nfc(first_th or ""), normalize_nfc(last_th or ""))
```

**Verification:** เทสต์ dedupe ด้วยชื่อไทย precomposed vs decomposed ต้องได้ user คนเดียว; ค้นหาด้วยชื่ออังกฤษต้องเจอ; bot ที่อ่าน `data['first_name']` ต้องไม่พัง; `init_db` ต้องรันผ่านบน DB เปล่า

## Room-owned roster and hybrid profile

<!-- origin: L863 sha:ac88ad37a242 -->

**Trigger:** เพิ่ม/แก้รายชื่อนักเรียน อ่าน/เขียนโปรไฟล์ จัดการคำเชิญ หรือกำหนดสิทธิ์เห็น PII

**Rule:**
- รายชื่อเป็นข้อมูลของห้อง: ครูเพิ่มชื่อ (บัญชีจริงหรือ ghost) → แถว `students` เป็น `active` ทันทีพร้อม `identity_claimed=FALSE`, `added_by=actor`; คำเชิญยืนยันตัวตนเป็นแบบไม่บล็อก (ใช้ห้องได้เลย)
- `pending` ใช้เฉพาะ self-join และคำขออ้างสิทธิ์ ghost ที่รออนุมัติ — ห้ามสร้าง pending จาก `add_student`
- โปรไฟล์ = บัญชีกลาง + override ต่อห้อง: ตาราง `student_room_profiles` (1:1 กับ `students`, nullable) + view `v_student_profiles` ที่ `COALESCE(override, users)`
- อ่านโปรไฟล์นักเรียนจาก `v_student_profiles` เสมอ; query เดิมเปลี่ยนเป็น `JOIN v_student_profiles u ON u.student_id = s.id` โดยไม่ต้องแก้ชื่อคอลัมน์
- กฎการเขียนผ่าน `services/student/profiles.py`: ผู้จัดการแก้ → เขียน override ของห้อง (ห้ามแตะ `users`); นักเรียนแก้ตัวเอง → เขียน `users` + `clear_room_overrides` ของฟิลด์นั้น; ยืนยันตัวตน → `merge_room_overrides_on_claim` (บัญชีชนะช่องที่มีค่า)
- PII เห็นได้เฉพาะผู้จัดการห้อง (`MANAGE_STUDENTS`/`VIEW_ALL_STUDENTS`/`is_admin`/super admin) และเจ้าตัว; `identity_claimed` ไม่ใช่ประตู PII — ประตูเดียวคือ `core/privacy.py` (`can_view_pii`)
- `init_db` ต้องไม่มี backfill `active → identity_claimed=TRUE`; ถ้ามี แถวที่ครูเพิ่มจะกลายเป็นยืนยันแล้วเองทุกครั้งที่รีสตาร์ท
- `student/export.py` ต้องไม่ blank PII ด้วย `identity_claimed` — export ต้องผ่าน `can_view_pii` จุดเดียวให้ตรงกับ profile
- route `GET /invites` + `POST /invites/{id}/accept` ต้องอยู่ใน `room_router` ที่ mount ก่อน `GET /{target_id}` เพื่อไม่ให้ `invites` ถูกตีความเป็น target id
- แก้ view ที่ apply แล้วต้องเขียน migration ใหม่ (`CREATE OR REPLACE VIEW`) — แก้ไฟล์เดิมไม่ทำให้ checksum เปลี่ยน

**Correct pattern:**
```sql
CREATE OR REPLACE VIEW v_student_profiles AS
SELECT s.id AS student_id, s.room_id,
       COALESCE(p.first_name, u.first_name) AS first_name,
       COALESCE(p.last_name,  u.last_name)  AS last_name,
       ...
FROM students s
JOIN users u ON u.id = s.user_id
LEFT JOIN student_room_profiles p ON p.student_id = s.id;
```

**Verification:** `test_room_profiles.py` เรียก `init_db` ซ้ำแล้ว `identity_claimed` ยัง FALSE; `test_privacy_consent.py` มีเคสสมาชิกธรรมดาถูก mask คู่กับผู้จัดการเห็น; `test_roster_active_only.py` และ `test_invites.py` ผ่าน; `grep "JOIN users"` แล้วเหลือเฉพาะ join ที่ไม่ใช่โปรไฟล์นักเรียน

## Pending rows are not membership

<!-- origin: L3155 sha:abbc1aed268c -->

**Trigger:** เขียนเช็ค "เป็นสมาชิกห้องนี้ไหม" ใน service หรือแก้ route ที่คืนข้อมูลคนอื่น

**Rule:**
- แถว `students` ที่ `status='pending'` **มี `user_id` ผูกอยู่แล้ว** — การเช็คแค่ว่ามีแถวทำให้คนที่แค่ถูกเชิญอ่านข้อมูลทั้งห้องได้
- ด่านสมาชิกต้องกรอง `status = 'active' AND deleted_at IS NULL` เสมอ
- `GET /{target_id}/students` ไม่มี `require_permission` ครอบ ⇒ การเช็คใน service คือด่านเดียวที่มีจริง; ห้ามถือว่ามีชั้นอื่นรับ
- `rbac.require_permission` ใช้ `status='active'` อยู่แล้ว จึงไม่มีใครเอะใจว่าที่อื่นพลาด — ต้อง grep หา membership check ทุกจุด
- `/students/me` (`get_student_by_user_id`) ไม่ต้องกรองโดยเจตนา เพราะ match ด้วย `u.id = $2` คืนเฉพาะแถวของเจ้าตัว และผู้ถูกเชิญต้องเห็นสถานะคำเชิญของตัวเอง
- เทสต์ต้องเดินเส้นทาง invite → accept จริงเพื่อพิสูจน์ว่าพลิก status แล้วได้สิทธิ์ ไม่ใช่แค่ assert ว่า pending ถูกปฏิเสธ

**Correct pattern:**
```python
is_member = await conn.fetchval(
    "SELECT 1 FROM students WHERE room_id = $1 AND user_id = $2 "
    "AND status = 'active' AND deleted_at IS NULL", room_id, user_id)
```

**Verification:** `test_roster_active_only.py` — เอา `status='active'` ออกแล้วรันซ้ำต้องมี 2/4 เทสต์ล้มด้วย `assert 200 == 403`; เดิน invite → accept แล้ว `GET /students` ต้องได้ 200
