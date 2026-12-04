# กิจกรรม (Activities)

ขอบเขต: โมเดลกิจกรรม · ผู้เข้าร่วม · ฟิลด์ไดนามิก · การเช็คชื่อ · export · แผนภาพเวน
กฎกลางของ repo อยู่ที่ [`CLAUDE.md`](../../CLAUDE.md) และคำศัพท์ที่ผู้ใช้เห็นอยู่ที่ [`docs/glossary.md`](../glossary.md)

## Activity model and participant rows

<!-- origin: L743 sha:8975a2f6dd76 -->

**Trigger:** เพิ่ม/แก้กิจกรรม ผู้เข้าร่วม metadata, audit หรือสิทธิ์ของกิจกรรม

**Rule:**
- `activity_participants` ยังมี `UNIQUE (activity_id, student_id)` แบบ full-table ⇒ การเพิ่มคนที่เคยถูกลบกลับมาต้อง revive แถวเดิม (`UPDATE ... SET deleted_at = NULL`) ห้าม INSERT ใหม่ ไม่งั้นชน constraint
- JSONB ที่อ่านจาก asyncpg อาจเป็น `str` หรือ `dict` ตามเวอร์ชัน → normalize เป็น dict ทุกจุด
- สร้างกิจกรรมพร้อมผู้เข้าร่วมต้องอยู่ใน transaction เดียว: INSERT activity + `executemany` participants; ตัวใดตัวหนึ่งผิด (นักเรียนไม่ active, เลขที่ซ้ำ) ต้อง rollback ทั้งก้อน
- PATCH `metadata` = merge ระดับบนสุด ไม่ใช่ replace
- ทุก mutation เขียน audit ใน transaction เดียวกัน พร้อม `old_values`/`new_values`; metadata ต้อง `json.dumps(default=str)` กัน `date`/`Decimal`
- literal route ต้องประกาศก่อน path param (`.../activities/me/roles` ก่อน `.../activities/{activity_id}`) ไม่งั้น FastAPI ตีความ `me` เป็น id → 422
- อ่าน (GET) ใช้ `require_member`; เขียน (POST/PATCH/DELETE) ใช้ `require_permission(..., "MANAGE_ACTIVITIES")` ใน service ไม่ใช่ router

**Correct pattern:**
```python
def _parse_metadata(raw):
    return json.loads(raw) if isinstance(raw, str) else (raw or {})

merged = dict(_parse_metadata(old["metadata"]))
merged.update(new_metadata)          # PATCH = merge
```
```python
async with conn.transaction():
    activity_id = await conn.fetchval("INSERT INTO activities ... RETURNING id", ...)
    await conn.executemany("INSERT INTO activity_participants ...", rows)
    await service_logger.log(conn, ..., old_values=None, new_values=payload)
```

**Verification:** เทสต์สร้างกิจกรรมที่มีผู้เข้าร่วมซ้ำ/ไม่ active ต้องได้ 4xx และไม่มีแถวกิจกรรมค้าง; ลบแล้วเพิ่มคนเดิมกลับต้องได้แถวเดิม (`id` เดิม) ไม่ใช่ error; ยิง `GET .../activities/me/roles` ต้องไม่ถูก match เป็น `activity_id`

## Dynamic fields and required_fields

<!-- origin: L760 sha:3f8ce2e8e79b -->

**Trigger:** เพิ่มฟิลด์ให้ฟอร์มกิจกรรม ตารางผู้เข้าร่วม หรือ Excel export

