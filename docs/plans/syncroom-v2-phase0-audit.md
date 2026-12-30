# SyncRoom v2 — เอกสารผลสำรวจ Phase 0 (Baseline Audit & Gap Analysis)

> **สถานะ:** เสร็จสมบูรณ์ (อ่านอย่างเดียวต่อระบบจริง · ทดลองชุดเทียบยอดและรูปหลักฐานบน `test_db` แยกต่างหากที่สร้างใหม่และลบทิ้งหลังจบ — ไม่เขียนข้อมูลลงห้องจริง)  
> **เอกสารอ้างอิง:** `~/reports/Classroom-ReUI/SyncRoom-Phases.md`, `~/reports/Classroom-ReUI/SyncRoom-Design-v2.html`  
> **ขอบเขตที่ตรวจ:** Frontend (`frontend/src/*`, `DESIGN.md`, `scripts/check-*.mjs`), Backend (`backend/routers/*`, `backend/services/*`, `backend/models/*`, `backend/core/*`), Database (`init_db.py`, migrations `0001`–`0015`), Media Storage & Ops (`ops/finance-media/*`, `docker-compose.app.yml`).

---

## สรุปผู้บริหาร (Executive Summary & Top Blockers)

ระบบเดิม (`classroom-management` v9.14.0) มีโครงสร้าง Finance v2 ที่แข็งแรงมากอยู่แล้ว (double-entry ledger, integer-satang allocation engine, payment events, bulk receive, custody accounts/handovers, multi-line PV/CERT/INC, unified document registry, HMAC signed-URL attachments + PDF append, ops backup/restore scripts) — **จึงไม่ควรรื้อเขียนใหม่ แต่ต่อยอดจากฐานเดิม**

อย่างไรก็ตาม การสำรวจเชิงลึกพบ **ช่องว่างและบั๊กระดับ Critical/High 10 ข้อ** ที่ต้องตัดสินใจหรือแก้ก่อน/ระหว่าง Phase 1–3 มิฉะนั้นตัวเลข สิทธิ์ CI หรือความปลอดภัยจะพัง:

| # | ระดับ | ประเด็นที่พบในโค้ดจริง | กระทบเฟส |
|---:|:---:|---|---|
| 1 | **CRITICAL** | **ไม่มี Server-Side Period Lock เลย** — ปิดงบ `finance_monthly_reports (status='final')` แล้ว ระบบยังรับการบันทึก/ย้อนรายการย้อนหลังเข้าเดือนนั้นได้ทุกเส้นทาง (พิสูจน์จริงบน `test_db`: Case 14 ผ่านและออก `REC-2569-0001` ได้) | Phase 2C |
| 2 | **CRITICAL** | **สูตรจัดสรรเงินสด vs เครดิตขัดกับต้นแบบ** — `allocation.py` จงใจตัด **เงินสดก่อนเครดิต** ต่อบิล (ต่างจาก `SyncRoom-Design-v2.html` ที่ตัดเครดิตก่อน) ทำให้กรณีค้าง 250 / เครดิต 50 / รับจริง 230 ระบบจริงได้ `credit_used=20, credit_added=0` (ไม่ออก DEP) ขณะที่ต้นแบบคาด `credit_used=50, credit_added=30` (ออก DEP) — ยอดสุทธิหลังรับเท่ากัน (`credit=30`) แต่หน้าตรวจและเอกสารต่างกัน | Phase 2A |
| 3 | **CRITICAL** | **บั๊กความปลอดภัย: แอดมินที่พ้นสภาพ (`status='inactive'`) กู้สถานะตัวเองกลับมาเป็น `active` ได้** — `services/student/students.py:242-270` (`update_student`) อ่าน `actor_row` โดยไม่เช็ค `status='active' AND deleted_at IS NULL` | Phase 1 (ควรแก้ทันที) |
| 4 | **CRITICAL** | **ความเป็นส่วนตัวทางการเงิน & สลิปโอนเงินเปิดกว้างทั้งห้อง (`require_member`)** — ไม่มีสิทธิ์ `VIEW_FINANCE`; นักเรียนทั่วไปเปิดดูหนี้ เครดิต ค่าปรับ (ผ่าน `waivers`/`refunds`/`aging`/`individual-accounts`/`debtors`/`export`) และ **ดู/โหลดรูปสลิปโอนเงินของเพื่อนคนอื่นได้จริง** (พิสูจน์บน `test_db`: `other_regular_student_can_see_count = 1`) | Phase 1 / 3 |
| 5 | **HIGH** | **ไม่มี Staged Upload และเสี่ยงรั่วสลิปขึ้น Discord** — `finance_attachments` อัปได้เฉพาะหลังมี `owner_id` เท่านั้น (ยังไม่มี `custody_handover` ใน `owner_type`); หาก Phase 3 ทำ staged upload ผูกตอน commit ต้องกัน `append_attachments_to_receipts` ใน `/finance/system/receipts/pdf` มิฉะนั้นสลิปโอนเงินส่วนตัวจะถูกต่อท้าย PDF ส่งเข้าช่อง Discord สาธารณะ | Phase 3 |
| 6 | **HIGH** | **`GET /finance/accounts` ขาด `deleted_at IS NULL` และไม่ส่ง `is_custody` / `owner_person_id` / `is_primary`** — UI แยกกระเป๋าห้องออกจากกระเป๋าผู้ถือเงินและบัญชีที่ลบไปแล้วไม่ได้จาก endpoint นี้เพียงตัวเดียว | Phase 1 |
| 7 | **HIGH** | **`GET /finance/me/debts` และอีก 3 จุดเดิมไม่หัก `written_off_amount`** (`collections.py::get_student_debts`, `get_all_debtors`, `_confirm_single_payment`, `credits.py::_build_plan`/`_apply_plan_locked` รวมถึง `credit_rounds.py`) และ `/me/debts` ไม่ส่ง `credit_balance` | Phase 1 / 2A |
| 8 | **HIGH** | **ตัวกรองและตัวนับรูปหลักฐานขาดในทุกหน้าลิสต์ใหม่** — มีแค่ `GET /finance/transactions` ที่มี `attachment_file_count`; ไม่มี `has_attachments` filter ในระบบเลย และ `payment-history` รวมเฉพาะ `payment_event` + `handover` (ไม่มีรายจ่าย PV / รายรับอื่น INC / โอนเงิน) | Phase 3 |
| 9 | **HIGH** | **CI Lint & Test Gates + Glossary ขัดกับต้นแบบ v2 โดยตรง** — สีแดง `#BC2339` ชน `DESIGN.md` (น้ำเงิน `#1D4ED8`) และ `danger-*`; `lint:colors`/`lint:palette`/`lint:thai`/`routes.spec.ts`/`test:tap` จะพังทันทีถ้าใส่ hex/Tailwind สีดิบ/เปลี่ยนแท็บมือถือไม่ครบชุด; คำว่า "สมาชิก/เครดิต/กระเป๋า/แนบรูป/ประวัติการแก้ไข" ขัดกับ `docs/glossary.md` | Phase 1 |
| 10 | **MEDIUM** | **ปัญหาสภาวะเปลี่ยนสิทธิ์ & เปลี่ยนห้องฝั่ง Frontend** — `authStore.rooms` ไม่อัปเดตเมื่อถูกถอดสิทธิ์จนกว่าจะ reload; `Lobby.vue` ยอมให้เข้าห้อง `inactive`; header `AppMenus.vue` ยอมสลับเข้าห้อง `pending`+`inactive`; `FinanceDashboard.vue` โชว์ปุ่มรับ/จ่ายให้นักเรียนทั่วไป และซ่อนปุ่มตั้งค่าจากเหรัญญิกที่ไม่ใช่ `is_admin`; `monthly_reports.py` ผสมรายได้คงค้าง (accrual) ในสูตร `closing_cash` | Phase 1 / 4 |

---

## ส่วนที่ 1 · แผนผังเส้นทางทั้งหมด (72 เส้นทางจริง vs 62 เส้นทาง F2) & Design System

