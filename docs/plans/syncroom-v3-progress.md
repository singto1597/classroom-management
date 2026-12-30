# SyncRoom v3 · Phase 00 — ผลตรวจระบบจริง, Baseline, ตาราง Coverage 01–67 และแผนยกเครื่อง UI ทั้งระบบ

> **สถานะปัจจุบัน:** ✅ **จบครบทุกเฟสแล้ว (Phase 00, 01, 02, 03, 04, 05, 06A, 06B, 06C และ Phase 07)** (เก็บงานค้างเดิมของเจ้าของใน `.agents/skills/*`, `CLAUDE.md`, `docs/domains/deploy-ops/*` ไว้ครบถ้วนไม่ถูกแตะต้อง)
> **อ้างอิง:** `~/reports/Classroom-ReUI_2/SyncRoom-AGY.md`, `SyncRoom-Audit.md`, `SyncRoom-Full-v3.html` · Baseline commit `0d50117` (v9.14.0)

---

## 1. Baseline ชุดทดสอบและผลวัดหน้าจอก่อนแก้ไข (commit `0d50117`)

### 1.1 ชุดทดสอบและเครื่องมือตรวจสอบใน repo

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 311 ไฟล์ 0 errors/warnings · `eslint` ผ่าน · `lint:thai` 295 ไฟล์ · `lint:colors` 297 ไฟล์ · `lint:palette` 297 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ ผ่าน **69 ไฟล์ · 732 tests** |
| Frontend Build | `cd frontend && npm run build-only` | ✅ ผ่าน (8.48s · 440 modules) |
| Backend Baseline (`test_student.py`) | `docker compose -f docker-compose.test.yml run --rm test_runner ... /app/tests/test_student.py` | ✅ ผ่าน **82 tests** (0 failed) |
| Discord Bot Unit Tests | `docker image inspect classroom-classroom-bot:latest` | ⏸️ ไม่มี image `classroom-classroom-bot:latest` ในเครื่อง (ยังไม่ได้ build) |
| Tap-target script (`check-tap-targets.mjs`) | `npm run test:tap` | ⏸️ ต้องรัน preview server + `e2e/.auth/session.json` จาก `docker-compose.e2e.yml` (ยังไม่ได้รัน E2E stack) |

### 1.2 ผลวัดหน้าจอบน Chromium จริงก่อนแก้ไข (Playwright `vite preview`, 390×844 และ 1366×768)

> หลักฐานไม่เปิดเผยข้อมูลส่วนตัว: ใช้ route-intercepted fixture ข้อมูลทดสอบในหน่วยความจำเท่านั้น ไม่แตะฐานข้อมูลหรือบริการจริง

| หน้าจอ | 390 px `overflow` | 390 px `h1` (กว้าง × สูง) | 1366 px `h1` (กว้าง × สูง) | `--brand` ปัจจุบัน | ข้อค้นพบจริง |
|---|---:|---|---|---|---|
| `/students` | 0 px | **12 × 311 px** 🔴 | 664 × 36 px | `#1d4ed8` | **ยืนยันบั๊กหัวเรื่องหดเหลือ 1 ตัวอักษร/บรรทัด** (ตรง Audit ข้อ 13 เป๊ะ!) |
| `/schedules` | 0 px | **14 × 280 px** 🔴 | 666 × 36 px | `#1d4ed8` | **ยืนยันบั๊กหัวเรื่องหดสูง 280 px** (ตรง Audit ข้อ 20 เป๊ะ!) |
| `/tasks` | 0 px | 247 × 31 px | 899 × 36 px | `#1d4ed8` | ยังเป็นสีน้ำเงิน `#1d4ed8` |
| `/roadmap` | 0 px | 362 × 31 px | 1014 × 36 px | `#1d4ed8` | ใช้ชื่อเดิม `แผนผังห้องเรียน` + ปน `page-card` |
| `/finance/documents` | 0 px | 248 × 31 px | 900 × 36 px | `#1d4ed8` | ยังใช้ UI รุ่นเก่า (`page-card` + Bootstrap Icons) |
| `/dashboard`, `/activities`, `/finance` | 0 px | รอ API fixture ครบ | — | `#1d4ed8` | ต้องเพิ่ม fixture mock ให้ตรงสัญญา endpoint ในรอบตรวจ Phase 02/07 |

**สาเหตุรากของบั๊กหัวเรื่องหด (390 px):** ใน `frontend/src/components/ui/PageIntro.vue` ใช้ `<header class="sr-title">` (`display: flex; flex-wrap: wrap`) คู่กับ `<div class="min-w-0 flex-1">` (`flex-basis: 0%`) เมื่อ `#actions` มีหลายปุ่ม CSS flexbox ไม่ยอมขึ้นบรรทัดใหม่เพราะ `0% + actions <= container` จึงบีบหัวเรื่อง `<h1>` เหลือ 12–14 px ทุกหน้าที่มีหลายปุ่ม!

---

## 2. สรุปสถานะ UI ทั้งระบบก่อน Refactor ("Refactor all of UI")

| กลุ่มไฟล์ | จำนวนทั้งหมด | `v2-sr` (ใช้ `sr-*` แต่ยังเป็นสีน้ำเงิน `#1D4ED8`) | `mixed` (ปน `sr-*` + `page-card`) | `legacy` (ยังเป็น Academic Ledger `page-card` + Bootstrap Icons) |
|---|---:|---:|---:|---:|
| Views (`frontend/src/views/**/*.vue`) | **64** *(ใช้งานจริง 62 + ไฟล์เก่าไม่ได้ mount 2: `AuthCallback.vue`, `TransactionHistory.vue`)* | **14** (22%) | **4** (6%) | **46** (72%) |
| Component ที่ mount เป็น route (`DiscordConnectGuide.vue`) | **1** | 0 | 0 | **1** |
| Shared UI & Feature Components (`frontend/src/components/`) | **76** (`ui` 14 · `syncroom` 9 · `finance` 35 · `activities` 11 · `settings` 2 · `notifications` 2 · `discord` 1 · `me` 1 · `pwa` 1) | 9 (`syncroom/*`) | 14 (`ui/*`) | 53 (feature components) |
| Layouts & Shell (`frontend/src/layouts/`) | **7** (`MainLayout`, `GlobalLayout`, `shell/*`) | 6 | 1 (`GlobalLayout`) | 0 |

### ช่องว่างด้าน Design System ที่ต้องยกเครื่องใน Phase 02+
1. **ระบบสีทั้งหมดยังเป็นน้ำเงิน `#1D4ED8` / `#EFF6FF`** (`tailwind.config.js`, `src/assets/main.css`, `src/constants/theme.ts`, `index.html`, `manifest.webmanifest`, `SrWalletArt.vue`, `SrCampusHero.vue`) → ต้องเปลี่ยนเป็นสีหลัก `#ba203b` / พื้นอ่อน `#fcecef` / `#981831` / `#efbdc7` และ focus ring `#477cb4` ตาม `SyncRoom-AGY.md` และ `SyncRoom-Full-v3.html`
2. **72% ของหน้าทั้งหมด (46 + 1 views) ยังใช้ UI รุ่นเก่า** (`page-card`, `btn-ghost-ui`, Bootstrap Icons ดิบ, ตารางกว้าง, หัวข้อไม่สม่ำเสมอกับ `sr-card` / `sr-columns` / `sr-list` / `sr-item` / `SrIcon`)
3. **4 หน้าปนกันระหว่างเก่ากับใหม่** (`Lobby.vue`, `AccountView.vue`, `RoadmapView.vue`, `StudentProfile.vue`)
4. **หัวหน้า (`PageIntro.vue`) หดเหลือ 12–14 px บนจอ 390 px** เมื่อมีปุ่มใน `#actions` มากกว่า 1 ปุ่ม

---

## 3. ตารางสิทธิ์ทุกบทบาทจริงในระบบ (RBAC Matrix)

แหล่งข้อมูลจริง: `backend/core/rbac.py` (`AVAILABLE_PERMISSIONS`, `require_member`, `require_permission`, `has_any_permission`) และ `backend/config/roles.json` (สิทธิ์ถูก copy เป็น snapshot ลง `students.permissions` JSONB ตอนกำหนดตำแหน่ง · `is_admin = TRUE` และ `SUPER_ADMIN_ID` bypass ทุก `require_permission` · `require_member` ไม่มี `is_admin` bypass และบังคับ `status = 'active' AND deleted_at IS NULL`)

| กลุ่มบทบาท (`class_role`) | VIEW_ALL_STUDENTS | MANAGE_STUDENTS | EXPORT_STUDENTS | HARD_DELETE_STUDENTS | MANAGE_FINANCE | MANAGE_CLASSROOM_SETTINGS | MANAGE_CLASSROOM_TASKS | MANAGE_ACTIVITIES | VIEW_AUDIT_LOGS |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `is_admin = TRUE` / `SUPER_ADMIN_ID` | ✅ (bypass) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `president` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `vice_president`, `secretary` | ✅ | ✅ | ✅ | — | ✅ | — | ✅ | ✅ | ✅ |
| `vice_academic` | ✅ | ✅ | ✅ | — | ✅ | ✅ | ✅ | ✅ | — |
| `vice_activity`, `vice_discipline`, `vice_reception`, `vice_pr`, `vice_sanitation` | ✅ | ✅ | ✅ | — | ✅ | — | ✅ | ✅ | — |
| `treasurer` (เหรัญญิก) | ✅ | — | ✅ | — | ✅ | — | ✅ | — | — |
| `staff_academic` | ✅ | — | — | — | — | ✅ | ✅ | ✅ | — |
| `staff_activity`, `staff_discipline`, `staff_reception`, `staff_pr`, `staff_sanitation` | ✅ | — | — | — | — | — | ✅ | ✅ | — |
| `student` (สมาชิกทั่วไป `active`) | — | — | — | — | — | — | — | — | — |
| `pending` / `inactive` / คนนอกห้อง | ⛔ ถูกกันตั้งแต่ `require_member` (403) | — | — | — | — | — | — | — | — |

---

## 4. ตารางจับคู่เลขตรวจรับ 01–67 และเส้นทางเพิ่มเติมใน repo

| ข้อ | ระดับ Audit | เส้นทางจริง | ไฟล์ Component | รุ่น UI ปัจจุบัน | ซ้ำ/Legacy | ผลตรวจระบบจริง (Phase 00) |
|---:|---|---|---|---|---|---|
| 01 | P2 | `/` | `views/Landing.vue` | `v2-sr` | — | แยกปุ่มเข้าสู่ระบบจริง ไม่มีห้องจำลอง · ต้องเปลี่ยนธีมสี v3 |
| 02 | P1 | `/login` | `views/auth/Login.vue` | `v2-sr` | — | เชื่อม OAuth จริง · ตรวจไอคอน/ออฟไลน์/ธีม v3 |
| 03 | P1 | `/auth/google/callback` | `views/auth/GoogleCallback.vue` | `legacy` | แยกไฟล์จาก `AuthCallback.vue` (ไม่ได้ mount) | ไม่มี timeout fallback · กรณีผูกบัญชีล้มเหลวปุ่มย้อนกลับชี้ `/login` แทน `/account` |
| 04 | P1 | `/auth/discord/callback` | `views/auth/DiscordCallback.vue` | `legacy` | เช่นเดียวกับ 03 | **ยืนยัน P1 จริง:** หน้า error มีปุ่ม "เพิ่มบอทลง Discord" (คนละงานกับเข้าสู่ระบบ) + ไม่มี timeout |
| 05 | P0 | `/lobby` | `views/Lobby.vue` | `mixed` | `/start` → `/lobby` | `auth.ts` แยก `activeRoomId` ต่อแท็บ + `MainLayout` remount ด้วย `:key="path::roomId"` + กัน `pending`/`inactive` · ต้อง refactor UI ให้เป็น v3 เต็มรูปแบบ |
| 06 | P1 | `/onboarding` | `views/auth/Onboarding.vue` | `legacy` | ใช้ร่วมกับข้อ 08 | เก็บค่าใน `form` แล้วค่อยส่ง API (ไม่แก้ store ระหว่างพิมพ์) · ต้อง refactor UI เป็น v3 |
| 07 | P1 | `/account` | `views/account/AccountView.vue` | `mixed` | — | แยกจากโปรไฟล์ห้องแล้ว · ต้อง refactor UI + สี v3 |
| 08 | P1 | `/account/profile` | `views/auth/Onboarding.vue` | `legacy` | ใช้ component เดียวกับ 06 | ยกเลิกไม่เขียนลง store (พฤติกรรมจริงถูกอยู่แล้ว) · refactor UI ร่วมกับ 06 |
| 09 | P1 | `/:pathMatch(.*)*` | `views/NotFound.vue` | `v2-sr` | — | ตรวจ detail views (`StudentProfile`, `EditTask`, `ActivityDetail`, `DocumentDetail`) ไม่ให้แสดงข้อมูลผิดคนเมื่อ 404 |
| 10 | P1 | `/dashboard` | `views/Dashboard.vue` | `v2-sr` | `/app` → `/dashboard` | โครง v2 แล้ว · ปรับธีม `#ba203b` + ตรวจลำดับข้อมูล/เช็กงาน |
| 11 | P2 | `/more` | `views/More.vue` | `v2-sr` | — | แยกหมวดและสิทธิ์แล้ว · ปรับสี v3 |
| 12 | P1 | `/me/activity` | `views/me/MyActivity.vue` | `legacy` | — | อ่าน API จริง · ยกเครื่อง UI เป็น v3 |
| 13 | P1 | `/students` | `views/students/StudentList.vue` | `v2-sr` | — | **ยืนยันบั๊กจริง 2 จุด:** (1) 390 px `h1` หดเหลือ `12×311 px` (2) ค้นตัวเลข `/^\d+$/` เช็กแค่ `student_no` ทำให้ค้นรหัสนักเรียน (เช่น `00123`) ไม่เจอ! |
| 14 | P1 | `/students/:id` (ตัวเอง) | `views/students/StudentProfile.vue` | `mixed` | ใช้ร่วมกับ 15 | ยกเครื่อง UI + พับรายละเอียดรอง + ชี้ทางแก้บัญชีชัดเจน |
| 15 | P0 | `/students/:id` (เพื่อน) | `views/students/StudentProfile.vue` | `mixed` | ใช้ร่วมกับ 14 | **ยืนยัน P0-FE:** BE mask PII แล้ว แต่ FE ยังสร้างการ์ดติดต่อ/ฉุกเฉิน/สุขภาพ/ที่อยู่ และพิมพ์ `🔒 ไม่มีสิทธิ์เข้าถึง` ดิบใน Line/IG |
| 16 | P0 | `/students/:id/edit` | `views/students/EditStudent.vue` | `legacy` | — | **ยืนยัน P0-BE+FE:** (1) `StudentService.update_student` ขาด Last-Admin Guard (2) FE ยัง render ฟอร์มเต็ม (พร้อม sentinel) เมื่อเพื่อนเข้า URL ตรง (3) `student_router.py` กลืน `ForbiddenError` เป็น 400 |
| 17 | P1 | `/students/add` | `views/students/AddStudent.vue` | `legacy` | — | **ยืนยัน P0-FE/P1:** (1) เข้า URL ตรงไม่มีสิทธิ์ยังแสดงฟอร์ม disabled (2) bulk import รองรับแค่ `,` และเงียบทิ้งแถวผิด/ไม่เช็กเลขซ้ำก่อนส่ง |
| 18 | P0 | `/students/export` | `views/students/ExportStudent.vue` | `legacy` | — | **ยืนยัน P0-FE:** ไม่มี `EXPORT_STUDENTS` gate บนหน้า สมาชิกทั่วไปเห็นช่องสุขภาพ/ติดต่อทั้งหมด (BE กัน 403 ตอนกดส่ง) |
| 19 | P2 | `/roadmap` | `views/roadmap/RoadmapView.vue` | `mixed` | — | ยังใช้ชื่อ `แผนผังห้องเรียน` / `Roadmap` · ปรับชื่อเป็น `หน้าที่ในห้อง` + ยกเครื่อง UI v3 + ตรวจ 320 px |
| 20 | P1 | `/schedules` | `views/schedules/ScheduleManager.vue` | `v2-sr` | — | **ยืนยันบั๊กจริง:** 390 px `h1` หดเหลือ `14×280 px` · มีตัวแก้รายคาบและนาฬิกาเวลาไทยแล้ว · ปรับสี v3 |
| 21 | P1 | `/tasks` | `views/tasks/TaskList.vue` | `v2-sr` | — | โครง v2 แล้ว · ปรับสี v3 + ตรวจ flow `?tab=notes` และงานส่วนตัว |
| 22 | P0 | `/tasks/add` | `views/tasks/AddTask.vue` | `legacy` | — | **ยืนยัน P0-FE:** (1) เข้า URL ตรงไม่มีสิทธิ์ยังแสดงฟอร์ม disabled (2) `noteValid` ยอมให้ส่งโน้ตว่างเปล่าได้ |
| 23 | P1 | `/tasks/:id/edit` | `views/tasks/EditTask.vue` | `legacy` | — | เข้า URL ตรงไม่มีสิทธิ์ยังยิง API และแสดงฟอร์ม disabled · ยกเครื่อง UI v3 |
| 24 | P1 | `/announcements` | `views/announcements/AnnouncementList.vue` | `v2-sr` | — | โครง v2 แล้ว · ปรับสี v3 |
| 25 | P1 | `/announcements/:id` | `views/announcements/AnnouncementDetail.vue` | `legacy` | — | ยกเครื่อง UI v3 + แก้หัวเรื่อง 390 px ผ่าน `PageIntro` |
| 26 | P1 | `/messages` | `views/actions/SendMessage.vue` | `legacy` | — | เข้า URL ตรงไม่มี `MANAGE_CLASSROOM_SETTINGS` ยังแสดงฟอร์ม disabled · ยกเครื่อง UI v3 |
| 27 | P1 | `/discord-connect` | `components/discord/DiscordConnectGuide.vue` | `legacy` | — | แสดงเลขที่ตายตัว `5` แทนเลขที่จริง + ไม่มีช่อง select-all เมื่อ clipboard ถูกปฏิเสธ · ยกเครื่อง UI v3 |
| 28 | P1 | `/settings/notifications` | `views/settings/NotificationSettings.vue` | `legacy` | — | `QuietHoursCard` ตรวจ `start === end` แล้ว · ยกเครื่อง UI v3 + พับสถานะตัวส่ง |
| 29 | P1 | `/settings/academic-periods` | `views/settings/AcademicPeriods.vue` | `legacy` | — | ตรวจวันย้อนกลับ/ปี พ.ศ. แล้ว · ยกเครื่อง UI v3 |
| 30 | P0 | `/settings/audit-logs` | `views/settings/AuditLogs.vue` | `legacy` | — | FE มี `StateBlock` เมื่อ `!canView`, BE บังคับ `VIEW_AUDIT_LOGS` + redaction · **ยืนยัน P0-BE:** `audit_router.py` ประกาศ `resolve_target_to_room_id` ก่อน `get_current_user` (เกิด 404/401 oracle) · ยกเครื่อง UI v3 |
| 31 | P1 | `/activities` | `views/activities/ActivityList.vue` | `v2-sr` | — | `totalHours` รวมกิจกรรมที่ยกเลิก/ยังไม่ยืนยัน + โหมดเทียบไม่ล้าง `selectedIds` เดิม · ปรับสี v3 |
| 32 | P0 | `/activities/:id` | `views/activities/ActivityDetail.vue` | `legacy` | — | **ยืนยัน P0-BE+FE:** BE mask เฉพาะ Type A แต่ยังส่ง `participant.metadata` ของเพื่อน และ FE เปิด `ParticipantInfoModal` ของเพื่อนทุกคนให้สมาชิกทั่วไป · ยกเครื่อง UI v3 |
| 33 | P1 | `/activities/create` | `views/activities/CreateActivity.vue` | `legacy` | ครอบ `ActivityForm.vue` | เข้า URL ตรงไม่มี `MANAGE_ACTIVITIES` ยังโหลดรายชื่อและแสดงฟอร์ม · ยกเครื่อง UI v3 |
| 34 | P1 | `/activities/:id/edit` | `views/activities/EditActivity.vue` | `legacy` | ครอบ `ActivityForm.vue` | เช่นเดียวกับ 33 · ยกเครื่อง UI v3 |
| 35 | P1 | `/activities/:id/manage` | `views/activities/ManageActivity.vue` | `legacy` | — | **ยืนยัน P1:** รายชื่อ/แผ่นเช็กชื่อ/ฟิลด์เพิ่มเติมวางต่อยาวไม่แยก 3 แท็บ + `handleAddStudents` ไม่ส่ง `base_hours` · ยกเครื่อง UI v3 |
| 36 | P1 | `/activities/compare` | `views/activities/CompareActivities.vue` | `legacy` | — | ยกเครื่อง UI v3 + ห่อป้ายชื่อ + ตรวจการล้นจอ |
| 37 | P0 | `/finance` | `views/finance/FinanceDashboard.vue` | `v2-sr` | — | อ่าน API จริงตามเดือน/ปี + แยกมุมมอง room/personal · **ยืนยัน P1 UX:** กล่องเตือนเกินงบยังวางนำหน้าการ์ดยอดเงินและปุ่มรับเงิน + ยังเป็นสีน้ำเงิน `#1d4ed8` |
| 38 | P0 | `/finance/my-debts` | `views/finance/MyDebts.vue` | `v2-sr` | — | แยกบิลของตนเองจากตารางลูกหนี้แล้ว · ปรับสี v3 |
| 39 | P1 | `/finance/collections` | `views/finance/CollectionList.vue` | `legacy` | — | ยกเครื่อง UI v3 + ตรวจเลือกรายชื่อทุกคน/ยอดรายคน |
| 40 | P0 | `/finance/collections/:id` | `views/finance/CollectionDetail.vue` | `legacy` | — | ยกเครื่อง UI v3 + ตรวจ lock `payment_id` / write-off |
| 41 | P0 | `/finance/individual-accounts` | `views/finance/IndividualAccounts.vue` | `legacy` | legacy `/finance/debtors`, `/finance/credits` → redirect | BE ใช้ `require_member` (นโยบายโปร่งใสของห้อง), FE prune `selectedIds` เมื่อกรองแล้ว · ยกเครื่อง UI v3 (พับกล่องสรุป 5 กล่อง) |
| 42 | P0 | `/finance/individual-accounts/:studentId` | `views/finance/IndividualAccountDetail.vue` | `legacy` | — | ยกเครื่อง UI v3 + ตรวจ flow เครดิต/บิล |
| 43 | P0 | `/finance/individual-accounts/:studentId/statement` | `views/finance/StudentStatement.vue` | `legacy` | — | ยกเครื่อง UI v3 + ตรวจตัวกรองวันที่ |
| 44 | P0 | `/finance/payment-history` | `views/finance/PaymentHistory.vue` | `legacy` | — | ยกเครื่อง UI v3 + ตรวจ void & evidence |
| 45 | P2 | `/finance/transactions` | redirect → `/finance/documents` | `legacy` (unused `TransactionHistory.vue`) | คง redirect เดิมไม่วน | ตรวจไม่ให้มีลิงก์ใหม่ชี้มาที่ legacy |
| 46 | P0 | `/finance/transactions/add` | `views/finance/AddTransaction.vue` | `legacy` | — | **ยืนยัน P0-FE:** ไม่มี `canManageFinance` gate บนหน้าเลย + ไม่ตรวจยอดกระเป๋าต้นทางก่อนยิง + ข้อความแจ้งเตือนไม่เป็นทางการ (`ห๊ะ!`/`พัง!`) · ยกเครื่อง UI v3 |
| 47 | P1 | `/finance/expense-vouchers` | `views/finance/ExpenseVoucherList.vue` | `legacy` | — | ยกเครื่อง UI v3 |
| 48 | P0 | `/finance/expense-vouchers/new` | `views/finance/ExpenseVoucherCreate.vue` | `v2-sr` | — | มี `!canManageFinance` `StateBlock` และ idempotency key แล้ว · ปรับสี v3 + ตรวจ multi-wallet |
| 49 | P1 | `/finance/expense-vouchers/:id` | `views/finance/ExpenseVoucherDetail.vue` | `legacy` | — | ยกเครื่อง UI v3 + แก้หัวเรื่อง 390 px |
| 50 | P1 | `/finance/income-batches` | `views/finance/IncomeBatchList.vue` | `legacy` | — | ยกเครื่อง UI v3 |
| 51 | P0 | `/finance/income-batches/new` | `views/finance/IncomeBatchCreate.vue` | `v2-sr` | — | มี `!canManageFinance` `StateBlock` แล้ว · ปรับสี v3 |
| 52 | P1 | `/finance/income-batches/:id` | `views/finance/IncomeBatchDetail.vue` | `legacy` | — | ยกเครื่อง UI v3 + แก้หัวเรื่อง 390 px |
| 53 | P1 | `/finance/documents` | `views/finance/DocumentRegistry.vue` | `legacy` | legacy `/finance/receipts` → redirect | ล้าง selection เมื่อเปลี่ยนตัวกรองแล้ว · ยกเครื่อง UI v3 |
| 54 | P0 | `/finance/documents/:docType/:docId` | `views/finance/DocumentDetail.vue` | `legacy` | — | ยกเครื่อง UI v3 + ตรวจ docType+docId & void |
| 55 | P1 | `/finance/documents/by-no/:docNo` | `views/finance/LegacyReceiptRedirect.vue` | `legacy` | legacy `/finance/receipts/:receiptNo` | ยกเครื่อง UI v3 + ตรวจ 404 |
| 56 | P0 | `/finance/fines` | `views/finance/FineList.vue` | `legacy` | — | BE มี guard กัน self-approval (`waivers.py:232`, `refunds.py:207`) · ยกเครื่อง UI v3 |
| 57 | P0 | `/finance/fines/:id` | `views/finance/FineDetail.vue` | `legacy` | — | ยกเครื่อง UI v3 + ตรวจจ่ายเฉพาะค่าปรับ |
| 58 | P0 | `/finance/custody` | `views/finance/CustodyList.vue` | `legacy` | — | ยกเครื่อง UI v3 |
| 59 | P1 | `/finance/budgets` | `views/finance/BudgetList.vue` | `legacy` | — | รองรับ `?over=1` + guard race แล้ว · ยกเครื่อง UI v3 |
| 60 | P1 | `/finance/aging` | `views/finance/ReceivablesAging.vue` | `legacy` | — | ยกเครื่อง UI v3 |
| 61 | P0 | `/finance/statements` | `views/finance/FinancialStatements.vue` | `legacy` | — | BE คำนวณจากสมุดบัญชีจริง · ยกเครื่อง UI v3 |
| 62 | P1 | `/finance/acknowledgements` | `views/finance/AckList.vue` | `legacy` | — | ยกเครื่อง UI v3 |
| 63 | P0 | `/finance/acknowledgements/:receiptNo` | `views/finance/AckDetail.vue` | `legacy` | — | ยกเครื่อง UI v3 |
| 64 | P1 | `/finance/monthly-reports` | `views/finance/MonthlyReportList.vue` | `legacy` | — | ยกเครื่อง UI v3 |
| 65 | P0 | `/finance/monthly-reports/new` | `views/finance/MonthlyReportWizard.vue` | `legacy` | ใช้ร่วมกับ 66 | **ยืนยัน P0-FE:** โหมด `isNewMode` ไม่มี `canManageFinance` gate เปิดฟอร์มสร้างรายงานให้สมาชิกทั่วไป · ยกเครื่อง UI v3 |
| 66 | P0 | `/finance/monthly-reports/:id` | `views/finance/MonthlyReportWizard.vue` | `legacy` | ใช้ร่วมกับ 65 | ยกเครื่อง UI v3 + ตรวจ focus/variance/ปิดงบ |
| 67 | P1 | `/finance/settings` | `views/finance/FinanceSettings.vue` | `legacy` | — | ยกเครื่อง UI v3 + พับหมวดรอง |