**Rule:**
- ข้อมูลส่วนตัว Type A (`blood_group`, `shirt_size`, `food_allergy`, `congenital_disease`, `phone_number`, `phone_number_parent`) อยู่ใน `users` เท่านั้น — ห้ามคัดลอกลง JSONB; JOIN กลับมาตอนอ่าน
- `activities.metadata.required_fields` คือรายการคีย์ที่ผู้สร้างเลือก → เป็นตัวกำหนดคอลัมน์ของ export (fallback `metadata_keys` เฉพาะข้อมูลเก่า)
- Type B (ข้อมูลเฉพาะกิจกรรม) อ่านจาก `activity_participants.metadata` ผ่านตัวอ่านเดียว `_field_reader(field)`; Type A คืนค่าจาก record ที่ JOIN `users`
- ตอน create ฝั่ง frontend ต้อง strip Type A ออกจาก payload เหลือเฉพาะ `EVENT_FIELD_KEYS` (+ `custom_fields` ถ้าใช้)
- `Batch Apply` เป็น endpoint เดียว (`PATCH .../participants/batch`) — merge metadata กับของเดิม, dedupe `participant_id`, audit ต่อคน, transaction เดียว; route literal `batch` ต้องมาก่อน `{participant_id}`
- Field dictionary (`frontend/src/constants/activityFields.ts`, backend `PROFILE_FIELDS`/`EXPORT_HEADER_LABELS`, bot labels) ต้องซิงก์กันด้วยมือเมื่อเพิ่มฟิลด์
- `response_model` ต้องประกาศฟิลด์ Type A ที่เพิ่มใหม่ ไม่งั้น Pydantic กรองหาย

**Correct pattern:**
```python
def _field_reader(field):
    if field in PROFILE_FIELDS:
        return lambda p: p.get(field)          # joined from users
    return lambda p: _parse_metadata(p.get("metadata")).get(field)
```

**Verification:** สร้างกิจกรรมโดยส่ง `shirt_size` ใน metadata → ตรวจว่าไม่ถูกเขียนลง `activity_participants.metadata`; export ต้องมีเฉพาะคอลัมน์ใน `required_fields`; batch 5 คนต้องได้ audit 5 แถวและค่า merge ไม่ทับคีย์อื่น

## Activity edit and participant reconcile

<!-- origin: L784 sha:4d72607e51a5 -->

**Trigger:** ทำหน้าแก้ไขกิจกรรมหรือเปลี่ยนชุดผู้เข้าร่วมทั้งชุด

**Rule:**
- ใช้ `PATCH /activities/{id}` เดิม với `participants: Optional[List[...]]`; `model_dump(exclude_unset=True)` ทำให้ "ไม่ส่ง" = ไม่แตะผู้เข้าร่วม, "ส่ง `[]`" = ลบทั้งหมด
- reconcile ต้องจัดการ 3 กรณีใน transaction เดียว: มี `student_id` อยู่แล้ว → UPDATE; soft-deleted → revive แล้ว RETURNING id; ไม่มี → INSERT; จากนั้น soft-delete แถว active ที่ไม่ถูกส่ง
- ฟอร์ม edit ที่ round-trip metadata มาทั้งชุดใช้ **replace** (ไม่ merge) ต่างจาก batch/status PATCH ที่ merge
- ค่าเดิมของ entity (`earned_hours`, `role_type`, `status`) ต้องถูกส่งกลับและไม่ถูกทับด้วย default; ผู้เข้าร่วมใหม่เท่านั้นที่ได้ค่า base
- ตำแหน่ง/หน้าที่ต่อกิจกรรมเก็บใน `metadata["positions"]` เป็น array ของชื่อ; fallback `DEFAULT_ACTIVITY_POSITIONS`
- `role_detail` เก็บสตริงเดียว `"{position}"` หรือ `"{position}: {note}"` — exporter และ bot `/my_roles` อ่านรูปแบบนี้
- คำที่ผู้ใช้เห็นใช้ภาษาไทย เช่น "ข้อมูลเพิ่มเติม" ไม่ใช่ "metadata"

**Correct pattern:**
```python
if participants is not None:
    await _reconcile_participants(conn, room_id, activity_id, participants, user_name)
```
```python
# revive ก่อน INSERT เพราะมี full UNIQUE
row = await conn.fetchrow(
    "UPDATE activity_participants SET deleted_at = NULL, metadata = $3 "
    "WHERE activity_id = $1 AND student_id = $2 RETURNING id", ...)
```

**Verification:** PATCH ที่ส่งแค่ `status` ต้องไม่แตะผู้เข้าร่วม; ส่ง `[]` ต้อง soft-delete ทุกแถว; แก้ชั่วโมงของคนเดิมแล้ว save ใหม่ต้องไม่กลับเป็น 0; participant ที่ถูกลบแล้วส่งกลับมาต้องได้แถวเดิม