### 1.1 สรุปภาพรวม Router & Layout
- **`frontend/src/router/routes.ts`** มีทั้งหมด **72 route records** = 66 named leaf routes + 4 unnamed legacy redirects + 2 unnamed layout shells (`/start` → `GlobalLayout.vue`, `/app` → `MainLayout.vue`).
- **ครบ 62/62 เส้นทางในภาคผนวก F2** (โดย F2 #3 `/404` ถูกทำเป็น catch-all `/:pathMatch(.*)*`).
- **ไม่มี `meta.permission` ที่ระดับ Router Guard** (`frontend/src/router/meta.ts` ใช้ `permission` เฉพาะปุ่ม `fab` บนมือถือเท่านั้น — การกันสิทธิ์หน้าอยู่ที่ view + backend 403).
- **`MainLayout.vue:124`** ใช้ `<RouterView :key="`${r.path}::${shell.authStore.currentRoomId ?? 'none'}`">` บังคับ remount เมื่อสลับห้อง (ป้องกัน state ค้างข้ามห้อง).
- **Guard เศษค้าง:** `router/index.ts:81, 104` whitelist `/share/` แต่ไม่มี route `/share/*` ใน `routes.ts`.
- **ไฟล์กำพร้าบนดิสก์:** `frontend/src/views/finance/TransactionHistory.vue` ไม่มี route ชี้ไปและไม่ถูก import ที่ใดแล้ว.

### 1.2 เส้นทางที่มีในระบบจริงแต่ **ไม่อยู่** ใน 62 เส้นทาง F2 (10 records)

| # | Path จริง (`routes.ts`) | Name / Type | หน้าที่ | ห้ามลบ/ต้องคงไว้? |
|---:|---|---|---|---|
| 1 | `/auth/google/callback` | `google-callback` | OAuth callback ของ Google (`requiresAuth: false`) | **บังคับคงไว้** |
| 2 | `/auth/discord/callback` | `discord-callback` | OAuth callback ของ Discord (`requiresAuth: false`) | **บังคับคงไว้** |
| 3 | `/start` | layout shell (`GlobalLayout`) | redirect → `/lobby` (ล็อกใน `routes.spec.ts`) | **บังคับคงไว้** |
| 4 | `/app` | layout shell (`MainLayout`) | redirect → `/dashboard` (ล็อกใน `routes.spec.ts`) | **บังคับคงไว้** |
| 5 | `/finance/transactions` | legacy redirect | redirect → `/finance/documents` | **คงไว้ (ลิงก์เดิม)** |
| 6 | `/finance/debtors` | legacy redirect | redirect → `finance-individual-accounts?status=outstanding` | **บังคับคงไว้ (`routes.spec.ts`)** |
| 7 | `/finance/credits` | legacy redirect | redirect → `finance-individual-accounts?status=credit` | **บังคับคงไว้ (`routes.spec.ts`)** |
| 8 | `/finance/receipts` | legacy redirect | redirect → `finance-documents` | **บังคับคงไว้ (`routes.spec.ts`)** |
| 9 | `/finance/receipts/:receiptNo` | `finance-receipt-detail` (`LegacyReceiptRedirect.vue`) | แปลงเลขเอกสารจาก Discord/บุ๊กมาร์ก → `/finance/documents/:docType/:docId` | **บังคับคงไว้ (`routes.spec.ts`)** |
| 10 | `/finance/documents/by-no/:docNo` | `finance-document-by-no` (`LegacyReceiptRedirect.vue`) | แปลงเลขเอกสารแบบใหม่ — **ต้องประกาศก่อน** `/finance/documents/:docType/:docId` | **บังคับคงไว้ (`routes.spec.ts`)** |

### 1.3 จุดต่างของชื่อพารามิเตอร์และโครงสร้างใน 62 เส้นทาง F2

| F2 # | เส้นทางใน `SyncRoom-Phases.md` | เส้นทางจริงใน `routes.ts` | รายละเอียดต่าง |
|---:|---|---|---|
| 3 | `/404` | `/:pathMatch(.*)*` (`not-found`) | catch-all อยู่ท้ายสุดเสมอ (`routes.spec.ts`) |
| 5, 7 | `/onboarding`, `/account/profile` | แชร์คอมโพเนนต์เดียว `@/views/auth/Onboarding.vue` | ต่างกันที่ create vs edit mode |
| 40 | `/finance/individual-accounts/{id}/statement` | `/finance/individual-accounts/:studentId(\d+)/statement` | ชื่อพารามิเตอร์ `:studentId` + regex `\d+` |
| 41 | `/finance/individual-accounts/{id}` | `/finance/individual-accounts/:studentId(\d+)` | ชื่อพารามิเตอร์ `:studentId` + regex `\d+` |
| 49 | `/finance/documents/{type}/{id}` | `/finance/documents/:docType/:docId` | ชื่อ `:docType`, `:docId` · ต้องอยู่หลัง `/by-no/:docNo` |
| 54 | `/finance/expense-vouchers/{id}` | `/finance/expense-vouchers/:id(\d+)` | regex `\d+` · อยู่หลัง `/new` |
| 57 | `/finance/income-batches/{id}` | `/finance/income-batches/:id(\d+)` | regex `\d+` · อยู่หลัง `/new` |
| 59 | `/finance/acknowledgements/{no}` | `/finance/acknowledgements/:receiptNo` | ชื่อ `:receiptNo` (เช่น `ACK-2569-0001`) |
| 61, 62 | `/finance/monthly-reports/new`, `/{id}` | แชร์ `MonthlyReportWizard.vue` (`:id(\d+)`) | อยู่หลัง `/new` |

### 1.4 ตารางเทียบครบ 62 เส้นทาง F2 → View → `FinanceService` / Layer ปัจจุบัน

| กลุ่ม | F2 # | Path จริง | View Component | `navTab` ปัจจุบัน | API Services หลักที่ใช้ (สรุปกลุ่มการเงินอย่างละเอียด) |
|---|---:|---|---|---|---|
| เข้าห้อง/บัญชี | 1–7 | `/`, `/login`, `/*`, `/lobby`, `/onboarding`, `/account`, `/account/profile` | `Landing`, `Login`, `NotFound`, `Lobby`, `Onboarding`, `AccountView` | — | `auth.ts`, `classroom.ts`, `student.ts` |
| หลัก/ตั้งค่า | 8–14 | `/dashboard`, `/more`, `/roadmap`, `/settings/academic-periods`, `/settings/audit-logs`, `/settings/notifications`, `/discord-connect` | `Dashboard`, `More`, `RoadmapView`, `AcademicPeriods`, `AuditLogs`, `NotificationSettings`, `DiscordConnectGuide` | `home` / `more` | `home.ts`, `academic.ts`, `audit.ts`, `notification.ts`, `push.ts`, `classroom.ts` |
| นักเรียน/งาน/ตาราง | 15–23 | `/students*`, `/tasks*`, `/schedules` | `StudentList/Add/Export/Edit/Profile`, `TaskList/Add/Edit`, `ScheduleManager` | `students` / `tasks` / `more` | `student.ts`, `task.ts`, `schedule.ts` |
| กิจกรรม/ประกาศ | 24–33 | `/activities*`, `/announcements*`, `/messages`, `/me/activity` | `Activity*`, `Announcement*`, `SendMessage`, `MyActivity` | `more` | `activity.ts`, `announcement.ts`, `action.ts`, `bookmark.ts`, `me.ts` |
| **การเงิน: หลัก** | **34** | `/finance` | `FinanceDashboard.vue` | `finance` | `getSummary`, `getAccounts`, `getBudgetOverview`, `getMoneyOwnership`, `exportTransactionsExcel`, `exportJournalExcel` |
| **การเงิน: ตั้งค่า** | **35** | `/finance/settings` | `FinanceSettings.vue` | `finance` | `get/updateFinanceSettings`, `get/create/update/deleteAccount`, `Categories`, `People`, `syncStudents`, `getCustody`, `PaymentChannels*`, `getPaymentChannelQr` |
| **การเงิน: เพิ่มรายการ** | **36** | `/finance/transactions/add` | `AddTransaction.vue` | `finance` | `getAccounts`, `getCategories`, `addTransaction`, `transferMoney`, `downloadReceiptPdf`, `uploadFinanceAttachments` |
| **การเงิน: เก็บเงิน** | **37–38** | `/finance/collections`, `/:id` | `CollectionList.vue`, `CollectionDetail.vue` | `finance` | `get/create/updateCollections`, `createCustomCharges`, `getCollectionStatus`, `confirmPayment`, `issueReceipt/Batch`, `discountBill`, `writeOffBill`, `get/upload/deleteFinanceAttachments` |
| **การเงิน: รายคน** | **39–41** | `/finance/individual-accounts`, `/:studentId`, `/:studentId/statement` | `IndividualAccounts.vue`, `IndividualAccountDetail.vue`, `StudentStatement.vue` | `finance` | `getIndividualAccounts/Detail/Statement`, `previewPaymentEvent`, `createPaymentEvent`, `createBulkPaymentEvent`, `createCreditRound`, `getCreditPlan`, `getStudentCredit`, `undoCreditApplication`, `issueInvoices/Room`, `uploadFinanceAttachments` |
| **การเงิน: ส่วนตัว** | **42** | `/finance/my-debts` | `MyDebts.vue` | `finance` | `getMyDebts` (**หมายเหตุ:** ยังไม่มี credit balance & วิธีชำระ/QR ในหน้านี้) |
| **การเงิน: ค่าปรับ** | **43–44** | `/finance/fines`, `/:id` | `FineList.vue`, `FineDetail.vue` | `finance` | `list/get/issue/update/cancelFines`, `getFineSummary`, `FineTypes*`, `confirmBatchPayment`, `Waivers*`, `Refunds*`, `FinanceAttachments*` |
| **การเงิน: รายงาน** | **45–47** | `/finance/aging`, `/statements`, `/budgets` | `ReceivablesAging.vue`, `FinancialStatements.vue`, `BudgetList.vue` | `finance` | `getReceivablesAging`, `exportTransactionsExcel`, `getTrialBalance`, `getIncomeStatement`, `getBalanceSheet`, `exportJournalExcel`, `Budgets*` |
| **การเงิน: เอกสาร** | **48–49** | `/finance/documents`, `/:docType/:docId` | `DocumentRegistry.vue`, `DocumentDetail.vue` | `finance` | `getDocuments`, `getDocumentDetail`, `downloadDocumentPdf`, `printDocumentBundle`, `dispatchDocumentVoid` (7 void methods), `uploadFinanceAttachments` |
| **การเงิน: รอส่งมอบ/ประวัติ** | **50–51** | `/finance/custody`, `/payment-history` | `CustodyList.vue`, `PaymentHistory.vue` | `finance` | `getCustody`, `createCustodyAccount`, `getCustodyMovements`, `create/voidCustodyHandover`, `getPaymentHistory`, `voidPaymentEvent` |
| **การเงิน: PV/INC/ACK** | **52–59** | `/finance/expense-vouchers*`, `/income-batches*`, `/acknowledgements*` | `ExpenseVoucher*`, `IncomeBatch*`, `Ack*` | `finance` | `get/createExpenseVouchers`, `downloadExpenseVoucherPdf`, `FinanceEvidence` (per line); `get/create/downloadIncomeBatches`; `get/issue/download/voidAcknowledgements` |
| **การเงิน: ปิดงบ** | **60–62** | `/finance/monthly-reports*` | `MonthlyReportList.vue`, `MonthlyReportWizard.vue` | `finance` | `get/create/finalize/void/downloadMonthlyReport*` |

### 1.5 ข้อขัดแย้งของ Design System, Navigation, CI Gates และ Glossary

1. **แท็บมือถือ 5 จุด:**
   - ปัจจุบัน (`constants/nav.ts:88-94`): `หน้าแรก · นักเรียน · งาน · การเงิน · เพิ่มเติม`
   - SyncRoom v2: `หน้าแรก · งาน · ตารางเรียน · การเงิน · เพิ่มเติม` (ย้าย `นักเรียน` ไปในเพิ่มเติม, ดึง `ตารางเรียน` ขึ้นมา)
   - **ต้องแก้พร้อมกัน 4 จุด:** `router/meta.ts` (`NavTabKey`), `constants/nav.ts` (`NAV_TABS` + `MORE_NAV_GROUPS`), `router/routes.ts` (`meta.navTab` ของ `/students*` และ `/schedules`), และ `router/__tests__/routes.spec.ts`.
2. **ชุดสี (Palette) & ความหมายสีแดง:**
   - ระบบปัจจุบัน (`tailwind.config.js`, `DESIGN.md`): พื้น `#F7F7F8` (`canvas`), การ์ด `#FFFFFF` (`surface`), เส้น `#E7E7EA` (`line`), ตัวอักษร `#1F2328` (`ink-1`), สีหลัก **`#1D4ED8` (`brand-700` น้ำเงิน)**, สีแดง `#DC2626` (`danger-*`) ใช้เฉพาะปุ่มลบ/แจ้งเตือน.
   - SyncRoom v2: พื้น `#F6F7FA`, เส้น `#E6E8EE`, ตัวอักษร `#202432`, สีหลัก **`#BC2339` (แดงเลือดหมู)** → ชนกับสี `danger-*` โดยตรง ต้องกำหนดคู่สีปุ่มลบให้ชัดเจน (เช่น ใช้โทน outline/neutral + confirm แทน หรือคงสี `brand` เดิมแล้วใช้เฉพาะ layout v2 — **ต้องให้ผู้ใช้ตัดสินใจก่อน Phase 1**).
3. **CI Gates ที่จะล้มทันทีถ้าเขียนตาม HTML ต้นแบบตรง ๆ:**
   - `npm run lint:colors` (`check-brand-colors.mjs`): ห้ามมี `#hex` ในทุกไฟล์ใต้ `src/` ยกเว้น 3 ไฟล์ (`main.css`, `theme.ts`, `Login.vue`) → **ต้องแก้ token ที่ `tailwind.config.js` + `main.css` + `theme.ts` เท่านั้น**.
   - `npm run lint:palette` (`check-status-palette.mjs`): ห้ามใช้คลาสสี Tailwind ดิบ (`red-*`, `rose-*`, `green-*`, `emerald-*`, `amber-*`, `blue-*`, ฯลฯ) → ใช้ semantic tokens (`brand-*`, `ok-*`, `warn-*`, `danger-*`, `info-*`, `ink-*`, `canvas`, `surface`, `line`).
   - `npm run lint:thai` (`check-thai-typography.mjs`): ห้าม `uppercase` หรือ `tracking-*` ใกล้ตัวอักษรไทย.
   - `npm run test:tap` (`check-tap-targets.mjs`): ทุกปุ่ม/ลิงก์/ไอคอนบนจอ 360×800 ต้อง `>= 44×44px` (ต้นแบบ v2 มี `.sm` 36px, `.removePic` 31px, `.icon` 42px ที่จะ **FAIL** — ต้องขยายเป็น `min-h-11 min-w-11`).
4. **คำศัพท์ที่ขัดกับ `docs/glossary.md` (10 คำหลัก):**
   - `สมาชิก` (ห้ามใช้เป็นชื่อหน้า/ปุ่ม/คอลัมน์ → ต้องใช้ **`นักเรียน`**)
   - `เครดิต` (Glossary ห้ามใช้ → ให้ใช้ **`เงินรับล่วงหน้า`** หรือแก้ Glossary ให้เป็นเอกฉันท์ก่อนเริ่ม Phase 1)
   - `กระเป๋า` (Glossary ใช้ **`บัญชี`**)
   - `ประวัติการแก้ไข` (Glossary บังคับ **`บันทึกกิจกรรม`**)
   - `บิลของฉัน` (Glossary ใช้ **`ยอดค้างชำระของฉัน`**)
   - `รายการเก็บเงิน` (Glossary ใช้ **`โปรเจกต์เก็บเงิน`**)
   - `ประวัติรายการ` (route ปัจจุบันใช้ **`ประวัติการรับเงิน`**)
   - `เงินรอส่งมอบ` (Glossary ใช้ **`เงินสดรอส่งมอบ`**)
   - `แนบรูป` / `รูปหลักฐาน` (Glossary ใช้ **`ไฟล์หลักฐานการเงิน`** เพราะรองรับ PDF ด้วย)

---

## ส่วนที่ 2 · ระบบรูปหลักฐานและคลังไฟล์ (End-to-End Trace & Gaps)

### 2.1 โครงสร้างฐานข้อมูล คลังไฟล์ และสัญญา API จริง
- **ตาราง:** `finance_attachments` (migrations `0014` + `0015`)
  - `owner_type CHECK IN ('transaction', 'student_payment', 'payment_event', 'receipt')` (ล็อกตรงกัน 4 ชั้น: DB CHECK, Router `Literal`, Service `OWNER_TYPES`, Storage `KEY_PATTERN`)
  - `file_kind IN ('image', 'pdf')` · `kind IN ('payment_proof', 'expense_evidence', 'withdrawal_evidence', 'other')`
- **พื้นที่จัดเก็บ:** `LocalMediaStorage` บน Docker named volume `${ENV_NAME}_media_data` → `/data/media` (แชร์ 3 backend replicas บน single-node Swarm):
  - เขียนแบบ atomic: `/data/media/tmp/{uuid}.part` → `fsync` → `os.replace` → `media/finance/{owner_type}/{owner_id}/{uuid}.webp` (+ `_thumb.webp` 480px) หรือ `.pdf`
  - **เขียนไฟล์ลงดิสก์ก่อน INSERT DB เสมอ** (เพื่อให้ DB backup ไม่ชี้ไฟล์ที่ยังไม่มี)
- **การประมวลผลไฟล์ฝั่งเซิร์ฟเวอร์ (`services/finance_attachments.py`):**
  - ตรวจ **magic bytes** (ไม่เชื่อ MIME/นามสกุลจาก client):
    - รูปภาพ (`JPEG`, `MPO`, `PNG`, `WEBP`, `HEIF` ถ้ามี `pillow-heif`): เพดาน **10 MB**, กัน decompression bomb >50MP, ≥64px, `exif_transpose()`, ปรับขนาดด้านยาว ≤1600px, แปลงเป็น **WebP q=80** (ลบ EXIF/ICC) + สร้าง **thumbnail 480px WebP q=80** ทันที
    - PDF (`%PDF-`): เพดาน **20 MB**, ≤30 หน้า, ไม่เข้ารหัส, rewrite ใหม่ด้วย `PdfWriter` (ตัด JS/embedded files)
  - โควตาปัจจุบัน: **5 ไฟล์/คำขอ**, **20 ไฟล์/เจ้าของ**, **100 MB/เจ้าของ**, **100 ไฟล์/ชม./ผู้ใช้**
  - คำนวณ SHA-256 หลังประมวลผลเพื่อตรวจ integrity (`verify_media.py`), **ไม่ dedup**
- **การเปิดดูและดาวน์โหลด (`GET /api/finance-files/{attachment_id}`):**
  - ใช้ **HMAC-SHA256 Signed URL** (`variant=full|thumb&viewer={user_id}&exp={ts}&sig={b64url}[&download=1]`), อายุ 10–15 นาที (TTL 900s ปัดทุก 300s) เพื่อให้ `<img src>` และแท็บ PDF เปิดได้ตรงโดยไม่ต้องใช้ axios blob
  - ทุก GET ตรวจลายเซ็น + **ตรวจ `require_member(conn, owner_room_id, viewer_id)` สดจาก DB**
  - Response headers: `Cache-Control: private, max-age=60, no-transform`, `Referrer-Policy: no-referrer`, `X-Content-Type-Options: nosniff`, `X-Robots-Tag: noindex`, `Content-Security-Policy: sandbox` (เฉพาะ PDF)
  - **ต่อท้าย PDF อัตโนมัติ:** `document_attachments.py::append_attachments_to_receipts()` รวมรูป (150 DPI A4) และ PDF หลักฐานต่อท้ายไฟล์เอกสารใน `render_receipt_pdf`, `render_document_pdf`, `render_document_bundle`, และ `/finance/system/receipts/pdf`

### 2.2 การผูกรูปหลักฐานในแต่ละ Flow (ระบบปัจจุบัน)

| Flow การเงิน | ผูกกับ `owner_type / owner_id` | อัปได้ตอนสร้างไหม? | แสดงใน `DocumentDetail` + ต่อท้าย PDF? | ช่องว่างเทียบ SyncRoom v2 |
|---|---|---|---|---|
| **รับเงินรายคน (v2 `ReceiveMoneyModal`)** | `payment_event` / `event_id` | Buffer ใน JS → อัปคำขอที่ 2 หลัง commit | ✅ (`_refs_for_receipt` ตาม `payment_event_id`) | ไม่มี staged upload (เน็ตหลุดหลัง commit = รายการเกิดแต่รูปหาย) |
| **รับเงินรายบิลเดิม (`CollectionDetail`, `FineDetail`)** | `student_payment` / `payment_id` | Buffer → อัปคำขอที่ 2 | ✅ (`_refs_for_receipt` ตาม `student_payment_id`) | `CollectionDetail` ไม่มี `attachment_file_count` |
| **รับเงินหลายคน (`BulkReceiveSheet`)** | — (ยังไม่มี UI) | ❌ | N/A | Backend สร้าง N `payment_event` (ยังไม่มี batch/shared owner หรือนโยบาย privacy ของรูปรวม) |
| **รายรับ/รายจ่ายเดี่ยว (`AddTransaction`)** | `transaction` / `transaction_id` | Buffer → อัปคำขอที่ 2 | ✅ (`legacy_transaction_id`) | แท็บ **โอนเงิน** ไม่มี UI และ `transfer_money` ไม่คืน `tx_id` |
| **ใบสำคัญจ่ายหลายบรรทัด (PV + CERT)** | รายบรรทัด: `transaction` / `line.finance_transaction_id`<br>หัวเอกสาร: `receipt` / `pv_receipt_id` | ❌ (`ExpenseVoucherCreate` มีแค่ text placeholder) · อัปได้เฉพาะหน้า Detail | ✅ (`_refs_for_receipt` รวมทั้ง `receipt` + ทุกบรรทัด + สืบทอดไปยัง `CERT` ผ่าน `related_receipt_id`) | ต้องเปิดแนบตั้งแต่หน้าสร้าง PV (และคืน `line.finance_transaction_id` หรือใช้ staged upload) |
| **ใบรับเงินหลายบรรทัด (INC)** | หัวเอกสาร: `receipt` / `inc_receipt_id` (และ `_refs_for_receipt` รองรับ `line.finance_transaction_id` แล้ว) | ❌ (`IncomeBatchCreate` & `IncomeBatchDetail` ไม่มี UI เลย) | ✅ | ต้องเพิ่ม UI อัปและแสดงใน Create + Detail |
| **โอนเงินระหว่างบัญชี (`POST /transfer`)** | ไม่มี (`transfer_money` คืนแค่ `{status, message}`) | ❌ | ไม่มีเอกสาร | ต้องคืน `tx_from_id` / `transfer_group_id` หรือรับ staged attachment |
| **ส่งมอบเงินรอส่งมอบ (`Custody Handover`)** | **ทำไม่ได้เลย** (`custody_handover` ไม่อยู่ใน `owner_type` CHECK!) | ❌ | ไม่มีเอกสาร | **ต้องเพิ่ม migration + `owner_type = 'custody_handover'`** |
| **เติมเครดิต (`CreditTopUpModal`)** | ยังไม่มี UI (backend คืน `finance_transaction_id` + `receipt.id` DEP แล้ว) | ❌ | ✅ ถ้าอัปผูกกับ `transaction` หรือ DEP `receipt` | เพิ่ม UI ในฟอร์มเติมเครดิตได้เลย |
| **แนบเพิ่มใน `DocumentDetail.vue`** | `receipt` / `doc_id` | ✅ (immediate upload) | ✅ | `FinanceDocumentAttachments.vue` **ไม่มีปุ่มลบรูป** |

### 2.3 ช่องว่างสำคัญของระบบรูปหลักฐานเทียบเกณฑ์ Phase 3
1. **เพดานไฟล์ไม่ตรงสเปก v2:** ปัจจุบัน `MEDIA_IMAGE_SIZE_LIMIT_MB = 10` (v2 ขอ **12 MB**), `MEDIA_MAX_UPLOAD_PER_REQUEST = 5` (v2 ขอ **6 รูป**), `MEDIA_MAX_FINANCE_ATTACHMENTS = 20` (v2 ขอ 6 — แนะนำคง 20 ที่ backend เพื่อรองรับ PV หลายบรรทัด หรือตั้งค่าแยกตาม flow).
2. **ไม่มี `has_attachments` filter และไม่มีตัวนับรูปในหน้าลิสต์ใหม่:** มีเฉพาะ `GET /finance/transactions` ที่มี `attachment_file_count`; `payment-history`, `payment-events`, `documents`, `collections/{id}` ไม่มีทั้งตัวนับและตัวกรอง "มีรูป".
3. **บั๊กอนุญาตอัปโหลดใส่ `payment_event` ที่ถูก void แล้ว:** `resolve_owner_room` ตรวจ `deleted_at IS NULL` กับ 3 ชนิดอื่น แต่ `finance_payment_events` ใช้ `status='voided'` จึงหลุดการกัน.
4. **ความเสี่ยงรั่วสลิปขึ้น Discord หากทำ Staged Upload:** ปัจจุบัน Discord notification ยิงก่อนอัปโหลดรอบที่ 2 จึงไม่มีสลิปติด PDF; ถ้าเปลี่ยนเป็น staged upload ที่ผูกตอน commit ต้อง **ปิดการต่อท้ายสลิปส่วนตัวใน `/finance/system/receipts/pdf`** ทันที.
5. **การเก็บกวาดไฟล์ค้าง:** `backend/scripts/purge_media.py` ลบแถวที่ soft-delete เกิน 30 วัน + orphan บนดิสก์เกิน 24 ชม. (แต่ยังไม่สแกน `/data/media/tmp/*.part` ที่อาจค้างจาก OOM/SIGKILL).

---

## ส่วนที่ 3 · ตารางสิทธิ์ RBAC และ Lifecycle Edge Cases

### 3.1 กลไกสิทธิ์จริงในระบบ
- **JWT เก็บเฉพาะ `user_id`** (`auth_service.py:345-351`) — **ไม่มี** `role`/`is_admin`/`permissions` ใน token ⇒ ฝั่ง backend ตรวจสิทธิ์จากตาราง `students` สดทุกคำขอ (ไม่มีปัญหา JWT ค้าง).
- **`AVAILABLE_PERMISSIONS` (`backend/core/rbac.py:8-20`) มี 9 สิทธิ์:** `VIEW_ALL_STUDENTS`, `MANAGE_STUDENTS`, `EXPORT_STUDENTS`, `HARD_DELETE_STUDENTS`, `MANAGE_FINANCE`, `MANAGE_CLASSROOM_SETTINGS`, `MANAGE_CLASSROOM_TASKS`, `MANAGE_ACTIVITIES`, `VIEW_AUDIT_LOGS`.
  - **ไม่มีสิทธิ์ `VIEW_FINANCE`** — การเงินแบ่งแค่ 2 ชั้นคือ `require_member` (อ่านทั้งหมด) vs `MANAGE_FINANCE` (เขียน/ย้อน/อนุมัติ).
  - `backend/config/roles.json` **ไม่ถูกโหลดตอนรันไทม์** เป็นเพียง template อ้างอิง; ตัวจริงอยู่ที่ `students.is_admin` (God Mode ในห้อง) + `students.permissions` (JSONB snapshot) + `SUPER_ADMIN_ID`.

### 3.2 ตารางสิทธิ์แยกตามความสามารถ (Phase 0 ข้อ 3)

| ความสามารถ | ตัวอย่าง Endpoint จริง | Guard ปัจจุบัน | หัวหน้า (`is_admin`) | เหรัญญิก (`MANAGE_FINANCE`) | นักเรียนทั่วไป (`require_member`) | คนนอก / `pending` / `inactive` | ช่องว่างเทียบ SyncRoom v2 |
|---|---|---|:---:|:---:|:---:|:---:|---|
| **1. ดูยอดรวมห้อง** (Dashboard, Accounts, Custody, งบการเงิน, งบประมาณ) | `/dashboard/ownership`, `/summary`, `/accounts`, `/custody`, `/trial-balance`, `/budgets` | `require_member` | ✅ | ✅ | ✅ | ❌ 403 | ต้นแบบ v2 ให้แยกมุมสมาชิกออกจากยอดเงินห้อง (หรือกำหนดกติกาห้องให้ชัด); `/dashboard/ownership` ส่ง `quick_actions` เขียนรายการให้ทุกคน |
| **2. ดูยอดค้าง/เครดิต/เดินบัญชี รายคน (ของคนอื่น)** | `/individual-accounts*`, `/debtors`, `/students/{id}/debts`, `/credits*`, `/payment-events*`, `/payment-history`, `/receivables/aging`, `/collections/{id}`, `/fine-waivers`, `/fine-refunds` | **`require_member`** | ✅ | ✅ | **✅ เห็นของเพื่อนทุกคน!** | ❌ 403 | **ช่องโหว่ใหญ่:** ขัดกับ `fines` ที่กันให้ดูเฉพาะของตัวเอง และขัดกับ v2 ที่ให้นักเรียนเห็นเฉพาะของตน |
| **2b. ดูยอดของตัวเองเท่านั้น** | `/finance/me/debts`, `/finance/fines`, `/finance/fines/{id}`, `/finance/fines/summary` | `require_member` + scope `my_student_id` | ✅ | ✅ | ✅ (เฉพาะของตน) | ❌ 403 | `/me/debts` ไม่มี `credit_balance` และไม่หัก `written_off_amount`; ไม่มี `/me/individual-account` หรือ `/me/documents` |
| **3. รับเงิน (รายคน / หลายคน / preview / ออกเอกสาร)** | `POST /payment-events/preview`, `/payment-events`, `/payment-events/bulk`, `PUT /payments/*`, `POST /receipts*`, `/acknowledgements` | `MANAGE_FINANCE` | ✅ | ✅ | ❌ 403 | ❌ 403 | ตรงเกณฑ์ (ฝั่ง UI ต้องซ่อน/guard route ด้วย) |
| **4. รายจ่าย / รายรับอื่น / โอน / เติมเครดิต / ส่งมอบ / ค่าปรับ / งบ** | `POST /transactions`, `/transfer`, `/expense-vouchers`, `/income-batches`, `/credits*`, `/custody/*`, `/collections*`, `/budgets*`, `/fines*` | `MANAGE_FINANCE` | ✅ | ✅ | ❌ 403 | ❌ 403 | ตรงเกณฑ์ |
| **5. ย้อนรายการ / ยกเลิก / ตัดหนี้ / อนุมัติยกเว้น-คืนค่าปรับ** | `POST /payment-events/{id}/void`, `/expense-vouchers/{id}/void`, `/income-batches/{id}/void`, `/documents/{t}/{id}/void`, `/custody/handovers/{id}/void`, `DELETE /transactions/{id}`, `/write-off`, `/discount`, `approve` | `MANAGE_FINANCE` (+ Maker-Checker สำหรับ approve waiver/refund) | ✅ | ✅ | ❌ 403 | ❌ 403 | ตรงเกณฑ์ (ขาด void ของ `bill_adjustments` และไม่มี period lock) |
| **6. ปิดงวด (Monthly Report RPT)** | `POST /monthly-reports`, `/{id}/finalize`, `/{id}/void` | `MANAGE_FINANCE` | ✅ | ✅ | ❌ 403 (อ่าน/โหลด PDF ได้) | ❌ 403 | ไม่มี edit/reopen (ต้อง void แล้วออก `-v2`) |
| **7. อัปโหลด / ลบรูปหลักฐาน** | `POST /attachments/{t}/{id}`, `DELETE /attachments/{id}` | `MANAGE_FINANCE` | ✅ | ✅ | ❌ 403 | ❌ 403 | ตรงเกณฑ์ (ต้องกันอัปใส่ `payment_event` ที่ void แล้ว) |
| **8. ดูรูป / ดาวน์โหลดรูป / พิมพ์ PDF** | `GET /attachments/{t}/{id}`, `GET /api/finance-files/{id}`, `GET /documents/{t}/{id}/pdf`, `POST /documents/print-bundle` | **`require_member`** | ✅ | ✅ | **✅ ดูสลิป & โหลด PDF เพื่อนทุกคนได้!** | ❌ 403 | **ช่องโหว่ Privacy:** ต้องจำกัดสลิปการรับเงินให้เฉพาะ `MANAGE_FINANCE` หรือเจ้าของบิล (และรูปรวมหลายคนให้เฉพาะ `MANAGE_FINANCE` เท่านั้น) |
| **9. ส่งออก (Excel การเงิน vs รายชื่อนักเรียน)** | `POST /finance/export`, `GET /finance/export/journal` vs `POST /export` (students) | การเงิน: **`require_member`** · นักเรียน: `EXPORT_STUDENTS` | ✅ | ✅ | **✅ ส่งออก Excel การเงิน + AR ทุกคนได้!** | ❌ 403 | **ช่องโหว่:** `POST /finance/export` มีแผ่น AR ชื่อ-รหัส-หนี้-ค่าปรับของทุกคน ควรล็อก `MANAGE_FINANCE` |
| **10. ตั้งค่าการเงิน / ทะเบียนผู้เกี่ยวข้อง / บันทึกกิจกรรม** | `PATCH /finance/settings`, `/accounts`, `/categories`, `/channels`, `/people`; `GET /audit-logs` vs legacy `GET /logs` | เขียน: `MANAGE_FINANCE` · `/audit-logs`: `VIEW_AUDIT_LOGS` · **legacy `/logs` & `GET /finance/people`: `require_member`** | ✅ | ✅ (แต่ `FinanceDashboard` ซ่อนปุ่มตั้งค่าด้วย `isAdmin`!) | ❌ เขียนไม่ได้ แต่ดู **`/logs`** และ **`people.phone`** ได้! | ❌ 403 | แก้ปุ่มตั้งค่าใช้ `canManageFinance`, ปิด/ล็อก legacy `/logs`, mask `finance_people.phone` + เพิ่ม `"phone"` ใน `AuditLogger` redaction |

### 3.3 กรณีขอบเขต Lifecycle (เปลี่ยนห้อง · พ้นสภาพ · เปลี่ยนผู้ดูแล)

| กรณี | Backend ปัจจุบัน | Frontend ปัจจุบัน | ช่องโหว่ / สิ่งที่ต้องแก้ |
|---|---|---|---|
| **เปลี่ยนห้อง** | Stateless ตาม `{target_id}` + `require_member` | `MainLayout` remount ด้วย `:key="path::roomId"`, `switchRoom()` พาไป `/dashboard` | `Lobby.vue:188` ไม่บล็อก `status='inactive'`; `AppMenus.vue:43-65` & `switchRoom()` ไม่กรอง `pending`/`inactive` → สลับเข้าห้องที่ไม่ได้ใช้งานแล้วพัง 403 ทั้งหน้า |
| **พ้นสภาพ (`inactive`)** | `require_member` & `require_permission` ปฏิเสธ 403 ทุก endpoint การเงิน | ยังเห็นห้องใน Lobby/Switcher และกดเข้าได้ | **CRITICAL:** `services/student/students.py:242-270` (`update_student`) ไมเช็ค `status='active'` ของ `actor_row` ⇒ **แอดมินที่ถูกตั้ง `inactive` แก้ `status` ตัวเองกลับเป็น `active` ได้!** ต้องแก้ก่อนเปิดใช้งาน |
| **เปลี่ยนผู้ดูแล / ถอดสิทธิ์กลาง Session** | มีผลทันทีใน request ถัดไป (เพราะตรวจ DB สด) | **`authStore.rooms` ใน `localStorage` ค้างเก่าทั้ง session** (โหลดเฉพาะตอน `MainLayout` mount หรือเข้า `/lobby`) | ต้อง refresh `authStore.rooms` เมื่อเปลี่ยนห้อง, tab focus, หรือเมื่อ `api.ts` เจอ 403 และเคลียร์/redirect ออกถ้าสิทธิ์หาย |
| **ผู้ใช้ถูกลบ (`users.deleted_at IS NOT NULL`)** | `get_current_user` ไม่เช็ค `users.deleted_at IS NULL` (เช็คเฉพาะตอน refresh) | ยังยิง `/auth/me`, `/create`, `/join` ได้จน token หมดอายุ | เพิ่ม `AND deleted_at IS NULL` ใน `get_current_user` |
| **Signed URL รูปหลังถูกถอดสิทธิ์** | `resolve_attachment_for_serving` เช็ค `require_member` สด → **ถูกบล็อก 403 ทันที** | แสดงสถานะรูปโหลดไม่ได้ + ปุ่มลองใหม่ | ข้อพึงระวัง: URL ของสมาชิกที่ยัง `active` สามารถส่งต่อให้คนนอกเปิดได้ในกรอบ 10–15 นาที |

---

## ส่วนที่ 4 · นิยามยอดเงิน & ชุดเทียบยอดเชิงประจักษ์ (Empirical Baseline Dataset)

### 4.1 ที่มาของทุกยอดหลักและนิยาม "เงินห้องที่ใช้ได้"

| ชื่อยอดใน SyncRoom v2 | Endpoint จริงที่ควรใช้ | สูตรจริงในโค้ด Backend | ข้อสังเกต / สิ่งที่ต้องระวัง |
|---|---|---|---|
| **เงินห้องที่ใช้ได้** | `GET /finance/dashboard/ownership` → **`net_room_money`** | `room_wallets + custody_held - credit_liability` (**ไม่ clamp เป็น 0 แม้ติดลบ**) | **รวม `custody_held` (เงินที่ผู้รับถืออยู่)** ตรงกับต้นแบบ v2 (`cash() - credits()`) แต่ **ยังไม่แยก `fund_type` (`room_fund` vs `pass_through`)** — ต้องยืนยันกับเหรัญญิกว่าต้องการนับ `custody_held` รวมในตัวเลขใหญ่ หรือให้แสดงเฉพาะ `room_wallets - credit_liability` แล้วแยก `custody_held` ต่างหาก |
| **กระเป๋าเงินห้อง (ไม่รวมผู้ถือ)** | `GET /finance/dashboard/ownership` → `room_wallets` | `SUM(balance) FILTER (WHERE NOT is_custody AND deleted_at IS NULL)` | แยกจาก `custody_held` ชัดเจนแล้ว (ห้ามใช้ `GET /finance/summary` → `net_worth` เพราะในยุค v2 มันรวมลูกหนี้ AR `11001`/`11002` เข้ามาด้วย!) |
| **เงินรอส่งมอบ (ผู้ถือเงิน)** | `GET /finance/dashboard/ownership` → `custody_held`, `by_receiver[]` หรือ `GET /finance/custody` | `SUM(balance) FILTER (WHERE is_custody AND deleted_at IS NULL)` | `GET /finance/accounts` ปัจจุบันรวมปนกันโดยไม่บอก `is_custody` และไม่กรอง `deleted_at IS NULL` |
| **เครดิตสมาชิก (เงินรับล่วงหน้า)** | `GET /finance/dashboard/ownership` → `credit_liability` | `SUM(DISTINCT ON (student_id) balance_after ORDER BY student_id, id DESC)` จาก `student_credits WHERE deleted_at IS NULL` | ถือเป็น **หนี้สิน (Liability `2099`)** ไม่ใช่รายรับของห้อง |
| **ค้างรับก่อนหักเครดิต** | `GET /finance/dashboard/ownership` → `receivable_total` | `SUM(FC.amount - paid_amount - written_off_amount)` ที่ `_open_bill_predicate()` และ `> 0.005` | ตรงกับ `GET /finance/receivables/aging` (`grand_total`) และ `GET /finance/individual-accounts` เป๊ะ (รวมทั้งค่าโครงการและค่าปรับ) |
| **รายรับ / รายจ่าย รายเดือน** | `GET /finance/summary?month=&year=` | แบ่งตาม `CUTOFF_DATE = 2026-09-01`: ก่อน cutoff อ่าน `finance_transactions` (ตัด transfer); ตั้งแต่ cutoff อ่าน `journal_entries` (ตัด `opening_balance`) | **ข้อควรรู้:** ยุค v2 บันทึกรายได้แบบ **คงค้าง (accrual)** ตอนออกบิล (`Dr AR / Cr Revenue`) ไม่ใช่ตอนรับเงินสด — ทำให้ "รายรับรายเดือน" บน summary ≠ "เงินสดที่รับเข้าจริงในเดือนนั้น"! |
| **ยอดค้าง & เครดิต รายคน** | `GET /finance/individual-accounts` / `/{student_id}` | `outstanding_total`, `overdue_total`, `upcoming_total`, `credit_balance`, `ready_to_apply = min(credit, outstanding)` | ระวัง: คืนยอดเงินเป็น **string ทศนิยม 2 ตำแหน่ง** (`"250.00"`) ต่างจาก `ownership`/`summary` ที่คืน `float` |

### 4.2 ชุดเทียบยอด 14 กรณี + โอน/ส่งมอบ/ปิดงบ (รันทดสอบจริงกับ PostgreSQL 16 `test_db`)

> **การตั้งค่าเริ่มต้นต่อห้องจำลอง:** กระเป๋าเงินสด `2,150.00` + ธนาคาร `9,200.00` = `11,350.00` (ก่อนเติมเครดิต; เมื่อเติมเครดิต `C` บาท `room_wallets` เพิ่มเป็น `11,350 + C`, `credit_liability = C`, `net_room_money` ยังคง `11,350.00` เสมอ) · รันผ่าน `FinanceService` จริงทั้งหมด 100%

| กรณี | ยอดก่อนทำ (นักเรียน / ห้อง) | คำสั่งที่ยิงจริงเข้า Backend | ผลจริงจาก Backend (วัดได้) | เทียบกับเกณฑ์ใน `SyncRoom-Phases.md` |
|---|---|---|---|---|
| **1. เปิดฟอร์ม / Preview** | ค้าง `250.00`, เครดิต `50.00` | `preview_allocation(amount=200, use_credit=True)` | `allocations=[cash 200, credit 50]`, `total_applied=250.00`, `credit_used=50.00`, `credit_added=0.00`, ไม่มี write | ✅ **ตรง** (หมายเหตุ: UI ต้องคำนวณแนะนำ `250 - ready_to_apply(50) = 200` เอง และส่ง `use_credit=True` เพราะ backend default เป็น `False`) |
| **2. ปิดเครดิต** | ค้าง `250.00`, เครดิต `50.00`, `wallets=11400`, `net=11350` | `create_payment_event(amount=250, use_credit=False)` | `REC-2569-0001`, `credit_used=0`, ค้าง `0`, เครดิตคง `50`, `wallets=11650 (+250)`, `net=11600` | ✅ **ตรงทุกสตางค์** |
| **3. จ่ายบางส่วน** | ค้าง `250.00`, เครดิต `50.00`, `wallets=11400`, `net=11350` | `create_payment_event(amount=75, use_credit=True)` | `REC-2569-0001`, `amount_received=75`, `credit_used=50`, `total_applied=125`, ค้าง `125`, เครดิต `0`, `wallets=11475 (+75)`, `net=11475`, `warnings=["PARTIAL_PAYMENT"]` | ✅ **ตรงทุกสตางค์** (หมายเหตุ: ในกรณี 2 บิล backend ตัดเงินสดก่อนเครดิตในบิลแรก) |
| **4. จ่ายต่อจากแถวก่อน** | ค้าง `125.00`, เครดิต `0.00`, `wallets=11475`, `net=11475` | `create_payment_event(amount=150, use_credit=True, excess_action='credit')` | `REC-2569-0002` + `DEP-2569-0002`, `total_applied=125`, `credit_added=25`, ค้าง `0`, เครดิต `25`, `wallets=11625 (+150)`, `net=11600` | ✅ **ตรงทุกสตางค์** |
| **5. จ่ายเกิน (มีเครดิตเดิม)** | ค้าง `250.00`, เครดิต `50.00`, `wallets=11400`, `net=11350` | `create_payment_event(amount=230, use_credit=True, excess_action='credit')` | `REC-2569-0001` (**`deposit_no=null`**), **`credit_used=20.00`**, **`credit_added=0.00`**, `total_applied=250`, ค้าง `0`, เครดิต `30`, `wallets=11630 (+230)`, `net=11600`, `warnings=["CREDIT_REMAINS"]` | ⚠️ **ต่างที่รายละเอียดการตัด!** ยอดสุทธิปลายทางตรงทุกตัว (`wallets +230`, ค้าง `0`, เครดิต `30`) **แต่** backend ตัดเงินสด 230 ก่อนแล้วค่อยดึงเครดิตแค่ 20 (ไม่ดึง 50 แล้วคืน 30 เป็น DEP) → **Phase 2A ต้องใช้ `allocation.py` เป็นแหล่งเดียวและปรับข้อความหน้าตรวจให้สอดคล้อง** |
| **6. ยกเลิกแถวก่อนทันที** | ค้าง `0`, เครดิต `30`, `wallets=11630`, `net=11600` | `void_payment_event(reason="ทดสอบยกเลิกทันที")` | `reversed={amount:230, paid_amount_delta:-250, credit_restored:20, accounts:[-230]}` → กลับเป็น ค้าง `250`, เครดิต `50`, `wallets=11400`, `net=11350` และเก็บเลข `REC-2569-0001` ไว้ | ✅ **ตรงทุกสตางค์** |
| **7. ใช้เครดิตล้วน** | ค้าง `250.00`, เครดิต `350.00`, `wallets=11700`, `net=11350` | `create_payment_event(amount=0, use_credit=True, wallet_account_id=w_cash)` | `receipt_no=null`, `deposit_no=null`, `credit_used=250`, ค้าง `0`, เครดิต `100`, `wallets=11700 (+0)`, `net=11600` | ⚠️ **ยอดตรง แต่สัญญา API บังคับส่ง `wallet_account_id > 0`** แม้รับจริงเป็น 0 (คอลัมน์ DB เป็น `NOT NULL`) — UI ต้องส่ง default wallet หรือทำให้ optional ใน Phase 2 |
| **8. ไม่มีเครดิต** | ค้าง `150.00`, เครดิต `0.00` | เปิดจาก `individual-accounts` | `ready_to_apply="0.00"` → แนะนำ `150.00`, ซ่อน toggle เครดิต | ✅ **ตรง** |
| **9. คนละบิล (manual)** | บิล A `150` + บิล B `100`, เครดิต `50` | `create_payment_event(amount=100, use_credit=True, bill_selection='manual', bill_ids=[A])` | `REC-2569-0001`, ปิดเฉพาะบิล A (`150`), บิล B ยังค้าง `100.00`, เครดิต `0`, `wallets +100`, `warnings=["UNSELECTED_OPEN_BILLS"]` | ✅ **ตรงทุกสตางค์** |
| **10. ทศนิยมสตางค์** | ค้าง `250.75`, เครดิต `50.99`, `wallets=11400.99` | `create_payment_event(amount=199.76, use_credit=True)` | `REC-2569-0001`, `amount_received=199.76`, `credit_used=50.99`, `total_applied=250.75`, ค้าง `0`, เครดิต `0`, `wallets=11600.75` | ✅ **ตรงทุกสตางค์ (int satang)** |
| **11. รับทั้ง 4 คน (Bulk)** | ค้าง `250, 170, 150, 200` · เครดิต `50, 100, 0, 0` (`wallets=11500, cr=150, net=11350, ar=770`) | `create_bulk_payment_events(items=[200+cr, 70+cr, 150, 200])` | `total_amount_received="620.00"`, ออก 4 ใบ `REC-2569-0001..0004`, `wallets=12120 (+620)`, `credit_liability=0 (-150)`, `net=12120`, `ar=0` | ✅ **ตรงทุกสตางค์** |
| **12. กดซ้ำ / เน็ตหลุด (Replay)** | ยิงคำขอ Bulk เดิมซ้ำด้วย `idempotency_key` เดิม | `create_bulk_payment_events(...)` รอบที่ 2 | `reused=True`, ได้เลข `REC-2569-0001..0004` ชุดเดิม, `wallets` คง `12120` ไม่เพิ่มซ้ำ | ✅ **ตรง** (⚠️ ข้อควรระวัง: Single `create_payment_event` ยังไม่ตรวจ payload hash ตอน replay — ถ้าส่ง key เดิมแต่คนละยอดจะได้ 200 event เก่าแทน 409) |
| **13a. โอนภายใน** | `room_wallets=12120`, `custody_held=0`, `net=12120` | `transfer_money(cash→bank, 100)` | `room_wallets=12120`, `total_cash=12120`, `net_room_money=12120` (ไม่เปลี่ยนรายรับ/รายจ่าย) | ⚠️ **ยอดตรง** แต่ `POST /transfer` ไม่มี `idempotency_key` และไม่คืน `tx_id` |
| **13b. ส่งมอบเงิน (Custody)** | `room_wallets=12120`, `custody_held=0`, `net=12120` | `create_handover(cash→custody, 350)` | `room_wallets=11770 (-350)`, `custody_held=350 (+350)`, `total_cash=12120`, **`net_room_money=12120` (ไม่ลด)** | ✅ **ตรงกับต้นแบบ v2** (ยืนยันว่าสูตร `net_room_money` รวม custody แล้ว — รอยืนยันนิยามกับเหรัญญิก) |
| **14. ปิดงวดแล้ว** | `RPT-2569-11` ถูก `finalize` แล้ว (`status='final'`) | `create_payment_event(event_at=2026-11-15T10:00Z)` | **`ACCEPTED_NO_PERIOD_LOCK`** — บันทึกผ่านและออก `REC-2569-0001` ได้! | ❌ **ไม่ผ่านเกณฑ์ Phase 2C!** Backend ยังไม่มี period lock เลย (รวมถึง `finalize_monthly_report` ไม่ยอมรับ variance≠0 แม้กรอกเหตุผล และ `closing_cash` ผสม accrual revenue) |

### 4.3 บั๊กแฝงฝั่ง Backend ที่ตรวจพบระหว่างไล่สูตร (ควรเก็บงานใน Phase 2)
1. **ไม่มี optimistic lock / stale-balance check** ใน `create_payment_event` (ถ้ามีคนอื่นรับบิลเดียวกันในโหมด `auto` ไปก่อน ระบบจะนำเงินสดไปตัดบิลถัดไปหรือเก็บเป็นเครดิตโดยไม่เตือน).
2. **`DELETE /finance/transactions/{id}` (`revert_transaction`) ไม่กันรายการลูกของ v2** (`payment_event_id`, `expense_voucher_id`, `income_batch_id`) — ถ้าถูกยิงตรงจะทำให้สถานะเอกสาร v2 แตกออกจากกัน.
3. **4 เส้นทางเดิมไม่หัก `written_off_amount`**: `get_student_debts` (`/me/debts`), `get_all_debtors`, `_confirm_single_payment`, `_build_plan` / `_apply_plan_locked` (รวม `credit_rounds.py`).
4. **ไม่มี endpoint ยกเลิก `finance_bill_adjustments`** (ตารางมีคอลัมน์ `status/voided_at/void_reason` แต่ยังไม่มี service/route).
5. **คอลัมน์ `voided_by` หายไป** ใน `finance_income_batches`, `finance_custody_handovers`, `finance_monthly_reports` (มีเฉพาะใน `audit_logs`).

---

## ส่วนที่ 5 · แผนความเข้ากันได้ของ DB / Storage / API และ Backup & Restore

### 5.1 การสำรองและกู้คืนข้อมูล (Backup & Restore Readiness)
- ระบบมีชุด ops ครบอยู่แล้วภายใต้ `ops/finance-media/` และ `backend/scripts/`:
  - `ops/finance-media/backup.sh`: ใช้ `flock` → `pg_dump -Fc` (+ `pg_restore --list` ตรวจอ่านกลับ) **ก่อน** → `tar -czf` volume `${ENV_NAME}_media_data` (exclude `./tmp`) (+ `tar -tzf` ตรวจอ่านกลับ) → `rclone copy` ไป offsite (retention 30 วัน).
  - `ops/finance-media/restore.sh`: ซ้อมกู้คืนแบบ non-destructive ลง scratch DB `<db>_drill_<ts>` + แตกไฟล์ลง `/tmp` + รัน `backend/scripts/verify_media.py` ตรวจทุกแถวและ SHA-256.
  - **ผลการทดสอบจริงใน Phase 0 บน `test_db`:** อัปโหลดรูป PNG 200×200 → แปลงเป็น WebP + สร้าง thumb (2 ไฟล์บนดิสก์) → เปิดผ่าน signed URL สำเร็จ → รัน `python /app/scripts/verify_media.py` ได้ **exit code 0** (`แถวทั้งหมด 1 · ไฟล์บนดิสก์ 2 · 🟢 ตรงกันทั้งหมด`).
- **สิ่งที่ต้องเตรียมก่อนมี migration ใด ๆ ใน Phase 2/3:**
  1. รัน `ops/finance-media/backup.sh` และซ้อม `ops/finance-media/restore.sh` บน staging ก่อน apply migration.
  2. เขียนคู่มือ production in-place restore (ปัจจุบัน `restore.sh` เป็น drill-only) และตรวจ crontab บนเครื่อง production ว่า `backup.sh` / `purge_media.sh --apply` / `check_disk.sh` ถูกติดตั้งจริง.

### 5.2 แนวทางอ่านข้อมูลรุ่นเก่า (Legacy Coexistence)
- **ห้ามแก้ข้อมูลหรือ backfill เอกสารเก่า:** ใบเสร็จยุค v1 (`layout_version=1`) และใบสำคัญจ่ายก่อน P4.1 ยังต้องพิมพ์ซ้ำได้ตรงกระดาษเดิม (`receipt.html` vs `receipt_v2.html`).
- **ห้ามรื้อเส้นทาง cutoff:** `CUTOFF_DATE = 2026-09-01` ยังคุม `get_summary`, `get_transactions` (3-way strangler), และงบการเงิน ส่วน `budgets.py` อ่าน `finance_transactions` ล้วนต่อไป.
- **คงลิงก์เดิมทั้งหมด:** `/finance/debtors`, `/finance/credits`, `/finance/receipts`, `/finance/receipts/:receiptNo`, `/finance/documents/by-no/:docNo`, `/finance/transactions`, `/finance/my-debts`, `/activities`.

### 5.3 จำกัดการเปลี่ยน DB / API เฉพาะส่วนที่ระบบเดิมรองรับไม่พอ (Additive Only)

| รอบงาน | การเปลี่ยน Backend / DB ขั้นต่ำ (Additive เท่านั้น — ไม่ทำลาย Bot/Web เดิม) |
|---|---|
| **Pre-Phase 1 (Security & Hygiene)** | 1) แก้ `update_student` (`students.py:242`) เช็ค `status='active' AND deleted_at IS NULL` กัน inactive admin กู้สิทธิ์ตัวเอง<br>2) แก้ `GET /finance/accounts` เพิ่ม `WHERE deleted_at IS NULL` + ส่ง `is_custody`, `owner_person_id`, `is_primary`<br>3) แก้ `written_off_amount` ใน `get_student_debts` (`/me/debts`), `get_all_debtors`, `_confirm_single_payment`, `credits.py`<br>4) เพิ่ม `GET /finance/me/individual-account` (หรือเติม `credit_balance` ใน `/me/debts`) และจำกัดสิทธิ์ endpoint รายคน/export/legacy `/logs` ตามนโยบายห้องที่ตกลง |
| **Phase 2 (รับเงิน & ปิดงวด)** | 1) เพิ่ม payload-hash check ตอน replay ของ single `POST /finance/payment-events` (คืน 409 เมื่อคนละ payload)<br>2) เพิ่ม optional `expected_outstanding` (optimistic concurrency guard) ใน `PaymentEventCreate` เพื่อแจ้งเตือนเมื่อมีคนรับเงินชนกันในโหมด `auto`<br>3) เพิ่ม helper `_assert_period_open(conn, room_id, event_date)` เช็ค `finance_monthly_reports WHERE status='final'` ในทุกเส้นทางเขียน/ย้อนรายการ (ตาม Test Case 14)<br>4) กัน `DELETE /finance/transactions/{id}` ไม่ให้ลบแถวลูกที่มี `payment_event_id`/`expense_voucher_id`/`income_batch_id`<br>5) เพิ่ม `idempotency_key` (optional เพื่อไม่พัง bot) + คืน `tx_from_id` ใน `POST /finance/transfer`<br>6) (ถ้าต้องการ) ทำ `wallet_account_id` เป็น optional เมื่อ `amount_received == 0` (fallback ไป primary wallet ใน service เหมือน `credit_rounds.py`) |
| **Phase 3 (รูปหลักฐาน & ประวัติ)** | 1) Migration ใหม่ (`0016_*`): เพิ่ม `'custody_handover'` (และ `'staged'` ถ้าเลือกใช้ staged upload) ใน `finance_attachments.owner_type` CHECK + คอลัมน์ `visibility` (`'room'` / `'managers_only'` / `'owner_or_managers'`) สำหรับสลิปส่วนตัวและรูปรวมหลายคน<br>2) ปรับค่า default config: `MEDIA_IMAGE_SIZE_LIMIT_MB=12`, `MEDIA_MAX_UPLOAD_PER_REQUEST=6` (และคง `MEDIA_MAX_FINANCE_ATTACHMENTS=20`)<br>3) เพิ่ม Staged upload (`POST /finance/attachments/staged` + `staged_attachment_ids` ใน create DTOs) + เก็บกวาด staged หมดอายุใน `purge_media.py`<br>4) **ปิดการต่อท้ายสลิปส่วนตัวใน `/finance/system/receipts/pdf`** (กันสลิปหลุดไป Discord)<br>5) แก้ `resolve_owner_room` บล็อกการอัปโหลดใส่ `payment_event` ที่ `status='voided'`<br>6) เพิ่ม `attachment_count` และ `has_attachments` filter ใน `GET /finance/payment-history`, `GET /finance/documents`, `GET /finance/transactions` (และขยาย `payment-history` หรือเพิ่ม unified timeline endpoint ให้รวม PV/INC/Transfer ด้วย) |