**เส้นทางเพิ่มเติม/Legacy Redirects ใน `router/routes.ts` (คงไว้ครบ):**
`/start` → `/lobby` · `/app` → `/dashboard` · `/finance/transactions` → `/finance/documents` · `/finance/debtors` → `/finance/individual-accounts?status=outstanding` · `/finance/credits` → `/finance/individual-accounts?status=credit` · `/finance/receipts` → `/finance/documents` · `/finance/receipts/:receiptNo` → `LegacyReceiptRedirect.vue`

---

## 5. รายการ P0 ที่ยืนยันว่าเกิดจริงใน Production (แยกจากบั๊กเฉพาะ HTML พรีวิว)

| รหัส | ฝั่ง | ไฟล์จริง | วิธีทำซ้ำและผลที่เกิดจริง |
|---|---|---|---|
| **P0-01** | Backend | `backend/services/student/students.py` (`update_student`) | ผู้ดูแลคนสุดท้ายของห้องส่ง `PATCH /api/classroom/{room_id}/students/{admin_no}?target_type=room` ด้วย `{"is_admin": false}` หรือ `{"status": "inactive"}` → อัปเดตสำเร็จทำให้ห้องเหลือผู้ดูแล 0 คน (`update_status`/`delete_student` มี guard แต่ `update_student` ไม่มี) |
| **P0-02** | Backend | `backend/routers/student_router.py` | สมาชิกที่ไม่มี `MANAGE_STUDENTS` เรียก `POST /{id}/students` หรือ `/students/bulk` หรือคนนอกเรียก `GET /{id}/search` → ได้ HTTP **400** แทน **403** เพราะไม่ได้ดัก `ForbiddenError` ก่อน `except Exception` |
| **P0-03** | Backend | `backend/routers/audit_router.py` | ส่ง `GET /api/classroom/999999/audit-logs` โดยไม่มี JWT → ได้ **404** แทน **401** (room enumeration oracle) เพราะประกาศ `resolve_target_to_room_id` ก่อน `get_current_user` |
| **P0-04** | Backend + FE | `backend/services/activity/base.py`, `activities.py`, `backend/models/activity_schemas.py`, `frontend/src/views/activities/ActivityDetail.vue`, `ParticipantRosterList.vue` | สมาชิกทั่วไปเปิด `/activities/:id` → API ยังส่ง `participant.metadata` (Type B / custom fields) ของเพื่อน และ FE เปิด `ParticipantInfoModal` ของเพื่อนทุกคนได้ (ข้อ 32) |
| **P0-05** | Frontend | `frontend/src/views/students/StudentProfile.vue` | สมาชิกทั่วไปเปิด `/students/{friend_no}` → FE ยังสร้างการ์ดติดต่อ ฉุกเฉิน สุขภาพ และที่อยู่ครบทุกกล่อง และแสดงสตริง `🔒 ไม่มีสิทธิ์เข้าถึง` ดิบในช่อง Line ID / IG (ข้อ 15) |
| **P0-06** | Frontend | `ExportStudent.vue`, `AddTransaction.vue`, `MonthlyReportWizard.vue` (`isNewMode`), `EditStudent.vue`, `AddStudent.vue`, `AddTask.vue`, `EditTask.vue`, `SendMessage.vue`, `ActivityForm.vue` | สมาชิกทั่วไปเปิด URL ตรงของหน้าเขียน/ส่งออก → ยังเห็นฟอร์มเต็ม (หรือฟอร์ม disabled / ช่องสุขภาพที่เลือกส่งออกได้) แทน `StateBlock` ไม่มีสิทธิ์พร้อมทางกลับ (ข้อ 16, 17, 18, 22, 23, 26, 33, 34, 46, 65) |
| **P0-07** | Frontend | `frontend/src/views/tasks/AddTask.vue` | ผู้ดูแลสลับไปแท็บโน้ตแล้วไม่กรอกทั้ง `bring_items` และ `announcement` → `noteValid` ยังเป็น `true` ยอมให้ส่งโน้ตว่างเปล่า (ข้อ 22) |
| **P0-08** | Frontend (Layout/UX) | `frontend/src/components/ui/PageIntro.vue` | เปิด `/students` หรือ `/schedules` ที่ความกว้าง 390 px → `h1` ถูกบีบเหลือ **12×311 px** และ **14×280 px** (ข้อ 13, 20, 25, 49, 52) |
| **P0-09** | Frontend (Data/Search) | `frontend/src/views/students/StudentList.vue` | พิมพ์รหัสนักเรียนที่เป็นตัวเลข (เช่น `00123` หรือ `66001`) ในช่องค้นหา → ไม่พบผลลัพธ์เพราะเงื่อนไข `/^\d+$/` เช็กเฉพาะ `String(s.student_no) === q` (ข้อ 13) |

**สิ่งที่ตรวจแล้วว่าใน Production ถูกต้องอยู่แล้ว (ไม่ควรทำลาย logic เดิม):**
- การสลับห้องแยก `activeRoomId` ต่อแท็บ (`sessionStorage`) + `<RouterView :key="path::roomId">` (ข้อ 05)
- `Onboarding.vue` เก็บใน `form` ก่อนส่ง API ไม่เขียนลง `authStore` ระหว่างพิมพ์ (ข้อ 06, 08)
- Backend PII masking ใน `core/privacy.py` สำหรับ `get_student_profile` และ `search_students` (ข้อ 15)
- Backend self-approval guard ใน `waivers.py` และ `refunds.py` (ข้อ 56)
- `IndividualAccounts.vue` และ `DocumentRegistry.vue` ล้าง/prune รายการที่เลือกเมื่อเปลี่ยนตัวกรอง (ข้อ 41, 53)
- Backend double-entry ledger, integer satang allocation, idempotency keys และ financial statements จริง (ข้อ 37–66)

---

## 6. ประเด็นที่ยังตรวจไม่ได้ใน Phase 00

1. **Discord Bot unit tests:** ไม่มี Docker image `classroom-classroom-bot:latest` ในเครื่อง (ต้อง build ก่อนถ้าจะทดสอบบอท)
2. **Backend full suite ทุกไฟล์ (60+ ไฟล์):** Phase 00 รัน `test_student.py` (82 passed) เป็น smoke baseline — จะรันชุดเฉพาะโมดูลในแต่ละเฟสและชุดเต็มใน Phase 07
3. **Playwright E2E กับ Backend จริง + `check-tap-targets.mjs`:** ต้องสตาร์ต `docker-compose.e2e.yml` และ seed `e2e/.auth/session.json` — จะรันตรวจครบใน Phase 02 / Phase 07
4. **อุปกรณ์จริง / Safari iOS / การพิมพ์ PDF ผ่าน Gotenberg:** ยังไม่ได้ตรวจใน Phase 00

---

## 7. รายงานผล Phase 01 — สิทธิ์ ความเป็นส่วนตัว และการเลือกข้อมูล (✅ เสร็จสมบูรณ์)

**เลขตรวจรับที่ดำเนินการ:** ข้อ 05, 09, 13–18, 22–23, 26, 30–35, 46, 65 (ตรวจซ้ำและปิด P0-01 ถึง P0-07 และ P0-09 ครบทุกจุด พร้อมตรวจสิทธิ์ข้ามห้อง/API เงิน 37–67)

### 7.1 ไฟล์จริงที่แก้ไขและเพิ่มใหม่

**Backend:**
- `backend/services/student/students.py` — เพิ่ม Last-Admin Guard (`SELECT ... FOR UPDATE`) ใน `update_student` ห้ามปลด `is_admin` หรือเปลี่ยน `status` ของผู้ดูแลคนสุดท้ายของห้อง และกัน `MANAGE_STUDENTS` ที่ไม่ใช่ admin เปลี่ยนสถานะตัวเอง/ผู้ดูแลห้อง
- `backend/routers/student_router.py` — จับ `ForbiddenError` → HTTP **403** ใน `add_student`, `bulk_add_students`, `get_my_profile`, `search_students` (เดิมกลืนเป็น 400) และแยก `ValidationError` → 400 ใน `export_students`
- `backend/routers/classroom_sync_router.py` — เพิ่ม `except ForbiddenError` → HTTP **403** ให้ 7 endpoints งาน (`add_task`, `get_tasks`, `get_deleted_tasks`, `get_task_by_id`, `edit_task`, `mark_task_done`, `restore_task` เดิมหลุดเป็น 500 เมื่อคนนอกเรียก)
- `backend/routers/{audit_router,academic_router,action_router,announcement_router,bookmark_router,classroom_sync_router,home_router,notification_router}.py`, `backend/routers/activity/{activities,checkins,export,participants}.py`, `backend/routers/finance/{attachments,payment_history}.py` — ย้าย `Depends(get_current_user)` มาก่อน `Depends(resolve_target_to_room_id)` ครบทั้งระบบ (เหลือ 0 oracle; ยิงห้องไม่มีอยู่จริงแบบไม่ล็อกอินได้ **401** ไม่ใช่ 404)
- `backend/models/activity_schemas.py`, `backend/services/activity/{base,activities,checkins}.py` — ตัด `participant.metadata = {}` ของเพื่อนออกจาก response สำหรับสมาชิกทั่วไป, mask Type A PII ใน `list_available_students` (ปิดรูรั่ว PII ที่เดิมไม่ mask), และเพิ่ม `user_id` ใน `ActivityParticipantResponse`
- `backend/tests/test_phase01_rbac_privacy.py` — เพิ่ม integration regression tests 16 เคส (Last-Admin Guard + DB verification, 403 mapping, 401 auth-first oracle 9 routes, activity PII & metadata stripping, cross-room tasks 403)

**Frontend:**
- `frontend/src/types/activity.ts`, `frontend/src/components/activities/ParticipantRosterList.vue`, `frontend/src/views/activities/ActivityDetail.vue` — จำกัดการเปิด `ParticipantInfoModal` ของสมาชิกทั่วไปให้เปิดดูได้เฉพาะแถวของตนเองเท่านั้น (ซ่อนปุ่มดูข้อมูลของเพื่อนทั้งเดสก์ท็อปและมือถือ)
- `frontend/src/views/students/StudentProfile.vue` — ซ่อนการ์ดติดต่อ ฉุกเฉิน สุขภาพ และที่อยู่ทั้งหมดเมื่อไม่มีสิทธิ์ดูข้อมูลส่วนตัวของเพื่อน, ไม่พิมพ์ sentinel ดิบ, แยก 404 เป็น `StateBlock` ในหน้า
- `frontend/src/views/students/StudentList.vue` — แก้การค้นหาด้วยตัวเลขให้จับคู่ทั้ง `student_no` และ `student_id` (และรวมชื่อภาษาอังกฤษ)
- Direct-URL Permission Gates (`StateBlock` + งดยิง API ที่ไม่มีสิทธิ์): `ExportStudent.vue`, `EditStudent.vue`, `AddStudent.vue`, `AddTask.vue` (+ แก้ `noteValid` ห้ามส่งโน้ตว่างเปล่า), `EditTask.vue` (+ 404 `StateBlock`), `SendMessage.vue`, `ActivityForm.vue`, `EditActivity.vue`, `ManageActivity.vue`, `AddTransaction.vue` (+ เช็กยอดกระเป๋าต้นทางและปรับข้อความสุภาพ), `MonthlyReportWizard.vue` (`isNewMode`)
- `frontend/src/views/__tests__/phase01PermissionsPrivacy.spec.ts` — เพิ่ม unit regression tests 13 เคสครอบคลุมทุกหน้าและสิทธิ์ข้างต้น