## Custom fields and friendly labels

<!-- origin: L796 sha:6468f1028605 -->

**Trigger:** เพิ่ม/แก้ "ข้อมูลเพิ่มเติม" ที่ผู้ใช้กรอกเอง หรือปรับหน้าสรุป export

**Rule:**
- เก็บ `metadata.custom_fields = [{label, value}]` ทั้งระดับกิจกรรมและระดับผู้เข้าร่วม พร้อม dual-write คีย์เก่า (`location_name/url`, `agenda`, `tags`) เพื่อให้ bot และ list เดิมยังอ่านได้
- merge ของ `update_activity` ต้อง **delete-on-null**: frontend ส่ง `null` มาเมื่อผู้ใช้ลบแถว → `merged.pop(k)` ไม่ใช่เก็บคีย์เปล่าไว้
- create-mode ของฟอร์มที่กรอง metadata เหลือ `EVENT_FIELD_KEYS` ต้องอนุญาต `custom_fields` ด้วย ไม่งั้นข้อมูลต่อคนหายเงียบ (edit-mode round-trip เต็มจึงไม่เจอ)
- batch update ที่เพิ่มฟิลด์ใหม่ต้องพกค่าผ่าน dedupe loop, ต่อ `SET` แบบ dynamic และเขียน audit ให้ครบ; `role_detail` optional: ไม่ส่ง = ไม่แตะ, `""` = เคลียร์
- export ต้อง map คีย์เป็น label ไทย (`tags` → หมวดหมู่, `positions` → หน้าที่/ตำแหน่ง, `required_fields` → ข้อมูลที่เก็บต่อคน, `custom_fields` → "หัวข้อ: ค่า") และรวมคีย์ภายในอื่นเป็น "อื่นๆ" — ห้าม dump ชื่อคีย์ดิบ
- คอลัมน์ "ข้อมูลเพิ่มเติม" ใน data sheet ใส่เฉพาะเมื่อมีคนกรอกจริง เพื่อไม่ให้ header เปลี่ยนและเทสต์เดิมพัง

**Correct pattern:**
```python
for key, value in new_metadata.items():
    if value is None:
        merged.pop(key, None)
    else:
        merged[key] = value
```

**Verification:** สร้างกิจกรรมแบบ create mode พร้อม `custom_fields` ต่อคน → ค่าต้องอยู่หลัง save; ลบแถวสถานที่แล้ว PATCH ต้องไม่มี `location_name` ค้างใน DB; เปิดไฟล์ export ต้องไม่เห็น `df_1`/`location_url` ในชีตสรุป

## Check-in sheets, bulk updates, and dynamic fields

<!-- origin: L831 sha:d4fc78275d0c -->

**Trigger:** เพิ่มแผ่นเช็คชื่อ แก้ batch ผู้เข้าร่วม หรือให้ผู้ใช้สร้างฟิลด์เอง

**Rule:**
- `activity_checkin_sheets` + `activity_checkin_records` เก็บประวัติของแถว soft-deleted ⇒ ใช้ partial unique `WHERE deleted_at IS NULL` และ upsert `ON CONFLICT (sheet_id, participant_id) WHERE deleted_at IS NULL DO UPDATE` (ต่างจาก participants ที่มี full UNIQUE และต้อง revive)
- batch item รองรับ `role_type`/`status`/`earned_hours` แบบ optional (None = ไม่แตะ); `earned_hours` เป็น NUMERIC → cast `float()` ใน SET และใน audit
- `GET /participants/available` = นักเรียน active ในห้องที่ยังไม่มีแถว participant active ของกิจกรรมนั้น; คนที่เคยถูกลบถือว่าเพิ่มกลับได้
- `POST /participants/batch` ต้อง revive-or-insert ต่อคนใน transaction เดียว + audit ต่อคน
- `metadata.dynamic_fields = [{key: 'df_<n>', label, type}]` ประกาศที่ระดับกิจกรรม; ค่าของแต่ละคนเก็บ flat ที่ `activity_participants.metadata['df_<n>']`; validate ที่ backend เสมอ: key ตรง `df_\d+`, ไม่ซ้ำ, label ไม่ว่าง, type อยู่ใน `input/dropdown/boolean/datetime`, dropdown ต้องมี options
- literal segment (`checkins`, `available`, `batch`, `records`) ต้องประกาศก่อน path param
- ในเทสต์ httpx ใหม่ `TestClient.delete()` ไม่รับ `json=` → ใช้ `client.request("DELETE", url, json=...)`
- helper ที่อ่าน participant ต้อง JOIN `students` เพื่อเอา `student_no` (ไม่มีคอลัมน์นี้ใน `activity_participants`)

