# SyncRoom v2 — ตารางตรวจครบ 72 เส้นทาง (62 เส้นทาง F2 + 10 เส้นทางเพิ่มเติม · Phase 4 Deliverable)

> **เกณฑ์จบ Phase 4 (`SyncRoom-Phases.md`):** ตรวจครบ 62 เส้นทางท้ายเอกสารและเส้นทางเพิ่มเติมที่พบในเฟส 0 ระบุผล **`ผ่าน` / `ต้องแก้` / `รวมกับหน้าอื่น`** พร้อมปลายทางจริงและบทบาทที่ใช้ทดสอบแต่ละรายการ
> **ธีมสีที่คงไว้:** ธีมสีเดิมของระบบ (`#1D4ED8` brand-700, `#F7F7F8` canvas, `#E7E7EA` line, `#1F2328` ink-1) ร่วมกับโครงสร้าง Layout/UX ของ SyncRoom v2
> **ความโปร่งใสการเงิน:** คงความโปร่งใสทั้งห้อง (`require_member` ดูทุกรายการ/สลิปได้ · ปุ่มเขียน/ลบคุมด้วย `MANAGE_FINANCE`)

---

## สรุปผลการตรวจ 72 เส้นทาง

| กลุ่ม | จำนวนเส้นทาง | ผ่าน | รวมกับหน้าอื่น (คงลิงก์เดิม) | ต้องแก้ค้าง |
|---|---:|---:|---:|---:|
| **4D** เข้าห้อง บัญชี และตั้งค่า (F2 #1–#7, #11–#14) | 11 | 11 | 0 | 0 |
| **4B** ใช้ระหว่างวัน (F2 #8–#9, #20–#23, #30–#33) | 10 | 10 | 0 | 0 |
| **4C** นักเรียนและกิจกรรม (F2 #10, #15–#19, #24–#29) | 12 | 12 | 0 | 0 |
| **1–3 + 4A** การเงินและบัญชี (F2 #34–#62) | 29 | 29 | 0 | 0 |
| **เพิ่มเติมจาก Phase 0** (OAuth, Shell, Legacy Redirects) | 10 | 4 | 6 | 0 |
| **รวมทั้งหมด** | **72** | **66** | **6** | **0** |

---

## ตารางที่ 1 · 62 เส้นทาง F2

### กลุ่ม 4D · เข้าห้อง บัญชี และตั้งค่า (F2 #1–#7, #11–#14)

| F2 # | เส้นทางเดิม | ปลายทางจริง (`routes.ts`) | View Component | บทบาทที่ใช้ทดสอบ | สถานะ | หมายเหตุการตรวจ / สิ่งที่ปรับปรุง |
|---:|---|---|---|---|---|---|
| 1 | `/` | `/` (`landing`) | `Landing.vue` | Guest / Authed | **ผ่าน** | หน้าแนะนำระบบและเข้าสู่ระบบ |
| 2 | `/login` | `/login` (`login`) | `auth/Login.vue` | Guest | **ผ่าน** | เลือก Google / Discord OAuth |
| 3 | `/404` | `/:pathMatch(.*)*` (`not-found`) | `NotFound.vue` | ทุกบทบาท | **ผ่าน** | catch-all ท้ายสุด มีปุ่มกลับหน้าแรก |
| 4 | `/lobby` | `/lobby` (`lobby`) | `Lobby.vue` | Authed (Active / Pending / Inactive) | **ผ่าน** | ปรับ Phase 1+4D บล็อกห้อง `inactive`/`pending` และเคลียร์ห้องที่พ้นสภาพ |
| 5 | `/onboarding` | `/onboarding` (`onboarding`) | `auth/Onboarding.vue` | ผู้ใช้ใหม่ | **ผ่าน** | ฟอร์มกรอกข้อมูลครั้งแรก + draft |
| 6 | `/account` | `/account` (`account`) | `account/AccountView.vue` | Authed | **ผ่าน** | โปรไฟล์ส่วนกลาง + ผูก OAuth + ออกจากระบบ (ล้าง storage ครบ) |
| 7 | `/account/profile` | `/account/profile` (`account-profile`) | `auth/Onboarding.vue` | Authed | **ผ่าน** | ใช้คอมโพเนนต์ร่วมกับ Onboarding ในโหมดแก้ไข |
| 11 | `/settings/academic-periods` | `/settings/academic-periods` | `settings/AcademicPeriods.vue` | สมาชิก / `MANAGE_CLASSROOM_SETTINGS` | **ผ่าน** | เลือกปี/เทอมปัจจุบัน gate ด้วย `hasPermission('MANAGE_CLASSROOM_SETTINGS')` |
| 12 | `/settings/audit-logs` | `/settings/audit-logs` | `settings/AuditLogs.vue` | สมาชิก (403) / `VIEW_AUDIT_LOGS` | **ผ่าน** | ปรับ Phase 4D: ล็อก legacy `GET /logs` ด้วย `VIEW_AUDIT_LOGS` + redact `"phone"` ใน `AuditLogger` |
| 13 | `/settings/notifications` | `/settings/notifications` | `settings/NotificationSettings.vue` | สมาชิก / `MANAGE_CLASSROOM_SETTINGS` | **ผ่าน** | ตั้งช่องทางแจ้งเตือนและช่วงงดรบกวน (quiet hours) |
| 14 | `/discord-connect` | `/discord-connect` | `discord/DiscordConnectGuide.vue` | สมาชิก / ผู้ดูแล | **ผ่าน** | คู่มือเชื่อมต่อและคำสั่ง Discord |

### กลุ่ม 4B · ใช้ระหว่างวัน (F2 #8–#9, #20–#23, #30–#33)

| F2 # | เส้นทางเดิม | ปลายทางจริง (`routes.ts`) | View Component | บทบาทที่ใช้ทดสอบ | สถานะ | หมายเหตุการตรวจ / สิ่งที่ปรับปรุง |
|---:|---|---|---|---|---|---|
| 8 | `/dashboard` | `/dashboard` (`dashboard`) | `Dashboard.vue` | สมาชิก / เหรัญญิก / ผู้ดูแล | **ผ่าน** | ปรับ Phase 4B: ทางลัดตรงสิทธิ์ (`canManageFinance`, `canExportStudents`, `canManageSettings`) + เพิ่มทางลัดประกาศห้อง |
| 9 | `/more` | `/more` (`more`) | `More.vue` | สมาชิก / ผู้ดูแล | **ผ่าน** | ปรับ Phase 1: กิจกรรมขึ้นลำดับแรก นักเรียนอยู่ในเพิ่มเติม ครบแท็บ 5 จุด |
| 20 | `/tasks` | `/tasks` (`tasks`) | `tasks/TaskList.vue` | สมาชิก / `MANAGE_CLASSROOM_TASKS` | **ผ่าน** | กรองต้องทำ/เสร็จแล้ว/โน้ต/เลยกำหนด ตรงตัวเลข KPI หน้าแรก |
| 21 | `/tasks/add` | `/tasks/add` (`tasks-add`) | `tasks/AddTask.vue` | `MANAGE_CLASSROOM_TASKS` | **ผ่าน** | สลับฟอร์มงาน/โน้ต ใช้ `todayIso()` เวลาไทย |
| 22 | `/tasks/{id}/edit` | `/tasks/:id/edit` (`tasks-edit`) | `tasks/EditTask.vue` | `MANAGE_CLASSROOM_TASKS` | **ผ่าน** | แก้ไขกำหนดส่ง + ลบพร้อมยืนยัน + `StateBlock` |
| 23 | `/schedules` | `/schedules` (`schedules`) | `schedules/ScheduleManager.vue` | สมาชิก / `MANAGE_CLASSROOM_SETTINGS` | **ผ่าน** | **ปรับใหญ่ Phase 4B:** เพิ่ม `GET /{id}/schedules`, ทำมุมมอง 3 แท็บ (`รายวัน · ทั้งสัปดาห์ · ข้อยกเว้น`) และแก้สิทธิ์เป็น `MANAGE_CLASSROOM_SETTINGS` |
| 30 | `/announcements` | `/announcements` (`announcements`) | `announcements/AnnouncementList.vue` | สมาชิก / `MANAGE_CLASSROOM_SETTINGS` | **ผ่าน** | แยกยังไม่อ่าน/เก็บถาวร ซิงก์กระดิ่งแจ้งเตือน |
| 31 | `/announcements/{id}` | `/announcements/:id` | `announcements/AnnouncementDetail.vue` | สมาชิก / `MANAGE_CLASSROOM_SETTINGS` | **ผ่าน** | เปิดอ่านแล้ว markRead อัตโนมัติ, bookmark, ปักหมุด/เก็บถาวร, `StateBlock` |
| 32 | `/messages` | `/messages` (`messages`) | `actions/SendMessage.vue` | `MANAGE_CLASSROOM_SETTINGS` | **ผ่าน** | เลือกระดับความสำคัญ ปักหมุด และแสดงตัวอย่างประกาศก่อนส่ง |
| 33 | `/me/activity` | `/me/activity` (`me-activity`) | `me/MyActivity.vue` | สมาชิก | **ผ่าน** | ประวัติส่วนตัว กิจกรรมสะสม บันทึกไว้ และเอกสาร |

### กลุ่ม 4C · นักเรียนและกิจกรรม (F2 #10, #15–#19, #24–#29)

| F2 # | เส้นทางเดิม | ปลายทางจริง (`routes.ts`) | View Component | บทบาทที่ใช้ทดสอบ | สถานะ | หมายเหตุการตรวจ / สิ่งที่ปรับปรุง |
|---:|---|---|---|---|---|---|
| 10 | `/roadmap` | `/roadmap` (`roadmap`) | `roadmap/RoadmapView.vue` | สมาชิก / ผู้ดูแล | **ผ่าน** | แสดงโครงสร้างตำแหน่งในห้องและตำแหน่งว่าง |
| 15 | `/students` | `/students` (`students`) | `students/StudentList.vue` | สมาชิก / `MANAGE_STUDENTS` / `EXPORT_STUDENTS` | **ผ่าน** | ค้นหา คำขอเข้าห้อง พ้นสภาพ แยก gate `MANAGE_STUDENTS` และ `EXPORT_STUDENTS` |
| 16 | `/students/add` | `/students/add` (`students-add`) | `students/AddStudent.vue` | `MANAGE_STUDENTS` | **ผ่าน** | เพิ่มรายคนและวางหลายบรรทัดพร้อมตรวจซ้ำ |
| 17 | `/students/export` | `/students/export` (`students-export`) | `students/ExportStudent.vue` | `EXPORT_STUDENTS` | **ผ่าน** | เลือกและเรียงคอลัมน์ก่อนดาวน์โหลด |
| 18 | `/students/{id}/edit` | `/students/:id/edit` | `students/EditStudent.vue` | เจ้าของ / `MANAGE_STUDENTS` / Admin | **ผ่าน** | แยกตำแหน่งออกจากสิทธิ์ย่อย + Phase 1 ปิดช่องโหว่ inactive admin กู้สิทธิ์ตัวเอง |
| 19 | `/students/{id}` | `/students/:id` | `students/StudentProfile.vue` | เจ้าของ / สมาชิก / ผู้ดูแล | **ผ่าน** | แสดงโปรไฟล์ เวร ผลงานตามขอบเขตสิทธิ์ |
| 24 | `/activities` | `/activities` (`activities`) | `activities/ActivityList.vue` | สมาชิก / `MANAGE_ACTIVITIES` | **ผ่าน** | เข้าผ่าน `เพิ่มเติม › กิจกรรม` และคงลิงก์เดิม `/activities` |
| 25 | `/activities/create` | `/activities/create` | `activities/CreateActivity.vue` | `MANAGE_ACTIVITIES` | **ผ่าน** | ฟอร์มสร้างกิจกรรม + ฟิลด์เสริม + จำนวนรับ |
| 26 | `/activities/compare` | `/activities/compare` | `activities/CompareActivities.vue` | `MANAGE_ACTIVITIES` | **ผ่าน** | เปรียบเทียบกิจกรรมและส่งออก |
| 27 | `/activities/{id}/edit` | `/activities/:id/edit` | `activities/EditActivity.vue` | `MANAGE_ACTIVITIES` | **ผ่าน** | ปรับ Phase 4C: แสดง in-page `StateBlock` + retry แทน Swal+redirect |
| 28 | `/activities/{id}/manage` | `/activities/:id/manage` | `activities/ManageActivity.vue` | `MANAGE_ACTIVITIES` | **ผ่าน** | แยกสถานะสมัคร≠มาแล้ว เช็กชื่อหลายรอบ + ปรับ Phase 4C `StateBlock` |
| 29 | `/activities/{id}` | `/activities/:id` | `activities/ActivityDetail.vue` | สมาชิก / `MANAGE_ACTIVITIES` | **ผ่าน** | ดูรายละเอียด สมัคร/ยกเลิก บันทึกไว้ + ปรับ Phase 4C `StateBlock` |

### กลุ่ม 1–3 + 4A · การเงินและบัญชี (F2 #34–#62)

| F2 # | เส้นทางเดิม | ปลายทางจริง (`routes.ts`) | View Component | บทบาทที่ใช้ทดสอบ | สถานะ | หมายเหตุการตรวจ / สิ่งที่ปรับปรุง |
|---:|---|---|---|---|---|---|
| 34 | `/finance` | `/finance` (`finance-dashboard`) | `finance/FinanceDashboard.vue` | สมาชิก / เหรัญญิก (`MANAGE_FINANCE`) | **ผ่าน** | ปรับ Phase 1–3: การ์ดยอดเงินห้อง + ลูกหนี้, สลับมุมส่วนตัว/ห้อง, รอรับเงิน, รายการล่าสุดพร้อมป้าย `📎 N`, เครื่องมือ 3 แท็บ |
| 35 | `/finance/settings` | `/finance/settings` | `finance/FinanceSettings.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | ปรับ Phase 4A: เปลี่ยนปุ่มจัดการกระเป๋าเงิน/หมวดหมู่จาก `isAdmin` → `canManageFinance` ให้ตรง backend |
| 36 | `/finance/transactions/add` | `/finance/transactions/add` | `finance/AddTransaction.vue` | `MANAGE_FINANCE` | **ผ่าน** | ปรับ Phase 2C+3: รายรับ/รายจ่าย/โอนเงิน พร้อม `idempotency_key` + แนบหลักฐาน + retry |
| 37 | `/finance/collections` | `/finance/collections` | `finance/CollectionList.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | ปรับ Phase 4A: เปลี่ยนปุ่มสร้าง/ตั้งค่าโปรเจกต์จาก `isAdmin` → `canManageFinance` |
| 38 | `/finance/collections/{id}` | `/finance/collections/:id` | `finance/CollectionDetail.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | **ปรับใหญ่ Phase 4A:** เปลี่ยนรับเงินจาก legacy `confirmPayment` → `ReceiveMoneyModal` v2 (`:initial-bill-id`) + แก้สิทธิ์ `isAdmin` → `canManageFinance` |
| 39 | `/finance/individual-accounts` | `/finance/individual-accounts` | `finance/IndividualAccounts.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | กรองผู้ค้าง/มีเครดิต/ครบแล้ว + รับรายคน/รับหลายคน v2 |
| 40 | `/finance/individual-accounts/{id}/statement` | `/finance/individual-accounts/:studentId(\d+)/statement` | `finance/StudentStatement.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | รายการเดินบัญชีรายคนตามวันที่ |
| 41 | `/finance/individual-accounts/{id}` | `/finance/individual-accounts/:studentId(\d+)` | `finance/IndividualAccountDetail.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | ค้าง เครดิต บิล รับเงิน เติมเครดิต (แนบหลักฐาน + retry) |
| 42 | `/finance/my-debts` | `/finance/my-debts` | `finance/MyDebts.vue` | สมาชิก | **ผ่าน** | ปรับ Phase 1+2A: หัก `written_off_amount`, แสดงเครดิตคงเหลือ, วิธีชำระ/QR, ใบเสร็จส่วนตัว |
| 43 | `/finance/fines` | `/finance/fines` | `finance/FineList.vue` | สมาชิก (เฉพาะตน) / `MANAGE_FINANCE` | **ผ่าน** | ออกค่าปรับหลายคน คำขอยกเว้น/คืนเงิน ประเภทค่าปรับ (gate ด้วย `canManageFinance`) |
| 44 | `/finance/fines/{id}` | `/finance/fines/:id` | `finance/FineDetail.vue` | เจ้าของ / `MANAGE_FINANCE` | **ผ่าน** | รายละเอียดค่าปรับ ขอยกเว้น/คืนเงิน อนุมัติ Maker-Checker + หลักฐาน |
| 45 | `/finance/aging` | `/finance/aging` | `finance/ReceivablesAging.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | รายงานอายุหนี้ช่วงวัน + ส่งออก Excel |
| 46 | `/finance/statements` | `/finance/statements` | `finance/FinancialStatements.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | งบทดลอง งบกำไรขาดทุน งบดุล + ส่งออกสมุดรายวัน |
| 47 | `/finance/budgets` | `/finance/budgets` | `finance/BudgetList.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | งบประมาณรายหมวด แจ้งเตือนเกินงบ |
| 48 | `/finance/documents` | `/finance/documents` | `finance/DocumentRegistry.vue` | สมาชิก (อ่าน/พิมพ์) / `MANAGE_FINANCE` (ยกเลิก) | **ผ่าน** | ทะเบียนเอกสาร 8 ชนิด กรอง พิมพ์ชุด ยกเลิกพร้อมเหตุผล |
| 49 | `/finance/documents/{type}/{id}` | `/finance/documents/:docType/:docId` | `finance/DocumentDetail.vue` | สมาชิก (อ่าน/ดูรูป) / `MANAGE_FINANCE` (แนบ/ลบ/ยกเลิก) | **ผ่าน** | ปรับ Phase 3: Lightbox เลื่อน/ซูม/ลองใหม่ + ลบหลักฐาน (12 MB / 6 ไฟล์) |
| 50 | `/finance/custody` | `/finance/custody` | `finance/CustodyList.vue` | สมาชิก (อ่าน/ดูรูป) / `MANAGE_FINANCE` | **ผ่าน** | ปรับ Phase 3: ส่งมอบเงินพร้อมแนบหลักฐาน `custody_handover` + ปุ่มดูหลักฐานในประวัติ |
| 51 | `/finance/payment-history` | `/finance/payment-history` | `finance/PaymentHistory.vue` | สมาชิก (อ่าน/ดูรูป) / `MANAGE_FINANCE` (ยกเลิก) | **ผ่าน** | ปรับ Phase 3: กรอง `"มีรูปหลักฐาน"`, ค้น `receipt_no`, นับรูป + เปิดดูรวมหลักฐานใบเสร็จ |
| 52 | `/finance/expense-vouchers` | `/finance/expense-vouchers` | `finance/ExpenseVoucherList.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | รายการใบสำคัญจ่าย กรองสถานะ |
| 53 | `/finance/expense-vouchers/new` | `/finance/expense-vouchers/new` | `finance/ExpenseVoucherCreate.vue` | `MANAGE_FINANCE` | **ผ่าน** | ปรับ Phase 3: แนบหลักฐานได้ตั้งแต่สร้าง + retry ไม่บันทึกซ้ำ |
| 54 | `/finance/expense-vouchers/{id}` | `/finance/expense-vouchers/:id(\d+)` | `finance/ExpenseVoucherDetail.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | รายละเอียด PV/CERT หลายบรรทัด + หลักฐานรายบรรทัด |
| 55 | `/finance/income-batches` | `/finance/income-batches` | `finance/IncomeBatchList.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | รายการใบรับเงินจากแหล่งอื่น |
| 56 | `/finance/income-batches/new` | `/finance/income-batches/new` | `finance/IncomeBatchCreate.vue` | `MANAGE_FINANCE` | **ผ่าน** | ปรับ Phase 3: แนบหลักฐานตอนสร้าง + retry |
| 57 | `/finance/income-batches/{id}` | `/finance/income-batches/:id(\d+)` | `finance/IncomeBatchDetail.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | ปรับ Phase 3: แสดงและอัปโหลด `FinanceEvidence` |
| 58 | `/finance/acknowledgements` | `/finance/acknowledgements` | `finance/AckList.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | ออกใบรับทราบยอดค้างและแนบใบแจ้งหนี้ |
| 59 | `/finance/acknowledgements/{no}` | `/finance/acknowledgements/:receiptNo` | `finance/AckDetail.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | รายละเอียดใบรับทราบ ยอดรายคน พิมพ์ ยกเลิก |
| 60 | `/finance/monthly-reports` | `/finance/monthly-reports` | `finance/MonthlyReportList.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | แยกร่างและฉบับปิดงวด (งวดปิดล็อกการเขียนฝั่ง server ใน Phase 2C) |
| 61 | `/finance/monthly-reports/new` | `/finance/monthly-reports/new` | `finance/MonthlyReportWizard.vue` | `MANAGE_FINANCE` | **ผ่าน** | สร้างฉบับร่างปิดงบรายเดือน |
| 62 | `/finance/monthly-reports/{id}` | `/finance/monthly-reports/:id(\d+)` | `finance/MonthlyReportWizard.vue` | สมาชิก (อ่าน) / `MANAGE_FINANCE` | **ผ่าน** | นับเงินสดจริง ตรวจส่วนต่าง ยืนยันปิดงบ / ยกเลิก / PDF |

---

## ตารางที่ 2 · 10 เส้นทางเพิ่มเติมที่พบใน Phase 0 (OAuth, Layout Shells & Legacy Links)

| # | เส้นทางจริง (`routes.ts`) | ปลายทางจริง | บทบาทที่ใช้ทดสอบ | สถานะ | หมายเหตุ |
|---:|---|---|---|---|---|
| 63 | `/auth/google/callback` | `auth/GoogleCallback.vue` | Guest | **ผ่าน** | คงไว้สำหรับ Google OAuth callback |
| 64 | `/auth/discord/callback` | `auth/DiscordCallback.vue` | Guest | **ผ่าน** | คงไว้สำหรับ Discord OAuth callback |
| 65 | `/start` | redirect → `/lobby` (`GlobalLayout`) | Authed | **ผ่าน** | layout shell ล็อกใน `routes.spec.ts` |
| 66 | `/app` | redirect → `/dashboard` (`MainLayout`) | Authed + Room | **ผ่าน** | layout shell ล็อกใน `routes.spec.ts` |
| 67 | `/finance/transactions` | redirect → `/finance/documents` | ทุกบทบาทในห้อง | **รวมกับหน้าอื่น** | คงลิงก์เดิมไม่ให้เสีย |
| 68 | `/finance/debtors` | redirect → `/finance/individual-accounts?status=outstanding` | ทุกบทบาทในห้อง | **รวมกับหน้าอื่น** | คงลิงก์เดิม ล็อกใน `routes.spec.ts` |
| 69 | `/finance/credits` | redirect → `/finance/individual-accounts?status=credit` | ทุกบทบาทในห้อง | **รวมกับหน้าอื่น** | คงลิงก์เดิม ล็อกใน `routes.spec.ts` |
| 70 | `/finance/receipts` | redirect → `/finance/documents` | ทุกบทบาทในห้อง | **รวมกับหน้าอื่น** | คงลิงก์เดิม ล็อกใน `routes.spec.ts` |
| 71 | `/finance/receipts/:receiptNo` | `LegacyReceiptRedirect.vue` → `/finance/documents/:docType/:docId` | ทุกบทบาทในห้อง | **รวมกับหน้าอื่น** | รองรับบุ๊กมาร์กและลิงก์จาก Discord |
| 72 | `/finance/documents/by-no/:docNo` | `LegacyReceiptRedirect.vue` → `/finance/documents/:docType/:docId` | ทุกบทบาทในห้อง | **รวมกับหน้าอื่น** | ประกาศก่อน `:docType/:docId` ล็อกใน `routes.spec.ts` |