### 7.2 คำสั่งและผลทดสอบ (หลังแก้ไข)

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Backend Pytest (9 ไฟล์รวม Phase 01) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_phase01_rbac_privacy.py /app/tests/test_student.py /app/tests/test_student_http.py /app/tests/test_activity.py /app/tests/test_activity_checkin.py /app/tests/test_activity_meta.py /app/tests/test_audit_logs_api.py /app/tests/test_classroom_sync.py /app/tests/test_classroom_sync_extended.py"` | ✅ **277 passed**, 0 failed |
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 312 ไฟล์ · `eslint` · `lint:thai` 296 ไฟล์ · `lint:colors` 298 ไฟล์ · `lint:palette` 298 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ **70 ไฟล์ · 745 tests passed**, 0 failed |
| Frontend Build | `cd frontend && npm run build-only` | ✅ ผ่าน (10.33s) |

### 7.3 ประเด็นที่ยังตรวจไม่ได้ใน Phase 01 และงานถัดไป
- **ยังไม่ได้ตรวจในเฟสนี้:** Discord Bot unit tests (ยังไม่ได้ build image), Backend full suite ที่เหลือ (finance/notification/etc.), และ Playwright E2E กับ Backend จริง — จะตรวจครบใน Phase 07

---

## 8. รายงานผล Phase 02 — ระบบสี ฟอนต์ ปุ่ม หัวหน้า เมนู แท็บ แผ่น กล่องโต้ตอบ ตาราง และแบบฟอร์ม (✅ เสร็จสมบูรณ์)

**ขอบเขตและเลขตรวจรับที่ดำเนินการ:** รากฐาน Design System SyncRoom v3 ทั้งระบบ (ปิด **P0-08** หัวเรื่องหด 390 px, ปรับลำดับกล่องเตือนงบข้อ 37, ยกเครื่องหน้าทะเบียนเอกสารข้อ 53 เป็นต้นแบบตาราง/การ์ด v3, ตรวจยืนยันหน้าแรก `/dashboard`, สมาชิก `/students`, งาน `/tasks`, การเงิน `/finance`, เอกสาร `/finance/documents` และตารางเรียน `/schedules` ที่ 390 px และ 1366 px)

### 8.1 ไฟล์จริงที่แก้ไขและเพิ่มใหม่

**ระบบสี ฟอนต์ และภาพประกอบ v3 (`#ba203b` / `#fcecef` / โฟกัส `#477cb4`):**
- `frontend/tailwind.config.js` — เปลี่ยน `brand` scale เป็น SyncRoom v3 (`#BA203B` / `#981831` / `#FCECEF` / `#EFBDC7` / `#77192C`) และปรับ `ink.3` เป็น `#636A7A`
- `frontend/src/constants/theme.ts` — อัปเดต `UI_COLOR`, `CHART_COLORS`, `CAMPUS_PALETTE` (เสื้อนักเรียนและธง `#ba203b`) และ `WALLET_PALETTE` (กระเป๋าเงินสีแดงเข้ม `#bc2941` / `#e65559` / `#a42039` ตรง `SyncRoom-Full-v3.html`)
- `frontend/index.html`, `frontend/public/manifest.webmanifest`, `frontend/scripts/generate-icons.mjs` — อัปเดต `theme-color` / `BRAND` เป็น `#BA203B`
- `frontend/src/components/syncroom/SrLogo.vue`, `frontend/src/components/syncroom/SrWalletArt.vue` — ซิงก์คอมเมนต์และสีกับ `theme.ts`

**สไตล์กลาง และ Shared UI Primitives:**
- `frontend/src/assets/main.css` — อัปเดต CSS variables (`--brand: #ba203b`, `--brand-strong: #981831`, `--brand-pale: #fcecef`, `--brand-ring: #efbdc7`, `--focus: #477cb4`, `--ink-3: #636a7a`, `--danger: #ad2038`), ริงโฟกัส `:focus-visible` สี `#477cb4`, ปรับ `.sr-title` / `.sr-title-main` / `.sr-title-actions` (มือถือเป็นคอลัมน์เต็มความกว้าง · `sm+` มี `flex-basis: 14rem` แก้หัวเรื่องหดถาวร), `.sr-balance` โทนอุ่น v3, `.sr-tabs` แท็บพิลนุ่มพร้อมปรับขนาดบน 390 px ไม่ให้ตัดขอบ, `.sr-soft-warning`, `.field` และ `select.field`, `.data-table` และ `.chip` (`overflow-wrap: normal` + `whitespace-nowrap` กันตัดคำกลางคำ), ระยะแถบบนมือถือให้ชื่อห้องแสดงครบ และระยะเว้นล่างกัน `.sr-mobilebar` บัง (`96px + safe-area`)
- `frontend/src/components/ui/PageIntro.vue` — เปลี่ยนจาก `flex-1` (basis 0%) เป็น `.sr-title-main` + `.sr-title-actions` ปิดบั๊ก P0-08 หัวเรื่องหดเหลือ 12–14 px บนจอ 390 px
- `frontend/src/components/ui/AppSheet.vue` — ย้าย `scrollLockCount` และ `openSheetStack` ขึ้นระดับโมดูลพร้อมตัวนับลำดับ `nextSheetSeq` เพื่อให้แผ่นซ้อนกัน (เช่น `AppSheet` + `AppDialogHost`) กด `Escape` ปิดเฉพาะแผ่นบนสุด, คง scroll lock จนกว่าจะปิดครบ, ไม่แย่งโฟกัสจาก input ด้านในที่โฟกัสอยู่แล้ว และเพิ่มเส้นคั่นหัวแผ่น
- `frontend/src/layouts/shell/AppMenus.vue`, `frontend/src/layouts/shell/useAppShell.ts`, `frontend/src/layouts/MainLayout.vue` — เพิ่มการปิดเมนูสลับห้องด้วยปุ่ม `Escape` พร้อมคืนโฟกัสไปยังปุ่มเปิด และบังคับปุ่มเมนูทุกแถวสูง ≥44 px (`min-h-11`)

**หน้าต้นแบบที่ปรับร่วมใน Phase 02:**
- `frontend/src/views/finance/FinanceDashboard.vue` — ย้ายกล่องแจ้งเตือนเกินงบมาวางใต้การ์ดยอดเงินและปุ่มลัดหลัก (ใช้ `.sr-soft-warning` ตามลำดับความสำคัญใน Audit ข้อ 37) และแก้ Tailwind arbitrary `calc(100vw_-_2rem)`
- `frontend/src/views/finance/DocumentRegistry.vue` — ยกเครื่องจาก `legacy` เป็น SyncRoom v3 (`PageIntro` มีหัวข้อชัดเจน, `sr-card`, `SrIcon`, `sr-tag`, การ์ดมือถือมีปุ่มเปิดดู/ยกเลิกและพื้นที่แตะ checkbox ≥44 px, ตารางเดสก์ท็อปไม่ตัดคำกลางคำ)

**Unit Tests ใหม่:**
- `frontend/src/components/ui/__tests__/phase02DesignSystem.spec.ts` — เพิ่ม 6 regression tests ตรวจพาเลตต์ v3, สัญญา anti-squish ของ `PageIntro`, stacked `AppSheet` Escape/scroll-lock/focus preservation และ `AppMenus` Escape/44 px

### 8.2 หลักฐานวัดผลก่อน–หลังบน Chromium จริง (`vite preview`, 390×844 และ 1366×768)

> ใช้ route-intercepted fixture ข้อมูลสังเคราะห์ในหน่วยความจำเท่านั้น ไม่แตะฐานข้อมูลหรือบริการจริง

| หน้าจอ | ก่อนแก้ (Phase 00 · 390 px `h1`) | หลังแก้ (Phase 02 · 390 px `h1`) | หลังแก้ (1366 px `h1`) | Overflow (390 / 1366) | แถบล่างทับปุ่ม (390) | หมายเหตุ |
|---|---|---|---|---:|---|---|
| `/dashboard` | รอ fixture (`#1d4ed8`) | **214 × 30 px** (`#ba203b`) | 283 × 41 px | 0 / 0 px | ไม่ทับ | Hero พิกเซล + ชื่อห้อง `ม.5/1` ครบไม่ตัดคำ |
| `/students` | **12 × 311 px** 🔴 | **362 × 33 px** ✅ | 658 × 37 px | 0 / 0 px | ไม่ทับ | ปิดบั๊กหัวเรื่องหด · ค้นหา `00102` โฟกัสไม่หลุด (`filteredCount: 1`) |
| `/tasks` | 247 × 31 px (`#1d4ed8`) | **362 × 33 px** ✅ | 893 × 37 px | 0 / 0 px | ไม่ทับ | แท็บทั้ง 4 อันพอดีจอ 390 px ไม่ถูกขอบตัด |
| `/finance` | รอ fixture (`#1d4ed8`) | **362 × 33 px** ✅ | 928 × 37 px | 0 / 0 px | ไม่ทับ | กระเป๋าเงินสีแดง v3 · กล่องเตือนงบอยู่ใต้การ์ดยอดเงิน (`budgetAfterBalance: true`) |
| `/finance/documents` | 248 × 31 px (`legacy`) | **362 × 33 px** ✅ | 890 × 37 px | 0 / 0 px | ไม่ทับ | การ์ดมือถือ + ตารางเดสก์ท็อปไม่ตัดคำกลางคำ (`REC`, `ยกเลิก`) · Sheet ตัวกรองปิดด้วย Esc + คืนโฟกัส |
| `/schedules` | **14 × 280 px** 🔴 | **362 × 33 px** ✅ | 723 × 37 px | 0 / 0 px | ไม่ทับ | ปิดบั๊กหัวเรื่องหดจาก `PageIntro` เดียวกัน |

**ผลตรวจการโต้ตอบและโฟกัส (Chromium 390 px):**
- ค้นหาสมาชิก (`/students`): พิมพ์ `00102` → `searchStillFocused: true`, `filteredCount: 1`
- เมนูสลับห้อง (`AppMenus`): เปิด → กด `Escape` → ปิดสมบูรณ์และคืนโฟกัสให้ปุ่มห้อง (`roomBtnRestored: true`)
- แผ่นตัวกรองเอกสาร (`AppSheet`): เปิด → กด `Escape` → ปิดสมบูรณ์และคืนโฟกัสให้ปุ่มตัวกรอง (`filterBtnRestored: true`)
- CSS Variables บน `:root`: `--brand: #ba203b` · `--brand-pale: #fcecef` · `--focus: #477cb4`

### 8.3 คำสั่งและผลทดสอบ (หลังแก้ไขทั้งหมด)

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 313 ไฟล์ · `eslint` · `lint:thai` 297 ไฟล์ · `lint:colors` 299 ไฟล์ · `lint:palette` 299 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ **71 ไฟล์ · 751 tests passed**, 0 failed |
| Frontend Build | `cd frontend && npm run build-only` | ✅ ผ่าน (440 modules) |
| Chromium 390 / 1366 px Verification | Playwright บน `vite preview` 6 เส้นทาง × 2 ขนาดจอ + focus/Escape checks | ✅ ผ่านทุกเกณฑ์ (overflow 0, หัวเรื่องไม่หด, ไม่ถูกแถบล่างทับ, โฟกัสคืนครบ) |

### 8.4 ประเด็นที่ยังตรวจไม่ได้ใน Phase 02
- ดูสรุปงานที่เหลือและจุดต่อท้ายสุดในหัวข้อ Phase 03 ด้านล่าง

---

## 9. รายงานผล Phase 03 — งานประจำวัน ข้อ 01–12 และ 19–30 (✅ เสร็จสมบูรณ์)

**เลขตรวจรับที่ดำเนินการ:** ข้อ **01–12** (`Landing`, `Login`, `GoogleCallback`, `DiscordCallback`, `Lobby`, `Onboarding`, `AccountView`, `AccountProfile`, `NotFound`, `Dashboard`, `More`, `MyActivity`) และข้อ **19–30** (`RoadmapView`, `ScheduleManager`, `TaskList`, `AddTask`, `EditTask`, `AnnouncementList`, `AnnouncementDetail`, `SendMessage`, `DiscordConnectGuide`, `NotificationSettings` + `QuietHoursCard`, `AcademicPeriods`, `AuditLogs`) รวมระบบคืนตำแหน่ง scroll บน `<main data-scroll-container>` และระบบติ๊กงานส่วนตัวแยกตามผู้ใช้

### 9.1 ไฟล์จริงที่แก้ไขและเพิ่มใหม่

**Backend (ช่องว่างที่พิสูจน์ได้จริงใน Production):**
- `backend/core/migrations/0017_user_task_completions.py` — ตาราง additive `user_task_completions (room_id, task_id, user_id, completed_at)` เก็บการติ๊กงานเสร็จส่วนตัวแยกตามผู้ใช้โดยไม่กระทบสถานะรวมของห้องหรือเพื่อน
- `backend/models/classroom_sync_schemas.py`, `backend/models/home_schemas.py` — เพิ่ม `my_completed: bool = False` ใน `TaskResponse` และ `HomeTaskItem`, เพิ่ม `TaskPersonalStatusRequest` / `TaskPersonalStatusResponse`
- `backend/services/classroom_sync/tasks.py`, `backend/services/home_summary_service.py`, `backend/routers/classroom_sync_router.py` — เพิ่ม `LEFT JOIN user_task_completions` ใน `get_tasks`/`get_task_by_id`/`home/summary`, เพิ่ม `PUT /{target_id}/tasks/{task_id}/my-status` (`require_member`), และเพิ่ม `PATCH /{target_id}/tasks/{task_id}/pending` (`MANAGE_CLASSROOM_TASKS`) แก้บั๊กเดิมที่ `TaskService.markPending` ยิงไป `/restore` (ซึ่งกู้ได้เฉพาะงานที่ถูก soft-delete)
- `backend/tests/test_phase03_personal_tasks.py` — เพิ่ม integration regression tests 3 ชุดบน PostgreSQL จริง (การแยก `my_completed` ระหว่างสมาชิก A/B ทั้งใน `/tasks` และ `/home/summary`, กันคนนอก 403 / ไม่ล็อกอิน 401 / ไม่พบ 404, และเปิดงานส่วนกลางกลับเป็น `pending`)

**Frontend (ยกเครื่อง UI เป็น SyncRoom v3 และแก้พฤติกรรมจริงทุกข้อ):**
- `frontend/src/router/scroll.ts`, `frontend/src/router/index.ts` — บันทึก `scrollTop` ของ `<main data-scroll-container>` แยกตามเส้นทางใน `beforeEach` และคืนตำแหน่งเดิมเมื่อกดย้อนกลับ (แก้ข้อจำกัดที่ `window.scrollY` เป็น 0 เสมอ)
- `frontend/src/components/syncroom/SrIcon.vue`, `frontend/src/constants/theme.ts`, `frontend/src/constants/nav.ts` — เพิ่มไอคอน `copy`/`eye`/`send`/`link`, เพิ่ม `GOOGLE_LOGO_COLOR` (ผ่าน `lint:colors`), และเปลี่ยนชื่อเมนู/หัวหน้า `/roadmap` เป็น **`หน้าที่ในห้อง`**
- `frontend/src/types/task.ts`, `frontend/src/types/home.ts`, `frontend/src/services/task.ts` — รองรับ `my_completed`, `setPersonalStatus`, และชี้ `markPending` ไป `PATCH /tasks/{id}/pending`
- **ข้อ 01–04, 09:** `Landing.vue` (`<h1>`), `Login.vue` (ไอคอน Discord แบบ inline SVG ใช้งานออฟไลน์ได้), `GoogleCallback.vue` & `DiscordCallback.vue` (ยกเครื่อง v3, เพิ่ม timeout 15 วิ, ถอดปุ่ม "เพิ่มบอทลง Discord" ออกจากหน้า login error, โหมดผูกบัญชีกลับ `/account`), `NotFound.vue` (ลิงก์กลับตามสถานะล็อกอิน/ห้อง)
- **ข้อ 05–08:** `Lobby.vue` (v3 + ปุ่มล้างคำค้น), `Onboarding.vue` (`/onboarding` + `/account/profile` — v3, แยกช่องจำเป็น/ไม่บังคับ, leave guard, ยกเลิกไม่แก้ store), `AccountView.vue` (v3 แยกขอบเขตบัญชีส่วนกลางกับโปรไฟล์ในห้องชัด)
- **ข้อ 10–12:** `Dashboard.vue` (แสดงงานสูงสุด 3 รายการ + สมาชิกทุกคนติ๊กเสร็จส่วนตัวและเลิกทำได้ + deep-link `?task=<id>`), `More.vue` (ซ่อนทางลัด `ประวัติการแก้ไข` เมื่อไม่มี `VIEW_AUDIT_LOGS`), `MyActivity.vue` (ยกเครื่อง v3 คงกฎ 6 ข้อครบ)
- **ข้อ 19–23:** `RoadmapView.vue` (v3 ชื่อ `หน้าที่ในห้อง` ลดเยื้องไม่ล้นแม้ 320 px), `ScheduleManager.vue` (คำนวณวันที่ของทุกวันในสัปดาห์เดียวกัน + แสดงข้อยกเว้นตรงวันที่เลือก + เตือนเวลาเริ่มคาบซ้ำ), `TaskList.vue` (อ่าน `?tab=notes` ไม่เด้งกลับเมื่อกดแท็บอื่น, สมาชิกทุกคนติ๊กส่วนตัวพร้อมแถบ "เลิกทำ", รองรับ `?task=<id>`), `AddTask.vue` (v3 + รีเซ็ต `touched*` สะอาดเมื่อเพิ่ม 2 ครั้งติด), `EditTask.vue` (v3 + trim + unsaved guard)
- **ข้อ 24–30:** `AnnouncementList.vue` (ซิงก์ query เมื่อเปลี่ยนแท็บจาก `?unread=1`), `AnnouncementDetail.vue` (v3 `PageIntro` พาดหัวเต็มบรรทัด + ป้าย `อ่านแล้ว`), `SendMessage.vue` (v3 ฟอร์มขึ้นก่อนตัวอย่างบนมือถือ + ชีตดูตัวอย่างไม่ล้างข้อความที่พิมพ์), `DiscordConnectGuide.vue` (v3 ดึง `student_no` จริงแทนเลข `5` + ช่อง readonly fallback เมื่อ clipboard ถูกปฏิเสธ), `NotificationSettings.vue` + `QuietHoursCard.vue` (v3 กันรายงานเปิดเมื่อสิทธิ์ `denied` + พับ `PushStatsCard` ใน `<details>`), `AcademicPeriods.vue` (v3 + ตรวจปี พ.ศ. ซ้ำฝั่งหน้าก่อนส่ง), `AuditLogs.vue` (v3 + debounce คำค้นและ seq guard ไม่หลุดโฟกัส)
- `frontend/src/views/__tests__/phase03DailyWork.spec.ts` — เพิ่ม 11 unit regression tests ครอบคลุมทุกพฤติกรรมสำคัญของ Phase 03