**Correct pattern:**
```python
await conn.execute(
    "INSERT INTO activity_checkin_records (sheet_id, participant_id, is_present, checked_at, recorded_by) "
    "VALUES ($1,$2,$3,CURRENT_TIMESTAMP,$4) "
    "ON CONFLICT (sheet_id, participant_id) WHERE deleted_at IS NULL "
    "DO UPDATE SET is_present = EXCLUDED.is_present, checked_at = CURRENT_TIMESTAMP",
    sheet_id, participant_id, is_present, user_name)
```

**Verification:** ลบแผ่นเช็คชื่อแล้วสร้างใหม่ด้วยคนเดิมต้องไม่ชน unique; batch ที่ส่งเฉพาะ `role_detail` ต้องไม่ล้าง metadata; สร้าง dynamic field ที่ key ผิดรูปแบบต้องได้ 400; export ต้องใช้ label ของ dynamic field เป็น header

## Datetime values in exports

<!-- origin: L2874 sha:9ae2d3de30e9 -->

**Trigger:** แสดงหรือ export ค่าที่ผู้ใช้กรอกจาก `datetime-local` หรือฟิลด์ชนิด `datetime`

**Rule:**
- ค่าถูกเก็บเป็นสตริง ISO ตามที่ input ส่งมา (`"2026-10-01T13:00"`) — การแปลงเป็นรูปแบบคนอ่านเป็นความรับผิดชอบตอน **อ่าน** ไม่ใช่ตอนเขียน
- ตัดสินว่าจะแปลงจาก **declared type** (`dynamic_fields[].type == "datetime"` หรือคีย์ `check_in_time`) เท่านั้น ห้ามเดาจากรูปร่างค่า เพราะฟิลด์ `input` ก็พิมพ์ `2026-10-01` ได้
- naive datetime ในระบบนี้คือเวลานาฬิกาไทยอยู่แล้ว ⇒ เลื่อน timezone เฉพาะเมื่อ `dt.tzinfo is not None`; ห้าม `.astimezone()` กับค่า naive (13:00 จะกลายเป็น 06:00)
- วันที่ล้วนต้องแยกด้วย `_is_date_only` ก่อน แล้วค่อยจัดรูปแบบ Buddhist date — ห้ามเติม `00:00 น.` ให้ค่าที่ผู้ใช้กรอกแค่วันที่
- ค่าที่ parse ไม่ได้ (`"หลังเลิกเรียน"`, `""`, `None`) ต้องคืนค่าเดิม ห้ามกลืนเป็นค่าว่าง
- ใช้โมดูลกลาง `backend/services/activity/thai_date.py` และเรียกจากทั้ง export เดี่ยวและ export รวม

**Correct pattern:**
```python
if (dynamic_types or {}).get(field) == "datetime" or field == "check_in_time":
    return format_thai_datetime(value)
return value
```

**Verification:** เทสต์ต้องมีทั้งเคส field type `datetime` ที่ได้ "1 ตุลาคม 2569 13:00 น." และ field type `input` ที่ค่าเป็น ISO เหมือนกันแต่ **ต้องไม่ถูกแปลง**; ค่า `+00:00`/`Z` ต้องเลื่อนเป็น +7; `"หลังเลิกเรียน"` ต้องคงเดิม

## Combined export reads per-activity records