---

## การตัดสินใจที่อนุมัติแล้วก่อนเริ่ม Phase 1 (Approved Decision Gate — 2026-12-26)

ผู้ใช้ยืนยันทั้ง 6 ข้อครบถ้วนแล้ว — ใช้เป็นสัญญาหลักสำหรับ Phase 1–5:

1. **นิยาม "เงินห้องที่ใช้ได้" (Dashboard ตัวเลขใหญ่):** แสดงเฉพาะ **เงินห้องทั้งหมด (`total_cash` = `room_wallets + custody_held`)** คู่กับ **ลูกหนี้ / ค้างรับ (`receivable_total`)** — ตัด "ยอดเครดิตรวม" และ "เงินห้องจริง (`net_room_money`)" ออกจากการ์ดหลักให้หน้าจอสะอาดและอ่านทันที (รายละเอียดแยกรายกระเป๋าและผู้ถือเงินเปิดดูผ่านปุ่ม `(i)` ได้)
2. **ความเป็นส่วนตัวข้อมูลการเงินและสลิป:** คงความโปร่งใสทั้งห้อง (`require_member`) — **ทุกคนในห้องดูทุกรายการโอนและสลิปหลักฐานได้** ส่วนการแยกมุมมองบนหน้า `/finance` แยกเฉพาะปุ่มเขียนรายการ (`MANAGE_FINANCE`) และให้สมาชิกเริ่มต้นที่มุมส่วนตัวพร้อมสลับดูการเงินห้องแบบอ่านอย่างเดียวได้
3. **สีหลัก & คำศัพท์:** คง**ธีมสีเดิมของระบบ** (`#1D4ED8` brand-700, `#F7F7F8` canvas, `#E7E7EA` line, `#1F2328` ink-1 ใน `tailwind.config.js` / `main.css` / `theme.ts`) แล้วใช้โครงสร้างและการจัดวางทั้งหมดตาม SyncRoom v2 และอัปเดต `docs/glossary.md` ให้สอดคล้อง
4. **สูตรตัดบิล Case 5:** ยึดสูตร **เงินสดก่อนเครดิต** ของ `allocation.py` จริง (`credit_used=20, credit_added=0, credit_after=30`)
5. **ปิดงบรายเดือน:** เพิ่ม **Server-Side Period Lock** ใน Phase 2C ให้ปฏิเสธการบันทึก/ย้อนรายการเข้าเดือนที่ปิดงบแล้ว
6. **แท็บล่างมือถือ 5 จุด:** เปลี่ยนเป็น **`หน้าแรก · งาน · ตารางเรียน · การเงิน · เพิ่มเติม`** (ย้าย `นักเรียน` ไปใน `เพิ่มเติม` และวาง `กิจกรรม` ลำดับแรกใน `เพิ่มเติม`)