### 9.2 หลักฐานวัดผลก่อน–หลังบน Chromium จริง (`vite preview`, 320 / 360 / 390 / 1366 px)

> ใช้ route-intercepted fixture ข้อมูลสังเคราะห์ในหน่วยความจำเท่านั้น ไม่แตะฐานข้อมูลหรือบริการจริง

| หน้าจอ | ขนาดที่วัด | Overflow (`doc` / `main`) | `h1` (กว้าง × สูง) | หลักฐานก่อน–หลังและผลการโต้ตอบ |
|---|---|---:|---|---|
| `/roadmap` (`หน้าที่ในห้อง`) | **320 px** / **360 px** / 390 / 1366 | **0 / 0 px** ทุกขนาด | 292×33 / 332×33 / 362×33 / 1014×37 | เดิมล้น 59 px (320) และ 19 px (360) → หลังแก้ **0 px** และใช้ชื่อ `หน้าที่ในห้อง` |
| `/announcements/1` | 390 / 1366 px | 0 / 0 px | **362 × 98 px** / 575 × 75 px | เดิมพาดหัวหดเหลือ 85×249 px → หลังแก้ได้ความกว้างเต็ม 362 px |
| `/lobby` → `/dashboard` | 390 / 1366 px | 0 / 0 px | 358×33 · 217×30 | สลับห้อง 101 → 102: `room101TaskCount: 3`, `room102HasTask: true`, `room102LeaksOld: false` |
| `/tasks?tab=notes` | 390 / 1366 px | 0 / 0 px | 362×33 / 893×37 | `notesVisible: true` → กด `เสร็จแล้ว` (`doneSelected: "true"`) → กด `ต้องทำ` (`stayedPending: true`) ไม่เด้งกลับโน้ต |
| `/messages` | 390 / 1366 px | 0 / 0 px | 362×33 / 509×37 | ฟอร์มมาก่อนปุ่มตัวอย่างบนมือถือ (`sendMessageFormBeforePreview: true`) |
| `/discord-connect` | 390 / 1366 px | 0 / 0 px | 362×33 / 667×37 | คำสั่งใช้เลขที่จริง `syncCmd: "/sync_room RM501A 14"` (ไม่ใช่ `5`) |
| `/settings/audit-logs` | 390 / 1366 px | 0 / 0 px | 362×33 / 1014×37 | พิมพ์ค้นหา `สมชาย` โฟกัสไม่หลุด (`auditSearchStillFocused: true`) |
| `/account`, `/account/profile`, `/me/activity`, `/settings/notifications`, `/settings/academic-periods` | 390 / 1366 px | **0 / 0 px** ทุกหน้า | เต็มกรอบ (358–362 px / 613–1014 px) | ไม่มี `NaN`/`undefined` และ `errors: []` ครบทั้ง 28 รอบวัด |

### 9.3 คำสั่งและผลทดสอบ (หลังแก้ไขทั้งหมด)

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Backend Pytest (งาน/หน้าแรก/RBAC เดิม) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_classroom_sync.py /app/tests/test_classroom_sync_extended.py /app/tests/test_home_summary_router.py /app/tests/test_phase01_rbac_privacy.py"` | ✅ **111 passed**, 0 failed |
| Backend Pytest (Phase 03 ใหม่ + Migration 0017) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_phase03_personal_tasks.py"` | ✅ **3 passed**, 0 failed |
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 314 ไฟล์ · `eslint` · `lint:thai` 298 ไฟล์ · `lint:colors` 300 ไฟล์ · `lint:palette` 300 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ **72 ไฟล์ · 762 tests passed**, 0 failed |
| Frontend Build | `cd frontend && npm run build-only` | ✅ ผ่าน (9.18s) |
| Chromium Verification | Playwright บน `vite preview` 13 เส้นทาง (320 / 360 / 390 / 1366 px รวม 28 รอบ + interactive checks) | ✅ ผ่านทุกเกณฑ์ |

### 9.4 ประเด็นที่ยังตรวจไม่ได้ใน Phase 03
- การทดสอบ OAuth Google/Discord กับผู้ให้บริการจริง (ใช้ mock ใน test), การพิมพ์ภาษาไทยด้วย IME บนอุปกรณ์จริง/iOS Safari, Discord Bot unit tests (ยังไม่ได้ build image), และ `check-tap-targets.mjs` บน E2E stack (จะตรวจครบใน Phase 07)

---

## 10. รายงานผล Phase 04 — สมาชิก หน้าที่ และส่งออก ข้อ 13–18 (✅ เสร็จสมบูรณ์)

**เลขตรวจรับที่ดำเนินการ:** ข้อ **13** (`StudentList`), **14–15** (`StudentProfile` ตัวเอง/เพื่อน), **16** (`EditStudent`), **17** (`AddStudent` ทีละคนและหลายคน), **18** (`ExportStudent`) *(ข้อ 19 `RoadmapView` ปรับเป็น `หน้าที่ในห้อง` ครบแล้วใน Phase 03)*

### 10.1 ไฟล์จริงที่แก้ไขและเพิ่มใหม่

**Backend (ช่องว่างที่พิสูจน์ได้จริงใน Production):**
- `backend/models/student_schemas.py` — เพิ่ม `student_id` (เก็บเป็นสตริงไม่ตัดเลข 0 นำหน้า) และ `prefix` ใน `StudentQuickAdd`, เพิ่ม `strict_no_duplicates: bool = False` ใน `StudentBulkAddRequest`, เพิ่ม `prefix` ใน `StudentSummaryResponse`, และเพิ่ม `include_inactive: bool = False` ใน `StudentExportRequest`
- `backend/routers/student_router.py` — ส่งต่อ `student_id`/`prefix`/`strict_no_duplicates`/`include_inactive` และแมป `ValidationError` → HTTP 400 ชัดเจน
- `backend/services/student/base.py`, `backend/services/student/students.py` —
  - `add_student`: ตรวจ `student_no > 0`, ชื่อไม่ว่าง, กัน `student_id` ซ้ำในห้อง, บันทึก `student_id` และ `prefix` (รองรับรหัสขึ้นต้นศูนย์และชื่อไทยยาว)
  - `bulk_add_students`: โหมด `strict_no_duplicates=True` ตรวจทุกแถวใน transaction ก่อนเขียนจริง (กันเลขที่/รหัสซ้ำภายในชุดและซ้ำสมาชิกเดิม — ไม่เพิ่มครึ่งชุดเด็ดขาด)
  - `update_student`: ตรวจ `new_student_no > 0` และกัน `student_id` ซ้ำกับสมาชิกคนอื่นในห้อง
  - `get_all_students`: ส่ง `prefix` กลับในรายการสรุป · `search_students`: ค้นหาตรง `student_id` ได้ด้วย
- `backend/services/student/export.py` — บังคับสิทธิ์รายฟิลด์ (ผู้ที่มีเฉพาะ `EXPORT_STUDENTS` โดยไม่มี `VIEW_ALL_STUDENTS` / `MANAGE_STUDENTS` / `is_admin` ห้ามส่งออกข้อมูลสุขภาพ ติดต่อ ที่อยู่ หรือวันเกิด → **403 Forbidden**), กรองเฉพาะสมาชิก `active` โดยค่าเริ่มต้น (`include_inactive=False` ไม่รวมพ้นสภาพ/รออนุมัติ), ตั้ง `number_format = "@"` บนคอลัมน์รหัส/เบอร์โทร/รหัสไปรษณีย์เพื่อรักษาเลข 0 นำหน้า, และอัปเดตสีหัวตารางเป็น `#BA203B` / `#FCECEF`
- `backend/services/room_service.py` — เพิ่มการตรวจเลขที่ซ้ำกับสมาชิก `active` ก่อนอนุมัติคำขอเข้าห้องใน `approve_join_request`
- `backend/tests/test_phase04_students_export.py` — เพิ่ม 5 integration tests บน PostgreSQL จริง + `openpyxl` (เพิ่มคนเดียวรหัส `00123` + ชื่อไทยยาว, นำเข้าหลายคน `strict_no_duplicates` แบบ all-or-nothing, ส่งออก XLSX สลับลำดับ 3 ช่อง + ตัดพ้นสภาพ + รักษาเลข 0 นำหน้า + บล็อกข้อมูลสุขภาพด้วย 403 เมื่อขาดสิทธิ์ดู PII, ขอเข้าห้องเลขที่ซ้ำ, แก้รหัสนักเรียนซ้ำ)

**Frontend (ยกเครื่องทุกหน้าเป็น SyncRoom v3 เต็มรูปแบบ + ตรวจซ้ำก่อนเขียน):**
- `frontend/src/constants/studentRoles.ts` — แหล่งกลางเดียวของป้ายบทบาทในห้องทั้ง 17 ตำแหน่ง (ตรงกับ backend `ROLE_LABELS`)
- `frontend/src/utils/studentBulkParser.ts` — ตัวแปลงและตรวจรายชื่อแบบหลายคน (รองรับ Tab จาก Excel/Sheets, CSV `,`, `;`, เครื่องหมายคำพูด, ข้ามหัวตารางอัตโนมัติ, รักษาเลข 0 นำหน้า, รายงานบรรทัดผิดและเลข/รหัสซ้ำในชุดและซ้ำสมาชิกเดิม)
- `frontend/src/types/student.ts`, `frontend/src/services/student.ts`, `frontend/src/components/syncroom/SrIcon.vue` — ปรับชนิด `student_id` รองรับสตริงขึ้นต้นศูนย์, ส่ง `strict_no_duplicates` และ `include_inactive`, เพิ่มไอคอน `download`/`up`/`shield`/`trash`/`alert`/`grip`
- `frontend/src/views/students/StudentList.vue` (ข้อ 13) — ค้นชื่อไทย/อังกฤษ/เลขที่/รหัสขึ้นต้นศูนย์และคำขอรออนุมัติพร้อมปุ่มล้างคำค้น, แยกสถานะว่างกับไม่พบผลค้น, แสดงป้ายเตือนและกันอนุมัติเมื่อเลขที่ซ้ำสมาชิกเดิม, จัดการ `invite_pending`/`claim_request` ชัดเจน
- `frontend/src/views/students/StudentProfile.vue` (ข้อ 14–15) — ยกเครื่องเป็น v3 (`sr-card`, `SrIcon`, พับหมวดรายละเอียดด้วย `<details>`), แสดงชื่อ เลขที่ รหัส บทบาท สถานะ และเวรประจำวันก่อน, ชี้ทางไป `/account/profile` กับ `/students/:id/edit` ชัดเจนสำหรับเจ้าของ, และงดสร้างหมวดติดต่อ/ฉุกเฉิน/สุขภาพ/ที่อยู่ใน DOM สำหรับเพื่อน
- `frontend/src/views/students/EditStudent.vue` (ข้อ 16) — ยกเครื่องเป็น v3 พับหมวดรองและแยกโซน `ตำแหน่ง สถานะ และสิทธิ์` ไว้เฉพาะผู้ดูแล, ตรวจเลขที่/รหัสนักเรียนซ้ำแบบสดก่อนบันทึก, ขอยืนยันทุกครั้งที่เปลี่ยนเลขที่/สถานะ/สิทธิ์, มี leave guard และเตือนผู้ดูแลคนสุดท้าย
- `frontend/src/views/students/AddStudent.vue` (ข้อ 17) — ยกเครื่องเป็น v3 โหมดทีละคน 3 ขั้น (รองรับ `student_id` ขึ้นต้นศูนย์ + `prefix`, ย้อนขั้นไม่หายข้อมูล, ตรวจซ้ำกับสมาชิกเดิม) และโหมดหลายคน (ตรวจรายชื่อบรรทัดต่อบรรทัด, บล็อกการส่งเมื่อมีบรรทัดผิด, ส่ง `strict_no_duplicates: true`)
- `frontend/src/views/students/ExportStudent.vue` (ข้อ 18) — ยกเครื่องเป็น v3 พับหมวดรองด้วย `<details>`, ซ่อนหมวดสุขภาพ/ติดต่อ/ที่อยู่/วันเกิดเมื่อขาดสิทธิ์ดู PII, เพิ่มปุ่มเลื่อนขึ้น–ลงคู่กับลากวาง (พื้นที่แตะ ≥44 px), เตือนเมื่อล้างคอลัมน์หมด, และส่งออกเฉพาะสมาชิกที่กำลังเรียน
- `frontend/src/utils/__tests__/studentBulkParser.spec.ts`, `frontend/src/views/__tests__/phase04Students.spec.ts` — เพิ่ม 8 unit regression tests ครอบคลุมข้อ 13–18 ทุกเงื่อนไข

### 10.2 หลักฐานวัดผลบน Chromium จริง (`vite preview`, 390×844 และ 1366×768)

> ใช้ route-intercepted fixture ข้อมูลสังเคราะห์ในหน่วยความจำเท่านั้น ไม่แตะฐานข้อมูลหรือบริการจริง

| หน้าจอ | 390 px Overflow (`doc` / `main`) | 390 px `h1` | 1366 px `h1` | ผลการโต้ตอบและเงื่อนไขตรวจรับ |
|---|---:|---|---|---|
| `/students` | 0 / 0 px | **362 × 33 px** | 633 × 37 px | ค้น `00103` เจอชื่อยาว โฟกัสไม่หลุด (`stillFocused: true`) · แท็บรออนุมัติขึ้นป้าย `เลขที่ 5 ซ้ำกับสมาชิกเดิม` |
| `/students/1` (ตัวเอง) | 0 / 0 px | **362 × 33 px** | 304 × 37 px | แสดงรหัส `00101` + เวร `วันจันทร์` + ปุ่ม `แก้บัญชีของฉัน` + หมวดรองพับได้ |
| `/students/3` (เพื่อน) | 0 / 0 px | **362 × 65 px** (ห่อ 2 บรรทัดสวย) | 615 × 75 px | ไม่มีหมวดสุขภาพและไม่มี sentinel (`hidesHealth: true`) · ชื่อไทยยาวไม่ล้นจอ |
| `/students/1/edit` | 0 / 0 px | **362 × 33 px** | 527 × 37 px | ช่อง `#studentId` คงค่า `00101` · โซนสิทธิ์พับแยกชัดเจน |
| `/students/add` | 0 / 0 px | **362 × 33 px** | 519 × 37 px | ขั้น 1 → 2 → 1 ค่า `00015` และชื่อยาวไม่หาย · โหมดหลายคนแจ้ง `บรรทัดที่ 2: ... ซ้ำกับสมาชิกเดิม` |
| `/students/export` (`EXPORT_STUDENTS` อย่างเดียว) | 0 / 0 px | **362 × 33 px** | 704 × 37 px | ซ่อนหมวดสุขภาพ/ติดต่อครบ (`hidesHealthForExportOnly: true`) |
| `/students/export` (ผู้ดูแล) | 0 / 0 px | **362 × 33 px** | 704 × 37 px | ล้างคอลัมน์ขึ้นข้อความเตือน (`emptyWarn: true`) · `consoleErrors: []` ครบทั้ง 14 รอบ |

### 10.3 คำสั่งและผลทดสอบ (หลังแก้ไขทั้งหมด)

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Backend Pytest (นักเรียน/ห้อง/RBAC/Phase 04) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_phase04_students_export.py /app/tests/test_student.py /app/tests/test_student_http.py /app/tests/test_room.py /app/tests/test_room_profiles.py /app/tests/test_phase01_rbac_privacy.py"` | ✅ **150 passed**, 0 failed *(รวม `test_phase04_students_export.py` 5/5)* |
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 318 ไฟล์ · `eslint` · `lint:thai` 302 ไฟล์ · `lint:colors` 304 ไฟล์ · `lint:palette` 304 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ **74 ไฟล์ · 770 tests passed**, 0 failed |
| Frontend Build | `cd frontend && npm run build-only` | ✅ ผ่าน (7.33s) |
| Chromium Verification | Playwright บน `vite preview` 7 สถานะ × 2 ขนาดจอ (390 / 1366 px) | ✅ ผ่านทุกเกณฑ์ (overflow 0, `hasBadText: false`, `consoleErrors: []`) |

### 10.4 ประเด็นที่ยังตรวจไม่ได้ใน Phase 04 และงานถัดไป
- **ยังไม่ได้ตรวจในเฟสนี้:** การเปิดไฟล์ `.xlsx` ใน Microsoft Excel / Apple Numbers / LibreOffice บนเครื่องจริง (ตรวจโครงสร้างชีต ชื่อไทย ลำดับคอลัมน์ และ `number_format == "@"` ด้วย `openpyxl` ใน integration test แล้ว), การพิมพ์ไทยด้วย IME บนอุปกรณ์จริง/iOS Safari, Discord Bot unit tests, และ `check-tap-targets.mjs` บน E2E stack (จะตรวจครบใน Phase 07)
- **งานถัดไป — Phase 05 (ข้อ 31–36 กิจกรรม):** ✅ ดำเนินการครบแล้ว (ดูหัวข้อ 11 ด้านล่าง)

---

## 11. รายงานผล Phase 05 — กิจกรรม ข้อ 31–36 (✅ เสร็จสมบูรณ์)

**เลขตรวจรับที่ดำเนินการ:** ข้อ **31** (`ActivityList`), **32** (`ActivityDetail` + `ParticipantRosterList` + `ParticipantInfoModal`), **33–34** (`CreateActivity` / `EditActivity` / `ActivityForm` + `ExtraInfoRows`), **35** (`ManageActivity` + `AddStudentsModal` + `BatchApplyModal` + `CheckinSheetSection` + `DynamicFieldManager`), **36** (`CompareActivities` + `ActivityVennDiagram`)

### 11.1 ไฟล์จริงที่แก้ไขและเพิ่มใหม่