<!-- origin: L2905 sha:70ca05eef9d8 -->

**Trigger:** แก้ export รวมหลายกิจกรรมหรือโครงสร้าง region ที่ยุบคนข้ามกิจกรรม

**Rule:**
- `build_regions` เก็บ record แรกที่เจอต่อ `student_id` เท่านั้น เพราะคนเดียวมีหลาย record (หนึ่งต่อกิจกรรม) — โครงสร้างที่ได้จึง **ดูเหมือน** มีข้อมูลครบทุกกิจกรรมแต่จริง ๆ มีของกิจกรรมเดียว
- ต้อง join กลับกับ record รายกิจกรรมแล้วแนบ `person["records_by_activity"] = {activity_id: record}` ก่อนเรนเดอร์คอลัมน์
- คอลัมน์ที่ผูกกับกิจกรรมต้องอ่านจาก record ของกิจกรรมนั้น ไม่ใช่ record ที่ติดมากับ region
- เทสต์ต้อง seed ค่าต่างกันจริงในสองกิจกรรม (เช่น 08:30 กับ 20:00) ไม่งั้นโค้ดผิดก็ผ่าน

**Correct pattern:**
```python
record = (person.get("records_by_activity") or {}).get(entry["activity_id"], person)
```

**Verification:** export รวมสองกิจกรรมที่ตั้ง `df_1` ต่างกัน → คอลัมน์ของกิจกรรม B ต้องแสดงค่าของ B; คนที่ไม่เป็นสมาชิกกิจกรรมหนึ่งต้องได้ช่องว่างเฉพาะกิจกรรมนั้น

## Venn diagram geometry

<!-- origin: L2917 sha:b8ee0178aa13 -->

**Trigger:** แก้พิกัด SVG จำนวนวง หรือการจับคู่ region กับ mask

**Rule:**
- พิกัดป้ายของ region ที่เกิดจากวงกลมตัดกันไม่มีจุดกึ่งกลางจาก DOM → ต้องฮาร์ดโค้ดและพิสูจน์ด้วยคณิตศาสตร์ ไม่ใช่ดูจากภาพ
- แยกเรขาคณิตเป็นโมดูลบริสุทธิ์ `frontend/src/utils/activityDiagram.ts` เพื่อเทสต์ได้โดยไม่ mount
- เทสต์ต้องยืนยันว่าจุด anchor ของ mask อยู่ในวงตามบิตของ mask เท่านั้น, mask ของ N=2/N=3 มีครบ 3/7 region, วงทุกวงอยู่ใน canvas และวงทับกันจริง (`0 < ระยะห่าง < 2r`) — สามเหลี่ยมด้านยาวทำให้ region กลางว่างทางเรขาคณิต
- บิตต้องคิดจากกิจกรรมที่เรียงตาม id ทั้งสองฝั่ง (backend `sets.build_regions` กับ `regionMask`); บิตที่สาม = 4 ไม่ใช่ 3
- คลาส Tailwind ที่วาด SVG (`fill-*`/`stroke-*`) ต้องเป็น literal ในไฟล์ ไม่ใช่สตริงประกอบ และควร grep ไฟล์ CSS ที่ build แล้ว

**Correct pattern:**
```ts
const inside = (p, c, r) => Math.hypot(p[0] - c[0], p[1] - c[1]) < r
expect(centers.map(c => inside(point, c, r) ? 1 : 0))
  .toEqual(centers.map((_, i) => ((mask >> i) & 1) ? 1 : 0))
```

**Verification:** `npm run test:unit` ต้องผ่านชุด diagram; เปลี่ยนพิกัดให้ป้ายออกนอกวงแล้วเทสต์ต้องแดง; ตรวจว่า `fill-brand-700` ถูกคอมไพล์จริงใน CSS

## Activities are a roster ledger, not a registration system

<!-- origin: L4234 sha:6ae6f2961632 -->
<!-- origin: L4270 sha:74df617c47a6 -->
<!-- origin: L4308 sha:6999cc34d18a -->
<!-- origin: L4629 sha:7fe687c0e274 -->