**Backend (ช่องว่างที่พิสูจน์ได้จริงใน Production):**
- `backend/models/activity_schemas.py`, `backend/services/activity/participants.py` — ปรับ `ParticipantBatchAddItem.earned_hours` เป็น `Optional[float] = Field(None, ge=0.0)` และให้ `batch_add_participants` ใช้ `base_hours` ของกิจกรรมเป็นค่าเริ่มต้นเมื่อไม่ส่ง `earned_hours` (แก้บั๊กเดิมที่เพิ่มผู้เข้าร่วมแล้วได้ 0 ชม. และปฏิเสธค่าติดลบ)
- `backend/services/activity/base.py` — เพิ่มการตัดบันทึกหน้าที่ (ส่วนหลัง `": "` ใน `role_detail`) ของเพื่อนออกใน `_mask_participants_pii` เมื่อผู้ดูเป็นสมาชิกทั่วไป (คงเฉพาะชื่อตำแหน่งสาธารณะและไม่รั่วหมายเหตุส่วนตัวของเพื่อน)
- `backend/services/activity/export.py`, `backend/services/activity/export_combined.py` — ปรับโทนสีหัวตารางและแถวสรุปไฟล์ `.xlsx` เป็น SyncRoom v3 (`#BA203B` / `#FCECEF` / `#FDF6F7`) โดยคงโครงสร้างชีตและป้ายชื่อไทยทั้งหมดไว้ครบ
- `backend/tests/test_phase05_activities.py` — เพิ่ม integration tests 3 ชุดบน PostgreSQL จริง + `openpyxl` (สร้างกิจกรรม 2 หน้าที่ 2 ผู้ร่วม + เช็กชื่อ + แก้เฉพาะชื่อต้องคงผู้เข้าร่วม/ผลเช็กชื่อ/`checked_in_at`/`dynamic_fields` เดิม + สมาชิกไม่เห็นโน้ตหน้าที่เพื่อนและส่งออกไม่ได้ 403 + ผู้ดูแลส่งออกไฟล์ตรวจข้อมูลจริง, `batch_add_participants` ใช้ `base_hours` และปฏิเสธค่าติดลบ, เปรียบเทียบ 3 กิจกรรมและส่งออกรวมหลายกลุ่มต้องไม่มีรายชื่อซ้ำ)

**Frontend (ยกเครื่องทุกหน้ากิจกรรมเป็น SyncRoom v3 + แก้พฤติกรรมจริงทุกข้อ):**
- `frontend/src/constants/activityFields.ts` — แก้ `buildActivityMeta` ให้ส่ง `custom_fields: null` เมื่อผู้ใช้ลบข้อมูลเพิ่มเติมออกหมดในโหมดแก้ไข (กันคีย์เก่าค้างใน merge PATCH)
- `frontend/src/services/activity.ts` — รองรับการส่ง `earned_hours` ใน `batchAddParticipants`
- **ข้อ 31 (`ActivityList.vue`):** ลดการแสดงวันที่ซ้ำในคำอธิบายย่อย (ให้ `SrDateBox` แสดงวัน/เดือน), แยก `มีชื่อเข้าร่วม` / `ยืนยันเข้าร่วมแล้ว` / `ชั่วโมงที่ยืนยัน` (ไม่รวมกิจกรรมที่ยกเลิกหรือยังไม่ยืนยัน), เพิ่มตัวนับบนแท็บ `ของฉัน`, และล้างชุดที่เลือกทุกครั้งเมื่อเข้า/ออกจากโหมดเปรียบเทียบ
- **ข้อ 32 (`ActivityDetail.vue`, `ParticipantRosterList.vue`, `ParticipantInfoModal.vue`):** ยกเครื่องเป็น v3 (`sr-card`, `SrIcon`, `sr-tag`), แสดงชื่อกิจกรรมเป็น `h1` เต็มบรรทัด, แยก `มีชื่อเข้าร่วม` กับ `ยืนยันมาแล้ว`, จำกัดบันทึกหน้าที่/ชั่วโมง/ปุ่มดูข้อมูลเพิ่มเติมเฉพาะผู้จัดการและแถวของตนเอง, ส่ง `:dynamic-fields` เข้า `ParticipantInfoModal` (แก้บั๊กเดิมที่ฟิลด์สร้างเองไม่แสดงในหน้ารายละเอียด), เพิ่มปุ่ม `ส่งออก Excel` ที่เข้าถึงได้ตรงสำหรับผู้ดูแล และปิดเมนูด้วย `Escape` พร้อมคืนโฟกัส
- **ข้อ 33–34 (`ActivityForm.vue`, `EditActivity.vue`, `ExtraInfoRows.vue`):** ยกเครื่องเป็น v3, นับฟิลด์จาก `ALL_ACTIVITY_FIELDS` จริง, ตรวจ `base_hours >= 0`, คงค่าหน้าที่/ชั่วโมง/สถานะ/metadata เดิมเมื่อกด `ล้าง` ในโหมดแก้ไข, ผู้เข้าร่วมใหม่ที่เพิ่มในโหมดแก้ไขได้ `base_hours`, ขอยืนยันพร้อมระบุชื่อเมื่อถอดผู้เข้าร่วมเดิมออก (ปฏิเสธแล้วไม่บันทึก), ละ `participants` จาก PATCH เมื่อแก้เฉพาะข้อมูลกิจกรรม (ไม่แตะแถวผู้เข้าร่วมและผลเช็กชื่อเดิม), ส่ง `:dynamic-fields` ให้ modal และแก้ `isDirty` leave-guard ไม่ให้ถามซ้ำหลังบันทึกสำเร็จ
- **ข้อ 35 (`ManageActivity.vue`, `AddStudentsModal.vue`, `BatchApplyModal.vue`, `CheckinSheetSection.vue`, `DynamicFieldManager.vue`):** แยกเป็น **3 แท็บชัดเจน** (`ผู้เข้าร่วม` · `แผ่นเช็กชื่อ` · `ฟิลด์เพิ่มเติม` ซิงก์ `?tab=`), `handleAddStudents` ส่ง `earned_hours: activity.base_hours` และรีเฟรชแคชแผ่นเช็กชื่อ, `AddStudentsModal` ค้นชื่อเล่นได้จริง, `BatchApplyModal` ตรวจและบล็อกชั่วโมงติดลบแบบ inline, และขอยืนยันก่อน `applyBatch` / `markAllPresent` / `deleteSheet` ทุกครั้ง
- **ข้อ 36 (`CompareActivities.vue`, `ActivityVennDiagram.vue`):** ยกเครื่องเป็น v3, ห่อชื่อกิจกรรมยาวภายในปุ่มเลือกไม่ล้นจอ 390 px, เปลี่ยนคำว่า `ภูมิภาค` เป็น `กลุ่ม` ทั้งหน้า, แก้บั๊กรีเซ็ตหลังโหลดรายการเมื่อ query IDs ถูกต้องครบทุกตัว (ไม่สร้าง array ใหม่ทับ `selectedIds`), แสดงรายการตัวเลขและชื่อเล่นครบทุกคนควบคู่กับแผนภาพเวน
- `frontend/src/views/__tests__/phase05Activities.spec.ts` — เพิ่ม 5 unit regression tests ครอบคลุมข้อ 31–36 ทุกเงื่อนไข (พร้อมอัปเดตตัวเลือก DOM ใน `phase01PermissionsPrivacy.spec.ts` ให้ตรงการ์ด v3)

### 11.2 หลักฐานวัดผลบน Chromium จริง (`vite preview`, 390×844 และ 1366×768)

> ใช้ route-intercepted fixture ข้อมูลสังเคราะห์ในหน่วยความจำเท่านั้น ไม่แตะฐานข้อมูลหรือบริการจริง

| หน้าจอ | 390 px Overflow (`doc` / `main`) | 390 px `h1` | 1366 px `h1` | ผลการโต้ตอบและเงื่อนไขตรวจรับ |
|---|---:|---|---|---|
| `/activities` (ข้อ 31) | 0 / 0 px | **362 × 33 px** | 728 × 37 px | ไม่แสดงวันที่ซ้ำ · ชั่วโมงที่ยืนยันแยกชัด · `hasBadText: false` |
| `/activities/10` (ข้อ 32 · ผู้ดูแล) | 0 / 0 px | **362 × 98 px** (ห่อ 3 บรรทัดสวย) | 756 × 75 px | ปุ่มส่งออก Excel + เมนูจัดการ + ปุ่มจัดการผู้เข้าร่วมไม่ถูกแถบล่างทับ |
| `/activities/10` (ข้อ 32 · สมาชิกทั่วไป) | 0 / 0 px | **362 × 98 px** | 954 × 37 px | `hidesFriendNote: true`, `hidesExport: true` |
| `/activities/create` (ข้อ 33) | 0 / 0 px | **362 × 33 px** | 530 × 37 px | โครง v3 สะอาด · นับฟิลด์จริง · เริ่มจากผู้ร่วมว่าง |
| `/activities/10/edit` (ข้อ 34) | 0 / 0 px | **362 × 33 px** | 483 × 37 px | เติมค่าเดิมครบ · โครง v3 ไม่ล้นจอ |
| `/activities/10/manage` (ข้อ 35) | 0 / 0 px | **362 × 33 px** | 732 × 37 px | `tabCount: 3`, สลับแท็บ `แผ่นเช็กชื่อ` แสดง `เช็กขึ้นรถ` ทันที (`checkinTabShowsSheets: true`) |
| `/activities/compare?ids=10,11,12` (ข้อ 36) | 0 / 0 px | **362 × 33 px** | 821 × 37 px | ชื่อกิจกรรมยาวห่อในปุ่มไม่ล้นจอ · `noRegionWord: true` · `hasVennSvg: true` |

### 11.3 คำสั่งและผลทดสอบ (หลังแก้ไขทั้งหมด)

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Backend Pytest (กิจกรรม + RBAC เดิม 5 ไฟล์) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_activity.py /app/tests/test_activity_checkin.py /app/tests/test_activity_compare.py /app/tests/test_activity_meta.py /app/tests/test_phase01_rbac_privacy.py"` | ✅ **114 passed**, 0 failed |
| Backend Pytest (Phase 05 ใหม่ + `openpyxl`) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_phase05_activities.py"` | ✅ **3 passed**, 0 failed *(รวมทั้งหมด 117 passed)* |
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 319 ไฟล์ · `eslint` · `lint:thai` 303 ไฟล์ · `lint:colors` 305 ไฟล์ · `lint:palette` 305 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ **75 ไฟล์ · 775 tests passed**, 0 failed |
| Frontend Build | `cd frontend && npm run build-only` | ✅ ผ่าน (9.12s) |
| Chromium Verification | Playwright บน `vite preview` 7 สถานะ × 2 ขนาดจอ (390 / 1366 px) | ✅ ผ่านทุกเกณฑ์ (overflow 0/0 ครบทั้ง 14 รอบ, `hasBadText: false`) |

### 11.4 ประเด็นที่ยังตรวจไม่ได้ใน Phase 05 และงานถัดไป
- **ยังไม่ได้ตรวจในเฟสนี้:** การเปิดไฟล์ `.xlsx` กิจกรรมเดี่ยวและเปรียบเทียบใน Microsoft Excel / LibreOffice บนเครื่องจริง (ตรวจชีต หัวคอลัมน์ ค่าข้อมูล และความไม่ซ้ำของรายชื่อด้วย `openpyxl` ใน integration test แล้ว), การพิมพ์ไทยด้วย IME บนอุปกรณ์จริง/iOS Safari, Discord Bot unit tests, และ `check-tap-targets.mjs` บน E2E stack (จะตรวจครบใน Phase 07)
- **งานถัดไป — Phase 06A (ข้อ 37–46 เงินห้อง รับชำระ เครดิต และโอน):** ✅ ดำเนินการครบแล้ว (ดูหัวข้อ 12 ด้านล่าง)

---

## 12. รายงานผล Phase 06A — เงินห้อง รับชำระ เครดิต และโอน ข้อ 37–46 (✅ เสร็จสมบูรณ์)

**เลขตรวจรับที่ดำเนินการ:** ข้อ **37** (`FinanceDashboard` + `FinanceToolsCard`), **38** (`MyDebts` + `MyBillDetailSheet`), **39** (`CollectionList`), **40** (`CollectionDetail` + `ReceiveMoneyModal` + `ReceiveReviewPanel` + `WriteOffModal`), **41** (`IndividualAccounts` + `BulkReceiveSheet`), **42** (`IndividualAccountDetail` + `AccountSummaryCard`), **43** (`StudentStatement`), **44** (`PaymentHistory`), **45** (`/finance/transactions` + `/finance/transactions-legacy` redirect), **46** (`AddTransaction` โหมดโอนระหว่างกระเป๋า)

### 12.1 ไฟล์จริงที่แก้ไขและเพิ่มใหม่

**Backend (ช่องว่างที่พิสูจน์ได้จริงใน Production + ทดสอบยอดก่อน–หลังครบวงจร):**
- `backend/routers/finance/collections.py` — จับ `ValueError` → HTTP **400** ใน `update_collection` (แก้บั๊กจริงที่เดิมหลุดเป็น HTTP **500** เมื่อพยายามแก้ยอดแคมเปญหลังเริ่มรับเงินแล้ว หรือตั้งค่าปรับล่าช้าไม่ถูกต้อง)
- `backend/models/finance_schemas.py`, `backend/services/finance/collections.py` —
  - เพิ่ม `original_amount`, `paid_amount`, `written_off_amount` (optional backward-compatible) ใน `StudentDebtItem` และ `get_student_debts` / `get_my_debts` เพื่อให้หน้า `MyDebts` แยกยอดเต็ม/จ่ายแล้ว/ส่วนลด/คงค้างตรงสูตร 3 พจน์
  - เพิ่ม `total_students`, `paid_students`, `has_payments` ใน `FeeCollectionResponse` และ `get_all_collections` เพื่อให้การ์ดแสดงสัดส่วนชำระแล้วและล็อกช่องแก้ยอดกลางเมื่อเริ่มรับเงินแล้ว
  - เพิ่ม `title`, `amount`, `due_date`, `status` ใน `CollectionStatusResponse` และ `get_collection_status` พร้อมคืน 404 (`RoomNotFoundError`) เมื่อไม่พบแคมเปญในห้อง
- `backend/tests/test_phase06a_finance_core.py` — เพิ่ม integration tests 3 ชุดบน PostgreSQL จริง พิสูจน์ยอดก่อน–หลังทุกเคสห้ามหลุด: สร้างแคมเปญเลือกคนลำดับ 7–8 + เรียกเก็บเองรายคนยอดต่างกัน + แก้ยอดหลังรับเงินได้ 400 (ไม่ 500), จ่ายเจาะจงบิลที่สองโดยบิลแรกไม่ขยับ + ยอดเกินเก็บเครดิต (`DEP`) + ตัดหนี้/ส่วนลดคุมเพดานและเหตุผล + ย้อนรายการคืนยอดบิล/กระเป๋า/เครดิต/เอกสาร + กันย้อนซ้ำ 409 + idempotency replay & conflict 409, เติมเครดิตอัปเดตกระเป๋า+เครดิตพร้อมกัน + ใช้เครดิตปิดบิลไม่เพิ่มเงินสดรอบสอง + เดินบัญชีแยกรายคนและกรองช่วงอนาคตว่าง + รับเงินหลายคน idempotent + โอนระหว่างกระเป๋ากันโอนเข้าเดิม/ติดลบ/เกินยอดและคงเงินรวมเท่าเดิม

**Frontend (ยกเครื่องทุกหน้า Phase 06A เป็น SyncRoom v3 + แก้พฤติกรรมจริงทุกข้อ):**
- `frontend/src/types/finance.ts` — ซิงก์ฟิลด์ใหม่ของ `Collection`, `CollectionStatus`, `StudentDebtItem`
- `frontend/src/components/finance/MyBillDetailSheet.vue` *(ใหม่)* — แผ่นรายละเอียดบิลส่วนตัวของนักเรียน แยก `ยอดเต็ม` · `ชำระแล้ว` · `ส่วนลด/ตัดหนี้` · `ยอดคงค้างบิลนี้` · `เครดิตที่มี` · `เหลือจ่ายหากใช้เครดิต` และช่องทางชำระเงินของห้องพร้อมโหลด **PromptPay QR จริง** ผ่าน Blob URL (revoke อัตโนมัติเมื่อปิด/เปลี่ยน) ไม่มีรายชื่อเพื่อนหรือปุ่มรับเงิน
- `frontend/src/components/finance/ReceiveMoneyModal.vue`, `ReceiveReviewPanel.vue` — เพิ่มตัวเลือก **`เงินเกิน: ทอนเงินคืนผู้จ่าย`** แยกจากเก็บเป็นเครดิตและปฏิเสธยอดเกิน คำนวณเป็นสตางค์ (ส่งเงินสดสุทธิเข้ากระเป๋า + `excess_action='none'` ให้สมการ `รับสุทธิ + เครดิตที่ใช้ = ตัดบิล + เครดิตเพิ่ม` เป็นจริงเสมอ) และแสดง `เงินที่ยื่นให้` · `เงินทอนคืน` · `รับเงินจริง` ชัดเจนบนหน้าตรวจยอดก่อนยืนยัน
- `frontend/src/components/finance/BulkReceiveSheet.vue` — กรอง `visibleDebtors` ตาม `studentIds` ที่เลือกมา (แก้บั๊กเดิมที่เลือก 1 คนแต่ตารางแสดงลูกหนี้ทั้งห้อง)
- `frontend/src/components/finance/FinanceToolsCard.vue`, `AccountSummaryCard.vue` — ยกเครื่อง v3 และ emit `@navigate` เพื่อปิดแผ่นเครื่องมือมือถืออัตโนมัติ
- **ข้อ 37 (`FinanceDashboard.vue`):** เพิ่มปุ่มลัด `รายรับอื่น` (`/finance/income-batches/new`) แยกจากจ่าย/โอน, มุมมองส่วนตัวกดบิลเปิด `MyBillDetailSheet` (ไม่พาไปตารางลูกหนี้ห้อง), รองรับเปิด PromptPay QR จริงในแผ่นช่องทางชำระเงิน
- **ข้อ 38 (`MyDebts.vue`):** แตะบิลเปิด `MyBillDetailSheet` แสดงเฉพาะบิลของตนเองพร้อมวิธีชำระเงินและ QR จริง กลับมารายการตนเองทันทีโดยไม่เห็นชื่อเพื่อนหรือปุ่มรับเงิน
- **ข้อ 39 (`CollectionList.vue`):** ยกเครื่อง v3 แสดง `ชำระแล้ว X/Y คน`, เพิ่มช่องค้นหารายชื่อในทั้งโหมดระบุตัวบุคคลและเรียกเก็บเองรายคน (เลือกคนลำดับ 7+ จากรายชื่อ active ทั้งหมดได้สะดวก), ล็อกช่องแก้ยอดกลางเมื่อ `has_payments === true` พร้อมแจ้งเหตุผล
- **ข้อ 40 (`CollectionDetail.vue`):** ยกเครื่อง v3 แสดงชื่อแคมเปญจริงเป็น `h1`, แยก 404 เป็น `StateBlock`, เพิ่มแท็บกรองสถานะและช่องค้นหา, คงการล็อกบิลด้วย `payment_id` และแยกชำระ/ตัดหนี้/ส่วนลดครบถ้วน
- **ข้อ 41 (`IndividualAccounts.vue`):** ยกเครื่อง v3 พับกล่องสรุป 5 กล่องไว้ใน `<details>` (ไม่บังรายชื่อด้านล่าง), แสดงปุ่มกลุ่ม (`รับเงินที่เลือก`/`ออกใบแจ้งหนี้ที่เลือก`/`ตัดเครดิตที่เลือก`) เฉพาะเมื่อเลือกแล้ว และคงการ prune รายการเมื่อกรอง
- **ข้อ 42 (`IndividualAccountDetail.vue`):** ยกเครื่อง v3 พร้อม `PageIntro` `#เลขที่ ชื่อ` และแผงบิล/เครดิต/ประวัติรับเงินล่าสุด
- **ข้อ 43 (`StudentStatement.vue`):** ยกเครื่อง v3 พร้อม `PageIntro`, ตรวจช่วงวันที่ย้อนกลับก่อนยิง API และระบุคำอธิบายชัดเมื่อรายการอ้างอิงเอกสารเดียวกัน
- **ข้อ 44 (`PaymentHistory.vue`):** ยกเครื่อง v3 พร้อม `PageIntro`, คง cursor pagination, กลุ่มวันไทย, ยกเลิกพร้อมเหตุผล (`VoidReasonModal`) และหลักฐานตรงรายการ (`FinanceEvidenceModal`)
- **ข้อ 45 (`router/routes.ts`):** คง `/finance/transactions` และเพิ่ม `/finance/transactions-legacy` redirect ไป `/finance/documents` โดยไม่วนซ้ำ
- **ข้อ 46 (`AddTransaction.vue`):** ยกเครื่อง v3 แถบโหมดเดียวซิงก์ `?tab=`, แสดงยอดคงเหลือทั้งกระเป๋าต้นทางและปลายทาง, เตือนแบบสดเมื่อเลือกกระเป๋าเดิมหรือเกินยอดต้นทาง พร้อมสรุปยอดหลังโอนที่ยืนยันเงินรวมคงที่
- `frontend/src/views/__tests__/phase06aFinanceCore.spec.ts` — เพิ่ม 6 unit regression tests ครอบคลุมข้อ 38, 39, 40 (รวมโหมดทอนเงิน), 41 (BulkReceiveSheet 1 คน), 43 และ 46

### 12.2 หลักฐานวัดผลบน Chromium จริง (`vite preview`, 390×844 และ 1366×768)

> ใช้ route-intercepted fixture ข้อมูลสังเคราะห์ในหน่วยความจำเท่านั้น ไม่แตะฐานข้อมูลหรือบริการจริง

| หน้าจอ | 390 px Overflow (`doc` / `main`) | 390 px `h1` | 1366 px `h1` | ผลการโต้ตอบและเงื่อนไขตรวจรับ |
|---|---:|---|---|---|
| `/finance` (ข้อ 37) | 0 / 0 px | **362 × 33 px** | 928 × 37 px | ยอดเงิน + ปุ่มหลักนำหน้า · แยกจ่าย/โอน/รายรับอื่น · `hasBadText: false` |
| `/finance/my-debts` (ข้อ 38) | 0 / 0 px | **362 × 33 px** | 1014 × 37 px | กดบิลอยู่หน้าเดิม (`stayedOnMyDebts: true`) · แสดงยอดเต็ม/ลด (`showsOriginalAndDiscount: true`) · ไม่มีปุ่มรับเงิน (`noReceiveButton: true`) |
| `/finance/collections` (ข้อ 39) | 0 / 0 px | **362 × 33 px** | 628 × 37 px | การ์ด v3 แสดงสัดส่วนชำระแล้ว · ตั้งค่าล็อกยอดเมื่อมีรับเงินแล้ว |
| `/finance/collections/1` (ข้อ 40) | 0 / 0 px | **362 × 33 px** | 862 × 37 px | แสดงชื่อแคมเปญจริงเป็น `h1` ไม่หด · ล็อก `payment_id` ตอนรับเงิน |
| `/finance/individual-accounts` (ข้อ 41) | 0 / 0 px | **362 × 33 px** | 853 × 37 px | กล่องสรุป 5 กล่องพับอยู่ (`kpiCollapsed: true`) · ปุ่มกลุ่มแสดงเมื่อเลือก |
| `/finance/individual-accounts/4` (ข้อ 42) | 0 / 0 px | **362 × 33 px** | 739 × 37 px | หัวเรื่อง `#4 ชื่อ` เต็มกรอบ · แยกบิล/เครดิต/ประวัติชัด |
| `/finance/individual-accounts/4/statement` (ข้อ 43) | 0 / 0 px | **362 × 65 px** (ห่อ 2 บรรทัดสวย) | 852 × 37 px | กรองช่วงวันที่ + คำอธิบายอ้างอิงเอกสารเดียวกัน |
| `/finance/payment-history` (ข้อ 44) | 0 / 0 px | **362 × 33 px** | 1014 × 37 px | จัดกลุ่มวันไทย · ขยายบรรทัด · หลักฐาน/ยกเลิกพร้อมเหตุผล |
| `/finance/transactions-legacy` (ข้อ 45) | 0 / 0 px | **362 × 33 px** | 890 × 37 px | redirect ไป `/finance/documents` โดยไม่วนซ้ำ |
| `/finance/transactions/add?tab=transfer` (ข้อ 46) | 0 / 0 px | **362 × 33 px** | 672 × 37 px | โหมดเดียว · กันโอนเข้าตัวเอง (`transferSameAccountBlocked: true`) · `consoleErrors: []` ครบทั้ง 20 รอบ |

### 12.3 คำสั่งและผลทดสอบ (หลังแก้ไขทั้งหมด)

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Backend Pytest (ชุดการเงินหลักเดิม 10 ไฟล์) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_finance.py /app/tests/test_finance_http.py /app/tests/test_finance_payment_events.py /app/tests/test_finance_bulk_receive.py /app/tests/test_finance_individual_accounts.py /app/tests/test_finance_credits.py /app/tests/test_finance_bill_adjustments.py /app/tests/test_finance_custom_charges.py /app/tests/test_finance_me_endpoints.py /app/tests/test_finance_payment_history.py"` | ✅ **286 passed**, 0 failed |
| Backend Pytest (Phase 06A ใหม่) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_phase06a_finance_core.py"` | ✅ **3 passed**, 0 failed *(รวมทั้งหมด 289 passed)* |
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 321 ไฟล์ · `eslint` · `lint:thai` 305 ไฟล์ · `lint:colors` 307 ไฟล์ · `lint:palette` 307 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ **76 ไฟล์ · 781 tests passed**, 0 failed |
| Frontend Build | `cd frontend && npm run build-only` | ✅ ผ่าน (10.52s) |
| Chromium Verification | Playwright บน `vite preview` 10 เส้นทาง × 2 ขนาดจอ (390 / 1366 px) + interactive checks | ✅ ผ่านทุกเกณฑ์ (overflow 0/0 ครบทั้ง 20 รอบ, `consoleErrors: []`) |

### 12.4 ประเด็นที่ยังตรวจไม่ได้ใน Phase 06A และงานถัดไป
- **ยังไม่ได้ตรวจในเฟสนี้:** การพิมพ์ PDF ใบเสร็จ/ใบแจ้งหนี้ผ่าน Gotenberg จริง (จะตรวจใน Phase 06B/07), การทดสอบรับเงินผ่าน UI ร่วมกับ Backend จริงแบบ E2E (พิสูจน์ธุรกรรมยอดก่อน–หลังครบทุกกรณีแล้วใน `test_phase06a_finance_core.py` + 286 tests บน PostgreSQL จริง และพฤติกรรม UI ใน Vitest + Chromium), Discord Bot unit tests และ `check-tap-targets.mjs` บน E2E stack (จะตรวจครบใน Phase 07)
- **งานถัดไป — Phase 06B (ข้อ 47–58 เอกสาร เงินเข้าออก ค่าปรับ และส่งมอบ):** ✅ ดำเนินการครบแล้ว (ดูหัวข้อ 13 ด้านล่าง)

---

## 13. รายงานผล Phase 06B — เอกสาร เงินเข้าออก ค่าปรับ และส่งมอบ ข้อ 47–58 (✅ เสร็จสมบูรณ์)

**เลขตรวจรับที่ดำเนินการ:** ข้อ **47** (`ExpenseVoucherList`), **48** (`ExpenseVoucherCreate` + `ExpenseLineEditor`), **49** (`ExpenseVoucherDetail`), **50** (`IncomeBatchList`), **51** (`IncomeBatchCreate` + `IncomeLineEditor`), **52** (`IncomeBatchDetail`), **53** (`DocumentRegistry` + `DocumentFilters`), **54** (`DocumentDetail`), **55** (`LegacyReceiptRedirect`), **56** (`FineList`), **57** (`FineDetail`), **58** (`CustodyList` + `CustodyCard` + `HandoverModal`)

### 13.1 ไฟล์จริงที่แก้ไขและเพิ่มใหม่

**Backend (ช่องว่างที่พิสูจน์ได้จริงใน Production + ทดสอบครบวงจรบน PostgreSQL จริง):**
- `backend/services/finance_attachments.py` — ขยาย `list_attachments(..., include_related=True)` ให้รองรับ `owner_type="receipt"` (reuse `_refs_for_receipt` + `_fetch_attachments` ชุดเดียวกับตัวต่อท้าย PDF เพื่อให้ไฟล์แนบระดับเอกสาร PV/INC/REC และระดับบรรทัดตรงกัน 100%) และ `owner_type="student_payment"` (รวมหลักฐานจาก `student_payment`, `payment_event` ที่ตัดบิลนั้นในห้องเดียวกัน และ `receipt` ที่เกี่ยวข้อง)
- `backend/tests/test_phase06b_finance_docs_fines_custody.py` *(ใหม่)* — เพิ่ม integration tests 2 ชุดใหญ่บน PostgreSQL จริง + Pillow + Jinja/PDF HTML renderer พิสูจน์เงื่อนไขข้อ 47–58 ทุกข้อ:
  1. ใบสำคัญจ่าย 2 บรรทัดต่างกระเป๋า: บรรทัดที่ 2 เกินยอดกระเป๋า 2 → 400 และ**ไม่ตัดกระเป๋าใดเลย**; ใบจ่ายปกติ 2 บรรทัด (บรรทัด 2 `none`) → ตัดทั้ง 2 กระเป๋าถูกยอด, ออก CERT เฉพาะบรรทัด 2, อัปหลักฐานบน `pv_receipt_id` แล้วมองเห็นทั้งใน `attachments/receipt/{id}?include_related=true` และ `documents/payment_voucher/{id}`, `render_receipt_html` ฝังฟอนต์ไทย static (`data:font/ttf;base64,`) และไม่มี `{{` ค้าง, ยกเลิก PV คืนทั้งสองกระเป๋า+ยกเลิก PV/CERT พร้อมกัน และย้อนซ้ำได้ 409; ใบรับเงิน 2 หมวดเพิ่มยอดกระเป๋าโดยไม่เปลี่ยนหนี้นักเรียนและยกเลิกคืนยอดได้; เอกสารตาม `(doc_type, doc_id)` ประเภทผิดได้ 404 ไม่ตกไปเอกสารอื่น; `by-no` แยกเจอ (200) / ไม่เจอ (404) / รูปแบบผิด (400)
  2. ออกค่าปรับ 2 คนพร้อมวันเกิดเหตุ/ครบกำหนด → ได้ 2 บิล + 2 `INV-`, replay คีย์เดิมไม่ซ้ำ; ขอยกเว้นเกินยอด → 400, อนุมัติคำขอตัวเอง/ค่าปรับตัวเอง → **403**, ผู้มีสิทธิ์คนที่ 2 อนุมัติลดยอดจริง และอนุมัติซ้ำ → 400; ชำระ**เฉพาะค่าปรับ**ผ่าน `POST /payment-events` (`bill_selection='manual'`, `bill_ids=[fine.student_payment_id]`) โดยบิลโครงการอื่นของคนเดียวกันไม่ขยับ, สลิปบน `payment_event` แสดงผ่าน `attachments/student_payment/{id}?include_related=true`, และย้อน payment event คืนยอดค่าปรับกลับเต็ม 700 (`issued`); เงินสดรอส่งมอบกันยอดเกิน (400), ส่งมอบปกติยอดรวมทุกกระเป๋าคงที่และรายได้รวมเพิ่ม `0.00`, ยกเลิกส่งมอบคืนยอดทั้งสองกระเป๋าและย้อนซ้ำ idempotent ไม่คืนยอดเบิ้ล

**Frontend (ยกเครื่องทุกหน้า Phase 06B เป็น SyncRoom v3 + ปิดบั๊กจริงทุกข้อ):**
- **ข้อ 47 (`ExpenseVoucherList.vue`):** ยกเครื่องเป็น v3 (`PageIntro`, `sr-card`, `SrIcon`, `sr-tag`), ถอดปุ่มรีเฟรชออกจากหัวหน้า, พับ `PeriodPicker` + ตัวกรองสถานะใน `<details>` พร้อมป้ายสรุปงวด, แสดงยอดรวมของรายการที่ผ่านตัวกรอง (รวมช่วงว่าง = 0 ใบ / ฿0.00), เพิ่มการ์ดมือถืออ่านผู้รับเงินและยอดก่อน
- **ข้อ 48 (`ExpenseVoucherCreate.vue`, `ExpenseLineEditor.vue`):** ปรับกล่องเตือนเงินไม่พอให้แยกบรรทัดรายกระเป๋าชัดเจน และแสดงยอดคงเหลือในตัวเลือกกระเป๋าแยกของแต่ละบรรทัด
- **ข้อ 49 (`ExpenseVoucherDetail.vue`):** ยกเครื่องเป็น v3 (`PageIntro` ใช้เลข PV เป็น `h1` เต็มบรรทัดแก้หัวเรื่องหด 61×156 px → 362×33 px), **ปิดบั๊กไฟล์แนบหาย**โดยเพิ่ม `<FinanceEvidence owner-type="receipt" :owner-id="detail.pv_receipt_id" include-related />`, เพิ่มปุ่ม **`ยกเลิกใบสำคัญจ่าย`** (`VoidReasonModal` → `voidExpenseVoucher` แทนข้อความค้าง P6.1), และเพิ่มการ์ดรายบรรทัดบนมือถือ
- **ข้อ 50 (`IncomeBatchList.vue`):** ยกเครื่องเป็น v3 แยกคำและป้าย `รายรับอื่น (INC) · แยกจากบิลนักเรียน` ชัดเจน, พับตัวกรองวันที่/สถานะใน `<details>`, เพิ่มการ์ดมือถืออ่านแหล่งที่มาและยอดก่อน
- **ข้อ 51 (`IncomeLineEditor.vue`):** ยกเครื่องเป็น v3 ให้เข้าชุดกับ `ExpenseLineEditor` (พื้นที่แตะ ≥44 px, คง `data-test` ครบ)
- **ข้อ 52 (`IncomeBatchDetail.vue`):** ยกเครื่องเป็น v3 (`PageIntro` ใช้เลข INC เป็น `h1` เต็มบรรทัด), ส่ง `include-related` ให้ `FinanceEvidence`, เพิ่มปุ่ม **`ยกเลิกใบรับเงิน`** (`VoidReasonModal` → `voidIncomeBatch`), และการ์ดรายบรรทัดบนมือถือ
- **ข้อ 53 (`DocumentRegistry.vue`, `DocumentFilters.vue`):** เพิ่มปุ่ม **`ล้างที่เลือก`** คู่กับ `พิมพ์ชุด (N)` เพื่อให้เลือกทั้งหมดแล้วยกเลิกเหลือ 0 ได้ในปุ่มเดียว และเพิ่มปุ่มลัด **`ทุกชนิด · ทุกสถานะ`** ในแผ่นตัวกรองพร้อมปรับคำปุ่มรีเซ็ตให้ตรงชุดค่าเริ่มต้น 5 ชนิด
- **ข้อ 54 (`DocumentDetail.vue`):** ยกเครื่องเป็น v3 (`PageIntro` ใช้เลขเอกสารเป็น `h1` เต็มบรรทัด), แยก 404 (ประเภทกับ ID ไม่ตรงกัน) เป็น `StateBlock` "ไม่พบเอกสารนี้" พร้อมทางกลับทะเบียน (ไม่แสดงเอกสารอื่น), การ์ดรายบรรทัดบนมือถือ, คงการยกเลิกตาม `void_target`
- **ข้อ 55 (`LegacyReceiptRedirect.vue`):** ยกเครื่องเป็น v3, แปลง URI อย่างปลอดภัย, รองรับทั้ง **404** และ **400** (เลขสะกดผิดรูปแบบ) เป็นหน้า "ไม่พบเอกสารเลขที่นี้" พร้อมปุ่มกลับทะเบียน (ไม่ค้างปุ่มลองใหม่ที่จะพังซ้ำ)
- **ข้อ 56 (`FineList.vue`):** ยกเครื่องเป็น v3, เพิ่มช่องค้นหานักเรียนในแผ่นออกค่าปรับหลายคน + ตรวจ `due_date >= incident_date`, ปรับข้อความเตือนสุภาพ, แยกหมวดคำขอยกเว้นกับคำขอคืนเงินชัดเจนพร้อมปิดปุ่มอนุมัติคำขอของตัวเอง
- **ข้อ 57 (`FineDetail.vue`):** ยกเครื่องเป็น v3, เปลี่ยนการชำระค่าปรับมาใช้ **`ReceiveMoneyModal`** โดยล็อก `:initial-bill-id="fine.student_payment_id"` (ตัดเฉพาะค่าปรับใบนี้ + มี preview/idempotency/เครดิต/สลิป + ย้อนรายการได้ครบ), ส่ง `include-related` ให้ `FinanceEvidenceModal`, แยก 404 ชัดเจน
- **ข้อ 58 (`CustodyList.vue`, `CustodyCard.vue`, `HandoverModal.vue`):** ยกเครื่องเป็น v3 แสดงสรุปแยก `เงินในมือผู้ถือรอส่งมอบ` · `ยอดในกระเป๋าหลักของห้อง` · `เงินรวมทั้งหมดของห้อง` ชัดเจน, แสดงยอดคงเหลือของกระเป๋าหลักในตัวเลือก, ตรวจเพดานยอดเกินทั้งสองทิศทาง (`out` และ `in`), และแก้ป้ายเคลื่อนไหวที่เดิมขึ้น `ยังไม่นำส่ง` ผิดบนรายการนำส่งแล้วให้เป็น `นำส่งแล้ว` / `รับมอบเข้ามือ`
- `frontend/src/views/__tests__/phase06bFinanceDocsFinesCustody.spec.ts` *(ใหม่)* — เพิ่ม 6 unit regression tests ครอบคลุมข้อ 49, 54, 55, 56, 57, 58

### 13.2 หลักฐานวัดผลบน Chromium จริง (`vite preview`, 390×844 และ 1366×768)

> ใช้ route-intercepted fixture ข้อมูลสังเคราะห์ในหน่วยความจำเท่านั้น ไม่แตะฐานข้อมูลหรือบริการจริง