**Trigger:** มีข้อเสนอให้เพิ่มความจุ คิวสำรอง บัตร QR ลิงก์แชร์สาธารณะ หรือวันปิดรับสมัคร; หรืออ่านโค้ด/สคีมาที่เจอคอลัมน์เหล่านี้

**Rule:**
- กิจกรรมของระบบนี้คือ **ทะเบียนบันทึกผู้เข้าร่วม** — ครู/ผู้ดูแลห้องเป็นคนใส่รายชื่อ ไม่มีผู้เรียนกดสมัครเอง ⇒ "เต็ม", "คิว", "เดดไลน์", "ลิงก์ให้ผู้ปกครองสมัคร" ไม่มีความหมายในโดเมนนี้
- สถานะปัจจุบัน: ฟีเจอร์ `capacity`/`waitlist`/`QR`/`share link` ถูกถอนออกจากโค้ดแล้ว (service, router, frontend, test) — ห้ามนำกลับโดยไม่ตอบก่อนว่าใครสร้างข้อมูลและใครได้ประโยชน์
- คอลัมน์ `activities.capacity`/`registration_deadline`/`share_token` และ `activity_participants.queue_position` ยังอยู่ใน DB ตามนโยบาย migration แบบ additive — ห้าม DROP และห้าม SELECT/INSERT ใหม่; อย่าตีความว่ามีฟีเจอร์นี้เพราะเห็นคอลัมน์
- สิ่งที่เหลือและตรงโดเมน: `category`, `metadata.required_fields`, `checked_in_at`/`checked_in_by`, `status` 3 ค่า (`confirmed`/`cancelled`/`attended`)
- `checked_in_at`/`checked_in_by` ต้องถูกเขียนใน **ทุก** เส้นทางที่เปลี่ยนเป็น `attended` (PATCH ผู้เข้าร่วม, batch, และ path QR ในอนาคต) — ไม่งั้นรายงานมี "มาแล้วแต่ไม่มีเวลา"
- ถ้าจำเป็นต้อง reintroduce ความจุจริง ๆ: นับ+จองใต้ `FOR UPDATE` ของแถว `activities`, ประกาศ `SEATED_STATUSES` ครั้งเดียว, ทุกทางที่ปล่อยที่นั่งผ่านฟังก์ชันเลื่อนคิวตัวเดียว, revive ต้องเขียน `queue_position` ด้วย, ลดความจุต่ำกว่าคนยืนยันแล้ว = 400 ไม่ใช่เด้งคนเงียบ ๆ, `capacity=0` ทาง PATCH = ยกเลิกเพดาน
- ถ้าจำเป็นต้อง reintroduce QR: token ต้องผูกทั้ง `activity_id` และ `participant_id`, ใช้ `hmac.compare_digest`, สแกนซ้ำ = 200 + `already_checked_in` และไม่ทับเวลาครั้งแรก
- ถ้าจำเป็นต้อง reintroduce ลิงก์แชร์: token เก็บใน DB เพื่อเพิกถอนรายใบได้, `POST /share` idempotent, หน้าสาธารณะห้ามมี PII และใส่ `Cache-Control: no-store`, ห้ามเขียน token ลง `audit_logs`
- route สาธารณะที่ไม่มีผู้ใช้จริงคือพื้นที่โจมตีฟรี — ลบดีกว่าใส่ rate limit

**Correct pattern:** ก่อนยกฟีเจอร์จากระบบอื่น ให้ถามว่า "ใครเป็นคนกดสร้างข้อมูลนี้" — ถ้าเป็นคนละคนกับระบบเรา กลไกมักผิดทั้งชุด; ระบบ ledger ไม่ต้องมีความจุ

**Verification:** `grep -rn "capacity\|waitlist\|queue_position\|registration_deadline\|share_token\|shared/activity" backend frontend/src docs` ต้องเหลือเฉพาะ migration/ประวัติ; `test_route_auth_audit.py` นับ 167 route และ `PUBLIC_ROUTES` ไม่มี activity; เทสต์กิจกรรมเดิมผ่านโดยไม่อ้างคอลัมน์ที่หยุดใช้