| หน้าจอ | 390 px Overflow (`doc` / `main`) | 390 px `h1` | 1366 px `h1` | ผลการโต้ตอบและเงื่อนไขตรวจรับ |
|---|---:|---|---|---|
| `/finance/expense-vouchers` (ข้อ 47) | 0 / 0 px | **362 × 33 px** | 859 × 37 px | ตัวกรองพับได้ · การ์ดมือถืออ่านผู้รับ+ยอดก่อน |
| `/finance/expense-vouchers/new` (ข้อ 48) | 0 / 0 px | **362 × 33 px** | 498 × 37 px | ยอดปุ่มตามยอดรวมสด · แสดงยอดกระเป๋าแยกทุกบรรทัด |
| `/finance/expense-vouchers/1` (ข้อ 49) | 0 / 0 px | **362 × 33 px** *(เดิม 61×156)* | 533 × 37 px | หัวเรื่องเต็มบรรทัด · แสดง CERT + ไฟล์แนบ `pv_receipt_id` + ปุ่มยกเลิก |
| `/finance/income-batches` (ข้อ 50) | 0 / 0 px | **362 × 33 px** | 849 × 37 px | แยกป้าย `รายรับอื่น (INC)` ออกจากบิลนักเรียน |
| `/finance/income-batches/new` (ข้อ 51) | 0 / 0 px | **362 × 33 px** | 520 × 37 px | โครง v3 + `IncomeLineEditor` 44 px · หลายหมวดต่อใบ |
| `/finance/income-batches/1` (ข้อ 52) | 0 / 0 px | **362 × 33 px** | 554 × 37 px | หัวเรื่องเต็มบรรทัด · แสดงหมวด/กระเป๋า/หลักฐาน + ปุ่มยกเลิก |
| `/finance/documents` (ข้อ 53) | 0 / 0 px | **362 × 33 px** | 890 × 37 px | เลือกทั้งหมด → กด `ล้างที่เลือก` กลับ 0 (`selectAllVisible: true, hasClear: true, cleared: true`) |
| `/finance/documents/payment_voucher/401` (ข้อ 54) | 0 / 0 px | **362 × 33 px** | 560 × 37 px | หัวเรื่องเต็มบรรทัด · จับคู่ `(doc_type, doc_id)` + ปุ่มยกเลิกตาม `void_target` |
| `/finance/documents/by-no/REC-2569-9999` (ข้อ 55) | 0 / 0 px | **362 × 33 px** | 852 × 37 px | แสดง "ไม่พบเอกสารเลขที่นี้" พร้อมปุ่มกลับทะเบียน |
| `/finance/fines` (ข้อ 56) | 0 / 0 px | **362 × 33 px** | 725 × 37 px | แยกแท็บรายการ/รออนุมัติ/ประเภท · เลือกหลายคนได้ |
| `/finance/fines/1` (ข้อ 57) | 0 / 0 px | **362 × 65 px** (ห่อ 2 บรรทัดสวย) | 714 × 37 px | รับชำระล็อก `initialBillId` เฉพาะค่าปรับ + หลักฐาน `include-related` |
| `/finance/custody` (ข้อ 58) | 0 / 0 px | **362 × 33 px** | 819 × 37 px | แยกยอดในมือผู้ถือ/กระเป๋าหลัก/รวมทั้งห้อง · `hasBadText: false` ครบ 24 รอบ |

### 13.3 คำสั่งและผลทดสอบ (หลังแก้ไขทั้งหมด)

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Backend Pytest (ชุดเอกสาร/ใบจ่าย/ใบรับ/ค่าปรับ/ส่งมอบ/void/แนบไฟล์เดิม 13 ไฟล์) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_finance_expense_voucher.py /app/tests/test_finance_income_batch.py /app/tests/test_finance_document_registry.py /app/tests/test_finance_document_void_target.py /app/tests/test_finance_void_engine.py /app/tests/test_finance_void_guards.py /app/tests/test_finance_custody.py /app/tests/test_fines_issue.py /app/tests/test_fine_edit_cancel.py /app/tests/test_fine_payments_credits.py /app/tests/test_fine_waivers.py /app/tests/test_fine_refunds.py /app/tests/test_document_attachments.py"` | ✅ **147 passed**, 0 failed |
| Backend Pytest (Phase 06B ใหม่) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_phase06b_finance_docs_fines_custody.py"` | ✅ **2 passed**, 0 failed *(รวมทั้งหมด 149 passed)* |
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 322 ไฟล์ · `eslint` · `lint:thai` 306 ไฟล์ · `lint:colors` 308 ไฟล์ · `lint:palette` 308 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ **77 ไฟล์ · 787 tests passed**, 0 failed |
| Frontend Build | `cd frontend && npm run build-only` | ✅ ผ่าน (10.11s) |
| Chromium Verification | Playwright บน `vite preview` 12 เส้นทาง × 2 ขนาดจอ (390 / 1366 px) + interactive check | ✅ ผ่านทุกเกณฑ์ (overflow 0/0 ครบทั้ง 24 รอบ, `hasBadText: false`, 0 JS errors) |

### 13.4 ประเด็นที่ยังตรวจไม่ได้ใน Phase 06B และงานถัดไป
- **ยังไม่ได้ตรวจในเฟสนี้:** การแปลง PDF จริงผ่าน container Gotenberg (`docker-compose.pdf.yml` ไม่ได้สตาร์ตในสภาพแวดล้อมทดสอบนี้ — พิสูจน์ HTML template + ฟอนต์ไทย static base64 + การต่อท้ายรูป/PDF ด้วย `pypdf` ใน `test_document_attachments.py` และ `test_phase06b_finance_docs_fines_custody.py` แล้ว), การทดสอบ E2E กับ Backend จริง + `check-tap-targets.mjs` และ Discord Bot unit tests (จะตรวจครบใน Phase 07)
- **งานถัดไป — Phase 06C (ข้อ 59–67):** ✅ ดำเนินการครบแล้ว (ดูหัวข้อ 14 ด้านล่าง)

---

## 14. รายงานผล Phase 06C — งบประมาณ อายุหนี้ งบการเงิน ใบรับทราบ ปิดงวด และตั้งค่าการเงิน ข้อ 59–67 (✅ เสร็จสมบูรณ์)

**เลขตรวจรับที่ดำเนินการ:** ข้อ **59** (`BudgetList`), **60** (`ReceivablesAging`), **61** (`FinancialStatements` + `StatementTable`), **62** (`AckList` + `AckIssueModal`), **63** (`AckDetail`), **64** (`MonthlyReportList`), **65** (`MonthlyReportWizard` โหมดสร้างใหม่), **66** (`MonthlyReportWizard` โหมดตรวจยอด/ปิดงบ + `CashCountPanel`), **67** (`FinanceSettings` + `PaymentChannelsSettings`) และคอมโพเนนต์ร่วม `PeriodPicker`

### 14.1 ไฟล์จริงที่แก้ไขและเพิ่มใหม่

**Backend (ช่องว่างที่พิสูจน์ได้จริง + ทดสอบครบวงจรบน PostgreSQL จริง):**
- `backend/services/finance/receivables.py` — เปลี่ยนค่าปริยาย `as_of` ใน `get_receivables_aging` และ `get_fine_summary` จาก `date.today()` (ขึ้นกับโซนเวลาของ container) เป็น `datetime.now(THAI_TZ).date()` ให้ยึดปฏิทิน `Asia/Bangkok` ตรงตามกฎทั้งระบบ
- `backend/tests/test_phase06c_finance_reports_settings.py` *(ใหม่)* — เพิ่ม integration tests 2 ชุดใหญ่บน PostgreSQL จริง พิสูจน์เงื่อนไขข้อ 59–67 ทุกข้อ:
  1. **ข้อ 59–61 (งบประมาณ · อายุหนี้ · งบการเงิน):** ตั้งงบรายเดือนจริง, กันช่วงย้อนกลับ (422) และงบซ้ำช่วงเดิม (400), รายจ่ายจริงเกินวงเงินขึ้น `is_over=True`/`over_count=1`/`remaining=-150`, กรองช่วงคาบเกี่ยว 1 วันยังเห็นงบ, ช่วงอนาคตว่างคืน 0, soft delete เซ็ต `deleted_at IS NOT NULL`; อายุหนี้แยกโครงการ/ค่าปรับ ตรง `as_of`, วันครบกำหนดตรงวัน (`as_of == due_date`) = `not_due` (0 วัน), เลื่อน `as_of` +40 วันเปลี่ยนถังเป็น `31_60` ถูกต้อง, คนนอกได้ **403**; งบการเงินเทียบสมุดบัญชีคู่ `journal_lines` จริง — งบทดลอง `Dr == Cr` และตรงผลรวม SQL, งบกำไรขาดทุน `net_income == revenue - expense` (ไม่นับยอดยกมา/โอนระหว่างกระเป๋า/เติมเครดิต), งบดุล `assets == liabilities + equity + retained_earnings` โดยนับหนี้สินเงินรับล่วงหน้า (`2099`) ถูกต้อง (`is_balanced=True`), วันก่อน cutoff (`2026-08-31`) คืนว่างพร้อมหมายเหตุภาษาไทยทั้ง 3 งบ และช่วงอนาคตว่างคืน 0
  2. **ข้อ 62–67 (ใบรับทราบ · รายงานปิดงบ · ตั้งค่าและช่องทาง):** เลือก 0 คนได้ 400, ออก ACK 2 คนพร้อม `include_invoice=True` + replay คีย์เดิมได้ใบเดิม + คีย์เดิมเปลี่ยนรายชื่อได้ 409, รับชำระเงินให้คนที่ 1 ภายหลังแล้วยอดใน ACK เดิมยังเป็น snapshot เดิมไม่เปลี่ยน, เลขผิดได้ 404 (ไม่ตกไปใบแรก), คนนอกได้ 403, ยกเลิกเก็บ `finance_ack_entries` ไว้และย้อนซ้ำได้ 409; สร้างร่าง RPT (`closing = opening + income - expense`), ซ้ำงวดเดิมได้ 409, ปิดงบยอดไม่ตรงได้ 400, ยอดตรงปิดเป็น `final` (`variance == 0`) และปิดซ้ำได้ 409, งวดถัดไปรับยอดยกมาจากงวดก่อนที่ปิดแล้ว, ยกเลิกฉบับล่าสุดแล้วสร้างใหม่ได้ `-v2`, ID ไม่มีอยู่ได้ 404, `render_receipt_html` ฝังฟอนต์ไทย static (`data:font/ttf;base64,`) ไม่มี `{{` ค้าง; เพิ่มหมวดใหม่เห็นทันทีใน `/finance/categories`, ซิงก์นักเรียนลง `finance_people`, บันทึก `receipt_note` และค่าเริ่มต้น, เพิ่มช่องทาง PromptPay/โอน (เลขเต็มไม่รั่วใน JSON), สลับช่องทางหลัก และสร้าง PromptPay QR SVG จริง (200)

**Frontend (ยกเครื่องทุกหน้า Phase 06C เป็น SyncRoom v3 + ปิดบั๊กจริงทุกข้อ):**
- `frontend/src/components/finance/PeriodPicker.vue`, `frontend/src/components/finance/StatementTable.vue` — ยกเครื่องสไตล์ SyncRoom v3 (`sr-card`, `SrIcon`, ปุ่มโหมด `bg-brand`, การ์ดมือถือ v3)
- **ข้อ 59 (`BudgetList.vue`):** ยกเครื่องเป็น v3 (`PageIntro title="งบประมาณ"`, `sr-card`, `SrIcon`, `sr-tag`), แก้บั๊ก `formWarning` ที่เดิมเตือนซ้ำกับตัวเองตอนแก้ไขงบ (`b.id !== editingId.value`), เพิ่มคำเตือนเมื่อช่วงวันที่คาบเกี่ยวกับงบอื่นของหมวดเดียวกัน, และปรับแบนเนอร์ `?over=1` ให้ปุ่ม `ล้างตัวกรอง` กดง่าย (≥44 px)
- **ข้อ 60 (`ReceivablesAging.vue`):** ยกเครื่องเป็น v3, เพิ่มการ์ดมือถือ (`lg:hidden`) ทั้งส่วนสรุปตามถังอายุหนี้และรายละเอียดรายบิล, เพิ่มปุ่ม **`ส่งออกตามที่กรอง (CSV)`** ที่ส่งออกไฟล์ UTF-8 BOM ตามรายการที่เห็นจริง (เคารพทั้งตัวกรองโครงการ/ค่าปรับและจำนวนวันเลยกำหนด ณ `as_of`), และแก้ปุ่ม **`สมุดบัญชี Excel`** ให้ใช้เดือน/ปีของ `asOf` ที่เลือก (แทน `todayIso()`)
- **ข้อ 61 (`FinancialStatements.vue`):** ยกเครื่องเป็น v3 (`PageIntro title="งบการเงิน"`, `sr-card`, `SrIcon`, `sr-tag`), แก้ปี ค.ศ. `2026` ในข้อความว่างเป็น พ.ศ. `2569` (`1 ก.ย. 2569`), และแสดงผลต่างเดบิต−เครดิตกับป้ายสมดุลบัญชีคู่จากสมุดบัญชีจริง
- **ข้อ 62 (`AckList.vue`, `AckIssueModal.vue`):** ยกเครื่องเป็น v3, ถอดปุ่มรีเฟรชซ้ำซ้อนออกจากหัวหน้า, เพิ่มการ์ดมือถือรายใบใน `AckList`, ใน `AckIssueModal` เพิ่มช่องค้นหาผู้ค้างชำระ (เมื่อ >5 คน), แจ้งชัดเจนเมื่อไม่มีผู้ค้างชำระในห้อง, และกันการออกใบเมื่อเลือก 0 คน
- **ข้อ 63 (`AckDetail.vue`):** ยกเครื่องเป็น v3 (`PageIntro` ใช้เลขที่ใบรับทราบเป็น `h1` เต็มบรรทัด + ลิงก์กลับ), แก้ `receiptNo` ให้เป็น `computed` + `watch` + `createLatestGuard()` (สลับเลขเอกสารผ่าน router แล้วโหลดใหม่ถูกต้องเสมอ), เพิ่มการ์ดมือถือรายชื่อผู้ค้าง snapshot, และแยก 404 เป็น `StateBlock` "ไม่พบเอกสารเลขที่นี้"
- **ข้อ 64 (`MonthlyReportList.vue`):** ยกเครื่องเป็น v3, ถอดปุ่มรีเฟรชออกจากหัวหน้า, เปลี่ยนตัวกรองสถานะเป็นปุ่มพิล v3, และเพิ่มการ์ดมือถือที่ชูงวด (เดือน ปี พ.ศ.) · รุ่น (`report_no`) · สถานะ · เงินสดปิด/นับได้/ผลต่าง
- **ข้อ 65–66 (`MonthlyReportWizard.vue`, `CashCountPanel.vue`):** ยกเครื่องเป็น v3 ทั้ง 2 โหมด, โหมดสร้างใหม่โหลดรายการของปีที่เลือกและแสดงกล่อง **`งวดนี้มีรายงาน ... อยู่แล้ว`** พร้อมปุ่มเปิดงวดเดิมทันที (กดแล้วไปงวดเดิมแทนการสร้างซ้ำ/ชน 409), โหมดรายละเอียดคงโฟกัสช่องนับเงินสดจริง `#cash-count-input` ไม่หลุดขณะพิมพ์ (`2,035` เทียบ `20,350` แสดงส่วนต่าง `−฿18,315.00` และปิดปุ่ม `ปิดงบ` จนกว่าจะกรอก `20350.00`), และล็อกช่องกรอกเมื่อปิดงบหรือยกเลิกแล้ว
- **ข้อ 67 (`FinanceSettings.vue`, `PaymentChannelsSettings.vue`):** ยกเครื่องเป็น v3, พับหมวดรอง **`ผู้เกี่ยวข้องทางการเงิน`** และ **`ค่าเริ่มต้นการรับเงินและท้ายใบเสร็จ`** ใน `<details>` พร้อมป้ายสรุปจำนวน/สถานะ, รวม 3 การ์ดทางเข้า (`เงินสดรอส่งมอบ` · `ใบสำคัญจ่าย` · `ใบรับเงิน`) เป็นกริด 3 คอลัมน์กระชับ, ซิงก์ `?tab=channels`, และคงมาตรการความปลอดภัย QR (`<img>` + Blob URL + `revokeObjectURL` ไม่มี `<svg>` ใน DOM) ครบถ้วน
- `frontend/src/views/__tests__/phase06cFinanceReportsSettings.spec.ts` *(ใหม่)* — เพิ่ม 6 unit regression tests ครอบคลุมข้อ 59–67 ทุกข้อ

### 14.2 หลักฐานวัดผลบน Chromium จริง (`vite preview`, 390×844 และ 1366×768)

> ใช้ route-intercepted fixture ข้อมูลสังเคราะห์ในหน่วยความจำเท่านั้น ไม่แตะฐานข้อมูลหรือบริการจริง

| หน้าจอ | 390 px Overflow (`doc` / `main`) | 390 px `h1` | 1366 px `h1` | ผลการโต้ตอบและเงื่อนไขตรวจรับ |
|---|---:|---|---|---|
| `/finance/budgets?over=1` (ข้อ 59) | 0 / 0 px | **362 × 33 px** | 857 × 37 px | แบนเนอร์เกินงบแสดงและล้างตัวกรองได้ (`overBanner: true, clearedOver: true`) |
| `/finance/aging` (ข้อ 60) | 0 / 0 px | **362 × 33 px** | 634 × 37 px | การ์ดมือถือทั้งสรุปถังและรายบิล · ส่งออกตามที่กรอง + Excel ตาม `asOf` |
| `/finance/statements` (ข้อ 61) | 0 / 0 px | **362 × 33 px** | 859 × 37 px | 3 งบจากบัญชีคู่จริง · ป้ายสมดุลและหมายเหตุ clamp ชัดเจน |
| `/finance/acknowledgements` (ข้อ 62) | 0 / 0 px | **362 × 33 px** | 805 × 37 px | การ์ดมือถือ + ตารางเดสก์ท็อป · ไม่มีปุ่มรีเฟรชซ้ำซ้อน |
| `/finance/acknowledgements/ACK-2569-0004` (ข้อ 63) | 0 / 0 px | **362 × 33 px** | 586 × 37 px | หัวเรื่องเลข ACK เต็มบรรทัด · การ์ดรายชื่อ snapshot บนมือถือ |
| `/finance/monthly-reports` (ข้อ 64) | 0 / 0 px | **362 × 33 px** | 831 × 37 px | ชูงวด รุ่น สถานะ ยอดปิดงบ/นับได้/ผลต่าง |
| `/finance/monthly-reports/new?year=2569&month=11` (ข้อ 65) | 0 / 0 px | **362 × 33 px** | 528 × 37 px | ตรวจพบงวด พ.ย. ที่มีอยู่แล้ว (`existingBanner: true`) พร้อมปุ่มเปิดงวดเดิม |
| `/finance/monthly-reports/2` (ข้อ 66) | 0 / 0 px | **362 × 33 px** | 629 × 37 px | พิมพ์ `2,035` โฟกัสไม่หลุด (`focused: true`) · ส่วนต่าง `−฿18,315.00` · ปิดปุ่มเมื่อต่างและเปิดเมื่อ `20350.00` |
| `/finance/settings` (ข้อ 67) | 0 / 0 px | **362 × 33 px** | 790 × 37 px | พับหมวดรองทั้งสอง (`peopleCollapsed: true, defaultsCollapsed: true`) · `hasBadText: false`, `consoleErrors: []` ครบ 18 รอบ |

### 14.3 คำสั่งและผลทดสอบ (หลังแก้ไขทั้งหมด)

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Backend Pytest (ชุดงบ/อายุหนี้/งบการเงิน/ACK/ปิดงบ/ตั้งค่า/ช่องทาง/QR เดิม 9 ไฟล์) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_finance_budgets.py /app/tests/test_receivables_aging.py /app/tests/test_finance_statements.py /app/tests/test_finance_acknowledgements.py /app/tests/test_finance_monthly_reports.py /app/tests/test_finance_people.py /app/tests/test_finance_payment_channels.py /app/tests/test_finance_qr.py /app/tests/test_finance_invoice_channels_ack.py"` | ✅ **235 passed**, 0 failed |
| Backend Pytest (Phase 06C ใหม่) | `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "export PYTHONDONTWRITEBYTECODE=1 && python -m pytest -p no:cacheprovider -v /app/tests/test_phase06c_finance_reports_settings.py"` | ✅ **2 passed**, 0 failed *(รวมทั้งหมด 237 passed)* |
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 323 ไฟล์ · `eslint` · `lint:thai` 307 ไฟล์ · `lint:colors` 309 ไฟล์ · `lint:palette` 309 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ **78 ไฟล์ · 793 tests passed**, 0 failed |
| Frontend Build | `cd frontend && npm run build-only` | ✅ ผ่าน (10.41s) |
| Chromium Verification | Playwright บน `vite preview` 9 เส้นทาง × 2 ขนาดจอ (390 / 1366 px) + interactive checks | ✅ ผ่านทุกเกณฑ์ (overflow 0/0 ครบทั้ง 18 รอบ, `hasBadText: false`, 0 JS errors) |

### 14.4 ประเด็นที่ยังตรวจไม่ได้ใน Phase 06C และงานถัดไป
- **ยังไม่ได้ตรวจในเฟสนี้:** การแปลง PDF จริงผ่าน container Gotenberg (`docker-compose.pdf.yml` ไม่ได้สตาร์ตในสภาพแวดล้อมทดสอบนี้ — พิสูจน์ HTML template + ฟอนต์ไทย static base64 ใน `test_phase06c_finance_reports_settings.py` แล้ว), การทดสอบ E2E กับ Backend จริง + `check-tap-targets.mjs` และ Discord Bot unit tests
- **งานถัดไป — Phase 07:** ✅ ดำเนินการครบแล้ว (ดูหัวข้อ 15 ด้านล่าง)

---

## 15. รายงานผล Phase 07 — ตรวจซ้ำทุกลิงก์ 01–67 บทบาทจริง การเข้าถึง ภาพเทียบหน้าสำคัญ งานที่เหลือ และวิธีย้อนการแก้ (✅ เสร็จสมบูรณ์)

**ขอบเขตและเลขตรวจรับที่ดำเนินการ:** ตรวจซ้ำครบทั้ง **67 ลิงก์ (ข้อ 01–67)** + **8 เส้นทาง Legacy Redirects** (`/start`, `/app`, `/finance/transactions`, `/finance/transactions-legacy`, `/finance/debtors`, `/finance/credits`, `/finance/receipts`, `/finance/receipts/:receiptNo`), บทบาทจริง 4 กลุ่ม (`president/admin`, `treasurer`, `EXPORT_STUDENTS` อย่างเดียว, `student`), การเข้าถึงและพื้นที่แตะ `≥44×44 px` ที่ 360 px, E2E กับ Backend + PostgreSQL จริง, Discord Bot unit tests, Agent Skills gate และตรวจภาพเทียบหน้าสำคัญด้วยตาทั้งมือถือ (390 px) และเดสก์ท็อป (1366 px)

### 15.1 ข้อบกพร่องจริงที่พบและปิดใน Phase 07 (ไฟล์จริงที่แก้ไข)

**Frontend (สิทธิ์การเข้าถึง · การแสดงผล · พื้นที่แตะ 44×44 px WCAG 2.5.5):**
- `frontend/src/views/finance/IncomeBatchCreate.vue`, `frontend/src/views/finance/ExpenseVoucherCreate.vue` — เลื่อน `<StateBlock v-if="!canManageFinance">` ขึ้นก่อน `SkeletonRows`/`hasError`, ซ่อนแถบสลับประเภทเมื่อไม่มีสิทธิ์ และข้าม `fetchInitData()` ใน `onMounted` เพื่อไม่ให้สมาชิกทั่วไปยิงคำขอที่ไม่มีสิทธิ์เมื่อเปิด URL ตรง (ข้อ 48, 51)
- `frontend/src/views/finance/DocumentRegistry.vue` — ปรับ `channelLabel` เป็น `channelId == null` (กันได้ทั้ง `null` และ `undefined` ไม่ให้แสดง `#undefined` บนคอลัมน์ช่องทาง) และปรับลิงก์เลขเอกสารบนการ์ดมือถือให้ `min-h-11`
- `frontend/src/assets/main.css` — เพิ่ม `min-height: 44px` ให้ `.sr-brand`, เพิ่ม `min-width: 44px` ให้ `.sr-top-room`, `.sr-link` และ `.sr-tabs button`
- `frontend/src/layouts/MainLayout.vue`, `frontend/src/views/Dashboard.vue`, `frontend/src/views/schedules/ScheduleManager.vue`, `frontend/src/views/tasks/TaskList.vue`, `frontend/src/views/students/StudentList.vue`, `frontend/src/views/students/StudentProfile.vue`, `frontend/src/views/students/ExportStudent.vue`, `frontend/src/views/actions/SendMessage.vue`, `frontend/src/components/discord/DiscordConnectGuide.vue`, `frontend/src/views/settings/AcademicPeriods.vue`, `frontend/src/views/settings/AuditLogs.vue`, `frontend/src/views/auth/Onboarding.vue`, `frontend/src/views/account/AccountView.vue`, `frontend/src/components/finance/ExpenseLineEditor.vue` — ถอดคลาส `!min-h-9`/`!min-h-10` ที่บีบปุ่มและลิงก์ต่ำกว่า 44 px, ปรับปุ่มเลือก 7 วันใน `ScheduleManager` ให้เลื่อนแนวนอนบนจอ 360 px (`min-w-11 min-h-11`), ปรับปุ่มจัดลำดับคอลัมน์ใน `ExportStudent` เป็น `h-11 w-11`, และปรับ `<summary>` ให้สูง `≥44 px` จน `check-tap-targets.mjs` ผ่าน 100% ทุกหน้า
- `frontend/e2e/smoke.spec.ts` — ปรับข้อความตรวจหน้า 404 ให้ตรง `NotFound.vue` รุ่น SyncRoom v3 (`ไม่พบหน้านี้` / `กลับหน้าแรก`)

**Backend:**
- `backend/tests/test_route_auth_audit.py` — อัปเดต `expected = 257` (จาก 255) พร้อมบันทึกรายการ 2 authenticated routes ที่เพิ่มใน Phase 03 (`PUT .../tasks/{task_id}/my-status` และ `PATCH .../tasks/{task_id}/pending`) โดยทุก route ผ่านการตรวจ `Depends(get_current_user)` และ allowlist ครบ 4/4

### 15.2 คำสั่งและผลทดสอบครบทุกเครื่องมือใน repo

| ชุดตรวจ | คำสั่งที่รัน | ผลลัพธ์ |
|---|---|---|
| Frontend Type-check | `cd frontend && npm run type-check` | ✅ ผ่าน (0 errors) |
| Frontend Lint (5 ด่าน) | `cd frontend && npm run lint` | ✅ ผ่าน (`oxlint` 323 ไฟล์ 0 errors/warnings · `eslint` · `lint:thai` 307 ไฟล์ · `lint:colors` 309 ไฟล์ · `lint:palette` 309 ไฟล์) |
| Frontend Unit Tests | `cd frontend && npm run test:unit -- --run` | ✅ **78 ไฟล์ · 793 tests passed**, 0 failed |
| Frontend Production Build | `cd frontend && npm run build-only` | ✅ ผ่าน (10.29s · 440 modules) |
| Playwright E2E Smoke (Backend + PostgreSQL จริง) | `docker compose -f docker-compose.e2e.yml up -d --build --wait` + `e2e_seed` + `CI=1 E2E_BASE_URL=http://localhost:5173 npx playwright test --project=chromium` | ✅ **4/4 passed** (9.0s — `/` → `/dashboard`, 404, deep-link `/lobby?next=/students`, สร้างงานจริงแล้วเห็นใน `/tasks`) |
| Tap Targets Gate (`≥44×44 px` ที่ 360×800 บน Backend จริง) | `cd frontend && node scripts/check-tap-targets.mjs --base=http://localhost:5173` *(รอบแรกพบ 8 จุดบน `/schedules` และ `/tasks` → แก้แล้วรันซ้ำ)* | ✅ **23/23 routes ผ่าน 0 violations** (`🎉 ผ่านทั้งหมด — ทุกเป้าหมายกดได้ ≥44px`) |
| Backend Cross-Cutting & Phase Regression Suite (30 ไฟล์) | `docker compose -f docker-compose.test.yml run --rm test_runner ...` *(รวม `test_phase01`..`06c`, `test_phase1`..`5`, `test_route_auth_audit`, `test_migrations`, `test_init_db_upgrade_path`, `test_health_check`, `test_version`, `test_auth*`, `test_academic_periods`, `test_action_router`, `test_announcement_router`, `test_bookmarks`, `test_me_endpoints`, `test_notification_router`, `test_privacy_consent`, `test_rbac_poc`, `test_roster_active_only`, `test_audit_*`)* | ✅ **272/272 passed**, 0 failed *(รวมแก้ `test_route_auth_audit.py` 4/4)* · เสริมด้วยชุดเฉพาะโมดูลใน Phase 01–06C ที่ผ่านครบ (รวมกว่า 1,100+ tests) และรันช่วงต้นของ full suite ~41% (~900+ tests) 0 failed |
| Discord Bot Unit Tests | `docker run --rm -e API_KEY=test-api-key -v "$PWD/bot_discord:/app:z" -w /app classroom-staging-bot:0d50117 python -m unittest discover -s tests -t . -v` | ✅ **127 tests passed** (1.102s) |
| Agent Skills & Repo Invariants | `node scripts/check-agent-skills.mjs --strict` + grep สีน้ำเงินเดิม (`#1d4ed8`), `border-dashed`, legacy finance links | ✅ ผ่าน (`skills=5 refs=25 domains=7 markers=295 archive=10` · 0 สีน้ำเงินเดิม · 0 `border-dashed` ใน UI · 0 ลิงก์ legacy ใหม่) |

### 15.3 ผลตรวจ 67 ลิงก์ บทบาทจริง และการเข้าถึง (Chromium)

- **ความกว้างหน้าจอ (320 / 360 / 390 / 1366 px):** 0 horizontal overflow (`doc` และ `main`) ครบทั้ง 67 เส้นทางที่ 390 px และ 1366 px และครบทั้ง 10 เส้นทางหลักที่ 320 px · ไม่พบหัวเรื่องหดเหลือ 1 คอลัมน์ในทุกหน้า (จากเดิม 12×311 px / 14×280 px บน `/students` และ `/schedules` → เต็มกรอบ 362×33 px)
- **บทบาทจริง 4 กลุ่ม:**
  - `president` (`is_admin: true`): เข้าถึงและจัดการได้ครบทุกโมดูล
  - `student` (ไม่มีสิทธิ์พิเศษ): ถูกกันด้วย `StateBlock` ครบทุกหน้าเขียน/ส่งออก/บันทึกกิจกรรม (`0` admin leaks), หน้าโปรไฟล์เพื่อน `/students/:id` ไม่สร้างหมวดสุขภาพ/ติดต่อและไม่พิมพ์ sentinel ดิบ, `/activities/:id` ซ่อนโน้ตหน้าที่เพื่อนและปุ่มส่งออก, `/finance/my-debts` ไม่แสดงปุ่มรับเงินหรือชื่อเพื่อน
  - `treasurer` (`MANAGE_FINANCE` + `VIEW_ALL_STUDENTS` + `EXPORT_STUDENTS` + `MANAGE_CLASSROOM_TASKS`): เปิดหน้าโอนเงินและสร้างรายงานปิดงบได้ แต่ถูกบล็อก `/students/add` และ `/settings/audit-logs`
  - `EXPORT_STUDENTS` อย่างเดียว: เปิด `/students/export` ได้แต่ซ่อนหมวดข้อมูลสุขภาพและติดต่อส่วนตัวครบ
- **การเข้าถึง (Accessibility):**
  - ปุ่มไอคอนไร้ป้ายชื่อ (`aria-label`/`title`/ข้อความ): **0 ปุ่ม** ในทั้ง 67 เส้นทาง
  - พื้นที่แตะขั้นต่ำ `≥44×44 px` ที่ 360×800: ผ่านครบ **23/23** เส้นทางใน `check-tap-targets.mjs`
  - โฟกัสและการโต้ตอบด้วยคีย์บอร์ด: `Escape` ปิด `AppMenus` และ `AppSheet` (ตัวกรองเอกสาร) พร้อมคืนโฟกัสจุดเปิด (`sheetFocusRestored: true`), `Tab` เคลื่อนโฟกัสด้วยริง `#477cb4`, พิมพ์ค้นหาภาษาไทยบน `/students` และกรอกนับเงินสดใน `/finance/monthly-reports/:id` โฟกัสไม่หลุด (`searchStillFocused: true`)
  - ธีมสี `:root`: `--brand: #ba203b` · `--brand-pale: #fcecef` · `--focus: #477cb4`

### 15.4 สรุปผลตรวจภาพเทียบหน้าสำคัญด้วยตา (390 px & 1366 px)

ตรวจสอบภาพแคปจริงจาก Chromium (`vite preview` + Live E2E Backend) ครอบคลุมทั้งมือถือ (390×844) และเดสก์ท็อป (1366×768) ใน 8 หน้าสำคัญ:
1. **หน้าแรก (`/dashboard`):** ภาพโรงเรียนพิกเซลธีมแดง `#ba203b`, แถบคาบปัจจุบัน ≥44 px, การ์ดงานแสดงไม่เกิน 3 รายการพร้อมเช็กส่วนตัว, กริด 2 คอลัมน์สมดุลบนเดสก์ท็อป
2. **สมาชิก (`/students`):** หัวเรื่อง `สมาชิกในห้อง` เต็มบรรทัด (เดิม 12×311 px), ชื่อไทยยาวห่อบรรทัดสวยงาม, รหัสนักเรียนขึ้นต้นศูนย์แสดงครบ
3. **งานและโน้ต (`/tasks`):** แท็บ 4 ช่องพอดีจอ (ทุกปุ่ม ≥44 px), แสดงงานจริงที่สร้างจาก E2E พร้อมป้าย `ส่งวันนี้`, แยกการ์ดโน้ตประจำวันชัดเจน
4. **ตารางเรียน (`/schedules`):** หัวเรื่องเต็มบรรทัด (เดิม 14×280 px), แถบ 7 วันแตะได้ ≥44 px ทุกปุ่ม, สถานะว่างและปุ่มตั้งตารางชัดเจน
5. **กิจกรรม (`/activities`):** แท็บ + ตัวกรองประเภทห่อเรียบร้อย, การ์ด `กิจกรรมของฉัน` แยก `มีชื่อเข้าร่วม` / `ยืนยันเข้าร่วมแล้ว` / `ชั่วโมงที่ยืนยัน`
6. **การเงิน (`/finance`):** การ์ดยอดเงินและกระเป๋าพิกเซลสีแดง v3 นำสายตา, ปุ่มหลัก `รับเงิน` เด่นปุ่มเดียวตามด้วย `จ่ายเงิน` / `โอนเงิน` / `รายรับอื่น`, กล่องเตือนเกินงบสีเหลืองอ่อนอยู่ใต้ชุดปุ่มหลัก
7. **ทะเบียนเอกสาร (`/finance/documents`):** การ์ดมือถืออ่านง่ายไม่ตัดคำกลางคำ, ตารางเดสก์ท็อปครบคอลัมน์และไม่มี `#undefined`
8. **ตั้งค่าการเงิน (`/finance/settings`):** แท็บ `ทั่วไป` / `ช่องทางชำระเงิน` กระชับ, หมวดรองพับเก็บใน `<details>`, การ์ด 2 คอลัมน์สมดุลบนเดสก์ท็อป

### 15.5 รายการงานที่เหลือและข้อจำกัดที่ยังตรวจไม่ได้ในรอบนี้

1. **การแปลง PDF จริงผ่าน Gotenberg (`docker-compose.pdf.yml`):** ไม่ได้สตาร์ต PDF service ในสภาพแวดล้อมทดสอบนี้ (ตรวจ HTML template, ฟอนต์ไทย static base64, การต่อท้ายหลักฐานด้วย `pypdf` และเลขเอกสารใน pytest แล้ว — แนะนำตรวจพิมพ์ PDF จริง 1 รอบบน staging หลัง deploy)
2. **การทดสอบบนอุปกรณ์จริง / iOS Safari / คีย์บอร์ด IME ไทยจริง และ OAuth ผู้ให้บริการจริง (Google/Discord):** ตรวจบน Chromium Linux + OAuth callback mock แล้ว ยังต้องยืนยันผ่านอุปกรณ์จริงเมื่อขึ้น staging
3. **Full Backend Pytest ทั้ง 124 ไฟล์ในครั้งเดียว:** เนื่องจากรันแบบ single-worker บนเครื่อง dev ใช้เวลา ~90 นาที รอบนี้ยืนยันด้วยชุด cross-cutting 30 ไฟล์ (272/272) + ชุดเฉพาะโมดูลทุกเฟส (Phase 01–06C) + ช่วงต้นของ full suite (~41%, 0 failed) — ควรปล่อยให้ CI รันครบทั้ง 124 ไฟล์บน PR
4. **ไฟล์ legacy ที่ไม่ได้ mount ใน router:** `frontend/src/views/finance/TransactionHistory.vue` ยังคงเก็บไว้ใน repo (ไม่ได้ mount เพราะ `/finance/transactions` redirect ไป `/finance/documents` แล้ว) สามารถลบใน PR ทำความสะอาดแยกภายหลังได้
5. **งานค้างเดิมของเจ้าของ repo (ไม่ถูกแตะต้อง/ไม่ถูกรวมในคอมมิตนี้):** `.agents/skills/*`, `CLAUDE.md`, `docs/domains/deploy-ops/*`

### 15.6 วิธีย้อนการแก้ (Rollback Procedure)

- **ย้อนระดับโค้ด (ก่อน/หลัง merge):**
  - ย้อนคอมมิต SyncRoom v3 ทั้งก้อนอย่างปลอดภัยด้วย `git revert <commit-sha>` (หรือ `git reset --hard 0d50117` หากยังไม่ได้ push และต้องการกลับไป baseline เดิมก่อน SyncRoom v3)
- **ความเข้ากันได้ของฐานข้อมูล (Migration `0017_user_task_completions`):**
  - Migration `backend/core/migrations/0017_user_task_completions.py` เป็นแบบ **additive ล้วน** (สร้างตารางใหม่ `user_task_completions` เท่านั้น ไม่แก้ไขหรือลบคอลัมน์เดิมในตารางใดเลย) ⇒ หากย้อนโค้ดกลับไปเวอร์ชันก่อนหน้า (`0d50117`) ระบบเดิมทำงานต่อได้ทันทีโดยไม่ต้อง drop ตารางหรือ down-migrate (หากต้องการลบออกภายหลังค่อย `DROP TABLE IF EXISTS user_task_completions;` ในรอบบำรุงรักษา)
- **ย้อนระดับ Deploy (กรณีนำขึ้น staging/production แล้วพบปัญหา):**
  - ใช้ `./oh_shit.sh` (ย้อนกลับ image ของคอมมิตก่อนหน้าทันที) หรือ `./rollback.sh <known-good-image-tag>` ตามคู่มือใน `docs/domains/deploy-ops/deploy-and-rollout.md` (ห้ามแก้ไขฐานข้อมูล production ด้วยมือ)
