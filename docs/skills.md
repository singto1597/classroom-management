# Classroom-Sync Knowledge Base (skills.md)

<!-- TOC:START — สร้างด้วย `node scripts/skills-toc.mjs` ห้ามแก้ด้วยมือ -->

**สารบัญ 305 หัวข้อ** — เลื่อนด้วยลิงก์ หรือ `Ctrl+F` ชื่อหัวข้อ

- [📝 \[2026-05-16\] Initial Project Audit Findings](#2026-05-16-initial-project-audit-findings)
- [🛠️ Auth Service - OAuth Linking Validation & Idempotency Patterns](#auth-service---oauth-linking-validation-idempotency-patterns)
- [🛠️ Auth Test Suite - Patterns for 100% Pass](#auth-test-suite---patterns-for-100-pass)
- [🛠️ Class Roadmap Org Chart View - Frontend Implementation](#class-roadmap-org-chart-view---frontend-implementation)
- [🛠️ User Onboarding Profile Update - SQL Parameter Order Alignment](#user-onboarding-profile-update---sql-parameter-order-alignment)
- [🛠️ Frontend Onboarding Guard - Required Profile Fields Enforcement](#frontend-onboarding-guard---required-profile-fields-enforcement)
- [🛠️ Frontend Onboarding Form - Expanded Profile Fields Collection](#frontend-onboarding-form---expanded-profile-fields-collection)
- [🛠️ Frontend Onboarding Form - Pre-fill, Validation, and Payload Refactor](#frontend-onboarding-form---pre-fill-validation-and-payload-refactor)
- [🛠️ Frontend Onboarding Form - Dynamic Required Fields & Direct Payload (Implementation Detail)](#frontend-onboarding-form---dynamic-required-fields-direct-payload-implementation-detail)
- [🛠️ Frontend Onboarding Form - Thai Address Autocomplete with `thailand-address`](#frontend-onboarding-form---thai-address-autocomplete-with-thailand-address)
- [🛠️ Thai Address Autocomplete - Debounce, Mobile Blur, and Empty-Query Handling](#thai-address-autocomplete---debounce-mobile-blur-and-empty-query-handling)
- [🛠️ RBAC Enforcement - Never Comment Out `require_permission` in Services](#rbac-enforcement---never-comment-out-requirepermission-in-services)
- [🛠️ RBAC - Read Transparency vs Write: `require_member` for Finance GET](#rbac---read-transparency-vs-write-requiremember-for-finance-get)
- [🛠️ Room Creation - Frontend-Primary, Bot as Optional Adapter](#room-creation---frontend-primary-bot-as-optional-adapter)
- [🛠️ Schema Audit Trap - `rooms` Table Has NO `updated_at` Column](#schema-audit-trap---rooms-table-has-no-updatedat-column)
- [🛠️ `users` Table Has NO `discord_username` Column - Sync Discord Endpoint Was Always Broken](#users-table-has-no-discordusername-column---sync-discord-endpoint-was-always-broken)
- [🛠️ get_audit_logs - SELECT อ้างคอลัมน์ schema เก่า (user_name/detail) ที่ไม่มีอยู่จริง](#getauditlogs---select-อ้างคอลัมน์-schema-เก่า-usernamedetail-ที่ไม่มีอยู่จริง)
- [🛠️ get_daily_summary - query ไร้ `deleted_at IS NULL` → ข้อมูล soft-delete ยังโผล่](#getdailysummary---query-ไร้-deletedat-is-null-ข้อมูล-soft-delete-ยังโผล่)
- [🛠️ asyncpg JSONB Returns `str` or `list` Depending on Version](#asyncpg-jsonb-returns-str-or-list-depending-on-version)
- [🛠️ Classroom Task Mutations Missed Soft-Delete Guards — work on "deleted" tasks](#classroom-task-mutations-missed-soft-delete-guards-work-on-deleted-tasks)
- [🛠️ AuditLogger Fallback Can Mask the Real Exception (FK violation on phantom room_id)](#auditlogger-fallback-can-mask-the-real-exception-fk-violation-on-phantom-roomid)
- [🛠️ Read RPC → `require_member` Design: Where It Is NOT Safe to Add](#read-rpc-requiremember-design-where-it-is-not-safe-to-add)
- [🛠️ ลำดับ dependency ของ FastAPI สร้าง Enumeration Oracle ได้ — วาง auth ไว้ก่อนเสมอ](#ลำดับ-dependency-ของ-fastapi-สร้าง-enumeration-oracle-ได้-วาง-auth-ไว้ก่อนเสมอ)
- [🔍 เทสต์ที่เรียก service ตรง ๆ ไม่ผ่าน HTTP layer จะจับ auth ที่หายไปไม่ได้เลย](#เทสต์ที่เรียก-service-ตรง-ๆ-ไม่ผ่าน-http-layer-จะจับ-auth-ที่หายไปไม่ได้เลย)
- [🛠️ Flaky Summary Test — `datetime.now()` UTC vs `THAI_TZ` Midnight Rollover](#flaky-summary-test-datetimenow-utc-vs-thaitz-midnight-rollover)
- [🛠️ Finance transfer_money — โอนเงินข้ามห้องได้ (cross-room money leak) ตรวจไม่เจอปลายทาง](#finance-transfermoney-โอนเงินข้ามห้องได้-cross-room-money-leak-ตรวจไม่เจอปลายทาง)
- [🛠️ Finance confirm_payment — ไม่มี RBAC + รับ overpay ได้ (สองจุดที่ต้อง flag)](#finance-confirmpayment-ไม่มี-rbac-รับ-overpay-ได้-สองจุดที่ต้อง-flag)
- [🛠️ Finance service: asyncpg ปฏิเสธ `str` ใส่คอลัมน์ TIMESTAMP — ต้องใช้ datetime object](#finance-service-asyncpg-ปฏิเสธ-str-ใส่คอลัมน์-timestamp-ต้องใช้-datetime-object)
- [🛠️ TaskStatus.ALL — enum มีค่า "all" แต่ service ยัง `WHERE status=$2` → Web ดูงานเสร็จไม่ได้](#taskstatusall-enum-มีค่า-all-แต่-service-ยัง-where-status2-web-ดูงานเสร็จไม่ได้)
- [🛠️ Finance — `DECIMAL` column กลับมาเป็น `decimal.Decimal` แต่ Pydantic ส่ง `float` → เปรียบเทียบ `Decimal < float` พัง (เทส edge case จับได้ 5 จุด)](#finance-decimal-column-กลับมาเป็น-decimaldecimal-แต่-pydantic-ส่ง-float-เปรียบเทียบ-decimal-float-พัง-เทส-edge-case-จับได้-5-จุด)
- [🛠️ Finance — `add_student_to_collection` ไม่เช็ค `students.status='active'` → เพิ่ม pending/left student เข้าแคมเปญเก็บเงินได้](#finance-addstudenttocollection-ไม่เช็ค-studentsstatusactive-เพิ่ม-pendingleft-student-เข้าแคมเปญเก็บเงินได้)
- [🛠️ Finance — `delete_account` hard-delete โดยไม่เช็ค `finance_transactions` → ประวัติรายรับ/รายจ่ายที่ผูกบัญชีโดน `ON DELETE SET NULL` (ประวัติหาย)](#finance-deleteaccount-hard-delete-โดยไม่เช็ค-financetransactions-ประวัติรายรับรายจ่ายที่ผูกบัญชีโดน-on-delete-set-null-ประวัติหาย)
- [🛠️ Finance — `confirm_payment` รับเงินแคมเปญที่ `status='closed'` ได้ + `get_summary(month)` ที่ไม่มี `year` ทำ params เลื่อน (SQL 500)](#finance-confirmpayment-รับเงินแคมเปญที่-statusclosed-ได้-getsummarymonth-ที่ไม่มี-year-ทำ-params-เลื่อน-sql-500)
- [🛠️ Finance Excel Export — รวมขาโอนเงินก่อนเขียนไฟล์ + placeholder เริ่มที่ $2 + timestamp ต้องเป็น datetime](#finance-excel-export-รวมขาโอนเงินก่อนเขียนไฟล์-placeholder-เริ่มที่-2-timestamp-ต้องเป็น-datetime)
- [🛠️ Room create_room — seed หมวดหมู่/บัญชีค่าเริ่มต้นให้ห้องใหม่](#room-createroom-seed-หมวดหมู่บัญชีค่าเริ่มต้นให้ห้องใหม่)
- [🛠️ Finance Phase 4 — Time-Based Routing ระหว่าง Single-Entry กับ Double-Entry (Strangler Fig)](#finance-phase-4-time-based-routing-ระหว่าง-single-entry-กับ-double-entry-strangler-fig)
- [🛠️ Backend Full-Audit Pass (2026-08-05) — RBAC, IDOR, dead code, debt](#backend-full-audit-pass-2026-08-05-rbac-idor-dead-code-debt)
- [🛠️ Redis Pub/Sub — Backend กับ Bot ต้องชี้ Redis instance เดียวกัน (compose override แค่ฝั่งเดียว = ฟังไม่เห็น)](#redis-pubsub-backend-กับ-bot-ต้องชี้-redis-instance-เดียวกัน-compose-override-แค่ฝั่งเดียว-ฟังไม่เห็น)
- [🛠️ Web→Discord ประกาศ — action endpoint (service-layer) + RBAC `MANAGE_CLASSROOM_SETTINGS`](#webdiscord-ประกาศ-action-endpoint-service-layer-rbac-manageclassroomsettings)
- [🛠️ GET /{target_id} — แก้ด้วย `get_current_user_or_bot` (bot system identity ผ่าน, web ยังเข้ม)](#get-targetid-แก้ด้วย-getcurrentuserorbot-bot-system-identity-ผ่าน-web-ยังเข้ม)
- [🛠️ GET /{target_id} (get_room_data) — สลับคอลัมน์ WHERE ใน query ตรง ๆ แทน resolve แยก (กัน 404 งง ๆ)](#get-targetid-getroomdata-สลับคอลัมน์-where-ใน-query-ตรง-ๆ-แทน-resolve-แยก-กัน-404-งง-ๆ)
- [🛠️ GET /{target_id} (get_room_data) — 404 จริง ๆ มาจาก `get_current_user` ว่าบอท identity ไม่มีใน users ไม่ใช่ server_id query](#get-targetid-getroomdata-404-จริง-ๆ-มาจาก-getcurrentuser-ว่าบอท-identity-ไม่มีใน-users-ไม่ใช่-serverid-query)
- [🛠️ Discord Notifications — `mention` + `category` ใน payload (แยก @everyone vs แจ้งเฉยๆ)](#discord-notifications-mention-category-ใน-payload-แยก-everyone-vs-แจ้งเฉยๆ)
- [🛠️ Student Excel Export — openpyxl 2 แผ่น (สรุป + รายชื่อ) + วันเกิดแบบไทย พ.ศ.](#student-excel-export-openpyxl-2-แผ่น-สรุป-รายชื่อ-วันเกิดแบบไทย-พศ)
- [🛠️ rooms รองรับห้องแฮปปี้เบิร์ดเดย์ + ห้องแจ้งเตือนงานเล็กๆน้อยๆ (mini-channels)](#rooms-รองรับห้องแฮปปี้เบิร์ดเดย์-ห้องแจ้งเตือนงานเล็กๆน้อยๆ-mini-channels)
- [🛠️ Finance — รับเงินรวบยอด (Batch) — frontend ลูปยิงทีละบิล → backend batch endpoint + notification เดียว](#finance-รับเงินรวบยอด-batch-frontend-ลูปยิงทีละบิล-backend-batch-endpoint-notification-เดียว)
- [🛠️ Frontend Mobile-Responsive Overhaul — design tokens + บัคที่พบ (h-dvh, dropdown teleport, mobile-card pattern)](#frontend-mobile-responsive-overhaul-design-tokens-บัคที่พบ-h-dvh-dropdown-teleport-mobile-card-pattern)
- [🛠️ Activity & Role Management — ระบบกิจกรรม/ผู้เข้าร่วม (JSONB metadata + soft-delete + NEW_ACTIVITY)](#activity-role-management-ระบบกิจกรรมผู้เข้าร่วม-jsonb-metadata-soft-delete-newactivity)
- [🛠️ Dynamic Smart Forms — Field Selector (required_fields) + Type A/B + Batch Apply](#dynamic-smart-forms-field-selector-requiredfields-type-ab-batch-apply)
- [🛠️ Git Push/PR ติด DNS — วน retry จนกว่าจะได้ (เป็นปกติช่วงนี้)](#git-pushpr-ติด-dns-วน-retry-จนกว่าจะได้-เป็นปกติช่วงนี้)
- [🛠️ Activity Edit — Participant Reconcile (`_reconcile_participants`) + per-activity duty positions](#activity-edit-participant-reconcile-reconcileparticipants-per-activity-duty-positions)
- [🛠️ Activity UX Overhaul — custom_fields (หัวข้อ+ค่า) + dual-write + batch role_detail + export no-raw-keys](#activity-ux-overhaul-customfields-หัวข้อค่า-dual-write-batch-roledetail-export-no-raw-keys)
- [🛠️ Activity Detail — read-only roster (โหมดแสดงเฉย ๆ) + นำออกซ่อนในเมนูจุด 3 จุด](#activity-detail-read-only-roster-โหมดแสดงเฉย-ๆ-นำออกซ่อนในเมนูจุด-3-จุด)
- [🛠️ English-Primary Name Refactor — ชื่ออังกฤษเป็น "กุญแจตัวตน", ชื่อไทยใช้แสดงผล (แก้ อำ/อํา)](#english-primary-name-refactor-ชื่ออังกฤษเป็น-กุญแจตัวตน-ชื่อไทยใช้แสดงผล-แก้-อำอํา)
- [🛠️ Activity Part 1 — เช็คชื่อแยกแผ่น + Bulk Update ขยาย + เพิ่มนักเรียน + Dynamic Fields](#activity-part-1-เช็คชื่อแยกแผ่น-bulk-update-ขยาย-เพิ่มนักเรียน-dynamic-fields)
- [🛠️ Activity Excel Export ปรับปรุง — สถานะไทย + ชื่อไฟล์ + รูปแบบสวยงาม](#activity-excel-export-ปรับปรุง-สถานะไทย-ชื่อไฟล์-รูปแบบสวยงาม)
- [🛠️ Global Font: Noto Sans Thai — ฟอนต์หลักของแอป (กัน fallback เป็น serif)](#global-font-noto-sans-thai-ฟอนต์หลักของแอป-กัน-fallback-เป็น-serif)
- [🏠 Room-owned roster + hybrid profile — รายชื่อเป็นของห้อง, โปรไฟล์ = บัญชีกลาง + override ต่อห้อง](#room-owned-roster-hybrid-profile-รายชื่อเป็นของห้อง-โปรไฟล์-บัญชีกลาง-override-ต่อห้อง)
- [🛠️ สร้าง PR ตอน `gh` token หมดอายุ — ใช้ git credential store + GitHub REST API แทน](#สร้าง-pr-ตอน-gh-token-หมดอายุ-ใช้-git-credential-store-github-rest-api-แทน)
- [🛠️ Excel สรุปรายการนับโอนเงินเป็นรายจ่าย + สร้าง export สมุดรายวัน (General Journal)](#excel-สรุปรายการนับโอนเงินเป็นรายจ่าย-สร้าง-export-สมุดรายวัน-general-journal)
- [🛠️ เทส summary ที่ไม่ระบุเดือน "กลายเป็นเทสเก่า" เมื่อเวลาจริงเลย CUTOFF_DATE (2026-09-01) — ยกระดับเป็นบัญชีคู่ หรือยัดวันที่ยุคเก่าให้ชัด](#เทส-summary-ที่ไม่ระบุเดือน-กลายเป็นเทสเก่า-เมื่อเวลาจริงเลย-cutoffdate-2026-09-01-ยกระดับเป็นบัญชีคู่-หรือยัดวันที่ยุคเก่าให้ชัด)
- [🛠️ Reconciliation Script — กระทบยอด Legacy ↔ บัญชีคู่: ยึด `finance_accounts.balance` เป็นจริง แล้วปรับ journal (equity 3001 เป็นขาสะท้อน)](#reconciliation-script-กระทบยอด-legacy-บัญชีคู่-ยึด-financeaccountsbalance-เป็นจริง-แล้วปรับ-journal-equity-3001-เป็นขาสะท้อน)
- [🐛 SQL — กรอง `JE.status <> 'voided'` ต้องอยู่ใน WHERE ของ subquery ไม่อยู่ใน ON clause ของ LEFT JOIN](#sql-กรอง-jestatus-voided-ต้องอยู่ใน-where-ของ-subquery-ไม่อยู่ใน-on-clause-ของ-left-join)
- [🛠️ Excel Export ระดับ Enterprise (ERP) — ข้อมูล "ลูกหนี้/โปรเจค" เป็น Real-time, sheet Tab ≤ 31 ตัวอักษร, แยก data-fetch ออกจาก builder](#excel-export-ระดับ-enterprise-erp-ข้อมูล-ลูกหนี้โปรเจค-เป็น-real-time-sheet-tab-31-ตัวอักษร-แยก-data-fetch-ออกจาก-builder)
- [🎨 Frontend — เปลี่ยน Design System ทั้งระบบเป็น "Academic Ledger" (stone paper + น้ำเงินเดียว + เส้นบาง)](#frontend-เปลี่ยน-design-system-ทั้งระบบเป็น-academic-ledger-stone-paper-น้ำเงินเดียว-เส้นบาง)
- [📱 Frontend — บั๊คมือถือ 3 ตัวที่ "มองไม่เห็น" จนกว่าจะรู้กลไก: หัวข้อถูกบีบ, `sm:p-*` ทับระยะกันแท็บล่าง, และคอมเมนต์ในแท็ก](#frontend-บั๊คมือถือ-3-ตัวที่-มองไม่เห็น-จนกว่าจะรู้กลไก-หัวข้อถูกบีบ-smp--ทับระยะกันแท็บล่าง-และคอมเมนต์ในแท็ก)
- [🧩 Frontend — แผนที่ lookup ใน Vue template (`Record<string, T>`) พัง type-check เพราะ `noUncheckedIndexedAccess`](#frontend-แผนที่-lookup-ใน-vue-template-record-พัง-type-check-เพราะ-nouncheckedindexedaccess)
- [📱 Frontend — `truncate` บน "ข้อมูลที่อ่านอย่างเดียว" = ซ่อนข้อมูลถาวรบนมือถือ](#frontend-truncate-บน-ข้อมูลที่อ่านอย่างเดียว-ซ่อนข้อมูลถาวรบนมือถือ)
- [🤖 Process — แปล enum เดียวกันด้วยเอเจนต์ขนานกัน = ข้อความไม่ตรงกันข้ามหน้า](#process-แปล-enum-เดียวกันด้วยเอเจนต์ขนานกัน-ข้อความไม่ตรงกันข้ามหน้า)
- [📄 Frontend — เปลี่ยน "จำนวนแถวต่อหน้า" ต้องรีเซ็ต/หนีบ page ด้วย ไม่งั้นได้ "ไม่พบรายการ" ปลอม](#frontend-เปลี่ยน-จำนวนแถวต่อหน้า-ต้องรีเซ็ตหนีบ-page-ด้วย-ไม่งั้นได้-ไม่พบรายการ-ปลอม)
- [🐛 Timezone — `datetime` แบบ naive เทียบกับคอลัมน์ `timestamptz` = asyncpg ตีความเป็น "เวลาท้องถิ่นของเครื่อง" ไม่ใช่ UTC (งบการเงินกินข้อมูลข้ามวัน)](#timezone-datetime-แบบ-naive-เทียบกับคอลัมน์-timestamptz-asyncpg-ตีความเป็น-เวลาท้องถิ่นของเครื่อง-ไม่ใช่-utc-งบการเงินกินข้อมูลข้ามวัน)
- [🐛 Finance — `_compose_balance_sheet` ฮาร์ดโค้ด `liability_total = 0.0` → `is_balanced` เป็นเท็จหลอก ๆ บนเอกสารที่พิมพ์ออกมา](#finance-composebalancesheet-ฮาร์ดโค้ด-liabilitytotal-00-isbalanced-เป็นเท็จหลอก-ๆ-บนเอกสารที่พิมพ์ออกมา)
- [🐛 Routers — `from models.finance_schemas import *` ทำให้การเพิ่ม `__all__` ในไฟล์ schema พังทั้ง router](#routers-from-modelsfinanceschemas-import-ทำให้การเพิ่ม-all-ในไฟล์-schema-พังทั้ง-router)
- [🧪 Tests — เทสต์ export ที่ assert ด้วย **index ของคอลัมน์/แถว** เน่าเงียบ ๆ เมื่อ layout ขยับ (แต่ assert ด้วย **ป้ายชื่อ** ก็ยังเน่าได้ถ้าป้ายถูกเติม suffix)](#tests-เทสต์-export-ที่-assert-ด้วย-index-ของคอลัมน์แถว-เน่าเงียบ-ๆ-เมื่อ-layout-ขยับ-แต่-assert-ด้วย-ป้ายชื่อ-ก็ยังเน่าได้ถ้าป้ายถูกเติม-suffix)
- [🧪 Tests — `clean_database` เป็น autouse + `TRUNCATE ... CASCADE` ⇒ fixture ที่สร้าง room/user ต้อง **function-scoped** และห้าม hardcode id](#tests-cleandatabase-เป็น-autouse-truncate-cascade-fixture-ที่สร้าง-roomuser-ต้อง-function-scoped-และห้าม-hardcode-id)
- [🕐 Dates — แก้ขอบเขตเวลาแบบ **ไม่ครบทุกจุดในไฟล์เดียวกัน** ทำให้ไฟล์ที่เคย "ผิดเหมือนกันทั้งไฟล์" กลายเป็น "ขัดแย้งกันเองในไฟล์เดียว"](#dates-แก้ขอบเขตเวลาแบบ-ไม่ครบทุกจุดในไฟล์เดียวกัน-ทำให้ไฟล์ที่เคย-ผิดเหมือนกันทั้งไฟล์-กลายเป็น-ขัดแย้งกันเองในไฟล์เดียว)
- [🧭 Timezone — **`TIMESTAMP DEFAULT CURRENT_TIMESTAMP` ไม่ได้แปลว่า "เวลาไทย"** และการแก้ TZ บางส่วนทำให้ **คนละ endpoint ใช้ปฏิทินคนละใบ**](#timezone-timestamp-default-currenttimestamp-ไม่ได้แปลว่า-เวลาไทย-และการแก้-tz-บางส่วนทำให้-คนละ-endpoint-ใช้ปฏิทินคนละใบ)
- [🧾 Tests — ก่อนเชื่อว่า "เทสต์ที่ล้มเป็นของเดิม" ต้อง **A/B ด้วย subset** และ **อย่าเชื่อจำนวนที่บันทึกไว้ก่อนหน้า**](#tests-ก่อนเชื่อว่า-เทสต์ที่ล้มเป็นของเดิม-ต้อง-ab-ด้วย-subset-และ-อย่าเชื่อจำนวนที่บันทึกไว้ก่อนหน้า)
- [🕐 Timezone — หลังตัดสินใจยึด "เวลาไทย" ต้องแก้ **สองทิศทาง**: ขาเข้า (SQL) และขาออก (API) — ขาออกนี่คือตัวที่ผู้ใช้ **เห็น** ผิด](#timezone-หลังตัดสินใจยึด-เวลาไทย-ต้องแก้-สองทิศทาง-ขาเข้า-sql-และขาออก-api-ขาออกนี่คือตัวที่ผู้ใช้-เห็น-ผิด)
- [📊 Finance — เทียบ `date` กับคอลัมน์ `timestamptz` = Postgres แปลงเป็น **เที่ยงคืน UTC (07:00 ไทย)** ⇒ ยอด "เดือนนี้" ของ dashboard ไม่ตรงกับงบกำไรขาดทุน](#finance-เทียบ-date-กับคอลัมน์-timestamptz-postgres-แปลงเป็น-เที่ยงคืน-utc-0700-ไทย-ยอด-เดือนนี้-ของ-dashboard-ไม่ตรงกับงบกำไรขาดทุน)
- [🧪 Tests — เทสต์ Excel export ที่ผูกกับ "ชื่อ/ลำดับแผ่น + index ของแถวรวม" เน่าพร้อมกัน **6 ตัวจาก commit เดียว** และวิธีซ่อมให้ไม่เน่าซ้ำ](#tests-เทสต์-excel-export-ที่ผูกกับ-ชื่อลำดับแผ่น-index-ของแถวรวม-เน่าพร้อมกัน-6-ตัวจาก-commit-เดียว-และวิธีซ่อมให้ไม่เน่าซ้ำ)
- [⚠️ Finance — **KNOWN GAP**: แถว legacy-only ที่ "วันที่ไทย" ข้ามเส้นตัด มองไม่เห็นจากทั้งสองผู้อ่าน (ช่วงเปลี่ยนผ่าน ~7 ชั่วโมง)](#finance-known-gap-แถว-legacy-only-ที่-วันที่ไทย-ข้ามเส้นตัด-มองไม่เห็นจากทั้งสองผู้อ่าน-ช่วงเปลี่ยนผ่าน-7-ชั่วโมง)
- [📅 Frontend — ค่าเริ่มต้นของตัวกรองเดือนจาก `new Date().getMonth()` = **ปฏิทินของอุปกรณ์ผู้ใช้** ไม่ใช่ของไทย (เปิดหน้ามาผิดเดือนทั้งหน้า)](#frontend-ค่าเริ่มต้นของตัวกรองเดือนจาก-new-dategetmonth-ปฏิทินของอุปกรณ์ผู้ใช้-ไม่ใช่ของไทย-เปิดหน้ามาผิดเดือนทั้งหน้า)
- [🩹 Finance — แถว Legacy ที่ "วันที่ไทย" ข้ามเส้นตัดแล้วแต่ไม่มี journal = **แถวที่ไม่มีผู้อ่านฝั่งใดรับ** (หายจากประวัติทั้งที่ข้อมูลอยู่ครบ)](#finance-แถว-legacy-ที่-วันที่ไทย-ข้ามเส้นตัดแล้วแต่ไม่มี-journal-แถวที่ไม่มีผู้อ่านฝั่งใดรับ-หายจากประวัติทั้งที่ข้อมูลอยู่ครบ)
- [🤖 Discord bot — `get_target` มี default `target_type="room"` ⇒ บอทที่ลืมส่ง `target_type=server` ได้ **404 "ไม่พบห้อง"** ทั้งที่ห้องมีอยู่](#discord-bot-gettarget-มี-default-targettyperoom-บอทที่ลืมส่ง-targettypeserver-ได้-404-ไม่พบห้อง-ทั้งที่ห้องมีอยู่)
- [🧪 Tests — ลืม prefix `/api/classroom` ⇒ **ทุกเทสต์ได้ 404 `{"detail":"Not Found"}` ของ FastAPI เอง** และตัวที่ "ผ่าน" คือตัวที่ผ่านด้วยเหตุผลผิด](#tests-ลืม-prefix-apiclassroom-ทุกเทสต์ได้-404-detailnot-found-ของ-fastapi-เอง-และตัวที่-ผ่าน-คือตัวที่ผ่านด้วยเหตุผลผิด)
- [🐛 Routers — `rooms.id` เป็น SERIAL (int4) ⇒ เอา guild_id ของ Discord (~19 หลัก) ไปหา `WHERE id = $1` ได้ **HTTP 500 `OverflowError`** ไม่ใช่ 404](#routers-roomsid-เป็น-serial-int4-เอา-guildid-ของ-discord-19-หลัก-ไปหา-where-id-1-ได้-http-500-overflowerror-ไม่ใช่-404)
- [💰 Finance — `finance_transactions` **ไม่ใช่ตาราง legacy** แต่เป็น dual-write mirror ที่ครบทั้งสองยุค ⇒ งบประมาณอ่านตารางนี้ตารางเดียว ห้าม clamp ที่ CUTOFF และห้ามอ่าน journal](#finance-financetransactions-ไม่ใช่ตาราง-legacy-แต่เป็น-dual-write-mirror-ที่ครบทั้งสองยุค-งบประมาณอ่านตารางนี้ตารางเดียว-ห้าม-clamp-ที่-cutoff-และห้ามอ่าน-journal)
- [🕐 SQL — งบประมาณต้องเทียบ "วันไทย" กับ **สองชนิดคอลัมน์ที่เก็บโซนต่างกัน** ในคำสั่งเดียว ⇒ `LEFT JOIN LATERAL` เดียวมีสองนิพจน์เวลา](#sql-งบประมาณต้องเทียบ-วันไทย-กับ-สองชนิดคอลัมน์ที่เก็บโซนต่างกัน-ในคำสั่งเดียว-left-join-lateral-เดียวมีสองนิพจน์เวลา)
- [🐛 Finance — guard `delete_category` ที่กรอง `deleted_at IS NULL` **ไม่ตรงกับ FK `ON DELETE RESTRICT`** ⇒ ลบงบก่อนแล้วลบหมวด = HTTP 500 ดิบ](#finance-guard-deletecategory-ที่กรอง-deletedat-is-null-ไม่ตรงกับ-fk-on-delete-restrict-ลบงบก่อนแล้วลบหมวด-http-500-ดิบ)
- [🧪 Tests — เทสต์ที่พิสูจน์ว่า SQL clause "มีผลจริง" ต้องหาทรงข้อมูลที่ **clause เดียวเปลี่ยนคำตอบได้** ไม่งั้นเทสต์ผ่านทั้งที่ถอด clause ออก](#tests-เทสต์ที่พิสูจน์ว่า-sql-clause-มีผลจริง-ต้องหาทรงข้อมูลที่-clause-เดียวเปลี่ยนคำตอบได้-ไม่งั้นเทสต์ผ่านทั้งที่ถอด-clause-ออก)
- [🎨 Frontend — `npm run format` **ไม่ปลอดภัยกับ repo นี้**: โค้ดทั้ง repo ไม่เคยถูกจัดฟอร์มด้วย Prettier ภายใต้ config ใดเลย (ไม่ใช่แค่เรื่อง `semi`) ⇒ rewrite 67 ไฟล์เสมอ](#frontend-npm-run-format-ไม่ปลอดภัยกับ-repo-นี้-โค้ดทั้ง-repo-ไม่เคยถูกจัดฟอร์มด้วย-prettier-ภายใต้-config-ใดเลย-ไม่ใช่แค่เรื่อง-semi-rewrite-67-ไฟล์เสมอ)
- [🔢 Finance — เลขรันเอกสารต้องมาจาก `ON CONFLICT DO UPDATE ... RETURNING` ไม่ใช่ `MAX(seq)+1` และต้อง **เก็บ** ไม่ใช่ **คำนวณ**](#finance-เลขรันเอกสารต้องมาจาก-on-conflict-do-update-returning-ไม่ใช่-maxseq1-และต้อง-เก็บ-ไม่ใช่-คำนวณ)
- [🧾 Finance — ใบเสร็จ **idempotent** แต่ใบแจ้งหนี้ **point-in-time** — ความไม่สมมาตรนี้ถูกเข้ารหัสไว้ในรูปทรงของ partial unique index](#finance-ใบเสร็จ-idempotent-แต่ใบแจ้งหนี้-point-in-time-ความไม่สมมาตรนี้ถูกเข้ารหัสไว้ในรูปทรงของ-partial-unique-index)
- [🗓️ Finance — ปี พ.ศ. ของเลขเอกสารต้องมาจาก **เหตุการณ์รับเงิน** ไม่ใช่ `student_payments.paid_at` (และต้องคิดเป็นเวลาไทย ไม่ใช่ UTC)](#finance-ปี-พศ-ของเลขเอกสารต้องมาจาก-เหตุการณ์รับเงิน-ไม่ใช่-studentpaymentspaidat-และต้องคิดเป็นเวลาไทย-ไม่ใช่-utc)
- [🖨️ PDF — ฟอนต์ไทยต้อง **ส่งไปกับ request** และต้องเป็นฟอนต์ **static** (variable font → Chromium ถอยไปวาด glyph เป็น Type 3)](#pdf-ฟอนต์ไทยต้อง-ส่งไปกับ-request-และต้องเป็นฟอนต์-static-variable-font-chromium-ถอยไปวาด-glyph-เป็น-type-3)
- [🧪 PDF — `grep /FontFile2` ในไฟล์ PDF ดิบ ๆ ได้ **false negative** เพราะ PDF 1.5+ บีบอัด dictionary ไว้ใน object stream (และ Skia เขียน ToUnicode เป็น `bfrange`)](#pdf-grep-fontfile2-ในไฟล์-pdf-ดิบ-ๆ-ได้-false-negative-เพราะ-pdf-15-บีบอัด-dictionary-ไว้ใน-object-stream-และ-skia-เขียน-tounicode-เป็น-bfrange)
- [🧾 ใบเสร็จผูกกับ **งวดรับเงิน** ไม่ใช่ **บิล** — "ออกใบเสร็จทั้งหมด" จึงข้ามใบของงวดก่อนหน้าไป](#ใบเสร็จผูกกับ-งวดรับเงิน-ไม่ใช่-บิล-ออกใบเสร็จทั้งหมด-จึงข้ามใบของงวดก่อนหน้าไป)
- [🔒 ล็อกสองทรัพยากรคนละระดับ = deadlock ที่กลายเป็น **500** เพราะ asyncpg โยน exception ที่ router ไม่รู้จัก](#ล็อกสองทรัพยากรคนละระดับ-deadlock-ที่กลายเป็น-500-เพราะ-asyncpg-โยน-exception-ที่-router-ไม่รู้จัก)
- [🚧 `f"{seq:04d}"` **ไม่ error** เมื่อเกิน 9999 — มันกว้างขึ้นเอง แต่ path param ที่ผูกกับ pattern 4 หลักจะปฏิเสธตลอดกาล](#fseq04d-ไม่-error-เมื่อเกิน-9999-มันกว้างขึ้นเอง-แต่-path-param-ที่ผูกกับ-pattern-4-หลักจะปฏิเสธตลอดกาล)
- [📄 เอกสาร "point-in-time" ต้องใช้วันที่ **ออกเอกสาร** ไม่ใช่เวลาของเหตุการณ์ล่าสุด (`paid_at` ถูกทับทุกงวด)](#เอกสาร-point-in-time-ต้องใช้วันที่-ออกเอกสาร-ไม่ใช่เวลาของเหตุการณ์ล่าสุด-paidat-ถูกทับทุกงวด)
- [🔐 เส้นทางที่เปิดด้วย `require_member` = **สมาชิกทุกคนอ่านได้** ⇒ ข้อความ error ห้ามมี URL/hostname ภายใน](#เส้นทางที่เปิดด้วย-requiremember-สมาชิกทุกคนอ่านได้-ข้อความ-error-ห้ามมี-urlhostname-ภายใน)
- [🏁 การ fetch ที่ผูกกับตัวกรองต้องมี "ตัวนับรุ่น" — ลำดับที่คำตอบกลับมาไม่รับประกัน](#การ-fetch-ที่ผูกกับตัวกรองต้องมี-ตัวนับรุ่น-ลำดับที่คำตอบกลับมาไม่รับประกัน)
- [⏱️ `URL.revokeObjectURL` ต้อง **เลื่อนออกไปหนึ่งคาบ** — revoke ต่อจาก `click()` ทำให้ไฟล์ถูกยกเลิกเงียบ ๆ](#urlrevokeobjecturl-ต้อง-เลื่อนออกไปหนึ่งคาบ-revoke-ต่อจาก-click-ทำให้ไฟล์ถูกยกเลิกเงียบ-ๆ)
- [🧬 เทสต์ regression ที่ "ผ่านทันที" ไม่ใช่หลักฐาน — ต้อง **mutation test** ก่อนเชื่อ](#เทสต์-regression-ที่-ผ่านทันที-ไม่ใช่หลักฐาน-ต้อง-mutation-test-ก่อนเชื่อ)
- [🧬 mutation test ที่ "NOT-CAUGHT" **ไม่ได้แปลว่าเทสต์ไม่มีฟันเสมอไป** — ต้องแยก equivalent mutant ออกจากช่องโหว่จริงก่อนแก้](#mutation-test-ที่-not-caught-ไม่ได้แปลว่าเทสต์ไม่มีฟันเสมอไป-ต้องแยก-equivalent-mutant-ออกจากช่องโหว่จริงก่อนแก้)
- [🛡️ Ops tool ที่บอกว่า "dry-run ไม่เขียนอะไรเลย" ต้องพิสูจน์ด้วย **ฐานข้อมูล** ไม่ใช่ด้วย **คำที่มันพิมพ์ออกมา**](#ops-tool-ที่บอกว่า-dry-run-ไม่เขียนอะไรเลย-ต้องพิสูจน์ด้วย-ฐานข้อมูล-ไม่ใช่ด้วย-คำที่มันพิมพ์ออกมา)
- [🔬 ตอนพิสูจน์ว่าเกราะ read-only ทำงาน — "ได้ exception" ≠ "เกราะทำงาน" ต้อง assert **ชนิด** ของ exception และคำสั่งเขียนต้องเป็น SQL ที่ valid ก่อน](#ตอนพิสูจน์ว่าเกราะ-read-only-ทำงาน-ได้-exception-เกราะทำงาน-ต้อง-assert-ชนิด-ของ-exception-และคำสั่งเขียนต้องเป็น-sql-ที่-valid-ก่อน)
- [🧪 เทสต์ที่ fixture เตรียมทางให้ครบ = เทสต์ที่ไม่เคยเดินบนเส้นทางที่มันอ้างว่าคุม](#เทสต์ที่-fixture-เตรียมทางให้ครบ-เทสต์ที่ไม่เคยเดินบนเส้นทางที่มันอ้างว่าคุม)
- [🔁 "แก้เสร็จแล้ว" ≠ "แก้ครบ" — จุดที่รายงานมายกมา 1 จุด มักมีพี่น้องอีก N จุดที่ไม่มีใครพูดถึง](#แก้เสร็จแล้ว-แก้ครบ-จุดที่รายงานมายกมา-1-จุด-มักมีพี่น้องอีก-n-จุดที่ไม่มีใครพูดถึง)
- [💰 `DECIMAL` เปล่า ๆ = **สเกลไม่จำกัด** ⇒ ยอดต่ำกว่าสตางค์ผ่าน guard มาได้ แล้วไปชน CHECK constraint = 500](#decimal-เปล่า-ๆ-สเกลไม่จำกัด-ยอดต่ำกว่าสตางค์ผ่าน-guard-มาได้-แล้วไปชน-check-constraint-500)
- [🔒 advisory lock ที่ครอบแค่ "เส้นทางที่กำลังดูอยู่" ไม่ได้ปิดคลาส deadlock — และ `ORDER BY` + locking clause เชื่อลำดับไม่ได้](#advisory-lock-ที่ครอบแค่-เส้นทางที่กำลังดูอยู่-ไม่ได้ปิดคลาส-deadlock-และ-order-by-locking-clause-เชื่อลำดับไม่ได้)
- [🏁 หน้าเดียวอาจต้องมี **หลาย guard** และ guard ต้องครอบ `catch`/`finally` ด้วย ไม่ใช่แค่ทางสำเร็จ](#หน้าเดียวอาจต้องมี-หลาย-guard-และ-guard-ต้องครอบ-catchfinally-ด้วย-ไม่ใช่แค่ทางสำเร็จ)
- [⏱️ (แก้คำอธิบายเดิม) `setTimeout(..., 0)` **ไม่ได้** การันตีว่าเบราว์เซอร์อ่าน URL ไปแล้ว — และ 0 ms สั้นเกินไปสำหรับไฟล์ใหญ่](#แก้คำอธิบายเดิม-settimeout-0-ไม่ได้-การันตีว่าเบราว์เซอร์อ่าน-url-ไปแล้ว-และ-0-ms-สั้นเกินไปสำหรับไฟล์ใหญ่)
- [🗂️ DDL — `IF NOT EXISTS` **ไม่ได้** แปลว่า "ทำให้ตรงกับที่เขียนไว้" — มันแปลว่า "ถ้ามีแล้วก็ผ่านไป"](#ddl-if-not-exists-ไม่ได้-แปลว่า-ทำให้ตรงกับที่เขียนไว้-มันแปลว่า-ถ้ามีแล้วก็ผ่านไป)
- [💥 `except asyncpg.UniqueViolationError` ใน explicit transaction = **ต้องมี SAVEPOINT** ไม่งั้นคำสั่งถัดไปพังเป็น 500](#except-asyncpguniqueviolationerror-ใน-explicit-transaction-ต้องมี-savepoint-ไม่งั้นคำสั่งถัดไปพังเป็น-500)
- [📤 `response_model` ตัดฟิลด์ที่ service คืนมาให้ **เงียบ ๆ** — ฟิลด์ใหม่ต้องประกาศที่โมเดล ไม่ใช่แค่ใน dict](#responsemodel-ตัดฟิลด์ที่-service-คืนมาให้-เงียบ-ๆ-ฟิลด์ใหม่ต้องประกาศที่โมเดล-ไม่ใช่แค่ใน-dict)
- [🔒 สถานะที่ "ตันสองทาง" ต้องทำให้ **เกิดไม่ได้ที่ DB** (CHECK) ไม่ใช่พึ่งวินัยของคนเขียนโค้ด](#สถานะที่-ตันสองทาง-ต้องทำให้-เกิดไม่ได้ที่-db-check-ไม่ใช่พึ่งวินัยของคนเขียนโค้ด)
- [🗓️ "วันที่ของเอกสาร" ต้องเป็น **ค่าเดียวกันกับที่มาของปีบนเลขเอกสาร** — ไม่ใช่สองนาฬิกาที่บังเอิญตรงกัน](#วันที่ของเอกสาร-ต้องเป็น-ค่าเดียวกันกับที่มาของปีบนเลขเอกสาร-ไม่ใช่สองนาฬิกาที่บังเอิญตรงกัน)
- [🧪 เทสต์ที่ seed สองค่า "เกือบเท่ากัน" **แยกไม่ออก** ว่าโค้ดอ่านคอลัมน์ไหน — ต้องบังคับให้ต่างกันก่อน](#เทสต์ที่-seed-สองค่า-เกือบเท่ากัน-แยกไม่ออก-ว่าโค้ดอ่านคอลัมน์ไหน-ต้องบังคับให้ต่างกันก่อน)
- [🔄 `init_db(pool)` รันใน lifespan ของ **ทุก replica** โดยไม่มี advisory lock ⇒ การ `DROP CONSTRAINT` + `ADD CONSTRAINT` มีช่วงแข่ง](#initdbpool-รันใน-lifespan-ของ-ทุก-replica-โดยไม่มี-advisory-lock-การ-drop-constraint-add-constraint-มีช่วงแข่ง)
- [💰 ยอดบนเอกสารที่อ้าง "ยอดค้าง" ต้องมาจาก **predicate ชุดเดียวกับหน้าจอที่โชว์ยอดนั้น**](#ยอดบนเอกสารที่อ้าง-ยอดค้าง-ต้องมาจาก-predicate-ชุดเดียวกับหน้าจอที่โชว์ยอดนั้น)
- [📋 เอกสารที่แจกแจงรายการต้อง **snapshot** บรรทัดไว้ — ห้าม recompute ตอนพิมพ์](#เอกสารที่แจกแจงรายการต้อง-snapshot-บรรทัดไว้-ห้าม-recompute-ตอนพิมพ์)
- [🖨️ PDF หลายใบในไฟล์เดียว: `padding` ต้องอยู่ที่ element **ต่อใบ** ไม่ใช่ `body` — วัดได้ 14.0mm](#pdf-หลายใบในไฟล์เดียว-padding-ต้องอยู่ที่-element-ต่อใบ-ไม่ใช่-body-วัดได้-140mm)
- [🔢 เทสต์ที่นับจำนวนครั้งของสตริงใน output — **คอมเมนต์ในเทมเพลตก็ถูกนับด้วย**](#เทสต์ที่นับจำนวนครั้งของสตริงใน-output-คอมเมนต์ในเทมเพลตก็ถูกนับด้วย)
- [💰 เงินรับล่วงหน้า = **หนี้สิน** ไม่ใช่รายได้ — และระบบนี้เพิ่งมี liability ledger ตัวแรก](#เงินรับล่วงหน้า-หนี้สิน-ไม่ใช่รายได้-และระบบนี้เพิ่งมี-liability-ledger-ตัวแรก)
- [🔇 งบประมาณ (หลัง CUTOFF) อ่าน journal ตาม `reference_type` ⇒ เพิ่ม `reference_type` ใหม่ต้องแก้ `budgets.py` ด้วย ไม่งั้น **ยอดหายเงียบ**](#งบประมาณ-หลัง-cutoff-อ่าน-journal-ตาม-referencetype-เพิ่ม-referencetype-ใหม่ต้องแก้-budgetspy-ด้วย-ไม่งั้น-ยอดหายเงียบ)
- [🕳️ เอกสารที่ `student_payment_id IS NULL` **ไม่ถูกกันซ้ำ** โดย `idx_finance_receipts_tx_active`](#เอกสารที่-studentpaymentid-is-null-ไม่ถูกกันซ้ำ-โดย-idxfinancereceiptstxactive)
- [🧩 Pydantic `response_model` บังคับฟิลด์ที่ **ตัวสร้าง dict ไม่ได้ใส่** ⇒ 500 ทุกครั้ง (และตัวเลขใน error ชี้ผิดที่)](#pydantic-responsemodel-บังคับฟิลด์ที่-ตัวสร้าง-dict-ไม่ได้ใส่-500-ทุกครั้ง-และตัวเลขใน-error-ชี้ผิดที่)
- [🗑️ อ่าน "ยอดคงเหลือแบบ snapshot" **หลัง** soft delete แถวที่เป็น snapshot ⇒ คืนเงินสองรอบ](#อ่าน-ยอดคงเหลือแบบ-snapshot-หลัง-soft-delete-แถวที่เป็น-snapshot-คืนเงินสองรอบ)
- [🖨️ Jinja: `{% if d.x is not none %}` บนคีย์ที่ **หายไป** = `True` ⇒ `format(Undefined)` ระเบิด (ใบรับเงินล่วงหน้าดาวน์โหลดไม่ได้ 500)](#jinja-if-dx-is-not-none-บนคีย์ที่-หายไป-true-formatundefined-ระเบิด-ใบรับเงินล่วงหน้าดาวน์โหลดไม่ได้-500)
- [🧾 เอกสารที่ "ไม่มีบิล" ต้องมีถ้อยคำของตัวเอง — `is_receipt`/`doc_type` ที่ไม่ครบจะพิมพ์ด้วยคำของใบแจ้งหนี้ทั้งใบ](#เอกสารที่-ไม่มีบิล-ต้องมีถ้อยคำของตัวเอง-isreceiptdoctype-ที่ไม่ครบจะพิมพ์ด้วยคำของใบแจ้งหนี้ทั้งใบ)
- [🔗 อาร์เรย์ใน query string: axios ส่ง `student_ids\[\]=1` แต่ FastAPI ต้องการ `student_ids=1` ⇒ **422 ที่มองไม่เห็นจากฝั่ง backend เลย**](#อาร์เรย์ใน-query-string-axios-ส่ง-studentids1-แต่-fastapi-ต้องการ-studentids1-422-ที่มองไม่เห็นจากฝั่ง-backend-เลย)
- [✂️ `truncate` บนบรรทัดที่มี **ตัวเลขเงิน** = ตัวเลขโกหก (฿1,500.00 อ่านเป็น ฿1,50…)](#truncate-บนบรรทัดที่มี-ตัวเลขเงิน-ตัวเลขโกหก-150000-อ่านเป็น-150)
- [🔀 `origin/main` ที่ยังไม่ `git fetch` ⇒ สรุปผิดว่า PR จะมีกี่เรื่อง (และเนื้อหาอะไร)](#originmain-ที่ยังไม่-git-fetch-สรุปผิดว่า-pr-จะมีกี่เรื่อง-และเนื้อหาอะไร)
- [🚫 `gh pr edit` ล้มด้วย GraphQL "Projects (classic) is being deprecated" — และการกลบ stderr ทำให้ดูเหมือนสำเร็จ](#gh-pr-edit-ล้มด้วย-graphql-projects-classic-is-being-deprecated-และการกลบ-stderr-ทำให้ดูเหมือนสำเร็จ)
- [🧩 asyncpg คืนคอลัมน์ `jsonb` เป็น **สตริง** — `if not isinstance(x, dict): x = {}` คือการทิ้งข้อมูลจริงอย่างเงียบ ๆ](#asyncpg-คืนคอลัมน์-jsonb-เป็น-สตริง-if-not-isinstancex-dict-x-คือการทิ้งข้อมูลจริงอย่างเงียบ-ๆ)
- [🎲 `hash()` ของสตริงใน Python ถูกใส่ salt **ต่อโปรเซส** — ห้ามใช้สร้างค่าที่ client อ้างอิง](#hash-ของสตริงใน-python-ถูกใส่-salt-ต่อโปรเซส-ห้ามใช้สร้างค่าที่-client-อ้างอิง)
- [🧪 harness ของ mutation test ที่ "พังตอนสตาร์ท" ถูกรายงานเป็น "เทสต์จับได้" — vitest 4 ไม่มี `--reporter=basic`](#harness-ของ-mutation-test-ที่-พังตอนสตาร์ท-ถูกรายงานเป็น-เทสต์จับได้-vitest-4-ไม่มี---reporterbasic)
- [🧬 รายการ mutation ที่ "เราเลือกเอง" ไม่ได้วัดความครอบคลุม — "14/14 · รอด 0" คือความมั่นใจปลอม](#รายการ-mutation-ที่-เราเลือกเอง-ไม่ได้วัดความครอบคลุม-1414-รอด-0-คือความมั่นใจปลอม)
- [🖱️ `.click()` บนปุ่มที่ `disabled` ไม่ยิง event เลย (ทั้งเบราว์เซอร์และ jsdom) ⇒ เทสต์เขียวเพราะไม่ได้ทดสอบอะไร](#click-บนปุ่มที่-disabled-ไม่ยิง-event-เลย-ทั้งเบราว์เซอร์และ-jsdom-เทสต์เขียวเพราะไม่ได้ทดสอบอะไร)
- [🧭 Safari (macOS) ไม่ย้ายโฟกัสมาที่ `<button>` เมื่อคลิกด้วยเมาส์ — อย่าผูก `Escape` กับ "โฟกัสอยู่ที่ปุ่ม"](#safari-macos-ไม่ย้ายโฟกัสมาที่-เมื่อคลิกด้วยเมาส์-อย่าผูก-escape-กับ-โฟกัสอยู่ที่ปุ่ม)
- [✂️ เมนู `position: absolute` ใช้ไม่ได้กับตารางที่ `overflow-hidden` + `overflow-x-auto` — ต้อง Teleport ไป `body` + `fixed`](#เมนู-position-absolute-ใช้ไม่ได้กับตารางที่-overflow-hidden-overflow-x-auto-ต้อง-teleport-ไป-body-fixed)
- [🎨 Tailwind arbitrary value ที่มี `calc()` ต้องใส่ `_` แทนเว้นวรรค ไม่งั้นถูกทิ้งเงียบ ๆ](#tailwind-arbitrary-value-ที่มี-calc-ต้องใส่-แทนเว้นวรรค-ไม่งั้นถูกทิ้งเงียบ-ๆ)
- [🗡️ ฆ่า mutation harness กลางคัน = ไฟล์ที่กำลัง mutate ค้างอยู่ในสภาพพัง และ **กู้ไม่ได้ถ้ายังไม่ commit**](#ฆ่า-mutation-harness-กลางคัน-ไฟล์ที่กำลัง-mutate-ค้างอยู่ในสภาพพัง-และ-กู้ไม่ได้ถ้ายังไม่-commit)
- [🧱 คอลัมน์ที่เพิ่มทีหลังต้อง ALTER และ **index ของมันต้องอยู่ในบล็อก ALTER ด้วย** — `CREATE TABLE IF NOT EXISTS` เป็น no-op บน DB ที่ deploy แล้ว](#คอลัมน์ที่เพิ่มทีหลังต้อง-alter-และ-index-ของมันต้องอยู่ในบล็อก-alter-ด้วย-create-table-if-not-exists-เป็น-no-op-บน-db-ที่-deploy-แล้ว)
- [🔢 `COUNT(*) OVER (PARTITION BY …)` โกหกเมื่อมี `WHERE` กรองสมาชิกออก — "ขนาดชุด" ต้องมาจากคำขอที่สอง](#count-over-partition-by-โกหกเมื่อมี-where-กรองสมาชิกออก-ขนาดชุด-ต้องมาจากคำขอที่สอง)
- [🔗 FK คู่ `(child_id, room_id)` + MATCH SIMPLE = กันเอกสารข้ามห้องที่ระดับ DB และ **ห้าม `ON DELETE SET NULL` เด็ดขาด**](#fk-คู่-childid-roomid-match-simple-กันเอกสารข้ามห้องที่ระดับ-db-และ-ห้าม-on-delete-set-null-เด็ดขาด)
- [🧪 `noUncheckedIndexedAccess` ทำให้ **ไฟล์เทสต์** type-check ไม่ผ่านที่ `arr\[0\]` — ใช้ helper ที่ throw แทน `!`](#nouncheckedindexedaccess-ทำให้-ไฟล์เทสต์-type-check-ไม่ผ่านที่-arr0-ใช้-helper-ที่-throw-แทน)
- [🗡️ (เสริม) mutation harness ภาษา Python ก็ต้องสำรอง **ไฟล์ที่ยังไม่ commit** ออกนอก repo — และงาน F5 mutate ไฟล์ใหม่ทั้งไฟล์](#เสริม-mutation-harness-ภาษา-python-ก็ต้องสำรอง-ไฟล์ที่ยังไม่-commit-ออกนอก-repo-และงาน-f5-mutate-ไฟล์ใหม่ทั้งไฟล์)
- [🧪 mutation harness ที่ตัดสินผลจาก **exit code ของคำสั่งที่มี pipe** = ตาบอดทั้งรอบ — และ "ผลบวกลวง" มีสองโหมดตรงข้ามกัน](#mutation-harness-ที่ตัดสินผลจาก-exit-code-ของคำสั่งที่มี-pipe-ตาบอดทั้งรอบ-และ-ผลบวกลวง-มีสองโหมดตรงข้ามกัน)
- [🚦 ด่านที่ **เทียบเท่า** (ถอดออกแล้วสถานะ DB เหมือนเดิมเป๊ะ) ต้องมี **"ข้อความ"** เป็น observable — ไม่งั้นเทสต์จับไม่ได้เลย](#ด่านที่-เทียบเท่า-ถอดออกแล้วสถานะ-db-เหมือนเดิมเป๊ะ-ต้องมี-ข้อความ-เป็น-observable-ไม่งั้นเทสต์จับไม่ได้เลย)
- [🔁 ตัวนับที่เพิ่มเข้ามา "เผื่อไว้" ในเส้นทางที่ทุก iteration สร้าง transaction ใหม่ = สาขาที่ **ไม่มีทางเข้า**](#ตัวนับที่เพิ่มเข้ามา-เผื่อไว้-ในเส้นทางที่ทุก-iteration-สร้าง-transaction-ใหม่-สาขาที่-ไม่มีทางเข้า)
- [🕳️ ด่านล่วงหน้าที่ "ดักก่อน" ทำให้เทสต์ atomicity ที่เคยมีฟัน **กลายเป็นเทสต์เปล่า** โดยไม่มีใครรู้](#ด่านล่วงหน้าที่-ดักก่อน-ทำให้เทสต์-atomicity-ที่เคยมีฟัน-กลายเป็นเทสต์เปล่า-โดยไม่มีใครรู้)
- [🔑 "เพิ่ม route ที่ข้ามการตรวจสมาชิก" — ความเสี่ยงไม่ได้อยู่ที่ route ใหม่ แต่อยู่ที่ route เก่าที่ **ไม่มีเทสต์คุมสัญญา**](#เพิ่ม-route-ที่ข้ามการตรวจสมาชิก-ความเสี่ยงไม่ได้อยู่ที่-route-ใหม่-แต่อยู่ที่-route-เก่าที่-ไม่มีเทสต์คุมสัญญา)
- [🏷️ `get_audit_context(request, {"user_id": None})` เขียน `"user_id:None"` ลง DB — ตรวจด้วย `in` ไม่ใช่ truthiness](#getauditcontextrequest-userid-none-เขียน-useridnone-ลง-db-ตรวจด้วย-in-ไม่ใช่-truthiness)
- [📄 นับ "หน้า" ในไฟล์ PDF ที่รวมจาก HTML — `'<div class="doc'` นับได้ 2 ต่อหน้า เพราะไปโดน `doc-title`](#นับ-หน้า-ในไฟล์-pdf-ที่รวมจาก-html-div-classdoc-นับได้-2-ต่อหน้า-เพราะไปโดน-doc-title)
- [🧬 เทสต์ "ห้ามมี SQL ใน router" ต้องใช้ `ast` — `grep` จะฟ้องโค้ดที่ถูก เพราะ docstring ของไฟล์นั้น **พูดถึง** คำต้องห้าม](#เทสต์-ห้ามมี-sql-ใน-router-ต้องใช้-ast-grep-จะฟ้องโค้ดที่ถูก-เพราะ-docstring-ของไฟล์นั้น-พูดถึง-คำต้องห้าม)
- [⏱️ ใส่ `asyncio.create_task` ให้ลูปฟัง Redis = เปลี่ยนสัญญาของ **ทั้งระบบ** ไม่ใช่แค่จุดที่แก้](#ใส่-asynciocreatetask-ให้ลูปฟัง-redis-เปลี่ยนสัญญาของ-ทั้งระบบ-ไม่ใช่แค่จุดที่แก้)
- [🐳 เทสต์ฝั่งบอท: image ของบอท **ไม่มี pytest** ⇒ ใช้ stdlib `unittest` ใน image เดิม ไม่ต้องสร้าง image ใหม่](#เทสต์ฝั่งบอท-image-ของบอท-ไม่มี-pytest-ใช้-stdlib-unittest-ใน-image-เดิม-ไม่ต้องสร้าง-image-ใหม่)
- [⚠️ `pytestmark = pytest.mark.asyncio` ระดับโมดูล + เทสต์ **sync** = warning ที่ไม่มีไฟล์ไหนในรีโปเป็นแบบนั้น](#pytestmark-pytestmarkasyncio-ระดับโมดูล-เทสต์-sync-warning-ที่ไม่มีไฟล์ไหนในรีโปเป็นแบบนั้น)
- [🧾 เทสต์ "ห้าม `None` ขึ้นกระดาษ" ที่เขียนว่า `">None<" not in html` **แคบเกินไป** — mutation harness จับได้ว่าเทสต์หลอกตัวเอง](#เทสต์-ห้าม-none-ขึ้นกระดาษ-ที่เขียนว่า-none-not-in-html-แคบเกินไป-mutation-harness-จับได้ว่าเทสต์หลอกตัวเอง)
- [🔑 การยุบเอกสารด้วย `student_id` (FK) ไม่ใช่ `issued_to_name` (สตริง snapshot) — และเหตุใด `student_id IS NULL` ต้องมีด่านของตัวเอง](#การยุบเอกสารด้วย-studentid-fk-ไม่ใช่-issuedtoname-สตริง-snapshot-และเหตุใด-studentid-is-null-ต้องมีด่านของตัวเอง)
- [📄 การยุบเอกสารเปลี่ยน **ลำดับหน้า** — ต้องล็อกด้วยเทสต์ ไม่ใช่ปล่อยเป็นพฤติกรรมบังเอิญ](#การยุบเอกสารเปลี่ยน-ลำดับหน้า-ต้องล็อกด้วยเทสต์-ไม่ใช่ปล่อยเป็นพฤติกรรมบังเอิญ)
- [🖨️ ตรวจ "ใบเดี่ยวไม่เปลี่ยนแม้แต่ไบต์" ด้วย `git show HEAD:<ไฟล์>` + Jinja ตัวที่สอง — และทำไมมันเป็นได้แค่การตรวจด้วยมือ](#ตรวจ-ใบเดี่ยวไม่เปลี่ยนแม้แต่ไบต์-ด้วย-git-show-head-jinja-ตัวที่สอง-และทำไมมันเป็นได้แค่การตรวจด้วยมือ)
- [🧩 `{%-` / `-%}` ใน Jinja ต้องเลือก **ด้าน** ให้ถูก — และคอมเมนต์ที่อ้างตัวปิดคอมเมนต์จะปิดตัวเองกลางคัน](#----ใน-jinja-ต้องเลือก-ด้าน-ให้ถูก-และคอมเมนต์ที่อ้างตัวปิดคอมเมนต์จะปิดตัวเองกลางคัน)
- [🧬 Mutant ที่ **ไม่คอมไพล์** ไม่ได้แปลว่า "จับไม่ได้" — มันแปลว่า **ไม่มีอะไรถูกทดสอบเลย** และ `infra` ก็อ่านไม่ออกว่าเป็นแบบนั้น](#mutant-ที่-ไม่คอมไพล์-ไม่ได้แปลว่า-จับไม่ได้-มันแปลว่า-ไม่มีอะไรถูกทดสอบเลย-และ-infra-ก็อ่านไม่ออกว่าเป็นแบบนั้น)
- [🎯 Mutant ที่วาง **ผิดตำแหน่ง** = dead code ⇒ รายงาน SURVIVE ปลอม และทำให้เข้าใจผิดว่าเทสต์อ่อน](#mutant-ที่วาง-ผิดตำแหน่ง-dead-code-รายงาน-survive-ปลอม-และทำให้เข้าใจผิดว่าเทสต์อ่อน)
- [🗓️ เทสต์ที่ให้ **อินพุตสองตัวเป็นค่าเดียวกัน** จะพิสูจน์ "แหล่งที่มา" ของค่าไม่ได้เลย](#เทสต์ที่ให้-อินพุตสองตัวเป็นค่าเดียวกัน-จะพิสูจน์-แหล่งที่มา-ของค่าไม่ได้เลย)
- [🖥️ อย่าต่อ `| tail -N` ท้าย mutation harness — ตารางสรุปพิมพ์ไว้ **ก่อน** รายละเอียดของ mutant ที่มีปัญหา](#อย่าต่อ-tail--n-ท้าย-mutation-harness-ตารางสรุปพิมพ์ไว้-ก่อน-รายละเอียดของ-mutant-ที่มีปัญหา)
- [🔍 ห้ามรันการตรวจแบบ static ใส่ไฟล์ ขณะที่ mutation harness กำลังรันอยู่ — mutant ที่ live จะอ่านเป็น "โค้ดจริง"](#ห้ามรันการตรวจแบบ-static-ใส่ไฟล์-ขณะที่-mutation-harness-กำลังรันอยู่-mutant-ที่-live-จะอ่านเป็น-โค้ดจริง)
- [🧰 `backend/tests/_mutation_*.py` **ไม่ได้ใช้วิธีรันเดียวกัน** — ต้องอ่าน docstring ของแต่ละตัว](#backendtestsmutationpy-ไม่ได้ใช้วิธีรันเดียวกัน-ต้องอ่าน-docstring-ของแต่ละตัว)
- [🧷 `@classmethod` ที่พารามิเตอร์แรก **ไม่ได้ชื่อ `cls`** ⇒ `TypeError` ตอน **เรียก** ไม่ใช่ตอน import](#classmethod-ที่พารามิเตอร์แรก-ไม่ได้ชื่อ-cls-typeerror-ตอน-เรียก-ไม่ใช่ตอน-import)
- [🗓️ ส่ง `str` ให้พารามิเตอร์ SQL ที่ปลายทางเป็น `DATE` ⇒ `'str' object has no attribute 'toordinal'`](#ส่ง-str-ให้พารามิเตอร์-sql-ที่ปลายทางเป็น-date-str-object-has-no-attribute-toordinal)
- [🎭 `except UniqueViolationError` ชั้นที่ 2 ของ issuer ใหม่ = mutant ที่ **รอดอย่างชอบธรรม** (equivalent) — ต้องพิสูจน์ก่อนสรุปว่าเทสต์หลอกตัวเอง](#except-uniqueviolationerror-ชั้นที่-2-ของ-issuer-ใหม่-mutant-ที่-รอดอย่างชอบธรรม-equivalent-ต้องพิสูจน์ก่อนสรุปว่าเทสต์หลอกตัวเอง)
- [🧨 `_issue_deposit` **ยัง** จับ `UniqueViolationError` โดยไม่มี SAVEPOINT — กับดักที่ยัง live และเป็นเหตุผลที่ issuer ใหม่ต้องลอกรูปจาก `_issue_one`](#issuedeposit-ยัง-จับ-uniqueviolationerror-โดยไม่มี-savepoint-กับดักที่ยัง-live-และเป็นเหตุผลที่-issuer-ใหม่ต้องลอกรูปจาก-issueone)
- [📮 `response_model` ตัดฟิลด์ที่ service คืน **เงียบ ๆ** — เจอเป็นครั้งที่ 3 และเป็นคลาสของบั๊กที่หาไม่เจอด้วยเทสต์ service](#responsemodel-ตัดฟิลด์ที่-service-คืน-เงียบ-ๆ-เจอเป็นครั้งที่-3-และเป็นคลาสของบั๊กที่หาไม่เจอด้วยเทสต์-service)
- [🧩 เทมเพลตที่แตกเป็น partial + `{% include %}`: **ทุกคีย์ที่ partial อ้างต้องถูกตั้งเสมอ** และ **ต้องเปิด `keep_trailing_newline`**](#เทมเพลตที่แตกเป็น-partial-include-ทุกคีย์ที่-partial-อ้างต้องถูกตั้งเสมอ-และ-ต้องเปิด-keeptrailingnewline)
- [🕳️ `{% include Undefined %}` **โยน error** แต่ `{{ Undefined }}` เรนเดอร์เป็นช่องว่าง — และ "default ที่ปลอดภัย" อาจเป็นการทำลายด่านกันความผิดพลาด](#include-undefined-โยน-error-แต่-undefined-เรนเดอร์เป็นช่องว่าง-และ-default-ที่ปลอดภัย-อาจเป็นการทำลายด่านกันความผิดพลาด)
- [🎯 เทสต์ที่คาด **400 ด้วยเหตุ A** จะกลายเป็น **false positive** ทันทีที่มีการเพิ่มด่าน B ก่อนถึง A](#เทสต์ที่คาด-400-ด้วยเหตุ-a-จะกลายเป็น-false-positive-ทันทีที่มีการเพิ่มด่าน-b-ก่อนถึง-a)
- [📦 **ย้าย/แตกไฟล์เทมเพลต = ทำให้ mutation harness กลายเป็น STALE เงียบ ๆ** — และ STALE อ่านเผิน ๆ เหมือน "ผ่าน"](#ย้ายแตกไฟล์เทมเพลต-ทำให้-mutation-harness-กลายเป็น-stale-เงียบ-ๆ-และ-stale-อ่านเผิน-ๆ-เหมือน-ผ่าน)
- [🔁 บทเรียนที่บันทึกไว้แล้ว **ไม่ได้บังคับใช้ตัวเอง** — ต้องผูกมันเข้ากับขั้นตอน ไม่ใช่ไว้ในหัว](#บทเรียนที่บันทึกไว้แล้ว-ไม่ได้บังคับใช้ตัวเอง-ต้องผูกมันเข้ากับขั้นตอน-ไม่ใช่ไว้ในหัว)
- [🙈 `cmd || echo "✅ สำเร็จ"` **โกหกได้** — เมื่อ `cmd` ล้มเหลวด้วยเหตุอื่นที่ไม่ใช่ "ไม่มีอะไรให้ทำ"](#cmd-echo-สำเร็จ-โกหกได้-เมื่อ-cmd-ล้มเหลวด้วยเหตุอื่นที่ไม่ใช่-ไม่มีอะไรให้ทำ)
- [🏷️ ฟังก์ชันที่ถูกใช้ร่วมสองเส้นทาง ซ่อน "ค่าคงที่ที่ผูกกับความหมายของเส้นทางแรก" ไว้](#ฟังก์ชันที่ถูกใช้ร่วมสองเส้นทาง-ซ่อน-ค่าคงที่ที่ผูกกับความหมายของเส้นทางแรก-ไว้)
- [🎛️ handler ที่ฮาร์ดโค้ดไว้ในฟังก์ชัน generic = "ทางแยกที่สอง" ที่เงียบสนิท — เทสต์ที่ยืนยันแค่ "มี call" จับไม่ได้](#handler-ที่ฮาร์ดโค้ดไว้ในฟังก์ชัน-generic-ทางแยกที่สอง-ที่เงียบสนิท-เทสต์ที่ยืนยันแค่-มี-call-จับไม่ได้)
- [💥 mutant ที่ **syntax พัง** รายงานเป็น INFRA — ซึ่งอ่านเผิน ๆ เหมือน "เทสต์จับได้" ทั้งที่ไม่มีเทสต์ตัวไหนได้รันเลย](#mutant-ที่-syntax-พัง-รายงานเป็น-infra-ซึ่งอ่านเผิน-ๆ-เหมือน-เทสต์จับได้-ทั้งที่ไม่มีเทสต์ตัวไหนได้รันเลย)
- [🪤 anchor สั้นที่ **เหมือนกันเป๊ะในสองฟังก์ชัน** ⇒ AMBIG · harness จะ "ไม่ทดสอบอะไรเลย" แต่รายงานว่าผ่าน](#anchor-สั้นที่-เหมือนกันเป๊ะในสองฟังก์ชัน-ambig-harness-จะ-ไม่ทดสอบอะไรเลย-แต่รายงานว่าผ่าน)
- [🧱 "จอขาว" ที่ไม่มี error ฝั่งเซิร์ฟเวอร์ = `response_model` ตัดคีย์ → Vue **throw ตอน render** → ทิ้งทั้งหน้า (ครั้งที่ 4 และเป็นครั้งแรกที่ถึงมือผู้ใช้)](#จอขาว-ที่ไม่มี-error-ฝั่งเซิร์ฟเวอร์-responsemodel-ตัดคีย์-vue-throw-ตอน-render-ทิ้งทั้งหน้า-ครั้งที่-4-และเป็นครั้งแรกที่ถึงมือผู้ใช้)
- [🪤 `d.x === null` **ไม่จับ** `undefined` — ด่านที่เขียนว่า "ถ้าไม่มีค่า" แต่คืนสาขาผิดให้ **ทุกแถว**](#dx-null-ไม่จับ-undefined-ด่านที่เขียนว่า-ถ้าไม่มีค่า-แต่คืนสาขาผิดให้-ทุกแถว)
- [🪤 router ที่ **สร้าง response เอง** แทนที่จะคืน dict ของ service = คีย์ใหม่หายเงียบ ๆ ตลอดไป](#router-ที่-สร้าง-response-เอง-แทนที่จะคืน-dict-ของ-service-คีย์ใหม่หายเงียบ-ๆ-ตลอดไป)
- [🎭 "ด่านกันซ้ำสองชั้นที่คืนผลเหมือนกันเป๊ะในระดับ API" — mutant ที่ปิดชั้นแรกจะ **รอด** ทั้งที่ช่องว่างไม่ได้อยู่ที่เทสต์](#ด่านกันซ้ำสองชั้นที่คืนผลเหมือนกันเป๊ะในระดับ-api-mutant-ที่ปิดชั้นแรกจะ-รอด-ทั้งที่ช่องว่างไม่ได้อยู่ที่เทสต์)
- [🟡 harness ที่ไม่มีสถานะ "เทียบเท่า" จะรายงาน equivalent mutant เป็น **ความล้มเหลว** — และคอมเมนต์ที่พิสูจน์ไว้จะไม่มีผลอะไรเลย](#harness-ที่ไม่มีสถานะ-เทียบเท่า-จะรายงาน-equivalent-mutant-เป็น-ความล้มเหลว-และคอมเมนต์ที่พิสูจน์ไว้จะไม่มีผลอะไรเลย)
- [🛠️ เปรียบเทียบกิจกรรม (Intersection/Union/ลบ) + แผนภาพเวน - **ค่า `datetime-local` ถูกเก็บเป็นสตริงดิบใน JSONB ⇒ ต้องจัดรูปแบบตอน "อ่าน" โดยยึด declared type ไม่ใช่เดาจากรูปร่างค่า**](#เปรียบเทียบกิจกรรม-intersectionunionลบ-แผนภาพเวน---ค่า-datetime-local-ถูกเก็บเป็นสตริงดิบใน-jsonb-ต้องจัดรูปแบบตอน-อ่าน-โดยยึด-declared-type-ไม่ใช่เดาจากรูปร่างค่า)
- [🛠️ เปรียบเทียบกิจกรรม (Intersection/Union/ลบ) + แผนภาพเวน - **endpoint ที่เปิดด้วย `require_member` ต้องคืน "allowlist ของชื่อ" ไม่ใช่ participant record แล้วหวังว่า `response_model` จะกรอง**](#เปรียบเทียบกิจกรรม-intersectionunionลบ-แผนภาพเวน---endpoint-ที่เปิดด้วย-requiremember-ต้องคืน-allowlist-ของชื่อ-ไม่ใช่-participant-record-แล้วหวังว่า-responsemodel-จะกรอง)
- [🛠️ เปรียบเทียบกิจกรรม (Intersection/Union/ลบ) + แผนภาพเวน - **`flatten_members` อ่าน metadata ผิดกิจกรรม เพราะ record ที่ติดมากับ region มีแค่ของ "กิจกรรมแรกที่เจอ"**](#เปรียบเทียบกิจกรรม-intersectionunionลบ-แผนภาพเวน---flattenmembers-อ่าน-metadata-ผิดกิจกรรม-เพราะ-record-ที่ติดมากับ-region-มีแค่ของ-กิจกรรมแรกที่เจอ)
- [🛠️ เปรียบเทียบกิจกรรม - **พิกัดป้ายบนแผนภาพต้อง "พิสูจน์ด้วยคณิตศาสตร์" ไม่ใช่ดูจากภาพ — ป้ายชี้ผิดภูมิภาคคือบั๊กที่หน้าจอดูปกติทุกอย่าง**](#เปรียบเทียบกิจกรรม---พิกัดป้ายบนแผนภาพต้อง-พิสูจน์ด้วยคณิตศาสตร์-ไม่ใช่ดูจากภาพ-ป้ายชี้ผิดภูมิภาคคือบั๊กที่หน้าจอดูปกติทุกอย่าง)
- [🛠️ เปรียบเทียบกิจกรรม - **ข้อความไทยไม่มีช่องว่างระหว่างคำ ⇒ เบราว์เซอร์ตัดบรรทัด "กลางชื่อ" ได้ — และ compiler ของ Vue ตัดช่องว่างตัวคั่นทิ้งจนไม่เหลือจุดตัดบรรทัดเลย**](#เปรียบเทียบกิจกรรม---ข้อความไทยไม่มีช่องว่างระหว่างคำ-เบราว์เซอร์ตัดบรรทัด-กลางชื่อ-ได้-และ-compiler-ของ-vue-ตัดช่องว่างตัวคั่นทิ้งจนไม่เหลือจุดตัดบรรทัดเลย)
- [🛠️ เปรียบเทียบกิจกรรม - **ป้ายบน SVG ต้องมี "เพดานความกว้าง/ความสูง" และพิสูจน์ว่าทุกคู่ไม่ทับกันได้โดยไม่ต้องรู้ข้อมูล**](#เปรียบเทียบกิจกรรม---ป้ายบน-svg-ต้องมี-เพดานความกว้างความสูง-และพิสูจน์ว่าทุกคู่ไม่ทับกันได้โดยไม่ต้องรู้ข้อมูล)
- [🕶️ `tsconfig` ที่ `extends` แล้ว **เขียน `include` ทับ** ⇒ ambient declaration หายจากโปรเจกต์ทดสอบ — type-check แดงแต่ `dev` ทำงานปกติ](#tsconfig-ที่-extends-แล้ว-เขียน-include-ทับ-ambient-declaration-หายจากโปรเจกต์ทดสอบ-type-check-แดงแต่-dev-ทำงานปกติ)
- [🫥 ฟังก์ชันที่ "กลืน error แล้วไม่บอกใคร" = **สถานะว่างสองความหมายที่แยกออกจากกันไม่ได้**](#ฟังก์ชันที่-กลืน-error-แล้วไม่บอกใคร-สถานะว่างสองความหมายที่แยกออกจากกันไม่ได้)
- [🔢 `ast` `col_offset` เป็น **byte offset (UTF-8)** ไม่ใช่ offset ตัวอักษร — พังเงียบในไฟล์ภาษาไทย](#ast-coloffset-เป็น-byte-offset-utf-8-ไม่ใช่-offset-ตัวอักษร-พังเงียบในไฟล์ภาษาไทย)
- [💬 ข้อความ error ที่ความยาวมาจากปลายทาง = ข้อความที่ Discord ปฏิเสธ **ทั้งใบ**](#ข้อความ-error-ที่ความยาวมาจากปลายทาง-ข้อความที่-discord-ปฏิเสธ-ทั้งใบ)
- [🛠️ `SELECT *` ไหลลง `audit_logs` - **ตาราง audit คือสำเนาข้อมูลส่วนบุคคลทั้งก้อน และผู้เรียกมี 31 จุด ⇒ ต้องดักที่ "ขอบเขตการเขียน log" ไม่ใช่ที่ผู้เรียก**](#select-ไหลลง-auditlogs---ตาราง-audit-คือสำเนาข้อมูลส่วนบุคคลทั้งก้อน-และผู้เรียกมี-31-จุด-ต้องดักที่-ขอบเขตการเขียน-log-ไม่ใช่ที่ผู้เรียก)
- [🕳️ `except:` เปล่าไม่ได้แปลว่า "ดัก error" — มันแปลว่า "ดักทุกอย่างที่โยนได้"](#except-เปล่าไม่ได้แปลว่า-ดัก-error-มันแปลว่า-ดักทุกอย่างที่โยนได้)
- [🕳️ `except Exception as e: raise HTTPException(500, detail=str(e))` — โค้ดที่ "อ่านแล้วถูกต้องที่สุด" ในไฟล์ และเป็นบั๊กที่แพงที่สุด](#except-exception-as-e-raise-httpexception500-detailstre-โค้ดที่-อ่านแล้วถูกต้องที่สุด-ในไฟล์-และเป็นบั๊กที่แพงที่สุด)
- [🐍 `await response.json()` **ก่อน** เช็ค status = ปล่อย exception ที่ **ไม่ใช่** `APIException` หลุดผ่านทุก `except APIException`](#await-responsejson-ก่อน-เช็ค-status-ปล่อย-exception-ที่-ไม่ใช่-apiexception-หลุดผ่านทุก-except-apiexception)
- [🎫 แถว `students` ที่ `status='pending'` **มี `user_id` ผูกอยู่แล้ว** ⇒ ด่าน "เป็นสมาชิกไหม" ที่ไม่กรอง `status` เปิดให้ "คนที่แค่ถูกเชิญ" อ่านข้อมูลทั้งห้อง](#แถว-students-ที่-statuspending-มี-userid-ผูกอยู่แล้ว-ด่าน-เป็นสมาชิกไหม-ที่ไม่กรอง-status-เปิดให้-คนที่แค่ถูกเชิญ-อ่านข้อมูลทั้งห้อง)
- [🍬 SweetAlert2: argument ที่ 2 ของ `Swal.fire(a, b, c)` คือ **`html`** และ `title:` ก็เป็น innerHTML sink — ส่วน `text:` / `titleText:` ปลอดภัยโดยธรรมชาติ](#sweetalert2-argument-ที่-2-ของ-swalfirea-b-c-คือ-html-และ-title-ก็เป็น-innerhtml-sink-ส่วน-text-titletext-ปลอดภัยโดยธรรมชาติ)
- [🧪 jsdom ไม่ implement `innerText` ⇒ เทสต์ที่ยืนยัน `titleText:` ของ SweetAlert2 **เขียวแบบหลอก ๆ**](#jsdom-ไม่-implement-innertext-เทสต์ที่ยืนยัน-titletext-ของ-sweetalert2-เขียวแบบหลอก-ๆ)
- [🗃️ `students` **ไม่มีคอลัมน์ชื่อ** — ชื่อ-นามสกุลมาจาก `users` ผ่าน `v_student_profiles` ใน `BASE_STUDENT_SELECT`](#students-ไม่มีคอลัมน์ชื่อ-ชื่อ-นามสกุลมาจาก-users-ผ่าน-vstudentprofiles-ใน-basestudentselect)
- [🧩 discord.py **ไม่ตรวจเพดานของ `Embed` ฝั่ง client เลย** ⇒ เทสต์ที่รอ `ValueError` จะเขียวแบบหลอก ๆ (M11)](#discordpy-ไม่ตรวจเพดานของ-embed-ฝั่ง-client-เลย-เทสต์ที่รอ-valueerror-จะเขียวแบบหลอก-ๆ-m11)
- [🔌 `while True` ที่สร้าง connection ใหม่ทุกรอบโดยไม่มี `finally` = รั่ว connection ทุกครั้งที่ reconnect (M12)](#while-true-ที่สร้าง-connection-ใหม่ทุกรอบโดยไม่มี-finally-รั่ว-connection-ทุกครั้งที่-reconnect-m12)
- [🔒 `followup.send()` **ไม่สืบทอด** `ephemeral` จาก `defer()` (M9)](#followupsend-ไม่สืบทอด-ephemeral-จาก-defer-m9)
- [🌿 ไฟล์ "หายไป" จากแบรนช์ ≠ ไฟล์หาย — commit ที่ถูก cherry-pick ไปอยู่คนละเส้นทาง](#ไฟล์-หายไป-จากแบรนช์-ไฟล์หาย-commit-ที่ถูก-cherry-pick-ไปอยู่คนละเส้นทาง)
- [⚙️ GitHub Actions อ่าน `.github/workflows/` **ที่ราก repo เท่านั้น** — ไฟล์ในโฟลเดอร์ย่อยไม่เคยถูกรัน](#github-actions-อ่าน-githubworkflows-ที่ราก-repo-เท่านั้น-ไฟล์ในโฟลเดอร์ย่อยไม่เคยถูกรัน)
- [🧹 ลบโมดูลแล้วทิ้ง DDL ไว้ = ตาราง "งอกใหม่" ทุกครั้งที่บูต (L8)](#ลบโมดูลแล้วทิ้ง-ddl-ไว้-ตาราง-งอกใหม่-ทุกครั้งที่บูต-l8)
- [🩺 `/health` ที่คืน **200** ตอน DB ล่ม = healthcheck ที่โกหก (H9)](#health-ที่คืน-200-ตอน-db-ล่ม-healthcheck-ที่โกหก-h9)
- [🏷️ `docker stack deploy` ที่ไม่ได้ `export IMAGE_TAG` = ถอยหลังเงียบ ๆ 8 สัปดาห์](#docker-stack-deploy-ที่ไม่ได้-export-imagetag-ถอยหลังเงียบ-ๆ-8-สัปดาห์)
- [🪤 ตัวตรวจที่ยิง "ใช้เครื่องมือนี้ได้ไหม" **ตอนที่กับดักยังติดอยู่** ⇒ ถอยไปใช้ทางสำรองเงียบ ๆ](#ตัวตรวจที่ยิง-ใช้เครื่องมือนี้ได้ไหม-ตอนที่กับดักยังติดอยู่-ถอยไปใช้ทางสำรองเงียบ-ๆ)
- [🔍 `grep` ทั้งไฟล์บน config ที่ **เอกสารตัวเอง** ⇒ นับเกิน เพราะคอมเมนต์มีแพตเทิร์นจริงอยู่](#grep-ทั้งไฟล์บน-config-ที่-เอกสารตัวเอง-นับเกิน-เพราะคอมเมนต์มีแพตเทิร์นจริงอยู่)
- [⏰ `default` ในโค้ด ≠ ค่าที่มีผลจริง — และค่าที่ "ดูสมเหตุสมผล" ใน `.env.example` คือต้นทางที่ทำให้มันผิดต่อกันเป็นปี](#default-ในโค้ด-ค่าที่มีผลจริง-และค่าที่-ดูสมเหตุสมผล-ใน-envexample-คือต้นทางที่ทำให้มันผิดต่อกันเป็นปี)
- [🧊 เปลี่ยน `ref` เป็น `computed` แล้ววิว ~20 ไฟล์ **ไม่รู้ตัว** — เพราะมันก็อปค่าใส่ `const` ตอน `setup()`](#เปลี่ยน-ref-เป็น-computed-แล้ววิว-20-ไฟล์-ไม่รู้ตัว-เพราะมันก็อปค่าใส่-const-ตอน-setup)
- [🚦 `pull_all.sh` คืน exit 0 แล้ว **ยังตรวจไม่ได้** — ระหว่าง rollout มี replica เก่ากับใหม่ปนกัน](#pullallsh-คืน-exit-0-แล้ว-ยังตรวจไม่ได้-ระหว่าง-rollout-มี-replica-เก่ากับใหม่ปนกัน)
- [🧱 `CREATE TABLE IF NOT EXISTS` ไม่เคยสร้างคอลัมน์ใหม่บน DB จริง — และ migration ที่ไม่มี lock จะชนกันตอน 3 replica บูต](#create-table-if-not-exists-ไม่เคยสร้างคอลัมน์ใหม่บน-db-จริง-และ-migration-ที่ไม่มี-lock-จะชนกันตอน-3-replica-บูต)
- [🧪 E2E ที่ "ผ่าน" ต้องยิง API จริง — และ `docker compose run > ไฟล์.json` พังเงียบเมื่อเครื่องไม่มี buildx](#e2e-ที่-ผ่าน-ต้องยิง-api-จริง-และ-docker-compose-run-ไฟล์json-พังเงียบเมื่อเครื่องไม่มี-buildx)
- [🎨 Codemod สีทั้งระบบ: hex ไม่ได้อยู่ใน `class=` อย่างที่คิด — และด่านที่ไม่ได้พิสูจน์ว่าจับได้ คือด่านที่ไม่มี](#codemod-สีทั้งระบบ-hex-ไม่ได้อยู่ใน-class-อย่างที่คิด-และด่านที่ไม่ได้พิสูจน์ว่าจับได้-คือด่านที่ไม่มี)
- [⏰ เทสต์ที่ hardcode ช่วงวันที่ + ข้อมูลถูกสร้างที่ `NOW()` = ระเบิดเวลา (และ error ชี้ผิดที่)](#เทสต์ที่-hardcode-ช่วงวันที่-ข้อมูลถูกสร้างที่-now-ระเบิดเวลา-และ-error-ชี้ผิดที่)
- [🗺️ แยก `router/routes.ts` ออกมาแล้วเทสต์ได้ — แต่ import cycle ทำให้ `createRouter(undefined)` ระเบิดเฉพาะตอนเทสต์](#แยก-routerroutests-ออกมาแล้วเทสต์ได้-แต่-import-cycle-ทำให้-createrouterundefined-ระเบิดเฉพาะตอนเทสต์)
- [📖 เอกสารที่เขียนมือจะเน่า — สารบัญ 228 หัวข้อต้องสร้างด้วยสคริปต์ + ด่าน CI และ glossary ต้องยอมรับว่า UI ยังไม่ตรง](#เอกสารที่เขียนมือจะเน่า-สารบัญ-228-หัวข้อต้องสร้างด้วยสคริปต์-ด่าน-ci-และ-glossary-ต้องยอมรับว่า-ui-ยังไม่ตรง)
- [🏷️ ป้ายสถานะเดียวกันถูกเขียนซ้ำ 3 วิว — ternary สองทางทำให้ "รออนุมัติ" กลายเป็น "พ้นสภาพ"](#ป้ายสถานะเดียวกันถูกเขียนซ้ำ-3-วิว-ternary-สองทางทำให้-รออนุมัติ-กลายเป็น-พ้นสภาพ)
- [🔤 ภาษาไทยไม่มีตัวพิมพ์ใหญ่ — `uppercase` ไม่ทำอะไร แต่ `tracking-*` แยกสระออกจากพยัญชนะ](#ภาษาไทยไม่มีตัวพิมพ์ใหญ่-uppercase-ไม่ทำอะไร-แต่-tracking--แยกสระออกจากพยัญชนะ)
- [🚪 "รายการว่าง" มีสามสาเหตุ — ทางออกต้องตรงกับสาเหตุ ไม่ใช่ข้อความเดียว](#รายการว่าง-มีสามสาเหตุ-ทางออกต้องตรงกับสาเหตุ-ไม่ใช่ข้อความเดียว)
- [🌳 ประวัติแบบ multi-root: `--is-ancestor` ใช้ตอบ "ลำดับ" ได้หลัง monorepo เท่านั้น — และ PR ของ component ชนเลขกับ PR ของ root](#ประวัติแบบ-multi-root---is-ancestor-ใช้ตอบ-ลำดับ-ได้หลัง-monorepo-เท่านั้น-และ-pr-ของ-component-ชนเลขกับ-pr-ของ-root)
- [🐳 `ARG GIT_SHA` ต้องอยู่ *หลัง* `COPY . .` — provenance ที่ทำ cache พังทุก commit คือ provenance ที่ไม่มีใครอยาก deploy](#arg-gitsha-ต้องอยู่-หลัง-copy-provenance-ที่ทำ-cache-พังทุก-commit-คือ-provenance-ที่ไม่มีใครอยาก-deploy)
- [🚩 `gh release create` โยน tag ให้ที่ HEAD ถ้าไม่ใส่ `--verify-tag` — และมันจะขโมย "Latest" ให้กับ release ย้อนหลัง](#gh-release-create-โยน-tag-ให้ที่-head-ถ้าไม่ใส่---verify-tag-และมันจะขโมย-latest-ให้กับ-release-ย้อนหลัง)
- [🔢 เลขเวอร์ชันถูกเขียนไว้ 5 ที่ — ถ้าไม่มีด่าน มันจะเพี้ยนภายในสองงาน](#เลขเวอร์ชันถูกเขียนไว้-5-ที่-ถ้าไม่มีด่าน-มันจะเพี้ยนภายในสองงาน)
- [🧪 `monkeypatch.setattr(app.state, …)` พังตอน teardown บน pytest 9 — และ CI ที่ `pip install pytest` ไม่ pin จะเปลี่ยนใต้เท้าคุณเอง](#monkeypatchsetattrappstate-พังตอน-teardown-บน-pytest-9-และ-ci-ที่-pip-install-pytest-ไม่-pin-จะเปลี่ยนใต้เท้าคุณเอง)
- [🚀 สคริปต์ deploy ที่ `git reset --hard` ตัวเอง จะรัน “สำเนาเก่า” ต่อจนจบ — และ rebuild image ด้วย tag เดิมไม่ทำให้ Swarm recreate task](#สคริปต์-deploy-ที่-git-reset---hard-ตัวเอง-จะรัน-สำเนาเก่า-ต่อจนจบ-และ-rebuild-image-ด้วย-tag-เดิมไม่ทำให้-swarm-recreate-task)
- [🗓️ วันที่ date-only กับ timestamp ต้องใช้ตัวจัดรูปคนละตัว — และอักษรย่อไทยต้องข้ามสระนำ](#วันที่-date-only-กับ-timestamp-ต้องใช้ตัวจัดรูปคนละตัว-และอักษรย่อไทยต้องข้ามสระนำ)
- [🧩 prop ชื่อ `ariaLabel` ไม่ผูกกับ attribute `aria-label` ในเทมเพลต — vue-tsc มองเป็น attribute ธรรมดา](#prop-ชื่อ-arialabel-ไม่ผูกกับ-attribute-aria-label-ในเทมเพลต-vue-tsc-มองเป็น-attribute-ธรรมดา)
- [🔄 หน้ารายละเอียด/แก้ไข: โหลดไม่สำเร็จต้องเป็นการ์ดในหน้า — ไม่ใช่ `router.push` ออกพร้อม Swal](#หน้ารายละเอียดแก้ไข-โหลดไม่สำเร็จต้องเป็นการ์ดในหน้า-ไม่ใช่-routerpush-ออกพร้อม-swal)
- [🎨 `text-stone-400` ผ่านตาแต่ตกคอนทราสต์ — และ `stone-500` บนพื้น `stone-100` ก็ยังตก](#text-stone-400-ผ่านตาแต่ตกคอนทราสต์-และ-stone-500-บนพื้น-stone-100-ก็ยังตก)
- [📝 ฟอร์มยาว: ร่าง `sessionStorage` + ตัวกันออกจากหน้า + หน้ายืนยันที่ค้างอยู่ — สามอย่างที่ต้องมาคู่กัน](#ฟอร์มยาว-ร่าง-sessionstorage-ตัวกันออกจากหน้า-หน้ายืนยันที่ค้างอยู่-สามอย่างที่ต้องมาคู่กัน)
- [🎯 "การ์ดบอก 34 กดแล้วเจอ 5": ตัวเลขบนลิงก์ต้องเป็นจำนวนของปลายทางเอง](#การ์ดบอก-34-กดแล้วเจอ-5-ตัวเลขบนลิงก์ต้องเป็นจำนวนของปลายทางเอง)
- [⋯ ปุ่มแถวมีได้ปุ่มเดียว "ที่เหลือซ่อนในเมนู" — และเมนูต้อง Teleport ออกจากตาราง](#ปุ่มแถวมีได้ปุ่มเดียว-ที่เหลือซ่อนในเมนู-และเมนูต้อง-teleport-ออกจากตาราง)
- [🐳 จำนวน service ในไฟล์ deploy เป็น "สัญญา" ที่ต้องอัปเดตมือ — gate ที่ hardcode `3` คือ gate ที่ล้มตอนเพิ่มของถูก](#จำนวน-service-ในไฟล์-deploy-เป็น-สัญญา-ที่ต้องอัปเดตมือ-gate-ที่-hardcode-3-คือ-gate-ที่ล้มตอนเพิ่มของถูก)
- [🔔 "อ่านแล้ว" ไม่ใช่คอลัมน์ของประกาศ — มันคือแถวแจ้งเตือนของ *ผู้ใช้คนนั้น*](#อ่านแล้ว-ไม่ใช่คอลัมน์ของประกาศ-มันคือแถวแจ้งเตือนของ-ผู้ใช้คนนั้น)
- [🔔 Service worker ที่แคช `/api/` = เครื่องใช้ร่วมรั่วข้อมูล · และ navigation ต้อง network-first](#service-worker-ที่แคช-api-เครื่องใช้ร่วมรั่วข้อมูล-และ-navigation-ต้อง-network-first)
- [📲 `beforeinstallprompt` ยิงครั้งเดียวตอนโหลดหน้า — ฟังให้ทัน และ iOS ไม่มี event เลย](#beforeinstallprompt-ยิงครั้งเดียวตอนโหลดหน้า-ฟังให้ทัน-และ-ios-ไม่มี-event-เลย)
- [📡 สตรีม SSE ฝั่ง browser: `EventSource` แนบ `Authorization` ไม่ได้ — ใช้ `fetch()` แล้วแยก frame เอง](#สตรีม-sse-ฝั่ง-browser-eventsource-แนบ-authorization-ไม่ได้-ใช้-fetch-แล้วแยก-frame-เอง)
- [🧹 `vue-tsc` ผ่าน ≠ `npm run lint` ผ่าน — oxlint เข้มกว่าเรื่อง mock และ catch ที่ไม่ใช้ค่า](#vue-tsc-ผ่าน-npm-run-lint-ผ่าน-oxlint-เข้มกว่าเรื่อง-mock-และ-catch-ที่ไม่ใช้ค่า)
- [🏠 หน้าหลัก "คำขอเดียว" — ทุกตัวเลขต้องนับด้วย predicate เดียวกับลิสต์ปลายทาง](#หน้าหลัก-คำขอเดียว-ทุกตัวเลขต้องนับด้วย-predicate-เดียวกับลิสต์ปลายทาง)
- [🔎 ตัวกรองที่ซ้อนบนลิสต์ที่แบ่งหน้า — ต้องกรองฝั่ง backend และต้องเป็น "แกนที่สอง" ไม่ใช่แท็บที่ห้า](#ตัวกรองที่ซ้อนบนลิสต์ที่แบ่งหน้า-ต้องกรองฝั่ง-backend-และต้องเป็น-แกนที่สอง-ไม่ใช่แท็บที่ห้า)
- [🤖 บอทสร้างช่องเองตอนเข้าร่วม — "เติมเฉพาะค่าว่าง" และ mute ต้องบังคับที่ backend](#บอทสร้างช่องเองตอนเข้าร่วม-เติมเฉพาะค่าว่าง-และ-mute-ต้องบังคับที่-backend)
- [👤 "ของฉัน" ต้องมีคอลัมน์ผู้ทำก่อน — ฟีด/สถิติส่วนตัวสร้างจากแหล่งที่ระบุตัวตนได้เท่านั้น](#ของฉัน-ต้องมีคอลัมน์ผู้ทำก่อน-ฟีดสถิติส่วนตัวสร้างจากแหล่งที่ระบุตัวตนได้เท่านั้น)
- [🔖 ปุ่ม "บันทึกไว้" ที่กดซ้ำได้ — partial unique + soft delete ต้อง "คืนชีพ" แถวเดิม ไม่ใช่ INSERT ซ้ำ](#ปุ่ม-บันทึกไว้-ที่กดซ้ำได้-partial-unique-soft-delete-ต้อง-คืนชีพ-แถวเดิม-ไม่ใช่-insert-ซ้ำ)
- [🪑 ความจุกิจกรรม + คิวสำรอง: ที่นั่งต้องถูกจองใต้ `FOR UPDATE` ของแถวกิจกรรม ไม่ใช่ในหน่วยความจำ](#ความจุกิจกรรม-คิวสำรอง-ที่นั่งต้องถูกจองใต้-for-update-ของแถวกิจกรรม-ไม่ใช่ในหน่วยความจำ)
- [🎟️ เช็คอินด้วย QR: บัตรต้องผูกกับกิจกรรม และเวลาเช็คอินต้องเดินคู่กับสถานะทุกทาง](#เช็คอินด้วย-qr-บัตรต้องผูกกับกิจกรรม-และเวลาเช็คอินต้องเดินคู่กับสถานะทุกทาง)
- [🔗 ลิงก์แชร์: route สาธารณะต้องแยก router และ `null` ที่ถูกกรองทิ้งคือจุดตายของ PATCH](#ลิงก์แชร์-route-สาธารณะต้องแยก-router-และ-null-ที่ถูกกรองทิ้งคือจุดตายของ-patch)
- [🌐 หน้าสาธารณะนอก MainLayout: guard มีสองรายการ และ `build` จับ template error ที่ `type-check` มองไม่เห็น](#หน้าสาธารณะนอก-mainlayout-guard-มีสองรายการ-และ-build-จับ-template-error-ที่-type-check-มองไม่เห็น)
- [🗓️ ปีการศึกษา/เทอมสำหรับกรองสถิติ: `window` เป็นคำสงวน และ `date AT TIME ZONE` ต้อง cast ก่อน](#ปีการศึกษาเทอมสำหรับกรองสถิติ-window-เป็นคำสงวน-และ-date-at-time-zone-ต้อง-cast-ก่อน)
- [🧾 audit_logs มีคอลัมน์ `ip_address`/`user_agent` ครบแต่ไม่มีโค้ดเขียน — และกับดัก TestClient ตัวที่สอง](#auditlogs-มีคอลัมน์-ipaddressuseragent-ครบแต่ไม่มีโค้ดเขียน-และกับดัก-testclient-ตัวที่สอง)
- [🔍 หน้าดู audit_logs: OFFSET ใช้กับตารางที่โตตลอดเวลาไม่ได้ และ "สิทธิ์ใหม่" ไม่ถึงคนที่มีบทบาทอยู่แล้ว](#หน้าดู-auditlogs-offset-ใช้กับตารางที่โตตลอดเวลาไม่ได้-และ-สิทธิ์ใหม่-ไม่ถึงคนที่มีบทบาทอยู่แล้ว)
- [🚦 จำกัดความเร็วต้อง fail-open — และ `/health` ต้องไม่กลายเป็นสวิตช์ฆ่าตัวเอง](#จำกัดความเร็วต้อง-fail-open-และ-health-ต้องไม่กลายเป็นสวิตช์ฆ่าตัวเอง)
- [🛡️ nginx `add_header` ไม่ merge ระหว่างระดับ — security header หายเงียบเฉพาะ location ที่ตั้ง Cache-Control](#nginx-addheader-ไม่-merge-ระหว่างระดับ-security-header-หายเงียบเฉพาะ-location-ที่ตั้ง-cache-control)
- [📊 สถิติของ worker ต้องแยก "รอบล่าสุด" ออกจาก "สถานะคิว" — และ `null` ≠ `0`](#สถิติของ-worker-ต้องแยก-รอบล่าสุด-ออกจาก-สถานะคิว-และ-null-0)
- [🚦 อยู่หลัง Cloudflare ไม่ได้แปลว่า origin ถูกปิด — ต้องยิง TCP จากภายนอกก่อนตั้ง `TRUSTED_PROXY_HOPS` และเปิด rate limit](#อยู่หลัง-cloudflare-ไม่ได้แปลว่า-origin-ถูกปิด-ต้องยิง-tcp-จากภายนอกก่อนตั้ง-trustedproxyhops-และเปิด-rate-limit)
- [🚀 service ใหม่ที่อ่านตารางจาก migration ต้องรอสคีมา — และ `rollback.sh` จะพามันไปกับ image เก่าที่ไม่มีโมดูลนั้น](#service-ใหม่ที่อ่านตารางจาก-migration-ต้องรอสคีมา-และ-rollbacksh-จะพามันไปกับ-image-เก่าที่ไม่มีโมดูลนั้น)
- [🎪 กิจกรรม = ทะเบียนบันทึกผู้เข้าร่วม ไม่ใช่ระบบรับลงทะเบียน — อย่ายืม capacity/waitlist/QR/ลิงก์แชร์มาจากระบบที่ให้ผู้เรียนกดสมัครเอง](#กิจกรรม-ทะเบียนบันทึกผู้เข้าร่วม-ไม่ใช่ระบบรับลงทะเบียน-อย่ายืม-capacitywaitlistqrลิงก์แชร์มาจากระบบที่ให้ผู้เรียนกดสมัครเอง)
- [🧬 mixin ใหม่ที่ตั้งชื่อ helper ซ้ำกับ mixin เดิม = override เงียบ ๆ ผ่าน MRO (จับได้หลังเทสต์อีกชุดล้มทั้งไฟล์)](#mixin-ใหม่ที่ตั้งชื่อ-helper-ซ้ำกับ-mixin-เดิม-override-เงียบ-ๆ-ผ่าน-mro-จับได้หลังเทสต์อีกชุดล้มทั้งไฟล์)
- [🧲 ฟิลด์ที่ frontend ต้องใช้ แต่ `response_model` ไม่ประกาศ = Pydantic กรองทิ้งเงียบ ๆ (HTTP 200, เทสต์เขียว, UI พัง)](#ฟิลด์ที่-frontend-ต้องใช้-แต่-responsemodel-ไม่ประกาศ-pydantic-กรองทิ้งเงียบ-ๆ-http-200-เทสต์เขียว-ui-พัง)
- [📣 "ส่งวันละครั้ง" ต้องจองสิทธิ์ใน DB ไม่ใช่ใน memory — และตัวเช็กเวลาต้องเป็น `>=` ไม่ใช่ `==`](#ส่งวันละครั้ง-ต้องจองสิทธิ์ใน-db-ไม่ใช่ใน-memory-และตัวเช็กเวลาต้องเป็น-ไม่ใช่)
- [⏰ ค่าปรับ "อัตโนมัติ" ต้องผูกกับ **บิลต้นทาง** ด้วย unique index — และยอดบิลต้องมาจาก `FC.amount` เสมอ](#ค่าปรับ-อัตโนมัติ-ต้องผูกกับ-บิลต้นทาง-ด้วย-unique-index-และยอดบิลต้องมาจาก-fcamount-เสมอ)
- [🚀 `pull_all.sh` ไม่มี `set -e` ⇒ build ล้มแต่ deploy ต่อ — "สำเร็จ" หลอก ๆ ที่ของเก่ายังรัน](#pullallsh-ไม่มี-set--e-build-ล้มแต่-deploy-ต่อ-สำเร็จ-หลอก-ๆ-ที่ของเก่ายังรัน)
- [🧮 unique index บน "บรรทัดของเหตุการณ์" ต้องคีย์ด้วย `line_kind` ใน predicate — 1 บิลมีสิทธิ์มีทั้งบรรทัดเงินสดและบรรทัดเครดิตในครั้งเดียว](#unique-index-บน-บรรทัดของเหตุการณ์-ต้องคีย์ด้วย-linekind-ใน-predicate-1-บิลมีสิทธิ์มีทั้งบรรทัดเงินสดและบรรทัดเครดิตในครั้งเดียว)
- [🔁 `ON CONFLICT` บน partial unique ต้องประกาศ predicate ตรงเป๊ะ — และ `DO UPDATE` ต้องไม่แตะชื่อที่ครูแก้เอง](#on-conflict-บน-partial-unique-ต้องประกาศ-predicate-ตรงเป๊ะ-และ-do-update-ต้องไม่แตะชื่อที่ครูแก้เอง)
- [🧮 จัดสรรเงิน: คิดเป็น "สตางค์จำนวนเต็ม" และเศษจากปัดต้องไปเป็นเครดิต — ห้ามยัดเข้าบิล](#จัดสรรเงิน-คิดเป็น-สตางค์จำนวนเต็ม-และเศษจากปัดต้องไปเป็นเครดิต-ห้ามยัดเข้าบิล)
- [🧾 เอกสารระดับ event: `INSERT … RETURNING` ใช้ alias ไม่ได้ และ idempotency ต้องคีย์ที่ `payment_event_id` ไม่ใช่ `student_payment_id`](#เอกสารระดับ-event-insert-returning-ใช้-alias-ไม่ได้-และ-idempotency-ต้องคีย์ที่-paymenteventid-ไม่ใช่-studentpaymentid)
- [🔒 เมธอดเขียนใหม่ต้องลงทะเบียนใน `_MONEY_PATHS` และยึด `_lock_room_money` — ถ้า RBAC อยู่ใน helper ต้องเพิ่ม helper ใน `_LOCKING_HELPERS`](#เมธอดเขียนใหม่ต้องลงทะเบียนใน-moneypaths-และยึด-lockroommoney-ถ้า-rbac-อยู่ใน-helper-ต้องเพิ่ม-helper-ใน-lockinghelpers)
- [🧾 เทมเพลต v2: dispatch ที่ `_document_context` จุดเดียว + เลย์เอาต์ snapshot ที่ไม่ JOIN บิลสด — และทะเบียนเดิมต้องกรอง `layout_version`](#เทมเพลต-v2-dispatch-ที่-documentcontext-จุดเดียว-เลย์เอาต์-snapshot-ที่ไม่-join-บิลสด-และทะเบียนเดิมต้องกรอง-layoutversion)
- [💸 หน้าจอรับเงิน v2: `idempotency_key` เกิดตอนกดครั้งแรก และพรีวิวที่ช้ากว่าการพิมพ์คือยอดที่ผิด](#หน้าจอรับเงิน-v2-idempotencykey-เกิดตอนกดครั้งแรก-และพรีวิวที่ช้ากว่าการพิมพ์คือยอดที่ผิด)
- [📱 PromptPay QR: CRC16 ต้องคำนวณรวม `"6304"` และ "เลขที่เก็บใน DB" กับ "เลขที่ส่ง API" เป็นคนละรูปแบบ](#promptpay-qr-crc16-ต้องคำนวณรวม-6304-และ-เลขที่เก็บใน-db-กับ-เลขที่ส่ง-api-เป็นคนละรูปแบบ)
- [💳 ฟอร์มแก้ไขข้อมูลที่ API คืนมาแบบ mask: "เว้นว่าง" ต้องละคีย์ ไม่ใช่ส่ง `null`](#ฟอร์มแก้ไขข้อมูลที่-api-คืนมาแบบ-mask-เว้นว่าง-ต้องละคีย์-ไม่ใช่ส่ง-null)
- [🧾 ใบแจ้งหนี้ v2 + ใบรับทราบยอดค้าง: ถ้อยคำบนกระดาษเป็นสัญญา และ `response_model` เติมฟิลด์ให้เอง](#ใบแจ้งหนี้-v2-ใบรับทราบยอดค้าง-ถ้อยคำบนกระดาษเป็นสัญญา-และ-responsemodel-เติมฟิลด์ให้เอง)
- [📥 รับเงินหลายคน: แยก "core ของ event" ออกจาก RBAC โดยไม่ให้เส้นเดิมเปลี่ยนไบต์ + มอนคีย์ปิดแค่ทางเดียว](#รับเงินหลายคน-แยก-core-ของ-event-ออกจาก-rbac-โดยไม่ให้เส้นเดิมเปลี่ยนไบต์-มอนคีย์ปิดแค่ทางเดียว)
- [👜 เงินสดรอส่งมอบ: กระเป๋าคือแถวปกติของ `finance_accounts` — idempotency ต้องพึ่ง journal metadata](#เงินสดรอส่งมอบ-กระเป๋าคือแถวปกติของ-financeaccounts-idempotency-ต้องพึ่ง-journal-metadata)
- [💳 เครดิตต้องเกิดพร้อมใบรับเงิน: `payment_event_id` เขียนตอน INSERT และ `manual+\[\]` = ไม่ปิดบิล](#เครดิตต้องเกิดพร้อมใบรับเงิน-paymenteventid-เขียนตอน-insert-และ-manual-ไม่ปิดบิล)
- [📜 ไทม์ไลน์การเงิน: UNION ต้องมีทั้งสองกิ่งเสมอ + cursor 3 คีย์ `(occurred_at, kind, id)`](#ไทม์ไลน์การเงิน-union-ต้องมีทั้งสองกิ่งเสมอ-cursor-3-คีย์-occurredat-kind-id)
- [💸 ใบสำคัญจ่ายหลายบรรทัด: journal ต้องแยกต่อบรรทัด + PV ต้องมี `idempotency_key` ของตัวเอง](#ใบสำคัญจ่ายหลายบรรทัด-journal-ต้องแยกต่อบรรทัด-pv-ต้องมี-idempotencykey-ของตัวเอง)
- [🧾 เทสต์เอกสาร: shell มีถ้อยคำใน CSS comment — ห้าม assert "ไม่มีคำนั้น" ด้วยข้อความดิบ](#เทสต์เอกสาร-shell-มีถ้อยคำใน-css-comment-ห้าม-assert-ไม่มีคำนั้น-ด้วยข้อความดิบ)
- [✂️ ตารางการเงินที่สร้างก่อน migration ไม่มี `created_at` — อย่าเดาคอลัมน์จากตารางรุ่นใหม่](#ตารางการเงินที่สร้างก่อน-migration-ไม่มี-createdat-อย่าเดาคอลัมน์จากตารางรุ่นใหม่)
- [🧩 FIN-V2 ประกอบครบ: สิ่งที่เห็นได้เฉพาะเมื่อทุก package อยู่ด้วยกัน](#fin-v2-ประกอบครบ-สิ่งที่เห็นได้เฉพาะเมื่อทุก-package-อยู่ด้วยกัน)
- [🖨️ เอกสารสองยุคใช้ shell คนละไฟล์ — เลือกจาก `body_template` และอย่า assert `.doc { padding }` ด้วย substring](#เอกสารสองยุคใช้-shell-คนละไฟล์-เลือกจาก-bodytemplate-และอย่า-assert-doc-padding-ด้วย-substring)
- [🪪 ชื่อบนบิล/เอกสารการเงิน = ชื่อเต็มทางการ (คำนำหน้า + ชื่อ + นามสกุล) ไม่ต่อชื่อเล่น](#ชื่อบนบิลเอกสารการเงิน-ชื่อเต็มทางการ-คำนำหน้า-ชื่อ-นามสกุล-ไม่ต่อชื่อเล่น)
- [🖨️ "เอกสารทุกชนิดใช้ดีไซน์ใหม่" = ผู้ผลิตเอกสารต้องเขียน `layout_version = 2` เอง — ทะเบียนเดิมยังซ่อน layout 2](#เอกสารทุกชนิดใช้ดีไซน์ใหม่-ผู้ผลิตเอกสารต้องเขียน-layoutversion-2-เอง-ทะเบียนเดิมยังซ่อน-layout-2)
- [🏷️ ใบสำคัญจ่ายยุคก่อน P4.1 ไม่มี `lines` — เปลี่ยนดีไซน์ห้ามทำข้อมูลงบ/ช่องทาง/ลายเซ็นหายจากกระดาษ](#ใบสำคัญจ่ายยุคก่อน-p41-ไม่มี-lines-เปลี่ยนดีไซน์ห้ามทำข้อมูลงบช่องทางลายเซ็นหายจากกระดาษ)
- [🧾 รับชำระหนี้ = Dr กระเป๋า / Cr ลูกหนี้ — ลูกหนี้เป็น asset แต่ไม่ใช่กระเป๋า ⇒ ต้องแยกก่อนจัดประเภท "โอนเงิน"](#รับชำระหนี้-dr-กระเป๋า-cr-ลูกหนี้-ลูกหนี้เป็น-asset-แต่ไม่ใช่กระเป๋า-ต้องแยกก่อนจัดประเภท-โอนเงิน)
- [📐 ตาราง 8 คอลัมน์บนกระดาษ A4 ต้อง `table-layout: fixed` — ไม่งั้นกรอบยื่นเลยขอบขวา (ตรวจจาก PDF จริง)](#ตาราง-8-คอลัมน์บนกระดาษ-a4-ต้อง-table-layout-fixed-ไม่งั้นกรอบยื่นเลยขอบขวา-ตรวจจาก-pdf-จริง)
- [💰 เติมยอดอัตโนมัติในแผ่นรับเงินต้องหักเครดิตที่ตัดได้ (`ready_to_apply`) — เติมยอดคงค้างดิบทำให้เกินบิลทันที](#เติมยอดอัตโนมัติในแผ่นรับเงินต้องหักเครดิตที่ตัดได้-readytoapply-เติมยอดคงค้างดิบทำให้เกินบิลทันที)
- [📎 ไฟล์หลักฐานการเงิน (รูป + PDF) — signed URL, atomic write, PDF sanitize/merge และกับดัก `response_model`](#ไฟล์หลักฐานการเงิน-รูป-pdf-signed-url-atomic-write-pdf-sanitizemerge-และกับดัก-responsemodel)
- [🧭 `scrollBehavior` ของ vue-router ไม่ช่วยเมื่อตัวเลื่อนคือ `<main>` — หน้าขาวหลังเปิดเอกสารจากลิสต์ยาว](#scrollbehavior-ของ-vue-router-ไม่ช่วยเมื่อตัวเลื่อนคือ-หน้าขาวหลังเปิดเอกสารจากลิสต์ยาว)
- [🏷️ `displayName()` เติมคำนำหน้าแล้ว — หน้าจอห้ามต่อ `prefix` ซ้ำ ("นายนาย")](#displayname-เติมคำนำหน้าแล้ว-หน้าจอห้ามต่อ-prefix-ซ้ำ-นายนาย)
- [🎯 ทะเบียนเอกสาร: backend ตัดสิน `void_target` — frontend ห้ามเดา endpoint จาก `doc_type`](#ทะเบียนเอกสาร-backend-ตัดสิน-voidtarget-frontend-ห้ามเดา-endpoint-จาก-doctype)
- [💰 ใบแจ้งหนี้รวมยอด/ใบรับทราบ ต้องนับ **ค่าปรับ** ด้วย — predicate ของเอกสารต้องตรงกับยอดที่หน้าจอโชว์](#ใบแจ้งหนี้รวมยอดใบรับทราบ-ต้องนับ-ค่าปรับ-ด้วย-predicate-ของเอกสารต้องตรงกับยอดที่หน้าจอโชว์)
- [📄 ใบรับทราบยอดค้างเกิน 1 หน้า: แบ่งแถวที่ backend (20/หน้า) ไม่ปล่อยให้ Chromium ตัดเอง](#ใบรับทราบยอดค้างเกิน-1-หน้า-แบ่งแถวที่-backend-20หน้า-ไม่ปล่อยให้-chromium-ตัดเอง)

<!-- TOC:END -->

## 🛠 Lessons Learned & Audits

### 📝 [2026-05-16] Initial Project Audit Findings
จากการสำรวจโครงสร้างและกฎของโปรเจกต์ พบจุดที่ต้องระวังและปรับปรุงดังนี้:

1.  **Client No-Database Policy:** 
    *   **Lesson:** ทั้ง Discord Bot และ PHP Web ห้ามต่อ Database โดยตรงเด็ดขาด 
    *   **Finding:** พบว่าใน `readme.md` ของฝั่ง Client ยังมีคำแนะนำการติดตั้ง Database อยู่ ซึ่งอาจทำให้ Developer เข้าใจผิด ต้องยึดการใช้งานผ่าน API API เท่านั้น

2.  **Soft Delete Implementation:**
    *   **Rule:** ข้อมูลสำคัญ (เช่น นักเรียน, การเงิน) ต้องใช้ Soft Delete (`deleted_at`)
    *   **Finding:** พบโค้ดใน `student_service.py` ยังใช้ Hard Delete (`DELETE FROM students ...`) ซึ่งผิดกฎ ต้องเปลี่ยนเป็น Update `deleted_at` แทน

3.  **Code Organization (Backend):**
    *   **Lesson:** `main.py` ควรทำหน้าที่เป็นแค่จุดเริ่มระบบ (Entry Point) ไม่ควรมี SQL DDL (Create Table) เยอะเกินไป
    *   **Finding:** `main.py` รกด้วย Schema SQL ควรแยกออกไปไว้ในไฟล์จัดการ Schema หรือ Service เฉพาะทาง

4.  **Audit Logs Requirement:**
    *   **Rule:** ทุก Action ที่เปลี่ยนข้อมูล (POST, PUT, PATCH, DELETE) ต้องบันทึก `audit_logs` ใน Transaction เดียวกันเสมอ

---
*หมายเหตุ: ทุกครั้งที่แก้บั๊กซับซ้อน หรือเจอ Logic ใหม่ ให้บันทึกเพิ่มลงในไฟล์นี้*

### 🛠️ Auth Service - OAuth Linking Validation & Idempotency Patterns
- **Context/Problem:** Tests for `link_oauth_account` revealed that new edge-case tests failed because:
  - Discord profiles must use the `id` key while Google uses `sub`; using `sub` for Discord caused `KeyError: 'id'`.
  - Duplicate linking with the same provider but a *different* ID was silently allowed (only the same provider+same ID was treated as idempotent).
  - Unknown provider values weren't rejected via `ValidationError`; `ValidationError.from_exception_data()` also required an `error` field in the context, causing `TypeError: ValueError: 'error' required in context`.
- **Root Cause:** The `link_oauth_account` function didn't validate the provider before building the column name, didn't read the current user's existing provider ID (previously it only fetched `id, email, ...` without the provider column), and the `ValidationError` construction used an incorrect Pydantic v2 API.
- **Correct Pattern/Solution:**
  1. Always fetch the provider-specific column for the current user: `curr_user = await conn.fetchrow(f"SELECT id, email, phone_number, birthday, {provider_id_col} FROM users WHERE id = $1", current_user_id)`.
  2. After obtaining the new provider ID, compare it with the current user's existing value; if they differ, raise `ForbiddenError`.
  3. Validate `provider` early by using a sub-model with `Literal["google", "discord"]` instead of manually constructing `ValidationError.from_exception_data()`.
  4. In tests, give Discord the `id` key and Google the `sub` key in the profile dict, because the service expects those exact keys.
- **Date Added:** 2026-08-01

### 🛠️ Auth Test Suite - Patterns for 100% Pass
- **Context/Problem:** All tests in `backend/tests/test_auth.py` are now passing (100%). The main challenge was ensuring OAuth endpoints could be tested without external side effects (Discord/Google API calls, Redis) while still validating the database mutations.
- **Root Cause:** Earlier tests either attempted to call real OAuth providers, missed required fields in test user inserts, or used synchronous fixtures that didn't integrate with `pytest-asyncio`.
- **Correct Pattern/Solution:**
  1. Always use `@pytest.mark.asyncio` and async fixtures (`db_pool`, `client`, `admin_headers`).
  2. Mock every external network call (e.g., `exchange_code_for_token`, `get_discord_user_profile`, `get_google_user_info`) with `AsyncMock` and set proper return values.
  3. Insert users with explicit `google_id` and `discord_id` fields to control provider linking, and verify that provider-specific columns are read correctly.
  4. Use `clean_database` fixture for absolute state isolation; never hardcode IDs or rely on existing rows.
  5. After each HTTP call, query the database directly to assert the mutation (e.g., `users.provider_id` updated, `deleted_at` set).
  6. For RBAC-dependent endpoints, rely on a fixture that mocks the `require_permission` dependency, so permission checks don't depend on real RBAC logic.
- **Date Added:** 2026-08-01

### 🛠️ Class Roadmap Org Chart View - Frontend Implementation
- **Context/Problem:** The Dashboard had a placeholder for "Class Roadmap & Committee" but it was empty; we needed to visualize the classroom's organizational hierarchy (head, vice-heads, committees) as a family-tree style org chart.
- **Root Cause:** No dedicated page existed to display the structure based on each student's `class_role`.
- **Correct Pattern/Solution:**
  1. Created `frontend/src/views/roadmap/RoadmapView.vue` as a new view.
  2. Used `StudentService.getStudents(roomId)` from `frontend/src/services/student.ts` (the same API call used in `frontend/src/views/students/StudentList.vue`) to fetch all students in the current room.
  3. Mapped `class_role` values (from the list available in `frontend/src/views/students/EditStudent.vue`) to Thai labels and icons: `president`, `vice_president`, `secretary`, `vice_academic`, `vice_activity`, `vice_discipline`, `vice_reception`, `vice_pr`, `vice_sanitation`, `treasurer`, and `staff_*` roles.
  4. Built an org-chart tree using pure CSS (no external library) with inline-block nodes and connecting lines via `::before`/`::after` pseudo-elements.
  5. The top node displays the `president`; below it an executive row (รองหัวหน้าห้อง + เลขานุการ/เรขา); then the six vice roles (`vice_academic`…`vice_sanitation`) as level-3 nodes; under each vice node its corresponding `staff_*` members appear as leaf nodes; the `treasurer` is a separate bottom node.
  5a. `noUncheckedIndexedAccess: true` is on: when a template indexes a `Record<string, T>` with a literal key (e.g. `rolesConfig[slot.role].theme`), TypeScript resolves to `T | undefined` → must resolve the config into the computed/map (with a fallback) instead of indexing directly in the template.
  5b. When adding a new department, keep `viceToStaff` in sync (`vice_pr → staff_pr`, `vice_sanitation → staff_sanitation`) and add a matching theme to `getThemeClasses` (slate/cyan/fuchsia/teal) or the card falls back to `blue`.
  6. Added a `RouterLink` from the existing roadmap card in `src/views/Dashboard.vue` pointing to `/roadmap`.
  7. Registered a new `roadmap` route inside the root layout's children list in `frontend/src/router/index.ts`, lazy-loading `RoadmapView.vue`.
  8. Followed frontend rules: used `<script setup lang="ts">`, `ref`/`computed`, `Tailwind`, and `SweetAlert2` for errors; kept the design minimal and white (slate-50 background) with a dark gradient top node to match the existing dashboard.
- **Date Added:** 2026-08-01

### 🛠️ User Onboarding Profile Update - SQL Parameter Order Alignment
- **Context/Problem:** The user onboarding flow needed to accept additional required user fields (nickname, birthday, phone_number, line_id, address parts) beyond the original prefix/first/last name. The frontend needed to fetch these fields via GET /me, and the backend needed to persist them via PATCH /me.
- **Root Cause:** Initial schema did not include these fields; the raw SQL SELECT in `auth_router.py` and the UPDATE in `auth_service.py` only covered three fields, leaving new fields unhandled and causing missing data or misaligned placeholders.
- **Correct Pattern/Solution:** Update the `UserProfileUpdate` Pydantic model to include all required fields (`nickname`, `birthday`, `phone_number`, `line_id`, `address_house_no`, `address_road` optional, `address_sub_district`, `address_district`, `address_province`, `address_post_code`) with constraints; expand the GET /me `SELECT` and PATCH /me `UPDATE` to include these columns in the same order as the SQL placeholders, mapping each `$n` to the corresponding attribute.
- **Date Added:** 2026-08-02

### 🛠️ Frontend Onboarding Guard - Required Profile Fields Enforcement
- **Context/Problem:** The app let authenticated users access protected pages without completing the mandatory nickname/phone onboarding step, causing incomplete profile data in downstream features.
- **Root Cause:** The `isOnboarded` computed property only checked `prefix`, and there was no global navigation guard preventing access to non-onboarding pages when the profile was incomplete.
- **Correct Pattern/Solution:** Extend the auth store with `nickname` and `phoneNumber` refs (initialized via `safeGetItem`), update `isOnboarded` to require both `prefix` and `phoneNumber` to be non-empty after trimming, and parse `nickname`/`phone_number` from the `/api/auth/me` response while persisting them to localStorage. In the router, add `beforeEach` that first checks `isAuthenticated`; when authenticated but not onboarded and the target route is not `onboarding`, redirect to `{ name: 'onboarding' }`; when authenticated and onboarded and the target is `onboarding`, redirect to `{ name: 'lobby' }`. Use route names to avoid loops.
- **Date Added:** 2026-08-02

### 🛠️ Frontend Onboarding Form - Expanded Profile Fields Collection
- **Context/Problem:** The original `Onboarding.vue` only contained inputs for `prefix`, `first_name`, and `last_name`. After the backend started requiring additional profile fields (nickname, birthday, phone_number, line_id, address fields), the UI had no way to collect them, so users were unable to submit a complete profile and downstream features (e.g., contact, address) would fail.
- **Root Cause:** The form's reactive object in `<script setup>` was limited to three keys, and the template lacked controls for the new fields. When `PATCH /auth/me` was called, those additional properties were either `undefined` or missing, causing validation errors on the backend.
- **Correct Pattern/Solution:** Expand the `form` ref to include all required snake_case keys (`prefix`, `first_name`, `last_name`, `nickname`, `birthday`, `phone_number`, `line_id`, `address_house_no`, `address_road`, `address_sub_district`, `address_district`, `address_province`, `address_post_code`). In the template, group fields into three sections using `<h3>` headings styled with `text-sm font-black text-slate-800 border-b border-slate-100 pb-2 mb-4`. Use a responsive two-column grid (`grid grid-cols-1 sm:grid-cols-2 gap-5`) to reduce vertical space. Add `required` to all inputs except `address_road` (ถนน/ซอย) because that field is optional. When submitting, send all properties unchanged in the `api.patch('/api/auth/me', ...)` payload.
- **Date Added:** 2026-08-02

### 🛠️ Frontend Onboarding Form - Pre-fill, Validation, and Payload Refactor
- **Context/Problem:** After expanding the onboarding form with many required fields, the submit logic still used a long `if` condition, the API call mapped each field manually, and pre-fill only covered a few fields. This made the code harder to maintain and risked forgetting new fields when the profile model changed again.
- **Root Cause:** The original implementation duplicated the list of form keys in three places: the reactive object, the validation condition, and the API payload mapping. Any future addition would require changes in all three spots, and the mapping could silently break if field names diverged.
- **Correct Pattern/Solution:** Pre-fill all available properties from the auth store using nullish coalescing (`??`) in `onMounted`. Replace the long validation with a `requiredFields` array and a loop that checks each field's trimmed value, showing `SweetAlert` when any is empty. Send the whole `form.value` object directly to `api.patch('/api/auth/me', form.value)` to eliminate manual mapping. Keep the HTML `required` attribute as a client-side guard, but still validate on submit to avoid relying solely on browser behavior.
- **Date Added:** 2026-08-02

### 🛠️ Frontend Onboarding Form - Dynamic Required Fields & Direct Payload (Implementation Detail)
- **Context/Problem:** The refactored submit still needed to keep the required field list in sync with the form object; the previous approach used a separate hardcoded array which could become outdated.
- **Root Cause:** The required-field list was manually repeated in validation logic, increasing maintenance overhead when new fields are added or removed.
- **Correct Pattern/Solution:** Derive the required fields directly from `form.value` using `Object.keys(form.value).filter(key => key !== 'address_road')`. Check the field is non-empty after trimming with `.every(...)`. Then pass the entire reactive `form.value` to `api.patch('/api/auth/me', form.value)` so future additions automatically flow through without extra mapping. Keep the `required` HTML attributes as a first line of defense but rely on the dynamic check on submit to enforce consistency.
- **Date Added:** 2026-08-02

### 🛠️ Frontend Onboarding Form - Thai Address Autocomplete with `thailand-address`
- **Context/Problem:** When users typed their current Thai address (ตำบล/แขวง, อำเภอ/เขต, จังหวัด, รหัสไปรษณีย์) in the onboarding form, they often entered inconsistent or incomplete data, causing backend validation errors or mismatched address fields. The original inputs were independent fields without any suggestion, forcing users to manually recall exact sub-district/district/province names and zip codes.
- **Root Cause:** The form had four separate text inputs for address parts, and there was no mechanism to look up official postal districts. The frontend had no integration with Thailand's address dataset, so users had to type freeform text, which differs between regions.
- **Correct Pattern/Solution:** Integrate the `thailand-address` npm package (exposes `search(query)` returning objects with `tambon`/`amphoe`/`changwat`/`postcode` or equivalent camelCase keys). In the `<script setup>`, import `search` and define interfaces for both API shapes. Keep a single `addressSuggestions` ref that holds mapped `AddressOption` objects. For each of the four inputs (`address_sub_district`, `address_district`, `address_province`, `address_post_code`), attach `@input` and `@focus` handlers that call `onAddressInput('field')`, and `@blur` to close dropdown (with a slight delay if needed). The dropdown `<ul>` uses `v-if` to show when `isAddressDropdownOpen` and `activeAddressField` matches the current field, and each `<li>` uses `@mousedown.prevent` (so the blur doesn't fire before click) to call `selectAddress(option)`. `selectAddress` populates all four fields from the chosen option, closes the dropdown, and clears `activeAddressField`. Style the dropdown with `absolute z-30 mt-2 w-full bg-white border border-slate-200 shadow-2xl rounded-xl max-h-60 overflow-y-auto`, items with `px-4 py-3 text-sm text-slate-700 hover:bg-slate-50 cursor-pointer border-b border-slate-100 last:border-b-0`. This improves UX while keeping the backend validation expectations.
- **Date Added:** 2026-08-02

### 🛠️ Thai Address Autocomplete - Debounce, Mobile Blur, and Empty-Query Handling
- **Context/Problem:** The autocomplete triggered a search on every keystroke, causing performance lag with larger datasets; mobile interactions could miss dropdown clicks because `blur` unmounted the list before `mousedown` completed; and clearing a field left the dropdown stuck open due to `activeAddressField` not being reset.
- **Root Cause:** No debounce meant expensive search on every input; `@blur` closed the dropdown instantly, racing with touch/click events; `if (!query)` returned without clearing `activeAddressField`, keeping the dropdown visible.
- **Correct Pattern/Solution:** Add a module-level `let searchTimeout: ReturnType<typeof setTimeout> | null = null;`. In `onAddressInput`, keep setting `activeAddressField` and extracting `query` outside the timer; if `query` is empty, set `activeAddressField = null` before returning; otherwise clear any existing timeout and start a 300ms `setTimeout` that performs the search and opens the dropdown. In `closeAddressDropdown`, wrap the closing logic in a 200ms `setTimeout`; ensure selecting an address also clears the timeout, sets the field values synchronously, closes the dropdown, and resets `activeAddressField` to `null`.
- **Date Added:** 2026-08-02

### 🛠️ RBAC Enforcement - Never Comment Out `require_permission` in Services
- **Context/Problem:** The RBAC review found 7 `require_permission(...)` calls commented out inside `services/classroom_sync_service.py` (set_channel, set_notify_time, set_default_schedule, set_override, delete_task, add_daily_note, delete_daily_note). This let any authenticated member of a room change Discord channel/time/schedule/override or delete tasks/notes without permission — a privilege-escalation hole.
- **Root Cause:** The permission checks were written but disabled (likely during debugging), and the router's `except ForbiddenError` handlers stayed in place — so the intent was clearly to enforce them but they were never re-enabled.
- **Correct Pattern/Solution:** Permission checks belong **inside the service** (not the router), on every mutation. The routers already had the `ForbiddenError → 403` mapping; re-enabling the `require_permission` calls in the service made the RBAC effective again without any router change. **Rule:** never commit a commented-out `require_permission`; if a permission is not yet ready, remove the dead code rather than leaving it as a comment.
- **Date Added:** 2026-08-03

### 🛠️ RBAC - Read Transparency vs Write: `require_member` for Finance GET
- **Context/Problem:** Finance GET endpoints (summary, accounts, transactions, collections, categories, debtors, student debts) had **no RBAC at all**, so any authenticated user could read another room's financial data by guessing `room_id`/`server_id`. But requiring `MANAGE_FINANCE` for reads would break the product requirement that "finance should be transparent to room members."
- **Root Cause:** The `require_permission` granular model is write-focused (MANAGE_*), and the read endpoints were never given any authorization check — they assumed any caller was fine.
- **Correct Pattern/Solution:** Add a `require_member(conn, room_id, user_id)` helper in `core/rbac.py` that checks the user is an **active student in that specific room** (`students` row with `status='active'`, `deleted_at IS NULL`; SUPER_ADMIN bypass). Use it on **read-only** endpoints where transparency is desired, keeping `require_permission("MANAGE_FINANCE")` for **mutations**. This prevents cross-room data leaks while preserving the "everyone in the room can see" requirement. **Also:** every read endpoint must `except ForbiddenError` → 403 in the router, otherwise the check silently fails into a 500.
- **Date Added:** 2026-08-03

### 🛠️ Room Creation - Frontend-Primary, Bot as Optional Adapter
- **Context/Problem:** `POST /api/classroom/setup` (used by the Discord bot's `/setup`) could create rooms arbitrarily — no RBAC. The project direction is that **room creation belongs to the web app** (`POST /api/classroom/create` → `RoomManagementService.create_room`), with the bot as an optional integration that links a Discord server to an existing room.
- **Root Cause:** `setup_room` had two modes: with `server_id` (upsert a room bound to a Discord server) and without (create a bare room). The create-bare-room mode was an unauthenticated path that duplicated the web flow.
- **Correct Pattern/Solution:** `setup_room` now requires `server_id`, and it no longer creates new rooms:
  1. If the `server_id` is already bound → update only the room name.
  2. Otherwise, look up a room by `room_name` that was created via the web (has `server_id IS NULL`), and bind `server_id` to it.
  3. Raise `ValueError` (→ 400) if no `server_id` or no matching web-created room.
  This keeps Discord-server↔room linking working for the bot while forcing the primary creation path through the authenticated web flow.
- **Date Added:** 2026-08-03

### 🛠️ Schema Audit Trap - `rooms` Table Has NO `updated_at` Column
- **Context/Problem:** While adding PoC regression tests for the `setup_room` change, `UPDATE rooms SET server_id = $1, updated_at = CURRENT_TIMESTAMP` raised `asyncpg.exceptions.UndefinedColumnError: column "updated_at" of relation "rooms" does not exist`.
- **Root Cause:** The `rooms` table (defined in `core/init_db.py`) only has `server_id, room_code, room_name, announcement_channel_id, notify_time, owner_id, deleted_at` — **no `updated_at`**. The original `setup_room` used `ON CONFLICT ... DO UPDATE` which doesn't touch `updated_at`, so this was only exposed once a manual `UPDATE` was written.
- **Correct Pattern/Solution:** Before writing an `UPDATE ... SET ... updated_at = CURRENT_TIMESTAMP`, verify the target table actually has an `updated_at` column in `core/init_db.py`. Tables like `users`, `students`, `tasks` do; `rooms` does **not**. The fix removed `updated_at` from the `setup_room` UPDATE. **Rule:** when touching raw SQL against a table, check `init_db.py`'s DDL first — several tables in this project lack `updated_at`.
- **Date Added:** 2026-08-03

### 🛠️ `users` Table Has NO `discord_username` Column - Sync Discord Endpoint Was Always Broken
- **Context/Problem:** Writing `test_student.py` tests for `StudentService.sync_discord_account` surfaced `asyncpg.exceptions.UndefinedColumnError: column "discord_username" of relation "users" does not exist` on a successful-path test. The service runs `UPDATE users SET discord_id = $1, discord_username = $2` but the schema has no such column, so `POST /students/discord/sync` could never succeed.
- **Root Cause:** `core/init_db.py` defines the `users` table with `discord_id` but only `username` (no `discord_username`). The router (`student_router.py`) reads the `X-Discord-Username` header and passes it down, but the column was never added to the DDL — a latent mismatch between the service's SQL and the schema.
- **Correct Pattern/Solution:** Add `discord_username TEXT` to the `users` table definition in `core/init_db.py`. Because `init_db` runs `CREATE TABLE IF NOT EXISTS`, the column addition is applied on every fresh test DB; for an existing deployed DB you'd need an `ALTER TABLE ... ADD COLUMN IF NOT EXISTS discord_username TEXT;` migration step. **Rule:** when a service `UPDATE`s a column, confirm the column exists in `init_db.py` — grep the whole repo for the column name (`grep -rn "<col>" core/init_db.py services routers models`).
- **Date Added:** 2026-08-03

### 🛠️ get_audit_logs - SELECT อ้างคอลัมน์ schema เก่า (user_name/detail) ที่ไม่มีอยู่จริง
- **Context/Problem:** เขียน `test_get_audit_logs_returns_recent_logs` เรียก `GET /api/classroom/{id}/logs` แล้วเจอ `asyncpg.exceptions.UndefinedColumnError: column "user_name" does not exist` — `get_audit_logs` (classroom_sync_service.py) SELECT `user_name, action, detail` จากตาราง `audit_logs` ซึ่ง schema จริงมีแค่ `actor_identifier, endpoint_or_command, ...` → endpoint นี้พัง 500 เสมอ ตั้งแต่ schema ถูกย้ายมาใช้ AuditLogger
- **Root Cause:** ตาราง `audit_logs` ถูก rework เป็นโครงสร้างใหม่ (trace_id, actor_identifier, endpoint_or_command) แต่ `get_audit_logs` ยังเขียนอ้างคอลัมน์เก่า `user_name`/`detail` ที่เคยมีในตาราง legacy (`core/audit.py` ก็เป็น dead code ที่ INSERT คอลัมน์เดียวกัน และไม่มีใครเรียกใช้)
- **Correct Pattern/Solution:** เปลี่ยน SELECT ให้ใช้คอลัมน์จริง + alias ให้เข้ากับ contract เดิมที่ bot ใช้ (`actor_identifier AS user_name`, `endpoint_or_command AS detail`) → bot (`view_logs` cog) อ่าน `log['user_name']`/`log['detail']` ได้ต่อทันทีโดยไม่ต้องแก้ข้ามเลเยอร์ **Rule:** ก่อน fix error "column does not exist" ให้เช็ค `init_db.py` ว่าตารางมีคอลัมน์อะไรจริง แล้ว grep หา legacy helper ที่ INSERT คอลัมน์เดียวกัน
- **Date Added:** 2026-08-03

### 🛠️ get_daily_summary - query ไร้ `deleted_at IS NULL` → ข้อมูล soft-delete ยังโผล่
- **Context/Problem:** เขียน `test_get_daily_summary_excludes_deleted_daily_note` (ลบ note แล้วเช็คว่า summary ต้องไม่แสดง `bring`) พบว่า summary ยังคืน `ของเก่า` ทั้งที่ `daily_notes.deleted_at` ถูก set แล้ว
- **Root Cause:** `get_daily_summary` query `default_schedules`, `schedule_overrides`, `daily_notes` โดยไม่มี `deleted_at IS NULL` — 3 ตารางนี้มีคอลัมน์ `deleted_at` แต่ service ละเลย → ข้อมูลที่ soft-delete ไปแล้วยังโผล่ในสรุปรายวัน
- **Correct Pattern/Solution:** เพิ่ม `AND deleted_at IS NULL` ให้ทั้ง 3 query ใน `get_daily_summary` สอดคล้องกับกฎ soft delete ของโปรเจกต์ **Rule:** ทุกครั้งที่ SELECT ตารางที่มี `deleted_at` ให้กรอง `deleted_at IS NULL` ไว้เสมอ — grep ไฟล์ service ทั้งหมดเพื่อหาจุดที่ลืม
- **Date Added:** 2026-08-03

### 🛠️ asyncpg JSONB Returns `str` or `list` Depending on Version
- **Context/Problem:** In `test_update_student_admin_can_update_permissions`, asserting `sorted(row["permissions"]) == ["EXPORT_STUDENTS", "MANAGE_STUDENTS"]` failed because asyncpg returned the JSONB value as a **string** (`'["EXPORT_STUDENTS", "MANAGE_STUDENTS"]'`) instead of a Python list, depending on the Postgres/asyncpg version.
- **Root Cause:** asyncpg's JSONB codec returns `str` on some versions/builds and a native `list` on others, so comparing directly against a list is version-dependent and flaky.
- **Correct Pattern/Solution:** Normalize before comparing: `raw = row["permissions"]; perms = json.loads(raw) if isinstance(raw, str) else raw; assert sorted(perms) == [...]`. This mirrors the defensive `_parse_permissions` helper already used inside `student_service.py`.
- **Date Added:** 2026-08-03

### 🛠️ Classroom Task Mutations Missed Soft-Delete Guards — work on "deleted" tasks
- **Context/Problem:** While expanding `test_classroom_sync_extended.py`, tests exposed that `mark_task_done` / `edit_task` could still mutate a task whose `deleted_at` was set. `add_task` also sent Redis notifications for tasks added to a soft-deleted room, and `add_daily_note` / `set_default_schedule` / `set_override` did `DELETE ... WHERE deleted_at IS NULL` before re-INSERT, so an add→soft-delete→add cycle accumulated duplicate rows (active + zombie soft-deleted).
- **Root Cause:** `mark_task_done`'s `SELECT` and `UPDATE` had no `AND deleted_at IS NULL`; `edit_task` likewise; `add_task` didn't verify the room was alive before INSERT + notify; the delete-then-insert UPSERTs only removed non-deleted rows, leaving soft-deleted zombies behind.
- **Correct Pattern/Solution:**
  1. Every task mutation that should only touch live rows gets `AND deleted_at IS NULL` on both the `SELECT` (for old_values) and the `UPDATE`/`RETURNING`.
  2. `add_task` fetches the room with `AND deleted_at IS NULL` first; if absent → `RoomNotFoundError`, no INSERT, no Redis notify.
  3. The delete-then-insert UPSERTs (default_schedules, schedule_overrides, daily_notes) now `DELETE ... WHERE room_id=$1 AND key=$2` **without** the `deleted_at IS NULL` filter, so the new INSERT always leaves exactly one row.
- **Date Added:** 2026-08-04

### 🛠️ AuditLogger Fallback Can Mask the Real Exception (FK violation on phantom room_id)
- **Context/Problem:** `test_get_room_data_nonexistent_raises_roomnotfound` failed with `ForeignKeyViolationError: key (room_id)=(999999) is not present in table "rooms"` — the *real* `RoomNotFoundError` was being swallowed.
- **Root Cause:** Every `except Exception` block writes a `status="failed"` audit log to `audit_logs.room_id`, which is an FK to `rooms`. When the method itself raised `RoomNotFoundError` (room doesn't exist), the fallback log tried to insert with that phantom `room_id` → FK violation, overriding the original 404 into a 500.
- **Correct Pattern/Solution:** In the fallback handler, null out the FK when the failure is a "not found": `safe_room_id = None if isinstance(e, RoomNotFoundError) else room_id`. Apply to every method that can raise `RoomNotFoundError` inside its try block (get_room_data, set_channel, set_notify_time, add_task). **Rule:** the audit fallback must not reference a row that doesn't exist.
- **Date Added:** 2026-08-04

### 🛠️ Read RPC → `require_member` Design: Where It Is NOT Safe to Add
- **Context/Problem:** The RBAC hardening pass added `require_member` to classroom read/write RPCs. But the daily-notification **loop** (`bot_discord/cogs/classroom_cmd.py:78,93`) calls `GET /{server_id}/summary` with `X-Discord-Id` = the **bot's own user id** (`self.bot.user.id`), which is NOT a member of any room.
- **Root Cause:** `get_daily_summary` is a cross-layer RPC: used both by the bot-loop (system identity, no user) and by user slash commands (`/today`, `/tomorrow`). Its router has no `get_current_user`, and the bot-loop has no per-room membership.
- **Correct Pattern/Solution:** **Do NOT add `require_member` to `get_daily_summary`.** `get_rooms_to_notify` is likewise system-only, so it gets no membership check either. When hardening read RPCs, audit every caller (bot loops, schedulers, slash commands) before adding a check.
- **⚠️ แก้ไข 2026-09-23 — ข้อสรุปเดิมของหัวข้อนี้ผิด และเป็นเหตุให้เกิดช่องโหว่จริง:** เวอร์ชันก่อนหน้าของหัวข้อนี้เขียนว่า *"this read stays transparent at the RPC layer"* — ประโยคนั้นถูกอ่านเป็น "ไม่ต้องใส่อะไรเลย" ทั้งที่เจตนาคือ "ไม่ต้องใส่ `require_member`" ผลคือ `GET /{target_id}/summary` กลายเป็น **route เดียวจาก 106 ตัวที่ไม่มี auth dependency ใด ๆ** ยืนยันด้วยการยิงจริงว่าได้ข้อมูลจริงของโรงเรียนตอบ 200 ทั้ง production และ staging โดยไม่ต้องส่ง credential และ enumerate `target_id` เก็บได้ทั้งโรงเรียน
- **Rule ที่ถูกต้อง:** "system RPC" ≠ "ไม่ต้องมี auth" — มันหมายถึง **`verify_api_key` ไม่ใช่ `require_member`/`get_current_user`** ดูตัวอย่างที่ถูกต้องในไฟล์เดียวกัน: `get_rooms_to_notify` และ `get_birthday_celebrants` ใช้ `api_key: str = Depends(verify_api_key)` ครบทั้งคู่ บอทส่ง `X-API-Key` ให้ทุกคำขออยู่แล้วใน `api_client.init_session` จึงไม่ต้องแก้อะไรฝั่งบอทเลย
- **Date Added:** 2026-08-04 (แก้ไข 2026-09-23)

### 🛠️ ลำดับ dependency ของ FastAPI สร้าง Enumeration Oracle ได้ — วาง auth ไว้ก่อนเสมอ
- **Context/Problem:** ตอนเติม `verify_api_key` ให้ `GET /{target_id}/summary` ถ้าวาง parameter ไว้ **หลัง** `room_id: int = Depends(resolve_target_to_room_id)` จะได้พฤติกรรมนี้ — target_id ที่มีอยู่จริง → **401**, target_id ที่ไม่มี → **404** ⇒ ผู้โจมตีที่ไม่มี credential เลยแยกออกได้ว่าห้องไหนมีอยู่จริง แล้วไล่เก็บทีละห้อง (ตรงกับที่เห็นใน log จริงของเทสต์: `GET /api/classroom/6/summary → 200` คู่กับ `GET /api/classroom/2418485/summary → 404`)
- **Root Cause:** FastAPI resolve dependency ตาม **ลำดับที่ประกาศใน signature** — `resolve_target_to_room_id` แตะ DB ก่อน จึง raise `RoomNotFoundError` (404) ทันก่อนที่ `verify_api_key` จะได้ทำงาน ตัว auth เลยไม่ได้เป็นประตูด่านแรกจริง
- **Correct Pattern/Solution:** วาง parameter ที่เป็น auth (`Depends(verify_api_key)`, `Depends(get_current_user)`) **ก่อน** parameter ที่แตะ DB หรือ resolve ข้อมูลเสมอ
  ```python
  async def get_daily_summary(
      request: Request,
      target_date: date,
      api_key: str = Depends(verify_api_key),        # ← auth ก่อน
      room_id: int = Depends(resolve_target_to_room_id),  # ← ค่อยแตะ DB
      pool: asyncpg.Pool = Depends(get_db_pool),
  ):
  ```
  **Rule:** endpoint ที่มี auth + resolve target ต้องมีเทสต์ที่ยิง **target_id ที่ไม่มีอยู่จริงโดยไม่ส่ง credential** แล้วคาดหวัง 401 (ไม่ใช่ 404) — ถ้าได้ 404 แปลว่าลำดับ dependency กลับกัน และมี oracle ให้ enumerate ดูตัวอย่างที่ `tests/test_daily_summary_auth.py::test_summary_nonexistent_target_returns_401_not_404`
- **Date Added:** 2026-09-23

### 🔍 เทสต์ที่เรียก service ตรง ๆ ไม่ผ่าน HTTP layer จะจับ auth ที่หายไปไม่ได้เลย
- **Context/Problem:** ช่องโหว่ข้อ C1 (`/summary` ไม่มี auth) อยู่บน production โดยที่ชุดเทสต์ **1,065 ตัวเขียวทั้งหมด** — เพราะเทสต์ของ `get_daily_summary` ทั้ง 6 ตัวใน `test_classroom_sync.py` และ `test_classroom_sync_extended.py` เรียก `ClassroomService.get_daily_summary(pool, ...)` ตรง ๆ ซึ่งข้ามชั้น HTTP ไปเลย dependency ของ route จึงไม่เคยถูกตรวจ
- **Root Cause:** เทสต์ระดับ service พิสูจน์ได้แค่ "business logic ถูก" ไม่สามารถพิสูจน์ได้ว่า "route ถูกป้องกัน" — สองเรื่องนี้คนละชั้นกัน และเทสต์ที่ครอบคลุมชั้นล่างก็ไม่บอกอะไรเกี่ยวกับชั้นบน
- **Correct Pattern/Solution:** endpoint ที่มี auth ทุกตัวต้องมีเทสต์ยิงผ่าน `client` (HTTP) **อย่างน้อยหนึ่งตัว** ควบคู่กับเทสต์ระดับ service ที่มีอยู่ — และทางที่ดีกว่าคือเทสต์ที่ enumerate **ทุก** route แล้ว assert 401/403 โดยมี allowlist สำหรับ route public (ดู `tests/test_route_auth_audit.py`) **Rule:** ความเขียวของชุดเทสต์ไม่ได้แปลว่าระบบปลอดภัย มันแปลว่า*สิ่งที่เทสต์ครอบคลุม*ปลอดภัย — ถ้ามีชั้นที่ไม่มีเทสต์ ชั้นนั้นก็ไม่มีด่าน
- **Date Added:** 2026-09-23

### 🛠️ Flaky Summary Test — `datetime.now()` UTC vs `THAI_TZ` Midnight Rollover
- **Context/Problem:** `test_get_daily_summary_combines_schedule_and_tasks` in `test_classroom_sync.py` failed with `days_left == -1` only during 00:00–06:59 Bangkok time.
- **Root Cause:** The test computed "today" with `datetime.now().date()` (UTC) while the service uses `datetime.now(THAI_TZ).date()` (Asia/Bangkok). Between UTC midnight and 07:00 Bangkok time, the two dates differ by a day, so a task due "today" in Bangkok looks 1 day overdue from UTC.
- **Correct Pattern/Solution:** Always compute test "today" with the same `THAI_TZ` as the service (`from services.classroom_sync_service import THAI_TZ`). **Rule:** any test that compares against "today" in a service that uses `THAI_TZ` must use `datetime.now(THAI_TZ).date()`, never bare `datetime.now()`.
- **Date Added:** 2026-08-04

### 🛠️ Finance transfer_money — โอนเงินข้ามห้องได้ (cross-room money leak) ตรวจไม่เจอปลายทาง
- **Context/Problem:** เขียน `test_transfer_from_account_not_in_room_raises` (โอนจากบัญชีต่างห้อง) แล้วเจอว่าโอนไปบัญชีต่างห้อง **ไม่ error** — `transfer_money` เช็คความถูกต้องของ `from_account_id` เท่านั้น ไม่ได้เช็ค `to_account_id` ว่าเป็นของห้องเดียวกัน → เงินรั่วไปอีกห้องได้
- **Root Cause:** ใน `finance_service.py` `transfer_money` validate เฉพาะ `from_account_id` (`SELECT balance ... WHERE id=$1 AND room_id=$2`) แล้ว `UPDATE balance = balance - $1` ฝั่งต้นทาง แต่บัญชีปลายทาง (`to_account_id`) ไม่ถูกตรวจ → `UPDATE balance = balance + $1` ไปบวกยอดให้บัญชีคนละห้อง
- **Correct Pattern/Solution:** หลัง validate ต้นทาง ต้องเช็คปลายทางก่อนทำ transaction เสมอ: `if not await conn.fetchval("SELECT 1 FROM finance_accounts WHERE id = $1 AND room_id = $2", req.to_account_id, target_room_id): raise RoomNotFoundError("ไม่พบบัญชีปลายทาง")`. **Rule:** ทุก multi-table mutation ที่รับ `*_account_id`/`*_id` ต้อง validate ว่า entity ทุกตัวอยู่ใน `target_room_id` เดียวกันก่อน (same-pattern จุดเดียวกับ `add_transaction` ที่เช็คทั้ง account+category)
- **Date Added:** 2026-08-04

### 🛠️ Finance confirm_payment — ไม่มี RBAC + รับ overpay ได้ (สองจุดที่ต้อง flag)
- **Context/Problem:** เขียน `test_plain_member_cannot_confirm_payment_mutation_via_transactions` ตั้งใจเช็คว่า member ธรรมดาต้องโดน ForbiddenError แต่ **ผ่าน** — เพราะ `confirm_payment` ไม่มีพารามิเตอร์ `user_id` เลย ไม่มี `require_permission` อยู่ด้านใน และ router (`finance_router.py`) ก็ไม่ส่ง `user_id` ให้ (ทุก mutation ตัวอื่นส่ง `user_id=user_ctx["user_id"]` แต่ตัวนี้ไม่มี) ส่วน `test_confirm_payment_overpay_allowed_documents_current_behavior` เจอว่า current_paid 600 + paid_amount 500 = 1100 เกินยอดจริง 1000 แต่ระบบยังรับและ mark paid
- **Root Cause:** 1) `confirm_payment` ถูกออกแบบให้ bot/web โทรผ่านก็ได้ จึงไม่ได้ส่ง actor `user_id` ลงไป → ไม่มีชั้น RBAC 2) ตรวจแค่ `if current_paid >= total_amount: raise` (จ่ายครบแล้ว) แต่ไม่ตรวจ `paid_amount` เกินยอดที่เหลือ
- **Correct Pattern/Solution:** สองจุดนี้เป็น **pending fix** — test เอกสารพฤติกรรมปัจจุบันไว้แล้ว (`# ⚠️ document BUG`) เพื่อให้ regression เปลี่ยนชัดเจนเมื่อแก้จริง: 1) ต้องเพิ่ม `user_id` param + `require_permission(conn, room_id, user_id, "MANAGE_FINANCE")` ให้ `confirm_payment` ทั้ง service และ router 2) ต้องเช็ค `if req.paid_amount > total_amount - current_paid: raise ValueError` (ห้ามรับเกิน) **Rule:** mutation endpoint ที่รับได้ทั้ง bot+web ต้องมี path RBAC ให้ครบทั้งสองทางเสมอ
- **Date Added:** 2026-08-04

### 🛠️ Finance service: asyncpg ปฏิเสธ `str` ใส่คอลัมน์ TIMESTAMP — ต้องใช้ datetime object
- **Context/Problem:** `test_get_transactions_pagination` ส่ง `f"2026-01-0{i} 10:00:00"` (string) ไปที่ `UPDATE finance_transactions SET created_at = $2` แล้วเจอ `asyncpg.exceptions.DataError: invalid input for query argument $2: ... (expected a datetime.date or datetime.datetime instance, got 'str')`
- **Root Cause:** asyncpg เป็น codec แบบ strict — ต่างจาก psycopg2 ตรงที่ถ้าคอลัมน์เป็น TIMESTAMP และ parameter เป็น str จะไม่แปลงให้เอง ทั้งที่ `date`/`datetime` Python เป็น codec native
- **Correct Pattern/Solution:** ใน test ที่จะ `UPDATE`/`INSERT` คอลัมน์เวลาที่ parameterized ต้องส่ง `datetime(2026, 1, i, 10, 0, 0)` object เสมอ ห้ามส่ง string (แต่ส่ง `date` object ไปคอลัมน์ DATE ได้ และเขียน literal วันที่ใน SQL string ได้) **Rule:** ถ้า asyncpg ขึ้น `DataError ... expected a datetime.date or datetime.datetime instance` ให้เปลี่ยน str → `datetime` object ใน test ไม่ใช่แก้ SQL
- **Date Added:** 2026-08-04

### 🛠️ TaskStatus.ALL — enum มีค่า "all" แต่ service ยัง `WHERE status=$2` → Web ดูงานเสร็จไม่ได้
- **Context/Problem:** หน้า Web `/tasks` (TaskList.vue) มีแท็บ filter `pending/done/all` แต่แท็บ "เสร็จแล้ว" กลับว่างเปล่าเสมอ เพราะ `TaskService.getAllTasks` เรียก `GET /tasks` โดยไม่ส่ง `status` → ตก default `pending` จึงได้แค่งานยังไม่เสร็จ `TaskStatus.ALL = "all"` มีอยู่ใน schema อยู่แล้ว (หมายเหตุว่า "ใช้ในหน้า Web") แต่ service ยัง `WHERE status = $2` ตรง ๆ ทำให้ส่ง `all` มาก็ได้ 0 แถว (ไม่มีงานไหน status = 'all')
- **Root Cause:** `ClassroomService.get_tasks` สร้าง SQL แบบ fix `status = $2` โดยไม่รู้จัก special value `all` — enum เพิ่มค่าให้แล้วแต่ backend query ยังไม่ support → "ดึงงานทั้งหมด" ทำไม่ได้ทั้งจาก frontend และ API ตรง ๆ
- **Correct Pattern/Solution:** branch ใน `get_tasks`: ถ้า `status == "all"` ให้ drop `status = $2` ออกจาก WHERE (ยังเก็บ `deleted_at IS NULL` + `ORDER BY due_date ASC`) ส่วน `pending/done` ยังกรองเหมือนเดิม → bot (ส่ง pending/done) ไม่กระทบ, Web ส่ง `status=all` แล้ว filter ฝั่ง client เอง **Rule:** เวลาเพิ่ม special value ให้ Enum/query ที่มี default filter (เช่น status, type) ต้องตรวจ service layer ด้วยว่า SELECT อ่านค่านั้นแล้วได้ผลถูกต้อง — enum กับ query ต้องอัปเดตพร้อมกัน
- **Date Added:** 2026-08-04

### 🛠️ Finance — `DECIMAL` column กลับมาเป็น `decimal.Decimal` แต่ Pydantic ส่ง `float` → เปรียบเทียบ `Decimal < float` พัง (เทส edge case จับได้ 5 จุด)
- **Context/Problem:** เทส `test_finance_edge_cases.py` จับได้ว่าหลายจุดใน `finance_service.py` เปรียบเทียบ balance/amount ที่เป็น `Decimal` (อ่านจาก DB) กับ `float` (มาจาก Pydantic request) โดยตรง: `add_transaction` (`current_balance < req.amount`), `transfer_money` (`current_balance < req.amount`), `revert_transaction` (`curr_bal < t['amount']`), `update_collection` (`req.amount != current_data['amount']`). ผลคือ `Decimal('0.1') < 0.1 = True` → เงินพอแต่ระบบห้ามตัดเงิน/ห้ามโอน/ห้าม revert ทั้งที่ยอดเท่ากัน; และ `Decimal('1000.1') != 1000.1 = True` → เปลี่ยนค่า amount เท่าเดิมก็ถูกห้าม (ถ้ามีการจ่ายแล้ว)
- **Root Cause:** `finance_accounts.balance` / `fee_collections.amount` / `finance_transactions.amount` เป็น `DECIMAL` ใน DB → asyncpg คืนเป็น `decimal.Decimal`; Pydantic schema ประกาศเป็น `float` → client ส่ง `0.1`, `1000.1` มาเป็น float binary ที่มี error propagation → `Decimal(0.1) < 0.1` (Decimal ใช้ค่าเทียบตรงตามค่าทศนิยม) ต่างจาก `Decimal(0.1) < Decimal('0.1')`
- **Correct Pattern/Solution:** ทุกจุดที่เปรียบเทียบเงิน ต้อง cast `float()` ทั้งสองฝั่งก่อนเสมอ (`float(current_balance) < float(req.amount)`), **ไม่ใช้ `Decimal(str(...))`** เพราะ production เก็บเงินผ่าน float param → asyncpg บันทึก binary noise (`Decimal('0.1000000000000000055...')`) เข้า numeric → `Decimal(str(0.1))` = `Decimal('0.1')` ≠ ของจริง → ยัง block ผิดอยู่ แต่ `float()` จะลบ noise ให้เท่ากับค่าที่มนุษย์เห็น ถูกต้องทั้งกรณี clean และ noisy. **Rule:** ทุกการเปรียบเทียบ `<`, `>`, `!=` ระหว่างค่าจาก DB (Decimal) กับค่าจาก client (float) ใน finance module ต้อง cast `float()` ก่อนเสมอ — อย่าเทียบข้าม type ตรง ๆ และอย่าใช้ `Decimal(str(...))` เพราะไม่ลบ binary noise ที่ asyncpg เก็บจาก float param. เทสที่จับบั๊กนี้: `test_add_expense_allowed_when_decimal_balance_1_1_amount_1_1` / `test_transfer_exact_balance_decimal_vs_float` / `test_revert_income_allowed_when_balance_decimal_equal_amount` / `test_update_collection_same_amount_not_treated_as_change`
- **Date Added:** 2026-08-04

### 🛠️ Finance — `add_student_to_collection` ไม่เช็ค `students.status='active'` → เพิ่ม pending/left student เข้าแคมเปญเก็บเงินได้
- **Context/Problem:** เทส `test_add_pending_student_to_collection_is_blocked` / `test_add_left_student_to_collection_is_blocked` จับได้ว่า `add_student_to_collection` ตรวจแค่ว่า student เป็นของห้อง (`SELECT id FROM students WHERE id=$1 AND room_id=$2`) โดยไม่เช็ค `status='active'` → สมาชิกที่ยังรออนุมัติ (pending) หรือลาออก (left) ถูกเพิ่มเข้ารายการเรียกเก็บเงินได้ทั้งที่ไม่มีสิทธิ์โดนเก็บ
- **Root Cause:** query ที่เช็ค student หลงเหลือ `AND status = 'active'` จาก pattern เดียวกันของ `create_fee_collection` ที่ filter active ถูกต้อง (ใน `create_fee_collection` L364 มี `status = 'active'`) แต่ `add_student_to_collection` L829 ลืมใส่
- **Correct Pattern/Solution:** แก้ query เป็น `SELECT id FROM students WHERE id = $1 AND room_id = $2 AND status = 'active'` (เหมือนจุดที่ถูกต้องใน `create_fee_collection`). **Rule:** ทุก function ที่ "เพิ่ม student เข้า entity ระดับห้อง" (student_payments, tasks, ฯลฯ) ต้องเช็ค `students.status = 'active'` + `deleted_at IS NULL` ด้วยเสมอ — อย่าลอก query จากที่อื่นโดยไม่เทียบเงื่อนไข status
- **Date Added:** 2026-08-04

### 🛠️ Finance — `delete_account` hard-delete โดยไม่เช็ค `finance_transactions` → ประวัติรายรับ/รายจ่ายที่ผูกบัญชีโดน `ON DELETE SET NULL` (ประวัติหาย)
- **Context/Problem:** เทส `test_delete_account_with_history_orphans_transaction_histories` จับได้ว่า `delete_account` ตรวจแค่ `balance > 0` กับ `student_payments.paid_to_account_id` แต่ไม่ตรวจ `finance_transactions.account_id` → บัญชีที่ balance=0 มี transaction history ถูก hard-delete ได้ → `finance_transactions.account_id` โดน FK `ON DELETE SET NULL` → ประวัติธุรกรรมเก่าทั้งหมดของบัญชีนั้นกลายเป็น NULL (ตามลิงก์ account ไม่ได้)
- **Root Cause:** `finance_accounts.id` ถูกอ้างอิงจาก `finance_transactions.account_id` (`ON DELETE SET NULL`) แต่ `delete_account` ไม่ query ว่า `EXISTS(SELECT 1 FROM finance_transactions WHERE account_id = $1)` เหมือน `delete_category` ที่เช็ค `finance_transactions.category_id` ไว้แล้ว → เหลือช่องโหว่คนละจุด
- **Correct Pattern/Solution:** เพิ่ม guard ใน `delete_account` ก่อน hard-delete: `if await conn.fetchval("SELECT 1 FROM finance_transactions WHERE account_id = $1 LIMIT 1", account_id): raise ValueError("ไม่สามารถลบบัญชีได้ เนื่องจากมีประวัติธุรกรรมผูกกับบัญชีนี้!")` (หรือ soft-delete `finance_accounts` แทน). **Rule:** FK ที่เป็น `ON DELETE SET NULL` ทุกตัว (account_id, category_id, student_payment_id) ต้องมี guard ใน function ลบของ parent ก่อนเสมอ — เขียนเทสที่ verify ว่า child row ไม่ถูก NULL-ify หลัง delete
- **Date Added:** 2026-08-04

### 🛠️ Finance — `confirm_payment` รับเงินแคมเปญที่ `status='closed'` ได้ + `get_summary(month)` ที่ไม่มี `year` ทำ params เลื่อน (SQL 500)
- **Context/Problem:** สอง bug ที่เทส `test_confirm_payment_on_closed_collection_should_be_blocked` และ `test_get_summary_with_month_but_no_year` จับได้: 1) `confirm_payment` join `fee_collections FC` ตรวจแค่ `FC.room_id` ไม่ได้เช็ค `FC.status='active'` → แคมเปญปิดแล้วยังรับเงินต่อ (จ่ายเข้ากระเป๋า + mark paid) 2) `get_summary` รับ `month` กับ `year` เป็น `Optional[int]` — ถ้า client ส่ง `month` โดยไม่มี `year` จะเข้า branch `if month and year` → สร้าง SQL ใช้ `$2,$3` แต่ `params` มีแค่ `[room_id, month]` → `asyncpg UndefinedParameterError` (500)
- **Root Cause:** 1) confirm_payment ไม่ filter `FC.status` ใน join query 2) logic `if month and year` ตีความ "มีทั้งคู่" แต่ถ้ามีแค่ตัวเดียว เงื่อนไขเป็น False → เข้า fallback `current_month` แต่ `params` ไม่ถูก append จนครบตาม branch ที่ใช้
- **Correct Pattern/Solution:** 1) เพิ่ม `AND FC.status = 'active'` ใน query ของ `confirm_payment` (ปิดแคมเปญแล้วห้ามรับเงิน) 2) แก้ `get_summary` ให้ validate: ถ้ามี `month` หรือ `year` ตัวเดียว → `raise ValueError("ต้องระบุทั้ง month และ year")` หรือ ใช้ทั้งสองพร้อมกันเสมอ. **Rule:** ทุก endpoint ที่รับคู่ params แบบ "ใช้ด้วยกัน" (เช่น month/year, start/end date) ต้อง validate ว่าให้ครบคู่ หรือ fallback อย่างชัดเจน — และ mutation ที่ operate กับ entity ที่มี status (active/closed) ต้อง filter status ใน query ด้วยเสมอ
- **Date Added:** 2026-08-04

### 🛠️ Finance Excel Export — รวมขาโอนเงินก่อนเขียนไฟล์ + placeholder เริ่มที่ $2 + timestamp ต้องเป็น datetime
- **Context/Problem:** สร้าง `POST /{target_id}/finance/export` (FinanceService.export_transactions_excel) เพื่อดึงประวัติการเงินของห้องเป็น .xlsx สวยงาม พบ 3 กับดักระหว่างทาง: 1) การโอนเงินระหว่างบัญชีสร้าง 2 รายการ (ขาออก+ขาเข้า) → ถ้าใส่ Excel ตรง ๆ รายรับ/รายจ่าย "เกินจริง" (เงินแค่ย้ายบัญชีในห้อง ไม่ได้ออกนอกห้อง) 2) `WHERE T.room_id = $1 ...` แล้วต่อ `AND ... >= $2` → ถ้า helper คืนแค่ SQL string แต่ไม่คืน params จะโดน `asyncpg.InterfaceError: the server expects 3 arguments, 1 was passed` 3) test ที่ `UPDATE finance_transactions SET created_at = '2026-02-10 10:00:00'` (string) โดน asyncpg ปฏิเสธ + อีกจุดที่ `await conn.execute` อยู่นอก `async with pool.acquire() as conn:` → `connection has been released back to the pool`
- **Root Cause:** 1) `transfer_money` ออกแบบให้สร้าง 2 ขา (expense จากบัญชีต้นทาง + income เข้าบัญชีปลายทาง) ผูก `transfer_group_id` เดียวกัน — export ต้อง consolidate ก่อน 2) helper แยก SQL กับ params ออกจากกัน 3) ตามกฎ asyncpg strict codec และ async context manager
- **Correct Pattern/Solution:**
  1. **Consolidate ขาโอน:** ใน `_consolidate_transfers` จับคู่ `transfer_group_id` เดียวกันเป็น 1 แถว โดยเลือก "ขาต้นทาง" (`transaction_type == 'expense'`) เป็นตัวแทนกลุ่ม → account_name ชี้ถูกบัญชี, ตัวเลขรายรับ/รายจ่ายสะท้อนเงินจริง ใช้ regex `re.sub(r'^(โอนออก:|รับโอน:)\s*', '', desc)` ตัดคำนำหน้าซ้ำ
  2. **Helper ต้องคืน (where_sql, params, label) ครบ:** placeholder ใน query หลักเริ่มที่ `$1` (room_id) → helper คืน clause ที่เริ่ม `$2` และคืน list params ไป `fetch(sql, room_id, *params)` เสมอ อย่าแยก SQL กับค่าออกจากกัน
  3. **Test timestamp:** ส่ง `datetime(...)` object (ตาม lessons เดิม) และทำ `UPDATE` ภายใน `async with db_pool.acquire()` ให้เรียบร้อยก่อนออกจาก block
  4. **ยอดคงเหลือรายบัญชี** ควรดึงจาก `finance_accounts.balance` จริง (รวม seed/เปิดบัญชี) ไม่ใช่คำนวณจากรายการในงวดเท่านั้น — ไม่งั้นบัญชีที่เปิดก่อนหน้างวดจะโชว์ 0 ผิด
- **Date Added:** 2026-08-04

### 🛠️ Room create_room — seed หมวดหมู่/บัญชีค่าเริ่มต้นให้ห้องใหม่
- **Context/Problem:** หลังสร้างห้องใหม่ ระบบการเงิน (finance) ยังว่างเปล่า — admin ต้องไปสร้างหมวดหมู่รายรับ/รายจ่ายและกระเป๋าเงินเองทุกห้องซ้ำ ๆ
- **Correct Pattern/Solution:** เพิ่ม `DEFAULT_INCOME_CATEGORIES` / `DEFAULT_EXPENSE_CATEGORIES` / `DEFAULT_FINANCE_ACCOUNTS` ไว้ใน `services/finance_service.py` (เป็น source of truth ชื่อ+emoji ตามความต้องการของครู) แล้วใน `RoomManagementService.create_room` (`services/room_service.py`) หลัง INSERT ห้อง + president student ให้ `executemany` INSERT หมวดหมู่ (income + expense) และบัญชีเงินสด 2 บัญชี **ภายใน transaction เดียวกัน** พร้อม audit log `FINANCE_SEED` (ไม่ต้องมี `user_id`/`entity_id` ซับซ้อน — แค่ log ว่าระบบ seed อะไรให้ห้องไหน). **Rule:** `room_service` import ค่าคงที่จาก `finance_service` ได้ (ไม่เกิด circular import เพราะ finance_service ไม่ import กลับ) แต่ให้วาง "ของ seed" ไว้ฝั่ง finance module เพื่อให้เวลารายชื่อเปลี่ยน อยู่ใกล้ ๆ กันกับ business logic เดิม. **ข้อสำคัญ:** ห้ามไป seed ใน `join_room`/`init_db` — เดี๋ยวห้องเก่าที่สร้างไปแล้วจะถูกเติมของโดยไม่ได้ตั้งใจ; test `test_create_room_seeds_default_finance_categories_and_accounts` (ผ่าน create_room → มีครบ) + `test_join_room_does_not_seed_finance_data` (join → 0 แถว) + `test_raw_inserted_room_starts_without_finance_seed` (INSERT ตรง → 0 แถว) ยืนยันขอบเขตนี้
- **Date Added:** 2026-08-04

### 🛠️ Finance Phase 4 — Time-Based Routing ระหว่าง Single-Entry กับ Double-Entry (Strangler Fig)
- **Context/Problem:** ระบบย้ายจากการเงินแบบเดี่ยว (finance_transactions) ไปเป็นบัญชีคู่ (journal_entries/journal_lines) ผ่าน dual-write (Phase 3) แต่ยังอ่านจากตารางเก่าอยู่ ต้องเริ่มอ่านจากระบบใหม่สำหรับข้อมูลหลังวันที่ตัด (cutoff) โดยไม่ทำ frontend พัง และไม่ให้ยอดเบิ้ล/ตกหล่นช่วงที่ข้อมูลมีในตารางเก่าเท่านั้น
- **Root Cause:** ข้อมูลก่อน 2026-09-01 (วันที่ตั้งยอดยกมา) มีอยู่ใน finance_transactions เท่านั้น — journal อ่านหลัง cutoff ไม่มีข้อมูลเก่า → ถ้า route ผิดยุคจะได้ข้อมูลหายทั้งที่ DB ยังมี
- **Correct Pattern/Solution:**
  1. **Router pattern 3 ทาง (ตัดสินจากขอบเขตของช่วง ไม่ใช่แค่จุดเริ่ม):** `get_transactions` / `export_transactions_excel` เทียบกับ `CUTOFF_DATE`:
     - ทั้งช่วงก่อนเส้นตัด (`end_date < CUTOFF_DATE`) → `_*_legacy`
     - เริ่มที่/หลังเส้นตัด (`start_date >= CUTOFF_DATE`) → `_*_v2` (journal 100%)
     - **"ทั้งหมด" (ไม่กรองช่วง) / คร่อมเส้น / ปลายเปิด → `_*_merged`**: อ่าน legacy เฉพาะ `DATE(created_at) <= วันก่อน 1 ก.ย.` + journal เฉพาะ `DATE(transaction_date) >= 1 ก.ย.` แล้วรวมเรียงตามเวลา — normalize tz ก่อน sort ผ่าน `_naive_thai_dt` (legacy naive ↔ journal aware) → **ไม่เบิ้ล** เพราะ dual-write เขียน timestamp เดียวกันทั้ง 2 ตาราง; legacy อ่านเฉพาะข้อมูลก่อนวันที่ตัดเท่านั้น
     `get_summary` เป็นรายเดือน → คาบเส้นไม่ได้ (เดือนก่อนเส้น = legacy, เดือนที่เส้นขึ้นไป = v2)
  2. **split worker → fetcher ไร้ pagination:** `_get_transactions_legacy`/`_v2` แยก fetch ทั้งชุด (`_fetch_legacy_items`/`_fetch_v2_items`) แล้ว slice ที่ Python (`total_count = len(items)`); `_get_transactions_merged` เรียก worker ทั้งคู่กับ sub-window (`cap/floor` ที่เส้น) แล้ว re-slice — ตัวเลข/การเรียงของเดิมไม่เปลี่ยน
  3. **การแปล Dr/Cr กลับเป็น schema เดิม (TransactionResponse):** group journal_lines ตาม journal_entry_id → classify ตาม combination: income (asset Dr + revenue Cr), expense (asset Cr + expense Dr), transfer (asset 2 บัญชี Dr+Cr), opening_balance → income (ยอด = asset Dr) และไม่นับขา equity
  4. **⚠️ id ของ TransactionResponse ต้องเป็น int:** journal_entry.id เป็น UUID → frontend ใช้ `id` เป็น Vue key + เรียก `revert_transaction` (ค้นจาก finance_transactions.id) → สังเคราะห์ int จาก `metadata['legacy_transaction_id']` (หรือ `transfer_group_id`); ถ้าไม่มี (opening_balance) ใช้ค่าลบจาก hash ของ UUID (เป็น id ที่ revert ไม่ได้จริงตามธรรมชาติ)
  5. **ยอดยกมาไม่นับเป็นรายได้:** `_get_summary_v2` / `get_income_statement` ต้อง `JE.reference_type <> 'opening_balance'` ในส่วนรายได้/รายจ่ายของงวด แต่ **Net Worth (asset) ต้องรวม** ยอดยกมาเสมอ
  6. **Excel v2:** ใช้ `_get_transactions_v2` (limit ใหญ่) → `_format_v2_rows` → `_build_finance_workbook` เดิม; ยอดคงเหลือรายบัญชีคำนวณจาก Net Balance ของ ledger สินทรัพย์ (`SUM(debit−credit)`) ไม่ใช่ finance_accounts.balance
  7. **Helper `_ExportPeriodView`** ใช้ส่ง month/year/start_date/end_date เข้า `_resolve_export_period` (เดิมรับ req object) ให้ `_legacy` export variant ใช้ของเดิมได้
  8. **งบการเงิน (income statement / trial balance / export สมุดรายวัน) เป็น journal-native → [CLAMP]:** ถ้าช่วงเริ่มก่อน 1 ก.ย. ให้ดัน start ขึ้นเป็น 1 ก.ย. (helper `_clamp_to_cutoff`) + แจ้ง note ไทยในผลลัพธ์ (`_CLAMP_START_NOTE`); ทั้งช่วงก่อนเส้น → คืนว่าง/ศูนย์ + note (`_CLAMP_EMPTY_NOTE`) — **ไม่เอา legacy มาทำงบบัญชีคู่** เพราะ legacy ไม่มีแยกหมวด Dr/Cr
  9. **ปิดรอยรั่วฝั่งเขียน (หลังวันที่ตัดต้องพึ่งบัญชีคู่ 100%):** (A) `_confirm_single_payment` **ห้าม `pass` ข้าม dual-write** — ถ้าหา revenue ledger ไม่เจอ ให้ `_find_or_create_default_income_category` สร้างหมวด '📥 เก็บเงินห้องปกติ' + revenue ledger ให้อัตโนมัติ (ไม่งั้น "legacy ได้เงิน แต่ journal ไม่มีบิล" → ยอดเบี้ยว); (B) `revert_transaction` **freeze รายการก่อน 1 ก.ย.**: ถ้า `created_at < CUTOFF_DATE` (รวม transfer group) → `ValueError` → 400 ข้อความ "ไม่สามารถยกเลิกรายการก่อนขึ้นระบบบัญชีคู่ได้ ให้ใช้วิธีบันทึกรายจ่ายปรับปรุงยอดแทน" (guard ก่อนแตะ balance ปลอดภัย)
- **Tests:** `test_finance_v2_read.py` — router 3 ทาง (ก่อน→legacy, หลัง→v2, **no-filter/คร่อม→merge + ไม่เบิ้ล + boundary 31 ส.ค.–1 ก.ย.**), classify income/expense/transfer/opening_balance, summary v2, export v2 + merged, **clamp** income statement/trial balance, RBAC 403; `test_finance.py`/`test_finance_export.py`/`test_finance_journal_export.py` เพิ่มเทส export merge 2 ยุค + Fix A (auto-provision) + Fix B (freeze revert, service+HTTP 400)
- **Date Added:** 2026-08-05

### 🛠️ Backend Full-Audit Pass (2026-08-05) — RBAC, IDOR, dead code, debt
- **Context/Problem:** อ่าน backend ทั้งหมดแบบละเอียด (core/services/routers/models) แล้วเจอ 7 จุดบั๊ก/เทคนิคอลเด็บบ์
- **Findings & Fixes:**
  1. **`confirm_payment` ไม่มี RBAC + รับ overpay:** ไม่มี `user_id` param ไม่มี `require_permission` (router ก็ไม่ส่ง user_id) → member ธรรมดารับเงินได้; และไม่เช็ค `paid_amount > total - current_paid` → จ่ายเกินยอดได้ แก้โดยเพิ่ม `user_id` param (optional เพื่อไม่พัง bot path) + `require_permission(..., "MANAGE_FINANCE")` + guard overpay `if req.paid_amount > total_amount - current_paid: raise ValueError`
  2. **`sync_discord_account` เป็น IDOR:** ใครก็ผูก Discord ID ของตัวเองทับ student ของเพื่อน (ส่ง room_code+student_no) ได้ แก้โดยเพิ่ม `actor_user_id` param + guard `actor_user_id == user_id` (หรือ Super Admin) ก่อนผูก
  3. **`get_summary` router จับ error ไม่ครบ:** service raise `ValueError` (month ไม่มี year) แต่ router จับแค่ RoomNotFoundError/ForbiddenError → 500 แก้โดยเพิ่ม `except ValueError → 400`
  4. **Dead code:** `core/audit.py` (log_action INSERT คอลัมน์ user_name/detail ที่ไม่มีใน schema ใหม่ — legacy เดิม) และ `core/utils.py` (resolve_room_id ไม่มีใครใช้) → ลบทั้งคู่ (git rm)
  5. **`main.py` shutdown `await asyncio.sleep(3)`:** delay การปิด 3 วิ โดยไม่มีเหตุผล → ลบ + ลบ unused import
  6. **`student_router.get_target` default `target_type="server"`:** ต่างจาก finance/classroom router ที่ default `"room"` → ใครลืมส่ง ?target_type จะไป resolve ผิดเป็น server_id แก้เป็น default `"room"`
  7. **`add_transaction` ไม่เช็ค `deleted_at`** ของ account/category (soft-delete แล้วยังใช้ได้) → เพิ่ม `AND deleted_at IS NULL`; **router ใช้ `AccountCreate`/`CategoryCreate` แทน `AccountUpdate`/`CategoryUpdate`** สำหรับ PATCH → เปลี่ยนเป็น schema ที่ถูกต้อง (field เหมือนกัน ไม่กระทบ frontend)
  8. **`transfer_money` ไม่เช็ค `deleted_at`** ของบัญชีต้นทาง/ปลายทาง (โอนเข้ากระเป๋า soft-delete ได้) → เพิ่ม `AND deleted_at IS NULL` ให้ทั้ง 2 query (ต้นทาง FOR UPDATE + ปลายทาง)
  9. **`GET /logs` / `/students/{no}/status` / `/discord/sync` ไม่มี `response_model`** (ผิดกฎ backend รอบ router ต้องบังคับทุกครั้ง) → เพิ่ม `AuditLogResponse` (ใหม่ใน schema) สำหรับ `/logs`, `SuccessResponse` สำหรับอีก 2 ตัว
- **Tests:** อัปเดต `test_confirm_payment_overpay_allowed_documents_current_behavior` → `test_confirm_payment_overpay_now_blocked` (expect ValueError + no mutation), `test_plain_member_cannot_confirm_payment_mutation_via_transactions` → ตอนนี้ expect ForbiddenError (ส่ง user_id=member), เพิ่ม `test_sync_discord_account_actor_mismatch_raises_forbidden`
- **Rule:** (1) ทุก mutation ที่รับได้ทั้ง bot+web ต้องมี RBAC ให้ครบทั้งสองทาง — ใช้ pattern `user_id: Optional[int] = None` + router ส่งเสมอ (2) ทุก "ผูก identity" ต้อง verify ว่า actor เป็นเจ้าของ target ก่อน (IDOR) (3) Router ที่ service raise ValueError ต้องมี `except ValueError → 400` เสมอ (4) เช็ค schema จริงใน `init_db.py` ก่อนเขียน UPDATE/SELECT — อย่าใช้ legacy column (5) ก่อนลบไฟล์ ให้ grep ทั้ง repo ยืนยันไม่มีใครใช้
- **Date Added:** 2026-08-05

### 🛠️ Redis Pub/Sub — Backend กับ Bot ต้องชี้ Redis instance เดียวกัน (compose override แค่ฝั่งเดียว = ฟังไม่เห็น)
- **Context/Problem:** ฟีเจอร์ "ประกาศจากเว็บไป Discord" (CUSTOM_MESSAGE) ไม่ทำงาน — bot ไม่เคยรับ event จาก Redis เลยแม้ backend log ว่า publish สำเร็จ
- **Root Cause:** `docker-compose.app.yml` override `REDIS_URL=redis://${ENV_NAME}_infra_redis:6379/0` ให้ **เฉพาะ backend** ส่วน bot_discord ไม่อ่าน override นั้น → ตกไปใช้ default ฮาร์ดโค้ด `redis://staging_infra_redis:6379/0` ใน `bot_discord/core/config.py` → backend publish กับ bot subscribe อยู่คนละ instance (หรือ instance ที่ไม่มี) → ข้ามกันตลอด. ส่วน `.env.example` เคยมีบรรทัด `REDIS_URL: str = "redis://..."` (คัด syntax Python ติดมา) ซึ่ง compose อ่านไม่รู้เรื่อง → เงียบ ๆ
- **Correct Pattern/Solution:**
  1. `docker-compose.app.yml`: เพิ่ม `environment: - REDIS_URL=redis://${ENV_NAME}_infra_redis:6379/0` ให้ `bot_discord` ด้วย (คัดจาก backend) → สองฝั่งชี้ instance เดียวกันเสมอ
  2. `backend/core/config.py`: เอา default ออกจาก `REDIS_URL` (บังคับให้ต้องระบุ) — ถ้าเผลอ default ผิด instance บอทจะเงียบตลอด ควรพังเร็ว
  3. `bot_discord/core/config.py`: อ่านจาก env ก่อน ถ้าไม่มี fallback ตาม convention `${ENV_NAME}_infra_redis` (local dev → 127.0.0.1) + validate format (กัน `str =` ติดมา)
  4. `docker-compose.test.yml`: ต้องเติม `REDIS_URL` ให้ test_runner ด้วย (หลังทำให้เป็น required)
  5. `redis_listener.py`: ห่อ `process_event` ใน try/except ต่อ event — เดิม event เดียว error → หลุด subscription ทั้งหมด
- **Rule:** ก่อนเพิ่ม/แก้ฟีเจอร์ที่ใช้ Redis pub/sub ให้ grep `REDIS_URL` ทั้ง `docker-compose*.yml`, `backend/core/config.py`, `bot_discord/core/config.py`, `.env*` และเช็คว่า **ทุก consumer/producer ชี้ instance เดียวกัน** (โดยเฉพาะเมื่อมี env override ใน compose — ต้อง override ให้ครบทุก service ที่ใช้)
- **Date Added:** 2026-08-06

### 🛠️ Web→Discord ประกาศ — action endpoint (service-layer) + RBAC `MANAGE_CLASSROOM_SETTINGS`
- **Context/Problem:** ฟีเจอร์ใหม่ของเว็บ: พิมพ์ข้อความแล้วกดส่งให้ประกาศใน Discord (event `CUSTOM_MESSAGE`) ต้องมี endpoint ใน backend + publish ผ่าน Redis
- **Correct Pattern/Solution:**
  1. `backend/models/action_schemas.py`: `CustomMessageRequest` (title, message, user_name) + `CustomMessageResponse`
  2. `backend/services/action_service.py`: เพิ่ม `ActionService.send_custom_message(pool, room_id, ...)` — เช็คห้อง `deleted_at IS NULL` + `require_permission(..., "MANAGE_CLASSROOM_SETTINGS")` (ประกาศ @everyone ทั้งห้อง → ต้องเป็นผู้มีสิทธิ์) + audit log `entity_type="MESSAGE"` ใน transaction เดียวกัน แล้ว publish `CUSTOM_MESSAGE` ถ้ามี `server_id`
  3. `backend/routers/action_router.py`: thin HTTP layer — `POST /api/classroom/{target_id}/messages` รับได้ทั้ง `target_type=room` (web) และ `target_type=server` (bot, X-API-Key) map `RoomNotFoundError→404`, `ForbiddenError→403`
  4. `backend/main.py`: mount `action_router` ด้วย `prefix="/api/classroom"` tags `["Actions"]`
  5. **ข้อควรระวัง:** ห้องที่ยังไม่มี `server_id` (สร้างผ่านเว็บ ยังไม่ผูก Discord) → service ยัง publish ไม่ได้ (ไม่มีปลายทาง) — endpoint ตอบ success แต่ไม่ publish; เทสต้องสร้างห้อง **พร้อม server_id** ถึงจะ `assert_awaited_once`
- **Rule:** endpoint ใหม่ที่ web+bot ใช้ทั้งคู่ ต้อง (1) ทำ RBAC ใน service (ไม่ใช่ router) (2) router จับ `ForbiddenError→403`, `RoomNotFoundError→404` (3) มี `response_model` เสมอ (4) test ผ่านทั้ง JWT web path และ X-API-Key bot path (5) mock `ActionService.notify_custom_message` เพื่อไม่แตะ Redis จริง
- **Date Added:** 2026-08-06

### 🛠️ GET /{target_id} — แก้ด้วย `get_current_user_or_bot` (bot system identity ผ่าน, web ยังเข้ม)
- **Context/Problem:** หลัง column-switch แล้ว production ยัง 404 — เพราะ 404 เกิดจาก `get_current_user` (auth) ก่อน resolve server_id ด้วยซ้ำ: bot ส่ง `X-Discord-Id = self.bot.user.id` (bot application) ที่ไม่มีใน `users` table → 404
- **Correct Pattern/Solution:** เพิ่ม dependency `get_current_user_or_bot` ใน `core/dependencies.py`:
  1. Bot path (X-API-Key ถูก + X-Discord-Id เป็นตัวเลข) → หา `users.discord_id` ถ้าเจอ → `{"user_id": id, "is_bot_system": False}`; ถ้าไม่เจอ (bot application) → `{"user_id": None, "is_bot_system": True}` (**ไม่ 404**)
  2. Web path (JWT) → เหมือน `get_current_user` เดิม
  3. Route `get_room_data` ใช้ dependency นี้ + `user_id=None if is_bot_system` → ข้าม require_member
  4. **Security:** bot ที่เป็น user จริงแต่ไม่ใช่สมาชิก → ยังโดน require_member → 403 (ไม่เปิดช่องว่าง)
- **Rule:** system RPC ที่บอท application ต้องเรียก อย่าใช้ `get_current_user` ตรง ๆ (มัน 404 เมื่อ bot id ไม่มีใน users) — ใช้ `get_current_user_or_bot`; อย่าเปลี่ยน `get_current_user` เดิม (มี 51 จุดใช้ `user_ctx["user_id"]` ที่พังถ้า None)
- **Date Added:** 2026-08-07

### 🛠️ GET /{target_id} (get_room_data) — สลับคอลัมน์ WHERE ใน query ตรง ๆ แทน resolve แยก (กัน 404 งง ๆ)
- **Context/Problem:** บอทเรียก `GET /api/classroom/<server_id>?target_type=server` เพื่อหา `announcement_channel_id` — เดิมการ resolve อยู่ที่ `resolve_target_to_room_id` dependency (query แยกก่อน แล้ว service query `WHERE id=$1` อีกที) ทำให้ 404 มาจาก query แยก ไม่เห็นภาพ และสับสนว่าเป็น data หรือ code
- **Correct Pattern/Solution:** โยก column-switch เข้า `ClassroomService.get_room_data` ตรง ๆ:
  1. service รับ `target_id` + `target_type` → `where_column = "server_id" if target_type == "server" else "id"` → `SELECT ... FROM rooms WHERE {where_column} = $1 AND deleted_at IS NULL`
  2. `room_id = room["id"]` ใช้สำหรับ audit log + `require_member`
  3. router อ่าน `target_id: int = Path(...)` + `target_type: Literal["server","room"] = Query("room")` ตรง ๆ (ไม่ผ่าน resolve dependency) และ **จับ `RoomNotFoundError→404`** เอง (เดิม 404 มาจาก dependency ตอนนี้ service เป็นคน raise)
  4. ใหญ่ integer (Discord snowflake 19 หลัก) ยังเป็น `int` ได้ (Python int ไม่จำกัดความยาว, BIGINT รับถึง 2^63-1) — ไม่ต้องเป็น str
  5. fallback audit log: ค้น room_id ด้วย `WHERE id = $1 OR server_id = $1` (เผื่อ target เป็น server_id) แล้วใช้ `safe_room_id` กัน FK violation ตอน log failed
- **Rule:** ถ้า endpoint ไหน resolve target ผ่าน dependency + query แยก แล้วเกิด 404 มืด ๆ → ให้สลับคอลัมน์ใน service query ตรง ๆ และให้ router จับ domain exception เอง (ไม่ใช่ dependency); ตรวจ `deleted_at IS NULL` เสมอ; response schema ต้องมี `id` + `announcement_channel_id` ครบ contract ที่ bot ใช้
- **Date Added:** 2026-08-06

### 🛠️ GET /{target_id} (get_room_data) — 404 จริง ๆ มาจาก `get_current_user` ว่าบอท identity ไม่มีใน users ไม่ใช่ server_id query
- **Context/Problem:** Production ยังเห็น `GET /api/classroom/<server_id>?target_type=server → 404` ทั้งที่ publish CUSTOM_MESSAGE สำเร็จ (อ่าน server_id จากห้องได้) — หลังแก้ column-switch แล้วก็ยัง 404 → สงสัยว่าสลับคอลัมน์ผิด แต่จริง ๆ แล้วบัคอยู่ชั้น auth
- **Root Cause:** FastAPI resolve **ทุก dependency ก่อน** เข้า handler — `get_room_data` route มี `Depends(get_current_user)` ซึ่ง bot path ทำ `SELECT id FROM users WHERE discord_id = $1` (X-Discord-Id = `self.bot.user.id`) ถ้าไม่มีแถว → `raise HTTPException(404, "ไม่พบบัญชีผู้ใช้ที่ผูกกับ Discord ID นี้")` — บอท application ไม่เคยถูก insert ใน users table → **404 เกิดก่อน resolve server_id ด้วยซ้ำ**
- **พิสูจน์ด้วยเทส:** `test_bot_unregistered_identity_404` (bot id ไม่มีใน users → 404 แม้ server_id ถูก) vs `test_bot_registered_identity_200` (insert bot id ใน users → 200) — ผ่านทั้งคู่
- **Correct Pattern/Solution:** endpoint ที่บอทใช้เป็น **system RPC** (หา announcement_channel, ส่งประกาศ) ต้องไม่ต้องผ่าน `get_current_user` แบบเดียวกับมนุษย์ — ใช้ `verify_api_key` (เช็ค X-API-Key อย่างเดียว) แทน หรือให้ bot path ข้าม user lookup ไป resolve target ตรง ๆ
- **Rule:** เมื่อบอทส่ง `X-Discord-Id = self.bot.user.id` (bot application) อย่าให้ endpoint ต้องหา `users.discord_id` — ไม่งั้น 404 ที่ auth ก่อนเสมอ; ถ้า endpoint ควรเป็น system RPC ให้ใช้ `verify_api_key` แทน `get_current_user` และเช็ค `docs/skills.md` เรื่อง "Read RPC → require_member Design: Where It Is NOT Safe to Add"
- **Date Added:** 2026-08-06

### 🛠️ Discord Notifications — `mention` + `category` ใน payload (แยก @everyone vs แจ้งเฉยๆ)
- **Context/Problem:** ต้องการให้ทุกความเคลื่อนไหวแจ้งเตือน Discord โดยมี "หัวข้อหมวดหมู่" วางก่อน embed และแยกว่า event ไหนควร `@everyone` (เช่น มีงานใหม่, ประกาศ, แคมเปญเก็บเงิน) กับ event ไหนแค่แจ้งเฉยๆ (เช่น ส่งงาน, รายรับ-จ่าย, จ่ายเงิน, สมาชิกใหม่)
- **Correct Pattern/Solution:**
  1. `ActionService._publish` รับ `mention: bool = False` + `category: str` → ใส่ลง payload ทุก event; `notify_*` แต่ละตัวกำหนดค่าเอง (NEW_TASK → mention=True, TASK_DONE → mention=False, ...)
  2. Bot `BotActionService._build_content(data, fallback)` → `"{category} @everyone"` ถ้า `mention` จริง, ไม่งั้น `"{category}"` → ส่งเป็น `content=` ก่อน embed
  3. ระบบที่ควรแจ้ง (มี ActionService publish): งาน (NEW_TASK/TASK_DONE), โน้ต (NEW_NOTE), ประกาศ (CUSTOM_MESSAGE), การเงิน (FINANCE_TRANSACTION/FINANCE_PAYMENT/FINANCE_COLLECTION), สมาชิก (NEW_STUDENT)
  4. การเงิน: `add_transaction` → notify_new_finance (income/expense, ไม่ @everyone แต่โชว์ความโปร่งใส), `confirm_payment` → notify_payment_confirmed, `create_fee_collection` → notify_new_collection (@everyone)
  5. สมาชิก: `add_student` → notify_new_student (ไม่ @everyone)
- **Rule:** ตอน publish ต้อง fetch `server_id` ของห้องจาก DB (ห้องที่ยังไม่ผูก Discord → server_id None → ข้าม publish); publish หลัง commit transaction; bot ใช้ `_build_content` เป็นจุดเดียวที่ตัดสินใจ content prefix เพื่อให้ทุก event สอดคล้อง
- **Date Added:** 2026-08-07

### 🛠️ Student Excel Export — openpyxl 2 แผ่น (สรุป + รายชื่อ) + วันเกิดแบบไทย พ.ศ.
- **Context/Problem:** `StudentService.export_students_excel` เดิมใช้ pandas `to_excel` — หัวตารางเป็นชื่อ field ภาษาอังกฤษ, ไม่มีรูปแบบ (สี/Freeze/ความกว้าง), `birthday` หลุดออกมาเป็น `datetime.date` ดิบ → ไฟล์ไม่เหมาะนำไปใช้งานจริง ผู้ใช้ต้องการไฟล์แบบ 2 แผ่นสวยงามพร้อมวันเกิดแบบ "25 กรกฎาคม 2553"
- **Root Cause:** pandas write path คุม per-cell style ได้จำกัด และ backend ไม่มี Thai label/role/status/month mapping (labels อยู่ฝั่ง frontend เท่านั้น)
- **Correct Pattern/Solution:**
  1. สร้าง workbook ด้วย openpyxl ตรง ๆ (`Workbook`, `PatternFill`, `Font`, `Alignment`, `get_column_letter`) เลียนแบบ `finance_service._build_finance_workbook`
  2. วันเกิดแบบไทย: `f"{d.day} {THAI_MONTH_NAMES[d.month - 1]} {d.year + 543}"` + tuple 12 ชื่อเดือนไทย; ถ้าเป็น `datetime` ต้อง `.date()` ก่อนเสมอ
  3. รักษาลำดับคอลัมน์ตามที่ผู้ใช้ส่งมา: iter ตาม list `fields` ทั้งตอนเขียน header และทุก data row — อย่าพึ่ง dict ordering
  4. แยกคีย์ภายใน (`_status`, `_completion_percent`) ไว้ใน processed row dict สำหรับ Sheet สรุป — ตอนเขียน Sheet "รายชื่อ" ให้ iter แค่ `fields` เท่านั้น คีย์ `_` จะไม่หลุดลงไฟล์
  5. Style: `HEADER_FILL = PatternFill("solid", fgColor="1D4ED8")`, ฟอนต์หัวขาว bold, `freeze_panes = "A2"`, `sheet_view.showGridLines = False`, `column_dimensions[get_column_letter(i)].width`, สลับสีแถวคู่ `F8FAFC`
  6. แปลงค่า: `birthday`→พ.ศ., `class_role`/`status`→ไทย ผ่าน dict map ที่ backend เป็นเจ้าของเอง (ห้าม import จาก frontend); กัน `fields` ซ้ำด้วย `seen` set รักษาลำดับ
- **Rule:** การ export ที่ต้องการ styling ใช้ openpyxl ตรง ๆ แทน pandas; คอลัมน์ที่ user เลือกลำดับเองต้องเขียนตาม `fields` order; ค่าที่เป็น enum (role/status) ควรแปลเป็นไทยใน backend ไม่ใช่ส่ง raw key
- **Date Added:** 2026-08-07

### 🛠️ rooms รองรับห้องแฮปปี้เบิร์ดเดย์ + ห้องแจ้งเตือนงานเล็กๆน้อยๆ (mini-channels)
- **Context/Problem:** ต้องการแยกช่อง Discord สำหรับ (1) คำอวยพรวันเกิด (2) การแจ้งเตือนระดับ "สแปม" (ส่งงาน, รายรับ/จ่าย, จ่ายเงิน, สมาชิกใหม่) ออกจากห้องแจ้งเตือนหลัก — ป้องกันห้องหลักรก และอยากให้บอทอวยพรวันเกิดอัตโนมัติทุกเช้า
- **Correct Pattern/Solution:**
  1. **Schema:** เพิ่ม `rooms.birthday_channel_id` + `rooms.minor_notify_channel_id` (BIGINT NULL) ใน `init_db.py` ทั้งใน `CREATE TABLE` และในส่วน Extra Alterations (`ALTER TABLE ... ADD COLUMN IF NOT EXISTS`) — ห้องที่ deploy ไปแล้วจะได้คอลัมน์ตอนรีสตาร์ทโดยไม่ต้อง migrate แยก
  2. **set_channel รองรับ channel_type:** `ChannelSetRequest.channel_type` (default `"announcement"`) → `ClassroomService.set_channel` ใช้ `CHANNEL_TYPE_COLUMNS` whitelist dict โยงชื่อ → คอลัมน์ (`announcement/birthday/minor`) แล้วแทรกชื่อคอลัมน์จาก whitelist ลง SQL (กัน SQL injection — ห้ามใช้ชื่อที่ user ส่งตรง ๆ) — bot เดิมที่ยังไม่ส่ง `channel_type` ยังทำงานเหมือนเดิม (default announcement)
  3. **Birthday RPC:** `GET /api/classroom/birthdays/today?target_date=YYYY-MM-DD` (system-only `verify_api_key` เหมือน `/notifications/targets`) → `ClassroomService.get_birthday_celebrants` join `rooms`+`students`(active)+`users` เปรียบเทียบ `date_part('month'/'day', birthday) = date_part('month'/'day', target_date)` (กันปัญหา leap year 29 ก.พ.) → group ตาม server_id
  4. **Bot อวยพรวันเกิด:** `BotCommands.daily_notification` (loop ทุกนาที) เรียก `/birthdays/today` → **กันซ้ำด้วย `self._last_birthday_check != now.date()`** (ไม่งั้น loop ทุกนาทีจะอวยพรซ้ำ 1440 ครั้ง/วัน) → `BotActionService.notify_birthday` ส่ง embed ไป `birthday_channel_id` (ไม่ตั้ง → ตกไป `announcement_channel_id`)
  5. **Low-priority → minor channel:** `ActionService._publish` เพิ่ม field `channel` (default `"announcement"`); `notify_task_done`/`notify_new_finance`/`notify_payment_confirmed`/`notify_new_student` ส่ง `channel="minor"`; bot `_get_announcement_channel(server_id, channel=...)` เลือก `minor_notify_channel_id` ก่อน แล้วตกไป `announcement_channel_id` — ลบคอมเมนต์ `⚠️ [LOW-PRIORITY]` ทั้งหมดออก (งานนี้คือการลบ debt เดิม)
- **Rule:** (1) ทุกครั้งเพิ่มคอลัมน์ให้ตารางที่มีอยู่ ต้องมีทั้งใน `CREATE TABLE` และ `ALTER TABLE ADD COLUMN IF NOT EXISTS` (2) ชื่อคอลัมน์ที่มาจาก input ต้องผ่าน whitelist dict เสมอ อย่า interpolate ตรง (3) endpoint ที่เป็น system RPC สำหรับบอท loop ใช้ `verify_api_key` ไม่ใช่ `get_current_user` (ดู lessons เดิม) (4) ใส่ไอเท็มตีความ "โหลด loop" ต้องนึกถึงความถี่ — loop ทุกนาทีต้องมี guard กันส่งซ้ำ (5) test publish ผ่าน `patch("services.action_service.aioredis.from_url")` — `publish(channel, json_string)` → JSON อยู่ `args[1]` ไม่ใช่ `args[0]` (6) ทดสอบ channel routing ทั้ง service-level (ไม่แตะ Redis) และ HTTP-level (X-API-Key)
- **Date Added:** 2026-08-07

### 🛠️ Finance — รับเงินรวบยอด (Batch) — frontend ลูปยิงทีละบิล → backend batch endpoint + notification เดียว
- **Context/Problem:** หน้าเว็บ `DebtorList.vue` ("เคลียร์หนี้") เลือกหลายบิลค้างของนักเรียนคนเดียวกันแล้วกดรับเงิน → ใช้ `Promise.all(selectedPaymentIds.map(confirmPayment))` ยิง `PUT /payments/{id}/pay` **ทีละบิล** → รับเงิน 5 บิล = Discord ส่ง embed "✅ มีการชำระเงิน" **5 รอบ** (minor channel รก) + `Promise.all` ยัง atomic ไม่ได้ (บิลหนึ่ง error → บางบิล commit บางบิลไม่ commit ข้อมูลครึ่งๆ กลางๆ)
- **Correct Pattern/Solution:**
  1. **Backend batch endpoint:** `PUT /{target_id}/finance/payments/batch` รับ `BatchPaymentConfirm` (`items: [{payment_id, paid_amount}]`, `paid_to_account_id`, `slip_image_url`, `user_name`) → `FinanceService.batch_confirm_payments` วนเรียก helper `_confirm_single_payment` **ภายใน `async with conn.transaction():` เดียว** → atomic (บิลหนึ่ง error → rollback ทั้งชุด)
  2. **Refactor: ดึง logic รับเงิน 1 บิลออกเป็น `_confirm_single_payment(conn, target_room_id, ...)`** — ใช้ร่วมโดย `confirm_payment` (single) และ `batch_confirm_payments` → single path เดิมยังทำงานเหมือนเดิม (เทสเดิมไม่พัง) helper ต้องไม่เปิด transaction เอง (ให้ caller เป็นคนครอบ)
  3. **Guard batch:** dedupe `payment_ids` (กันจ่ายบิลเบิ้ล), ตรวจทุกบิลเป็น `FC.status='active'` และเป็นของ `FC.room_id` (โดนปิด/ข้ามห้อง → PaymentNotFoundError), และ **ทุกบิลต้องเป็น `student_id` เดียวกัน** (`len(student_ids) > 1 → ValueError`) — กันแจ้งเตือนรวมงง / จ่ายข้ามคน
  4. **Notification เดียว:** หลัง commit → `ActionService.notify_payments_confirmed(server_id, payer_name, items, total_amount, user_name)` publish event `FINANCE_PAYMENT` **1 รอบ** พร้อม `items` (ทุกบิล); บอท `notify_finance_payment` ถ้า `data.get("items")` → render embed สรุป "✅ รับเงินรวบยอด: X รายการ รวม Y บาท" + รายการทุกบิล (ถ้าไม่มี items = single path → render เดิม backward compat)
  5. **Frontend:** `DebtorList.handleBatchPay` เปลี่ยนจาก `Promise.all` → **1 call** `confirmBatchPayment` (ยิง `/payments/batch`) — `CollectionDetail.vue` ยังใช้ single `confirmPayment` ต่อบิล (รับทีละคนคนละบิล ยังสมเหตุสมผล ไม่แตะ)
  6. **เส้นทาง route:** `payments/batch` (4 segment) ต่างจาก `payments/{payment_id}/pay` (5 segment) → ไม่ชนกัน
  7. **Test note:** เทสที่ insert ห้องด้วย helper ตรง (ไม่ผ่าน `create_room`) ไม่มีหมวดหมู่ seed `📥 เก็บเงินห้องปกติ` → dual-write **ข้าม journal** (ตาม design) → ถ้าจะ assert journal ต้อง `_insert_category(pool, room_id, "📥 เก็บเงินห้องปกติ", "income")` ก่อน; assert atomicity ด้วย overpay บิลใดบิลหนึ่ง → 400 + บิลที่ถูกต้องก็ไม่โดน commit (balance/status คงเดิม)
- **Rule:** (1) flow ฝั่ง client ที่ยิงหลาย mutation พร้อมกัน (Promise.all) ควรรวมเป็น batch endpoint ฝั่ง backend เมื่อต้องการ atomic + notification รอบเดียว (2) mutation ที่จะวนหลายรายการให้แยก single-item logic เป็น helper แล้วให้ batch วนเรียกใน transaction เดียว (3) notification payload ที่บอท render ต่างกันตาม single/batch ให้ใช้ optional `items` เป็นตัวแยก (backward compat) (4) ก่อน assert journal/dual-write ใน test ที่สร้างห้องเอง ให้เช็คว่ามี seed หมวดหมู่รายได้ครบ (ดู lesson "Room create_room — seed หมวดหมู่/บัญชีค่าเริ่มต้น")
- **Date Added:** 2026-08-09

### 🛠️ Frontend Mobile-Responsive Overhaul — design tokens + บัคที่พบ (h-dvh, dropdown teleport, mobile-card pattern)
- **Context/Problem:** ทุกหน้าของ Vue SPA แสดงผลเหมือน "ย่อหน้าจอคอมมาลงมือถือ" — เมนู/การ์ด/header ใหญ่เกิน ต้องเลื่อนตลอด, MainLayout บัคบนมือถือหลายจุด, EditStudent form แทบใช้ไม่ได้บนโทรศัพท์ (input เหลือ ~129px), และ sidebar desktop ย่อไม่ได้ (user ต้องการซ่อนได้)
- **Root Causes (ที่พบจากการ audit 7 agents):**
  1. **`h-screen` = 100vh** บนมือถือสูงกว่าจอที่มองเห็น (dynamic toolbar) → เนื้อหาด้านล่าง ~60-100px ไปไม่ถึง ต้องใช้ `h-dvh` (มี `h-screen` เป็น fallback ก่อน สำหรับ iOS <16.4)
  2. **`overflow-y-auto` ลำพัง** ทำให้ `overflow-x` คำนวณเป็น `auto` (CSS spec) → ตาราง `min-w-[700px]`/`min-w-[1400px]` เกิด horizontal scrollbar ซ้อนใน main → ต้อง `overflow-x-hidden` คู่กันทุก scroll container
  3. **Dropdown ถูก trap ใน stacking context ของ header/sidebar** (z-50 ภายใน parent z-30) → คลิกนอกไม่ปิด/เปิด drawer ทับ → แก้ด้วย Teleport ไป body + backdrop `z-[70]` + panel `z-[80]`
  4. **Grid `grid-cols-N` ที่ไม่ collapse** (EditStudent x6, Lobby join-modal x3, FinanceSettings x2, Roadmap x6, FinanceDashboard quick-menu x4) → input ถูกบีบแคบมาก → กฎ: ทุก grid ต้องเริ่ม `grid-cols-1` แล้วค่อย `sm:/md:/lg:`
  5. **Tailwind JIT ไม่ compile runtime class** — ExportStudent ใช้ `cat.bg.replace('50','500')` → checkbox ไม่มีสี → ต้อง static class map (literal)
  6. **`new Date('YYYY-MM-DD')` parses UTC midnight** → badge งานเพี้ยน 1 วันใน Asia/Bangkok → ต้อง `dateStr + 'T00:00:00'` (local)
  7. **Touch target < 44px** — icon button `w-8 h-8` (32px), text 10px อ่านยาก → พื้นฐาน `h-9/w-9` (36px) หรือใหญ่กว่า + `text-xs` เป็นขั้นต่ำ
- **Correct Pattern/Solution:**
  1. **Layout shell:** root `h-screen h-dvh` + `overflow-hidden`; main = `overflow-y-auto overflow-x-hidden`; padding token `px-3 sm:px-5 md:px-6 py-4 md:py-6`
  2. **Sidebar desktop ย่อได้:** state `isSidebarCollapsed` + persist `localStorage` + `w-64 ↔ w-[76px]` transition; mobile = drawer `w-[280px] max-w-[85vw]` + `slide-right` transition
  3. **Dropdown anchor:** Teleport + `getBoundingClientRect()` ของ trigger (querySelector `[data-dropdown-trigger]`) + reposition on scroll/resize — ห้าม hardcode fixed left/top
  4. **Mobile card + desktop table:** `block md:hidden` (cards) + `hidden md:block` (table ใน `overflow-x-auto`) — ใช้กับ StudentList, CollectionDetail, DebtorList, TransactionHistory
  5. **Modal = bottom sheet บนมือถือ:** `items-end md:items-center rounded-t-3xl md:rounded-3xl max-h-[90dvh]`
  6. **Drawer ต้องปิดเอง:** ใส่ `watch(route.path)` ปิด drawer + dropdown ทุกครั้งที่เปลี่ยนหน้า; ปุ่มใน drawer เรียก `closeMobileDrawer()` ด้วย
- **Rule:** (1) ห้าม `h-screen` สำหรับ app shell ใช้ `h-dvh` + fallback (2) ทุก scroll container ใส่ `overflow-x-hidden` (3) dropdown/overlay → Teleport body + z-[70/80] (4) ทุก `grid-cols-N` ต้อง responsive prefix (5) ห้ามสร้าง Tailwind class แบบ runtime (`.replace()`/template literal) (6) วันที่ที่รับจาก API เป็น `YYYY-MM-DD` ต้อง parse local เสมอ (7) interactive control ต้อง ≥ 36-44px, text อ่านได้ ≥ 12px
- **Date Added:** 2026-08-09

### 🛠️ Activity & Role Management — ระบบกิจกรรม/ผู้เข้าร่วม (JSONB metadata + soft-delete + NEW_ACTIVITY)
- **Context/Problem:** สร้างฟีเจอร์ "กิจกรรม + ผู้เข้าร่วม + หน้าที่" ทั้ง 3 เลเยอร์ (FastAPI / Vue / Discord bot) โดยยึด JSONB metadata เพื่อต่อยอด Dynamic และต้องไม่แหกกฎเดิมของโปรเจกต์
- **Correct Pattern/Solution:**
  1. **Schema:** `activities` + `activity_participants` ใน `core/init_db.py` — `metadata JSONB DEFAULT '{}'::jsonb` + GIN index; **กับดัก:** `UNIQUE(activity_id, student_id)` บังคับทั้งตาราง → soft-delete แล้ว re-add คนเดิมชน constraint → ต้องใช้ **partial unique index** `idx_activity_participants_active ... WHERE deleted_at IS NULL` และ "เพิ่มคนที่เคยถูกลบ" ต้อง revive (`UPDATE ... SET deleted_at = NULL`) ก่อน INSERT ใหม่
  2. **JSONB parsing:** asyncpg คืน `str` หรือ `dict` ตามเวอร์ชัน → helper `_parse_metadata(raw)` = `json.loads(raw) if isinstance(raw, str) else raw` ใช้ทุกจุดที่อ่าน metadata (mirror จาก skills.md เดิมเรื่อง permissions)
  3. **create_activity atomic:** INSERT activity + `executemany` INSERT participants **ภายใน `async with conn.transaction():` เดียว** — participant ตัวไหน error (เลขที่ซ้ำ/ไม่ active) → rollback ทั้งก้อน; ตรวจ `students.status='active' + deleted_at IS NULL` (ตาม lesson "เพิ่ม pending student") + ห้ามเลขที่ซ้ำในรายชื่อ
  4. **Audit:** ทุก mutation (CREATE/UPDATE/DELETE กิจกรรม + participant) เขียน `service_logger.log` ใน transaction เดียวกัน พร้อม `old_values`/`new_values` (metadata ต้อง `json.dumps(default=str)` กัน date/Decimal)
  5. **PATCH metadata = merge ไม่ใช่ replace:** `update_activity`/`update_participant` ถ้า `metadata` ถูกส่ง ให้ `merged = dict(old_metadata); merged.update(new)` แล้วค่อย UPDATE — กันทำหายคีย์ที่ไม่ได้ส่ง
  6. **Notification:** `ActionService.notify_new_activity` publish `NEW_ACTIVITY` (mention=True, channel=announcement) **หลัง commit** — ห้องที่ไม่มี `server_id` (ยังไม่ผูก Discord) → ข้าม publish (เหมือน notify_new_task); test ต้องสร้างห้อง `server_id` ถึงจะ `assert_awaited_once`
  7. **FastAPI route ordering:** `GET /{target_id}/activities/me/roles` ต้องประกาศ **ก่อน** `GET /{target_id}/activities/{activity_id}` — ไม่งั้น FastAPI match "me" เป็น `activity_id` → 422 (literal segment ยังชน path param ได้ ถ้า registration order ไม่ดี)
  8. **RBAC:** เพิ่ม `MANAGE_ACTIVITIES` ใน `core/rbac.py` `AVAILABLE_PERMISSIONS` + `config/roles.json` — อ่าน (GET) ใช้ `require_member` (โปร่งใส), เขียน (POST/PATCH/DELETE) ใช้ `require_permission(..., "MANAGE_ACTIVITIES")` ใน service
  9. **Excel export (openpyxl):** คอลัมน์ metadata ที่ user เลือก (`metadata_keys`) กลายเป็นคอลัมน์จริง — base fields อ่านจาก record, metadata keys อ่านจาก `participant.metadata`; header แปลงไทยผ่าน `EXPORT_HEADER_LABELS`
  10. **Frontend:** ตารางเลือกผู้เข้าร่วม = checkbox + `role_detail` input โผล่เมื่อติ๊ก + ปุ่ม ⚙️ เปิด modal กรอก metadata ต่อคน (bottom sheet บนมือถือ); Badge หมวดหมู่ดึงจาก `metadata.tags` (array หรือ string คั่น `,`)
  11. **Discord bot:** `notify_new_activity` render embed จาก metadata (`location_url` → Google Maps link, `agenda` list/str → วนลูป, `tags` → badge, `participant_count`); slash commands `/activities` (upcoming) + `/my_roles` (role_detail + `participant_metadata.bus_number`) ผ่าน `GET /{guild}/activities` / `GET /{guild}/activities/me/roles?target_type=server`
- **Rule:** (1) ตารางที่มี `UNIQUE(col1,col2)` + soft-delete ต้องใช้ partial unique index แทน และ "re-add" ต้อง revive ก่อน (2) JSONB metadata อ่านแล้ว normalize เป็น dict เสมอ (3) create หลาย entity พร้อมกัน → transaction เดียว + executemany (4) PATCH field ที่เป็น object → merge ไม่ใช่ replace (5) route ที่เป็น literal segment ประกาศก่อน path param เสมอ (6) publish หลัง commit + ห้องไม่มี server_id → ข้าม (7) คอลัมน์ metadata ใน Excel ต้องใช้ key ตรง ๆ ไม่ใช่ label
- **Date Added:** 2026-08-14

### 🛠️ Dynamic Smart Forms — Field Selector (required_fields) + Type A/B + Batch Apply
- **Context/Problem:** Refactor ระบบกิจกรรมเป็น "Dynamic Smart Forms" — ฟิลด์ที่กิจกรรมจะเก็บต้องกำหนดได้ตั้งแต่สร้าง (Field Selector) เพื่อให้ตารางผู้เข้าร่วม/Excel export แสดงเฉพาะคอลัมน์ที่จำเป็น (DRY Principle) และต้องมี Batch Action (คลุมดำตั้งค่ารถบัส/ห้องพักทีเดียว)
- **ข้อมูลส่วนตัว (Type A) ห้ามบันทึกซ้ำลง JSONB:** `blood_group, shirt_size, food_allergy, congenital_disease, phone_number, phone_number_parent` อยู่ในตาราง `users` → `PARTICIPANT_SELECT` JOIN `users` กลับมาให้เสมอ (ตอน GET detail) + `get_student_activity_roles` JOIN ด้วย → ฝั่ง Vue แสดงเป็นข้อความอ่านอย่างเดียว (🔒) และ export อ่านจาก `p.get(field)` แทน `metadata` — เปลี่ยน label "เบอร์รถบัส"→"หมายเลขรถบัส", "เบอร์โทร"→"เบอร์โทรศัพท์นักเรียน" ตาม spec (ต้องแก้เทสเดิมด้วย)
- **Field Dictionary แชร์ข้ามเลเยอร์:** `frontend/src/constants/activityFields.ts` (PROFILE_FIELDS/EVENT_FIELDS, input/dropdown/boolean/datetime, หมวด transport/accommodation/operation) เป็น source of truth — backend `PROFILE_FIELDS`/`EXPORT_HEADER_LABELS` และ bot `PROFILE_FIELD_LABELS`/`EVENT_FIELD_LABELS` ต้องซิงก์ manual
- **CreateActivity Field Selector:** ติ๊ก checkbox → เก็บ Array คีย์ลง `activities.metadata.required_fields` → backend export อ่านค่านี้ generate header (ถ้าไม่มี → fallback `metadata_keys` ที่ frontend ส่ง backward compat) → **ลดคอลัมน์ขยะว่างเปล่า**
- **DRY field reader:** `_field_reader(field)` = Type A → อ่าน record (JOIN users), Type B → อ่าน `participant.metadata` — ใช้จุดเดียวทั้ง export (แทน BASE_READERS ที่แยก metadata อ่านทีละ key)
- **Type A ต้อง strip จาก payload ตอน create:** frontend `CreateActivity.submit` กรอง metadata ที่ส่งไป backend ให้เหลือเฉพาะ `EVENT_FIELD_KEYS` — กันบันทึก shirt_size ซ้ำลง JSONB
- **`is_paid` boolean → Excel:** `_translate_label` แปลง bool เป็น "✅ จ่ายแล้ว"/"⏳ ยังไม่จ่าย" (เหมือน label enum อื่น)
- **Batch Apply endpoint:** `PATCH /{target_id}/activities/{activity_id}/participants/batch` — `BatchParticipantUpdateRequest{items:[{participant_id, metadata}]}` → `batch_update_participants` วน update metadata (merge กับของเดิม) **ภายใน transaction เดียว** (atomic) + dedupe participant_id + audit log ต่อคน — **route ต้องประกาศก่อน `/participants/{participant_id}`** (literal "batch" ชน path param ไม่งั้น 422 — ตาม lesson route ordering)
- **Frontend Smart Table:** คอลัมน์ = `required_fields` ที่เลือก → Type A แสดง text (🔒), Type B render `ActivityFieldControl` (input/dropdown/checkbox/datetime) แก้ในตารางได้เลย + `@change` (blur/select/checkbox) ยิง PATCH ต่อ cell
- **Batch UX (คลุมดำ):** checkbox หน้าแถว + "เลือกทั้งหมด" → ปุ่ม "ตั้งค่าแบบกลุ่ม" → Modal โชว์เฉพาะฟิลด์ Type B ที่เลือก → ค่าเดียวยิง Batch endpoint → merge ลงทุกคนที่ติ๊ก
- **Bot notify_new_activity:** อ่าน `metadata.required_fields` → ฟิลด์ Type B → field "⚠️ สิ่งที่ต้องเตรียมตัว" (เช่น "การจัดสายรถบัส และ การจัดห้องพัก …กรุณาเข้าไปตรวจสอบที่หน้าเว็บ"), Type A → field "🔒 หมายเหตุ" (เช่น "ใช้ข้อมูลไซส์เสื้อจากโปรไฟล์ …อัปเดตในระบบ")
- **Rule:** (1) ข้อมูลที่อยู่ใน users ห้ามเก็บซ้ำลง JSONB — JOIN กลับมาเสมอ (2) config ฟิลด์ (types/options/labels) ควรมีที่เดียวแล้วแชร์ logic ไปทุกเลเยอร์ (3) export ควรอ่าน `required_fields` จาก activity metadata ไม่ใช่รับจาก client เสมอ (4) batch mutation → transaction เดียว + dedupe id + audit ต่อรายการ (5) Pydantic response_model ต้องประกาศ Type A ฟิลด์ใหม่ ไม่โดน strip (6) asyncpg JSONB คืน str/dict ตามเวอร์ชัน → normalize ก่อนเปรียบเทียบ
- **Date Added:** 2026-08-14

### 🛠️ Git Push/PR ติด DNS — วน retry จนกว่าจะได้ (เป็นปกติช่วงนี้)
- **Context/Problem:** `git push` และ `gh pr create` ขึ้น `dial tcp ... i/o timeout` หรือ `gh auth status` ติด "Timeout trying to log in" — เครือข่ายที่เครื่องนี้มีปัญหา DNS/egress เป็นพัก ๆ ไม่ใช่ทุกครั้ง (ครั้งแรก timeout 2 นาที, ครั้งที่สองสำเร็จ)
- **Correct Pattern/Solution:** อย่าเครียดกับ timeout แรก — **ลูป retry** จนกว่าจะผ่าน:
  1. `git push -u origin <branch>` → ถ้า timeout → รอ ~20s → ลองใหม่ (ครั้งนี้สำเร็จครั้งที่ 2)
  2. `gh pr create ...` → ถ้า timeout → retry เช่นกัน (ครั้งนี้ครั้งแรกผ่าน)
  3. ใช้ `timeout 90 <cmd>` กันคำสั่งค้าง ไม่มีกำหนด + รันเป็น background (`run_in_background`) + `Monitor` ดูผลเพื่อไม่ต้องรอเฉย ๆ
- **Rule:** ช่วงที่เครือข่ายไม่เสถียร (DNS timeout) ให้ wrapper คำสั่ง network (push/pr/clone) ด้วย loop retry ~5-8 รอบ รอ ~20s ระหว่างรอบ แล้วหยุดทันทีที่สำเร็จ — อย่า report เป็น error ถ้ายังไม่ลองครบ และอย่าปล่อยให้ timeout ครั้งเดียวหยุดงาน
- **Date Added:** 2026-08-14

### 🛠️ Activity Edit — Participant Reconcile (`_reconcile_participants`) + per-activity duty positions
- **Context/Problem:** หน้าแก้ไขกิจกรรมต้อง "แก้ได้ทุกอย่างเหมือนตอนสร้าง" — รวมถึงแทนที่ผู้เข้าร่วมทั้งชุด (เพิ่ม/แก้/ลบ/กู้คืน) ภายใน atomic transaction เดียว แต่ `update_activity` เดิม PATCH เฉพาะแถว activity (ไม่แตะ participants) และหน้าเว็บใช้คำ "metadata" ซึ่งผู้ใช้ไม่คุ้นเคย
- **Correct Pattern/Solution:**
  1. **Schema:** `ActivityUpdateRequest.participants: Optional[List[ActivityParticipantIn]]` — router ใช้ `model_dump(exclude_unset=True)` → ยังไม่ส่ง participants = status-only PATCH ไม่แตะคนเข้าร่วม; ส่ง `[]` ชัดเจน = ลบทั้งหมด. **ไม่ต้อง endpoint ใหม่** — ยัดลง PATCH เดิม
  2. **Service `_reconcile_participants(conn, room_id, activity_id, participants, user_name, ...)`:** วน `_validate_participants` (เช็ค active + dedupe) → 3 กรณี: มี `student_id` อยู่แล้ว → UPDATE (แทนที่ metadata เต็ม เพราะ form round-trip ทั้งชุด ไม่ merge); soft-deleted → revive (`UPDATE ... SET deleted_at = NULL ... RETURNING id` ตาม lesson partial unique index); ไม่มี → INSERT. แล้วลูปที่เหลือ: active ที่ไม่ถูกส่ง → soft delete (`deleted_at = NOW()`). **audit log 1 รายการต่อ mutation** (CREATE/UPDATE/DELETE, entity_type="ACTIVITY_PARTICIPANT")
  3. **empty-fields guard:** เปลี่ยนเป็น `if not fields and participants is None:` — เปิดทาง PATCH ที่ส่งแค่ participants
  4. **ตำแหน่ง/หน้าที่ต่อกิจกรรม:** เก็บ `metadata["positions"]` = array ของชื่อตำแหน่ง (เช่น `["นักกีฬา","แสตน","สตาฟแสตน"]`) — ค่าเดียวกับ label (ไม่ต้อง {key,label}); fallback `DEFAULT_ACTIVITY_POSITIONS` ถ้าไม่มี key. PATCH metadata merge ระดับ 1 จัดการให้อัตโนมัติ
  5. **Frontend shared form:** ดึง `CreateActivity.vue` → `components/activities/ActivityForm.vue` (props: `mode: 'create'|'edit'`, `initialActivity`; emit `saved(activityId)`) → `CreateActivity.vue` กลายเป็น thin wrapper + `EditActivity.vue` ใหม่. ผู้เข้าร่วม `role_detail` = `"{position}"` หรือ `"{position}: {note}"` (split/join helper ใน activityFields.ts) — เก็บ string เดียว ไม่เปลี่ยน schema, export Excel + bot `/my_roles` ยังอ่านได้
  6. **Edit prefill:** form/metadata/positions/required_fields/selectedNos/dutyPosition/dutyNote/participantMeta + กันทับ `earned_hours`/`role_type`/`status` เดิม (map participantHours/participantRoleType/participantStatus) — ผู้เข้าร่วมใหม่เท่านั้นที่ inherit base_hours/'participant'
- **Rule:** (1) "แก้ทุกอย่างเหมือนตอนสร้าง" → ใช้ PATCH เดิม + `participants` optional + reconcile ใน transaction เดียว ไม่สร้าง endpoint ใหม่ (2) reconcile ต้อง revive soft-deleted ก่อน INSERT (partial unique index) (3) form ที่ round-trip metadata เต็ม → **replace** ไม่ใช่ merge (ต่างจาก batch/status PATCH ที่ merge) (4) ข้อมูลเดิมของ entity (hours/role_type/status) ต้องเก็บและส่งคืน ตอน edit ห้ามทับเป็น default (5) UI แสดงคำ user-facing ควรเป็นภาษาไทยเข้าใจง่าย ไม่ใช้คำ technical (metadata → "ข้อมูลเพิ่มเติม")
- **Date Added:** 2026-08-14

### 🛠️ Activity UX Overhaul — custom_fields (หัวข้อ+ค่า) + dual-write + batch role_detail + export no-raw-keys
- **Context/Problem:** ระบบกิจกรรมถูกออกแบบยึดกีฬาสี (default positions ผูกกีฬาสี, ต้องพิมพ์ "ชื่อตัวแปร" ตอนเพิ่มข้อมูลเพิ่มเติม, แสดงคีย์ดิบในหน้า/Excel, batch ตั้งหน้าที่ไม่ได้) → ปรับ UX ให้เป็นกลาง/อ่านง่าย โดยไม่พังระบบเดิม (Discord bot + ActivityList อ่านคีย์เก่า)
- **Root Cause & Solutions:**
  1. **ข้อมูลเพิ่มเติมแบบ friendly:** เก็บ `activities.metadata.custom_fields = [{label, value}]` (และ `activity_participants.metadata.custom_fields` ต่อคน) **+ dual-write คีย์เก่า** (`location_name/url`, `agenda`, `tags`) → บอท/List ยังอ่านคีย์เก่าได้ไม่ต้องแก้. เมื่อ user ลบแถว "สถานที่" ออก ต้องส่ง `location_name: null` → backend `update_activity` metadata merge ต้อง **delete-on-null** (`if v is None: merged.pop(k)`) กัน ghost key ค้าง (เดิม merge เก็บ key เก่าตลอด)
  2. **R1 (bug สำคัญ):** create-mode ของ ActivityForm กรอง metadata participant เหลือแค่ `EVENT_FIELD_KEYS` → `custom_fields` ถูกทิ้งตอนสร้าง → ต้อง allow `k === 'custom_fields'` ด้วย ไม่งั้นข้อมูลเพิ่มเติมต่อคนหายเงียบ (edit mode round-trip เต็มจึงไม่เป็น)
  3. **Batch ตั้งหน้าที่:** `BatchParticipantItem.role_detail` optional (ไม่ส่ง = ไม่แตะของเดิม, "" = เคลียร์) → `batch_update_participants` ต้อง **พก role_detail ผ่าน dedupe loop** + dynamic UPDATE SET (`metadata` base + `, role_detail = $n` เมื่อมี) + audit `old_values/new_values` ใส่ `role_detail` — เหมือน pattern `update_participant`
  4. **Export ไม่ dump คีย์ดิบ:** summary sheet ใช้ `_format_activity_meta_lines` (map `tags→หมวดหมู่`, `positions→หน้าที่/ตำแหน่ง`, `required_fields→ข้อมูลที่เก็บต่อคน` + label ไทยผ่าน EXPORT_HEADER_LABELS, custom_fields → "หัวข้อ: ค่า") — คีย์ภายในอื่น ๆ รวมเป็น "อื่นๆ" ไม่ dump ทีละ key; data sheet เพิ่มคอลัมน์ "ข้อมูลเพิ่มเติม" **เฉพาะเมื่อมีใครสักคนกรอก custom_fields** (กัน header เปลี่ยน → เทสเดิมไม่พัง)
- **Rule:** (1) "ข้อมูลเพิ่มเติม" ที่ user ต้องเห็น/export ต้องเป็น label ไทยไม่ใช่คีย์ตัวแปร (2) dual-write คีย์เก่า + merge ต้องมี delete-on-null เมื่อ frontend ส่ง `null` (3) batch ที่เพิ่ม field ใหม่ต้อง carry ผ่าน dedupe + dynamic SET + audit ครบ (4) export คอลัมน์ที่อ่านจาก array/object ต้อง format เป็น readable (5) สร้าง component แชร์สำหรับรายชื่อ (ParticipantRosterList) ใช้ร่วม Form/Detail — parent ยิง API
- **Date Added:** 2026-08-16

### 🛠️ Activity Detail — read-only roster (โหมดแสดงเฉย ๆ) + นำออกซ่อนในเมนูจุด 3 จุด
- **Context/Problem:** หน้าดูรายละเอียดกิจกรรม (`ActivityDetail.vue`) มี UI แก้ไขเยอะเกิน (checkbox คลุมดำ + ตั้งค่าแบบกลุ่ม + dropdown หน้าที่ต่อคน) ทั้งที่ผู้ใช้ขอแค่ "การ์ดแสดงผลเฉย ๆ" — คงเหลือแค่ติ๊กว่ามาแล้ว/ยังไม่มา และนำออกควรซ่อนอยู่ในเมนูจุด 3 จุด (แบบ `StudentList.vue`) ไม่ใช่ปุ่มโชว์หน้า
- **Root Cause & Solutions:**
  1. **`readOnly` prop ของ `ParticipantRosterList.vue`:** โหมดใหม่ที่ซ่อน checkbox/toolbar/select หน้าที่+input หมายเหตุ — หน้าที่/หมายเหตุแสดงเป็น text chip, ปุ่ม "ข้อมูลเพิ่มเติม" ยังเปิด modal ได้, ปุ่มเช็คอิน (มาแล้ว/ยังไม่มา) เหลือแบบ compact (`px-2.5 py-1 text-[10px]` + ไอคอน check-circle/circle) — `selectedKeys` กลายเป็น optional (`selectedKeys?: Set<...>`) เพื่อให้ Detail ไม่ต้องส่ง selection state; `isDisabled` ตอบ false ใน readOnly (กันปุ่มจาง)
  2. **เมนูจุด 3 จุด (นำออก) แบบ StudentList:** `readOnly && showRemove && canManage` → ปุ่ม `bi-three-dots-vertical` + dropdown `absolute right-0 top-11 w-36` — ปิดเมื่อคลิกนอก (`document.addEventListener('click', closeMenu)` ใน onMounted/onUnmounted) และ `handleMenuAction` ปิดเมนูก่อน `emit` (ตามท่าเดียวกับ StudentList)
  3. **`ExtraInfoRows.vue` readOnly:** แสดงเป็น text `หัวข้อ: ค่า` (ไม่แสดงปุ่มเพิ่ม/ลบ/quick-add) — ใช้ใน `ParticipantInfoModal` ตอนดูข้อมูลเพิ่มเติมของนักเรียน
  4. **`ParticipantInfoModal.vue` readOnly:** หน้าที่แสดงเป็น chip, Type B `:disabled="!canManage || readOnly"`, `ExtraInfoRows :read-only`, ซ่อนปุ่มบันทึก (`v-if="canManage && !readOnly"`) — Detail ส่ง `read-only` และไม่ bind `@save` (เอา `@close` อย่างเดียว)
  5. **`ActivityDetail.vue`:** ลบ state ทั้งหมดของ batch (selectedParticipantIds/toggleSelectAll/applyBatch/selectedParticipants) + ลบ `BatchApplyModal` import/usage + ลบ `saveInfoModal` (ไม่บันทึกจาก detail) — คงไว้แค่: แก้ไขกิจกรรม/Export Excel/สถานะ (ระดับ activity), เช็คอิน, นำออกผ่านจุด 3 จุด
- **Rule:** (1) component แชร์ที่มีทั้ง "แก้ไข" และ "ดูอย่างเดียว" ให้เพิ่ม prop `readOnly` (ซ่อน/edit-disable ที่ต้นทาง component) แทนการสร้าง component ใหม่แยก (2) การนำ "นำออก/ลบ" ไปซ่อนในเมนูจุด 3 จุด ให้ลอกท่า `StudentList.vue` (openDropdown ref + stopPropagation + document click listener) และให้ action ปิดเมนูก่อน emit (3) prop ที่กลายเป็น optional เมื่อมีโหมดใหม่ ต้องเช็คทุก call site ว่า mode เดิม (ActivityForm) ยังส่งค่าเดิมครบ (4) ระวัง `noUncheckedIndexedAccess` — ใช้ optional chaining/`??` กับ `selectedKeys?.size` (5) ใน Vue template prop ใช้ kebab-case (`read-only`, `:read-only`, `@update:rows`) — ตรงตาม lesson เดิมเรื่อง vite/rolldown parse (named handlers)
- **Date Added:** 2026-08-16

### 🛠️ English-Primary Name Refactor — ชื่ออังกฤษเป็น "กุญแจตัวตน", ชื่อไทยใช้แสดงผล (แก้ อำ/อํา)
- **Context/Problem:** ชื่อไทยมีปัญหา Unicode composition — สระ อำ เขียนได้ 2 แบบ: precomposed `อำ` (U+0E33) กับ decomposed `อา+นิคหิต` (U+0E32 + U+0E4D) → เป็น codepoint คนละตัวแต่ความหมายเดียวกัน → ระบบที่ใช้ชื่อไทยเป็น key (dedupe `add_student`, `join_room` ghost-merge, `migrate_users`) **match กันไม่เจอ** และไม่มี Unicode normalization ในโค้ดทั้งระบบ
- **Correct Pattern/Solution:**
  1. **Schema:** `users` เพิ่ม `first_name_en`/`last_name_en`/`nickname_en` (nullable) — อังกฤษ = กุญแจ identity/dedupe/search; `first_name`/`last_name` ยังเป็นไทย (ไว้แสดงผล). ต้องมีทั้งใน `CREATE TABLE` และ `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` (กฎเดิม skills.md); `nickname_en` (ชื่อเล่นอังกฤษ) เก็บเพิ่มตามหน้า profile/onboarding/edit/add
  2. **`core/name_utils.py` (ใหม่):** `normalize_nfc()` (ใช้กับทุกชื่อไทยก่อนเก็บ — แก้ อำ/อํา ให้ exact-match ตรงกัน), `normalize_en()` (NFC+casefold), `identity_pair()` (คู่ key: ชอบอังกฤษก่อน ถ้าไม่มี fallback ไทย NFC), `display_name()` (ไทยก่อน → อังกฤษ). จุดเขียนชื่อไทยทั้งหมดต้อง NFC-normalize: `auth_service` (OAuth INSERT + update_user_profile), `student_service` (add/bulk/update), `room_service` (create_room/join_room), `migrate_users.py`
  3. **Identity/dedupe:** `StudentService._find_or_create_user` = หา user ด้วยชื่ออังกฤษก่อน → fallback `WHERE first_name=$1 AND last_name=$2` (ทั้งคู่ NFC) → ยังไม่มีก็ INSERT ghost พร้อม `_en`. ใช้ร่วมกันใน `add_student` + `bulk_add_students` (กัน dedupe 2 ที่เหลื่อมกัน). `join_room` ghost-merge ใช้ `identity_pair()` แทน concat+lower เดิม
  4. **Search:** `search_students` เพิ่ม `u.first_name_en ILIKE` / `u.last_name_en ILIKE`; frontend search (StudentList/ParticipantRosterList) ต่อ en เข้า fullName
  5. **Backward-compatible response:** ทุก response model เก็บ key `first_name`/`last_name` ไว้ (เป็นไทย) + เพิ่ม `first_name_en`/`last_name_en` Optional → bot (`data['first_name']` direct index), เทส (`assert row["first_name"]`), template เดิมไม่พัง
  6. **Frontend:** `utils/name.ts` `displayName()` (ไทยก่อน → อังกฤษ) ใช้ทุกจุดแสดงชื่อ; forms เก็บอังกฤษ: Onboarding/AddStudent/EditStudent/Lobby (`_en` เป็น optional ไม่นับเป็น required); auth store persist `user_first_name_en`/`user_last_name_en` + currentUserName fallback อังกฤษ
  7. **Bot:** `person_display_name(data)` (ไทยก่อน → อังกฤษ) ใช้ใน my_profile/notify_new_student/notify_birthday
  8. **Finance display:** `first_name + " (nickname)"` เดิม → fallback `first_name_en` เมื่อไม่มีไทย (SELECT ทุกจุดที่ JOIN users เพิ่ม `U.first_name_en, U.last_name_en` + GROUP BY ตาม)
- **Rule:** (1) **`#` ไม่ใช่ SQL comment — Postgres ใช้ `--`** อย่าใส่คอมเมนต์แบบ Python `#` ข้างใน `"""..."""` DDL (พลาดจุดนี้ → `init_db` สร้างตารางไม่ได้ → เทส error ทั้งชุด) (2) ชื่อที่เป็น "ตัวตน/กุญแจ" (dedupe/search/index) ควรเป็นคอลัมน์แยก ไม่ใช่ JSONB metadata (JSONB asyncpg คืน str/dict ตามเวอร์ชัน + index/search ยาก) (3) เวลาเพิ่มภาษา/คอลัมน์ชื่อ ให้เก็บ key เดิมไว้ (compat) แล้วเติม variant แทนการ rename (4) ข้อมูลเก่าที่มีแต่ชื่อไทย: คอลัมน์ `_en` ว่าง → dedupe fallback ไทย NFC ยังทำงานได้ จนกว่าจะกรอกชื่ออังกฤษ (5) `_calculate_completion` ไม่นับ `_en` — กันเปลี่ยน % ครบถ้วนของโปรไฟล์เดิม
- **Date Added:** 2026-08-18

### 🛠️ Activity Part 1 — เช็คชื่อแยกแผ่น + Bulk Update ขยาย + เพิ่มนักเรียน + Dynamic Fields
- **Context/Problem:** ระบบกิจกรรมเช็คชื่อได้แค่ 1 สถานะต่อคน (`status` เดียว ไม่มี timestamp/แผ่นแยกเหตุการณ์); `batchUpdateParticipants`/`addParticipant` endpoint มีแต่ไม่มี caller (ทุกการแก้เป็น local draft ใน ActivityForm เท่านั้น); ฟิลด์เป็น constant dictionary ตายตัว — สร้างฟิลด์ใหม่ที่ใช้กับทุกคนจากหน้าจัดการไม่ได้
- **Correct Pattern/Solution:**
  1. **ตารางเช็คชื่อแยกแผ่น:** `activity_checkin_sheets` (activity_id, title, event_date, created_by) + `activity_checkin_records` (sheet_id, participant_id, is_present, checked_at, recorded_by) — **ห้าม** full-table `UNIQUE(sheet_id, participant_id)` (อยากเก็บ history ของ soft-deleted) → ใช้ partial unique index `WHERE deleted_at IS NULL` + upsert `ON CONFLICT (sheet_id, participant_id) WHERE deleted_at IS NULL DO UPDATE` (ต่างจาก participants ที่มี full UNIQUE → ต้อง revive ก่อน INSERT)
  2. **Batch Update ขยาย:** `BatchParticipantItem` เพิ่ม `role_type/status/earned_hours` optional (None = ไม่แตะ) → `batch_update_participants` สร้าง dynamic SET clause ต่อจาก role_detail; `earned_hours` เป็น NUMERIC → cast `float()` ใน SET + `_serializable` ใน audit
  3. **เพิ่มนักเรียน:** `GET /participants/available` (students active ในห้อง `AND NOT EXISTS` participant active ของ activity — soft-deleted participant = re-addable รวมด้วย) + `POST /participants/batch` (atomic, revive-or-insert ต่อคน กันชน UNIQUE, audit ต่อคน)
  4. **Dynamic Fields:** `activities.metadata.dynamic_fields = [{key: 'df_<n>', label, type}]` (def ระดับกิจกรรม, validate: key `df_\d+` ไม่ซ้ำ, label ไม่ว่าง, type ∈ input/dropdown/boolean/datetime, dropdown ต้องมี options) + ค่าแต่ละคนเก็บ flat ใน `activity_participants.metadata['df_<n>']` (prefix `df_` กันชน Type B key) — def เปลี่ยน → ทุกคนเห็นฟิลด์นั้น (ไม่ต้อง backfill) ; export header = def label
  5. **Frontend:** หน้าใหม่ `ManageActivity.vue` (/activities/:id/manage = "หน้า Checkbox ของกลุ่ม") — roster selectable + batch (เฉพาะคนที่ติ๊ก → เรียก API จริง ไม่ใช่ local draft) + เพิ่มนักเรียน + เช็คชื่อแยกแผ่น + DynamicFieldManager; ActivityDetail คง display-only + เพิ่มปุ่มลิงก์
- **Rule:** (1) ตารางที่ต้องการเก็บ history ของ soft-deleted → partial unique index + ON CONFLICT แทน full UNIQUE (2) literal segment (`checkins`/`available`/`records`/`batch`) ประกาศก่อน path param (`{participant_id}`) เสมอ (3) endpoint batch ที่มีอยู่แต่ไม่มี caller → เชื่อมต่อกับ UI ตัวจริง อย่าทิ้ง dead code (4) ฟิลด์ที่ user สร้างเอง → validate โครงสร้างที่ backend เสมอ (ไม่เชื่อ client) (5) `client.request("DELETE", url, json=...)` ในเทส — httpx ใหม่ `TestClient.delete()` ไม่รับ `json` kwarg (6) helper query participant ต้อง JOIN students เอา `student_no` — `activity_participants` ไม่มีคอลัมน์นั้น
- **Date Added:** 2026-08-20

### 🛠️ Activity Excel Export ปรับปรุง — สถานะไทย + ชื่อไฟล์ + รูปแบบสวยงาม
- **Context/Problem:** `ActivityService.export_activity_excel` ยังมีบั๊ก/จุดอ่อน 3 จุด: (1) สรุป "สถานะ" ใช้ `PARTICIPANT_STATUS_LABELS` (confirmed/cancelled/attended) มาแปลค่าของ **activity** `status` (upcoming/ongoing/completed/cancelled) → ได้ `ongoing` ติดมาเป็นอังกฤษ (2) ชื่อไฟล์เป็น `activity_<id>_participants.xlsx` (backend `Content-Disposition` + frontend `a.download`) — ดูไม่รู้เรื่อง (3) คอลัมน์ทุกตัวกว้าง 20 เท่ากันหมด → "เลขที่" กว้างเกิน + ชีตสรุปไม่สวย (merged หลายบรรทัดไม่ auto-fit ความสูง, ไม่มีแถวรวม)
- **Correct Pattern/Solution:**
  1. **สถานะกิจกรรม:** เพิ่ม `ACTIVITY_STATUS_LABELS`/`ACTIVITY_STATUS_COLORS` (upcoming→กำลังจะมา/น้ำเงิน, ongoing→กำลังดำเนินการ/ส้ม, completed→เสร็จสิ้น/เขียว, cancelled→ยกเลิก/แดง) — แยกชุดกับ `PARTICIPANT_STATUS_LABELS`/`PARTICIPANT_STATUS_COLORS` ของ participant; สรุปใช้ชุดกิจกรรม + แต้มสีข้อความ status; ชีตรายชื่อ "สถานะเข้าร่วม" แต้มสี participant
  2. **ชื่อไฟล์ใช้ชื่อกิจกรรม:** service เก็บชื่อไฟล์ไว้เป็น attribute บน `io.BytesIO` (`output.filename`) — คืน type เดิม (BytesIO) จึงไม่แตกเทสทั้งหมด; router อ่าน `getattr(excel_file, "filename", fallback)` แล้วส่ง `Content-Disposition` แบบ **RFC 5987** `filename*=UTF-8''<percent-encoded>` (รองรับชื่อไทย) + `filename="activity_<id>.xlsx"` ไว้ fallback บราวเซอร์เก่า; frontend `ActivityDetail.vue` สร้าง `a.download` จาก `activity.title` ด้วย sanitize helper (`/\\:*?"<>|` → `_`, กันยาวเกิน 80)
  3. **ฟอร์แมต:** `EXPORT_FIELD_WIDTHS` กำหนดความกว้างต่อคอลัมน์ (เลขที่=7 กะทัดรัด+center, custom_fields=45+wrap, role_detail=28) + default 22; header purple + white bold + wrap + border ล่าง medium + row height 32; แถวข้อมูลมี border บาง + zebra (`F5F3FF`) + `earned_hours` number format `0.##` + align ขวา; `ws_data.auto_filter.ref` + `freeze_panes="A2"`; แถวรวมท้ายตาราง "รวมผู้เข้าร่วม: N คน" (merge A..F, TOTAL_FILL, border บน medium)
  4. **ชีตสรุป:** merge title/วันที่/หัวข้อ section กว้าง A:B, section = purple header + white bold; status value แต้มสี; คำอธิบาย wrap + คำนวณความสูง; **merged cell หลายบรรทัด (meta) ต้องตั้ง `row_dimensions[h].height` เอง** (Excel ไม่ auto-fit merged) = `(จำนวนบรรทัด) * 15`
- **Rule:** (1) ชุด label/สีของ enum ต่างชนิดกัน (activity status vs participant status) ต้องแยก constant กัน อย่าใช้ cross-translate (2) การคืนค่า type เดิมแต่เพิ่ม metadata → ตั้ง attribute บน object แทนการเปลี่ยน return type/break เทส (3) ชื่อไฟล์ไทย → ต้อง `filename*=UTF-8''` (RFC 5987) ถ้าใช้ `filename=` อย่างเดียว browser จะเพี้ยน/ตัด (4) merged cell หลายบรรทัดต้องตั้ง row height เอง (5) คอลัมน์ที่ความกว้าง/ตำแหน่งต่างกัน (เลขที่/ชั่วโมง/ข้อความยาว) ควรมี width map + alignment ต่อฟิลด์ (6) เปลี่ยนฟอร์แมตที่กระทบจำนวนแถว (เช่น เพิ่มแถวรวม) → อัปเดตเทสที่ assert `len(rows)`
- **Date Added:** 2026-08-21

### 🛠️ Global Font: Noto Sans Thai — ฟอนต์หลักของแอป (กัน fallback เป็น serif)
- **Context/Problem:** แอปไม่มีฟอนต์หลักที่ชัดเจน — main.css ใช้ `'Inter', 'Sarabun'` แต่ `App.vue` มี `<style>` ฮาร์ดโค้ด `font-family: 'Inter', system-ui, ...` ใน body (ถูก inject หลัง main.css → rule ทับกัน → **หลุดฟอนต์ไทย**) และ view การเงินฮาร์ดโค้ด 'Sarabun' + `@import` ฟอนต์จาก Google ซ้ำใน scoped style → ถ้าฟอนต์โหลดช้า/ถูกบล็อก (SEO bot, มือถือ) browser fallback เป็น serif แตก UI
- **Correct Pattern/Solution:**
  1. **index.html:** `preconnect` ไป `fonts.googleapis.com` + `fonts.gstatic.com` (ตัวหลังมี `crossorigin`) + `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@300;400;500;600;700&display=swap">` — `display=swap` ให้ render ด้วย fallback ทันที ไม่รอฟอนต์โหลด
  2. **tailwind.config.js:** `fontFamily.sans: ['"Noto Sans Thai"', 'sans-serif']` — ต้องลงท้าย generic `'sans-serif'` เสมอ → `@apply font-sans` จะไม่มีทาง fallback เป็น serif
  3. **main.css:** `:root` ตั้ง `font-family: 'Noto Sans Thai', system-ui, -apple-system, Avenir, Helvetica, Arial, sans-serif` + `body { @apply font-sans antialiased; }`
  4. **App.vue:** ห้ามฮาร์ดโค้ด font-family ใน `<style>` — ใช้ `@apply ... font-sans;` แทน (App.vue style inject หลัง main.css → ทับ global ได้)
  5. **.vue ที่เหลือ:** ไม่ `@import` ฟอนต์จาก Google ซ้ำใน scoped style (double-load) และเปลี่ยนทุกฮาร์ดโค้ดฟอนต์เดิมเป็นฟอนต์หลักใหม่ เช่น `FinanceDashboard.vue` (Chart.js `family:` + `*` rule), `FinanceSettings.vue`/`CollectionDetail.vue` (`.swal2-*`)
- **Rule:** (1) ฟอนต์ไทยหลักของโปรเจกต์ = **Noto Sans Thai** โหลดผ่าน index.html global เท่านั้น (2) ทุก `font-family` stack ต้องลงท้าย `sans-serif` ไม่งั้น bot/มือถือ/โหลดช้า fallback ไป serif แตก UI (3) ห้ามฮาร์ดโค้ด font-family ใน `<style>` ของ .vue ที่ทับ global (4) เวลาเปลี่ยนฟอนต์หลัก ต้อง `grep` หา 'Sarabun'/'Inter'/`@import ...fonts.googleapis` ที่เหลือให้หมด (5) `dist/` เกิดจาก build — ใช้ `grep -r` ใน `src/` เป็นหลัก
- **Date Added:** 2026-08-23

### 🏠 Room-owned roster + hybrid profile — รายชื่อเป็นของห้อง, โปรไฟล์ = บัญชีกลาง + override ต่อห้อง
- **Context/Problem (นโยบายใหม่ 2026-11-01, แทน Consent Model เดิม):** ครูสร้างห้องใหม่แล้วเพิ่มนักเรียนที่มีบัญชีอยู่แล้ว → แถวถูกสร้างเป็น `pending` และมีแต่เจ้าตัวกด `accept_invite` ได้ ⇒ ครูแก้ข้อมูลไม่ได้ หน้าโปรไฟล์ 403 และนักเรียนที่ไม่เคยล็อกอินค้าง `pending` ตลอดกาล (นักเรียนหลายคนไม่ได้ใช้ระบบเป็นประจำ) — ผู้ใช้ตัดสิน: **"ถือเป็นข้อมูลของห้อง เอาความสะดวกก่อน"**
- **โมเดลที่ใช้จริงตอนนี้:**
  1. **ครูเพิ่มชื่อ (บัญชีจริงหรือ ghost) → แถว `students` เป็น `active` ทันที** + `identity_claimed=FALSE` + `added_by=actor`; บัญชีจริงได้ "คำเชิญยืนยันตัวตน" แบบ **ไม่บล็อก** (ใช้ห้องได้เลย) — `pending` เหลือเฉพาะ self-join และ claim ghost ที่รอหัวหน้าห้องอนุมัติ
  2. **โปรไฟล์แบบกลาง + override:** ตาราง `student_room_profiles` (1:1 กับ `students`, nullable ทุกคอลัมน์) + view `v_student_profiles` ที่ `COALESCE(override, users)` ⇒ query เดิมที่ join `users AS u/U` เปลี่ยนเป็น `JOIN v_student_profiles u ON u.student_id = s.id` โดยไม่ต้องแก้ชื่อคอลัมน์
  3. **กฎการเขียน:** ผู้จัดการแก้ให้นักเรียน → เขียน override ของห้องนั้น (**ห้ามแตะ `users`**); นักเรียนแก้โปรไฟล์ตัวเอง → เขียน `users` + `clear_room_overrides` ของฟิลด์นั้น; ยืนยันตัวตน → `merge_room_overrides_on_claim` (บัญชีชนะช่องที่มีค่า, ช่องที่บัญชีว่างเก็บค่าของห้อง)
  4. **PII เห็นได้เฉพาะผู้จัดการห้อง** (`MANAGE_STUDENTS` / `VIEW_ALL_STUDENTS` / `is_admin` / super admin) + เจ้าตัวเอง — `identity_claimed` **ไม่ใช่ประตู PII อีก** (แค่สถานะยืนยันตัวตน + ตัวกระตุ้น merge)
  5. **`join_room` ยังไม่สวมรอยทันที** — ghost claim → `pending` + `claim_meta` รออนุมัติ (คงเดิม); approve ของคำเชิญ (`added_by IS NOT NULL`) ยังถูก block ให้เจ้าตัวกดเอง
  6. **route invites:** `GET /api/classroom/invites` + `POST /invites/{id}/accept` ต้องอยู่ใน `room_router` (mount ก่อน) กันชน `GET /{target_id}`
- **กับดักที่เจอตอนทำ (สำคัญ):**
  - 🔴 **`init_db.py` มี backfill `active → identity_claimed=TRUE` รันทุกบูต** — ลบทิ้งแล้ว (2026-11-01) ไม่งั้นแถวที่ครูเพิ่มใหม่จะกลายเป็น "ยืนยันแล้ว" เองทุกครั้งที่รีสตาร์ท ⇒ ต้องมีเทสต์เรียก `init_db` ซ้ำและ assert `identity_claimed` ยัง FALSE (`test_room_profiles.py`)
  - 🔴 **`student/export.py` เคย blank PII เองด้วย `identity_claimed`** แยกจาก `can_view_pii` → export ของผู้จัดการได้ค่าว่างและไม่ตรงกับ profile ⇒ ลบบล็อกนั้น PII ต้องผ่าน `can_view_pii` จุดเดียว
  - ⚠️ **view เปลี่ยนไม่ได้ด้วยการแก้ไฟล์ migration ที่ apply แล้ว** (checksum) — ต้องเขียน `0002_...` แล้ว `CREATE OR REPLACE VIEW`
  - ⚠️ finance query ใช้ alias `U` และไม่มี `U.id` ใน output ⇒ เปลี่ยน join เป็น view ได้ปลอดภัย แต่ต้อง `grep` หา `JOIN users` ทั้งหมดและแก้เฉพาะ join ของโปรไฟล์นักเรียน (`added_by`, `created_by` ไม่แตะ)
- **Rule:** (1) roster = ข้อมูลของห้อง ⇒ เพิ่มชื่อต้อง active ทันที ห้ามบล็อกด้วย invite (2) PII gate ต้องมีจุดเดียว (`core/privacy.py`) และเช็คผู้จัดการผ่าน `has_any_permission(..., MANAGER_PERMISSIONS)` (3) เขียนโปรไฟล์ผ่าน `services/student/profiles.py` เท่านั้น — ครูแก้ = override, self แก้ = `users` + clear override, claim = merge (4) อ่านโปรไฟล์จาก `v_student_profiles` เสมอ (5) `pending` ใช้เฉพาะคำขอเข้าร่วม/ขออ้างสิทธิ์ — ห้ามสร้าง pending จาก add_student (6) เทสต์ PII ต้องมีเคส "สมาชิกธรรมดาถูก mask" และ "ผู้จัดการเห็น" คู่กัน
- **Tests:** `test_privacy_consent.py`, `test_invites.py`, `test_roster_active_only.py`, `test_room_profiles.py`
- **Date Added:** 2026-11-01 (แทนหัวข้อ Consent Model เดิม 2026-08-24)

### 🛠️ สร้าง PR ตอน `gh` token หมดอายุ — ใช้ git credential store + GitHub REST API แทน
- **Context/Problem:** `gh auth status` บอก token ใน `~/.config/gh/hosts.yml` invalid (`gh pr create` → `HTTP 401: Requires authentication (api.github.com/graphql)`) แต่ `git push` ยังทำงานได้ตามปกติ → อยากสร้าง PR ได้ทันทีโดยไม่ต้องรบกวนให้ user รัน `gh auth login` ใหม่
- **Root Cause:** `gh` เก็บ token แยกจาก git — `~/.config/gh/hosts.yml` (หมดอายุ/ถูก revoke) ขณะที่ git ใช้ credential helper **แยก** (`~/.git-credentials` ถ้าเป็น `store`) ที่ยังมี PAT ใช้ได้อยู่ → ใช้ token ของ git ยิง GitHub REST API ตรงๆ ได้
- **Correct Pattern/Solution:**
  1. **พิสูจน์ว่า git ยัง auth ได้:** `git config --get credential.helper` → ถ้าได้ `store` (หรือ cache) แปลว่ามี credential เก็บไว้; `git push -u origin <branch>` ผ่าน = ใช้ได้จริง (push ได้แล้ว PR endpoint ก็ใช้ token ตัวเดียวกันได้)
  2. **ดึง token โดยไม่ให้หลุดใน output/ประวัติ:** `CRED=$(printf "protocol=https\nhost=github.com\n\n" | git credential fill | sed -n 's/^password=//p')` — อย่า `cat ~/.git-credentials` (มี token เปล่าๆ หลุด)
  3. **PR body เขียนเป็นไฟล์** (เช่น `/tmp/pr_body.md`) แล้ว build JSON ด้วย `python3 -c` + `json.dumps({...})` (title/head/base/body) — กันปัญหา escaping quote/emoji/นิวไลน์ใน shell
  4. **POST สร้าง PR:** `curl -s -o /tmp/pr_response.json -w "%{http_code}" -H "Authorization: token ${CRED}" -H "Accept: application/vnd.github+json" -d "${BODY}" "https://api.github.com/repos/<owner>/<repo>/pulls"` → คาดหวัง `201`; อ่าน `html_url` จาก response
  5. **ล้าง token:** `unset CRED` ท้ายสคริปต์ + อย่า echo token ออกมา
  6. **แจ้ง user:** แนะนำให้รัน `gh auth login -h github.com` เอง เพื่อให้ `gh` กลับมาใช้ได้ (กดรับเองแบบ interactive)
- **Rule:** (1) `gh` token ≠ git token — `gh auth status` เสียไม่เท่ากับ push พัง; ตรวจ `credential.helper` ก่อน (2) ห้าม `cat ~/.git-credentials` / echo token — ใช้ `git credential fill` + `sed` เอาแค่ `password=` แล้ว `unset` (3) สร้าง PR ผ่าน REST `POST /repos/{owner}/{repo}/pulls` {title, head, base, body} + header `Accept: application/vnd.github+json`; `gh` แค่ wrapper ของ API นี้ (4) ชื่อ branch ที่ push แล้ว ต้องตรง `head` ใน PR (5) body ที่มีภาษาไทย/emoji/เครื่องหมายอ้าง → build ผ่าน `json.dumps` ใน python เสมอ ไม่ยัดเข้า `-d` ตรงๆ
- **Date Added:** 2026-08-25

### 🛠️ Excel สรุปรายการนับโอนเงินเป็นรายจ่าย + สร้าง export สมุดรายวัน (General Journal)
- **Context/Problem:** (1) `_build_finance_workbook` คำนวณ `income_total = sum(income)` / `expense_total = sum(expense)` จาก **ทุก** แถว → รายการโอนเงินระหว่างบัญชี (ที่ตั้ง `expense=amount` เพื่อโชว์เงินขาออกในคอลัมน์รายละเอียด) ถูกนับรวมเป็นรายจ่าย → Net Balance (รายรับ−รายจ่าย) ต่ำเกินจริง ทั้งเส้นทาง legacy (`type="โอนเงินระหว่างบัญชี"`) และเส้นทาง v2 (`_format_v2_rows` จัด transfer เป็น `expense` ธรรมดา) (2) ต้องการ export สมุดรายวันทั่วไป (General Journal) ใหม่สำหรับนักบัญชี อ่านจาก `journal_entries JOIN journal_lines JOIN accounting_ledgers` ตรงๆ โดยไม่ผ่านการแปลเป็น TransactionResponse
- **Root Cause:** โอนเงินระหว่างบัญชี = เงินแค่ย้ายภายในห้อง (Dr สินทรัพย์ A / Cr สินทรัพย์ B) ไม่ใช่รายรับหรือรายจ่ายจริง แต่บิล/แถวถูกแสดงเป็นรายจ่ายเพื่อ "เห็นเงินออก" → สรุปต้องกันขาออก แต่แถวรายละเอียดยังเก็บไว้
- **Correct Pattern/Solution:**
  1. **แท็ก transfer ให้รู้กันทุกเส้นทาง** — `_format_row` (legacy) เพิ่มคีย์ `"is_transfer": is_transfer` ในทุกแถว; `_format_v2_rows` ตรวจ transfer ด้วย `t.get("transfer_group_id") is not None` (`_classify_journal_entry` ใส่ให้เฉพาะบิลโอนเท่านั้น) แล้วตั้ง `type="โอนเงินระหว่างบัญชี"` + `category="โอนเงิน"` → ทำให้สองเส้นทางแสดงผลเหมือนกัน
  2. **สรุปคำนวณจากชุดที่กรองแล้ว:** `non_transfer_rows = [r for r in rows if not (r.get("is_transfer") or r.get("type") == "โอนเงินระหว่างบัญชี")]` → `income_total/expense_total/net` คำนวณจากชุดนี้ (แถวรายละเอียด sheet 'ประวัติรายการ' ยังใช้ `rows` เดิม); sheet 'สรุปรายหมวดหมู่' ก็ `continue` ข้าม transfer (กันแถว 0.00)
  3. **Journal export อย่า reuse `_resolve_export_period`** (สร้าง SQL ผูกกับ `T.created_at` + placeholder เริ่ม `$2`) — เขียน helper `_resolve_inclusive_period(month, year, start_date, end_date) -> (start_dt, end_dt, label)` แบบ `DATE(col) >= start AND <= end`; ห้าม start/end กับ month/year พร้อมกัน + กัน `start > end`
  4. **Format สมุดรายวัน:** วน `journal_lines` เรียง `transaction_date, entry_id, line_id`; วันที่/เวลา/Reference/คำอธิบาย/ผู้บันทึก ใส่เฉพาะ **บรรทัดแรกของบิล** (`entry_id != prev`), บรรทัดถัดไปเหลือแค่รหัส/ชื่อบัญชี + เดบิต/เครดิต (เหมือนสมุดรายวันจริง) → ยอดเดบิตรวม = เครดิตเสมอ (มีแถวรวมท้าย); Reference = `REFERENCE_TYPE_LABELS[reference_type] + ' #' + reference_id` (`manual_transaction`→รายการ, `transfer`→โอนเงิน, `student_payment`→ชำระเงิน, `opening_balance`→ยอดยกมา)
  5. **Endpoint ใหม่เป็น GET** `/{target_id}/finance/export/journal` (query: month/year/start_date/end_date) ต่างจาก export เดิมที่เป็น POST body — validation อยู่ที่ service (`month` ไม่มี `year` → ValueError → 400)
- **Tests:** `test_finance_export.py` (regression กันโอนพองยอด legacy+v2: สรุป 500/200/300 ทั้งที่โอน 400 + แถวรายละเอียดยังมีขาโอน 400), `test_finance_journal_export.py` (โครงสร้างไฟล์/คอลัมน์ครบ, Dr=Cr, กลุ่มหัวบิลเฉพาะบรรทัดแรก, กรองเดือน/ช่วง, RBAC, validation), `test_finance_http.py` (GET 200 + cross-room 403 + month ไม่มี year 400)
- **Date Added:** 2026-09-03

### 🛠️ เทส summary ที่ไม่ระบุเดือน "กลายเป็นเทสเก่า" เมื่อเวลาจริงเลย CUTOFF_DATE (2026-09-01) — ยกระดับเป็นบัญชีคู่ หรือยัดวันที่ยุคเก่าให้ชัด
- **Context/Problem:** `get_summary`/`export` **ไม่ระบุ month/year → ตีความเป็น "เดือนปัจจุบัน"** แล้ว route ตาม `period_start >= CUTOFF_DATE` (`CUTOFF_DATE = date(2026, 9, 1)`). เทสที่เคยเขียนยุค Single-Entry (insert เข้า `finance_transactions` ตรงๆ, seed เงินไว้ที่ `finance_accounts.balance`, ไม่สร้าง journal) พอวันจริงของ CI เดินเลย 1 ก.ย. 2026 → ถูกส่งไปอ่าน **journal (v2)** → `net_worth` กลายเป็น 0/300 แทน 1000/400 → fail 3 ตัว (`test_finance.py::test_get_summary_current_month`, `test_get_summary_excludes_transfer_legs`, `test_finance_http.py::test_web_get_summary_and_debtors_200`) **ทั้งที่ไม่เคยแก้โค้ด** (ยืนยันโดยรันบน HEAD เปล่าก็ fail)
- **Root Cause:** ระบบมี "สองยุค" คั่นด้วยวันตัด (real wall clock): เงินตั้งต้น (seed) ของบัญชีก่อนวันตัด **ไม่อยู่ใน journal** — ระบบใหม่คำนวณ Net Worth = `SUM(debit−credit)` ของ ledger ประเภท `asset` สะสมจาก journal → ไม่มี seed = net_worth ต่ำกว่าที่เทสคาด; legacy นับ `SUM(finance_accounts.balance)` ซึ่งรวม seed อยู่แล้ว (สองระบบนับเงินตั้งต้นคนละแบบ)
- **Correct Pattern/Solution:**
  1. **เทสที่ตั้งใจทดสอบระบบใหม่ (ปัจจุบัน) → จำลอง "ยอดยกมา" ให้เหมือน migration จริง** — helper `_provision_opening_balance(pool, room_id, account_id, amount)`: สร้าง/หา `accounting_ledgers` ประเภท asset ผูก `legacy_account_id` (ถ้ายังไม่มีสร้าง code `1{id:04d}`), สร้าง ledger equity code `'3000'` (`ทุน-ยอดยกมา`), แล้ว insert `journal_entries (reference_type='opening_balance')` + 2 `journal_lines` (asset Dr = amount / equity Cr = amount) → Net Worth (v2) นับยอดยกมาเข้า แต่ **ยอดยกมาไม่นับเป็นรายได้งวด** (ถูกกรอง `reference_type <> 'opening_balance'`)
  2. **รายรับ/รายจ่ายต้องผ่าน service แบบ dual-write** (`FinanceService.add_transaction`) ไม่ใช่ insert `finance_transactions` ตรงๆ — `add_transaction` สร้าง asset+revenue/expense ledger และ journal ให้อัตโนมัติ (`_resolve_asset_ledger`/`_resolve_category_ledger` provision ให้เอง); transfer ใช้ `transfer_money` (สร้าง 2 ขา asset: Dr ปลายทาง / Cr ต้นทาง → ไม่มี revenue/expense ledger → สรุป income/expense = 0 และ asset หักล้างกัน net = 0)
  3. **ตัวเลขที่คาดต้องเป็นเลขของระบบใหม่:** Net Worth = ยอดยกมา + รายได้ − รายจ่าย (เช่น 1000 + 300 − 100 = 1200 ไม่ใช่ 1000 แบบ legacy); income/expense/breakdown อ่านจาก ledger ในงวด (journal `transaction_date` DEFAULT `CURRENT_TIMESTAMP` → ไม่ต้อง backdate สำหรับ "เดือนปัจจุบัน")
  4. **เทสที่ตั้งใจเทสระบบเก่า (legacy) → ระบุเดือน/ปีที่ก่อนวันตัดชัดเจน** (เช่น `month=8, year=2026` หรือ `month=1, year=2025`) + backdate `created_at` ของ `finance_transactions` → ผ่าน router ตกรุ่น legacy — ห้ามพึ่ง "ไม่ระบุเดือน" เพราะมันผูกกับ wall clock (ตัวอย่างที่มีอยู่: `test_get_summary_month_year_filter`)
- **Rule:** (1) เทสใดเรียก `get_summary`/export โดย**ไม่ระบุเดือน/ปี** จะ "เน่า" ได้เองเมื่อเวลาจริงผ่าน CUTOFF_DATE → เลือกให้ชัด: ใหม่ = จำลองยอดยกมา + dual-write, เก่า = ยัด date ยุคก่อน cutoff (2) seed เงินของบัญชีต้องมีคู่กันใน journal (`opening_balance`) ไม่งั้น v2 net_worth ไม่ครบ (3) insert ตรงๆ ลง `finance_transactions` ≠ มีผลกับ journal → เทส v2 ต้องเรียก service (add_transaction/transfer_money/confirm_payment) เสมอ (4) helper นี้แยกอยู่ต่อไฟล์เทส (copy) ตามสไตล์ repo
- **Tests:** แก้ 3 ตัวที่ fail เป็นบัญชีคู่ (`test_get_summary_current_month` → net_worth 1200; `test_get_summary_excludes_transfer_legs` → net_worth 1000 ผ่านยอดยกมา + transfer 2 ขา; `test_finance_http.py::test_web_get_summary_and_debtors_200` → net_worth 400 = ยอดยกมา 100 + รายได้ 300) — รันเต็ม 2 ไฟล์ได้ **139 passed**
### 🛠️ Reconciliation Script — กระทบยอด Legacy ↔ บัญชีคู่: ยึด `finance_accounts.balance` เป็นจริง แล้วปรับ journal (equity 3001 เป็นขาสะท้อน)
- **Context/Problem:** ระบบมี 2 ยุคที่ยอด "หลุด" กันได้ (เช่น `_confirm_single_payment` อัปเดต balance เสมอแต่ข้าม dual-write ด้วย `pass` ถ้าไม่มี revenue ledger, หรือ revert รายการเก่าที่ไม่มี journal) → ต้องมีเครื่องมือกระทบยอดให้ยอด 2 ระบบกลับมาตรงกันโดยไม่ต้องไล่แก้ทีละบิล
- **Root Cause:** legacy นับเงินจาก `finance_accounts.balance` (รวม seed/รายการก่อน dual-write) แต่ระบบบัญชีคู่คำนวณ Net Worth จาก `SUM(debit−credit)` ของ ledger ประเภท asset เฉพาะ journal ที่ไม่ void/ไม่ลบ → เงินที่เข้าระบบเดิมแต่ไม่มี journal จะทำให้บัญชีคู่ "ขาด"; รายการ journal ที่ legacy ตัดไปแล้วทำให้บัญชีคู่ "เกิน"
- **Correct Pattern/Solution:**
  1. **ทิศทาง = journal ← legacy เสมอ:** เอา `finance_accounts.balance` (ระบบเดิม) เป็นแหล่งความจริง แล้วเขียนรายการปรับให้ asset-ledger net กลับมาเท่ากับ legacy พอดี (ไม่เคยย้อนกลับ)
  2. **หาผลต่างรายบัญชีด้วย 1 query `LEFT JOIN LATERAL`:** ต่อ asset ledger (โดย `legacy_account_id`, `ORDER BY id LIMIT 1` เผื่อมีซ้ำ) + `SUM(debit−credit)` ของ ledger นั้นโดยกรอง `JE.deleted_at IS NULL AND JE.status <> 'voided'` — **เงื่อนไขเดียวกับ `_get_summary_v2`** (ไม่งั้นวัดเลขคนละชุดกับที่ summary โชว์) และกรอง `FA.deleted_at IS NULL`
  3. **ขาสะท้อนต้องเป็น equity `'3001'` (แยกจาก `'3000'` ทุน-ยอดยกมา):** `diff > 0` → asset Dr / equity Cr (บัญชีคู่ขาด), `diff < 0` → asset Cr / equity Dr (บัญชีคู่เกิน) — เพราะ Net Worth คิดเฉพาะ asset และ income statement นับเฉพาะ revenue/expense → equity mirror ไม่งอเลขที่รายงาน แต่ trial balance ยังสมดุล Dr=Cr
  4. **`reference_type='adjustment'` + metadata ระบุ `finance_account_id`/`direction`** ต่อบัญชี 1 ใบ (กี่บัญชีต่าง = กี่ใบ) → audit/rollback รายบัญชีได้; `_classify_journal_entry` คืน None สำหรับคู่ asset+equity → ไม่โผล่รก list get_transactions
  5. **Idempotent:** รอบสอง diff = 0 (mirror อยู่ equity ไม่แตะ asset) → ไม่สร้างซ้ำ; กัน "เสียง" เลขทศนิยมด้วย `round(diff,4)` + threshold (default 0.01 บาท)
  6. **auto-provision ledger ที่ขาด:** ถ้า ledger_id เป็น None → เรียก `_resolve_asset_ledger` ก่อน insert (บัญชีที่ dual-write ไม่เคย provision); บัญชียอด 0 ไม่มี ledger → ข้าม ไม่สร้างขยะ
  7. **Dry-run default:** CLI `backend/scripts/reconcile_finance.py --room-id N | --server-id N [--apply] [--threshold 0.01]` — default แค่รายงาน; `--apply` เขียนใน transaction เดียว + audit_logs `action='RECONCILE'`
- **Rule:** (1) logic อยู่ `FinanceService.reconcile_balances` (เทสได้ผ่าน db_pool) สคริปต์เป็นแค่ thin CLI เลียนแบบ `migrate_phase2_5_opening_balance.py` (2) วัดผลต่างด้วยเงื่อนไขเดียวกับ summary v2 เสมอ (3) mirror ขาเงิน "พัก" ต้องเป็น equity/liability ไม่ใช่ revenue/expense กันงอ income statement (4) เงินเป็น Decimal → cast float() ก่อนเสมอ, เขียนผ่าน `_insert_journal_entry` (cast+json ให้เอง)
- **Tests:** `test_finance_reconcile.py` 5 ตัว: dry-run แล้ว apply แก้ให้ net==legacy (จำลองรั่วรับเงินไร้ journal), ทิศทาง ledger เกิน (Cr asset), idempotent รอบสอง, auto-provision ledger หาย, server_id resolve + RoomNotFoundError
- **Date Added:** 2026-09-03

### 🐛 SQL — กรอง `JE.status <> 'voided'` ต้องอยู่ใน WHERE ของ subquery ไม่อยู่ใน ON clause ของ LEFT JOIN
- **Context/Problem:** Export Excel แสดงยอดคงเหลือรายบัญชี (เช่น เงินสด) สูงเกินจริง (โชว์ 1,389 แต่หน้าเว็บโชว์ 527) แต่รัน Reconcile แล้วผลต่าง 0 → เพราะคำสั่ง `balances` ใน `_export_transactions_excel_v2`/`_export_transactions_excel_merged` และ `get_trial_balance` (ตอนไม่ระบุ as_of) รวม Debit/Credit ของบิลที่ Revert (void) แล้ว
- **Root Cause:** `COALESCE(SUM(L.debit - L.credit),0) ... LEFT JOIN journal_lines L ... LEFT JOIN journal_entries JE ON L.journal_entry_id = JE.id AND JE.deleted_at IS NULL AND JE.status <> 'voided'` — เงื่อนไขใน **ON clause ของ LEFT JOIN** แค่ทำให้คอลัมน์ JE เป็น NULL เมื่อไม่ตรงเงื่อนไข แต่แถว `journal_lines` ยังคงอยู่ในผลลัพธ์ → `SUM` ยังรวมเส้นของบิลที่ void/deleted อยู่ (เหมือนกันทั้ง `status` และ `deleted_at`)
- **Correct Pattern/Solution:** ใช้ correlated subquery ที่ **JOIN ธรรมดา + กรองใน WHERE** เพื่อให้แถวไม่พึงประสงค์หลุดออกจาก aggregate จริง ๆ:
  ```sql
  SELECT AL.account_name,
         (SELECT COALESCE(SUM(L.debit - L.credit), 0)
          FROM journal_lines L JOIN journal_entries JE ON L.journal_entry_id = JE.id
          WHERE L.ledger_id = AL.id
            AND JE.deleted_at IS NULL AND JE.status <> 'voided') AS net_balance
  FROM accounting_ledgers AL
  WHERE AL.room_id = $1 AND AL.account_type = 'asset' AND AL.is_active = TRUE
  ORDER BY AL.id
  ```
- **Rule:** aggregate ที่ต้อง "ไม่นับ" แถวที่ผูกตารางอ้างอิง (`journal_entries.status`/`deleted_at`) → อย่าใส่เงื่อนไขนั้นใน ON ของ LEFT JOIN; ให้ใส่ใน WHERE ของ aggregate (subquery/LATERAL) — LEFT JOIN ใช้เฉพาะเมื่ออยากได้แถวฝั่งซ้ายที่ไม่มีคู่แล้วได้ SUM=0 ผ่าน COALESCE; สแกนหา pattern เก่าได้ด้วย grep `LEFT JOIN journal_entries JE ON L.journal_entry_id = JE.id`
- **Tests:** (1) `test_finance_export.py::test_export_balances_exclude_voided_journal` — รายได้ 300 (ใช้จริง) + 500 (void) → export เส้นทาง v2 (month/year) และ merged (ไม่กรอง) ต้องโชว์เงินสด = 300 ไม่ใช่ 800 (2) `test_finance_v2_read.py::test_trial_balance_excludes_voided_journal` — งบทดลองไม่ระบุ as_of: Dr/Cr รวม = 300 ไม่ใช่ 800 + ยังยืนยัน as_of หลังงวดกรองถูก
- **Date Added:** 2026-09-03

### 🛠️ Excel Export ระดับ Enterprise (ERP) — ข้อมูล "ลูกหนี้/โปรเจค" เป็น Real-time, sheet Tab ≤ 31 ตัวอักษร, แยก data-fetch ออกจาก builder
- **Context/Problem:** export ไฟล์ Excel 2 แบบเดิมบางเกินไป (management = 3 แผ่น, นักบัญชี = 1 แผ่น) ผู้ใช้ต้องการ "ภาพรวมการเงินทั้งห้อง" + "Full Financial Audit Report" (GL/Trial Balance/PL/Balance Sheet) โดยดึงศักยภาพของตารางที่มี (fee_collections, student_payments, accounting_ledgers, journal_entries) ให้ครบ
- **Root Cause:** builder ผูกกับ "rows ของ transactions" อย่างเดียว; ไม่มี data-fetch กลางให้ sheet โปรเจค/ลูกหนี้/GL/TB/PL/BS; ตั้งชื่อ Sheet ด้วยภาษาไทย+อังกฤษยาว → เกิน Excel limit 31 ตัวอักษร (`ws.title` **raise**) — วัดความยาวด้วย `len()` ก่อนตั้ง
- **Correct Pattern/Solution:**
  1. **แยก data-fetch ออกจาก builder:** helper async รับ `conn` คืน dict ล้วน — `_fetch_collection_register(conn, room_id)` (fee_collections LEFT JOIN student_payments → expected = amount×member, paid, pending, rate) และ `_fetch_accounts_receivable(conn, room_id)` (SP.status='pending' JOIN FC/students/users) เป็น **Real-time "ณ วันที่ export"** ไม่ผูกงวด; ฝั่งบัญชีคู่มี `_fetch_general_ledger(conn, room_id, start_dt, end_dt)` (opening = ก่อน start, period = ในงวด, closing คำนวณ Python), `_fetch_trial_balance_ledgers` (YTD ≤ as_of), `_fetch_income_statement_rows` (revenue = Cr−Dr / expense = **Dr−Cr**), แล้ว `_compose_balance_sheet` พิสูจน์สมการ สินทรัพย์ = ทุน + กำไรสะสม
  2. **เลข "ไม่นับ void/deleted" ทุกที่:** GL/TB/PL/BS aggregate กรอง `JE.deleted_at IS NULL AND JE.status <> 'voided'` ใน WHERE (ดู lesson ด้านบน); opening/period แยกกันด้วย `transaction_date < start` vs `ใน [start,end]` โดยใช้ `$2::timestamptz IS NULL OR ...` ครอบกรณี "ไม่ระบุขอบ"
  3. **Audit Trail ในสมุดรายวัน:** fetch `JE.metadata` แล้ว normalize ก่อน `.get` — asyncpg อาจคืน JSONB เป็น **dict หรือ str ตาม codec** → `if isinstance(raw,str): json.loads(...)`; แสดง `legacy_transaction_id`/`transfer_group_id`/`student_payment_id`/journal UUID/line id ต่อบรรทัด
  4. **ชื่อ Tab สั้น (≤31) แต่ Title ในเซลล์ A1 ใส่ชื่อเต็ม:** เช่น Tab `สมุดรายวัน (General Journal)`/`สมุดบัญชีแยกประเภท (GL)`/`งบแสดงฐานะการเงิน (BS)` แต่ cell A1 = `สมุดรายวันทั่วไป (General Journal) — ห้อง...` — ได้ทั้งสวยงามและไม่โดน ValueError จาก openpyxl
  5. **สี Tab แยกหมวด:** Management = โทนน้ำเงิน, Accounting = เขียวเข้ม/ม่วง (`ws.sheet_properties.tabColor`); ทุกตารางข้อมูลมี zebra + `auto_filter.ref` + `freeze_panes` + ตัวเงิน `#,##0.00`; ห้าม pandas สำหรับ styled export
- **Rule:** (1) ข้อมูล fee_collections/student_payments เป็นข้ามยุค → ใช้ Real-time (มีคอลัมน์ "ณ วันที่" กำกับ) ไม่ filter ตาม CUTOFF_DATE (2) งบ GL/TB/PL/BS อ่านจาก journal ล้วน → `export_journal_excel` ต้อง clamp ช่วงด้วย `_clamp_to_cutoff` และขึ้น note "ข้อมูลเริ่ม 2026-09-01" (3) เปลี่ยน sheet/column layout ของ export = ต้องอัปเดตเทสที่ assert `wb.sheetnames`/index ด้วย (มีทั้ง service-level + HTTP)
- **Tests:** `test_finance_export_enterprise.py` (ใหม่): management 5 แผ่น ตัวเลขโปรเจค/AR ตรง deep DB; accounting 6 แผ่น GL/TB/PL/BS ตรง deep SQL, Dr=Cr สมดุล, audit trail มีค่า, voided ถูกตัด; แก้ sheetname/header index ใน `test_finance_export.py`/`test_finance_v2_read.py`/`test_finance_http.py`/`test_finance_journal_export.py`
- **Date Added:** 2026-09-04

### 🎨 Frontend — เปลี่ยน Design System ทั้งระบบเป็น "Academic Ledger" (stone paper + น้ำเงินเดียว + เส้นบาง)
- **Context/Problem:** ระบบเดิมหน้าตาเป็น gradient/glassmorphism (gradient hero, `backdrop-blur` header, การ์ด `rounded-[2rem] shadow-2xl`, glow blob, `animate-bounce`/`animate-ping`, ปุ่มมีเงาสี) และใช้สีปนกันหลายตระกูล (`slate`/`blue`/`indigo`/`violet`/`emerald`) ทำให้แต่ละหน้าไม่เป็นภาษาเดียวกัน แก้ทีละหน้าไม่คุ้มเพราะ 40+ ไฟล์ต้องออกมาตรงกันหมด
- **Root Cause:** ไม่มี "สัญญาการออกแบบ" กลาง — ต่างคนต่างเลือกสี/เงา/มุมโค้งเอง จึงไม่มีเกณฑ์ว่าอะไรผิด ถ้าต่างคนต่างแก้จะได้ 40 หน้าตาที่ไม่เหมือนกัน
- **Correct Pattern/Solution:**
  1. **ตรึง token ก่อน แล้วค่อยแตะหน้า** — `tailwind.config.js` ประกาศสี `brand-*` (สเกลเดียว), `paper`, `ink` + ฟอนต์ `font-display` (Anuphan) / `font-sans` (Noto Sans Thai) แล้ว **ห้ามใช้สีอื่น**: `slate/gray/zinc/neutral` → `stone-*`, `indigo/violet/purple/blue` → `brand-*`
  2. **ยกคลาสที่ใช้ซ้ำขึ้นเป็น `.class` กลางใน `@layer components`** (`src/assets/main.css`): `.page-card`, `.card-hover`, `.btn-primary`, `.btn-ghost-ui`, `.btn-danger`, `.field`, `.field-label`, `.data-table`, `.chip`, `.eyebrow`, `.page-title`, `.page-lede`, `.section-title`, `.num`, `.page-wrap` — ทำให้ grep ตรวจได้และแก้ที่เดียวกระทบทั้งระบบ
  3. **สร้างคอมโพเนนต์กลาง 3 ตัวใน `src/components/ui/`** — `PageHeader` (eyebrow→h1→lede + slot `#actions`), `StateBlock` (error/empty กรอบเส้นประ), `SkeletonRows` — บังคับให้ทุก view ใช้ ทำให้หัวหน้าและสถานะโหลด/ว่าง/พัง เหมือนกันทั้งระบบ
  4. **เขียน `frontend/DESIGN.md` เป็น "สัญญา" ก่อนกระจายงาน** — 13 ข้อ รวม checklist คำต้องห้ามและตาราง "คลาสกลางใช้เมื่อไหร่" จากนั้นจึง fan-out subagent แปลงทีละกลุ่ม (งานขนานจะได้ผลตรงกัน ไม่ใช่ 40 หน้าตาที่ต่างกัน)
  5. **grep เป็นด่านตรวจสุดท้าย** — `grep -rnE "slate-[0-9]|gray-[0-9]|indigo-[0-9]|blue-[0-9]|bg-gradient|backdrop-blur|rounded-\[2|animate-bounce|animate-ping" src --include=*.vue` ต้องได้ 0 — **ระวัง false positive คำว่า `translate-x-5` มี substring `slate-`** ให้เติม `[^a-z]` ข้างหน้า หรือ `| grep -v translate-`
- **กับดักที่เจอจริงตอนแก้ (สำคัญ):**
  - `body { overflow-x: hidden }` **ทำให้ `position: sticky` พังทั้งแอป** → ใช้ `overflow-x: clip` แทน (ใส่คอมเมนต์เตือนไว้ใน `main.css` แล้ว)
  - มือถือ iOS **ซูมเองเมื่อโฟกัส input ที่ font-size < 16px** → กันด้วย `@media (max-width:640px){ input,select,textarea{ font-size:16px !important } }` และ **ห้าม override ด้วย `text-xs`/`text-sm` บน input ในมือถือ**
  - **Tailwind JIT ไม่สแกนสตริงใน `Swal.fire({ html })`** — คลาสใน HTML ที่ส่งเข้า Swal ใช้ไม่ได้ ถ้าจำเป็นต้องจัดสไตล์ให้ใช้ inline style
  - **ตาราง `w-full` กว้างเกินจอมือถือเสมอ** → ต้องมีสองเรนเดอร์: `hidden lg:block` (`.data-table`) คู่กับ `lg:hidden` (การ์ด) — และทุกกล่องข้อความยาวต้องมี `min-w-0` ที่พ่อ + `truncate` ที่ลูก ไม่งั้น flex จะดันจอล้น
  - **Layout ที่ `h-screen` + ให้ `<main>` เป็นตัว scroll เอง** ทำให้ `sticky top-0` ภายในหน้าทำงานได้ และต้องเว้นที่ให้ bottom tab bar ด้วย `pb-[calc(env(safe-area-inset-bottom)+7rem)]`
- **Navigation:** เปลี่ยนเมนูมือถือจาก left-slide drawer เป็น **Bottom Tab Bar ลอย (5 ช่อง) + FAB กลาง + Bottom Sheet สำหรับเมนูที่เหลือ** — ลบ `md:` ของ sidebar เดิมเป็น `lg:` เพื่อให้แท็บเล็ตได้ tab bar ด้วย
- **Rule:** (1) แก้หน้าตาทั้งระบบ = ตรึง token → ทำคลาสกลาง → ทำคอมโพเนนต์กลาง → เขียนสัญญา → ค่อยกระจายงาน (2) งานขนานต้องกำหนด "คำต้องห้าม" ให้ grep ได้เป็นรูปธรรม ไม่งั้น subagent ตีความคนละทาง (3) **ห้ามแตะ logic/ชื่อตัวแปร/service call/RBAC ระหว่างงานดีไซน์** — เปลี่ยนได้แค่หน้าตา (4) type-check + build ต้องผ่านหลังแปลง (5) ตรวจว่า pass ไม่ได้มาจาก cache: ลบ `node_modules/.tmp` แล้วรัน `npx vue-tsc --build --force`
- **Date Added:** 2026-09-12

### 📱 Frontend — บั๊คมือถือ 3 ตัวที่ "มองไม่เห็น" จนกว่าจะรู้กลไก: หัวข้อถูกบีบ, `sm:p-*` ทับระยะกันแท็บล่าง, และคอมเมนต์ในแท็ก
- **Context/Problem:** ผู้ใช้รายงานว่า "ในโทรศัพท์หลายหน้ามันบั๊ค ตรงหัวข้อของแต่ละหน้า และข้อความต่างๆ ... หลายอย่างมันห่างกันเกินไป ทำให้ดูบวม" — อาการคือหัวข้อหน้าถูกบีบเป็นคอลัมน์แคบ ๆ เตี้ย ๆ ข้างปุ่ม (หัวข้อไทยยาว ๆ ขึ้นบรรทัดละ 1-2 ตัวอักษร) และหน้าที่มีระยะห่างเยอะอ่านแล้วโปร่งเกินไป
- **Root Cause:**
  1. **`flex-1` + `min-w-0` + `flex-wrap` = wrap ไม่มีวันทำงาน** — `PageHeader` เดิมเป็น `flex flex-wrap items-end justify-between gap-3` โดยกล่องหัวข้อเป็น `flex-1` (คือ `flex: 1 1 0%`) และกล่องปุ่มเป็น `shrink-0`
     - `flex-wrap` ตัดสินใจขึ้นบรรทัดใหม่จาก **"outer hypothetical main size"** ซึ่งก็คือ flex-basis (ถูก clamp ด้วย min/max) **ไม่ใช่ความกว้างที่ข้อความต้องการจริง**
     - `flex-1` ทำให้ basis = `0%` และ `min-w-0` ถอด `min-width:auto` ออก → ขนาดตามทฤษฎีของกล่องหัวข้อ = **0px**
     - ดังนั้นผลรวมบรรทัด = `0 + ความกว้างปุ่ม + gap` ซึ่งแทบไม่เคยเกิน container → **wrap ไม่เคย trigger** เบราว์เซอร์จึงเหลือทางเดียวคือ "หด" กล่องหัวข้อ
     - หน้าที่ส่งปุ่ม 2 ปุ่ม (เช่น `ManageActivity` = "ดูรายละเอียด" + "แก้ไขกิจกรรม" ≈ 313px) ทำให้กล่องหัวข้อเหลือ 343−12−313 = **18px** → ได้ริ้วตัวอักษรไทยสูง ~290px
     - **บทเรียน:** `flex-wrap` ช่วยไม่ได้เลยถ้า item ที่ยืดหยุ่นมี basis 0 — ต้องให้มันมี "ความกว้างจริง" ก่อน (ใส่ `min-w-*` กลับ) wrap จึงจะทำงาน
  2. **Tailwind variant layer ทับกันเงียบ ๆ** — `<main>` มีทั้ง `pb-[calc(env(safe-area-inset-bottom)+7rem)]` (base) และ `sm:p-6` ใน class list เดียวกัน
     - Tailwind เรียงลำดับ base → `sm:` → `lg:` ดังนั้นที่ ≥640px `sm:p-6` **เขียนทับ padding-bottom** เหลือ 24px
     - แต่แท็บล่างซ่อนที่ `lg:` (1024px) → ช่วง **640–1023px (iPad portrait, มือถือแนวนอน)** แท็บล่างยังอยู่ แต่พื้นที่กันไว้เหลือ 24px → **แถวล่างสุดของทุกหน้าถูกแท็บล่างบังถาวร เลื่อนหนีไม่ได้** เพราะ padding อยู่ใน scroll container
     - **บทเรียน:** ห้ามใช้ shorthand (`p-*`) รวมกับ arbitrary value ของ property ย่อย (`pb-[...]`) ใน element เดียวกันถ้ามี breakpoint คั่น — ให้แยกเป็น `sm:px-*` / `sm:pt-*` แล้วปล่อย `pb-*` ไว้จนถึง breakpoint ที่องค์ประกอบนั้นหายจริง
  3. **คอมเมนต์ HTML ใส่ในแท็กระหว่าง attribute ไม่ได้** — `<main <!-- ... --> class="...">` ทำให้ Vue compiler โยน `SyntaxError: Illegal '/' in tags` แล้ว **build ล้มทั้งโปรเจกต์** (ไม่ใช่แค่ไฟล์นั้น) ต้องวางคอมเมนต์บรรทัดใหม่ "ก่อน" แท็ก
- **Correct Pattern/Solution:**
  1. **มือถือต้องสลับเป็นคอลัมน์จริง ไม่ใช่พึ่ง wrap** — `PageHeader` ใช้ `flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-end sm:justify-between` ให้หัวข้อได้เต็มความกว้างก่อน แล้วปุ่มค่อยขึ้นบรรทัดใหม่เอง; ที่ `sm:` ต้องเติม `sm:min-w-[16rem]` ให้กล่องหัวข้อมี basis จริง เพื่อให้ `sm:flex-wrap` ทำงานได้จริงเมื่อปุ่มเยอะ
  2. **สเกลตัวอักษรไล่ขึ้น ไม่กระโดด** — `.page-title` เปลี่ยนจาก `text-2xl sm:text-3xl` (24→30px) เป็น `text-[1.375rem] leading-snug sm:text-2xl lg:text-3xl` (22→24→30px)
  3. **`eyebrow` ภาษาอังกฤษซ่อนบนมือถือ** (`hidden sm:block`) — ประหยัด ~21px ทุกหน้า และหัวข้อไทยต้องยืนได้ด้วยตัวเอง
  4. **ปุ่มได้พื้นที่กดขั้นต่ำตามสัญญา** — เติม `min-h-11` (44px) ใน `.btn-primary` / `.btn-ghost-ui` / `.btn-danger` (เดิม `py-2.5` ให้แค่ 40px)
  5. **ความบวมจริงอยู่ที่ "ระยะห่างใน/ระหว่างการ์ด" ไม่ใช่ระยะระหว่างการ์ด** — margin ของ `PageHeader` (`mb-4`) collapse กับ `space-y-4` ของ root view (view root เป็น block div ธรรมดา) ได้ `max(16,16)=16px` **ไม่มีการซ้อนกันเลย** → อย่าไปแก้ `space-y-*` ที่ root ให้ลด `p-*`/`mt-*`/`pt-*` **ภายในการ์ด** ลงหนึ่งขั้นบนมือถือแทน (`p-4 sm:p-5`, `mt-3 sm:mt-4`, `pt-3 sm:pt-4`)
  6. **ความซ้ำคือต้นเหตุความบวมที่ใหญ่ที่สุด** — หน้าที่โชว์ค่าเดียวกัน 2-3 ที่ (บทบาท, ชื่อห้อง, รหัสห้อง) หรือมีลิสต์ทางลัดที่ซ้ำกับเมนูนำทาง ให้เหลือ "บ้านหลังเดียว" ต่อหนึ่งข้อเท็จจริง
- **Rule:** (1) ตรวจ UI มือถือ = ต้องคิดที่ 375px และ **640–1023px** ด้วย ไม่ใช่แค่ 375 กับ desktop (2) อย่าดูแค่ "คลาสที่เขียน" ต้องไล่กลไก flex/ลำดับ layer ของ Tailwind จริง ๆ (3) `flex-wrap` ใช้ไม่ได้ถ้า item มี basis 0 (4) shorthand กับ property ย่อยใน element เดียวกัน = กับดัก (5) คอมเมนต์ HTML ต้องอยู่นอกแท็กเสมอ (6) ก่อนรายงานว่าเสร็จ ต้องรัน `npm run build` จริง — `type-check` ผ่านไม่ได้แปลว่าเทมเพลต parse ผ่าน
- **Date Added:** 2026-09-12

### 🧩 Frontend — แผนที่ lookup ใน Vue template (`Record<string, T>`) พัง type-check เพราะ `noUncheckedIndexedAccess`
- **Context/Problem:** เพิ่มตัวช่วยแปลค่า enum → ป้าย (เช่น `statusMeta(status)` ที่คืน `{ chip, icon, label }` จาก `Record<string, StatusMeta>`) แล้วเรียกใช้ใน template แบบ `statusMeta(room.status).chip` — `vue-tsc` ล้มด้วย `error TS2532: Object is possibly 'undefined'` ที่ทุกบรรทัดที่เรียกใช้
- **Root Cause:** `frontend/tsconfig.app.json` เปิด `noUncheckedIndexedAccess` ไว้ → ทุก index access (`MAP[key]`) มี type เป็น `T | undefined` **ไม่ใช่ `T`** ดังนั้น `STATUS_META[status] || STATUS_META.inactive` ที่เขียนเป็น fallback ก็ยังคืน `T | undefined` อยู่ดี เพราะฝั่งขวาของ `||` เองก็มาจาก index access (`MAP.inactive` ของ Record ที่ index ได้ = `T | undefined`)
- **Correct Pattern/Solution:** แยก fallback ออกมาเป็น const ที่ "ไม่ผ่าน index" แล้วประกาศ type ให้ชัด
  ```ts
  type StatusMeta = { chip: string; icon: string; label: string }
  const STATUS_FALLBACK: StatusMeta = { chip: 'bg-stone-100 text-stone-600', icon: 'bi-slash-circle-fill', label: 'ปิดใช้งาน' }
  const STATUS_META: Record<string, StatusMeta> = { active: {...}, pending: {...}, inactive: STATUS_FALLBACK }
  const statusMeta = (status: string) => STATUS_META[status] ?? STATUS_FALLBACK   // → StatusMeta แน่นอน
  ```
  ถ้าฝั่งขวาเป็น literal string / primitive อยู่แล้ว (เช่น `ROLE_LABELS[role] || role || 'นักเรียน'`) ไม่ต้องทำอะไร เพราะ union collapse เหลือ `string` เอง
- **Rule:** (1) helper ที่อ่านจาก `Record<>` แล้วคืน object และถูกเรียกใน template → ต้องมี fallback ที่เป็น const ประกาศ type ไว้ ไม่ใช่ตัวที่ได้จาก index (2) `type-check` เป็นด่านแรกที่จับเรื่องนี้ ไม่ใช่ runtime — รัน `npx vue-tsc --noEmit -p tsconfig.app.json` หลังแก้ template ทุกครั้ง
- **Date Added:** 2026-09-12

### 📱 Frontend — `truncate` บน "ข้อมูลที่อ่านอย่างเดียว" = ซ่อนข้อมูลถาวรบนมือถือ
- **Context/Problem:** ตอนจัดหน้าให้กระชับ มีการเติม `truncate` ให้ป้ายยาว ๆ เพื่อกันล้น ซึ่งถูกต้องสำหรับ "ชื่อรายการในลิสต์ที่กดเข้าไปดูเต็มได้" แต่ผิดสำหรับ "ค่าที่แสดงครั้งเดียวจบ" เช่น แถวข้อมูลส่วนตัวใน modal หรือตัวอย่างประกาศ — ข้อความที่ถูกตัดจะ **ไม่มีทางดูเต็มได้เลย** เพราะมือถือไม่มี hover (ไม่มี tooltip) และไม่มีหน้าไหนให้เข้าไปดูต่อ
- **Root Cause:** `truncate` = `overflow:hidden; text-overflow:ellipsis; white-space:nowrap` ตัดสินที่ "บรรทัดเดียว" ไม่สนใจว่าผู้ใช้จะได้เห็นส่วนที่เหลือหรือไม่ — มันจึงปลอดภัยก็ต่อเมื่อ "ปลายทางอื่น" มีข้อมูลนั้นจริง
- **Correct Pattern/Solution:** ถามว่า "ถ้าตัดแล้ว ผู้ใช้ไปดูเต็มได้ที่ไหน" ถ้าไม่มีคำตอบ → ใช้ `break-words` (หรือ `break-words leading-snug`) ให้ขึ้นบรรทัดใหม่แทน แลกความสูงของแถวกับความครบของข้อมูล
  - เปลี่ยนจริงในรอบนี้: `ParticipantInfoModal` (แถวข้อมูลส่วนตัว) และ `SendMessage` (ตัวอย่างหัวข้อประกาศ) → `truncate` เป็น `break-words`
  - ที่ยังคง `truncate` ไว้ถูกต้อง: ชื่อห้อง/ชื่อนักเรียนในลิสต์ เพราะกดเข้าไปดูหน้าถัดไปได้
- **Rule:** `truncate` ใช้ได้กับ "ลิสต์ที่กดเข้าไปดูได้" เท่านั้น — ข้อมูลอ่านครั้งเดียวจบ (modal, ตัวอย่าง, KPI) ต้อง `break-words`
- **Date Added:** 2026-09-12

### 🤖 Process — แปล enum เดียวกันด้วยเอเจนต์ขนานกัน = ข้อความไม่ตรงกันข้ามหน้า
- **Context/Problem:** งานนี้กระจายแก้ 42 ไฟล์ให้เอเจนต์หลายตัวพร้อมกัน แต่ละตัวต้อง "แปลค่า enum อังกฤษเป็นป้ายไทย" เอง ผลคือ **ค่าเดียวกันถูกแปลคนละแบบในคนละหน้า** โดยไม่มีใครผิด:
  - `class_role = secretary` → `Lobby.vue` + `StudentList.vue` เขียน `'เลขานุการ'` แต่ `stores/auth.ts` + `StudentProfile.vue` + `RoadmapView.vue` เขียน `'เลขานุการ (เรขา)'`
  - `students.status = inactive` → `Lobby.vue` เขียน `'ระงับการใช้งาน'` แต่ `StudentList.vue` เขียน `'ปิดใช้งาน'` (และร้าน filter ของ StudentList ผูกกับ `'ปิดใช้งาน'` ไปแล้ว)
  - `students.status = active` → `'ใช้งานอยู่'` (Lobby) vs `'ใช้งาน'` (StudentList)
  - chip `ADMIN` / `STAFF` ยังเป็นอังกฤษ ดิบ ๆ ข้างป้ายบทบาทไทยที่เพิ่งแปลเสร็จในหน้าเดียวกัน
- **Root Cause:** `ROLE_LABELS` ถูกประกาศซ้ำ **6 ที่** ในโปรเจกต์ (`stores/auth.ts` ประกาศไว้แต่ **ไม่ export** จึงใช้ร่วมไม่ได้) → ไม่มี single source of truth ให้ทุกเอเจนต์อ้าง ทำให้การแปลขนานกันกลายเป็นการแปลอิสระ
- **Correct Pattern/Solution:** หลังงานที่กระจายให้หลายเอเจนต์ **ต้องมีรอบเก็บกวาดข้อความข้ามไฟล์** — วิธีจับที่ได้ผลจริงคือ grep ตัวป้าย (ไม่ใช่ตัว enum) ทั้งโปรเจกต์แล้วเทียบ:
  ```bash
  grep -rn "เลขานุการ" src/            # เจอทั้ง 'เลขานุการ' และ 'เลขานุการ (เรขา)'
  grep -rn "ปิดใช้งาน\|ระงับการใช้งาน" src/
  grep -rn "> ADMIN\|> STAFF" src/     # จับ chip ที่ยังไม่แปล
  ```
  แล้วยึด "ฝั่งที่ข้อความอื่นผูกอยู่แล้ว" เป็นมาตรฐาน (เช่น StudentList มี filter ที่เขียน `'ปิดใช้งาน'` → ใช้ `'ปิดใช้งาน'`) ไม่ใช่ยึดฝั่งที่แก้ทีหลัง
- **Rule:** (1) งานแปลข้อความที่กระจายหลายเอเจนต์ ต้องมี "รอบเก็บกวาดข้ามไฟล์" เป็นขั้นบังคับ ไม่ใช่หวังว่าแต่ละตัวจะตรงกันเอง (2) เวลาจะรวมข้อความที่ขัดกัน ให้ดูว่าฝั่งไหนมีโค้ดอื่นอ้างถึงอยู่แล้ว แล้วยึดฝั่งนั้น (3) ทางแก้ระยะยาวคือ export `ROLE_LABELS` จาก `stores/auth.ts` แล้วให้ทุกหน้า import — ตอนนี้ยังไม่ได้ทำเพราะเป็นการ refactor ที่แตะ store
- **Date Added:** 2026-09-12

### 📄 Frontend — เปลี่ยน "จำนวนแถวต่อหน้า" ต้องรีเซ็ต/หนีบ page ด้วย ไม่งั้นได้ "ไม่พบรายการ" ปลอม
- **Context/Problem:** `TransactionHistory.vue` มี select จำนวนแถวต่อหน้าที่ผูก `v-model="filters.limit"` ตรง ๆ ผู้ใช้ที่อยู่หน้า 5 แล้วเปลี่ยน limit จาก 50 เป็น 100 จะเห็น **"ไม่พบรายการ"** ทั้งที่ข้อมูลมีอยู่
- **Root Cause:** หน้าถูกคำนวณจาก `offset = (currentPage - 1) * limit` พอ limit โตขึ้น จำนวนหน้าจริงลดลง (200 แถว: 50/หน้า = 5 หน้า → 100/หน้า = 2 หน้า) แต่ `currentPage` ยังเป็น 5 → offset 400 เกินช่วงข้อมูล → backend คืน 0 แถวอย่างถูกต้อง แล้ว UI ตีความเป็น empty state
- **จุดที่พลาดได้ง่าย:** ไฟล์นี้มี `applyFilters()` ที่ `currentPage.value = 1` อยู่แล้ว ทำให้ดูเหมือนปัญหาถูกจัดการแล้ว แต่ select **ไม่ได้เรียก `applyFilters`** — มันผูก `v-model` ตรง ๆ แล้วพึ่ง watcher รวม `watch([currentPage, () => filters.value.limit])` ซึ่งเปลี่ยน limit โดยไม่แตะ page
- **Correct Pattern/Solution:** แยก watcher ของ limit ออกมา แล้วหนีบ page ก่อนดึงข้อมูล โดยให้ watcher ของ page เป็นคนดึง (กันยิงซ้ำสองรอบ)
  ```ts
  watch(currentPage, () => { fetchTransactions(); });

  watch(
    () => filters.value.limit,
    () => {
      if (currentPage.value !== 1) {
        currentPage.value = 1; // watcher ของ currentPage จะดึงข้อมูลให้ (ยิงครั้งเดียว)
        return;
      }
      fetchTransactions();
    }
  );
  ```
- **Rule:** ตัวควบคุมที่เปลี่ยน "ขนาดหน้า" (limit / per_page / page_size) ต้องรีเซ็ตหรือหนีบ page เสมอ และถ้ามี watcher รวมหลาย source ให้ตรวจว่าการเปลี่ยน source หนึ่งไม่ได้ทิ้ง source อื่นไว้ค่าเก่า
- **Date Added:** 2026-09-12

### 🐛 Timezone — `datetime` แบบ naive เทียบกับคอลัมน์ `timestamptz` = asyncpg ตีความเป็น "เวลาท้องถิ่นของเครื่อง" ไม่ใช่ UTC (งบการเงินกินข้อมูลข้ามวัน)
- **Context/Problem:** งบการเงินทุกตัว (trial balance / income statement / balance sheet / export) สร้างขอบเขตเวลาด้วย `datetime.combine(d, dtime(23, 59, 59))` แล้วส่งเป็น parameter เทียบกับ `journal_entries.transaction_date` (timestamptz) → **ใน container ที่ `TZ=UTC` (ซึ่งคือภาพ production) งบของวันที่ 1 ก.ย. แอบนับรายการถึง 06:59:59 ของวันที่ 2 ก.ย. ตามเวลาไทย** ⇒ รายการที่บันทึกตี 1:30 ของวันถัดไปโผล่ในงบของเมื่อวาน; รายงานเดียวกันให้ตัวเลขคนละชุดระหว่างเครื่อง dev (TZ=Asia/Bangkok, ถูกโดยบังเอิญ) กับ container (ผิด)
- **Root Cause:** asyncpg เข้ารหัส `datetime` ที่ **ไม่มี tzinfo** เป็นเวลาท้องถิ่นของโปรเซส (`obj.astimezone(utc)`) **ไม่ใช่** UTC อย่างที่มักเข้าใจ พิสูจน์ด้วย `-e TZ=Etc/GMT-7`: `datetime(2026,9,1,23,59,59)` → `2026-09-01 16:59:59+00:00` (= `naive.astimezone(utc)` เป๊ะ) ส่วนใน container `TZ=UTC` ค่าเดียวกันกลายเป็น `2026-09-01 23:59:59+00:00` = `2026-09-02 06:59:59+07:00` → เกินมา 7 ชั่วโมง. อาการนี้ **ตรวจไม่เจอ** ถ้ารันเทสใน container TZ=UTC ด้วย seed ที่เวลากลางวัน (12:00) เพราะไม่ข้ามเส้นวัน
- **Correct Pattern/Solution:** สร้างขอบเขตวันเป็น **tz-aware เวลาไทย** เสมอ ผ่าน helper กลางใน `services/finance/helpers.py` — ห้าม `datetime.combine(...)` เปล่า ๆ อีก:
  ```python
  def _thai_day_start(d: date) -> datetime:      # 00:00:00+07:00  → ใช้กับ `>= $n`
      return datetime.combine(d, dtime.min, tzinfo=THAI_TZ)
  def _thai_day_end(d: date) -> datetime:        # 23:59:59.999999+07:00 → ใช้กับ `<= $n`
      return datetime.combine(d, dtime.max, tzinfo=THAI_TZ)
  def _thai_next_day_start(d: date) -> datetime: # (d+1) 00:00:00+07:00 → ใช้กับ `< $n`
      return datetime.combine(d + timedelta(days=1), dtime.min, tzinfo=THAI_TZ)
  ```
  ใช้ `dtime.max` ไม่ใช่ `23:59:59` เพื่อไม่ให้รายการวินาทีสุดท้ายของวันหลุดจากเงื่อนไข `<` (ช่องโหว่ที่ `get_trial_balance` มีอยู่ก่อนแล้ว)
- **Rule:** (1) **ห้ามส่ง `datetime` naive เป็น parameter ที่เทียบกับคอลัมน์ `timestamptz`** — ต้องมี `tzinfo` เสมอ (สำหรับเวลาไทยใช้ `THAI_TZ`) (2) `_naive_thai_dt()` ยังใช้ได้กับการเทียบ **naive ↔ naive** (เช่น `finance_transactions.created_at` กับ `CUTOFF_DATE`) แต่ห้ามใช้ปนกับ timestamptz (3) ขอบเขตวันของ "รายงาน" ต้องเขียนเป็น helper กลาง **ไม่กระจาย `datetime.combine` ตามไฟล์** — บั๊กนี้อยู่พร้อมกัน 4 จุด (reporting.py ×3, export.py ×1) เพราะต่างคนต่างเขียน (4) ฝั่ง SQL ยังมี `DATE(JE.transaction_date)` ที่แปลงตาม **session TimeZone** ซึ่งเป็นความหมายที่สาม — ระวังอย่านับว่ามันเท่ากับสองแบบข้างบน
- **Tests:** `test_finance_statements.py` §`[TIMEZONE]` — 6 เทสต์ที่ seed รายการ "ตี 1:30 เวลาไทย" (UTC ยังเป็นวันก่อนหน้า) แล้วยืนยันว่ามันไม่โผล่ในงบของวันก่อน: `test_as_of_window_is_bangkok_scoped` (parametrize 3 วัน × TB+BS), `test_day_boundary_is_exact_at_bangkok_midnight` (23:59:59 นับ / 00:00:00 วันถัดไปไม่นับ), `test_income_statement_end_date_is_bangkok_scoped`, `test_export_balance_sheet_period_is_bangkok_scoped`, `test_thai_day_bound_helpers_are_tz_aware_and_pin_correct_instants` (l็อกค่าที่ถูกต้องไว้โดยไม่ต้องพึ่ง DB — จับได้ทันทีถ้ามีคนถอด `tzinfo` ออก). A/B พิสูจน์แล้ว: **5 ใน 7 พังกับโค้ดเดิม** โดยพังด้วยอาการที่ถูกต้อง (`as_of=2026-09-01 ควรเห็นเงินสด 0.0 แต่ได้ 111.0`)
- **Date Added:** 2026-09-13

### 🐛 Finance — `_compose_balance_sheet` ฮาร์ดโค้ด `liability_total = 0.0` → `is_balanced` เป็นเท็จหลอก ๆ บนเอกสารที่พิมพ์ออกมา
- **Context/Problem:** งบแสดงฐานะการเงิน (ทั้งในหน้าเว็บใหม่และแผ่น BS ในไฟล์ Excel) ขึ้นธง **"ไม่สมดุล"** ตลอดกาลทันทีที่ห้องสร้าง liability ledger ตัวแรก ทั้งที่งบทดลอง (trial balance) รายงานว่าสมดุล — เพราะหัวตารางที่พิมพ์ออกมาอ้างสมการ `สินทรัพย์ = หนี้สิน + ส่วนของเจ้าของ + กำไรสะสม` แต่โค้ดรวมฝั่งขวาแค่ `equity + retained` โดยไม่บวกหนี้สิน ⇒ **สัญญาณเตือนเท็จบนเอกสารที่นักบัญชีอ่าน** ซึ่งอันตรายกว่าไม่มีสัญญาณเลย
- **Root Cause:** `_compose_balance_sheet` เดิมเป็นฟังก์ชันที่ถูกเรียกจาก Excel export เท่านั้น จึงไม่มีใครสังเกตว่า `liability_total` ถูกฮาร์ดโค้ดเป็น `0.0` และ `is_balanced` ถูกเทียบกับ `total_equity_side` (ไม่รวมหนี้สิน) — พอมี liability ledger ตัวแรกที่มียอดจริง สมการพังทันที
- **Correct Pattern/Solution:** คำนวณหนี้สินจริงจาก `tb["ledgers"]` ที่ `account_type == 'liability'` โดยใช้ค่า `balance` ที่ `_fetch_trial_balance_ledgers` ให้มาแล้ว (เป็น `Cr − Dr` ⇒ **หนี้สินมาเป็นบวกอยู่แล้ว ห้ามกลับเครื่องหมายซ้ำ**) แล้วเพิ่มคีย์ `total_liabilities_and_equity = liability_total + equity_total + retained` และเทียบ `is_balanced` กับคีย์นี้ — คง `total_equity_side` ไว้ตามความหมายเดิมเพื่อไม่ให้ผู้ใช้เดิมพัง
- **Rule:** (1) ตัวเลขที่ **หัวตารางอ้างถึง** ต้องถูกคำนวณจริง ไม่ใช่ฮาร์ดโค้ดเป็น 0 แล้วเขียนคอมเมนต์ว่า "ยังไม่มี" (2) `is_balanced` ต้องเทียบกับ **ทุกองค์ประกอบที่พิมพ์ออกมา** ไม่ใช่ subset (3) `account_type` ของ `accounting_ledgers` **ไม่มี CHECK constraint** (มีแค่คอมเมนต์) → ใส่ `else` ที่ครอบ "ประเภทที่ไม่รู้จัก" ไว้เสมอ; ตัดออกจากทุกฝ่ายโดยเจตนา (ให้ `is_balanced` เป็น False = เห็นสัญญาณ) **ดีกว่า** เงียบ ๆ ไปรวมเป็นค่าใช้จ่ายแล้วได้ True ทั้งที่เงินถูกจัดประเภทผิด
- **Tests:** `test_finance_statements.py::test_balance_sheet_equation_holds_with_liability_ledger` (สร้าง liability ledger +`Dr expense / Cr liability` → `liability_total > 0` และ `is_balanced is True`) — **A/B พิสูจน์แล้วว่า 5 เทสต์พังกับ `_compose_balance_sheet` เวอร์ชันก่อนแก้** และ `test_export_balance_sheet_sheet_lists_liabilities` (แผ่น BS ต้องมีบรรทัดหนี้สินรายตัว + "รวมหนี้สิน" = 300 ไม่ใช่ 0.0) คู่กับ `test_export_balance_sheet_flags_unbalanced_when_equation_really_breaks` (ธงต้อง**ไม่ได้**เขียวตลอด — สร้างสมการพังจริงด้วยบรรทัดเดี่ยวที่ไม่มีคู่)
- **Date Added:** 2026-09-13

### 🐛 Routers — `from models.finance_schemas import *` ทำให้การเพิ่ม `__all__` ในไฟล์ schema พังทั้ง router
- **Context/Problem:** `routers/finance/reporting.py` และ `routers/finance/export.py` import schema แบบ wildcard (`from models.finance_schemas import *`) อยู่ก่อนแล้ว ⇒ พอเพิ่ม F1 schemas แล้วอยากจัดบ้านด้วยการใส่ `__all__` ใน `finance_schemas.py` ทั้งสอง router พังทันทีที่ import ด้วย `NameError: name 'date' is not defined` (wildcard ที่มี `__all__` จะ **ไม่** ดึงชื่อที่ `__all__` ไม่ได้ระบุ ซึ่งรวมถึง helper/stdlib ที่โค้ดเดิมพึ่งพาโดยบังเอิญ เช่น `date`, `datetime` ที่ import ไว้ในไฟล์ schema)
- **Root Cause:** `import *` เดิมทำหน้าที่เป็น "import ทุกอย่างที่ module นั้นมองเห็น" ซึ่งรวม stdlib ที่ re-export โดยไม่ได้ตั้งใจ → การเพิ่ม `__all__` เปลี่ยนสัญญาแบบ breaking ทันทีโดยไม่มีใครรู้
- **Correct Pattern/Solution:** **ห้ามเพิ่ม `__all__`** ใน `models/finance_schemas.py` จนกว่าจะเปลี่ยน router ทั้งสองเป็น explicit import ก่อน — เขียนคอมเมนต์เตือนไว้ที่หัวไฟล์ schema (มีอยู่แล้ว) และถ้าจำเป็นต้องจัดบ้านจริง ให้เปลี่ยน router เป็น explicit import **ก่อน** แล้วค่อยใส่ `__all__`
- **Rule:** เพิ่ม `__all__` ให้ module ที่มีคน `import *` อยู่ = การเปลี่ยนแปลงแบบ breaking; grep `import \*` ก่อนทุกครั้ง
- **Tests:** เทสต์ HTTP ของ F1 ใน `test_finance_statements.py` (`test_statements_without_explicit_date_return_200` parametrize ครบ 3 path) จะ import router ทั้งสองตัว ⇒ พังทันทีถ้ามีคนใส่ `__all__`
- **Date Added:** 2026-09-13

### 🧪 Tests — เทสต์ export ที่ assert ด้วย **index ของคอลัมน์/แถว** เน่าเงียบ ๆ เมื่อ layout ขยับ (แต่ assert ด้วย **ป้ายชื่อ** ก็ยังเน่าได้ถ้าป้ายถูกเติม suffix)
- **Context/Problem:** `test_finance_export_enterprise.py` ล้ม 5 เทสต์และ `test_finance_journal_export.py` ล้มอีก 1 เทสต์บน `main` **ก่อน**งาน F1 เริ่ม — ตรวจด้วย `git stash` A/B แล้วว่าเป็นเทสต์เน่ามาจาก commit `44b5499` (Update export.py) ไม่ใช่ regression ของงานเรา
- **Root Cause:** สองสาเหตุพร้อมกัน — (1) `_find_row(tb_rows, 0, "รวมทั้งสิ้น")` ค้น **คอลัมน์ A** แต่ป้ายย้ายไปอยู่ **คอลัมน์ B** (index 1) ⇒ คอลัมน์ A เป็น `None`; และ (2) ป้ายถูกเติม suffix เป็น `"รวมทั้งสิ้น (Grand Total)"` ⇒ เทียบแบบเป๊ะไม่เจอ; ส่วน `test_finance_journal_export.py` เป็น **ชื่อ sheet drift** (`'สมุดรายวัน (General Journal)'` vs `'สมุดรายวันทั่วไป (GJ)'` ที่ `export.py` ตั้งจริง)
- **Correct Pattern/Solution:** หาแถวด้วย **ป้ายชื่อแบบ "มีอยู่ข้างใน"** ไม่ใช่เทียบเป๊ะ และค้นให้ครบทุกคอลัมน์ที่ป้ายอาจอยู่ — helper สองตัวใน `test_finance_statements.py`:
  ```python
  def _find_row(rows, col, needle):            # เทียบเป๊ะ — ใช้เมื่อป้ายนิ่งแล้ว
  def _find_row_containing(rows, col, fragment): # "fragment in r[col]" — ทนการเติม suffix
  ```
  และเมื่อต้องอ่านค่าจากคอลัมน์ ให้ยืนยัน index ของคอลัมน์นั้นด้วยเทสต์แยก ไม่ใช่เดาจาก `values`
- **Rule:** (1) เทสต์ที่ผูกกับ index ของเซลล์จะพังทุกครั้งที่ layout ขยับ → ผูกกับ **ป้าย** (2) แต่ป้ายก็ขยับได้ → ใช้ "contains" และ **อย่า assert ทั้งสตริง** (3) เจอเทสต์ล้มบน branch ที่เราไม่ได้แตะ → พิสูจน์ด้วย `git stash` A/B **ก่อน**สรุปว่าเป็น regression ของเรา แล้ว **รายงานให้ผู้ใช้ตัดสิน** ว่าจะแก้ assert ให้ตรงกับโค้ดหรือแก้โค้ด — การเปลี่ยน assert ให้ตรงกับโค้ดเป็นการตัดสินใจเชิงผลิตภัณฑ์ ไม่ใช่ bug fix
- **Tests:** `test_finance_statements.py::_find_row_containing` ถูกสร้างเพราะเคสนี้โดยตรง; เทสต์ใหม่ `test_export_balance_sheet_sheet_lists_liabilities` / `test_export_balance_sheet_flags_unbalanced_when_equation_really_breaks` เขียนด้วยป้ายชื่อล้วน
- **Date Added:** 2026-09-13

### 🧪 Tests — `clean_database` เป็น autouse + `TRUNCATE ... CASCADE` ⇒ fixture ที่สร้าง room/user ต้อง **function-scoped** และห้าม hardcode id
- **Context/Problem:** `docs/rules/testing.md` อ้างถึง `admin_headers` (discord 999 = admin) แต่ `backend/tests/conftest.py` **ไม่มี** มาก่อน → ต่างไฟล์ต่างสร้าง user/room เอง ซ้ำ ๆ; พอเพิ่ม fixture จริงแล้วเทสต์ใหม่ยิง 403 `"คุณไม่ได้เป็นสมาชิกที่ใช้งานอยู่ในห้องเรียนนี้"` เพราะสร้าง room ของตัวเองด้วย `_insert_room` แล้วยิงด้วย `admin_headers` (ซึ่งเป็นสมาชิกของ **ห้องอื่น**)
- **Root Cause:** `require_member(conn, room_id, user_id)` **ไม่ bypass ให้ `is_admin`** (ต่างจาก `require_permission` ที่ bypass ทั้ง `SUPER_ADMIN_ID` และ `is_admin`) ⇒ ต้องมีแถว `students` ที่ `status='active'` ในห้องนั้นจริง ๆ; และ `clean_database` เป็น `autouse=True` + `TRUNCATE TABLE users, rooms CASCADE` **ก่อนทุกเทสต์** ⇒ fixture ระดับ session/module จะถูกล้างทิ้งกลางทาง
- **Correct Pattern/Solution:** fixture แบบ function-scoped ที่สร้าง user + room + แถว `students` ของตัวเอง (`_provision_auth_context`) แล้วให้เทสต์ใช้ `admin_headers.room_id` เป็นห้องเป้าหมาย — **ไม่สร้างห้องใหม่แยกจาก header**; `TRUNCATE ... CASCADE` **ไม่ reset sequence** ⇒ ledger/user/room id ไต่ขึ้นเรื่อย ๆ ข้ามเทสต์ **ห้าม hardcode id เด็ดขาด**
- **Rule:** (1) `require_member` ≠ `require_permission` — ตัวแรกต้องการแถว `students` จริง `is_admin` ไม่ช่วย (มีเทสต์ล็อกไว้: `test_statements_is_admin_does_not_bypass_require_member`) (2) เทสต์ที่ยิง HTTP ด้วย header fixture ต้องใช้ `headers.room_id` เป็นห้อง (3) fixture ที่แตะ DB ต้อง function-scoped เสมอเพราะ `clean_database` เป็น autouse
- **Tests:** `test_finance_statements.py` — `test_statements_allow_plain_member` / `test_statements_forbid_non_member` / `test_statements_is_admin_does_not_bypass_require_member` (parametrize ครบ 3 path) + `test_statements_unknown_room_returns_404`
- **Date Added:** 2026-09-13

### 🕐 Dates — แก้ขอบเขตเวลาแบบ **ไม่ครบทุกจุดในไฟล์เดียวกัน** ทำให้ไฟล์ที่เคย "ผิดเหมือนกันทั้งไฟล์" กลายเป็น "ขัดแย้งกันเองในไฟล์เดียว"
- **Context/Problem:** งาน F1 แก้ขอบเขตวันที่จาก naive datetime → tz-aware เวลาไทย 4 จุด (`reporting.py` ×3, `export.py` ×1 สำหรับ `_fetch_*`) แต่ **เหลืออีกจุดในไฟล์เดียวกัน**: ชีต "สมุดรายวันทั่วไป (GJ)" ใน `export.py` ยังกรองด้วย `DATE(JE.transaction_date) >= $n` ⇒ รายการที่บันทึก 00:00–07:00 น. เวลาไทยของวันหัว/ท้ายช่วง **หลุดจากชีต GJ แต่ยังถูกนับในชีต GL/TB/IS/BS** (เจอด้วย adversarial review หลัง commit แรก ไม่ใช่ด้วยเทสต์)
- **Root Cause:** `DATE(x)` บนคอลัมน์ **`timestamptz`** จะแปลงเป็น TimeZone ของ **session** ก่อนตัดวัน — DB ตั้ง `TimeZone = UTC` ⇒ ขอบเขตผิดไป 7 ชั่วโมง; ก่อนแก้ทั้ง `_fetch_*` (naive → asyncpg ตีเป็น host-local = UTC) และ `DATE()` (session = UTC) **ตรงกันโดยบังเอิญ** จึงไม่ขัดกันเอง (ผิดพร้อมกันทั้งไฟล์) แต่พอแก้ข้างเดียว ความไม่ตรงกัน 7 ชั่วโมงก็โผล่ **ระหว่างชีตในไฟล์เดียว** — ตรวจจับได้ยากกว่าตอนที่ผิดทั้งไฟล์
- **Correct Pattern/Solution:** ใช้ขอบเขตชุดเดียวกับ `_fetch_income_statement_rows` (`JE.transaction_date >= lower_dt` / `<= upper_dt` โดย `lower_dt = _thai_day_start(...)`, `upper_dt = _thai_day_end(...)`) — **ห้ามใช้ `DATE()` กับคอลัมน์ timestamptz เด็ดขาด**
  - ⚠️ **แก้ความเข้าใจเดิม (พบทีหลัง — ดูบทเรียนถัดไป):** ตอนแรกสรุปว่า `DATE(T.created_at)` ของ `finance_transactions` "ถูกต้องแล้ว" เพราะคอลัมน์เป็น `TIMESTAMP` (naive) จึงไม่มีการแปลง TZ — **ครึ่งเดียวถูก**: มันไม่แปลง TZ จริง แต่ค่าที่ *เก็บ* ในคอลัมน์นั้นเป็น **UTC wall clock** ⇒ `DATE()` ได้ **วันตาม UTC** ซึ่งก็ยังไม่ใช่วันไทยอยู่ดี · **"ไม่แปลง TZ" ≠ "ถูกต้อง"** ต้องถามต่อว่า *ค่าที่เก็บเป็นโซนไหน* ไม่ใช่แค่ *ชนิดคอลัมน์คืออะไร*
- **Rule:** (1) แก้ bug ขอบเขตเวลา ให้ **grep หาทุกจุดที่เทียบวันที่ในไฟล์/โมดูลเดียวกันก่อน** แล้วแก้ให้ครบในรอบเดียว (2) `DATE(col)` บน `TIMESTAMPTZ` ผิดเพราะแปลงตาม session TZ — **ห้ามใช้**; บน `TIMESTAMP` naive ไม่แปลง TZ แต่ **ผลจะถูกหรือไม่ขึ้นกับว่าเก็บค่าอะไรไว้** ⇒ ต้องพิสูจน์ด้วย probe (3) เมื่อไฟล์เดียวประกอบตัวเลขจากหลาย query ที่ใช้ขอบเขตคนละแบบ ให้ **assert ไขว้กัน** ว่ายอดของชีตหนึ่งเท่ากับอีกชีตหนึ่ง (4) การแก้ที่ "ถูกกว่าเดิมแต่ไม่ครบ" อาจ **แย่กว่าเดิม** เพราะเปลี่ยน "ผิดสม่ำเสมอ" เป็น "ขัดแย้งกันเอง"
- **Tests:** `test_finance_statements.py::test_export_journal_sheet_matches_other_sheets_bangkok_bounds` — ยืนยันสองชั้น: รายการ 03:00 น. ไทยของวันแรกช่วงต้องอยู่ในชีต GJ และยอดรวม GJ ต้องเท่างบทดลองในไฟล์เดียวกัน — **A/B พิสูจน์แล้วว่าเทสต์นี้พังกับโค้ดก่อนแก้ โดยรายงานว่าเจอ `'ทุนตีสามวันที่ 1 ต.ค.'` แทน `'ทุนตีสามวันที่ 1 ก.ย.'`** (รายการถูกย้ายเดือนทั้งเดือน)
- **Date Added:** 2026-09-13

### 🧭 Timezone — **`TIMESTAMP DEFAULT CURRENT_TIMESTAMP` ไม่ได้แปลว่า "เวลาไทย"** และการแก้ TZ บางส่วนทำให้ **คนละ endpoint ใช้ปฏิทินคนละใบ**
- **Context/Problem:** หลังแก้งบการเงิน (F1) ให้ใช้เส้นแบ่งวันเวลาไทยแล้ว มาตรวจทั้งโมดูลตามกฎ "grep หาทุกจุด" จึงพบ `_get_transactions_v2()` (`services/finance/transactions.py`) ยังใช้ `DATE(JE.transaction_date)` ⇒ **งบการเงินกับหน้าประวัติรายการใช้ปฏิทินคนละใบ**: รายการที่บันทึก 03:00 น. ไทยวันที่ 1 ก.ย. ไปโผล่ใน **งบกันยายน** แต่ไปอยู่ **ประวัติเดือนสิงหาคม** — ยอดไม่ตรงกันข้ามหน้าจอ
- **Root Cause:** สองชั้นซ้อนกัน (ก) `DATE()` บน `timestamptz` ตัดวันตาม **session TimeZone** ซึ่งเป็น UTC (ข) ที่ร้ายกว่าคือ `finance_transactions.created_at` เป็น `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` — ค่าที่ `CURRENT_TIMESTAMP` คืนมาเป็น `timestamptz` แล้วถูก **แปลงเป็น session TZ (= UTC)** ก่อนเก็บ ⇒ คอลัมน์นี้เก็บ **UTC wall clock** ไม่ใช่เวลาไทย · คอมเมนต์ในแผนที่เขียนว่า *"ใช้ `T.created_at::date` (naive Bangkok)"* จึง **ไม่ตรงความจริง** และ`_naive_thai_dt()` ก็ตีความ naive นั้นว่าเป็นเวลาไทยทั้งที่เป็น UTC (ส่งผลกับ sort และ `cutoff_dt` ของ merge ด้วย)
- **Correct Pattern/Solution:** **อย่าเชื่อคอมเมนต์/เอกสาร — พิสูจน์ด้วย probe** ก่อนตัดสินว่าคอลัมน์ naive เก็บโซนไหน:
  ```sql
  CREATE TEMP TABLE _probe (c TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
  INSERT INTO _probe DEFAULT VALUES;
  SELECT c, now() AT TIME ZONE 'UTC', now() AT TIME ZONE 'Asia/Bangkok' FROM _probe;
  ```
  เทียบว่าค่าที่เก็บตรงกับตัวไหน · ส่วน `journal_entries.transaction_date` เป็น `timestamptz DEFAULT CURRENT_TIMESTAMP` และ `_insert_journal_entry` (`ledger.py:152`) **ไม่ส่งค่านี้เลย** ⇒ เป็น **instant จริง** ⇒ การเทียบกับเส้นแบ่งวันไทย (`_thai_day_start`/`_thai_day_end`) **ถูกต้อง**
- **Rule:** (1) **`TIMESTAMP` ไม่ได้หมายถึงเวลาไทย** — `DEFAULT CURRENT_TIMESTAMP` บนคอลัมน์ naive จะเก็บ **UTC** ถ้า session TZ เป็น UTC (2) `DATE(col)` ที่ "ไม่แปลง TZ" ยังอาจให้วันผิดได้ ถ้าค่าที่เก็บเป็น UTC ⇒ **พิสูจน์ด้วย probe ทุกครั้ง** (3) **การแก้ TZ บางส่วนทำให้เกิดความขัดแย้ง *ข้าม endpoint* ไม่ใช่แค่ในไฟล์เดียว** — แก้ที่หนึ่งแล้วต้องถามว่า *หน้าจออื่นที่โชว์ข้อมูลชุดเดียวกันใช้ขอบเขตอะไร* (4) **ห้าม pin พฤติกรรมไว้กับ default ของ image** — ถ้าไม่มีที่ไหนใน repo ตั้ง `TimeZone` ของ Postgres ให้ตั้งให้ชัด ไม่งั้น dev/test/prod อาจได้ตัวเลขต่างกันโดยไม่มีใครรู้ (5) **การเปลี่ยนปฏิทินของ endpoint ที่ ship แล้ว = การตัดสินใจเชิงผลิตภัณฑ์ ไม่ใช่ bug fix** — โดยเฉพาะเมื่อฝั่ง legacy ต้องแก้ที่ *ข้อมูล* ไม่ใช่แค่ query (บวก 7 ชั่วโมง หรือ migrate) ⇒ รายงานให้ผู้ใช้ตัดสิน
- **Tests:** ยังไม่มีเทสต์ล็อกพฤติกรรมนี้ (เจตนา — รอผู้ใช้ชี้ขาดปฏิทินก่อน) · บันทึกเป็นงานค้าง #11 พร้อมหลักฐาน probe
- **Date Added:** 2026-09-13

### 🧾 Tests — ก่อนเชื่อว่า "เทสต์ที่ล้มเป็นของเดิม" ต้อง **A/B ด้วย subset** และ **อย่าเชื่อจำนวนที่บันทึกไว้ก่อนหน้า**
- **Context/Problem:** บันทึกของเซสชันก่อนระบุว่า "มีเทสต์เก่าล้มบน `main` อยู่ 6 ตัว รอผู้ใช้ตัดสิน" ⇒ ผมรัน full suite แล้วได้ **`14 failed, 638 passed`** ไม่ใช่ 6 · ถ้าเชื่อบันทึกเดิมจะสรุปผิดสองทาง: (ก) เข้าใจว่าตัวเองทำ regression 8 ตัว (ข) หรือรายงานผู้ใช้ผิดจำนวน
- **Root Cause:** **จำนวนที่บันทึกไว้ก่อนหน้าไม่น่าเชื่อถือ** — มันมาจากการวัดที่ไม่ครบ (ไม่ได้รันเต็มชุด) แต่ถูกเขียนลงเอกสารราวกับเป็นข้อเท็จจริง ⇒ ตัวเลขที่ "สืบทอด" ต่อกันมาจะกลายเป็นสมมติฐานที่ไม่มีใครตรวจ; อีกทั้ง full suite ใช้เวลา **23 นาที** (1404 วิ) จึงไม่ควรสตาร์ทใหม่ทั้งชุดเพียงเพื่อตอบว่า "ใครทำให้พัง"
- **Correct Pattern/Solution:** A/B แบบ **subset** เจาะจงเฉพาะไฟล์ที่ล้ม โดย `git stash push -- <ไฟล์ backend ที่แก้>` (ไม่ stash เทสต์/conftest เพื่อไม่ให้ fixture หาย) → รันเฉพาะไฟล์ที่ล้ม → `git stash pop`:
  ```bash
  git diff > /tmp/backup.patch           # สำรองก่อน (กัน stash pop พลาด)
  git stash push -m ab -- <ไฟล์ที่แก้>
  docker compose -p classroom-management -f <abs>/docker-compose.test.yml run --rm --no-deps \
    test_runner sh -c "python -m pytest -q --tb=no /app/tests/<ไฟล์ที่ล้ม>"
  git stash pop
  diff -q /tmp/backup.patch <(git diff) && echo OK   # ยืนยันว่างานกลับมาเหมือนเดิม
  ```
  **เกณฑ์ตัดสิน:** ชื่อเทสต์ที่ล้มต้อง **ตรงกันเป๊ะทั้งเซ็ต** ไม่ใช่แค่จำนวนเท่ากัน — ถ้าจำนวนเท่ากันแต่ชื่อต่าง = ยังมี regression ซ่อนอยู่
  **ผลจริงรอบนี้:** baseline ให้ 9 + 5 = **14 ตัว ชื่อตรงกันทั้งหมด** ⇒ งานใหม่ไม่ทำของเดิมแตกเลย · **เสริมหลักฐานอิสระ:** `git diff` ของ `export.py` ไม่มีการเรียก `create_sheet`/`.title`/`remove()` เลย และ sheet ที่เทสต์บ่นถึง **มีอยู่บน HEAD แล้ว**
- **Rule:** (1) ตัวเลข "เทสต์เก่าล้มอยู่ N ตัว" ที่สืบทอดมา **ต้องวัดใหม่ก่อนใช้** อย่ารายงานต่อโดยไม่ตรวจ (2) ใช้ **subset A/B** เมื่อ full suite แพง — และต้องเทียบ **ชื่อเทสต์** ไม่ใช่แค่จำนวน (3) `git stash push -- <path>` เจาะจงไฟล์ แล้ว **backup เป็น patch ก่อนเสมอ** พร้อม verify หลัง pop (4) "เทสต์ล้มเรื่องชื่อ sheet/index" มักเป็น rot จริง — ตรวจด้วยว่าโค้ดที่เทสต์บ่นถึงมีอยู่บน HEAD หรือไม่ (5) การนับให้ลงตัว: `652 − 49 (เทสต์ใหม่) = 603 เดิม = 589 ผ่าน + 14 ล้ม` — ตรวจเลขแบบนี้จับการนับผิดได้
- **Tests:** N/A (บทเรียนกระบวนการ) — หลักฐานคือตาราง A/B ใน `~/.claude/plans/finance/02-F1-statements.md`
- **Date Added:** 2026-09-13

### 🕐 Timezone — หลังตัดสินใจยึด "เวลาไทย" ต้องแก้ **สองทิศทาง**: ขาเข้า (SQL) และขาออก (API) — ขาออกนี่คือตัวที่ผู้ใช้ **เห็น** ผิด
- **Context/Problem:** หลังย้ายทั้งโมดูลการเงินไปปฏิทินไทยแล้ว รายการ legacy ยังโชว์เวลาเพี้ยน 7 ชั่วโมงบนหน้าจอ ทั้งที่ query กรองถูกแล้ว และแม้ frontend จะระบุ `timeZone: 'Asia/Bangkok'` ไว้ก็ตาม
- **Root Cause:** **JavaScript ตีความ ISO string ที่ไม่มี offset ว่าเป็นเวลาท้องถิ่นของเบราว์เซอร์** — `new Date("2026-09-01T03:00:00")` = 03:00 น. **ตามเวลาเครื่องผู้ใช้** แล้ว `toLocaleString('th-TH', {timeZone:'Asia/Bangkok'})` ก็ยังได้ 03:00 เพราะค่าที่ parse เข้ามา "ไม่มีโซน" ให้แปลง · ฝั่ง legacy คืน `created_at` เป็น naive (Pydantic serialize เป็น `"…T03:00:00"`) ขณะที่ฝั่ง journal คืน aware (`+00:00`) ⇒ **สัญญา API ไม่สม่ำเสมอ**: รายการจากสองยุคแสดงเวลาต่างกัน 7 ชั่วโมงในลิสต์เดียวกัน
- **Correct Pattern/Solution:** ตั้งชื่อทิศทางให้ชัดแล้วใช้ helper กลางคู่กันใน `services/finance/helpers.py` (มีบล็อก `[TIMEZONE]` อธิบายกำกับ):
  - **ขาเข้า (เทียบขอบเขตใน SQL):** *param-unwrap* — บังคับ tz ฝั่ง **parameter** แล้วแปลงกลับเป็น UTC wall-clock
    `T.created_at >= ($2::timestamptz AT TIME ZONE 'UTC')` โดยส่ง `_thai_day_start(d)` (aware) เป็น `$2`
    ใช้ helper `_thai_day_start`/`_thai_day_end`/`_thai_next_day_start` ชุดเดียวกับคอลัมน์ timestamptz ⇒ **หนึ่งชุดขอบเขตสำหรับทั้งสองชนิดคอลัมน์** · ยัง sargable และไม่พึ่ง session TimeZone
  - **ขาออก (ส่งออก API):** `_as_utc(v)` ติด `tzinfo=UTC` ให้ค่า naive **ก่อน** ส่งออก ⇒ Pydantic ได้ `+00:00` ⇒ `new Date()` แปลงเป็นเวลาไทยถูก
  - **ห้าม**เรียก `.astimezone(THAI_TZ)` ตรง ๆ กับค่า naive — Python ตีความเป็น **เวลาท้องถิ่นของเครื่องที่รันโค้ด** ⇒ container TZ=UTC ให้ผล "ถูกโดยบังเอิญ" แต่เครื่อง dev ที่ TZ=Asia/Bangkok เพี้ยน 7 ชม. (บั๊กที่ CI มองไม่เห็น) ต้อง `.replace(tzinfo=timezone.utc)` **ก่อน** เสมอ
- **Rule:** (1) คอลัมน์ `TIMESTAMP` (naive) ที่เขียนด้วย `NOW()`/`CURRENT_TIMESTAMP` เก็บ **UTC wall-clock** ⇒ ทั้งอ่านและเขียนต้องมีท่าแปลงที่ชัด (2) **การย้ายปฏิทินต้องตรวจ "ขอบเขตของ API" ด้วย ไม่ใช่แค่ query** — ชนิดของ `datetime` ที่ออก JSON คือส่วนหนึ่งของสัญญา: naive กับ aware ให้ผลต่างกัน 7 ชม. บนเบราว์เซอร์ (3) ค่า naive ที่หลุดออก API = บั๊กที่ **เทสต์ backend มองไม่เห็น** (backend เทียบกันเองยังถูก) แต่ผู้ใช้เห็นทันที ⇒ ต้องมีเทสต์ยืนยัน `tzinfo is not None` (4) ตัวเขียนฝั่ง SQL ปลอดภัยอยู่แล้ว: ทุกการเขียนลงคอลัมน์ naive มาจาก `NOW()`/`DEFAULT` **ไม่เคยมาจาก `datetime` ของ Python** ⇒ กับดัก asyncpg (encode naive ตามเวลาท้องถิ่น) ไม่ถูกกระตุ้น
- **Tests:** `test_finance_v2_read.py::test_router_boundary_aug31_vs_sep01` ล็อกกติกาการเก็บด้วย `assert stored == datetime(2026, 8, 31, 16, 59, 59)` + `assert stored.hour == 16` (ถ้าเก็บเป็นเวลาไทยเลขชั่วโมงต้องเป็น 23) และยืนยันวินาทีสุดท้ายของ 31 ส.ค. ไทย กับวินาทีแรกของ 1 ก.ย. ไทย ถูกคืนมาคนละฝั่งของเส้นตัด
- **Date Added:** 2026-09-13

### 📊 Finance — เทียบ `date` กับคอลัมน์ `timestamptz` = Postgres แปลงเป็น **เที่ยงคืน UTC (07:00 ไทย)** ⇒ ยอด "เดือนนี้" ของ dashboard ไม่ตรงกับงบกำไรขาดทุน
- **Context/Problem:** ระหว่างตรวจทั้งโมดูลตามกฎ "grep หาทุกจุด" พบ `_get_summary_v2()` (`services/finance/reporting.py`) ส่ง `date(year, month, 1)` / ต้นเดือนถัดไป เข้าเงื่อนไข `JE.transaction_date >= $2 AND < $3` ตรง ๆ — ไม่มีใครสังเกตเพราะ **ตัวเลขยังออกมาสมเหตุสมผล** แค่ขอบเดือนเพี้ยน
- **Root Cause:** `JE.transaction_date` เป็น `timestamptz` แต่ parameter เป็น `date` ⇒ Postgres cast เป็น `timestamptz` ที่ **เที่ยงคืน UTC** = **07:00 น. เวลาไทย** ⇒ ช่วงที่ถูกนับจริงคือ 07:00 ของวันที่ 1 ถึง 07:00 ของวันที่ 1 เดือนถัดไป · รายการที่บันทึก **00:00–07:00 น. ไทย** ของวันแรก/วันสุดท้ายของเดือนจะตกไปอยู่เดือนผิด — **และไม่ตรงกับงบกำไรขาดทุนที่ใช้ `_thai_day_start`** ⇒ สองหน้าจอของเดือนเดียวกันรายงานยอดต่างกัน
- **Correct Pattern/Solution:** แปลงขอบเขตเป็น instant ไทยด้วย helper เดียวกับที่อื่น ก่อนส่งเป็น parameter:
  ```python
  start_dt = _thai_day_start(start_d)   # ไม่ใช่ start_d (date) ตรง ๆ
  end_dt = _thai_day_start(end_d)       # ขอบบนแบบไม่รวม → ต้นเดือนถัดไป
  ```
  และ `get_income_statement()` มีกับดักเดียวกันอีกจุด: `query_start` ออกมาจาก `_clamp_to_cutoff()` เป็น **`date` เปล่า ๆ** แล้วถูกใช้เทียบกับ `transaction_date` ขณะที่ `end_bound` ใช้ `_thai_day_end` อย่างถูกต้องแล้ว ⇒ อสมมาตร ซ่อมด้วย `_thai_day_start(query_start)`
- **Rule:** (1) **`date` vs `timestamptz` ไม่ error — มัน cast ให้ แล้วได้คำตอบผิดแบบเงียบ ๆ** ⇒ ตรวจ "ชนิดของทั้งสองฝั่ง" ทุกครั้งที่เขียนเงื่อนไขช่วงวันที่ (2) เมื่อไฟล์เดียวมีหลาย query ที่กรองช่วงเดียวกัน **ขอบเขตต้องมาจาก helper ตัวเดียวกันทั้งหมด** — จุดที่ลืมมักเป็นจุดที่ตัวแปรผ่าน `_clamp_*` แล้วถูกใช้ต่อโดยไม่แปลง (3) อาการของบั๊กชนิดนี้คือ "ตัวเลขดูสมเหตุสมผลแต่ไม่ตรงกันข้ามหน้าจอ" ⇒ วิธีจับคือ **assert ไขว้** ให้สองเส้นทางรายงานยอดเดียวกัน
- **Tests:** เทสต์เดิม **จับบั๊กนี้ไม่ได้** เพราะทุกตัวตั้ง `transaction_date` ไว้กลางเดือน (เช่น `'2026-10-10'` = 07:00 น. ไทย) ซึ่งห่างจากขอบเดือนหลายวัน ⇒ ความเพี้ยน 7 ชั่วโมงที่ขอบไม่ปรากฏ · การจะจับได้ต้องมีรายการที่ **00:00–07:00 น. ไทยของวันที่ 1 หรือวันสุดท้ายของเดือน** แล้วเทียบยอดกับอีกเส้นทาง (`test_finance_statements.py` เป็นชุดที่ทำแบบนั้น)
- **Date Added:** 2026-09-13

### 🧪 Tests — เทสต์ Excel export ที่ผูกกับ "ชื่อ/ลำดับแผ่น + index ของแถวรวม" เน่าพร้อมกัน **6 ตัวจาก commit เดียว** และวิธีซ่อมให้ไม่เน่าซ้ำ
- **Context/Problem:** หลัง `export.py` ถูกแก้ (เพิ่มแผ่น `สรุปรายเดือน (Monthly)` และเปลี่ยนชื่อแผ่นเป็น `สมุดรายวันทั่วไป (GJ)`) เทสต์ **15 ตัว** ล้ม แต่ตัวที่ทำให้สับสนคือ **6 ตัวในไฟล์เดียวล้มที่บรรทัดเดียวกัน** (`_read_journal` helper) ⇒ ดูเหมือนเป็นบั๊กใหญ่ ทั้งที่เป็น rot ของเทสต์ตัวเดียว
- **Root Cause:** helper กลาง assert **ชื่อ+ลำดับแผ่นแบบทั้งชุด** เป็นด่านแรก ⇒ เทสต์ทุกตัวที่เรียก helper ตายที่จุดเดียวกัน **ก่อน** จะได้ตรวจเนื้อข้อมูล ⇒ และเมื่อแก้ด่านแรกได้ ก็ยังมี mismatch ซ่อนอยู่ข้างหลังอีก 2 ชั้นซึ่งยังไม่มีใครเห็น (ป้ายหัวคอลัมน์ถูกเปลี่ยนชื่อ และ **ป้ายแถวรวมย้ายคอลัมน์**)
- **Correct Pattern/Solution:** ซ่อมเป็นชั้น ๆ แล้ว **อย่าหยุดที่ assert แรกที่ผ่าน**:
  1. **ชื่อ/ลำดับแผ่น** — ให้ตรงกับ `wb.create_sheet(...)`/`.title` ในโค้ดจริง
  2. **ป้ายหัวคอลัมน์** — เทียบกับ `j_headers` ในโค้ดจริง (ป้ายถูก rename: `Reference`→`อ้างอิง (Ref)`, `เดบิต (บาท)`→`เดบิต (Dr.)` ฯลฯ)
  3. **แถวรวม** — หาด้วย **คำขึ้นต้นของป้าย** ไม่ใช่ `==` และที่ **index ที่ถูกต้อง**: `if isinstance(row[3], str) and row[3].startswith("รวมทั้งสิ้น")` (ป้ายอยู่ **คอลัมน์ D/index 3** ไม่ใช่ A — ช่อง A ของแถวนั้นว่าง) และมี suffix `" (Grand Total)"`
  4. เพิ่ม helper `_find_row_containing(rows, col, fragment)` คู่กับ `_find_row` สำหรับป้ายที่ถูกเติม suffix
- **Rule:** (1) helper ที่ assert โครงสร้างทั้งชุด (ชื่อ/ลำดับแผ่น) **กลบความล้มเหลวที่อยู่ลึกกว่า** ⇒ พอผ่านด่านแรก ต้องรันซ้ำและอ่าน failure ถัดไปเสมอ อย่าประกาศว่าจบ (2) assert ป้ายด้วย `startswith`/`in` ไม่ใช่ `==` เมื่อป้ายมีแนวโน้มถูกเติม suffix (3) **`row[0]` ไม่ใช่ที่อยู่ของป้ายเสมอไป** — ตรวจว่าโค้ดเขียนป้ายลง `column=` ใด (4) `list(ws.values)` ของ openpyxl ให้แถวสั้นได้ ⇒ indexing เกินจำนวนคอลัมน์เป็น `IndexError` ไม่ใช่ `AssertionError` — อาการคนละแบบ อย่าสับสน (5) ข้อมูลที่คำนวณแล้วไม่ถูกเขียนลงไฟล์คือ **dead data**: พบ `journal_line_id` ถูกใส่ใน `journal_rows` แต่ตัวเขียนแผ่นไม่เคยเขียนคอลัมน์นั้น ⇒ บรรทัดที่เป็น entry เดียวกันแยกกันไม่ได้ด้วย UUID · **รายงานผู้ใช้ ไม่แก้เอง** เพราะการเพิ่มคอลัมน์กลับ = เปลี่ยนเอกสารที่ ship แล้ว
- **Tests:** `test_finance_journal_export.py` (6), `test_finance_export_enterprise.py` (4), `test_finance_http.py` (2), `test_finance_export.py` (1), `test_finance_v2_read.py` (2) — ทั้งหมดแก้ให้ตรงโค้ดปัจจุบัน **ไม่แตะ `export.py`** (ตรวจ git แล้วว่า `44b5499` คือ commit ที่ตั้งใจเปลี่ยนชื่อ/เพิ่มแผ่น และ mismatch ของหัวคอลัมน์มีมาก่อนหน้านั้นแล้ว ⇒ ฝั่งเทสต์คือฝั่งที่เน่า)
- **Date Added:** 2026-09-13

### ⚠️ Finance — **KNOWN GAP**: แถว legacy-only ที่ "วันที่ไทย" ข้ามเส้นตัด มองไม่เห็นจากทั้งสองผู้อ่าน (ช่วงเปลี่ยนผ่าน ~7 ชั่วโมง)
- **Context/Problem:** หลังย้ายเส้นแบ่งยุคจาก UTC เป็นไทย ผู้อ่านสองฝั่งแบ่งงานกันแบบ **ไม่ทับและไม่มีช่องว่างตาม *วันที่ไทย*** (legacy cap = `_thai_day_end(31 ส.ค. ไทย)`, journal floor = `_thai_day_start(1 ก.ย. ไทย)`) — แต่มีแถวประเภทหนึ่งที่ **ทั้งสองฝั่งไม่รับ**
- **Root Cause:** แถวที่ถูกเขียนลง `finance_transactions` **ก่อน dual-write เริ่มทำงานจริง** (~7 ชั่วโมงหลังเที่ยงคืน) แต่ **เวลาไทยของมันข้ามเส้นไปแล้ว** ⇒ ไม่มี journal คู่กัน และถูก cap ฝั่ง legacy ตัดออก ⇒ ยอดของรายการนั้น **หายจากประวัติ** (แต่ยังอยู่ใน DB — ไม่ใช่ข้อมูลหายจริง) · ก่อนการย้ายเส้น ระบบใช้เส้น UTC จึงยังเห็นแถวกลุ่มนี้ปนอยู่ในฝั่ง legacy ⇒ **การย้ายเส้นทำให้เกิดการเปลี่ยนแปลงเชิงพฤติกรรม ไม่ใช่แค่จัดหมู่ใหม่**
- **Correct Pattern/Solution:** **ยังไม่แก้** — ทางเลือกที่มีเหตุผลคือ (ก) backfill journal ให้แถวกลุ่มนี้ หรือ (ข) เปลี่ยนผู้อ่าน legacy จาก "cap ด้วยวันที่" เป็น "ไม่มี journal คู่กัน" (`NOT EXISTS` บน `journal_entries.metadata->>'legacy_transaction_id'`) · ข้อ (ข) **แก้เองไม่ได้** เพราะ (1) กลุ่มโอนเงินใช้ journal เดียวร่วมกันสองขา ⇒ `NOT EXISTS` แบบตรง ๆ จะทำให้ขาหนึ่งหาย (2) เปลี่ยน endpoint ที่ ship แล้วและโปรไฟล์ performance ของมัน ⇒ **ต้องให้ผู้ใช้ตัดสิน**
- **Rule:** (1) **การย้ายเส้นแบ่งยุคต้องตอบให้ได้ว่า "แถวที่ตกในรอยต่อเป็นของใคร"** ไม่ใช่แค่พิสูจน์ว่าสองฝั่งไม่ทับกัน (2) การ partition ที่ "ไม่ทับและไม่มีช่องว่าง" ตามเกณฑ์ใหม่ **ยังมีรูได้** ถ้าแถวบางประเภทไม่มีคีย์ที่ใช้แบ่งทั้งสองฝั่ง (ที่นี่คือแถวที่ไม่มี journal) (3) เขียนเทสต์ที่ **ล็อกช่องที่รู้อยู่** ไว้ด้วยชื่อที่บอกชัด (`test_known_gap_…`) พร้อมคอมเมนต์ว่า "ถ้ามีการแก้ ค่าที่คาดหวังจะเปลี่ยน → ให้เขียนเทสต์ใหม่ อย่างัดให้กลับ" — ดีกว่าปล่อยให้ช่องนี้ไม่มีร่องรอยในโค้ด
- **Tests:** `test_finance_v2_read.py::test_known_gap_legacy_only_row_in_thai_september_is_invisible` — deep verify ว่าแถวยังอยู่ใน DB (1 แถว) และห้องนั้นไม่มี `journal_entries` เลย (0 แถว) แต่ `get_transactions` คืน `total_count == 0`
- **Date Added:** 2026-09-13

### 📅 Frontend — ค่าเริ่มต้นของตัวกรองเดือนจาก `new Date().getMonth()` = **ปฏิทินของอุปกรณ์ผู้ใช้** ไม่ใช่ของไทย (เปิดหน้ามาผิดเดือนทั้งหน้า)
- **Context/Problem:** หลังย้ายทั้งระบบมาอยู่บนปฏิทินไทย พบว่า `FinanceDashboard.vue` seed ตัวกรองจาก `new Date().getMonth() + 1` / `new Date().getFullYear()` ⇒ เครื่องที่ TZ ไม่ใช่ UTC+7 **เปิดหน้ามาที่เดือนผิด แล้วติดป้ายเดือนไทยทับตัวเลขของอีกเดือน** และขัดกับหน้าพี่น้อง `FinancialStatements.vue` ที่ seed จาก `todayIso()` (ไทย) ⇒ สองหน้าการเงินตอบคำถาม "ตอนนี้เดือนอะไร" ไม่ตรงกัน
- **Root Cause:** `new Date()` สร้างจากนาฬิกา **ของอุปกรณ์** และ `getMonth()`/`getFullYear()` คืน **ชิ้นส่วนเวลาท้องถิ่น** ของอุปกรณ์นั้น ⇒ ค่าที่ seed ถูกส่งเข้า `getSummary(room, month, year)` ตรง ๆ แล้วคืนตัวเลขของเดือนนั้นออกมา **สอดคล้องกันเองทั้งหน้า** (ป้ายกับตัวเลขตรงกัน) ⇒ **ดูไม่ออกว่าผิด** ถ้าไม่รู้ว่าวันนี้ที่ไทยเป็นเดือนอะไร
  - เครื่อง **นำหน้าไทย** (UTC+9): ช่วง ~2 ชม. สุดท้ายของเดือนไทย อุปกรณ์เป็นวันที่ 1 ของเดือนถัดไปแล้ว → เปิดมาที่เดือนถัดไป
  - เครื่อง **ตามหลังไทย** (UTC, US): ช่วงต้นวันที่ 1 ตามไทย อุปกรณ์ยังเป็นเดือนที่แล้ว → เปิดมาที่เดือนก่อน
- **Correct Pattern/Solution:** รวมคำตอบของ "วันนี้เดือนอะไร" ไว้ **ที่เดียว** ใน `utils/period.ts` แล้วอ่านผ่าน `todayIso()` (ซึ่งใช้ `Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Bangkok' })` อยู่แล้ว) — ห้ามประกอบ `Date` เอง:
  ```ts
  export const todayThaiYearMonth = (): { year: number; month: number } => {
    const iso = todayIso();                       // 'YYYY-MM-DD' ตามเวลาไทย
    return { year: Number(iso.slice(0, 4)), month: Number(iso.slice(5, 7)) };
  };
  ```
  ใช้ `slice`+`Number` ไม่ destructure จาก array เพราะ `noUncheckedIndexedAccess: true` ทำให้ได้ `number | undefined` · แก้ **ทุกจุดที่ตอบคำถามเดียวกัน** ไม่ใช่แค่จุดที่ผู้ใช้เจอ: ตัว seed, `yearOptions` (ต้องเป็นปีไทยชุดเดียวกับค่าที่ seed ไม่งั้นปีที่เลือกอาจหลุดออกจาก dropdown), getter/setter fallback ของ `PeriodPicker`, และ fallback ของ `referenceDate` ตอน ISO เพี้ยน
- **Rule:** (1) **`new Date()` เปล่า ๆ ในโค้ด frontend = ปฏิทินของอุปกรณ์** — ใช้ได้เฉพาะกับสิ่งที่ "เวลาของผู้ใช้" เป็นคำตอบที่ถูก (เช่น แสดง relative time) แต่ **ห้ามเด็ดขาด**กับสิ่งที่ backend จะเอาไปตัดข้อมูล (2) อาการของบั๊กชนิดนี้คือ **หน้าสอดคล้องกันเอง** ⇒ การอ่านโค้ดแบบ "ค่าที่ seed ถูกส่งต่อไปที่ไหน" มองไม่เห็น ต้องถามว่า "ค่านี้หมายถึงปฏิทินของใคร" (3) ตรวจ **ทุกจุดที่ตอบคำถามเดียวกัน** — จุดที่อันตรายกว่าคือ `yearOptions` เพราะมันไม่แสดงอาการจนถึงขอบปี (4) helper ที่ seed ไม่ควรเป็น `new Date()` ซ้ำ ควรอ่านจาก helper กลางตัวเดียว ไม่งั้นแหล่งความจริงแตกเป็นสองที่
- **Tests:** `frontend/src/utils/__tests__/period.spec.ts` — ล็อกด้วย instant ที่ **วันที่ไทยไม่ตรงกับวันที่ UTC** (`2026-09-30T18:00:00Z` = 1 ต.ค. ไทย) แล้วยืนยันว่าได้เดือน 10 **พร้อม assert ว่าปฏิทิน UTC ยังเป็นเดือน 9** ⇒ เทสต์แยกสองพฤติกรรมออกจากกันได้จริง ไม่ใช่ผ่านเพราะบังเอิญ TZ ของ process ตรง · A/B proof (รันจริง 3 TZ): `TZ=UTC` และ `TZ=America/New_York` ให้ OLD = `2026-09` แต่ NEW = `2026-10-01` ❌ ต่างกัน (ส่วน `TZ=Asia/Tokyo` ตรงกันโดยบังเอิญ) ⇒ **เทสต์ต้องไม่พึ่ง TZ ของเครื่องรัน**
- **Date Added:** 2026-09-13

---

### 🩹 Finance — แถว Legacy ที่ "วันที่ไทย" ข้ามเส้นตัดแล้วแต่ไม่มี journal = **แถวที่ไม่มีผู้อ่านฝั่งใดรับ** (หายจากประวัติทั้งที่ข้อมูลอยู่ครบ)
- **Context/Problem:** หลังแยกผู้อ่านสองฝั่งตาม **วันที่ไทย** (legacy = ก่อน `CUTOFF_DATE = 2026-09-01`, journal = ตั้งแต่วันนั้นเป็นต้นไป + merge cap ที่ 31 ส.ค.) พบว่าแถวที่ถูกบันทึกในช่วง **~7 ชม. แรกของวันที่ 1 ก.ย. ตามเวลาไทย** (ก่อนที่โค้ด dual-write จะขึ้นจริง) มี "วันที่ไทย" อยู่ฝั่ง v2 แล้ว แต่ **ยังไม่มี journal คู่** ⇒ ฝั่ง legacy ถูก cap ออก ฝั่ง v2 ไม่มีอะไรให้อ่าน ⇒ **หายจากหน้าประวัติและไม่โผล่ในงบการเงิน** ทั้งที่แถวยังอยู่ใน DB (อีกกลุ่มคือรอยรั่วของ `_confirm_single_payment` สมัยที่ยัง `pass` ข้าม dual-write เมื่อห้องไม่มี ledger รายได้)
- **Root Cause:** "วันที่ไทย" ที่ใช้แบ่งยุคคำนวณจาก `T.created_at` (มีการเคลื่อนไหวของเงิน) แต่ **การมีอยู่ของ journal** ขึ้นกับว่า *โค้ด* dual-write ขึ้นหรือยัง — สองเงื่อนไขนี้ไม่ใช่สิ่งเดียวกัน จึงมีหน้าต่างที่สองเงื่อนไขไม่ตรงกัน · ตรรกะสำคัญคือ **`created_at` ของแถว legacy เก็บ UTC (naive)** ⇒ 2026-08-31 18:00 UTC = 1 ก.ย. 01:00 ไทย ⇒ แถวนี้ "วันไทย" ข้ามเส้นไปแล้วทั้งที่ UTC ยังเป็นเดือน 8
- **Correct Pattern/Solution:** สร้าง journal ย้อนหลัง (backfill) ให้เฉพาะแถวที่ตกหล่น **โดยไม่แตะ endpoint เดิม** — `services/finance/backfill.py` (`BackfillMixin.backfill_missing_journals`) + CLI `scripts/backfill_journals.py` (dry-run เป็นค่าเริ่มต้น). กฎที่ต้องยึด:
  ```sql
  -- candidate = แถวที่ (ก) ยังไม่ถูกลบ (ข) วันไทย >= เส้นตัด (ค) ยังไม่มี journal คู่
  AND T.deleted_at IS NULL
  AND T.created_at >= ($2::timestamptz AT TIME ZONE 'UTC')   -- $2 = _thai_day_start(CUTOFF_DATE)
  AND NOT EXISTS (SELECT 1 FROM journal_entries JE
                  WHERE JE.room_id = T.room_id
                    AND (JE.metadata->>'legacy_transaction_id' = T.id::text
                         OR (T.transfer_group_id IS NOT NULL
                             AND JE.metadata->>'transfer_group_id' = T.transfer_group_id::text)))
  ```
  - **ห้าม backfill แถวก่อนเส้นตัดเด็ดขาด** — งบการเงิน (trial balance / balance sheet) อ่าน `journal_lines` เป็นแหล่งเดียว *โดยไม่มี date floor* ⇒ journal ที่สร้างให้แถวก่อนเส้นตัด = **เพิ่มข้อมูลที่ไม่มีมาก่อน** แล้ว**ยอดยกมาเพี้ยนถาวร**
  - **ข้ามแถวที่ `deleted_at IS NOT NULL`** — แถวนั้นถูก revert และคืนยอดแล้ว; สร้าง journal ให้จะได้แถว `status='posted'` ⇒ **รายการผีโผล่กลับมา**
  - **`NOT EXISTS` ต้องนับ journal ทุกสถานะ** (รวม voided) ⇒ เป็น idempotent โดยโครงสร้าง ⇒ รันซ้ำไม่สร้างซ้ำ
  - **จับกลุ่ม transfer ก่อน**: 1 การโอน = แถว legacy 2 แถว แต่ journal **ใบเดียว** ⇒ ต้อง group ด้วย `transfer_group_id` ไม่งั้นยอดโอนถูกนับซ้ำ (asset เคลื่อนไหว 2 เท่า)
  - **metadata ต้องเป็นคีย์ชุดเดียวกับ dual-write สด** (`legacy_transaction_id` / `transfer_group_id` / `student_payment_id`) ไม่งั้น `revert_transaction` (ที่ void journal ด้วย `metadata->>'...'`) จะ**ยกเลิกรายการที่ backfill มาให้ไม่ได้** ⇒ รายการค้างในงบตลอดกาล
  - **`transaction_date` ต้องเป็นเวลาที่เงินเคลื่อนไหวจริง** (`_as_utc(row["created_at"])`) ไม่ใช่ `NOW()` ไม่งั้นรายการไปกองที่เดือนที่รันสคริปต์ **แล้วเดือนที่ขาดก็ยังขาดอยู่ดี** (บั๊กเดิมไม่หาย แค่ย้ายที่) · `created_at` ของ journal ปล่อยเป็น `NOW()` ได้ เพราะไม่มีโค้ดส่วนใดอ่าน (ยืนยันด้วย grep) และมีประโยชน์ตอนสืบย้อนว่าสร้างเมื่อไหร่
  - **dry-run ต้องเป็น transaction ที่ `rollback()` ทิ้ง** — ไม่ใช่แค่ "ไม่เรียก INSERT" เพราะการวางแผนเรียก `_resolve_*_ledger` ที่ **auto-provision ledger ได้** ⇒ dry-run ที่ไม่ rollback จะทิ้ง ledger ค้างไว้
  - **แถวที่วางแผนไม่ได้ = `skipped` + เหตุผล ไม่ใช่ `raise`** (ops tool ต้องไม่หยุดทั้งชุดเพราะแถวเดียวพัง) และครอบ `ValueError` จาก `_resolve_*_ledger` ด้วย เพราะมัน raise เมื่อแถว legacy ต้นทางถูกลบจริง (ไม่ใช่แค่ NULL)
- **Rule:** (1) เมื่อ **การมีอยู่ของข้อมูล** ขึ้นกับ "โค้ดเวอร์ชันไหนเขียน" แต่ **การมองเห็นข้อมูล** ขึ้นกับ "วันที่ของข้อมูล" ⇒ จะมีหน้าต่างที่ข้อมูลหายเงียบ ๆ เสมอ; การ migrate แบบ dual-write ต้องมี **backfill เป็นขั้นบังคับ** ไม่ใช่ทางเลือก (2) backfill script ที่แตะเงินต้องเป็น **dry-run by default** และ dry-run ต้อง simulate จริงใน transaction ที่ rollback (3) ก่อนเขียน ops script ให้ **grep หาว่ามีโค้ดส่วนใดอ่านคอลัมน์ที่กำลังจะตั้ง** — เจอว่าไม่มีใครอ่าน `journal_entries.created_at` จึงปล่อย `NOW()` ได้อย่างมีหลักฐาน (4) **ห้ามแก้ endpoint ที่ ship แล้วเพื่อกลบปัญหาข้อมูล** — แก้ที่ข้อมูลดีกว่า เพราะการแก้ผู้อ่านข้างเดียวสร้างความไม่สอดคล้องชุดใหม่
- **Tests:** `backend/tests/test_finance_backfill.py` (18 ตัว) — ที่มีค่าที่สุดคือ `test_straddle_row_is_invisible_before_and_visible_after_backfill` ซึ่งพิสูจน์ **อาการที่ผู้ใช้เห็น** (ก่อน backfill `get_transactions` = 0, หลัง = 1 และ merge ต้องได้ 1 ไม่ใช่ 2) ไม่ใช่แค่ "มี journal ถูกสร้าง" · `test_pre_cutoff_row_is_never_backfilled` ล็อกกฎห้ามแตะ · `test_backfill_is_idempotent_across_runs` · `test_revert_transaction_voids_backfilled_journal` + เวอร์ชัน transfer (พิสูจน์ว่า metadata ใช้ต่อได้จริง) · `test_backfilled_journal_lands_in_the_right_thai_month` (ส.ค. = 0, ก.ย. = 1) · `test_prior_reconcile_adjustment_is_reported` (ดู Gotcha ถัดไป) · E2E รัน CLI จริงกับ Postgres จริง: dry-run → apply → apply ซ้ำ (0 ใบ) → ตรวจ DB ตรง ๆ
- **Gotcha:** asyncpg ในเทสต์นี้คืน **JSONB เป็น `str`** (ไม่ได้ลง codec) ⇒ `entry["metadata"]["k"]` จะได้ `TypeError: string indices must be integers` — ต้อง `json.loads()` ก่อน (โค้ด producción รอดเพราะอ่านผ่าน SQL `metadata->>'k'` ทั้งหมด; `audit_logs.new_values` ก็เป็น str เช่นกัน)
- **Gotcha (อันตรายกว่า — ต้องรายงาน ไม่ใช่ปล่อยผ่าน):** ถ้าห้องนั้นเคยรัน `reconcile_finance.py --apply` มาก่อน **การ backfill จะทำให้ยอดสินทรัพย์เบิ้ล** เพราะ `reconcile_balances` แก้ *ผลต่างตัวเดียวกับ* ที่ backfill กำลังจะแก้ (แถวที่ตกหล่นคือสาเหตุที่ยอดบัญชีคู่ขาดไป) ด้วย journal `Dr สินทรัพย์ / Cr ทุน 3001` — และ journal ปรับปรุงยอด **ไม่มี `legacy_transaction_id`** (เป็นค่าระดับ "บัญชี" ไม่ใช่ระดับ "รายการ") ⇒ เงื่อนไข `NOT EXISTS` **มองไม่เห็น** ⇒ หลัง backfill asset ledger = 2 เท่าของ legacy. คำตอบคือ **นับและรายงาน** (`_count_prior_adjustments` → `prior_adjustments` + บล็อกเตือน 🚨 ใน CLI) แล้วให้ผู้ใช้ **รัน `reconcile_finance.py` ซ้ำหลัง backfill** (รอบสองเห็น ledger เกินแล้วออกรายการปรับปรุง "ทางกลับ" ให้เอง; ฝั่งรายได้ไม่ถูกแตะจึงถูกทั้งสองฝั่ง) — บทเรียนทั่วไป: **ก่อนเพิ่มข้อมูลย้อนหลัง ต้องถามว่า "มีกลไกไหนที่เคยชดเชยการขาดข้อมูลนั้นไปแล้วหรือยัง"** การชดเชยกับข้อมูลจริงสองทางจะหักกันไม่สนิทและกลายเป็นเบิ้ล
- **Date Added:** 2026-09-13

---

### 🤖 Discord bot — `get_target` มี default `target_type="room"` ⇒ บอทที่ลืมส่ง `target_type=server` ได้ **404 "ไม่พบห้อง"** ทั้งที่ห้องมีอยู่
- **Context/Problem:** `GET /{target_id}/finance/summary` รับ `target_id` เดียว แต่ตีความเป็นได้สองอย่าง (room ของเว็บ / server ของบอท) ผ่าน `target_type` ที่ **default = `"room"`** (เพราะเว็บคือผู้ใช้ส่วนใหญ่) ⇒ บอทที่ส่ง `interaction.guild_id` มาลอย ๆ จะถูกตีเป็น `room_id` = ค่า guild id → `resolve_room_id` หาไม่เจอ → 404 · อาการหลอกมาก: ข้อความ "ไม่พบห้องเรียนนี้" ทำให้เข้าใจว่าห้องยังไม่ผูก Discord ทั้งที่ผูกแล้ว
- **Root Cause:** พารามิเตอร์ที่ **เปลี่ยนความหมายของพารามิเตอร์อื่น** (ไม่ใช่แค่กรอง) และมี default ที่ถูกสำหรับผู้ใช้รายใหญ่ ⇒ ฝั่งที่เหลือลืมได้ง่ายและ**ไม่มี type system จับ**
- **Correct Pattern/Solution:** บอทต้องส่ง `target_type=server` **ทุกครั้ง** — รวมศูนย์ไว้ที่ `_server_params()` ใน `bot_discord/services/finance_api.py` (ไม่กระจายเป็น kwargs ต่อคำสั่ง) แล้วเทสต์ฝั่ง backend ล็อกไว้ทั้งสองทิศในเทสต์เดียว (`test_my_debts_via_server_target_matches_the_bot_path`: ส่ง `target_type=server` → 200 · guild_id เดียวกัน**ไม่ส่ง** → 404) · **ห้ามพึ่ง type hint** เพราะ `target_type: Literal["server","room"] = Query("room")` ไม่รู้จักความหมายของ `target_id`
- **Rule:** (1) เมื่อ endpoint รับ "id ที่ตีความได้หลายแบบ" ให้ **ส่งตัวบอกชนิดทุกครั้งจาก client** และรวมไว้ที่จุดเดียว (2) เทสต์ต้องมีเคส **"ลืมส่ง"** ที่ยืนยันว่ามันพัง — ไม่ใช่มีแต่เคสที่ถูก (3) **บอทไม่มี test harness ในโปรเจกต์นี้** (ไม่มี `bot_discord/tests/` และ CI ไม่รัน cog) ⇒ cog ต้อง **โง่ที่สุด** (`defer()` → เรียก wrapper → `followup.send(embed=)` → จับ error) และทุกอย่างที่ "คิด" ได้ (validate, แปลงวันที่, ประกอบ embed, จำกัดความยาว) ต้องอยู่ใน `services/finance_api.py` เพื่อให้อนาคตเขียนเทสต์ได้โดยไม่ต้องมี Discord
- **Gotcha:** (1) `api_client.request` เรียก `response.json()` **เสมอ** และไม่มี `raise_for_status` ⇒ รับ binary (PDF) ไม่ได้ และพังกับ 204 — ต้องแก้ client กลางก่อนถ้าจะทำ (2) ข้อความ error จาก `APIException` ควรตอบ **ephemeral เสมอ** เพราะอาจมีรายละเอียดภายใน (3) `defer()` ต้องเป็น `defer(ephemeral=True)` **ให้ตรงกับ** `followup.send(ephemeral=...)` ของคำสั่งนั้น ไม่งั้นคำตอบส่วนตัวจะกลายเป็นสาธารณะ (4) attribute access ผิดชื่อบน `discord.Embed`/`app_commands` **ไม่ถูกจับตอน import** — ตรวจด้วย `python -m py_compile` เท่านั้นไม่พอสำหรับ decorator (ต้องรันบอทหรือโหลด cog จริง) — วิธีตรวจจริงโดยไม่ต้องมี token: โหลด cog ใน image ของบอท (มี discord.py ติดตั้งแล้ว) แล้วอ่าน `__cog_app_commands__`:
  ```bash
  docker run --rm -v "$PWD/bot_discord:/app:z" -w /app classroom-production-bot:<tag> \
    python -c "import cogs.finance_cmd as m; print(sorted(c.name for c in m.FinanceCommands.__cog_app_commands__))"
  ```
  ⇒ พิสูจน์ได้ทั้ง decorator, `app_commands.Group`, `Choice`/`Range` และ `setup()` โดยไม่ต้องต่อ Discord
- **Tests:** ยังไม่มี harness ในเรpo แต่พิสูจน์ได้ด้วย **smoke script ที่รันใน image ของบอท** (ไม่ต้องมี token/guild):
  ```bash
  docker run --rm -e PYTHONPATH=/app -e TZ=UTC -e DISCORD_TOKEN=x -e API_BASE_URL=http://x -e API_KEY=x \
    -v "$PWD/bot_discord:/app:z" -v /tmp/bot_smoke:/mnt:z -w /app <bot-image> python /mnt/smoke.py
  ```
  ครอบ: `format_baht` · `format_thai_datetime`/`format_thai_date` (naive UTC→ไทย + **พ.ศ.**) · `validate_period` · `_server_params` · embed builder ทั้ง 4 + payload ว่าง · และ **เพดานความยาวของ Discord** (field 1024 / title 256 / desc 4096) ซึ่งเป็นสาเหตุ 400 ที่หาไม่เจอถ้าไม่ทดสอบ
  - ⚠️ `format_thai_date` รับ **DATE ล้วน** ⇒ ห้ามเข้า timezone conversion (วันที่ 1 ของเดือนจะเลื่อนเป็น 31/08) — มีเคสล็อกไว้
  - 🔒 รันด้วย `TZ=UTC` / `America/New_York` / `Asia/Bangkok` ให้ผล **เหมือนกันทั้งสาม** ⇒ พิสูจน์ว่าการแปลงไม่พึ่ง TZ ของเครื่อง (กับดักเดิมของโปรเจกต์นี้)
  - 💡 `PYTHONPATH=/app` จำเป็นเมื่อสคริปต์อยู่นอก `/app` ไม่งั้น `import services` ไม่เจอ
- **Date Added:** 2026-09-13

---

### 🧪 Tests — ลืม prefix `/api/classroom` ⇒ **ทุกเทสต์ได้ 404 `{"detail":"Not Found"}` ของ FastAPI เอง** และตัวที่ "ผ่าน" คือตัวที่ผ่านด้วยเหตุผลผิด
- **Context/Problem:** เขียนไฟล์เทสต์ใหม่ (`test_finance_me_endpoints.py`) แล้วเรียก `client.get(f"/{room_id}/finance/me/debts")` — **8 ใน 9 ตัวล้มด้วย 404** ส่วนตัวเดียวที่ผ่านคือ `test_..._unknown_room_is_404` **เพราะมันคาดหวัง 404 อยู่แล้ว** ⇒ ได้สัญญาณ "ผ่าน 1 ล้ม 8" ที่ชี้ผิดทางทั้งหมด (เหมือน router ไม่ถูก mount / พังทั้งโมดูล) · ความจริงคือ router การเงินถูก mount ด้วย `app.include_router(finance_router.router, prefix="/api/classroom")` (`backend/main.py:79`) ⇒ URL ที่ถูกคือ `/api/classroom/{target_id}/finance/...` และที่ได้คือ **404 ของ FastAPI** ไม่ใช่ของโดเมน
- **Root Cause:** 404 มีสองความหมายที่ **แยกไม่ออกจาก status code** — (ก) "ไม่มี route นี้" (FastAPI) (ข) "มี route แต่ไม่พบข้อมูล" (โดเมน) · เทสต์ที่ assert แค่ `status_code == 404` **ผ่านได้ทั้งสองกรณี** ⇒ เทสต์ครอบเคส 404 กลายเป็นเทสต์ "เขียวเปล่า" ทันทีที่ URL ผิด
- **Correct Pattern/Solution:** ใช้ **ค่าคงที่ path ระดับโมดูล** แทนการพิมพ์ URL ซ้ำในทุกเทสต์ (แบบเดียวกับ `test_finance_statements.py`) และเมื่อ assert 404 ให้ **assert ข้อความ detail ของโดเมนด้วย**:
  ```python
  API_PREFIX = "/api/classroom"                              # ⚠️ มาจาก main.py:79
  MY_DEBTS_PATH = API_PREFIX + "/{room}/finance/me/debts"
  ...
  assert res.status_code == 404, res.text
  assert res.json()["detail"] == "ไม่พบห้องเรียนนี้"   # ไม่ใช่ {"detail":"Not Found"} ของ FastAPI
  ```
- **Rule:** (1) **เทสต์ที่ผ่านด้วยเหตุผลผิดอันตรายกว่าเทสต์ที่ fail** — เคส 404 ต้องผูกกับ *ข้อความ* เสมอ ไม่ใช่แค่รหัส (2) อาการ "ทุกตัว 404 ยกเว้นตัวที่คาดหวัง 404" = **สงสัย prefix/การ mount ก่อน** ไม่ใช่สงสัย service (3) URL ในเทสต์ให้ประกาศเป็นค่าคงที่ต่อโมดูล — พิมพ์ `f"/{room_id}/..."` ซ้ำ 10 ที่ = 10 โอกาสลืม prefix
- **Date Added:** 2026-09-13

---

### 🐛 Routers — `rooms.id` เป็น SERIAL (int4) ⇒ เอา guild_id ของ Discord (~19 หลัก) ไปหา `WHERE id = $1` ได้ **HTTP 500 `OverflowError`** ไม่ใช่ 404
- **Context/Problem:** เทสต์กับดัก `target_type` ตั้งใจส่ง guild id ใหญ่ (`4_567_890_123`) แล้ว **ไม่ส่ง** `target_type` เพื่อพิสูจน์ว่าจะถูกตีเป็น room_id → ควรได้ 404 แต่ได้ `asyncpg ... OverflowError: value out of int32 range` ลอยออกมาเป็น **500** (ในเทสต์คือ exception ทะลุออกมาเลย เพราะ `TestClient(raise_server_exceptions=True)` เป็นค่าเริ่มต้น) · เคสจริงคือ **บอทที่ลืมส่ง `target_type=server`** ⇒ guild id จริงเป็น snowflake ~19 หลัก ⇒ **เกิน int32 ทุกตัว** ⇒ ผู้ใช้เห็น 500 แทนข้อความที่วินิจฉัยได้
- **Root Cause:** `rooms.id` เป็น `SERIAL` (int4) แต่ `target_id` เป็น Python `int` ไม่จำกัดขนาด ⇒ asyncpg พยายามเข้ารหัสเป็น int4 แล้วโยน `OverflowError` **ก่อน** query จะได้รัน ⇒ ไม่มีทางได้ "not found" เพราะพังตอน bind parameter ไม่ใช่ตอน fetch · จุดที่พลาดมีสองที่ที่โค้ดเดียวกันเป๊ะ: `BaseService.resolve_room_id` (`backend/services/finance/base.py:82`) และ `resolve_target_to_room_id` (`backend/core/dependencies.py:122` — ตัวหลังถูกใช้โดย router กลุ่ม activity/action อีก ~30 route)
- **Correct Pattern/Solution:** **ยังไม่ได้แก้ — บันทึกเป็นงานแยกโดยตั้งใจ** เพราะ (ก) helper เป็นของร่วมที่ router นอกโมดูลการเงินใช้อยู่ ~30 route ⇒ อยู่นอกขอบเขต additive ของ F4 (ข) ทางแก้คือ guard ก่อนยิง query แล้วโยน not-found ตามปกติ:
  ```python
  # `rooms.id` เป็น int4 — ค่าที่เกินช่วงไม่มีทางมีอยู่ในตาราง ⇒ "ไม่พบ" ตั้งแต่แรก
  if not (0 < room_id <= 2_147_483_647):
      raise RoomNotFoundError("ไม่พบห้องเรียนนี้")
  ```
  ระหว่างนี้เทสต์ของ F4 จึงเลือก guild id ที่ **พอดี int32** (`1_234_567_890`) เพื่อให้ assertion สื่อความหมายเดียว (พิสูจน์กับดัก `target_type` ไม่ใช่พิสูจน์ overflow) พร้อมคอมเมนต์กำกับเหตุผลไว้ในตัวเทสต์
- **Rule:** (1) **id ที่รับจากภายนอก (path param/body) ต้องถูก validate กับชนิดคอลัมน์ปลายทาง** — Python `int` ไม่มีขอบเขต แต่ Postgres `SERIAL`/`INTEGER` มี; พังตอน bind = 500 เสมอ ไม่ใช่ 404/422 (2) อาการ "**ค่าใหญ่พัง แต่ค่าเล็กผ่าน**" ให้สงสัย int4/int8 ก่อน logic (3) เจอบั๊กนอกขอบเขตเฟส → **บันทึก ไฟล์:บรรทัด + ทางแก้ ให้ครบแล้วเดินต่อ** ดีกว่าแอบแก้ helper ร่วมกลางเฟสที่ประกาศว่า additive (แนวเดียวกับที่โปรเจกต์นี้ใช้กับ `delete_category` hard delete)
- **Date Added:** 2026-09-13

### 💰 Finance — `finance_transactions` **ไม่ใช่ตาราง legacy** แต่เป็น dual-write mirror ที่ครบทั้งสองยุค ⇒ งบประมาณอ่านตารางนี้ตารางเดียว ห้าม clamp ที่ CUTOFF และห้ามอ่าน journal
- **Context/Problem:** F1 (งบทดลอง/กำไรขาดทุน/งบดุล) กับ F2 (งบประมาณ) ใช้ "ยอดใช้ไป" เหมือนกันแต่ต้องอ่านคนละตารางโดยสิ้นเชิง — F1 อ่าน `journal_lines` อย่างเดียวและ **clamp ที่ `CUTOFF_DATE = 2026-09-01`** (ก่อนเส้นไม่มี journal เลย) ส่วน F2 อ่าน `finance_transactions` อย่างเดียวและ **ห้าม clamp** ถ้าลอกกฎของ F1 มาใช้กับ F2 จะได้งบประมาณที่มียอด 0 สำหรับทุกงบของเดือนก่อนกันยา; ถ้าให้ F2 อ่านทั้งสองตารางจะได้ **ยอดเบิ้ล**
- **Root Cause:** `finance_transactions` ถูกเขียนคู่กับ journal **ใน `conn.transaction()` เดียวกัน** ทุกจุดที่มีการเคลื่อนไหวของเงินจริง — มีแค่ 3 จุดใน production: `transactions.py:56` (`add_transaction`), `transactions.py:155`+`:163` (สองขาของ `transfer_money`), `collections.py:152` (`_confirm_single_payment`) ⇒ ตารางนี้ **มีแถวครบทั้งยุคก่อนและหลังเส้นตัด** ขณะที่ `journal_lines` เริ่มมีเฉพาะหลังเส้น · และ `revert_transaction` mark **ทั้งสองฝั่ง** พร้อมกัน (`deleted_at = NOW()` คู่กับ `status='voided'`) ⇒ เงื่อนไข `T.deleted_at IS NULL` ฝั่ง legacy สอดคล้องกับ `JE.status <> 'voided'` ฝั่ง journal อยู่แล้ว **การอ่านทั้งคู่จึงเป็นการนับซ้ำ ไม่ใช่การปิดรู**
- **Correct Pattern/Solution:** งบประมาณอ่าน `finance_transactions` เท่านั้น **ไม่ clamp** — ช่วงก่อนเส้นมีแถว legacy อยู่แล้ว ช่วงหลัง dual-write ใส่ให้ คร่อมเส้นก็ไม่มีรู · `opening_balance` และ `adjustment` ของ reconcile **ไม่มีแถวในตารางนี้** จึงถูกตัดออกเองโดยธรรมชาติ (ถูกต้อง เพราะไม่ใช่การใช้จ่ายจริง) · ตัดขาโอนเงินด้วย `T.transfer_group_id IS NULL` (ลอกจาก `_get_summary_legacy` — ขาโอนย้ายเงิน ไม่ใช่รายจ่าย)
  - ⚠️ **เขียนคอมเมนต์กำกับไว้ว่านี่เป็น "ตรงข้าม" กับกฎของ F1 โดยเจตนา — ห้าม refactor ให้สองที่ใช้ helper ร่วมกัน** ความต่างนี้ไม่ใช่ความไม่สม่ำเสมอที่ต้องจัดบ้าน แต่เป็นผลจาก "สองตารางมีประวัติคนละแบบ"
- **Rule:** (1) ก่อนเลือกว่าจะ clamp ที่ `CUTOFF_DATE` ไหม ให้ถามว่า **ตารางนั้นเริ่มมีข้อมูลตั้งแต่เมื่อไร** ไม่ใช่ถามว่าฟีเจอร์ไหน (2) "dual-write" หมายความว่าตาราง legacy **ครบทั้งสองยุค** ⇒ ห้ามอ่านคู่กับ journal (3) ฟีเจอร์ที่คล้ายกันอาจต้องอ่านคนละแหล่งโดยเจตนา — ถ้าจะรวม helper ต้องพิสูจน์ก่อนว่าไม่มีฟีเจอร์ใดต้อง clamp
- **Tests:** `backend/tests/test_finance_budgets.py` §1 (era routing / no double count) — pre-cutoff 3 แถว legacy → `used == X`; post-cutoff ผ่าน `add_transaction` → `used == Y` **และยืนยันว่า `journal_entries` มีแถวเกิดขึ้นจริง** แล้วจึงยืนยัน `used == Y` **ไม่ใช่ `2Y`** (บทพิสูจน์ว่าไม่นับซ้ำ ไม่ใช่แค่assert ตัวเลข); คร่อมเส้น → `X + Y` พอดี; `add → revert_transaction → used == 0` พร้อมยืนยัน **ทั้ง** `deleted_at IS NOT NULL` และ `status='voided'`
- **Date Added:** 2026-09-13

### 🕐 SQL — งบประมาณต้องเทียบ "วันไทย" กับ **สองชนิดคอลัมน์ที่เก็บโซนต่างกัน** ในคำสั่งเดียว ⇒ `LEFT JOIN LATERAL` เดียวมีสองนิพจน์เวลา
- **Context/Problem:** ยอด "ใช้ไป" ของงบต้องนับจากสองแหล่งที่อยู่คนละตารางและคนละชนิดคอลัมน์ในรอบเดียว: `finance_transactions.created_at` (`TIMESTAMP` naive ที่เก็บ **UTC wall clock**) สำหรับรายการปกติ และ `journal_entries.transaction_date` (`TIMESTAMPTZ`) สำหรับรายรับจาก `student_payment` ที่แถว legacy ไม่มี `category_id` ⇒ ใช้ `T.created_at::date` หรือ `JE.transaction_date::date` ตรง ๆ **ผิดทั้งคู่** เพราะได้วันตาม UTC/session ไม่ใช่วันไทย ⇒ รายการที่บันทึก 00:00–07:00 น. เวลาไทยจะไปโผล่ในงบของ **วันก่อนหน้า**
- **Root Cause:** คอลัมน์สองชนิดต้องการการแปลงคนละแบบ — `TIMESTAMPTZ` เก็บจุดเวลา จุดเดียวตัดสินว่าเป็นวันไหนได้ด้วย timezone; `TIMESTAMP` naive **ไม่มีโซนให้แปลง** ค่าที่เก็บจึงต้องถูกตีความก่อนว่ามันคือ UTC แล้วค่อยแปลงเป็นไทย · การใช้ `::date` กับทั้งคู่เท่ากับ **ปนความหมายสามแบบ** (UTC calendar / session calendar / Thai calendar)
- **Correct Pattern/Solution:** สองนิพจน์นี้อยู่ในคำสั่งเดียวกันได้ และต้องเป็นแบบนี้:
  ```sql
  -- naive TIMESTAMP ที่เก็บ UTC wall clock → ตีความเป็นเวลาไทยก่อน แล้วค่อยกลับมาเป็น UTC naive
  ((GREATEST(B.start_date, $2)::timestamp) AT TIME ZONE 'Asia/Bangkok' AT TIME ZONE 'UTC')
  -- TIMESTAMPTZ → แค่ตีความวันที่เป็นเที่ยงคืนเวลาไทย
  ((GREATEST(B.start_date, $2)::timestamp) AT TIME ZONE 'Asia/Bangkok')
  ```
  และขอบบนเป็น **half-open** เสมอ: `((LEAST(B.end_date, $3) + 1)::timestamp AT TIME ZONE ...)` เทียบด้วย `<` ไม่ใช่ `<= 23:59:59` ⇒ ไม่มีวินาทีสุดท้ายของวันหลุด (ช่องโหว่ที่ `get_trial_balance` เคยมี)
  - `AT TIME ZONE` ตัวแรกบน `timestamp` **คืน `timestamptz`** ส่วนตัวที่สองบน `timestamptz` **คืน `timestamp`** — ลำดับสลับกันไม่ได้ และจำนวนครั้งที่ใช้คือตัวบอกว่าคอลัมน์ต้นทางเป็นชนิดไหน
- **Rule:** (1) **ห้ามใช้ `col::date` กับคอลัมน์เวลาไม่ว่าชนิดใด** ในโมดูลนี้ — ต้องเขียนขอบเขตเป็นช่วง half-open (2) `AT TIME ZONE` × 1 = คอลัมน์เป็น `timestamptz`; × 2 = คอลัมน์เป็น naive ที่เก็บ UTC (3) งบที่คิดยอดจาก "ช่วงของตัวเอง" ให้ใส่การ clamp (`GREATEST`/`LEAST`) ไว้ใน SQL ไม่ใช่คำนวณใน Python แล้วส่งเป็นขอบเขต — ไม่งั้นต้องยิง query ต่อแถว
- **Tests:** `test_finance_budgets.py` §4 (Thai day boundaries) — รายการที่ `created_at` ตรงวัน `start_date`/`end_date` ต้องถูกนับ และห่างออกไป 1 วันต้องไม่ถูก; helper `_thai_day_utc(d, hour=12)` สร้าง naive UTC ที่ตรงกับวันไทยที่ต้องการ (§5 เดิมของไฟล์นี้)
- **Date Added:** 2026-09-13

### 🐛 Finance — guard `delete_category` ที่กรอง `deleted_at IS NULL` **ไม่ตรงกับ FK `ON DELETE RESTRICT`** ⇒ ลบงบก่อนแล้วลบหมวด = HTTP 500 ดิบ
- **Context/Problem:** เทสต์ของ F2 ล้มด้วย `asyncpg.ForeignKeyViolationError: update or delete on table "finance_categories" violates foreign key constraint "finance_budgets_category_id_fkey"` ทะลุเป็น **500** — เคสจริง: ผู้ใช้ **soft delete งบ** (หายจากหน้าจอแล้ว) → กดลบหมวด → guard ผ่าน (เพราะงบถูก soft delete ไปแล้ว) → FK ระเบิด · โค้ดที่เขียนไว้ตอนแรกดู "ถูก" และคอมเมนต์ก็อธิบายเหตุผลครบ แต่ **อธิบายคนละความจริงกับที่ DB บังคับ**
- **Root Cause:** `finance_budgets.category_id` เป็น `NOT NULL REFERENCES finance_categories(id) ON DELETE RESTRICT` ⇒ FK นับ **ทุกแถวไม่ว่า `deleted_at` จะเป็นอะไร** แต่ guard ที่เขียนไว้กรอง `AND deleted_at IS NULL` ⇒ **สองชั้นป้องกันใช้กติกาคนละข้อ** ชั้นที่หลวมกว่าจึงปล่อยผ่านไปชนชั้นที่เข้มกว่า ⇒ ได้ error ของ DB แทนข้อความที่อ่านรู้เรื่อง (และโมดูลนี้ **ไม่มี global exception handler** ⇒ ทุกอย่างที่หลุด = 500)
- **Correct Pattern/Solution:** ให้ guard สื่อ **ความจริงข้อเดียวกับ FK** — ตัด `deleted_at IS NULL` ออก:
  ```python
  if await conn.fetchval("SELECT 1 FROM finance_budgets WHERE category_id = $1 LIMIT 1", category_id):
      raise ValueError("ไม่สามารถลบได้ เนื่องจากมีงบประมาณผูกอยู่!")
  ```
  ⇒ หมวดที่ "เคย" มีงบจะลบไม่ได้เลย ไม่ว่าจะลบงบไปแล้วหรือยัง · **เป็น semantics เดียวกับ guard `finance_transactions` ที่อยู่ข้างกัน** (ซึ่งก็เป็น "เคยใช้" เช่นกัน) · เหตุผลเชิงผลิตภัณฑ์ที่ทำให้ `RESTRICT` ถูก: การ hard delete หมวดจะทิ้งแถวงาน (ที่ soft delete ไว้) ชี้ไปยังหมวดที่ไม่มีอยู่ ⇒ ประวัติอ่านไม่รู้เรื่อง — ส่วน guard มีหน้าที่แค่เปลี่ยน error ของ DB ให้เป็น 400
- **Rule:** (1) **guard ที่เขียนไว้ "หน้า" constraint ต้องมี semantics เดียวกับ constraint นั้นเป๊ะ ๆ** — ถ้า constraint ไม่สน `deleted_at` guard ก็ต้องไม่สน (2) ทุกครั้งที่เขียน guard กัน FK ให้เปิด DDL มาอ่านจริง **อย่าเดาจากชื่อ** (3) soft delete + FK `RESTRICT` = "ลบไม่ได้ตลอดกาล" ซึ่งมักเป็นสิ่งที่ต้องการ แต่ต้องเขียนให้ตรงกันทั้งสองชั้น (4) เทสต์ที่จับบั๊กนี้ได้คือเทสต์ที่ทำตามลำดับ **ธุรกิจจริง** (ลบงบ → ลบหมวด) ไม่ใช่ยิงตรง ๆ
- **Tests:** `test_finance_budgets.py` §9 — `test_delete_category_blocked_when_budget_exists` และ **`test_delete_category_still_blocked_after_budget_soft_deleted`** (ตัวหลังคือตัวที่ fail กับโค้ดเวอร์ชันแรก) พร้อมยืนยันว่าหมวด **ยังอยู่** ใน DB หลังได้ 400
- **Date Added:** 2026-09-13

### 🧪 Tests — เทสต์ที่พิสูจน์ว่า SQL clause "มีผลจริง" ต้องหาทรงข้อมูลที่ **clause เดียวเปลี่ยนคำตอบได้** ไม่งั้นเทสต์ผ่านทั้งที่ถอด clause ออก
- **Context/Problem:** query ยอด "ใช้ไป" มีสอง clause ที่ดูเหมือนจำเป็นแต่ **เทสต์ทั่วไปพิสูจน์ไม่ได้เลยว่าใส่มาแล้วมีผล**: `T.transfer_group_id IS NULL` (ตัดขาโอนเงิน) และ `AL.legacy_category_id = B.category_id` (ผูก journal เข้ากับหมวดของงบ) — เพราะขาโอนเงินจริงมี `category_id = NULL` อยู่แล้ว จึงไม่ถูกนับตั้งแต่ clause ก่อนหน้า ⇒ เทสต์ "โอนเงินแล้วยอดไม่ขยับ" **ผ่านแม้ถอด `transfer_group_id IS NULL` ออก** และ `student_payment` ก็นับเฉพาะงบของหมวดรายรับเริ่มต้น ⇒ เทสต์ผลรวมผ่านได้แม้ถอด join ทิ้ง
- **Root Cause:** เทสต์ที่ยืนยัน **ผลลัพธ์** ของข้อมูลรูปร่างปกติ ไม่ได้ยืนยัน **การมีอยู่ของเงื่อนไข** — ถ้าข้อมูลจริงล้วนอยู่ในรูปที่ clause ไม่ได้ทำอะไร เทสต์จะเขียวตลอดกาลและ clause จะถูกลบออกอย่างปลอดภัยในสายตาคนอ่าน
- **Correct Pattern/Solution:** สำหรับแต่ละ clause ให้สร้าง **ทรงข้อมูลเดียวที่ clause นั้นเปลี่ยนคำตอบ** แล้วเขียนเทสต์เฉพาะทรงนั้น:
  - `transfer_group_id IS NULL` → seed แถว legacy ที่มี **ทั้ง** `category_id` และ `transfer_group_id` (ทรงเดียวที่ clause เปลี่ยนคำตอบจริง — ขาโอนจริงมี `category_id = NULL` จึงพิสูจน์ไม่ได้)
  - `AL.legacy_category_id = B.category_id` → **leak test**: ตั้งงบของ **อีกหมวดรายรับหนึ่ง** แล้วยืนยัน `used == 0` ทั้งที่มี `student_payment` อยู่ในช่วง (ถ้า join หลวม จะรั่วข้ามหมวดทันที)
  - `JE.reference_type = 'student_payment'` → reconcile-`adjustment` ที่ **เครดิต ledger ตัวเดียวกับที่ map กับหมวดของงบเป๊ะ ๆ** (ทรงที่แข็งที่สุดของเคสนี้)
  - และ **assert ข้อตั้งต้น (premise) กับ DB ก่อน assert ผลลัพธ์** — เทสต์ disjointness ของ `student_payment` อ่าน DB ยืนยันว่าแถว legacy มี `category_id IS NULL` **และ** ledger มี `legacy_category_id` ชี้หมวดนั้น ก่อนจะยืนยัน `used == 1000` ⇒ วันที่ dual-write เริ่มใส่ `category_id` ให้แถวนี้ เทสต์จะ **fail ดัง ๆ** ด้วยข้อความที่บอกสาเหตุ แทนที่จะเริ่มนับซ้ำเงียบ ๆ
- **Rule:** (1) clause ที่ "ดูเหมือนจำเป็น" ต้องมีเทสต์ที่ **ลบ clause แล้วเทสต์ต้องแดง** — ถ้าหาเคสไม่ได้ ให้เขียนคอมเมนต์ว่ายังพิสูจน์ไม่ได้ อย่าปล่อยให้เข้าใจว่าพิสูจน์แล้ว (2) assert **ข้อสมมติ** (ข้อมูลเป็นรูปที่เราคิด) ไม่ใช่แค่ยอดรวม — ยอดรวมที่ถูกด้วยเหตุผลผิดจะเปลี่ยนเป็นผิดในวันที่สมมติฐานพัง (3) เทสต์ boundary ของช่วงเวลาให้ **derive วันที่จาก DB** (`_thai_day_of_latest_tx` อ่าน `created_at` ของแถวล่าสุดจริง) ไม่ใช่ hardcode เดือน ไม่งั้น suite เน่าเองเมื่อข้ามเดือน
- **Tests:** `test_finance_budgets.py` §2 (`test_transfer_with_category_and_group_is_excluded`), §3 (`test_student_payment_does_not_leak_to_other_category`, `test_student_payment_row_has_no_category_id`), §5 (`test_adjustment_on_same_ledger_is_excluded`)
- **Date Added:** 2026-09-13

### 🎨 Frontend — `npm run format` **ไม่ปลอดภัยกับ repo นี้**: โค้ดทั้ง repo ไม่เคยถูกจัดฟอร์มด้วย Prettier ภายใต้ config ใดเลย (ไม่ใช่แค่เรื่อง `semi`) ⇒ rewrite 67 ไฟล์เสมอ
- **Context/Problem:** รัน `npm run format` (= `prettier --write src/`) ตามคำสั่งใน `CLAUDE.md` แล้ว diff ระเบิดเป็น **67 ไฟล์ / +4,098 −2,665 บรรทัด** ทั้งที่งานจริงแตะ 4 ไฟล์ ⇒ ถ้า commit ตามไป จะได้ PR ที่รีวิวไม่ได้เลย และกลบการเปลี่ยนแปลงจริงของฟีเจอร์
- **Root Cause (วัดใหม่ 2026-09-13 — คำอธิบายเดิมไม่ครบ):** เดิมสรุปว่าเกิดจาก `"semi": false` ใน `.prettierrc.json` ขัดกับโค้ดที่ใช้เซมิโคลอน **ซึ่งจริงแค่บางส่วน** — วัดด้วย `prettier --check` จริงแล้วพบว่า **67 ไฟล์ต่างกันทั้งที่ `semi: false` และ `semi: true`** (และ 72–73 ไฟล์เมื่อสลับ quote / `printWidth`) ⇒ เนื้อแท้คือ **โค้ดทั้ง repo ไม่เคยถูกจัดฟอร์มด้วย Prettier ภายใต้ config ใดเลย**: บรรทัดยาวเกิน `printWidth: 100`, การห่อ `(await api.get(...)) as unknown as T` ถูกเขียนเป็นบรรทัดเดียว ฯลฯ ⇒ **ไม่มีค่า config ไหนที่ทำให้ diff เป็นศูนย์**
  - และ **ไม่มี CI gate ใดรัน `prettier --check`** (`frontend/.github/workflows/deploy.yml` ไม่แตะ prettier) ⇒ ไม่มีแรงกดดันให้จัดฟอร์ม และไม่มีอะไรพังถ้าไม่จัด
- **Correct Pattern/Solution (สิ่งที่ทำจริงรอบนี้):**
  1. **ไม่จัดฟอร์มทั้ง repo** — 4,000 บรรทัดของ churn ล้วน ๆ บน branch ที่มีงานฟีเจอร์ค้างอยู่ = แลกไม่คุ้ม (ถ้าจะทำ ต้องเป็นคอมมิตแยกตอน branch ว่าง)
  2. แก้ค่าที่ **ผิดข้อเท็จจริง** ข้อเดียว: `frontend/.prettierrc.json` → `"semi": true` (โค้ดจริงใช้เซมิโคลอน 100%) — ลด diff ได้บางส่วน ไม่ได้ทำให้เป็นศูนย์
  3. เติมคำเตือนที่ **จุดที่คนจะไปเจอ**: `CLAUDE.md` ข้างบรรทัด `npm run format` + `frontend/README.md`
  4. เติม `node_modules/` ใน `.gitignore` ที่ราก (กัน `npx` ที่รากสร้าง `node_modules/.cache/prettier/` โผล่มาเป็น untracked)
  - ถ้าจำเป็นต้องจัดฟอร์ม **ไฟล์เดียว** ให้ override flag: `npx prettier --write --semi true <file>` (flag ชนะ config)
  - ถ้า diff หลุดไปแล้ว ให้ `git stash push -- <path>` (กู้คืนได้ ต่างจาก `git checkout --` ที่ทิ้งถาวร); ⚠️ `git checkout -- <dir>` ถูก permission classifier บล็อกโดยชอบ เพราะทิ้งงานที่ไม่มีที่อื่นเก็บ
- **Rule:** (1) รัน formatter ทั้งโปรเจกต์ = การเปลี่ยนแปลงที่ต้อง **ขออนุญาตก่อน** ไม่ใช่ขั้นตอนปกติของงานฟีเจอร์ (2) `diff --stat` ที่ใหญ่ผิดปกติคือสัญญาณให้หยุดดู **ก่อน** commit ไม่ใช่หลัง (3) สไตล์ที่ต้องยึดคือ **สไตล์ของโค้ดจริง** ไม่ใช่สไตล์ใน config (4) **ก่อนสรุปว่า config ตัวไหนผิด ให้วัดจริงก่อน** — รัน `npx prettier --check` กับ config ผู้สมัครแต่ละตัวแล้วนับจำนวนไฟล์ อย่าเดาจากการอ่านโค้ดไม่กี่บรรทัด (บทเรียนนี้สรุปผิดมาแล้วรอบหนึ่งเพราะเดา)
- **Tests:** ไม่มีเทสต์อัตโนมัติ — ตรวจด้วย `npx prettier --check "src/**/*.{ts,vue}"` จาก `frontend/` และ `git diff --stat -- frontend/` ว่าจำนวนไฟล์ตรงกับที่ตั้งใจแตะ
- **Date Added:** 2026-09-13

### 🔢 Finance — เลขรันเอกสารต้องมาจาก `ON CONFLICT DO UPDATE ... RETURNING` ไม่ใช่ `MAX(seq)+1` และต้อง **เก็บ** ไม่ใช่ **คำนวณ**
- **Context/Problem:** F3 ต้องออกเลขใบเสร็จ `REC-2569-0001` ต่อห้อง/ต่อปี พ.ศ. แบบไม่ซ้ำแม้มีคำขอพร้อมกัน สองทางที่ดูใช้ได้คือ `SELECT MAX(seq)+1` แล้ว INSERT หรือ `SELECT ... FOR UPDATE` แล้วค่อย INSERT — ทั้งคู่มีช่วงเวลา (read-then-write) ที่คำขออื่นแทรกได้ ⇒ เลขซ้ำ ⇒ `UniqueViolationError` กลายเป็น 500 บนเอกสารการเงิน
- **Root Cause:** `MAX(seq)+1` เป็น read-modify-write ที่ **ไม่มีอะไรล็อก** ระหว่างสองขั้น — สองทรานแซกชันที่อ่าน `MAX` พร้อมกันจะได้ค่าเดียวกันแล้ว INSERT ชนกัน สิ่งที่ต้องได้คือ "การจอง" ที่อะตอมมิก ซึ่ง PostgreSQL ให้มาฟรีผ่าน `INSERT ... ON CONFLICT DO UPDATE` เพราะ **ตัว `DO UPDATE` ล็อกแถวเป้าหมายให้เอง**
- **Correct Pattern/Solution:**
  ```sql
  INSERT INTO receipt_sequences (room_id, year_be, doc_type, last_seq)
  VALUES ($1, $2, $3, 1)
  ON CONFLICT (room_id, year_be, doc_type)
  DO UPDATE SET last_seq = receipt_sequences.last_seq + 1, updated_at = CURRENT_TIMESTAMP
  RETURNING last_seq
  ```
  ⇒ ไม่ต้อง `SELECT ... FOR UPDATE` นำหน้าเลย (ใส่ซ้ำ = ล็อกซ้อนโดยเปล่าประโยชน์) · PK ผสม `(room_id, year_be, doc_type)` ทำหน้าที่เป็นเป้าของ `ON CONFLICT`
  - **ทำไมต้องเก็บตารางตัวนับ ไม่ใช่คำนวณ `ROW_NUMBER() OVER (ORDER BY paid_at)` ตอนอ่าน:** เลขที่ derive จะ **เปลี่ยนย้อนหลังทั้งชุด** ทันทีที่มีการ revert รายการก่อนหน้า (`revert_transaction` ล้าง `paid_at`/`paid_amount`/`transaction_id` ของบิล) ⇒ ใบเสร็จที่พิมพ์แจกไปแล้วเปลี่ยนเลข = เอกสารทางบัญชีใช้ไม่ได้
- **Rule:** (1) ตัวนับที่ต้องไม่ซ้ำและต้อง "จอง" ให้ใช้ upsert-returning หรือ sequence — ห้าม `MAX+1` (2) ตัวนับที่ **ห้ามเปลี่ยนย้อนหลัง** ต้อง persist ไม่ใช่ derive (3) ยอมรับ "เลขที่ถูกใช้ฟรี" เมื่อแพ้การแข่งขันได้ (ไม่ต่อเนื่องแต่ไม่มีผลทางบัญชี) ดีกว่ารอ lock ให้ช้า
- **Tests:** `backend/tests/test_finance_receipts.py` §3 (`test_five_receipts_get_five_distinct_sequential_numbers` — 5 ใบได้ `0001..0005` และ `last_seq == 5`) และ §5 (`test_year_sequences_are_independent_per_buddhist_year` — คนละปี พ.ศ. เริ่ม `0001` ใหม่แยกกัน)
- **Date Added:** 2026-09-13

### 🧾 Finance — ใบเสร็จ **idempotent** แต่ใบแจ้งหนี้ **point-in-time** — ความไม่สมมาตรนี้ถูกเข้ารหัสไว้ในรูปทรงของ partial unique index
- **Context/Problem:** ทั้งสองเป็น "เอกสารที่ออกให้บิลเดียวกัน" จึงดูเหมือนควรมีกฎซ้ำกัน แต่จริง ๆ ตรงข้าม: กดออกใบเสร็จซ้ำต้องได้ **เลขเดิม** (การพิมพ์ซ้ำเป็นเรื่องปกติของงานเอกสาร) ส่วนใบแจ้งหนี้ **ต้องกินเลขใหม่** เพราะยอดค้างของนักเรียนเปลี่ยนได้เมื่อจ่ายเพิ่ม ใบเดิมจึงหมดอายุตามธรรมชาติ ⇒ ถ้าใช้กฎเดียวกันทั้งคู่ จะพังข้างใดข้างหนึ่งเสมอ
- **Root Cause:** ใบเสร็จผูกกับ **เหตุการณ์รับเงิน** (เกิดแล้วเกิดเลย ไม่เปลี่ยน) ส่วนใบแจ้งหนี้ผูกกับ **ยอดค้าง ณ เวลาหนึ่ง** (เปลี่ยนได้) — สองสิ่งนี้มี cardinality ต่อบิลไม่เท่ากัน (1 ใบต่อ 1 เหตุการณ์ vs หลายใบต่อบิล) การพยายามใช้ unique index เดียวกันจึงเป็นการฝืนความจริงของโดเมน
- **Correct Pattern/Solution:** เข้ารหัสความต่างไว้ **ใน predicate ของ index** ไม่ใช่ใน `if` ของ service (เพราะ service มี race window):
  ```sql
  CREATE UNIQUE INDEX idx_finance_receipts_tx_active
      ON finance_receipts(student_payment_id, COALESCE(legacy_transaction_id, 0), doc_type)
      WHERE deleted_at IS NULL AND doc_type = 'receipt';   -- ⬅️ invoice ไม่อยู่ใน predicate
  ```
  - service ยังมี idempotency check ของตัวเอง **สองชั้น**: อ่านก่อนเขียน (คืนใบเดิม + `reused: True`, HTTP 200) และ catch `UniqueViolationError` แล้วอ่านซ้ำ (แพ้การแข่งขันเสี้ยววินาที ⇒ คืนใบที่ชนะ ไม่ใช่ error)
  - 🔴 **กับดักของ `COALESCE(..., 0)`:** ถ้าเขียน predicate เป็น `legacy_transaction_id IS NOT NULL` ใบเสร็จของบิลที่ยืนยัน **ก่อนยุค dual-write** (ไม่มีแถว `finance_transactions` ⇒ `legacy_transaction_id` เป็น NULL) จะ **หลุดออกจาก index ทั้งที่ผูกบิลอยู่** ⇒ สองคำขอพร้อมกันสร้างใบเสร็จซ้ำได้ ต้อง normalize ด้วย `COALESCE(..., 0)` ให้คีย์มีค่าเสมอ
  - `legacy_transaction_id` **ไม่ใช่** `student_payments.transaction_id` — ตัวหลังถูก **ทับ** ทุกครั้งที่รับงวดใหม่ จึงใช้ระบุ "งวด" ไม่ได้ (บิลผ่อน 2 งวดจะดูเหมือนมีเหตุการณ์เดียว) ⇒ เก็บ id ของแถว `finance_transactions` ของงวดนั้น ๆ
- **Rule:** (1) ความต่างเชิงโดเมนที่ "ดูเหมือนควรเหมือนกัน" ให้เข้ารหัสใน **schema constraint** ไม่ใช่ใน service logic (2) unique index ที่ใช้กันเอกสารซ้ำต้อง normalize คีย์ให้ไม่มี NULL หลุด — และคิดถึงข้อมูลยุคก่อน migration ด้วย (3) "ออกซ้ำ" ของเอกสารการเงินต้องเป็น **200 + ใบเดิม** ไม่ใช่ 4xx (ผู้ใช้กดพิมพ์ซ้ำด้วยเหตุผลที่ถูกต้อง) (4) เทสต์ต้องยืนยัน **เจตนา** ของความไม่สมมาตร ไม่ใช่แค่พฤติกรรม
- **Tests:** `test_finance_receipts.py` §2 (`test_reissue_returns_same_receipt_without_burning_a_number`, `test_pre_dualwrite_bill_receipt_is_also_idempotent` — อันหลังคือเคส `COALESCE`), §6 (`test_instalment_payments_produce_one_receipt_per_event` — พิสูจน์ว่า `legacy_transaction_id` อยู่ในคีย์จริง โดยออกใบของงวดแรกซ้ำหลังจ่ายงวดที่สอง), §7 (`test_invoice_is_point_in_time_and_gets_a_new_number_every_time`)
- **Date Added:** 2026-09-13

### 🗓️ Finance — ปี พ.ศ. ของเลขเอกสารต้องมาจาก **เหตุการณ์รับเงิน** ไม่ใช่ `student_payments.paid_at` (และต้องคิดเป็นเวลาไทย ไม่ใช่ UTC)
- **Context/Problem:** ใบเสร็จต้องออกย้อนหลังได้ (ผู้ปกครองมาขอทีหลัง) ⇒ พบว่าใบเสร็จของงวดเดือน ธ.ค. 2569 ออกมาเป็นเลขปี **2570** ถ้าออกหลังจากรับงวด ม.ค. 2570 ไปแล้ว — ซึ่งผิด และไปขัดกับรายงานภาษี/สรุปประจำปี
- **Root Cause:** `_confirm_single_payment` **ทับ** `paid_at`/`paid_amount`/`transaction_id` ของ `student_payments` ทุกครั้งที่รับเงินงวดใหม่ ⇒ `paid_at` คือ "เวลาของงวดล่าสุด" เสมอ ไม่ใช่เวลาของงวดที่กำลังออกใบเสร็จ · ซ้ำร้าย `finance_transactions.created_at` เป็น `TIMESTAMP` **naive ที่เก็บเวลา UTC** (ดูบทเรียน TZ ก่อนหน้า) ⇒ UTC+7 ทำให้รายการช่วง 17:00–24:00 UTC ตกเป็น **วันรุ่งขึ้นของไทย** ซึ่งข้ามปี พ.ศ. ได้จริง
- **Correct Pattern/Solution:** อ่าน `finance_transactions.created_at` ของ **งวดนั้น ๆ** แล้วแปลงเป็นไทยก่อนคำนวณปี:
  ```python
  aware = naive_utc.replace(tzinfo=timezone.utc)      # ✅ naive → ติดป้าย UTC
  year_be = aware.astimezone(THAI_TZ).year + BUDDHIST_ERA_OFFSET
  ```
  ⚠️ **ห้ามเรียก `.astimezone()` บนค่า naive ตรง ๆ** — Python จะตีเป็นเวลาท้องถิ่นของเครื่อง ⇒ ได้ปีผิดแบบเงียบ ๆ ต้อง `.replace(tzinfo=timezone.utc)` ก่อนเสมอ (รวมไว้ที่ helper เดียว `_thai_year_be`)
- **Rule:** (1) คอลัมน์ที่ถูก **ทับ** ด้วยเหตุการณ์ใหม่ใช้เป็น "เวลาของเหตุการณ์เดิม" ไม่ได้ — ให้เก็บ id ของเหตุการณ์นั้น ๆ ไว้ต่างหาก (2) ค่าใด ๆ ที่ naive-UTC และมีผล "ข้ามปี/ข้ามวัน" ต้องผ่านการแปลงเป็นไทยก่อนตัดสิน มิฉะนั้นช่วง 7 ชั่วโมงสุดท้ายของทุกวันคือบั๊ก (3) เทสต์ขอบเขตเวลาต้องทดสอบที่ **นาทีที่เส้นแบ่งตกพอดี** ไม่ใช่กลางวัน
- **Tests:** `test_finance_receipts.py` §5 — `@pytest.mark.parametrize` ที่ `2026-12-31 16:59 UTC` → `2569` และ `2026-12-31 17:00 UTC` → `2570` (นาทีเดียวกันเปลี่ยนปี) พร้อมเคสกลางปี/ต้นปีถัดไปเป็นตัวควบคุม
- **Date Added:** 2026-09-13

### 🖨️ PDF — ฟอนต์ไทยต้อง **ส่งไปกับ request** และต้องเป็นฟอนต์ **static** (variable font → Chromium ถอยไปวาด glyph เป็น Type 3)
- **Context/Problem:** F3 ต้องเรนเดอร์ใบเสร็จ/ใบแจ้งหนี้เป็น PDF ที่มีสระ/วรรณยุกต์ไทยถูกตำแหน่ง เลือกสร้างที่ backend ผ่าน **Gotenberg (headless Chromium)** ไม่ใช่ `reportlab`
- **Root Cause — สองข้อแยกกัน:**
  1. **ทำไมไม่ `reportlab`:** ภาษาไทยที่มีตัวหาง + ไม้โท/ไม้เอกซ้อน (ญ ฎ ฐ) ต้องอาศัย **OpenType shaping engine** (harfbuzz) ในการจัดตำแหน่ง glyph — `reportlab` ไม่มี harfbuzz ⇒ วรรณยุกต์ลอยผิดตำแหน่งบนเอกสารที่ครูพิมพ์แจกจริง ส่วน Chromium มี harfbuzz ในตัว
  2. **ทำไมต้องฝังฟอนต์เป็น base64 data URI:** Gotenberg เรนเดอร์ HTML **ใน container ของตัวเอง** ⇒ `url('file:///app/assets/fonts/...')` ไป resolve ที่ filesystem ของ **Gotenberg** ไม่ใช่ของ backend → 404 เงียบ ๆ แล้ว Chromium fallback ไปฟอนต์ที่ไม่มี glyph ไทย = เอกสารออกมาเป็นกล่องสี่เหลี่ยม (การส่งไฟล์ฟอนต์เป็น multipart ก็ได้ผล แต่ผูกกับพฤติกรรมการวางไฟล์ใน working directory ของ Gotenberg ซึ่งต่างกันตามเวอร์ชัน ⇒ data URI ตัดตัวแปรทั้งหมดทิ้ง)
  3. 🔴 **ตัวที่พลาดง่ายที่สุด (พบจากการวัดด้วย `pdffonts` 13 ก.ย. 2026):** ใช้ `NotoSansThai-Variable.ttf` + `@font-face { font-weight: 100 900 }` แล้ว **Chromium/Skia embed ฟอนต์ตัวแปรลง PDF ไม่ได้** ⇒ ถอยไปวาด glyph เป็น **Type 3** (รูปวาด ไม่ใช่ฟอนต์) — เอกสาร **ดูปกติด้วยตา** แต่ `pdffonts` แสดง `[none] Type 3 emb yes sub no` × 11 ก้อน ไฟล์ **92 KB** และร้านพิมพ์/โปรแกรมอ่านออกเสียงไม่ยอมรับ · เปลี่ยนเป็น static 2 ไฟล์ (400/700) → `AAAAAA+NotoSansThai-Bold  CID TrueType  emb yes sub yes` ไฟล์ **17 KB** ⇒ **ต่างกัน 5.5 เท่า**
- **Correct Pattern/Solution:** จับคู่ "ไฟล์ ↔ น้ำหนัก" ไว้ที่ constants ที่เดียว แล้วให้เทมเพลตวนสร้าง `@font-face` ต่อไฟล์:
  ```python
  RECEIPT_FONT_FILES = {"regular": ("NotoSansThai-Regular.ttf", 400),
                        "bold":    ("NotoSansThai-Bold.ttf", 700)}
  ```
  ```html
  {% for f in font_faces %}
  @font-face { font-family: '{{ font_family }}'; src: url('{{ f.uri }}') format('truetype');
               font-weight: {{ f.weight }}; font-style: normal; font-display: block; }
  {% endfor %}
  ```
  ⇒ **เพิ่ม/ลดน้ำหนักต้องเพิ่มไฟล์** ไม่ใช่ใส่ `font-weight: <ช่วง>` · ทุก `@font-face` ใช้ family name เดียวกันแล้วแยกด้วย `font-weight` (ถ้าไม่มีไฟล์ของน้ำหนักที่ใช้ Chromium จะ **synthesize** ตัวหนาเอง → สระ/วรรณยุกต์เพี้ยน) · ตั้ง `_MARGINS` ของ Gotenberg เป็น `0` ให้ CSS ในเทมเพลตเป็นแหล่งเดียวของระยะขอบ (ไม่งั้นได้ระยะขอบสองชั้น ~26 มม. และแก้ที่เทมเพลตไม่เห็นผล)
- **Rule:** (1) service ที่เรนเดอร์ HTML ต้องได้ "ทุกอย่างที่ต้องใช้" ไปกับ request — ห้ามพึ่งไฟล์ในเครื่องของ service นั้น (2) ฟอนต์สำหรับ PDF: **static per-weight เท่านั้น** (3) อย่าตัดสินคุณภาพ PDF ด้วยตา — ต้องดู `pdffonts` (4) งานเอกสารที่พิมพ์จริง ให้ rasterize เป็น PNG แล้ว **อ่านภาพ** ด้วย — บั๊ก "ป้ายชนตัวเลข" และ "ใบแจ้งหนี้ใช้ถ้อยคำของใบเสร็จ" เจอด้วยวิธีนี้เท่านั้น ไม่มี assertion ไหนจับได้
- **Tests:** `test_finance_receipts.py` §11 — mock `html_to_pdf` แล้วตรวจ HTML ที่ส่งออก (มี `data:font/ttf;base64,` ครบ 2 น้ำหนัก + คำอ่านจำนวนเงิน + ไม่เหลือ `{{`) · เทสต์จริง 1 ตัวที่ `skip` เมื่อ `gotenberg_configured()` เป็น `None` (ค่า default คือ `localhost`) และ **assert ว่ามี `/FontFile2` อยู่จริง** เพื่อกันการถอยกลับไปเป็น Type 3
- **Date Added:** 2026-09-13

### 🧪 PDF — `grep /FontFile2` ในไฟล์ PDF ดิบ ๆ ได้ **false negative** เพราะ PDF 1.5+ บีบอัด dictionary ไว้ใน object stream (และ Skia เขียน ToUnicode เป็น `bfrange`)
- **Context/Problem:** เขียนสคริปต์ตรวจว่าฟอนต์ไทยถูกฝังจริงหรือไม่ด้วยการค้น `b"/FontFile2"` ในไบต์ของ PDF ⇒ ได้ **0** ทั้งที่ไฟล์มีฟอนต์ฝังอยู่จริง ทำให้เกือบสรุปผิดว่าฟอนต์ไม่ได้ฝัง และเกือบ "แก้" โค้ดที่ถูกอยู่แล้ว
- **Root Cause:** PDF 1.5+ เก็บ **object dictionary** ไว้ใน *object stream* ที่บีบอัดด้วย FlateDecode ⇒ `/FontFile2`, `/BaseFont` ไม่ปรากฏในไบต์ดิบ · อีกกรณีที่เจอพร้อมกัน: การ parse `ToUnicode` CMap ด้วย regex `<x> <y>` (แบบ `bfchar`) **นับอักษรไทยขาด** เพราะ Skia เขียนช่วง glyph ที่ติดกันเป็น **`bfrange`** (`<0001> <000A> <0E01>`) ไม่ใช่คู่ทีละตัว ⇒ ตัวอักษรอย่าง `ำ` (U+0E33) อยู่ใน range จึง "หาย" จากผลนับ
- **Correct Pattern/Solution:** คลาย zlib ของทุก stream แล้วค่อยค้น (ดู `_pdf_has_embedded_truetype` ใน `test_finance_receipts.py`) และสำหรับ CMap ให้ parse **ทั้ง** `beginbfchar/endbfchar` และ `beginbfrange/endbfrange` · **ตัวตัดสินสุดท้ายคือ `pdftotext -enc UTF-8`** ไม่ใช่ regex ของเราเอง (ยืนยันว่า U+0E33 ถูกเก็บ และรูป decomposed `U+0E4D U+0E32` ไม่ปรากฏ) · และอย่าตัดสินจาก **ขนาดไฟล์**: Chromium **subset** ฟอนต์ ⇒ PDF เล็ก (17–20 KB) เป็นเรื่องปกติ
- **Rule:** (1) อย่า grep โครงสร้างไฟล์ที่ระบุว่าบีบอัดได้ — คลายก่อน (2) regex ที่ "นับได้น้อยกว่าจริง" อันตรายกว่า regex ที่ error เพราะมันให้ข้อสรุปที่ผิด (3) ใช้เครื่องมือมาตรฐาน (`pdffonts`/`pdftotext`) เป็นผู้ตัดสินเมื่อมี — เราไม่ต้องเขียน parser ของตัวเอง (4) ขนาดไฟล์ไม่ใช่หลักฐานว่าฟอนต์ฝังหรือไม่
- **Tests:** `_pdf_has_embedded_truetype()` ใช้ในเทสต์จริงของ §11 · helper `_assert_tz_aware_iso()` ในไฟล์เดียวกันกันอีกกับดักหนึ่ง (Pydantic v2 เขียน UTC เป็น `Z` ไม่ใช่ `+00:00` — ที่ต้องกันคือกรณีหลุดเป็น naive ซึ่ง JS จะตีเป็นเวลาเบราว์เซอร์)
- **Date Added:** 2026-09-13

### 🧾 ใบเสร็จผูกกับ **งวดรับเงิน** ไม่ใช่ **บิล** — "ออกใบเสร็จทั้งหมด" จึงข้ามใบของงวดก่อนหน้าไป
- **Context/Problem:** ตอนผูกปุ่มออกใบเสร็จในหน้ารายละเอียดโปรเจกต์ (F3) ต้องเลือกว่า `ReceiptIssueRequest` จะส่ง `transaction_id` ไปด้วยหรือไม่ ถ้าไม่ส่ง backend จะเลือก **งวดรับเงินล่าสุด** ของบิลนั้น (`_resolve_event` คืน `events[-1]`) ⇒ บิลที่ผ่อนจ่าย 500 + 500 แล้วกด "ออกใบเสร็จทั้งหมด" จะได้ **ใบเดียว** (ของงวดที่ 2) ส่วนใบของงวดแรก (500 บาท) จะไม่มีใครออกให้ และ **ไม่มีสัญญาณเตือนใด ๆ** ว่าขาด
- **Root Cause:** `student_payments` 1 แถว = 1 บิล แต่ 1 บิลมีได้หลาย **เหตุการณ์รับเงิน** (`finance_transactions` แถวละงวด ซึ่งเป็นตัวที่ partial unique index `(student_payment_id, COALESCE(legacy_transaction_id,0), doc_type)` ใช้กันซ้ำ) ⇒ "ใบเสร็จ 1 ใบ : 1 เหตุการณ์รับเงิน" ไม่เท่ากับ "1 บิล" · และ frontend **มองไม่เห็น** ว่าบิลหนึ่งมีกี่งวด เพราะ `CollectionStatus.students[]` ให้มาแค่ `paid_amount` สะสม — นับงวดจาก `paid_amount` ไม่ได้ (บิลที่จ่ายครบครั้งเดียวกับบิลที่ผ่อนสองครั้งมี `paid_amount` เท่ากันได้)
- **Correct Pattern/Solution:** รอบนี้เลือก **ไม่ส่ง `transaction_id`** (พฤติกรรมที่ต้องการ 90% ของเคส: บิลจ่ายครั้งเดียว) และกันความเสียหายด้วยการที่ใบเสร็จเป็น **idempotent** — กดซ้ำไม่กินเลข ไม่ทำข้อมูลเพี้ยน ⇒ ข้อผิดพลาดที่เป็นไปได้คือ "ขาดใบ" ไม่ใช่ "ใบซ้ำ" ซึ่งกู้คืนได้ · การออกใบของงวดเก่าเป็นการ**เพิ่มความสามารถ** ต้องมี endpoint list งวดรับเงินของบิลก่อน (`GET /finance/payments/{id}/events`) แล้วให้ผู้ใช้เลือก — **ยังไม่ได้ทำ** · ระบุข้อจำกัดนี้ไว้ใน docstring ของ `CollectionDetail.vue` ไม่ใช่ปล่อยเป็นความรู้ในหัว
- **Rule:** (1) เมื่อ "1 ใบเอกสาร : 1 เหตุการณ์" ให้ตรวจก่อนว่า frontend มองเห็น "เหตุการณ์" หรือเห็นแค่ "ยอดสะสม" — ถ้าเห็นแค่ยอดสะสม แปลว่ายังเลือกเหตุการณ์ไม่ได้ (2) ออกแบบให้ **idempotent ฝั่งที่กดซ้ำได้** เพื่อให้ข้อผิดพลาดที่เหลือเป็นแบบ "ขาด" (กู้คืนได้) ไม่ใช่ "เกิน" (แก้ยาก) (3) ข้อจำกัดที่รู้ตัวต้องเขียนเป็นคอมเมนต์/เอกสารที่จุดที่คนจะไปเจอ ไม่ใช่รอให้มีคนถาม
- **Tests:** `test_finance_receipts.py` §8 (ผ่อนชำระ 500+500 → ได้ 2 ใบ โดยใบที่ 2 มาจากการส่ง `transaction_id` เอง) และ §2 (ออกซ้ำ → `reused: True` เลขเดิม) — สองเทสต์นี้คือหลักฐานว่า "ขาดใบ" เป็นความจริง ไม่ใช่ความเข้าใจผิด
- **Date Added:** 2026-09-13

### 🔒 ล็อกสองทรัพยากรคนละระดับ = deadlock ที่กลายเป็น **500** เพราะ asyncpg โยน exception ที่ router ไม่รู้จัก
- **Context/Problem:** `_issue_one` (F3) ล็อก (ก) แถว `student_payments` ของบิลนั้นผ่าน `FOR UPDATE OF SP` ใน `_load_payment` และ (ข) แถว `receipt_sequences` ของ `(ห้อง, ปี, ชนิด)` ซึ่ง **ใช้ร่วมกันทุกใบของห้อง/ปีนั้น** — ลำดับการล็อก "สลับกันได้" ระหว่างสองคำขอ ทำให้เกิด `DeadlockDetectedError` (40P01) แล้วผู้ใช้เห็น **500** ซึ่งแปลว่า "โค้ดเราพัง" ทั้งที่ระบบทำงานถูก · ที่แย่กว่านั้น: ถ้า `issue_receipts_batch` เป็นผู้แพ้ **ใบทั้ง 20 ใบ rollback หมด** ทั้งที่ผู้ใช้แค่กดปุ่มเดียว
- **Root Cause:** สองเส้นทางเข้าถึงทรัพยากรคู่เดียวกันในลำดับตรงข้ามกัน — batch ยึดบิล P1 แล้วยึด sequence ไว้จนจบ transaction ขณะที่คำขอเดี่ยวของ P5 ยึดบิล P5 แล้วไปรอ sequence ⇒ batch ไปต่อที่ P5 แล้วไปรอ P5 ที่คำขอเดี่ยวยึดอยู่ = วนกลับมาที่เดิม · และ `DeadlockDetectedError` **ไม่อยู่ในรายการ `except` ของ router** ⇒ หลุดเป็น 500
- **Correct Pattern/Solution:** บังคับให้ **"ลำดับการล็อก" เป็นลำดับเดียวเสมอ** ด้วย `pg_advisory_xact_lock` บน `room_id` เป็น **การกระทำแรก** ก่อนแตะแถวใด ๆ:
  ```python
  _ISSUE_LOCK_NAMESPACE = 0x52454350          # 'RECP' — อ่านออกว่าเป็นของ receipt
  await conn.execute("SELECT pg_advisory_xact_lock($1, $2)", _ISSUE_LOCK_NAMESPACE, target_room_id)
  ```
  ⇒ เอาลำดับที่สลับได้ออกไป **ทั้งคลาส** ไม่ใช่แก้ทีละคู่ · `_xact_` ปล่อยเองเมื่อจบ transaction และ **เรียกซ้ำใน transaction เดียวกันไม่บล็อก** ⇒ batch ที่เรียกในลูปได้ล็อกครั้งเดียวที่ item แรกแล้วถือไปจน commit · namespace เป็นเลขคงที่ของโมดูล ไม่ใช่ค่าที่ derive จากข้อมูล
- **Rule:** (1) ถ้าโค้ดล็อกมากกว่าหนึ่งแถวใน transaction เดียว **ต้องเขียนลำดับการล็อกให้เป็นลำดับเดียวเสมอ** แล้วใส่คอมเมนต์ "ห้ามย้ายตำแหน่งนี้" กำกับ (2) advisory lock คือเครื่องมือจัดลำดับ **ระดับธุรกิจ** (ต่อห้อง) ไม่ใช่ระดับแถว — ใช้เมื่อทรัพยากรที่แย่งกันเป็น "ตรรกะ" ไม่ใช่แถวเดียว (3) exception ของ DB ที่ไม่อยู่ใน `except` ของ router จะกลายเป็น 500 เสมอ ⇒ ต้องรู้ว่า driver โยนอะไรได้บ้าง (4) ราคาที่จ่ายคือการ serialize การออกเอกสาร "ต่อห้อง" ซึ่งแทบไม่ต่างจากเดิมเพราะแถว sequence serialize อยู่แล้ว — และการออกเอกสารคือคนกด ไม่ใช่ bulk job
- **Tests:** `test_finance_receipts.py` §1/§6 (batch 20 ใบ + คำขอเดี่ยวปนกัน) · **ยังไม่มีเทสต์ที่ยิงพร้อมกันจริงเพื่อบังคับ deadlock** — เป็นเทสต์ที่ต้องใช้สอง connection และยอมรับความ flaky ⇒ กันด้วยการออกแบบ + คอมเมนต์อธิบายกลไกแทน
- **Date Added:** 2026-09-13

### 🚧 `f"{seq:04d}"` **ไม่ error** เมื่อเกิน 9999 — มันกว้างขึ้นเอง แต่ path param ที่ผูกกับ pattern 4 หลักจะปฏิเสธตลอดกาล
- **Context/Problem:** เลขเอกสาร `RECEIPT_NO_TEMPLATE = "{prefix}-{year_be:04d}-{seq:04d}"` และ `RECEIPT_NO_PATTERN = r"^[A-Z]{3}-\d{4}-\d{4}$"` ซึ่งเป็น **path param** ของ `GET /finance/receipts/{receipt_no}` และ `/pdf` ⇒ ใบที่ 10000 จะ INSERT สำเร็จและโผล่ในทะเบียน แต่เปิดดู/พิมพ์ซ้ำ **ไม่ได้ตลอดกาล (422)** — เอกสารที่ออกให้ผู้ปกครองไปแล้วเปิดกลับไม่ได้
- **Root Cause:** format spec `04d` เป็น **ความกว้างขั้นต่ำ** ไม่ใช่ขีดจำกัด ⇒ 10000 กลายเป็น `"10000"` (5 หลัก) โดยไม่มี exception ใด ๆ · และไม่มีใครตรวจว่าค่าที่จะเก็บลง DB ยัง match กับ pattern ที่ route ใช้อยู่หรือไม่ ⇒ สองที่นี้ **ผูกกันด้วยจำนวนหลัก** แต่ไม่มีอะไรบังคับให้ตรงกัน
- **Correct Pattern/Solution:** เพดานต้องเป็น **ค่าคงที่ที่มีชื่อ + คอมเมนต์อธิบายว่าใครผูกกับมัน** และต้อง **raise ใน transaction เดียวกับการจองเลข** เพื่อไม่ให้เลขถูกเผา:
  ```python
  RECEIPT_SEQ_MAX = 9999
  RECEIPT_SEQ_OVERFLOW_MSG = ("เลขเอกสารของปีนี้เต็มแล้ว (ครบ 9999 ฉบับ) — กรุณาติดต่อผู้ดูแลระบบ "
                              "เพื่อขยายรูปแบบเลขเอกสารก่อนออกฉบับต่อไป")
  ...
  if seq > RECEIPT_SEQ_MAX:
      raise ValueError(RECEIPT_SEQ_OVERFLOW_MSG)   # raise ใน txn ⇒ last_seq rollback กลับ
  ```
  และ **เทสต์ต้องผูกสองที่นี้เข้าด้วยกัน**: ออกใบที่ seq = `RECEIPT_SEQ_MAX` แล้ว `GET` ด้วยเลขนั้นจริง (ไม่ใช่แค่ `re.fullmatch` กับ pattern) ⇒ ถ้ามีใครขยับเพดานขึ้นโดยไม่แก้ pattern เทสต์จะ fail ทันที
- **Rule:** (1) format spec ไม่ใช่ validation (2) เมื่อค่าหนึ่งถูกใช้ทั้ง "สร้าง" และ "ตรวจ" ต้องมีเทสต์ที่รัน **เส้นทางจริง** ผ่านทั้งสองทาง (3) `raise` หลังจองเลขต้องอยู่ใน transaction เดียวกันเสมอ ไม่งั้นเลขถูกเผา (4) ข้อความ error ต้องบอก **สิ่งที่ผู้ใช้ทำต่อได้** ("ติดต่อผู้ดูแลระบบ") ไม่ใช่แค่บอกว่าผิด
- **Tests:** `test_finance_receipts.py` §12 — `test_doc_number_overflow_is_rejected_and_does_not_burn_the_number` (400 + `last_seq` ยังเป็น 9999) คู่กับ `test_the_last_available_seq_is_still_openable_by_its_doc_number` (seq 9999 เปิดผ่าน route จริงได้ 200)
- **Date Added:** 2026-09-13

### 📄 เอกสาร "point-in-time" ต้องใช้วันที่ **ออกเอกสาร** ไม่ใช่เวลาของเหตุการณ์ล่าสุด (`paid_at` ถูกทับทุกงวด)
- **Context/Problem:** ใบแจ้งหนี้ (F3) ส่ง `event_at = pay["paid_at"]` เข้าไปคำนวณปี พ.ศ. ของเลขเอกสาร ⇒ บิลที่ผ่อนจ่ายไว้เมื่อปลายปีก่อน แล้วออกใบแจ้งหนี้เมื่อต้นปีนี้ ได้เลข `INV-**2569**-0001` ทั้งที่เอกสารลงวันที่ 2570 · และที่ผู้ใช้สังเกตได้จริงคือ **ความไม่สม่ำเสมอในวันเดียวกัน**: บิลที่ยังไม่จ่ายเลย (`paid_at IS NULL`) ได้เลขของวันนี้ ส่วนบิลที่ผ่อนแล้วได้เลขของปีที่แล้ว ⇒ สองใบที่ออกห่างกันไม่กี่นาทีอยู่คนละชุดเลข ซึ่งอธิบายให้ผู้ตรวจสอบไม่ได้
- **Root Cause:** `_confirm_single_payment` เขียน `paid_at = NOW()` **ทุกงวด** ⇒ `paid_at` คือ "เวลาของ **งวดล่าสุด**" ไม่ใช่ "เวลาของเหตุการณ์ตั้งต้น" และไม่ใช่ "เวลาของวันนี้" · ใบเสร็จกับใบแจ้งหนี้มีความหมายเชิงเวลาต่างกัน (receipt = ณ เหตุการณ์รับเงิน · invoice = ณ วันออกเอกสาร) แต่โค้ดเดิมใช้ตัวแปรเดียวกันกับทั้งสอง
- **Correct Pattern/Solution:** แยกให้ชัดด้วย `event_at`:
  ```python
  # ใบเสร็จ → ปีของ "งวดที่ออกใบนั้น" (แหล่งความจริง = finance_transactions.created_at)
  event = await cls._resolve_event(...)          # event["event_at"] = created_at ของงวดนั้น
  # ใบแจ้งหนี้ → ไม่ผูกกับเหตุการณ์รับเงิน ⇒ event_at = None แล้วใช้ "วันนี้" ตามเวลาไทย
  event = {"legacy_transaction_id": None, "amount": outstanding,
           "paid_total_after": paid_amount, "event_at": None}
  ...
  year_be = (cls._thai_year_be(event["event_at"]) if event["event_at"] is not None
             else datetime.now(timezone.utc).astimezone(THAI_TZ).year + BUDDHIST_ERA_OFFSET)
  ```
  และเขียนคอมเมนต์ 🚨 "ห้ามใส่ `pay["paid_at"]`" ตรงจุดที่คนจะไปแก้
- **Rule:** (1) ก่อนใช้คอลัมน์เวลา ให้ถามว่า "มันถูกทับด้วยอะไรได้อีก" — คอลัมน์ที่ถูก `UPDATE` ทุกครั้งที่เกิดเหตุการณ์ซ้ำ ๆ **ไม่ใช่** เวลาของเหตุการณ์ตั้งต้น (2) เอกสารสองชนิดที่ความหมายเชิงเวลาต่างกัน ต้องมีตัวแปรแยก ไม่ใช่ใช้ร่วมกันเพราะ "ค่าเดียวกันตอนที่เขียนโค้ดครั้งแรก" (3) บั๊กแบบนี้เงียบเพราะเลขยัง "ถูก" ตามรูปแบบ — จับได้ด้วยการเทสต์ **สองเคสเทียบกัน** (จ่ายแล้ว vs ยังไม่จ่าย ในวันเดียวกัน) ไม่ใช่เทสต์เคสเดียว
- **Tests:** `test_finance_receipts.py` §12 — `test_invoice_year_be_follows_the_issue_date_not_the_last_instalment` (ผ่อนปีก่อน → ต้องได้ปีนี้) และ `test_invoice_year_is_the_same_for_a_paid_and_an_unpaid_bill` (สองบิลวันเดียวกัน → ชุดเลขเดียวกัน 0001/0002) — ทั้งคู่ **fail ถ้าใส่ `pay["paid_at"]` กลับ** (พิสูจน์ด้วย mutation แล้ว)
- **Date Added:** 2026-09-13

### 🔐 เส้นทางที่เปิดด้วย `require_member` = **สมาชิกทุกคนอ่านได้** ⇒ ข้อความ error ห้ามมี URL/hostname ภายใน
- **Context/Problem:** เส้นทางดาวน์โหลด PDF เปิดแค่ `require_member` (นักเรียนก็เข้าได้) แต่ตอนต่อ Gotenberg ไม่ติด โค้ดเดิมส่ง `httpx` exception ที่มี `http://classroom-management_infra_gotenberg:3000` ติดขึ้นไปถึงผู้ใช้ ⇒ หลุดชื่อ container และโครงสร้างเครือข่ายภายในให้ทุกคนในห้องอ่าน — และไม่มีประโยชน์กับผู้ใช้เลยเพราะเขาแก้เองไม่ได้
- **Root Cause:** ข่าวสารสองแบบถูกรวมเป็นข้อความเดียว — "ข้อมูลสำหรับ **สอบสวน**" (URL, status, เนื้อความจาก upstream) กับ "ข้อความสำหรับ **ผู้ใช้**" (ทำอะไรต่อได้) · มองข้ามเพราะสมองคิดถึงคนที่ debug ไม่ใช่คนที่กดปุ่ม
- **Correct Pattern/Solution:** แยกทางกันที่จุดโยน exception — รายละเอียดจริงไปที่ `logger.error()` ฝั่ง server ส่วนข้อความที่ผู้ใช้เห็นเป็นค่าคงที่ใน constants:
  ```python
  logger.error("สร้าง PDF ไม่สำเร็จ: ต่อ Gotenberg ไม่ได้ (url=%s): %s", url, e)
  raise PdfRenderError(PDF_RENDER_UNAVAILABLE_MSG) from e
  ```
  และ **เทสต์ต้องตรวจที่ต้นทาง** (`html_to_pdf` ตรง ๆ) ไม่ใช่ที่ข้อความของ router — ถ้าต้นทางมี URL ต่อให้ router ตัดทิ้งก็ยังหลุดทางอื่นได้ · เทสต์เดิมที่ `assert "Gotenberg" in detail` **ล็อกนโยบายเก่าไว้** ⇒ ต้องแก้ assertion นั้นด้วย ไม่ใช่ปล่อยให้ผ่าน
- **Rule:** (1) ดู `require_member`/public ทุกครั้งก่อนตัดสินว่าใส่ข้อมูลอะไรใน error ได้ (2) แยก "log ไว้สอบสวน" ออกจาก "ข้อความถึงผู้ใช้" เสมอ — `raise X(...) from e` ไม่ได้แปลว่าห้ามเก็บ `e` ไว้ใน log (3) เทสต์ที่ assert ข้อความ error ต้อง assert **สิ่งที่ต้องไม่มี** ด้วย ไม่ใช่แค่สิ่งที่ต้องมี (4) เมื่อนโยบายเปลี่ยน ต้องตามไปแก้ assertion เก่าที่ล็อกนโยบายเดิม — ไม่งั้นมันจะกลายเป็นเทสต์ที่บังคับให้ทำผิด
- **Tests:** `test_finance_receipts.py` §12 — `test_pdf_failure_message_carries_no_internal_url` (ตรวจทั้งสองสาขา: ต่อไม่ติด และ upstream ตอบ ≠ 200) และ `test_pdf_render_failure_maps_to_502` ที่แก้ให้ assert ว่า **ไม่มี** `Gotenberg`/`http`/`localhost`/`3000` ใน detail (เดิม assert ว่าต้องมี)
- **Date Added:** 2026-09-13

### 🏁 การ fetch ที่ผูกกับตัวกรองต้องมี "ตัวนับรุ่น" — ลำดับที่คำตอบกลับมาไม่รับประกัน
- **Context/Problem:** หน้าจอการเงินที่ `watch(period)` แล้วยิง API (ReceiptList, BudgetList, FinancialStatements, FinanceDashboard) เปิดโอกาสให้ผู้ใช้สลับเดือน/แท็บเร็ว ๆ จนมีคำขอซ้อนกัน ⇒ คำตอบ **ไม่ได้กลับตามลำดับที่ส่ง** (โดยเฉพาะเมื่อ backend รัน 3 replica หลัง Traefik คำขอสองอันถูกคนละ worker รับ) ⇒ `items` ถูกเขียนด้วยข้อมูลของ **ตัวกรองที่ผู้ใช้ไม่ได้เลือกแล้ว** ขณะที่ป้ายบนจอบอกตัวกรองใหม่ = "ตัวเลขถูกแต่ป้ายผิด" ซึ่ง **แย่กว่าโหลดไม่ขึ้น** เพราะดูเหมือนถูก · และ `isLoading` ถูกปิดไปแล้วโดยคำตอบอันแรกที่มาถึง ⇒ ไม่มีสปินเนอร์ให้รู้ว่ายังไม่จบ
- **Root Cause:** `load()` ถูกเรียกซ้ำได้ แต่ผลลัพธ์ไม่มีตัวระบุว่า "คำตอบนี้มาจากคำขอไหน" ⇒ คำตอบที่มาถึงทีหลังเขียนทับเสมอ ไม่ว่ามันจะเก่ากว่าหรือไม่
- **Correct Pattern/Solution:** ตัวนับรุ่นแบบ 3 บรรทัด (`frontend/src/utils/latest.ts`) — **ต้องเช็คให้ครบทั้งสามจุด**:
  ```ts
  const token = guard.begin();
  try { const rows = await Svc.get(...);
        if (!guard.isCurrent(token)) return;      // ① ก่อนเขียนข้อมูล
        items.value = rows; }
  catch (e) { if (!guard.isCurrent(token)) return;  // ③ ใน catch
              hasError.value = true; }
  finally { if (guard.isCurrent(token)) isLoading.value = false; }  // ② ก่อนปิดสปินเนอร์
  ```
  ⚠️ **ห้ามใช้ `guard` ตัวร่วมกันสองตัวโหลดในหน้าเดียว** — `begin()` ของตัวหนึ่งจะทำให้อีกตัวกลายเป็น "เก่า" ทันที แล้วตัวที่ถูกฆ่าจะไม่ปิด `isLoading` ของตัวเอง ⇒ สปินเนอร์ค้างถาวร (FinanceDashboard มี 2 ตัว ⇒ 2 guard)
  🚫 **ไม่ใช้ `AbortController`** เพราะ axios จะ reject ด้วย `CanceledError` ซึ่งปะปนกับ error จริงใน `catch` และต้องแยกแยะเพิ่ม (`axios.isCancel`) — ของจริงที่ต้องการคือ "รู้ว่าคำตอบนี้ยังเป็นตัวล่าสุดไหม" ซึ่งตัวนับทำได้ตรงกว่าและ **ไม่มี error ปลอมเกิดขึ้นเลย**
  📌 `Promise.all` ที่เป็นชุดเดียวกัน (overview + budgets + categories) ต้องใช้ token เดียว ⇒ ทิ้งทั้งชุด ไม่ใช่ทีละตัว ไม่งั้นค่าที่เขียนลง ref ต่าง ๆ อาจมาจากคนละช่วงเวลา
- **Rule:** (1) ทุก `load()` ที่ถูกเรียกจาก `watch` ต้องมี guard (2) เมื่อมีหลายคำขอที่ต้อง "ตรงกัน" ให้รวมเป็นชุดเดียวแล้วใช้ token เดียว (3) legacy view ที่ไม่ได้อยู่ในขอบเขตงาน — **รายงาน ไม่แก้** (4) ตัวช่วยที่ถูกใช้ 4 ที่ต้องมี unit test และ unit test นั้นต้องผ่าน mutation test
- **Tests:** `frontend/src/utils/__tests__/latest.spec.ts` (7 เทสต์: token โมฆะ, คำขอซ้อนกลับลำดับ, สอง guard อิสระ, token 0 ต้องไม่ถูกตีว่าลัด) — **ยืนยันด้วย mutation test**: เปลี่ยน `++latest` เป็น `latest++` แล้ว **6 ใน 7 fail**
- **Date Added:** 2026-09-13

### ⏱️ `URL.revokeObjectURL` ต้อง **เลื่อนออกไปหนึ่งคาบ** — revoke ต่อจาก `click()` ทำให้ไฟล์ถูกยกเลิกเงียบ ๆ
- **Context/Problem:** ตัวช่วย `downloadBlob` เดิม revoke blob URL ทันทีในบรรทัดถัดจาก `link.click()` ⇒ บน Firefox และ iOS Safari ไฟล์ถูกยกเลิก **โดยไม่มี exception ให้จับ** ผู้ใช้เห็น "ดาวน์โหลดสำเร็จ" แต่ไม่มีไฟล์ หรือได้ไฟล์ 0 ไบต์ ซึ่งแยกไม่ออกจาก "ระบบพัง" สำหรับครูที่รอใบเสร็จอยู่
- **Root Cause:** `click()` แค่ **เข้าคิว** การนำทางไว้ — เบราว์เซอร์ไปอ่าน blob URL จริงแบบ **asynchronous** (FileSaver.js ใช้ `setTimeout` 40 วินาทีด้วยเหตุผลเดียวกัน) ⇒ revoke ในคาบเดียวกันคือแข่งกับเบราว์เซอร์ ซึ่งบางตัวแพ้
- **Correct Pattern/Solution:**
  ```ts
  link.click(); link.remove();
  // คืนหน่วยความจำในคาบถัดไป — ห้ามย้ายขึ้นมาเป็นบรรทัดถัดจาก click()
  window.setTimeout(() => window.URL.revokeObjectURL(url), 0);
  ```
  `setTimeout(..., 0)` ไม่ได้หน่วงให้ผู้ใช้รู้สึก — มันย้าย revoke ไปคนละ task ⇒ เบราว์เซอร์ได้เริ่มโหลดก่อนเสมอ · ยังต้อง revoke ทุกครั้งอยู่ (ไม่ revoke เลย = Blob ทั้งก้อนถูก pin ในหน่วยความจำจนกว่าจะปิดแท็บ และไฟล์การเงินใหญ่ระดับหลายร้อย KB)
- **Rule:** (1) ทรัพยากรที่ "ปล่อยทันที" ได้ไม่ใช่ทรัพยากรที่ผู้บริโภคยังไม่เริ่มใช้ (2) ถ้า API ทำงานแบบ async แต่หน้าตาเหมือน sync ให้สงสัยว่ามีคิวอยู่เบื้องหลัง (3) บั๊กที่ "ไม่มี exception" ต้องจับด้วยการทดสอบบนเบราว์เซอร์จริง ไม่ใช่ด้วย unit test — เมื่อทำไม่ได้ ให้เขียนเหตุผลไว้ในคอมเมนต์ที่จุดนั้น
- **Tests:** ไม่มี unit test (jsdom ไม่จำลองพฤติกรรม download ของเบราว์เซอร์) — ป้องกันด้วยคอมเมนต์อธิบายกลไกใน `frontend/src/utils/download.ts`
- **Date Added:** 2026-09-13

### 🧬 เทสต์ regression ที่ "ผ่านทันที" ไม่ใช่หลักฐาน — ต้อง **mutation test** ก่อนเชื่อ
- **Context/Problem:** หลังรีวิวแบบ adversarial พบ 12 ประเด็นที่รอดการหักล้างและแก้ไป 8 ข้อ การเขียนเทสต์ปิดบั๊กเหล่านั้นแล้วเห็น "passed" **ไม่ได้พิสูจน์อะไร** — อาจเป็นเพราะเทสต์ไม่ได้แตะโค้ดที่แก้เลย (เช่น setup ไม่ถึงเงื่อนไข) แล้วบั๊กจะกลับมาโดยที่ CI เขียว
- **Root Cause:** เทสต์ที่เขียนตาม "สิ่งที่โค้ดทำ" (implementation) แทน "สิ่งที่ต้องเป็น" (behavior) จะผ่านทั้งกับโค้ดที่ถูกและผิด · อ่านเทสต์แล้ว "ดูน่าเชื่อ" ไม่ใช่การวัด
- **Correct Pattern/Solution:** **แก้โค้ดให้เป็นบั๊กเดิมกลับไป แล้วดูว่าเทสต์ fail** — ถ้าไม่ fail แปลว่าเทสต์ไม่มีฟัน:
  ```bash
  cp src.py /tmp/orig
  sed -i 's/^        if seq > RECEIPT_SEQ_MAX:$/        if False:  # MUTANT/' src.py
  pytest -k "overflow"        # ต้อง FAIL
  cp /tmp/orig src.py         # คืนค่า แล้ว grep ยืนยันว่าไม่เหลือ MUTANT
  ```
  ผลรอบนี้: mutant "invoice ใช้ `pay["paid_at"]`" → **2 fail** · "ถอดเพดาน seq" → **1 fail** · "หลุด URL ใน error" → **1 fail** · ฝั่ง frontend: `++latest` → `latest++` → **6 ใน 7 fail** · (รอบก่อนหน้า: `formatThaiDateTime` ฉบับ UTC → **4 ใน 12 fail**)
- **Rule:** (1) เทสต์ที่ปิดบั๊กต้องพิสูจน์สองทาง — **fail กับโค้ดเก่า** และ **pass กับโค้ดใหม่** (2) mutation ที่เลือกต้องเป็น **บั๊กจริงที่เคยเกิด** ไม่ใช่การสุ่มแก้โค้ด (3) คืนค่าจาก backup แล้ว `grep` ยืนยันว่าไม่เหลือ mutant ก่อนไปต่อ (4) เขียนผล mutation ไว้ในคอมเมนต์หัวข้อของเทสต์ — คนอ่านจะได้รู้ว่าเทสต์นี้มีฟันโดยไม่ต้องลองเอง
- **Tests:** เป็น **วิธี** ไม่ใช่เทสต์ — ใช้กับทุกข้อใน `test_finance_receipts.py` §12 และ `latest.spec.ts`
- **Date Added:** 2026-09-13

### 🧬 mutation test ที่ "NOT-CAUGHT" **ไม่ได้แปลว่าเทสต์ไม่มีฟันเสมอไป** — ต้องแยก equivalent mutant ออกจากช่องโหว่จริงก่อนแก้
- **Context/Problem:** รัน mutation harness 7 ตัวเพื่อปิดงาน void ใบเสร็จ + เลขปี พ.ศ. แล้ว **M6 ได้ NOT-CAUGHT** — ถอด `AND R.status = 'active'` ออกจาก `get_receipts` (`receipts.py:610`) แล้วเทสต์ทั้งไฟล์ยังเขียว ปฏิกิริยาแรกคือ "ต้องไปเขียนเทสต์เพิ่ม" ซึ่งนำไปสู่เทสต์ที่ seed `status='voided' AND deleted_at IS NULL` ลงตารางตรง ๆ — และมันจะ **ล้มด้วย `CheckViolationError`** เพราะ `chk_receipt_voided_is_deleted` (`init_db.py:459`) ห้ามสถานะนั้นอยู่แล้ว
- **Root Cause:** `AND R.deleted_at IS NULL` **ลอจิกกลืน** `AND R.status = 'active'` เพราะ CHECK constraint บังคับ `status = 'active' OR deleted_at IS NOT NULL` ⇒ แถวใดที่ `deleted_at IS NULL` **จำเป็นต้อง** เป็น `active` ⇒ ไม่มีทรงข้อมูลใดในโลกที่ทำให้ clause เดียวนั้นเปลี่ยนคำตอบได้ = **equivalent mutant** (mutant ที่พฤติกรรมเหมือนเดิมทุกประการ) การฝืน "ทำให้จับได้" จึงเท่ากับทำลาย constraint ที่เป็นเสาหลักของดีไซน์ (ตัวนั้นกันสถานะ "ตันสองทาง" ที่เอกสาร `init_db.py:448-458` อธิบายไว้)
- **Correct Pattern/Solution:** เจอ NOT-CAUGHT ให้วินิจฉัยตามลำดับนี้ **ก่อน** แตะเทสต์:
  1. **หา invariant ที่อาจบังคับอยู่แล้ว** — `grep -n "CHECK" backend/core/init_db.py` + ดู `ALTER TABLE ... ADD CONSTRAINT` (constraint ที่เพิ่มทีหลังมักไม่โผล่ใน `CREATE TABLE`)
  2. **ถ้ามี** ⇒ พิสูจน์ความสมมูลด้วยเทสต์ที่ **pin invariant ตัวนั้น ไม่ใช่ pin clause** — เช่น `pytest.raises(asyncpg.CheckViolationError)` เมื่อพยายามเขียน `deleted_at = NULL` ทับ `status='voided'` (พร้อมทิศตรงข้ามที่ต้องผ่าน เพื่อกัน `CHECK (false)` ที่ห้ามหมด) เทสต์แบบนี้จะมีค่าก็ในวันที่มีคนถอด constraint ออก ซึ่งเป็นวันเดียวกับที่ clause นั้น **กลายเป็นตัวจริงและห้ามถอด**
  3. **ถ้าไม่มี** ⇒ เป็นช่องโหว่ของเทสต์จริง เขียนเทสต์เพิ่มตามปกติ
  - ⚠️ **ห้ามลบ CHECK/constraint เพื่อให้ mutation จับได้** — นั่นคือแก้ตัววัดด้วยการทำลายสิ่งที่มันวัด
- **Rule:** (1) `NOT-CAUGHT` เป็น **ข้อสังเกต** ไม่ใช่คำตัดสิน — ต้องวินิจฉัยก่อนเสมอ (2) ทุกครั้งที่สรุปว่า "สมมูล" ต้องมีเทสต์ที่ pin **เหตุผล** ไว้ ไม่งั้นวันหน้าจะไม่มีใครรู้ว่าทำไมถึงปล่อยผ่าน (3) รายงาน mutation ต้องแยกสามสถานะให้ชัด — `CAUGHT` / `NOT-CAUGHT (สมมูล · พร้อมหลักฐาน)` / `NOT-CAUGHT (ช่องโหว่จริง)` — สองอย่างหลังห้ามรายงานรวมกัน
- **Tests:** `test_voided_receipt_can_never_stay_un_soft_deleted` (`test_finance_receipts.py`)
- **Date Added:** 2026-09-14

### 🛡️ Ops tool ที่บอกว่า "dry-run ไม่เขียนอะไรเลย" ต้องพิสูจน์ด้วย **ฐานข้อมูล** ไม่ใช่ด้วย **คำที่มันพิมพ์ออกมา**
- **Context/Problem:** `backfill_journals.py` (dry-run = ค่าเริ่มต้น, ไม่ใส่ `--apply`) พิมพ์ปิดท้ายว่า "✅ ตรวจแล้วไม่มีการเขียนลงฐานข้อมูล" และ docstring หัวไฟล์บรรทัด 34 ก็สัญญาว่า dry-run "ทำใน transaction ที่ `rollback()` ทิ้ง ⇒ แม้แต่ ledger ที่ต้อง auto-provision ก็ถูกนับรวมในรายงาน" — แต่เมื่อทดสอบจริงบน staging โดยวางแถว legacy ที่อ้าง **หมวดที่ยังไม่มี ledger** แล้วรัน dry-run ปรากฏว่า **ledger ของห้องนั้นเพิ่มจาก 35 → 36 แถว** (ledger id 76, account_code `50071`, description `Auto-provisioned by dual-write`) **ค้างอยู่ในฐานข้อมูลจริง** — ตรวจซ้ำหลังเก็บกวาดแล้ว: `max(id)` กลับมา 75 และ ledger ของห้องนั้นกลับมา 35 ⇒ ยืนยันว่าแถวที่ 76 ถูกสร้างจริงแล้วถูกลบ
- **Root Cause:** `backfill_missing_journals` วางแผนผ่าน `_plan_backfill_journals` ซึ่งเรียก `_resolve_asset_ledger` / `_resolve_category_ledger` — สองตัวนี้ **INSERT ได้** เมื่อห้องนั้นยังไม่มี ledger ของบัญชี/หมวดนั้น แล้วโค้ดบรรทัด 502 เดิมคือ `await tx.commit()` **ลอย ๆ ไม่มีเงื่อนไข** ⇒ โหมด dry-run ก็ commit ledger ที่เพิ่ง provision ไปด้วย · ตัว `rollback()` มีอยู่จริงแต่ผูกกับ `finally: if not committed` ซึ่งเข้าเฉพาะ **เส้นทาง exception** เท่านั้น ⇒ สคริปต์ "โกหก" ผู้ใช้ในโหมดที่ผู้ใช้ตั้งใจใช้เพื่อ **หลีกเลี่ยงการเขียน** · อันตรายเป็นพิเศษเพราะคำว่า "dry-run" ทำให้คนกล้ารันกับ production
  - กับดักที่ซ่อนอยู่: ในสภาพข้อมูลที่ ledger ครบทุกตัว (ซึ่งคือสถานการณ์ปกติของระบบที่เดินมาระยะหนึ่ง) การ provision จะไม่เกิดขึ้นเลย ⇒ dry-run ดูสะอาด และ **บั๊กจะไม่ปรากฏจนกว่าจะเจอห้องที่ ledger ไม่ครบ** ซึ่งคือห้องที่ต้องการ backfill มากที่สุดพอดี
- **Correct Pattern/Solution:** แยกสองทางให้ชัด อย่าให้ commit เป็นค่าเริ่มต้นที่ต้องมีเงื่อนไขมาห้าม:
  ```python
  if apply:
      await tx.commit()
  else:
      await tx.rollback()      # dry-run ต้อง rollback จริง — ไม่งั้น ledger ที่ provision ค้าง
  committed = True
  return report
  ```
  และ **เวลาเชื่อ ops tool ให้ตรวจที่ฐานข้อมูล ไม่ใช่ที่ stdout**:
  1. ถ่าย snapshot ก่อน/หลังของตารางที่จะถูกแตะ + **ลายนิ้วมือเฉพาะของการกระทำนั้น** (เช่น `journal_entries WHERE metadata ? 'backfilled'`, `accounting_ledgers WHERE description = 'Auto-provisioned by dual-write'`) — ลายนิ้วมือทำให้แยกการเขียนของเรา ออกจาก live traffic ของแอปที่กำลังรันอยู่ได้ ซึ่ง `pg_stat_user_tables.n_tup_ins` ทำไม่ได้
  2. ถ้าต้องรันกับ production ให้ **บังคับ session เป็น read-only ที่ระดับ server** เป็นเกราะชั้นนอก — monkeypatch `asyncpg.create_pool` ให้ใส่ `server_settings={'default_transaction_read_only': 'on'}` ครอบสคริปต์จากข้างนอก (ไม่แก้ตัวสคริปต์) แล้วพิสูจน์ว่าเกราะทำงานจริงด้วยการยิงคำสั่งเขียนที่ **rollback ทิ้งเสมอ** ⇒ ได้ `ReadOnlySQLTransactionError`
     > ⚠️ **"ได้ exception" ไม่เท่ากับ "เกราะทำงาน"** — ต้อง assert **ชนิด** ของ exception และคำสั่งเขียนที่ใช้ยิงต้อง valid กับ schema จริง ไม่งั้นจะได้ error ของ parser/operator ที่หน้าตาคล้ายกันแล้วรายงานผลบวกลวง · รายละเอียดและตัวอย่างจริงอยู่ที่บทเรียน "🔬 ตอนพิสูจน์ว่าเกราะ read-only ทำงาน" ด้านล่าง
  3. ระวังผลข้างเคียงของเกราะ: ห้องที่ต้อง provision ledger จะ **error** แทนที่จะรายงานแผน ⇒ ต้องมีคำสั่ง SQL อ่านล้วนของตัวเองนับ candidate ควบคู่ไปด้วย เพื่อไม่ให้ตัวเลขที่รายงานมาจากสคริปต์ที่อาจล้มบางห้อง
- **Rule:** (1) โหมด "ไม่เขียน" ต้องพิสูจน์ที่ฐานข้อมูล — คำรายงานของสคริปต์ไม่ใช่หลักฐาน (2) `commit()` ในฟังก์ชันที่มีทั้ง dry-run และ apply ต้องอยู่ใน `if apply:` เสมอ ห้ามเป็นบรรทัดลอยก่อน `return` (3) เกราะ read-only ต้องพิสูจน์ว่าทำงาน **ก่อน** ใช้กับ production ไม่ใช่หลัง (4) รายงานตัวเลขจากสองแหล่ง — สคริปต์ + SQL อ่านล้วนของตัวเอง — ถ้าต่างกันให้เชื่อ SQL แล้วหาสาเหตุ
- **Tests:** `test_dry_run_does_not_commit_auto_provisioned_ledgers` (`test_finance_backfill.py`) — mutation test ยืนยันแล้ว: ใส่ `await tx.commit()` แบบไม่มีเงื่อนไขกลับ ⇒ เทสต์นี้ **fail** (`ก่อน 0 หลัง 2`) ขณะที่ `test_straddle_row_detected_but_dry_run_writes_nothing` ที่มีอยู่เดิม **ยัง pass** ⇒ พิสูจน์ว่าเทสต์เดิมเป็นเทสต์กลวง
- **Date Added:** 2026-09-14

### 🔬 ตอนพิสูจน์ว่าเกราะ read-only ทำงาน — "ได้ exception" ≠ "เกราะทำงาน" ต้อง assert **ชนิด** ของ exception และคำสั่งเขียนต้องเป็น SQL ที่ valid ก่อน
- **Context/Problem:** ต่อจากบทเรียนข้างบน — วิธีที่แนะนำไว้คือ "พิสูจน์ว่าเกราะทำงานจริงด้วยการยิงคำสั่งเขียนที่ `rollback` ทิ้งเสมอ ⇒ ต้องได้ `ReadOnlySQLTransactionError`" · เมื่อรัน probe นี้บน **production** (หลัง deploy รอบ 2026-09-14) ผลคือ
  ```
  ✅ INSERT: ถูกปฏิเสธด้วย ReadOnlySQLTransactionError
  ✅ UPDATE: ถูกปฏิเสธด้วย ReadOnlySQLTransactionError
  ⚠️ DELETE: ถูกปฏิเสธด้วย UndefinedFunctionError      ← ไม่ได้พิสูจน์อะไรเลย
  ✅ DDL   : ถูกปฏิเสธด้วย ReadOnlySQLTransactionError
  ```
  ถ้า probe ข้อนี้เขียนว่า `try: execute(...) except Exception: print("✅ เกราะทำงาน")` — ซึ่งเป็นท่าที่คนเขียนกันบ่อยที่สุด — **บรรทัด DELETE จะถูกรายงานว่า ✅ ทั้งที่ความจริงคือ SQL ของเราผิดเอง**
- **Root Cause:** คำสั่งที่ใช้คือ `DELETE FROM audit_logs WHERE id = -1` แต่ `audit_logs.id` เป็น **`uuid`** ⇒ ไม่มี operator `uuid = integer` · และลำดับการทำงานของ Postgres คือ **parse → analyze (resolve ชนิด/operator/ตาราง) → execution** โดยตัวบังคับ read-only ทำงานตอน **execution** ⇒ ถ้า statement ไม่ valid มันจะล้มที่ analyze **ก่อน** ที่เกราะจะมีโอกาสพูด จึงได้ error คนละตัวที่หน้าตา "เป็นการปฏิเสธ" เหมือนกัน
- **Correct Pattern/Solution:**
  1. **assert ที่ชนิด exception ไม่ใช่แค่ "มี exception"**:
     ```python
     except Exception as exc:
         blocked = type(exc).__name__
         flag = "✅" if "ReadOnly" in blocked else "⚠️"   # ⚠️ = ยังไม่พิสูจน์ ต้องไปดูสาเหตุ
     ```
     ใช้ `asyncpg.exceptions.ReadOnlySQLTransactionError` ตรง ๆ จะแน่นกว่าเทียบสตริงชื่อคลาส
  2. **คำสั่งเขียนใน probe ต้อง valid กับ schema จริง** — อย่าให้ parser เป็นคนปฏิเสธ · ท่าที่ทนทุกชนิดคอลัมน์คือ cast: `DELETE FROM audit_logs WHERE id::text = '-1'` (match ไม่มีแถวใด แต่ statement valid ⇒ เกราะเป็นผู้ปฏิเสธ)
  3. **แยกให้ชัดว่า probe กำลังถามคำถามอะไร** — "เกราะบล็อกการเขียนไหม" ต้องตอบด้วย `ReadOnlySQLTransactionError` เท่านั้น; error อื่น = **ยังไม่ได้คำตอบ** ไม่ใช่คำตอบว่า "ปลอดภัย"
- **Rule:** (1) การพิสูจน์เชิงลบ (negative control) ที่ SQL ไม่ valid **ไม่ใช่หลักฐาน** แม้จะได้ exception ก็ตาม (2) probe ที่รายงานผล ต้องแยก "ถูกปฏิเสธเพราะเกราะ" ออกจาก "ล้มเพราะคำสั่งผิด" ให้ได้ ไม่งั้นมันจะโกหกเราแบบเงียบ ๆ ซึ่งเป็นความผิดชนิดเดียวกับบั๊ก dry-run ที่บทเรียนข้างบนจับ (3) เกราะเดียวกันบังคับใช้กับทุกชนิด statement เท่ากัน (เป็น server setting ระดับ transaction ไม่ใช่ราย statement) ⇒ เมื่อพิสูจน์ INSERT/UPDATE/DDL ได้แล้ว ข้อสรุปครอบคลุมถึง DELETE ด้วย **แต่ยังต้องเขียนให้ถูกว่า "อนุมาน" ไม่ใช่ "วัด"** (4) ถ้าการรัน probe ถูก permission layer ปฏิเสธ **อย่าหาทางอ้อม** — รายงานตรง ๆ ว่าไม่ได้วัด แล้วชี้ว่าหลักฐานอื่น (ลายนิ้วมือ + `n_tup_*`) ครอบข้อเรียกร้องนั้นอยู่แล้วหรือไม่
- **Tests:** ไม่มีเทสต์อัตโนมัติ (เป็นขั้นตอน ops) — บันทึกเป็นวิธีปฏิบัติ พร้อมหลักฐานที่วัดได้จริงบน production 2026-09-14
- **Date Added:** 2026-09-14

### 🧪 เทสต์ที่ fixture เตรียมทางให้ครบ = เทสต์ที่ไม่เคยเดินบนเส้นทางที่มันอ้างว่าคุม
- **Context/Problem:** `test_straddle_row_detected_but_dry_run_writes_nothing` มีคอมเมนต์บรรทัดสุดท้ายว่า "🛡️ dry-run ต้อง rollback: ไม่มี journal, ไม่มี line, และ **ledger ที่ auto-provision ก็ต้องไม่ค้าง**" — แต่ตัว assert ตรวจแค่ `journal_entries` กับ `journal_lines` **ไม่มีบรรทัดใดแตะ `accounting_ledgers` เลย** ⇒ เทสต์ผ่านมาตลอดทั้งที่ ledger ค้างจริง
- **Root Cause:** สองชั้นซ้อนกัน (ก) helper ของไฟล์เทสต์คือ `_insert_finance_account` และ `_insert_category` ซึ่ง **สร้าง ledger คู่ให้ทันทีทั้งสองตัว** ⇒ เมื่อ `_resolve_*_ledger` ถูกเรียก มันหาเจอทันทีและไม่ต้อง INSERT ⇒ **เส้นทาง provision ไม่เคยถูกเดินในเทสต์เลย** (ข) คอมเมนต์ที่เขียนความตั้งใจไว้ แต่ไม่มี assert รองรับ — ทำให้คนอ่าน (และคนเขียนเองในภายหลัง) เข้าใจผิดว่าครอบแล้ว · คอมเมนต์ที่อ้างความคุ้มครองซึ่งไม่มีอยู่ **แย่กว่าไม่มีคอมเมนต์** เพราะมันหยุดการตั้งคำถาม
- **Correct Pattern/Solution:** ถ้าเทสต์อ้างว่าคุมเส้นทางใด ต้อง **บังคับให้เส้นทางนั้นถูกเดิน**:
  - เขียนเทสต์แยกที่ **จงใจไม่ใช้ helper มาตรฐาน** แล้วสร้างแถวเปล่า ๆ เอง (ไม่มี ledger) พร้อมคอมเมนต์กำกับว่า "ห้ามเปลี่ยนไปใช้ helper" เพราะ helper นั้นจะกลบเส้นทางที่ต้องการทดสอบ
  - assert ให้ตรงกับสิ่งที่คอมเมนต์อ้าง — ถ้าคอมเมนต์พูดถึง ledger ต้องมี `assert await _count_ledgers(...) == before`
  - เกณฑ์ตัดสินว่าเทสต์ "เดินบนเส้นทางนั้นจริง": ใส่บั๊กกลับแล้วมันต้อง fail · ถ้ายัง pass = ยังไม่เคยแตะเส้นทางนั้น
- **Rule:** (1) ทุกประโยคใน docstring/คอมเมนต์ของเทสต์ที่ขึ้นต้นว่า "ต้องไม่..." ต้องมี assert รองรับ ไม่งั้นลบประโยคนั้นออก (2) helper ที่ "เตรียมพร้อมให้ครบ" เหมาะกับเทสต์ที่ต้องการ **ตัด** ปัจจัยรบกวน แต่เป็นพิษกับเทสต์ที่ต้องการ **ทดสอบ** กลไกนั้นเอง — ต้องแยกให้ชัดว่ากำลังทำอันไหน (3) เมื่อเจอเทสต์ที่ pass ทั้งกับโค้ดถูกและโค้ดผิด ให้สงสัย fixture ก่อนสงสัย assert
- **Tests:** คู่ของ `test_straddle_row_detected_but_dry_run_writes_nothing` (กลวง) กับ `test_dry_run_does_not_commit_auto_provisioned_ledgers` (มีฟัน) ใน `backend/tests/test_finance_backfill.py`
- **Date Added:** 2026-09-14

### 🔁 "แก้เสร็จแล้ว" ≠ "แก้ครบ" — จุดที่รายงานมายกมา 1 จุด มักมีพี่น้องอีก N จุดที่ไม่มีใครพูดถึง
- **Context/Problem:** รอบนี้มี **สามงานที่ปิดไปแล้วแต่ยังไม่ครบ** และทั้งสามมีรูปเดียวกัน: รายงานชี้จุดเดียว แต่กลไกเดียวกันปรากฏซ้ำในที่อื่น (ก) งาน "ปิดช่อง leaks URL ของ Gotenberg" แก้ไป **2 จุดจาก 5 จุด** — อีก 3 จุด (`_font_data_uri`, `_get_template` 2 สาขา, `html_to_pdf` กรณีเนื้อหาว่าง) ยังคงส่ง path ไฟล์สัมบูรณ์บนเซิร์ฟเวอร์หรือชื่อ service ภายในถึงสมาชิกห้องทุกคน (ข) งาน "เลื่อน `revokeObjectURL`" แก้ที่ตัวช่วยกลาง แต่ยังเหลือ **2 ที่ที่เขียน anchor เอง** (ExportStudent, ActivityDetail) ซึ่งตัวหนึ่งไม่เคย `appendChild` ด้วยซ้ำ (ค) งาน "จัดลำดับการล็อก" แก้เส้นทางออกเอกสาร แต่ `batch_confirm_payments` เป็น **ตัวล็อกหลายแถวตัวที่สอง** ที่ไม่เคยเอา advisory lock เลย
- **Root Cause:** รายงาน (จากรีวิว/adversarial verify) คือ **ตัวอย่าง ไม่ใช่สำมะโน** — มันชี้จุดที่คนเขียนรายงานบังเอิญไปเห็น · พอแก้จุดนั้นแล้วเทสต์ผ่าน ก็เกิดความรู้สึกว่า "งานนี้จบ" ทั้งที่กลไกเดียวกันยังทำงานอยู่ที่อื่น · และการสกัดตัวช่วยกลาง (helper) **ไม่ได้ย้ายผู้เรียกเดิมมาที่ตัวช่วยให้เอง** ⇒ ยิ่งอันตรายเพราะดูเหมือนงานเสร็จสมบูรณ์กว่าเดิม
- **Correct Pattern/Solution:** หลังแก้จุดที่รายงาน ให้ **grep หา "กลไก" ไม่ใช่ "อาการ"** แล้ว enumerate ให้ครบก่อนประกาศจบ:
  ```bash
  grep -rn "createObjectURL\|revokeObjectURL" frontend/src/     # ต้องเหลือที่เดียว: utils/download.ts
  grep -n "PdfRenderError(" backend/services/finance/pdf.py      # ต้องมี guard ทุกจุดที่ raise
  grep -n "FOR UPDATE" backend/services/finance/*.py             # ทุกฟังก์ชันที่ล็อกหลายแถว
  ```
  แล้ว **เทสต์ต้องมีสาขาเท่าจำนวนจุด** ไม่ใช่สาขาเดียว — เทสต์ leaks ตัวนี้จึงมี 4 สาขา (ก/ข/ค/ง) และ **mutation แยกทีละสาขา** ได้ผลล้มที่บรรทัด assertion ต่างกัน (1219 / 1230 / 1243) ซึ่งเป็นหลักฐานว่าทุกสาขามีฟันจริง ไม่ใช่มีสาขาเดียวที่ทำงาน
- **Rule:** (1) รายงานคือตัวอย่าง — งานคือ enumerate ทั้งคลาส (2) การสกัด helper ยังไม่เสร็จจนกว่า grep จะพิสูจน์ว่าเหลือผู้เรียกจุดเดียว (3) จำนวนสาขาของเทสต์ควรเท่ากับจำนวนจุดที่แก้ — ถ้าน้อยกว่า แปลว่ายังมีจุดที่ไม่มีเทสต์คุ้ม (4) งานที่ "เสร็จแล้ว" ต้องถูก re-audit ด้วยคำถาม "กลไกเดียวกันนี้อยู่ที่อื่นอีกไหม" ไม่ใช่ "เทสต์ผ่านไหม"
- **Tests:** `test_finance_receipts.py` §12 `test_pdf_failure_message_carries_no_internal_url` (4 สาขา, mutation ผ่านทั้ง 3 สาขาที่เพิ่มใหม่) · `grep -rn "createObjectURL" frontend/src/` = 1 ไฟล์
- **Date Added:** 2026-09-13

### 💰 `DECIMAL` เปล่า ๆ = **สเกลไม่จำกัด** ⇒ ยอดต่ำกว่าสตางค์ผ่าน guard มาได้ แล้วไปชน CHECK constraint = 500
- **Context/Problem:** `student_payments.paid_amount` ประกาศเป็น `DECIMAL` **ไม่มี `(15,2)`** (`init_db.py:283`) ⇒ เก็บ `0.004` ได้จริง · ด่านเดิม `if paid_amount <= 0` เช็ค **ค่าดิบ** ⇒ 0.004 ผ่าน · แต่ `round(0.004, 2) = 0.00` ไปชน `chk_receipt_amount_positive CHECK (amount > 0)` ⇒ asyncpg โยน `CheckViolationError` ซึ่ง **ไม่มีชั้นไหนใน router แปลง** ⇒ ผู้ใช้เห็น **500** ("ระบบพัง") ทั้งที่ปัญหาคือยอดที่กรอก และแก้เองได้ · ทิศกลับกันก็เพี้ยนเงียบ ๆ: จ่าย `100.004` → เอกสารพิมพ์ `100.00` แต่บัญชีถือ `100.004` ⇒ **ทศนิยมผีที่ไม่มีวันกระทบยอด**
- **Root Cause:** validation เช็ค "ค่าที่รับมา" แต่ constraint ตัดสิน "ค่าที่จะถูกเขียน" — สองค่านี้ต่างกันทันทีที่มีการปัด · และ `DECIMAL` ไม่มี argument ใน Postgres **ไม่ใช่** `DECIMAL(15,2)` — มันคือ `numeric` อิสระที่เก็บ 0.004 ได้เต็มที่ (สันนิษฐานว่า "เงินต้องเป็น 2 ตำแหน่ง" แล้วไม่ตรวจ schema จริง)
- **Correct Pattern/Solution:** ปัด **ก่อน** เช็ค แล้ว **ใช้ตัวแปรที่เช็คแล้วเขียนจริง** (ถ้าเช็คค่าหนึ่งแต่เขียนอีกค่าหนึ่ง = สองความจริงในระบบ):
  ```python
  document_amount = round(event["amount"], 2)
  if document_amount <= 0:
      raise ValueError("ยอดรับเงินน้อยกว่า 0.01 บาท จึงออกเอกสารไม่ได้ ...")
  ...
  INSERT INTO finance_receipts (..., amount, paid_total_after, ...)
  VALUES (..., document_amount, round(event["paid_total_after"], 2), ...)
  ```
- **Rule:** (1) `DECIMAL` เปล่า ≠ `DECIMAL(p,s)` — **อ่าน precision จริงใน `init_db.py` ก่อนสรุปว่าค่าไหนเก็บได้** (2) validate ที่ "ค่าที่ constraint จะเห็น" ไม่ใช่ค่าดิบ (3) ตัวแปรที่ validate แล้วต้องเป็นตัวเดียวกับที่เขียนลง DB (4) `CheckViolationError`/`UniqueViolationError`/`DeadlockDetectedError` ไม่อยู่ใน `except` ของ router ⇒ กลายเป็น 500 ทุกตัว ต้องมี guard ฝั่งแอปเสมอ (5) ยอดที่ปัดทิ้งต้องไม่ถูกกลืนเงียบ ๆ — ถ้าปัดแล้วเปลี่ยนยอด ต้องบอกผู้ใช้ ไม่ใช่พิมพ์เอกสารไม่ตรงกับบัญชี
- **Tests:** `test_finance_receipts.py` §9 — `test_sub_satang_amount_is_400_not_500` แบบ `@pytest.mark.parametrize` 2 สาขา: ใบเสร็จ (ผ่าน fallback `_resolve_event` ที่คืน `float(paid_amount)` ตรง ๆ) และใบแจ้งหนี้ (ผ่าน `outstanding = 1000.00 − 999.999 = 0.001`) — ยืนยัน **400** + ข้อความไทย + **ไม่มีแถวเอกสารและไม่มีการจองเลข** (ไม่มีเลขถูกเผา)
- **Date Added:** 2026-09-13

### 🔒 advisory lock ที่ครอบแค่ "เส้นทางที่กำลังดูอยู่" ไม่ได้ปิดคลาส deadlock — และ `ORDER BY` + locking clause เชื่อลำดับไม่ได้
- **Context/Problem:** ต่อยอดจากหัวข้อ "ล็อกสองทรัพยากรคนละระดับ" ข้างบน — รอบนั้นเพิ่ม `pg_advisory_xact_lock` ในเส้นทาง **ออกเอกสาร** เท่านั้น ⇒ ยังเหลือ **ตัวล็อกหลายแถวตัวที่สอง** คือ `batch_confirm_payments` (รับเงินรวบยอด) ซึ่งล็อก `student_payments` ทีละใบ **ตามลำดับที่ผู้ใช้ส่งมา** กลางลูป และไม่เคยเอา advisory lock ⇒ สองคำขอของห้องเดียวกันที่ส่งบิลชุดเดียวกันสลับลำดับกัน (A: P1→P2, B: P2→P1) ยัง deadlock ได้ และถ้าฝั่งที่แพ้เป็น batch **ทั้งชุด rollback** · แถม `_confirm_single_payment` ต่อใบยังไปแตะ `finance_accounts` ⇒ ลำดับกลายเป็น SP1→ACC→SP2→ACC ซึ่งสลับกับคำขออื่นได้อีกชั้น
- **Root Cause:** มอง deadlock เป็น "บั๊กของฟังก์ชันที่รายงาน" ไม่ใช่ "คุณสมบัติของ **ทุก** ฟังก์ชันที่ล็อกมากกว่าหนึ่งแถว" ⇒ ปิดช่องที่เห็น แต่ไม่ได้ enumerate ผู้ล็อกหลายแถวทั้งหมด · อีกชั้น: ทางแก้ที่ดูสะอาดคือ `SELECT ... WHERE id = ANY($1) ORDER BY id FOR UPDATE` ซึ่งเอกสาร Postgres ระบุว่า **การเรียงเกิดก่อนการล็อก** แต่ก็เตือนว่าผลลัพธ์ที่คืนอาจดูสลับที่ได้ ⇒ พฤติกรรมจริง **ขึ้นกับ plan** จึงไม่ควรใช้เป็นหลักประกันลำดับ
- **Correct Pattern/Solution:** รวมเป็นตัวช่วยเดียวใน `base.py` ที่ **เรียงด้วย Python แล้วล็อกทีละแถว** และเรียก **ก่อนเข้าลูป** ทั้งสองเส้นทาง:
  ```python
  ids = sorted({int(p) for p in payment_ids if p is not None})   # เรียง + dedupe
  for pid in ids:
      await conn.fetchval("SELECT id FROM student_payments WHERE id = $1 FOR UPDATE", pid)
  ```
  ล็อกซ้ำรายใบในลูป (`FOR UPDATE OF SP` ใน `_load_payment`) เป็นการล็อกซ้ำใน transaction เดียวกัน ⇒ **ไม่บล็อก** ⇒ ไม่เหลือจุด "รอ" กลางลูปที่ทำให้ลำดับขึ้นกับ request อีก · ราคาที่จ่ายคือ round-trip เพิ่มใบละ 1 ครั้ง ซึ่งน้อยมากเทียบกับงานต่อใบในลูป (≥5 query) · และ **ต้องเขียนส่วนที่ยังไม่ปิดไว้ใน docstring ตรง ๆ**: `revert_transaction` ล็อก FT→SP ขณะที่การออกใบเสร็จล็อก SP→แล้วได้ FK `KEY SHARE` บน FT ⇒ **การกลับทิศนี้ยังไม่ถูกแก้** และการปิดทั้งคลาสต้องมี "advisory lock ต่อห้องเป็นอย่างแรกบนทุกเส้นทางที่แตะเงิน" ซึ่งเป็น **การตัดสินใจเรื่อง lock protocol** ไม่ใช่การแก้โค้ด unilateral
- **Rule:** (1) deadlock เป็นคุณสมบัติของ **ทุก** ฟังก์ชันที่ล็อก >1 แถว — `grep -n "FOR UPDATE"` แล้ว enumerate ทุกตัว ไม่ใช่แก้ตัวที่รายงาน (2) อย่าพึ่ง `ORDER BY` คู่กับ locking clause — เอกสารเตือนว่าขึ้นกับ planner ⇒ ใช้ `sorted()` ในโค้ดที่อ่านแล้วพิสูจน์ได้ (3) เมื่อแก้ได้แค่บางส่วน **ต้องเขียนส่วนที่เหลือไว้ใน docstring** อย่าให้คนอ่านเข้าใจว่าหมดคลาส (4) เทสต์ที่พิสูจน์ "เรียงจริง" ต้องใช้ **สอง connection จริง** และยิงด้วยลำดับ **ตรงข้ามกัน** — ถ้าใช้ connection เดียวจะไม่มีการแย่งล็อกเลยและเทสต์จะผ่านตลอดกาลโดยไม่ได้พิสูจน์อะไร
- **Tests:** `test_finance_receipts.py` §10 — `test_lock_helper_locks_in_id_order_regardless_of_caller_order` (บันทึก **ลำดับ id ที่ถูกล็อก** ผ่าน connection ปลอม ⇒ ส่ง `[7,3,9,3,None]` และ `[9,7,3]` ต้องได้ `[3,7,9]` ทั้งคู่ · **ล้มทันทีถ้าถอด `sorted()` ออก — ยืนยันด้วย mutation แล้ว**) · `test_lock_helper_actually_takes_row_locks` (กันถอยกลับเป็น no-op: `FOR UPDATE NOWAIT` จากอีก connection ต้องโยน `LockNotAvailableError`) · `test_batch_confirm_payments_uses_the_same_canonical_lock_order` (ด่านเชิงโครงสร้าง — จงใจอ่านซอร์ส เพราะ "ล็อกก่อนอ่าน" สังเกตจาก HTTP ไม่ได้: `TestClient` เป็น sync และเราแทรก `lock_timeout` เข้า connection ของแอปไม่ได้ · **ล้มเมื่อลบคำสั่งล็อก — ยืนยันด้วย mutation แล้ว**)

  ⚠️ **กับดักที่เจอจริงในรอบนี้ — เทสต์ที่ยิงสอง connection "ดูน่าเชื่อ" แต่ไม่มีฟัน**: เวอร์ชันแรกใช้สอง connection ยิงพร้อมกันด้วยลำดับตรงข้าม แล้วถือว่าถ้าไม่มี `DeadlockDetectedError` แปลว่าเรียงถูก · **mutation เปิดโปงว่ามันผ่านทั้งที่ถอด `sorted()` ออก** เพราะฝั่งแรกยึดล็อกครบทั้งสองใบ *ก่อน* ฝั่งที่สองเริ่ม ⇒ ฝั่งที่สองแค่ "รอ" แล้วไปต่อ ไม่มีทางเกิด deadlock ไม่ว่าโค้ดจะเรียงหรือไม่ · อีกจุด: ด่านที่เช็ค `"sorted(" in inspect.getsource(...)` **ผ่านเพราะไปเจอคำว่า `sorted()` ใน docstring** ไม่ใช่ในโค้ด ⇒ เทสต์เชิงซอร์สต้องจับ **บรรทัดที่เรียกจริง** (regex ผูกกับต้นบรรทัด) ไม่ใช่ค้นสตริงทั้งบล็อก
- **Date Added:** 2026-09-13

### 🏁 หน้าเดียวอาจต้องมี **หลาย guard** และ guard ต้องครอบ `catch`/`finally` ด้วย ไม่ใช่แค่ทางสำเร็จ
- **Context/Problem:** ต่อยอดจากหัวข้อ "ตัวนับรุ่น" ข้างบน — รอบนั้นใส่ guard ให้ตัวโหลดหลักของแต่ละหน้า แต่ (ก) `DebtorList` มี **สองการโหลดอิสระ** (รายการลูกหนี้ + หนี้รายคนใน modal) ⇒ ต้องมี **2 guard** (ข) `handleClearDebt` เป็น action ที่ **await แล้วปิด modal** ⇒ ถ้าผู้ใช้ปิด/เปิด modal ใหม่ระหว่างรอ คำตอบเก่าจะเขียน `studentDebts`/`selectedPaymentIds` ทับของคนละคน แล้ว **ปิด modal ที่เพิ่งเปิด** — ซึ่งอ่านไม่ได้ว่าเกิดจากคำขอไหน
- **Root Cause:** มอง guard เป็นเรื่องของ "การโหลดข้อมูลเข้าหน้า" ทั้งที่มันคือเรื่องของ **"คำตอบนี้ยังเกี่ยวกับสิ่งที่ผู้ใช้กำลังดูอยู่ไหม"** ⇒ ทุก side effect ที่ตามหลัง `await` ต้องถูกถามคำถามเดียวกัน รวมถึงการปิด modal และการขึ้นข้อความ error · และ `catch`/`finally` ถูกละเลยบ่อยเพราะคิดว่า "แค่ error/แค่ปิดสปินเนอร์" — ที่จริง `catch` ที่ไม่ guard จะ **ขึ้นกล่อง error ของการกระทำที่ผู้ใช้เลิกสนใจไปแล้ว** และ `finally` ที่ไม่ guard จะ **ปิดสปินเนอร์ของคำขอใหม่**
- **Correct Pattern/Solution:** หนึ่งการโหลด = หนึ่ง guard (ห้ามใช้ร่วม — `begin()` ของตัวหนึ่งจะฆ่าอีกตัวทันที) และเช็คให้ครบ **ทั้งสามจุด** รวมถึงก่อน side effect ที่ไม่ใช่การเขียนข้อมูล:
  ```ts
  const token = debtGuard.begin();
  try { const res = await Svc.getStudentDebts(...);
        if (!debtGuard.isCurrent(token)) return;   // ก่อนเขียน studentDebts/selectedPaymentIds
        studentDebts.value = res; }
  catch (e) { if (!debtGuard.isCurrent(token)) return;   // ก่อน Swal.fire + ปิด modal
              Swal.fire({ icon: 'error', ... }); }
  finally { if (debtGuard.isCurrent(token)) isLoadingDebts.value = false; }
  ```
- **Rule:** (1) หนึ่งการโหลด = หนึ่ง guard เสมอ (2) ทุก side effect ที่ตามหลัง `await` ต้องถูก guard — **รวมการปิด modal และการขึ้น error** ไม่ใช่แค่การเขียนข้อมูล (3) `finally` ที่ไม่ guard จะปิดสปินเนอร์ของคำขอที่ใหม่กว่า (4) view ไม่มี unit test ในโปรเจกต์นี้ ⇒ ช่องนี้กันด้วยการรีวิว + คอมเมนต์ (เขียนไว้ตรง ๆ ว่าเป็นช่องที่ยังไม่มีเทสต์)
- **Tests:** `frontend/src/utils/__tests__/latest.spec.ts` ครอบตัวช่วย (รวมเคส "สอง guard อิสระ") แต่ **ตัว view เองไม่มีเทสต์** — เป็นช่องที่รู้ตัวและยอมรับ
- **Date Added:** 2026-09-13

### ⏱️ (แก้คำอธิบายเดิม) `setTimeout(..., 0)` **ไม่ได้** การันตีว่าเบราว์เซอร์อ่าน URL ไปแล้ว — และ 0 ms สั้นเกินไปสำหรับไฟล์ใหญ่
- **Context/Problem:** หัวข้อ "`URL.revokeObjectURL` ต้องเลื่อนออกไปหนึ่งคาบ" ข้างบนตั้งค่าเป็น `0` ms พร้อมคอมเมนต์ที่อ้างว่า "เบราว์เซอร์ได้เริ่มโหลดก่อนเสมอ" — **ข้ออ้างนั้นพิสูจน์ไม่ได้** · `setTimeout(..., 0)` รับประกันแค่ **ลำดับของ task** (ว่ามันไปคิวถัดไป) ไม่ได้รับประกันว่าเบราว์เซอร์ **dereference URL แล้ว** ⇒ คอมเมนต์ที่อ้างเกินหลักฐานจะถูกอ่านเป็น "ปัญหานี้ปิดแล้ว" แล้วไม่มีใครกลับมาดูอีก · และการอ้าง FileSaver.js ที่ใช้ 40 วินาทีก็เป็นการอ้างที่ผิดบริบท (40 วิของเขาคือกรณี **blob URL ถูกอ่านจากหน่วยความจำในเครื่อง** ซึ่งคนละกลไกกับ "รอให้เบราว์เซอร์เริ่มโหลด")
- **Root Cause:** เขียนคอมเมนต์เพื่อ **ปิดประเด็น** แทนที่จะเขียนเพื่อ **บอกขอบเขตของสิ่งที่รู้** ⇒ ค่าคงที่ถูกเลือกจากความสวยงาม (0 ดูตั้งใจดี) ไม่ใช่จากการวัด
- **Correct Pattern/Solution:** เพิ่มเป็น `1000` ms และ **เขียนคอมเมนต์ใหม่ให้ตรงกับสิ่งที่รู้จริง** — ระบุว่า `setTimeout` การันตีแค่ลำดับ task, ระบุว่าการที่เบราว์เซอร์อ่าน URL แล้วหรือยัง **พิสูจน์ตรงนี้ไม่ได้**, และระบุว่า FileSaver.js 40 วิ เป็นคนละกรณี:
  ```ts
  link.click(); link.remove();
  // 1000 ms: setTimeout(0) การันตีแค่ลำดับ task ไม่ได้แปลว่าเบราว์เซอร์ dereference URL แล้ว
  // (พิสูจน์ ณ จุดนี้ไม่ได้) — เลือก 1 วิให้ไฟล์ใหญ่มีเวลาพอ; การปิดแท็บทำให้ข้าม revoke
  // ซึ่งไม่ใช่ leak เพราะ Blob ตายพร้อม document
  window.setTimeout(() => window.URL.revokeObjectURL(url), 1000);
  ```
- **Rule:** (1) อย่าเขียนคอมเมนต์ที่อ้างการันตีซึ่งพิสูจน์ไม่ได้ — เขียนว่า **อะไรรู้ / อะไรไม่รู้** แล้วให้คนอ่านตัดสิน (2) เมื่อยกเหตุผลจากไลบรารีอื่นมา ต้องบอกว่าเป็น **คนละกรณี** ถ้าเป็น (3) ค่าคงที่ที่เลือกจากความรู้สึก ควรมีคอมเมนต์บอกว่า "ทำไมค่านี้" ไม่ใช่ปล่อยให้อ่านเป็นค่าศักดิ์สิทธิ์
- **Tests:** ไม่มี unit test (jsdom ไม่จำลองพฤติกรรม download) — ป้องกันด้วยคอมเมนต์ที่ `frontend/src/utils/download.ts`
- **Date Added:** 2026-09-13

### 🗂️ DDL — `IF NOT EXISTS` **ไม่ได้** แปลว่า "ทำให้ตรงกับที่เขียนไว้" — มันแปลว่า "ถ้ามีแล้วก็ผ่านไป"
- **Context/Problem:** รอบแก้ #60 ต้องเพิ่มคอลัมน์ `status`/`voided_at`/`voided_by`/`void_reason`/`event_at` ให้ `finance_receipts` และต้องเปลี่ยนความหมายของใบที่ถูกยกเลิก · ทุกตารางใน `init_db.py` เขียนด้วย `CREATE TABLE IF NOT EXISTS` และทุก index ด้วย `CREATE UNIQUE INDEX IF NOT EXISTS` ⇒ **บน DB ที่ deploy F3 ไปแล้วทั้งคู่เป็น no-op เงียบ ๆ** ⇒ คอลัมน์ใหม่ไม่ถูกเพิ่ม (`SELECT R.status` → 500 ทุกครั้ง) และ index ที่ predicate เปลี่ยนก็ยังเป็น predicate เก่า
- **Root Cause:** อ่าน `IF NOT EXISTS` เป็น "idempotent migration" ทั้งที่มันเช็คแค่ **การมีอยู่ของชื่อ** ไม่ได้เช็ค **โครงสร้างข้างใน** · กับดักนี้เงียบสนิท: `init_db` จบด้วยข้อความ "✅ Tables & Smart Constraints Initialized Successfully" เหมือนเดิมทุกครั้ง ⇒ log บอกว่าสำเร็จทั้งที่ schema ไม่ขยับ
- **Correct Pattern/Solution:**
  - คอลัมน์ที่เพิ่มทีหลัง → `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` ในบล็อก "Extra Alterations" (คู่กับ `CREATE TABLE` ที่แก้ให้ตรงกัน สำหรับ DB ที่สร้างใหม่)
  - **constraint** ที่เพิ่ม/แก้ทีหลัง → `DROP CONSTRAINT IF EXISTS` + `ADD CONSTRAINT` (idiom เดียวกับ `users_email_key`)
  - **predicate ของ partial unique index แก้บน DB ที่มีอยู่ไม่ได้เลย** — `CREATE UNIQUE INDEX IF NOT EXISTS` ที่ predicate ต่างจากเดิมจะ **ไม่ error และไม่แก้** ⇒ ถ้าต้องการความหมายใหม่ ต้อง **ออกแบบให้ predicate เดิมใช้ต่อได้** แทนการแก้ index
    - 🔬 **ยืนยันด้วยการทดลองจริง (13 ก.ย. 2026)**: สร้าง index ด้วย predicate หนึ่ง แล้วรัน `CREATE UNIQUE INDEX IF NOT EXISTS` ชื่อเดิม predicate ใหม่ ⇒ ไม่ error, index ยังเป็น predicate เดิม ⇒ **ทางรอดเดียวคือไม่ต้องแก้**: เลือกตั้ง `deleted_at` คู่กับ `status='voided'` เพื่อให้ predicate เดิม (`WHERE deleted_at IS NULL ...`) กรองใบที่ยกเลิกออกให้เองโดยไม่ต้องแตะ index
- **Rule:** (1) แก้ schema ของตารางที่ ship แล้ว = ต้องมี `ALTER` เสมอ ไม่ใช่แก้ `CREATE TABLE` (2) อย่าเปลี่ยน predicate ของ index ที่มีอยู่ — ถ้าจำเป็นจริงต้อง `DROP INDEX` แล้วสร้างใหม่ ซึ่งต้องแยกเป็นงาน migration (3) ข้อความ "success" ของ `init_db` **ไม่ได้** ยืนยันว่า schema ตรงกับโค้ด — ต้องมีเทสต์ที่เรียก endpoint จริง (suite สร้าง DB ใหม่ทุกครั้งจึงไม่จับกับดักนี้เลย)
- **Tests:** `test_finance_receipts.py` ยิงผ่าน HTTP ทั้งไฟล์ ⇒ ถ้าลืม `ALTER` เทสต์จะไม่จับ (DB ทดสอบสร้างใหม่จาก `CREATE TABLE`) — ช่องนี้กันด้วย review + คอมเมนต์ที่ `core/init_db.py`
- **Date Added:** 2026-09-14

### 💥 `except asyncpg.UniqueViolationError` ใน explicit transaction = **ต้องมี SAVEPOINT** ไม่งั้นคำสั่งถัดไปพังเป็น 500
- **Context/Problem:** การออกใบเสร็จมี "ด่าน idempotency ชั้นที่ 2" สำหรับกรณีแพ้การแข่งขัน — จับ `UniqueViolationError` จาก `INSERT` แล้ว **อ่านใบที่ชนะกลับมาคืน** เพื่อให้การพิมพ์ซ้ำพร้อมกันได้ใบเดิมแทน error · เทสต์ที่จำลองการแข่งจริงเปิดโปงว่าเส้นทางนี้ **พังทุกครั้ง**: `_find_existing` ในบล็อก `except` โยน `InFailedSQLTransactionError` (25P02) ซึ่ง router ไม่รู้จัก ⇒ **500** แทนที่จะได้ใบเดิมคืน ⇒ ตัวจัดการการแข่งกลายเป็นโค้ดที่ทำให้แย่ลงกว่าไม่มีมัน
- **Root Cause:** ใน Postgres เมื่อ statement ใดล้มเหลว **transaction ทั้งก้อนถูกทำเครื่องหมาย aborted** และจะปฏิเสธทุกคำสั่งถัดไปจนกว่าจะ `ROLLBACK` — การจับ exception ฝั่ง client ไม่ได้ล้างสถานะนั้นให้ (ข้อยกเว้นเดียวคือ error ที่เกิดใน subtransaction ที่มี SAVEPOINT) ⇒ โค้ดที่ "จับ error แล้วลองอย่างอื่นต่อ" จะทำงานได้เฉพาะเมื่อห่อ statement ที่อาจล้มด้วย savepoint เท่านั้น
- **Correct Pattern/Solution:** ห่อ **เฉพาะ statement ที่อาจชน** ด้วย `async with conn.transaction():` ซึ่งเมื่ออยู่ใน transaction ที่มีอยู่แล้ว = `SAVEPOINT` ของ asyncpg:
  ```python
  try:
      async with conn.transaction():        # ← SAVEPOINT: ย้อนแค่ INSERT ไม่ใช่ทั้งก้อน
          row = await conn.fetchrow("INSERT INTO finance_receipts ... RETURNING ...")
  except asyncpg.UniqueViolationError:
      raced = await conn._find_existing(...)   # ← ใช้ conn ได้แล้ว (transaction ยัง healthy)
      if raced: return {"receipt": raced, "reused": True}
      raise ValueError(...)
  ```
- **Rule:** (1) `except <DB error>` แล้ว **แตะ `conn` ต่อ** ⇒ ต้องมี savepoint เสมอ (2) `except` ที่แค่ `raise ValueError` ไม่ต้องมี savepoint เพราะ exception หลุดออกไปทำให้ transaction rollback เอง — ตรวจทั้งสามจุดในโปรเจกต์แล้ว มีเพียงจุดนี้ที่แตะ `conn` ต่อ (3) ทางเลือกที่ไม่ต้องมี savepoint เลยคือ **อ่านจาก connection ใหม่** — แต่ในกรณีนี้จะไม่เห็นแถวที่คำขออื่นยังไม่ commit ⇒ ไม่ใช้ (4) logging ในบล็อก `except` ของ service ต้องใช้ `log_conn` จาก pool ใหม่ **ไม่ใช่ `conn` เดิม** (pattern นี้ถูกต้องอยู่แล้วทุกที่ในโมดูลการเงิน)
- **Tests:** `test_the_loser_of_the_race_gets_the_winning_receipt_not_a_500` (+ คู่กัน `test_the_room_lock_funnels_the_same_race_into_layer_one`) — **ยืนยันด้วย mutation แล้ว**: เปลี่ยน `async with conn.transaction():` เป็น `if True:` ⇒ ล้มด้วย `InFailedSQLTransactionError` (25P02) ที่ `_find_existing` ในบล็อก `except` และเทสต์คู่กันยังผ่าน (พิสูจน์ว่าสองเทสต์จับคนละเส้นทางจริง)
- **⚠️ บทเรียนที่แถมมา (สำคัญกว่าตัว fix):** เขียนเทสต์ให้ถึงบรรทัดนี้ได้ยากกว่าที่คิด — และการพยายามเขียนมันเปิดโปงว่า **ภายใต้ lock protocol ปัจจุบัน ตัวจัดการนี้ไม่มีทางถูกเรียกจากเส้นทางในโปรเจกต์เลย**
  - ลำดับที่ต้องเกิด: คำขอผ่าน `_find_existing` (ยังไม่เห็นแถวคู่แข่ง) → คู่แข่ง INSERT + COMMIT → คำขอ INSERT → ชน unique index
  - แต่การ INSERT แถวลูกของ `finance_receipts` จะถือ `FOR KEY SHARE` บนแถว `student_payments` ซึ่ง **ชนกับ `FOR UPDATE OF SP`** ที่ `_load_payment` ยึดไว้ ⇒ คู่แข่งที่ยิงพร้อมกันจะไปติดที่ `_load_payment` **ก่อน** แล้วพอ commit ชั้นที่ 1 ก็อ่านเจอเอง (`reused: True` โดยไม่มีการจองเลขฟุ่มเฟือย — ดูเทสต์ `..._funnels_..._into_layer_one`)
  - และทางที่ "กลับด้าน" (คู่แข่ง INSERT ค้างไว้ก่อน แล้วคำขอค่อยเข้าล็อกบิล) จะทำให้คู่แข่งไปติด FK lock ของคำขอ ⇒ **deadlock** ไม่ใช่ UniqueViolation
  - ⇒ วิธีที่ deterministic ทางเดียวคือจำลอง **"ผู้เขียนที่ข้าม lock protocol"** ด้วย `SET LOCAL session_replication_role = replica` บนอีก connection (ปิด trigger ของ FK จึงไม่ยึด KEY SHARE — ไม่ได้ปิด CHECK) ซึ่งตรงกับสถานการณ์ที่ตัวจัดการนี้มีไว้กันพอดี
  - 🔬 และบทเรียนทั่วไป: **เทสต์ที่ "จัดฉาก" ให้ถึงบรรทัดหนึ่งได้ มักเปิดโปงว่าบรรทัดนั้นตายอยู่** — อย่าเพิ่งสรุปว่าจัดฉากไม่เก่ง จนกว่าจะพิสูจน์ว่าไม่มีลำดับการล็อกใดไปถึงได้เลย (ที่นี่พิสูจน์ด้วยเมทริกซ์การชนของ row lock: `FOR KEY SHARE` ชนกับ `FOR UPDATE` เท่านั้น)
  - ⚠️ เมื่อก่อนหน้านี้มีเทสต์ที่ "ถึงบรรทัดนี้" ได้ (`test_voided_receipt_does_not_count_as_already_issued` เวอร์ชันแรก) มันถึงได้เพราะสร้างสถานะ `status='voided'` + `deleted_at IS NULL` ซึ่ง **ขัดกับตัวกรองของ `_find_existing`** ⇒ พอเติม `chk_receipt_voided_is_deleted` ปิดสถานะนั้น ทางนั้นก็ปิดไปด้วย — คือการแก้ที่ถูกต้องแล้วทำให้โค้ดบรรทัดหนึ่ง "ตาย" อย่างหลีกเลี่ยงได้ และนั่นเป็นเหตุผลที่ต้องเขียนเทสต์ที่จำลองผู้เขียนนอกโปรโตคอลไว้ตรึงพฤติกรรมแทน
- **Date Added:** 2026-09-14

### 📤 `response_model` ตัดฟิลด์ที่ service คืนมาให้ **เงียบ ๆ** — ฟิลด์ใหม่ต้องประกาศที่โมเดล ไม่ใช่แค่ใน dict
- **Context/Problem:** #60 ให้ `revert_transaction` คืน `voided_receipts` (เลขใบเสร็จที่ถูกยกเลิกเพราะรายการนั้น) เพื่อให้ผู้ใช้รู้ว่ากระดาษใบไหนโมฆะ ⇒ เทสต์ที่ตรวจ **body** ได้ `KeyError: 'voided_receipts'` ทั้งที่ service ใส่ค่ามาครบและ route ตอบ 200 · สาเหตุคือ route ใช้ `response_model=SuccessResponse` ซึ่งมีแค่ `status`/`message` ⇒ Pydantic **ตัดฟิลด์ส่วนเกินทิ้ง**
- **Root Cause:** กฎ "router ต้องประกาศ `response_model` เสมอ" (เพื่อกรอง secret) ถูกจำว่าเป็นเรื่องความปลอดภัยฝ่ายเดียว — แต่ผลข้างเคียงคือมันเป็น **allowlist**: ฟิลด์ที่ไม่อยู่ในโมเดลจะหายไปโดยไม่มี warning, ไม่มี log, และ **status ยังเป็น 200** ⇒ เทสต์ที่ตรวจแค่ `status_code == 200` จะเขียวทั้งที่ข้อมูลไม่ถึงผู้ใช้เลย
- **Correct Pattern/Solution:** สร้างโมเดลที่สืบทอดจากของเดิมแล้วเพิ่มฟิลด์ แทนการแก้โมเดลกลางที่ใช้ร่วมกับ endpoint อื่น:
  ```python
  class TransactionRevertResponse(SuccessResponse):
      voided_receipts: List[str] = []
  ```
  แล้วเปลี่ยน `response_model` ของ route นั้น **จุดเดียว**
- **Rule:** (1) เพิ่มฟิลด์ให้ response ของ service ⇒ **ต้องแก้/สร้าง response model ด้วย** ไม่งั้นเป็น dead payload (2) เทสต์ที่ยืนยันสัญญากับ client ต้องตรวจ **body** ไม่ใช่แค่ status (3) อย่าเติมฟิลด์เฉพาะทางลงโมเดลกลางที่ endpoint อื่นใช้ร่วม — สร้าง subclass
- **Tests:** `test_revert_report_includes_the_voided_receipt_numbers` (ตรวจ body + audit log) — **ล้มก่อนแก้ด้วย `KeyError`**
- **Date Added:** 2026-09-14

### 🔒 สถานะที่ "ตันสองทาง" ต้องทำให้ **เกิดไม่ได้ที่ DB** (CHECK) ไม่ใช่พึ่งวินัยของคนเขียนโค้ด
- **Context/Problem:** ระหว่างเขียนเทสต์ #60 พบว่าถ้ามีแถวที่ `status='voided'` แต่ `deleted_at IS NULL` ระบบจะ **ตันทั้งสองทาง**: partial unique index ยังนับว่ามีใบอยู่ ⇒ ออกใบใหม่ของงวดเดิมไม่ได้ (ได้ 400 "เลขเอกสารซ้ำ" ซึ่ง **โกหก** เพราะไม่มีเลขซ้ำ) และ `_find_existing` ก็ไม่คืนใบเดิมเพราะกรอง `status='active'` ⇒ ข้อความ error ชี้ผิดทางและผู้ใช้แก้เองไม่ได้
- **Root Cause:** "voided ต้องตั้ง `deleted_at` คู่กัน" ถูกเก็บเป็น **ความเชื่อในหัวคนเขียน** (เขียนไว้ในคอมเมนต์ + docstring) · คอมเมนต์กันไม่ได้: ไม่มีเทสต์ไหนพิสูจน์ได้ว่าทุกเส้นทางเขียนทำจริง และวันหนึ่งจะมีคนเพิ่มเส้นทาง void ใหม่ที่ไม่รู้กฎนี้
- **Correct Pattern/Solution:** เข้ารหัส invariant เป็น **CHECK constraint บังคับทิศทางเดียว**: `CHECK (status = 'active' OR deleted_at IS NOT NULL)` · ต้องคู่กับ `CHECK (status IN (...))` ตัวเดิม — สองตัวทำคนละหน้าที่ (จำกัดโดเมน vs ผูกสองคอลัมน์เข้าหากัน) · `ADD CONSTRAINT` บน DB ที่ deploy แล้วปลอดภัยเพราะคอลัมน์ `status` เพิ่งถูกเพิ่มด้วย `DEFAULT 'active'` ⇒ ไม่มีแถวเดิมที่ฝ่าฝืน
- **Rule:** (1) ความสัมพันธ์ระหว่างคอลัมน์ที่เป็น "ต้องเป็นคู่กัน" → CHECK constraint ไม่ใช่คอมเมนต์ (2) ถ้าสถานะหนึ่งทำให้ระบบ **ตัน** และข้อความ error ชี้ผิด → นั่นคือ invariant ที่ต้องบังคับ ไม่ใช่เคสที่ต้องเขียน error message ให้ดีขึ้น (3) ก่อน `ADD CONSTRAINT` บนตารางที่มีข้อมูล ต้องตอบให้ได้ว่า **ไม่มีแถวเดิมฝ่าฝืน** ไม่งั้น deploy ล้มทั้งระบบ
- **Tests:** `test_voided_status_without_soft_delete_is_rejected_by_the_db` (ยืนยันทั้งขาที่ต้องถูกปฏิเสธ และขาที่ถูกต้องว่าผ่าน)
- **Date Added:** 2026-09-14

### 🗓️ "วันที่ของเอกสาร" ต้องเป็น **ค่าเดียวกันกับที่มาของปีบนเลขเอกสาร** — ไม่ใช่สองนาฬิกาที่บังเอิญตรงกัน
- **Context/Problem:** #62 กำหนดว่าใบเสร็จต้องยึด "เวลาไทย ณ วินาทีที่บันทึกการจ่ายเงิน" เป็นตัวตั้งต้นของ **ทั้ง** ปี พ.ศ. บนเลขเอกสาร **และ** วันที่ที่พิมพ์บนกระดาษ · ก่อนหน้านี้ปีมาจาก `finance_transactions.created_at` แต่วันที่พิมพ์มาจาก `issued_at` ⇒ ใบเสร็จของงวด ธ.ค. ที่ออกใน ม.ค. ได้เลข `REC-2569-xxxx` แต่บรรทัดวันที่เป็น "ม.ค. 2570" = **เอกสารขัดแย้งกับตัวเอง** และเป็นบั๊กที่ไม่มีเทสต์ไหนจับได้เพราะ `receipt_no` ยังถูกทุกตัวอักษร
- **Root Cause:** "วันที่ของเอกสาร" ถูกคิดว่าเป็นเรื่องของ **การแสดงผล** (จึงอ่านจากเวลาที่แสดง/พิมพ์) ทั้งที่เป็นเรื่องของ **ตัวเอกสาร** (ต้องอ่านจากเวลาของเหตุการณ์) ⇒ พอสองแนวคิดนี้อยู่ในโค้ดเดียวกัน ค่าจึงมาจากคนละคอลัมน์โดยไม่มีใครสังเกต
- **Correct Pattern/Solution:** เก็บ `event_at` เป็นคอลัมน์ และใช้ **นิพจน์เดียว** ทั้งการกรอง การเรียง และการพิมพ์ — `_DOC_DATE = "COALESCE(R.event_at, R.issued_at)"` · และ `event_at` ต้องเป็นค่า **ตัวเดียวกับที่คำนวณ `year_be`**:
  ```python
  raw_event_at = event["event_at"]
  if raw_event_at is not None:
      event_at = _as_utc(raw_event_at)
      year_be  = cls._thai_year_be(raw_event_at)      # ← วินาทีเดียวกัน
  else:                                                # ใบแจ้งหนี้ / ข้อมูลยุคก่อนมีคอลัมน์
      event_at = issued_at_db
      year_be  = issued_at_db.astimezone(THAI_TZ).year + BUDDHIST_ERA_OFFSET
  ```
  - 🔑 `SELECT CURRENT_TIMESTAMP` = `transaction_timestamp()` ⇒ **คงที่ทั้ง transaction** ⇒ อ่านครั้งเดียวต่อ transaction ทำให้ใบแจ้งหนี้มี `event_at == issued_at` **เป๊ะ** และใบทั้งชุดของ batch ได้ `issued_at` เดียวกัน — ห้ามใช้ `datetime.now()` ของแอป (3 replica = 3 นาฬิกา)
  - ใบที่ยกเลิกต้อง **พิมพ์ได้** พร้อมแบนเนอร์ "ยกเลิก" — ปฏิเสธการพิมพ์จะทำให้ต้นฉบับที่ผู้ปกครองถืออยู่กลายเป็นเอกสารที่ระบบปฏิเสธว่าตัวเองไม่เคยออก
- **Rule:** (1) ค่าที่ "ต้องตรงกันเสมอ" ต้องมาจาก **นิพจน์เดียวกัน** ไม่ใช่สองคอลัมน์ที่บังเอิญเท่ากัน (2) เวลาที่ต้องการความคงที่ทั้ง transaction ต้องอ่านจาก DB (`CURRENT_TIMESTAMP`) ไม่ใช่ `now()` ของแอป (3) การกรองกับสิ่งที่พิมพ์ **ต้องใช้ตัวเดียวกัน** ไม่งั้นผู้ใช้ค้นใบเสร็จไม่เจอทั้งที่ถืออยู่ในมือ (4) ก่อนย้ายแหล่งความจริง ต้องหาเทสต์ที่เคย "ผ่าน" ด้วยความบังเอิญแล้วทำให้มันแยกแยะได้จริง (ดูหัวข้อถัดไป)
- **Tests:** `test_printed_date_follows_the_payment_event_not_the_print_time` · `test_doc_year_and_printed_date_cross_the_buddhist_year_together` · `test_date_filter_follows_event_at_not_issued_at` · `test_invoice_event_at_is_exactly_its_own_issued_at` · `test_legacy_receipt_without_event_at_falls_back_to_issued_at`
- **Date Added:** 2026-09-14

### 🧪 เทสต์ที่ seed สองค่า "เกือบเท่ากัน" **แยกไม่ออก** ว่าโค้ดอ่านคอลัมน์ไหน — ต้องบังคับให้ต่างกันก่อน
- **Context/Problem:** ตอนย้าย "วันที่ของเอกสาร" จาก `issued_at` → `event_at` มีเทสต์เดิมสองตัวที่อ่านค่าที่คาดหวังจาก `issued_at` (`test_pdf_prints_thai_buddhist_dates...`, `test_get_receipts_filters_by_thai_calendar_day`) · ทั้งคู่ **ผ่านต่อทั้งก่อนและหลังการแก้** เพราะข้อมูลที่ seed (รับเงินแล้วออกใบเสร็จทันที) ทำให้ `event_at ≈ issued_at` ห่างกันไม่กี่มิลลิวินาที ⇒ ถ้าเชื่อสองตัวนี้จะสรุปผิดว่า "ย้ายเสร็จและมีเทสต์คุ้มแล้ว"
- **Root Cause:** เทสต์ถูกเขียนให้ตอบคำถาม "ผลลัพธ์ถูกไหม" แต่ **ไม่ได้ออกแบบให้คำตอบต่างกันได้** ระหว่างสมมติฐานทั้งสอง ⇒ เป็นเทสต์ที่พิสูจน์ไม่ได้ว่าอะไร (เทสต์ที่ไม่สามารถ fail ได้ด้วย mutation ที่สมเหตุสมผล = ไม่มีฟัน)
- **Correct Pattern/Solution:** seed ข้อมูลที่ทำให้สองค่าที่เป็นไปได้ **ห่างกันชัดเจน** แล้ว assert ทั้งสองทิศ:
  ```python
  event_utc = datetime(2026, 5, 20, 3, 0)    # เหตุการณ์ 20 พ.ค. 2569
  ft_id = await _seed_payment_event(..., created_at=event_utc)
  ...
  assert "20 พ.ค. 2569 10:00 น." in html                       # (ก) ตามค่าที่ถูก
  assert issued_text not in html                               # (ข) และต้อง **ไม่มี** ค่าที่ผิด
  assert issued_at.astimezone(THAI_TZ).date() != date(2026,5,20)  # (ค) ยืนยันว่าเทสต์มีฟันจริง
  ```
  ข้อ (ค) สำคัญที่สุด: มันคือ **เทสต์ของเทสต์** — ถ้าวันหนึ่งมีคนแก้ข้อมูล seed จนสองค่านี้กลับมาเท่ากัน ตัว assert จะบอกทันทีว่าเทสต์หมดความหมายแล้ว ไม่ใช่ผ่านเงียบ ๆ
- **Rule:** (1) เทสต์ที่ย้าย "แหล่งความจริง" ต้อง **บังคับให้ค่าทั้งสองต่างกัน** ไม่งั้นเป็นเทสต์ที่ผ่านด้วยความบังเอิญ (2) ใส่ assert ที่ยืนยันว่า **เงื่อนไขของเทสต์เองยังเป็นจริง** (guard กันเทสต์กลายเป็นโมฆะ) (3) ตรวจด้วยว่าเทสต์ **fail ก่อนการแก้** หรือไม่ — ถ้าไม่ fail แปลว่ายังไม่ครอบอะไร
- **Tests:** ตัวเองเป็นตัวอย่าง — สองตัวเดิมถูกเพิ่มหมายเหตุตรง ๆ ว่า "ตัวที่มีฟันจริงคืออีกตัว" เพื่อไม่ให้คนอ่านเข้าใจผิดว่าคุ้มแล้ว
- **Date Added:** 2026-09-14

### 🔄 `init_db(pool)` รันใน lifespan ของ **ทุก replica** โดยไม่มี advisory lock ⇒ การ `DROP CONSTRAINT` + `ADD CONSTRAINT` มีช่วงแข่ง
- **Context/Problem:** ทุก replica (3 ตัวใน `docker-compose.app.yml`) รัน `init_db` ตอน start ⇒ การ deploy หนึ่งครั้งรัน DDL พร้อมกันสามชุด · `CREATE TABLE IF NOT EXISTS` ทนได้ (Postgres จัดการแข่งให้) แต่ **`DROP CONSTRAINT IF EXISTS` + `ADD CONSTRAINT` เป็นสองคำสั่ง** ⇒ replica B อาจ `ADD` สำเร็จแล้ว replica A `DROP` ทิ้งต่อ แล้ว `ADD` ของ A ชนกับของ B = error ตอนบูต (หรือเหลือช่วงที่ constraint หายไป)
- **Root Cause:** `init_db` ถูกออกแบบตอนที่ยังไม่มีการใช้ constraint ที่ต้อง DROP ก่อน — โมเดลคิดว่า "DDL เป็น idempotent ทั้งหมด" ซึ่งจริงเฉพาะตระกูล `IF NOT EXISTS`
- **Correct Pattern/Solution:** รอบนี้ **ตาม idiom เดิมของไฟล์** (`users_email_key`) เพราะ (ก) เป็นรูปแบบที่ ship แล้วและมีเทสต์อยู่ (ข) ความกว้างของช่วงแข่งเป็นระดับมิลลิวินาทีและ **self-healing** — replica ที่แพ้แค่ fail ตอนบูตแล้ว restart เข้ามาใหม่ได้ (ค) การเปลี่ยนเป็น `pg_advisory_lock` รอบ `init_db` เป็นการเปลี่ยนพฤติกรรม bootstrap ทั้งระบบ ควรทำเป็นงานแยกที่มีเทสต์ deploy จริง
- **Rule:** (1) DDL ที่ไม่ใช่ `IF NOT EXISTS` ใน bootstrap = ต้องรู้ตัวว่ามีช่วงแข่งและ **เขียนเหตุผลที่ยอมรับไว้ในโค้ด** (2) อย่าแก้ bootstrap ทั้งระบบเป็นงานแถม (3) ถ้าต้องเพิ่ม constraint ที่ DROP ก่อน ให้ตรวจว่าคำสั่งคู่ `DROP`+`ADD` **อยู่ติดกัน** และรันใน `conn.execute` เดียวกันไม่ได้ (คนละ statement) — ลดช่วงแข่งเท่าที่ทำได้
- **Tests:** ไม่มี (ต้องมี deploy จริงหลาย replica) — บันทึกเป็นช่องที่รู้ตัว
- **Date Added:** 2026-09-14

### 💰 ยอดบนเอกสารที่อ้าง "ยอดค้าง" ต้องมาจาก **predicate ชุดเดียวกับหน้าจอที่โชว์ยอดนั้น**
- **Context/Problem:** ใบแจ้งหนี้แบบใหม่ต้องพิมพ์ "ยอดค้างรวมของนักเรียนคนนี้" ซึ่งเป็นตัวเลขเดียวกับที่หน้าลูกหนี้ (`CollectionsMixin.get_all_debtors`) โชว์อยู่แล้ว · ทั้งสองที่อ่านตาราง `student_payments` เหมือนกันแต่ **คนละคิวรี** ⇒ ถ้าวันหนึ่งมีคนแก้เงื่อนไขที่เดียว (เช่นเติม `deleted_at IS NULL`, เปลี่ยน `status='pending'` เป็นอย่างอื่น, เพิ่มการหักส่วนลด) อีกที่หนึ่งจะไม่รู้ตัว แล้วครูจะพิมพ์ใบแจ้งหนี้ที่ยอด **ไม่ตรงกับจอที่เพิ่งดูมา** ซึ่งเป็นข้อโต้แย้งกับผู้ปกครองที่แก้ไม่ได้
- **Root Cause:** สองเส้นทางที่ "บังเอิญให้ผลเท่ากันวันนี้" ไม่มีอะไรบังคับให้เท่ากันพรุ่งนี้ — และความต่างจะโผล่เฉพาะกับข้อมูลบางรูป (บิลที่จ่ายบางส่วน, บิลที่ถูกลบ) ซึ่งเทสต์ที่ seed ข้อมูลธรรมดาจะไม่เจอ
- **Correct Pattern/Solution:** ยึด **predicate เดียวกันเป๊ะ** (`SP.status = 'pending'` และไม่แตะ `deleted_at` ของ `student_payments` ซึ่งทั้ง repo ไม่มีใครตั้งค่า — ตรวจแล้ว) **และเขียนเทสต์ที่เทียบสองตัวเลขนั้นตรง ๆ** ไม่ใช่เทียบกับค่าคงที่ที่พิมพ์ไว้:
  ```python
  # 3 บิล (1200 + 850.50 + 430.25) จ่ายไป 200 → ค้าง 2280.75
  doc = _issue_invoices(client, admin_headers, [student_id]).json()["receipts"][0]
  debtors = client.get(_url(DEBTORS_PATH, room_id), headers=admin_headers).json()
  on_screen = next(d for d in debtors["debtors"] if d["student_id"] == student_id)
  assert doc["amount"] == pytest.approx(on_screen["total_pending_amount"], abs=0.005)
  assert doc["amount"] == pytest.approx(2280.75)   # ← กันไว้อีกชั้น: สองที่เท่ากันแต่ผิดด้วยกันได้
  ```
  ⚠️ ต้องมี **ทั้งสอง assert**: ตัวแรกกันการหลุดจากกัน (drift) ตัวที่สองกัน "เท่ากันแต่ยอดผิด" ซึ่งตัวแรกจับไม่ได้เลย
- **Rule:** (1) ตัวเลขเดียวกันที่โผล่สองที่ ต้องมาจาก predicate เดียว ไม่งั้นวันหนึ่งจะไม่ตรงกันแบบเงียบ ๆ (2) เทสต์ที่บังคับความเท่ากันต้องเทียบ **กับปลายทางจริงที่ผู้ใช้อ่าน** ไม่ใช่กับ literal (3) เติม literal กำกับไว้ด้วยเสมอ ไม่งั้นสองที่ผิดพร้อมกันแล้วเทสต์ยังเขียว
- **Tests:** `test_finance_invoices.py::test_invoice_amount_equals_the_debtor_page_amount` (เทียบกับ `GET /finance/debtors` จริง)
- **Date Added:** 2026-09-14

### 📋 เอกสารที่แจกแจงรายการต้อง **snapshot** บรรทัดไว้ — ห้าม recompute ตอนพิมพ์
- **Context/Problem:** ใบแจ้งหนี้รวมยอดต้องมีตารางแจกแจงว่า "ค้างโครงการอะไรบ้าง" ใต้ยอดพาดหัว · ถ้าคำนวณตารางใหม่ทุกครั้งที่พิมพ์ ใบที่ **พิมพ์ซ้ำหลังนักเรียนจ่ายบางส่วน** จะได้บรรทัดที่ยอดรวม **ไม่เท่ากับยอดพาดหัวที่เก็บไว้ตอนออกเอกสาร** ⇒ เอกสารเดียวกันขัดแย้งตัวเอง และผู้ปกครองที่ถือใบเก่าอยู่จะเทียบกับใบใหม่แล้วเจอเลขคนละชุด
- **Root Cause:** คิดว่า "รายการเป็นแค่รายละเอียดประกอบ" ทั้งที่จริงมันคือ **ส่วนหนึ่งของยอด** ⇒ การคำนวณซ้ำจากสถานะปัจจุบันปนเข้ากับค่าที่ควรเป็นภาพนิ่ง ณ เวลาหนึ่ง
- **Correct Pattern/Solution:** เก็บ snapshot ลงคอลัมน์ `line_items JSONB` **ตอนออกเอกสาร** แล้วอ่านค่าที่เก็บไว้นั้นตลอดไป:
  - `due_date` เก็บเป็น **สตริง ISO** (JSON ไม่มีชนิด DATE) ⇒ round-trip ตรงเสมอ · ฝั่งพิมพ์แปลงเป็นข้อความไทยที่เดียว (`_line_items_for_print`)
  - ⚠️ asyncpg คืน jsonb เป็น **`str`** เสมอ (ไม่มี codec ที่ไหนในโปรเจกต์นี้) ⇒ ต้อง `json.loads` — ลืมแล้วไม่ error แค่หน้าจอโชว์สตริงยาว ๆ (`_parse_line_items`)
  - ⚠️ และต้องกรองให้เหลือ **list ของ dict เท่านั้น**: dict ก้อนเดียวทำให้ `response_model` ValidationError = 500 ที่หน้า detail · สมาชิกที่ไม่ใช่ dict ทำให้เทมเพลตเรียก `.get()` ไม่ได้ = 500 ที่หน้า PDF ⇒ กรองที่จุดเดียวที่ข้อมูลเข้ามา
  - **นิยามที่ทำให้เอกสารสอดคล้องตัวเอง:** `collection_amount = amount + paid_total_after` ⇒ `remaining = collection_amount - paid_total_after` = `amount` **พอดี** ⇒ สามแถวในตาราง meta ตรงกันเองโดยไม่ต้องแก้เทมเพลต
  - **การตัดบรรทัดต้องไม่ทำให้ยอดผิด:** พิมพ์ได้ 12 บรรทัดแล้วขึ้น "และอีก N โครงการ" — แถว "รวมทั้งสิ้น" ต้องพิมพ์ **`amount` ที่พาดหัว** (ค่าที่ snapshot ไว้) ไม่ใช่ผลบวกของบรรทัดที่พิมพ์
    ✅ พิสูจน์ด้วยการเรนเดอร์จริง: 15 บิล (101..115) → พิมพ์ 12 บรรทัด + "และอีก 3 โครงการ" และยอดรวมยังเป็น **1,620.00** ครบถ้วน
- **Rule:** (1) ข้อมูลที่ประกอบกันเป็น "ยอด" ต้อง snapshot ไว้พร้อมยอด ไม่ใช่คำนวณใหม่ (2) เมื่อมีทั้งค่าที่เก็บและค่าที่คำนวณ ต้องนิยามให้ทั้งคู่ให้ผลตรงกันเสมอ (3) การตัดทอนเพื่อการแสดงผลห้ามแตะยอด — ยอดต้องมาจากค่าเดียวที่เก็บไว้ (4) JSONB ต้องผ่าน `json.loads` และผ่านการตรวจรูปก่อนใช้
- **Tests:** `test_line_items_are_a_snapshot_not_recomputed_at_print_time` · `test_line_items_survive_the_jsonb_round_trip` · `test_three_bills_become_one_invoice_with_no_bill_reference`
- **Date Added:** 2026-09-14

### 🖨️ PDF หลายใบในไฟล์เดียว: `padding` ต้องอยู่ที่ element **ต่อใบ** ไม่ใช่ `body` — วัดได้ 14.0mm
- **Context/Problem:** ทำ PDF รวม "หน้าละคน" ด้วยการวน `<div class="doc">` หลายก้อนใน body เดียว + `break-after: page` · ตอนแรกใส่ระยะขอบกระดาษไว้ที่ `body { padding: 14mm ... }` ตามสัญชาตญาณ ⇒ **หน้าถัด ๆ ไปขอบบนหายไป**
- **Root Cause:** เมื่อกล่องหนึ่งถูกแบ่งข้ามหน้า (CSS fragmentation) `padding-top` ใช้เฉพาะ **fragment แรก** และ `padding-bottom` เฉพาะ **fragment สุดท้าย** — หน้าที่อยู่กลางไม่ได้รับทั้งคู่ · `body` เป็นกล่องเดียวที่คลุมทั้ง flow ⇒ padding ของมันจึงไม่ซ้ำในหน้า 2..N
- **Correct Pattern/Solution:** ย้าย padding ไปที่ `.doc` (กล่องที่ **แต่ละใบ** เป็นของตัวเอง ⇒ แต่ละใบมี padding ของตัวเองครบ) แล้วตั้ง `body { margin: 0; padding: 0; }`
  ```css
  body { margin: 0; padding: 0; }
  .doc { padding: 14mm 14mm 10mm; }
  .doc-break { break-after: page; page-break-after: always; }  /* ใส่ทั้งคู่: มาตรฐานใหม่ + ชื่อเก่าที่ Chromium ยังรับ */
  ```
  📏 **วิธีวัดผลจริงบนเครื่องที่ไม่มี poppler** (พิสูจน์แล้วว่าได้ผล — ใช้เทียบก่อน/หลังได้ทุกครั้ง):
  ```bash
  # 1) เรนเดอร์ผ่าน Gotenberg จริง   2) คลาย stream ด้วย qpdf (มีมาใน image ของ gotenberg เอง)
  docker exec <gotenberg> qpdf --qdf --object-streams=disable in.pdf out.pdf
  # 3) อ่าน Tm ตัวแรกของแต่ละหน้า แล้วเทียบ y กับ i × 1123px (A4 = 297mm ที่ 96dpi)
  ```
  | ใส่ padding ที่ | ระยะจากขอบบนหน้า 1 | ระยะจากขอบบนหน้า 2 |
  |---|---|---|
  | `body` | 18.5 mm | **4.5 mm** ← หายไป 14.0 mm |
  | `.doc` (ที่แก้) | 18.5 mm | 18.5 mm ✅ |
- **Rule:** (1) padding ของกล่องที่ถูกแบ่งข้ามหน้าไม่ซ้ำใน fragment กลาง — อย่าใช้ `body` เป็นที่ใส่ระยะขอบของเอกสารหลายใบ (2) ระยะขอบที่ต้องเหมือนกันทุกหน้าต้องอยู่บน element ที่ **หนึ่งหน้าหนึ่งกล่อง** (3) อย่าเชื่อว่า "หน้าตาถูก" จาก screenshot — screenshot ของ Chromium เรนเดอร์เป็น **flow ต่อเนื่อง** ไม่มีการแบ่งหน้า ⇒ ต้องวัดจาก PDF จริงเท่านั้น (บทเรียนนี้เกือบถูกเขียนผิดเพราะเชื่อ screenshot)
- **Tests:** `test_combined_pdf_renders_once_with_one_page_per_document` (นับ `.doc` = จำนวนใบ, `doc-break` = N-1, `data:font/ttf;base64,` = 2 ไม่ใช่ 2N)
- **Date Added:** 2026-09-14

### 🔢 เทสต์ที่นับจำนวนครั้งของสตริงใน output — **คอมเมนต์ในเทมเพลตก็ถูกนับด้วย**
- **Context/Problem:** เทสต์กันฟอนต์บวมเขียนว่า `assert html.count("data:font/ttf;base64,") == 2` (Regular + Bold) แล้วมีคนเพิ่ม **คอมเมนต์อธิบายใน `<style>`** ที่เผลอเขียนคำนำหน้า data URI ของฟอนต์ออกมาตรง ๆ ⇒ นับได้ **3** เทสต์ล้มทั้งที่โค้ดถูกต้อง 100% และสาเหตุอ่านไม่ออกเลยถ้าไม่รู้มาก่อน (ตัวเลข 3 ไม่ได้บอกว่ามันนับอะไรเกินมา)
- **Root Cause:** การนับ substring คือการวัด **ทั้งไฟล์** รวมส่วนที่ผู้ใช้ไม่เคยเห็น (คอมเมนต์) ⇒ คำอธิบายที่ "พูดถึง" สิ่งที่นับ กลายเป็นสิ่งที่ถูกนับเอง — ยิ่งเขียนคอมเมนต์ละเอียดยิ่งเสี่ยง
- **Correct Pattern/Solution:** เขียนคอมเมนต์ให้ **บรรยายโดยไม่เขียนตัว literal** แล้วเตือนคนถัดไปไว้ในคอมเมนต์เดียวกัน:
  ```jinja
  ⚠️ และคอมเมนต์นี้ **ห้ามเขียนตัวคำนำหน้า data URI ของฟอนต์ออกมาตรง ๆ** — เทสต์นับ
     จำนวนครั้งของคำนำหน้านั้นใน HTML ทั้งไฟล์ (ต้องได้ 2 = Regular + Bold) ⇒ คอมเมนต์
     ที่เผลอเขียนคำนำหน้าลงไปจะถูกนับเป็นฟอนต์อันที่สาม แล้วเทสต์ล้มทั้งที่โค้ดถูก
  ```
  ทางเลือกที่ทนกว่าถ้าต้องนับของจริง: นับ `@font-face` ที่ **เรนเดอร์แล้ว** (`html.count("@font-face {")`) หรือดึง `<style>` ออกมาแล้วนับเฉพาะในนั้น — แต่ระวังว่าคำว่า `@font-face` ก็โผล่ในคอมเมนต์ได้เหมือนกัน
- **Rule:** (1) เทสต์ที่นับ substring วัดทั้งไฟล์ **รวมคอมเมนต์** — คอมเมนต์ที่พูดถึงสิ่งที่ถูกนับจะถูกนับเองด้วย (2) ถ้าต้องนับ ให้เลือกตัวนับที่โผล่ในคอมเมนต์ได้ยาก และเขียนคำเตือนไว้ข้าง ๆ ของจริง (3) อาการ "นับได้ N+1" ให้สงสัยคอมเมนต์ก่อนสงสัยโค้ด
- **Tests:** `test_receipt_pdf_streams_with_mocked_gotenberg` (ตัวที่จับบั๊กนี้ได้จริง)
- **Date Added:** 2026-09-14

### 💰 เงินรับล่วงหน้า = **หนี้สิน** ไม่ใช่รายได้ — และระบบนี้เพิ่งมี liability ledger ตัวแรก
- **Context/Problem:** ทำฟีเจอร์ "จ่ายล่วงหน้า" (F4) — รับเงินก้อนเข้ามาพักไว้รายคนก่อนที่จะมีบิล แล้วค่อยหักไปปิดบิลในอนาคต · ทางที่ลัดที่สุดคือลง journal ขา Cr เป็นรายได้ตั้งแต่วันที่รับเงิน (เพราะ "เงินเข้าแล้ว") ซึ่งจะทำให้ **รายได้ของห้องพองตั้งแต่ยังไม่มีบิล** และไม่มีอะไรฟ้องเลย: ยอด Dr=Cr ยังครบทุกใบ งบดุลยังดูปกติ ตัวเลขทุกหน้าจอยัง "ดูสมเหตุสมผล"
- **Root Cause:** การรับเงินกับการเกิดรายได้เป็น **คนละเหตุการณ์** ทางบัญชี · เงินที่ยังไม่ผูกกับบริการที่ส่งมอบคือ **ภาระผูกพันที่จะต้องคืนหรือให้บริการในอนาคต** = หนี้สิน (`liability`) ⇒ การลง revenue ตรง ๆ คือการ **รับรู้รายได้ก่อนเกิด** ซึ่งผิดทั้งทางบัญชีและทำให้งบประมาณเห็นตัวเลขที่ไม่มีอยู่จริง
- **Correct Pattern/Solution:** แยกสองจังหวะให้ชัด
  ```
  เติมเครดิต (รับเงิน)  → Dr สินทรัพย์ / Cr หนี้สิน 2099   ⇒ รายได้ +0
  หักปิดบิล (ใช้เครดิต) → Dr หนี้สิน 2099 / Cr รายได้      ⇒ รายได้เกิด "ตรงนี้" จังหวะเดียว
  ```
  - ⚠️ **บัญชี 2099 ต้องมี `legacy_account_id IS NULL`** ⇒ `_scan_account_diffs` (ที่วนจาก `finance_accounts` แล้วเทียบ asset ledger **ของบัญชีนั้น**) มองไม่เห็น ⇒ ไม่สร้าง diff ปลอมให้ `reconcile` · แต่เพราะเหตุเดียวกัน **ขา Dr ต้องลง asset ledger ของกระเป๋าจริงเสมอ** ไม่งั้นยอดกระเป๋ากับ ledger จะไม่ตรงแล้ว reconcile จะรายงาน diff ที่เราสร้างเอง
  - ⚠️ **ห้ามใช้ `_resolve_category_ledger` กับขา "เงินพัก"** — ตัวนั้นคืน ledger ประเภท revenue/expense เสมอ ⇒ กับดักข้อนี้จะกลับมาทันทีโดยที่โค้ดยัง "ดูถูกรูป"
  - 🧪 **วิธีพิสูจน์ว่าถูก** (ไม่ใช่ดูว่า "ผ่าน"): เติม 1000 → `SUM(credit−debit)` บน ledger `revenue` **ต้องไม่เปลี่ยน** และบน `liability` ต้อง +1000 · แล้วหัก 500 → revenue +500, liability −500 · ปิดท้ายด้วย `สินทรัพย์ = หนี้สิน + ส่วนของเจ้าของ + กำไรสะสม`
  - ℹ️ ก่อนงานนี้ **ไม่เคยมี liability ledger ในระบบเลย** — reporting layer รองรับอยู่แล้ว (`ACCOUNT_TYPE_LABELS`, `liability_total` ในงบดุล) แต่ไม่มีใครเป็นผู้ใช้รายแรก ⇒ เจอโค้ดที่ "รองรับไว้แล้วแต่ไม่เคยถูกรัน" ให้สงสัยว่ามันยังไม่เคยถูกทดสอบ
- **Rule:** (1) เงินที่ยังไม่ผูกกับสิ่งที่ส่งมอบ = หนี้สิน **ห้ามเป็นรายได้** (2) รายได้รับรู้ ณ วันที่ "ใช้" เงินพักนั้น ไม่ใช่วันที่รับเงิน (3) ขา Dr ของเงินพักต้องลง asset ledger ของกระเป๋าจริงเสมอ ไม่งั้นสร้าง diff ปลอมให้ reconcile (4) พิสูจน์ความถูกต้องด้วย **ตัวเลขสามตัว** (สินทรัพย์/หนี้สิน/รายได้) ไม่ใช่ด้วยสถานะ HTTP 200
- **Tests:** `test_top_up_is_a_liability_and_never_revenue` · `test_revenue_arises_once_when_credit_is_applied` · `test_reconcile_does_not_see_the_advance_liability_as_a_diff`
- **Date Added:** 2026-09-14

### 🔇 งบประมาณ (หลัง CUTOFF) อ่าน journal ตาม `reference_type` ⇒ เพิ่ม `reference_type` ใหม่ต้องแก้ `budgets.py` ด้วย ไม่งั้น **ยอดหายเงียบ**
- **Context/Problem:** F4 เพิ่ม `reference_type` ใหม่ 2 ตัว (`student_credit_topup`, `student_credit_apply`) · ตัวที่สองคือ **รายได้จริงที่ต้องเข้างบ** แต่ถ้าลืมเติมชื่อมันลงใน filter ของงบประมาณ รายได้ก้อนนั้นจะ **ไม่ถูกนับเข้างบเลย** และ **ไม่มีอะไรฟ้อง** — ไม่ error ไม่มี 500 ไม่มี warning งบแค่โชว์ตัวเลขต่ำกว่าความจริง ซึ่งเป็นบั๊กที่ผู้ใช้จะเจอตอนปิดงบแล้ว และหาสาเหตุยากมาก
- **Root Cause:** หลัง `CUTOFF_DATE` งบประมาณ **อ่านจาก `journal_entries` เท่านั้น** (ไม่ได้อ่าน `finance_transactions` — ตารางนั้นถูกอ่านเฉพาะช่วง legacy ที่ cap ด้วย `_LEGACY_LO/_LEGACY_HI`) และกรองด้วย **รายชื่อ `reference_type` ที่ฮาร์ดโค้ดไว้** ⇒ `reference_type` ที่ไม่อยู่ในรายชื่อ = มองไม่เห็นทั้งที่มีแถวอยู่ใน DB ครบถ้วน · เป็นกับดักตระกูลเดียวกับ "แก้ที่เดียวแต่ต้องแก้สองที่พร้อมกัน"
- **Correct Pattern/Solution:** ทุกครั้งที่เพิ่ม `reference_type` ให้ **กวาดหา** ทุกที่ที่กรองด้วยรายชื่อนี้แล้วแก้พร้อมกันในคอมมิตเดียว
  ```bash
  grep -rn "reference_type" backend/services/finance/ --include=*.py | grep -i "in (\|== \|ANY"
  ```
  และปิดด้วยเทสต์ที่ **ยิงเข้า endpoint ของงบจริง** ไม่ใช่เทสต์ที่อ่าน journal เอง (เทสต์แบบหลังจะเขียวทั้งที่ผู้ใช้มองไม่เห็นยอด):
  ```python
  # GET /finance/budgets/overview ต้องนับยอดที่หักจากเครดิตเข้าหมวดรายได้
  # ← เทสต์นี้จะ "ล้มถ้าลืมแก้ budgets.py" ซึ่งเป็นเหตุผลที่มันต้องมี
  ```
  💡 และการเลือก `category_id` ของแถว mirror ก็สำคัญพอกัน: **ต้องเป็น NULL** สำหรับเงินรับล่วงหน้า ไม่งั้น clause ที่นับจาก `finance_transactions` (ช่วง legacy) จะนับเงินรับล่วงหน้าเป็น "รายรับของงบ" ทันทีที่รับเงิน = **รายได้เกิดสองรอบ** ต่างกันคนละ clause
- **Rule:** (1) `reference_type` เป็น **รายการที่ฮาร์ดโค้ด** ⇒ เพิ่มค่าใหม่ต้องตามแก้ทุกตัวกรอง (2) รายได้ใหม่ต้องมีเทสต์ที่ยิงผ่าน endpoint ของรายงาน/งบจริง ไม่ใช่เทสต์ที่อ่าน DB เอง (3) ตัวเลขที่ "หายเงียบ" อันตรายกว่าตัวเลขที่ "พังดัง" — ถ้าเพิ่มเส้นทางเงินใหม่แล้วไม่มีเทสต์ที่ยิงผ่านรายงาน ให้ถือว่ายังไม่เสร็จ
- **Tests:** `test_budget_overview_counts_revenue_from_credit_application` (mutation M6: ถอด `'student_credit_apply'` ออกจาก filter แล้วเทสต์นี้ล้มจริง)
- **Date Added:** 2026-09-14

### 🕳️ เอกสารที่ `student_payment_id IS NULL` **ไม่ถูกกันซ้ำ** โดย `idx_finance_receipts_tx_active`
- **Context/Problem:** ออกเอกสารชนิดใหม่ (`doc_type='deposit'` = ใบรับเงินล่วงหน้า) ที่ **ไม่มีบิลรองรับ** ⇒ `student_payment_id = NULL` · ตอนแรกคิดว่าได้ idempotency "มาฟรี" จาก unique index เดิมของตาราง `finance_receipts` แต่กดออกซ้ำแล้วได้ **เอกสาร 2 ใบ**
- **Root Cause:** index เดิมคือ `UNIQUE (student_payment_id, legacy_transaction_id) WHERE deleted_at IS NULL` และ **Postgres ถือว่า `NULL` ไม่ซ้ำกับ `NULL`** ⇒ แถวที่ `student_payment_id IS NULL` ทุกแถว "ไม่ชนกัน" ตามนิยาม ⇒ index ที่ดูเหมือนครอบทุกแถวจริง ๆ แล้ว **ไม่ป้องกันอะไรเลย** สำหรับเอกสารที่ไม่มีบิล และจะไม่มี error ให้เห็นด้วย — แค่ได้เอกสารซ้ำสองใบซึ่งเป็นปัญหาการเงิน/หลักฐานทันที
- **Correct Pattern/Solution:** เอกสารที่ไม่มีบิลต้องมี **unique index ของตัวเอง** ที่คีย์ด้วยสิ่งที่มันมีจริง (`legacy_transaction_id` ซึ่งไม่เป็น NULL เสมอ) และต้องเป็น **ชื่อใหม่** เพราะ `CREATE UNIQUE INDEX IF NOT EXISTS` **เปลี่ยน predicate ของ index ชื่อเดิมไม่ได้**
  ```sql
  CREATE UNIQUE INDEX IF NOT EXISTS idx_finance_receipts_deposit_active
      ON finance_receipts(legacy_transaction_id, doc_type)
      WHERE deleted_at IS NULL AND doc_type = 'deposit';
  ```
  🪆 และต้องมี **สองชั้น** เหมือนเส้นทางเดิม: อ่านก่อนเขียน (`_find_existing_deposit`) + ดัก `UniqueViolationError` ตอน INSERT แล้วอ่านซ้ำ (กันการแข่งกันจริง) — ชั้นเดียวไม่พอ เพราะสอง request ที่พร้อมกันจะผ่าน "อ่านก่อนเขียน" ทั้งคู่
- **Rule:** (1) `UNIQUE` index ที่มีคอลัมน์ nullable เป็นสมาชิก **ไม่กันซ้ำ** สำหรับแถวที่ค่านั้นเป็น NULL — ต้องมี partial index ของตัวเอง (2) เมื่อเพิ่ม `doc_type` ใหม่ ต้องถามทุกครั้งว่า "เอกสารชนิดนี้มี `student_payment_id` ไหม" ถ้าไม่มี ต้องสร้าง index ใหม่ (3) `CREATE UNIQUE INDEX IF NOT EXISTS` ใช้ชื่อเดิมเพื่อเปลี่ยน predicate ไม่ได้ — ต้องตั้งชื่อใหม่ (4) idempotency ต้องมีทั้ง "อ่านก่อนเขียน" และ "ดัก UniqueViolation" ไม่ใช่เลือกอย่างใดอย่างหนึ่ง
- **Tests:** `test_top_up_with_same_idempotency_key_is_not_a_second_payment` · `test_deposit_sequence_is_separate_from_receipt_sequence`
- **Date Added:** 2026-09-14

### 🧩 Pydantic `response_model` บังคับฟิลด์ที่ **ตัวสร้าง dict ไม่ได้ใส่** ⇒ 500 ทุกครั้ง (และตัวเลขใน error ชี้ผิดที่)
- **Context/Problem:** `GET /finance/credits/{student_id}` ตอบ **500 ทุกครั้งที่เรียก** ทั้งที่ตัวเลขคำนวณถูกต้องครบถ้วน · error คือ `ResponseValidationError: {'type': 'missing', 'loc': ('response','plan','student_id'), 'input': {'balance_before': 100.0, 'allocations': [], ...}}`
- **Root Cause:** มีสองทางที่สร้าง "แผนการหัก" — `_build_plan(balance=, bills=)` (รับแค่ยอดกับบิล ⇒ **ไม่รู้จักนักเรียน จึงไม่มี `student_id`**) และ `_build_plan_for_students(...)` (เติม `student_id`/`student_no`/`student_name` ต่อจาก `_build_plan`) · `get_student_credit` เรียกตัวแรกตรง ๆ ⇒ dict ที่ได้มีคีย์ไม่ครบตามที่ `CreditPlanItem` **บังคับ** ⇒ FastAPI โยน error **หลัง** service ทำงานเสร็จแล้ว (ข้อมูลใน DB ถูกต้องทั้งหมด — พังที่ชั้น serialization เท่านั้น)
  ⚠️ และ `input` ใน error ไม่ได้บอกว่าขาดอะไรจากที่ไหน มันโชว์ dict ที่ "ดูครบดี" ⇒ อ่าน error แล้วนึกว่าเป็นปัญหาที่ DB หรือที่ `student_id` ของ request ซึ่งไม่ใช่
- **Correct Pattern/Solution:** จุดที่ประกอบ dict สำหรับ response ต้องเติมตัวตนของเจ้าของข้อมูลให้ครบ **ชุดเดียวกับที่อีกเส้นทางเติม** (ก๊อปบรรทัดเดียวกัน ไม่คิดใหม่) — และถ้ามีสองทางสร้าง dict ชนิดเดียวกัน ควรมีเทสต์ที่ยิง **ทั้งสองทาง** แล้วเทียบว่าคีย์ชุดเดียวกัน
  ```python
  plan = cls._build_plan(balance=balance, bills=bills)
  plan["student_id"] = student_id          # ← ขาดสามบรรทัดนี้ = 500 ทุก call
  plan["student_no"] = stu["student_no"]
  plan["student_name"] = stu["display_name"]
  ```
- **Rule:** (1) `response_model` ที่บังคับฟิลด์ = สัญญาที่ dict ต้นทางต้องมีคีย์ครบ — ฟิลด์ที่ "จะเติมทีหลัง" ต้องเติมจริงก่อน return (2) ถ้ามีสองทางสร้าง dict ชนิดเดียวกัน ต้องมีเทสต์ยิงทั้งคู่ (3) `ResponseValidationError` = ข้อมูลใน DB ถูกแล้ว พังที่ชั้น serialization — อย่าไปแก้ที่ SQL (4) เพิ่ม endpoint ใหม่แล้วได้ **500 ทุกครั้ง** ให้สงสัย response_model ก่อน logic
- **Tests:** `test_balance_after_is_a_snapshot_chain_not_a_sum` · `test_member_can_read_credits_but_every_write_is_forbidden` (mutation M8: ถอด `plan["student_id"]` แล้วล้มจริง)
- **Date Added:** 2026-09-14

### 🗑️ อ่าน "ยอดคงเหลือแบบ snapshot" **หลัง** soft delete แถวที่เป็น snapshot ⇒ คืนเงินสองรอบ
- **Context/Problem:** ยกเลิกการหักเครดิต (คืนเครดิตกลับเข้ากระเป๋านักเรียน) · เติม 800 → หักปิดบิล 800 → ยกเลิก แล้วได้ `credit_balance_after = 1600` แทนที่จะเป็น 800 ⇒ **คืนเครดิตสองรอบ** โดยที่ทุกค่าที่เกี่ยวข้อง "ดูสมเหตุสมผล" หมด (1600 ก็เป็นตัวเลขที่อ่านได้ ไม่มี error ไม่มี constraint ฟ้อง)
- **Root Cause:** ตาราง `student_credits` เก็บ **snapshot** (`balance_after`) ไม่ใช่ผลรวม ⇒ "ยอดปัจจุบัน = `balance_after` ของแถวล่าสุดที่ยังไม่ถูกลบ" · ลำดับในโค้ดคือ **(1) soft delete แถวที่ถูกยกเลิก → (2) อ่านยอด → (3) `balance_after = ยอดที่อ่านได้ + ยอดที่หักไป`** · แต่พอ soft delete ไปแล้ว การอ่านในข้อ (2) คืน **ยอดที่คืนแล้ว** (เพราะแถวล่าสุดตอนนี้คือแถวเติมเงิน) ⇒ บวกซ้ำอีกครั้ง = สองเท่า
- **Correct Pattern/Solution:** **อ่านก่อนลบ** แล้วจึงลบ:
  ```python
  balance_before = await cls._load_credit_balance(conn, ...)   # ← ต้องมาก่อน
  balance_after = round(balance_before + applied, 2)
  await conn.execute("UPDATE student_credits SET deleted_at = NOW() WHERE id = $1", credit_entry_id)
  ```
  ✅ และท่านี้ถูกต้อง **ทุกกรณี** รวมถึงการยกเลิกแถวที่ **ไม่ใช่แถวล่าสุด**: ยอดที่อ่านได้คือยอดจริง ณ ปัจจุบัน และแถว reverse ที่ต่อท้ายจะกลายเป็นแถวล่าสุดตัวใหม่ที่พายอดไปต่อได้ถูกต้อง (800→500→300 แล้ว +300 = 600)
- **Rule:** (1) กับตารางที่เก็บ snapshot การอ่านยอดต้องเกิด **ก่อน** การลบ/แก้แถวที่มันอ่าน — ลำดับบรรทัดคือส่วนหนึ่งของความถูกต้อง ไม่ใช่เรื่องสไตล์ (2) อ่านโค้ดที่มีทั้ง "อ่านยอด" และ "ลบแถว" ให้ถามทุกครั้งว่าลำดับสลับกันได้ไหม (3) บั๊กชนิดนี้ไม่พัง ไม่ error — ต้องจับด้วยเทสต์ที่ assert **ตัวเลข** เท่านั้น (4) เทสต์ที่จับได้คือเทสต์ที่ assert ค่าจริง (`== 800.0`) ไม่ใช่แค่ `is not None`
- **Tests:** `test_undo_application_returns_credit_and_reopens_the_bill` (mutation M7: ทำให้เป็น `applied * 2` แล้วล้มจริง) · `test_revert_top_up_voids_the_deposit_and_the_credit_row`
- **Date Added:** 2026-09-14


### 🖨️ Jinja: `{% if d.x is not none %}` บนคีย์ที่ **หายไป** = `True` ⇒ `format(Undefined)` ระเบิด (ใบรับเงินล่วงหน้าดาวน์โหลดไม่ได้ 500)
- **Context/Problem:** ใบรับเงินล่วงหน้า (DEP) — เอกสารชนิดแรกที่ **ไม่มีบิล** — เรนเดอร์ PDF ไม่ผ่านเลย (`TypeError: unsupported format string passed to Undefined.__format__` ที่ `receipt.html` บรรทัดแถว "คงเหลือ") ทั้งที่ข้อมูลใน DB ครบถูกต้อง และ **เทสต์ 64 ตัวที่เพิ่งเขียนก็เขียวหมด**
- **Root Cause:** `_document_context` ตั้งคีย์ `"remaining"` **เฉพาะเมื่อมี `collection_amount`** (คือเฉพาะเอกสารที่ผูกกับบิล) ⇒ ใบ DEP ไม่มีคีย์นี้เลย · แต่เทมเพลตกันด้วย `{% if d.remaining is not none %}` ซึ่ง **`Undefined is not none` เป็น `True`** ⇒ เข้าสาขา ⇒ `.format(Undefined)` โยน `TypeError` ⇒ **ล้มทั้งการเรนเดอร์** (HTTP 500 ที่ปลายทาง Gotenberg)
  🕳️ **ทำไมเทสต์เดิมมองไม่เห็น:** (ก) ใบเสร็จ/ใบแจ้งหนี้ทุกใบผูกกับบิล ⇒ มี `collection_amount` เสมอ ⇒ ไม่เคยเดินผ่านเส้นทางที่คีย์หาย (ข) เทสต์เทมเพลตเดิมส่ง `remaining` เข้าไป **เอง** ครบทั้ง 4 ฟิลด์ตัวเลข ⇒ ยิ่งตอกย้ำว่าคีย์จะมาครบ (ค) คอมเมนต์ในเทมเพลต **เขียนสัญญาไว้ถูกแล้ว** ว่า *"บิลเดอร์ตั้งคีย์นี้เป็น None เสมอ เมื่อไม่มีแนวคิดนี้ และ `is defined` บนคีย์ที่เป็น None จะเป็น True"* — แต่ **โค้ดไม่ทำตามสัญญาที่คอมเมนต์เขียนไว้** และไม่มีเทสต์ไหนบังคับ
- **Correct Pattern/Solution:** ตั้งคีย์ให้ **ครบเสมอ** ตั้งแต่ dict ตั้งต้น แล้วค่อยทับด้วยค่าจริง:
  ```python
  context = {
      ...
      "collection_amount": None,   # ← สามบรรทัดนี้ต้องมี
      "remaining": None,
      "remaining_text": None,
  }
  if collection_amount:            # ทับเมื่อมีความหมายจริง
      context["remaining"] = float(collection_amount) - paid_total
  ```
  และให้ **ชื่อแถวรายการ** มีสาขาของตัวเอง — `{{ d.collection_title or 'รายการชำระเงิน' }}` บนเอกสารที่ไม่มีบิลจะกลายเป็นคำที่สื่อผิด (เหมือนมีบิลให้ชำระ)
- **Rule:** (1) dict ที่ป้อนเทมเพลตต้องมีคีย์ครบตามที่เทมเพลตอ้างถึง — "ไม่ตั้งคีย์" ≠ "ตั้งเป็น None" ในสายตาของ Jinja (2) เอกสาร/ชนิดข้อมูลใหม่ที่ **ไม่มีแนวคิดเดิม** (ไม่มีบิล ไม่มีงวด) คือจุดที่กับดักชนิดนี้ออกเสมอ ⇒ เพิ่มชนิดใหม่ต้อง **เรนเดอร์จริงดูด้วยตา** ไม่ใช่แค่เทสต์ผ่าน (3) เทสต์ที่ **ป้อน context เองครบทุกคีย์** พิสูจน์ได้แค่ CSS/layout — ไม่พิสูจน์ว่าบิลเดอร์จริงผลิตคีย์ครบ ⇒ ต้องมีเทสต์ที่เรียก **บิลเดอร์จริง** (`_document_context`) แล้วเรนเดอร์ (4) คอมเมนต์ที่เขียน "สัญญา" ไว้ต้องมีเทสต์บังคับ ไม่งั้นมันจะกลายเป็นคำโกหกที่คนอ่านเชื่อ
- **Tests:** `test_deposit_context_pins_bill_only_keys_to_none` · `test_deposit_document_renders_and_speaks_as_a_receipt` · `test_deposit_document_omits_the_remaining_row_entirely` · `test_receipt_context_still_computes_remaining_from_the_bill` (mutation M13: ถอน `"remaining": None` แล้วล้มจริง · M14: ถอยชื่อแถวรายการแล้วล้มจริง) · ตรวจด้วยตา: `/tmp/f4_pdf/deposit.png`
- **Date Added:** 2026-09-14

### 🧾 เอกสารที่ "ไม่มีบิล" ต้องมีถ้อยคำของตัวเอง — `is_receipt`/`doc_type` ที่ไม่ครบจะพิมพ์ด้วยคำของใบแจ้งหนี้ทั้งใบ
- **Context/Problem:** ใบรับเงินล่วงหน้าไม่มีบิล ⇒ `collection_title` เป็น None ⇒ แถวรายการตกไปที่คำ fallback `'รายการชำระเงิน'` ซึ่ง **สื่อว่ามีบิลให้ชำระ** (ไม่จริง — เงินก้อนนี้ยังไม่ผูกกับอะไร) · และถ้าลืมเพิ่ม `doc_type` ใหม่เข้า `is_receipt` เอกสารจะพิมพ์ว่า "เรียกเก็บจาก" / "ยอดค้างชำระ" / "ผู้รับแจ้ง" **ผิดทั้งใบโดยไม่มีอะไรฟ้อง** เพราะทั้ง DB และเทสต์ยังถูกต้อง
  ⚠️ กับดักเดียวกันนี้มี **3 ที่** ที่ต้องแก้พร้อมกัน: `receipt.html` (branch ด้วย `d.is_receipt`) · `_document_context` (`is_receipt = doc_type in (...)`) · `ReceiptDetail.vue` (สำเนาที่คำนวณเองว่า `doc_type === 'receipt'`)
- **Correct Pattern/Solution:** ให้เอกสารชนิดใหม่มี **สาขาของตัวเอง** ในทุกจุดที่พูดถึง "บิล" และตั้งคำที่ตรงความจริง:
  ```jinja
  {%- if d.collection_title -%}{{ d.collection_title }}
  {%- elif d.doc_type == 'deposit' -%}รับเงินล่วงหน้า (ยังไม่หักปิดบิลใด)
  {%- else -%}รายการชำระเงิน{%- endif -%}
  ```
- **Rule:** (1) เพิ่ม `doc_type` ใหม่ = กวาดหาทุกที่ที่ branch ด้วย `doc_type`/`is_receipt` **ทั้ง backend และ frontend** (รวมสำเนาที่คำนวณเองใน view) (2) คำ fallback กลาง ๆ บนเอกสารการเงินคือคำโกหกที่ดูดี — ให้สาขาใหม่แทน (3) **หน่วยวัด:** เปิด PDF/หน้าจอจริงอ่านออกเสียง ถ้าประโยคใดไม่จริงสำหรับเอกสารชนิดนั้น ให้แก้ที่เทมเพลต ไม่ใช่ผ่อนที่เทสต์
- **Tests:** `test_deposit_document_renders_and_speaks_as_a_receipt` (ยืนยันว่าไม่มี `เรียกเก็บจาก`/`ยอดค้างชำระ`/`ผู้รับแจ้ง` และต้องมี `ยังไม่หักปิดบิลใด`) · `test_receipt_context_still_computes_remaining_from_the_bill`
- **Date Added:** 2026-09-14

### 🔗 อาร์เรย์ใน query string: axios ส่ง `student_ids[]=1` แต่ FastAPI ต้องการ `student_ids=1` ⇒ **422 ที่มองไม่เห็นจากฝั่ง backend เลย**
- **Context/Problem:** ปุ่ม "ดูข้อเสนอการหัก" (หัวใจของ flow "ระบบเสนอ → ครูยืนยัน" ของ F4) **กดแล้วพังทุกครั้ง** ด้วย 422 ทั้งที่ฝั่ง backend เทสต์ผ่านครบ 895 ตัว และ mutation 14/14 ถูกจับ
  ```
  HTTP 422 {"detail":[{"type":"missing","loc":["query","student_ids"],"msg":"Field required","input":null}]}
  ```
- **Root Cause:** `FinanceService.getCreditPlan` ส่ง `params: { student_ids: [1, 2] }` ให้ axios · **axios 1.x serialize อาร์เรย์เป็นวงเล็บเหลี่ยม** `student_ids[]=1&student_ids[]=2` (ยืนยันด้วยการดักดู URL จริงในเบราว์เซอร์) แต่ FastAPI ประกาศ `student_ids: List[int] = Query(...)` ซึ่งต้องการ **คีย์ซ้ำ** `student_ids=1&student_ids=2`
  ⇒ FastAPI มองชื่อพารามิเตอร์ว่าเป็นคนละตัว (`student_ids[]`) แล้วไม่พบ `student_ids` ที่บังคับไว้ ⇒ 422 "Field required"
  🔴 **ทำไมเทสต์ทั้ง 895 ตัวจับไม่ได้ — และจะจับไม่ได้ตลอดไป:** `TestClient`/httpx ส่ง `params={"student_ids": [1, 2]}` ซึ่ง serialize เป็นคีย์ซ้ำให้เองอยู่แล้ว ⇒ ฝั่ง Python **ไม่มีทางเห็นความต่างนี้** ความผิดพลาดอยู่ในไคลเอนต์เท่านั้น · และคอมเมนต์เดิมในโค้ดก็ **อ้างผิด** ว่า "axios แปลง array เป็น `student_ids=1&student_ids=2`" ⇒ ความเชื่อผิดที่เขียนกำกับไว้ ทำให้ไม่มีใครสงสัย
- **Correct Pattern/Solution:** อย่าส่งอาร์เรย์ผ่าน `params:` ของ axios ให้สร้าง query string เองด้วย `URLSearchParams` — เป็นท่าที่ **มีอยู่แล้วในรีโป** (`ActivityService.getActivities`)
  ```ts
  const query = new URLSearchParams({ target_type: 'room' });
  studentIds.forEach((id) => query.append('student_ids', String(id)));
  return await api.get(`/api/classroom/${roomId}/finance/credits/plan?${query}`) as unknown as CreditApplyPlan;
  ```
- **Rule:** (1) **ทุกครั้งที่ส่งอาร์เรย์ลง query string ให้ใช้ `URLSearchParams` — ห้ามฝาก `params:` ของ axios** (2) เทสต์ที่พิสูจน์เรื่องนี้ต้องผูกกับ **ไคลเอนต์จริง** (adapter ปลอม + `api.getUri(config)`) ไม่ใช่ mock `api.get` — เพราะ mock แล้วจะเห็นแค่ argument ที่เราส่ง ไม่เห็น URL สุดท้าย (3) ⚠️ `config.url` **ใน adapter ไม่มี** query string — axios ประกอบให้ *ใน* adapter ⇒ ต้องใช้ `api.getUri(config)` (4) `Query(List[...])` ทั้ง repo มีตัวเดียว — ตรวจด้วย `grep -rn "Query(" backend/routers/ | grep "List\["` ก่อนเพิ่มตัวใหม่ (5) คอมเมนต์ที่อธิบายพฤติกรรมของไลบรารี **ต้องมาจากการวัด** ไม่ใช่จากความจำ
- **Tests:** `src/services/__tests__/finance.spec.ts` — 5 เทสต์ รวมเทสต์ที่พิสูจน์ว่ากับดักยังมีจริง (`params:` ให้ `student_ids[]=7`) · ยืนยันแล้วว่า **ย้อนโค้ดกลับ ⇒ ล้ม 2 เทสต์**
- **Date Added:** 2026-09-14

### ✂️ `truncate` บนบรรทัดที่มี **ตัวเลขเงิน** = ตัวเลขโกหก (฿1,500.00 อ่านเป็น ฿1,50…)
- **Context/Problem:** ที่ 375px หัวโมดัล "เติมเงินล่วงหน้า" พิมพ์ `นายกิตติพงษ์ ศรีสุวรรณ · เครดิตปัจจุบัน ฿1,50…` — ตัวเลขถูกตัดกลางคันด้วย `truncate` ⇒ อ่านแล้วเหมือน **฿1.50 หรือ ฿1,50** ซึ่งเป็นคนละจำนวนกับความจริง
- **Root Cause:** `<p class="page-lede truncate">` ครอบทั้งชื่อนักเรียนและจำนวนเงิน · ชื่อไทยยาวได้ไม่จำกัด ⇒ ที่จอแคบ `truncate` ตัดที่ **ปลายข้อความ** ซึ่งบังเอิญตกกลางตัวเลขเงิน
- **Correct Pattern/Solution:** เอา `truncate` ออกให้ข้อความ **ขึ้นบรรทัดใหม่** (พาเนลโมดัลมี `overflow-y-auto` อยู่แล้ว) · `truncate` ยังใช้ได้กับข้อความ **คงที่** (`<h2>` ชื่อโมดัล) เพราะความยาวไม่แปรตามข้อมูล
- **Rule:** (1) ห้าม `truncate` กับอะไรก็ตามที่ **มีความยาวแปรตามข้อมูลและปลายข้อความเป็นตัวเลข** (เงิน/วันที่/เลขที่เอกสาร) — ให้ตัดบรรทัดแทน (2) ตรวจด้วยการ **เรนเดอร์จริงที่ 375px** แล้วอ่านตัวเลขบนภาพออกเสียง ว่ายังเป็นจำนวนเดิมไหม
- **Date Added:** 2026-09-14

### 🔀 `origin/main` ที่ยังไม่ `git fetch` ⇒ สรุปผิดว่า PR จะมีกี่เรื่อง (และเนื้อหาอะไร)
- **Context/Problem:** จะเปิด PR จาก branch `feat/student-credit-prepay` · `git rev-list --count origin/main..HEAD` = **1** และ `git log origin/main --oneline` ไม่มีงานใบแจ้งหนี้ ⇒ สรุปว่า branch สะสม **2 เรื่อง** (ใบแจ้งหนี้ที่ยังไม่ push + F4) แล้วเขียนคำเตือนนั้นลงหัว PR · **ผิดทั้งย่อหน้า** — หลัง `git fetch` ปรากฏว่า `origin/main` = `3d9b393` ซึ่ง **merge งานใบแจ้งหนี้ไปแล้วทาง PR #54** ⇒ PR มีเรื่องเดียว
- **Root Cause:** `origin/main` เป็น **ref ท้องถิ่น** ที่ขยับเฉพาะตอน fetch · การอ่าน `git log origin/main` / `--count` จึงตอบคำถาม "ตอนที่ fetch ครั้งล่าสุด" ไม่ใช่ "ตอนนี้" — และ **ไม่มีการเตือนใด ๆ** ว่าค้าง (ต่างจาก `git status` ที่บอก ahead/behind ให้)
- **Correct Pattern/Solution:** `git fetch origin` **ก่อน** ทุกครั้งที่จะสรุปเรื่อง base/จำนวนคอมมิต/ขอบเขต PR · ทางที่ดีคือยืนยันด้วยคำถามที่ตอบได้ตรง ๆ ว่า *"คอมมิตนี้ถูก merge แล้วหรือยัง"*: `git merge-base --is-ancestor <sha> origin/main` และ `git diff --shortstat <sha> origin/main` (ว่าง = เนื้อหาตรงกันแล้ว) · ตัวเลขที่เชื่อได้จริงคือ **`gh pr view <n> --json changedFiles,additions,deletions,commits`** เพราะ GitHub คำนวณจาก base จริง
- **Rule:** (1) ห้ามสรุปขอบเขตของ PR จาก ref ท้องถิ่นที่ยังไม่ fetch (2) ถ้า commit hash ที่รันบน production/staging ตรงกับ merge commit ของ PR ที่เพิ่ง merge ⇒ งานนั้น deploy ไปแล้ว **ไม่ใช่งานค้าง** — เช็คให้ชัดก่อนเขียนคำเตือน (3) ตรวจคำเตือนใน PR/คอมมิตกับ **ความจริงหลัง fetch** เสมอ ถ้าข้อความไหนกลายเป็นเท็จให้แก้ทันที อย่าปล่อยให้ PR พูดผิด
- **Date Added:** 2026-09-14

### 🚫 `gh pr edit` ล้มด้วย GraphQL "Projects (classic) is being deprecated" — และการกลบ stderr ทำให้ดูเหมือนสำเร็จ
- **Context/Problem:** แก้ body ของ PR #55 ด้วย `gh pr edit 55 --body-file /tmp/f4_pr_body.md >/dev/null 2>&1` ⇒ ขึ้น `exit=1` แต่ **ไม่รู้สาเหตุ** เพราะกลบ stderr ไว้ · รันใหม่โดยไม่กลบจึงเห็น: `GraphQL: Projects (classic) is being deprecated ... (repository.pullRequest.projectCards)` ⇒ **body ไม่ถูกแก้เลย** แต่ถ้ากลบ stderr จะดูเหมือนผ่าน
- **Root Cause:** `gh pr edit` ยิง GraphQL ที่ขอ field `projectCards` ซึ่งถูก sunset ⇒ query ทั้งก้อนล้ม แม้ผู้ใช้ไม่ได้แตะ Projects เลย · เป็นบั๊กของ `gh` ไม่ใช่ของ repo
- **Correct Pattern/Solution:** เลี่ยงผ่าน REST API: `gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -F body=@/tmp/body.md` (`-F` ที่ตามด้วย `@ไฟล์` อ่านเนื้อหาจากไฟล์) · **ยืนยันผลด้วยการอ่านกลับ** `gh api repos/.../pulls/<n> --jq '.body' | head`
- **Rule:** (1) **ห้ามกลบ stderr ของคำสั่งที่แก้ state ภายนอก** (`gh`, `git push`, `curl`) — นี่เป็นครั้งที่สองของรูปแบบนี้ในงานชุดนี้ (ครั้งแรก: `cmd | tail` แล้วต่อ `&& echo "✅"` ทำให้รายงานว่าสำเร็จทั้งที่ exit ไม่ใช่ 0) ⇒ ให้เขียนไฟล์ log แล้วอ่าน `echo "exit=$?"` แยก (2) คำสั่งที่ "แก้ของที่อยู่ข้างนอก" ต้อง **อ่านกลับมายืนยัน** ไม่ใช่เชื่อ exit code อย่างเดียว
- **Date Added:** 2026-09-14

### 🧩 asyncpg คืนคอลัมน์ `jsonb` เป็น **สตริง** — `if not isinstance(x, dict): x = {}` คือการทิ้งข้อมูลจริงอย่างเงียบ ๆ
- **Context/Problem:** ผู้ใช้กด "ยกเลิกรายการ" ในหน้าประวัติเงินเคลื่อนไหว แล้วขึ้น Swal `ยกเลิกไม่ได้ / ไม่พบรายการธุรกรรมนี้` **ทุกครั้ง** ที่รายการนั้นเป็นของยุคบัญชีคู่ (`transaction_date >= CUTOFF_DATE`) — ทั้งที่ `journal_entries` ทุกแถวนั้นมี `metadata->>'legacy_transaction_id'` เป็น id จริงอยู่ครบ (`audit_logs`: 6 แถว `error_detail='ไม่พบรายการธุรกรรมนี้'` โดย `entity_id` เป็น **เลขติดลบ**)
- **Root Cause:** ทั้ง repo **ไม่มี `set_type_codec` ผูกกับ pool เลย** ⇒ asyncpg คืน `metadata` (jsonb) มาเป็น **`str`** `'{"legacy_transaction_id": 502}'` **ไม่ใช่ dict** · แต่ `_legacy_id_from_journal` เปิดด้วย
  ```python
  if not isinstance(metadata, dict):
      metadata = {}          # ← ทิ้ง id จริง 502 ไปทั้งก้อนตรงนี้
  ```
  ⇒ ตกไปใช้ fallback ที่คืน **id ติดลบ** ⇒ หน้าจอส่ง id นั้นเข้า `revert_transaction` ⇒ `WHERE id = <ติดลบ>` ไม่เจอ ⇒ "ไม่พบรายการธุรกรรมนี้"
  🔴 **ทำไมไม่มีใครจับได้:** ค่าที่ผิดคือ id ที่ **"ดูเหมือน id"** (แค่ติดลบ) ไม่ใช่ crash ไม่ใช่ `None` ⇒ ไม่มี log ไหนฟ้อง · และ **เทสต์เดิมไม่เคย assert `id` เลย** (assert แค่ยอด/ประเภท/ชื่อหมวด) ⇒ เขียวมาตลอดจนมีคนกดปุ่ม
- **Correct Pattern/Solution:** แปลงที่ **ขอบเขต** ก่อนใช้ และตรวจว่าผลลัพธ์เป็น dict จริง — ท่าเดียวกับที่ repo ทำถูกอยู่แล้ว **3 ที่** (`activity/base.py:_parse_metadata`, `finance/export.py`, `finance/receipts.py`)
  ```python
  def _metadata_to_dict(raw: Any) -> dict:
      if isinstance(raw, dict): return raw
      if isinstance(raw, str):
          try: parsed = json.loads(raw)
          except (ValueError, TypeError): return {}
          return parsed if isinstance(parsed, dict) else {}
      return {}
  ```
  ⚠️ **ห้ามแก้ด้วยการติด jsonb codec ที่ pool** — มี 6+ จุดที่ `json.loads` ค่าอยู่แล้ว และ `rbac.py` ยังเขียนคอมเมนต์เข้าใจผิดว่า *"asyncpg แปลง JSONB กลับมาให้อัตโนมัติ"* ⇒ codec จะเปลี่ยนชนิดให้ **ทั้งแอปพร้อมกัน** ต้องกวาดให้ครบก่อน (กวาดแล้ว 66 จุดเมื่อ 2026-09-15)
- **Rule:** (1) ทุกครั้งที่อ่านคอลัมน์ jsonb ต้อง **decode ก่อนใช้** (2) 🔴 **ห้ามเขียน `if not isinstance(x, dict): x = {}` กับค่าที่เพิ่งอ่านจาก DB** — รูปนี้ **เงียบ**; ถ้าจะปฏิเสธข้อมูลให้ **raise** (แบบที่ `activity/base.py:186` ทำ) (3) ค่าที่ "ดูถูกแต่ผิด" (id ติดลบ, 0, ชื่อหมวดกลาง ๆ) คือบั๊กที่เทสต์ไม่จับ — ต้องมีเทสต์ที่ **assert ค่าจริง** ไม่ใช่แค่ assert ว่าไม่ throw (4) ฟังก์ชันที่สังเคราะห์ id ให้ client **ต้องมีเทสต์ round-trip** — เอา id ที่ได้ไปใช้จริง ไม่ใช่เทสต์แค่ว่ามันคืน `int` (5) ตรวจสุขภาพทั้ง repo ด้วย `grep -rn -B2 "not isinstance(.*, dict)" backend/` แล้วแยกให้ออกว่า **ตัวไหน validate payload (raise — ปลอดภัย)** กับ **ตัวไหนอ่าน DB (blank — อันตราย)**
- **Tests:** `test_finance_v2_read.py` → `test_metadata_to_dict_accepts_both_str_and_dict` · `test_v2_transaction_id_is_the_real_legacy_id` · `test_v2_transfer_id_points_at_a_real_transaction_row` · `test_revert_transaction_accepts_the_id_from_the_transaction_list` (round-trip: id จากรายการ → revert สำเร็จ → แถวหายจริง) · 🧬 `tests/_mutation_jsonb_meta.py` **7/7 ถูกจับ · รอด 0**
- **Date Added:** 2026-09-15

### 🎲 `hash()` ของสตริงใน Python ถูกใส่ salt **ต่อโปรเซส** — ห้ามใช้สร้างค่าที่ client อ้างอิง
- **Context/Problem:** id สำรองของแถว journal (แถวที่ไม่มี legacy id เช่น `opening_balance`) สร้างด้วย `-(abs(hash(str(journal_uuid))) % …)` ⇒ **UUID เดียวกันให้ id คนละค่าในแต่ละโปรเซส** — วัดบน staging ได้ `1376437036645411758` · `-4318364185880035763` · `-3882699260063488080` จากการรัน 3 ครั้ง
- **Root Cause:** CPython ใส่ salt สุ่มให้ `hash()` ของ `str`/`bytes` ตั้งแต่ 3.3 (`PYTHONHASHSEED`) เพื่อกัน hash-collision attack ⇒ ค่า **ไม่คงที่ข้ามโปรเซส** (ภายในโปรเซสเดียวคงที่) · ผลคือแถวเดิมได้ id ต่างกันในแต่ละ replica ×3 และเปลี่ยนใหม่ทุกครั้งที่รีสตาร์ท ⇒ key ฝั่ง frontend, URL, log เทียบกันไม่ได้เลย
  ⚠️ **มองไม่เห็นตอนเทสต์** เพราะทุกเทสต์รันในโปรเซสเดียว
- **Correct Pattern/Solution:** ใช้ฟังก์ชันที่นิยามไว้แน่นอน — `zlib.crc32` (เร็ว ช่วงค่าเดิม) หรือ `hashlib.blake2b`/`sha256` ตัด 8 ไบต์ (ชนกันยากกว่า ถ้าต้องรองรับหลายล้านแถว)
  ```python
  return -(zlib.crc32(str(journal_uuid).encode("utf-8")) % (2**31 - 1) + 1)
  ```
- **Rule:** (1) **ห้าม `hash()` กับค่าที่ออกนอกโปรเซส** (id, cache key, ชื่อไฟล์, signature) — ใช้ `zlib.crc32`/`hashlib`; ⚠️ ถ้าเป็นเรื่อง **ความปลอดภัย** ต้อง `hmac`/`hashlib` เท่านั้น ห้าม `crc32` (2) จะพิสูจน์ความคงที่ **ต้องรันในโปรเซสลูกที่ `PYTHONHASHSEED` ต่างกัน** — เทสต์ในโปรเซสเดียว **ผ่านเสมอแม้โค้ดจะผิด** (3) เขียน **เทสต์คู่** ที่พิสูจน์ว่ากับดักยังมีจริง (`hash()` ต้องให้ค่าต่างกันจริงในโปรเซสลูก) ไม่งั้นเทสต์ความคงที่อาจ "เขียวหลอก" เพราะไม่ได้พิสูจน์อะไร
- **Tests:** `test_journal_fallback_id_is_stable_across_processes` (โปรเซสลูก 3 ตัว seed `0`/`1`/`12345`) · mutation "fallback กลับไปใช้ `hash()`" → ถูกจับ
- **Date Added:** 2026-09-15

### 🧪 harness ของ mutation test ที่ "พังตอนสตาร์ท" ถูกรายงานเป็น "เทสต์จับได้" — vitest 4 ไม่มี `--reporter=basic`
- **Context/Problem:** สคริปต์ mutation ฝั่ง frontend รายงาน **"ถูกจับ 14/14 · รอด 0"** ตั้งแต่รันครั้งแรก ซึ่งดีเกินจริง ⇒ พอเปิด log ดูจึงเห็นว่าทุกครั้งขึ้น `Startup Error: Failed to load custom Reporter from basic` = **ไม่มีเทสต์ถูกรันเลยสักตัว** แต่สคริปต์อ่าน `exit code != 0` เป็น "เทสต์ล้ม = จับได้" ⇒ **ความล้มเหลวของเครื่องมือถูกรายงานเป็นความสำเร็จของเทสต์**
- **Root Cause:** vitest 4 **ตัด `--reporter=basic` ออกแล้ว** และตีความ argument ที่ไม่รู้จักเป็น **path ของ reporter ที่ผู้เขียนเอง** ⇒ พังตอนสตาร์ท · ซ้ำร้าย exit code ของ "สตาร์ทไม่ขึ้น" กับ "เทสต์ล้ม" **เป็นค่าเดียวกัน** ⇒ แยกไม่ออกถ้าดูแค่ exit code
- **Correct Pattern/Solution:** ใช้ `--reporter=dot` (หรือ `default`) และ **ตรวจ output ก่อนตัดสิน**:
  ```js
  const harnessBroken =
    /Startup Error|No test files found|Failed to load|Failed to load custom Reporter/.test(out) ||
    !/Tests\s+/.test(out)          // ← ต้องมีบรรทัดสรุป "Tests N passed/failed" จริง
  if (harnessBroken) return { outcome: 'harness' }   // ห้ามนับเป็น caught
  ```
  แยก bucket ให้ชัด 4 กอง: `caught` · `survived` (เทสต์จับไม่ได้จริง ⇒ ต้องแก้เทสต์) · `broken` (mutation ทำให้คอมไพล์ไม่ผ่าน = วัดไม่ได้) · `harness` (เครื่องมือพัง)
- **Rule:** (1) 🔴 **ห้ามตัดสินผล mutation จาก exit code อย่างเดียว** — ต้องยืนยันว่าเทสต์ **รันจริง** (มีบรรทัดสรุป) ก่อน (2) เครื่องมือที่ "พังแล้วรายงานว่าสำเร็จ" อันตรายกว่าเครื่องมือที่พังเฉย ๆ ⇒ ทุก harness ต้องมี guard ที่พิสูจน์ว่าตัวเองทำงาน (3) `anchor ไม่ชัด` (หา string ที่จะ mutate ไม่เจอ) **ต้องแยกจาก** `รอด` — สองเรื่องนี้เคยถูกรวมกันแล้วอ่านผิดว่า "เทสต์อ่อน" ทั้งที่ความจริงคือ "mutation ไม่ได้ถูกทดสอบ"
- **Tests:** `frontend/src/components/ui/__tests__/_mutation_row_action_menu.mjs`
- **Date Added:** 2026-09-15

### 🧬 รายการ mutation ที่ "เราเลือกเอง" ไม่ได้วัดความครอบคลุม — "14/14 · รอด 0" คือความมั่นใจปลอม
- **Context/Problem:** หลังเขียนเทสต์ถดถอย 11 ตัวให้ `RowActionMenu.vue` แล้ว mutation harness รายงาน **"ถูกจับ 14/14 · รอด 0"** ⇒ เกือบสรุปว่าเทสต์ครอบคลุมครบ · แต่ผู้รีวิวยิง mutation ชุด **ใหม่ 13 ตัว** ใส่คอมโพเนนต์เดียวกัน **ผ่านเทสต์ทั้ง 11 ตัวหมด** — รวมถึง `open(event.detail === 0)` → `open(true)`, `const step = 1;`, ลบการนำทางด้วยลูกศรทั้งท่อน, ลบ listener ของ resize, `PANEL_WIDTH` 208→240 และ `:style="panelStyle"` → `:style="{top:'0px',left:'0px'}"` ⇒ **positioning / keyboard / resize ซึ่งเป็นเหตุผลทั้งหมดที่คอมโพเนนต์นี้มีอยู่ กลับไม่มี mutation สักตัว**
- **Root Cause:** mutation list ที่ **คนเขียนเทสต์เป็นคนเลือกเอง** มีอคติแบบหลีกเลี่ยงไม่ได้ — เรานึกถึงสาขาที่เพิ่งเขียนเทสต์ให้ แต่ **ลืมนึกถึงสาขาที่เราลืมเทสต์** ⇒ ตัวเลขที่ได้วัด "รายการที่เลือกมาทดสอบ" ไม่ได้วัด "โค้ดที่ครอบคลุม" · ยิ่งเป็นไฟล์ที่เขียนมือทั้งไฟล์ (ไม่มี mutation generator อัตโนมัติ) ยิ่งชัด
- **Correct Pattern/Solution:** (1) เขียน mutation **จากรายการความรับผิดชอบของโค้ด** ไม่ใช่จากรายการเทสต์ — ไล่ทีละฟีเจอร์ที่ไฟล์นี้รับผิดชอบแล้วถามว่า "ถ้าฟีเจอร์นี้พัง จะมี mutation ตัวไหนพิสูจน์" (2) ให้ **คนอื่น** (หรือ subagent ที่ไม่เห็นเทสต์) ยิง mutation ชุดใหม่ (3) ถ้ามี mutation ที่รอด ⇒ **แก้เทสต์ ไม่ใช่ลบ mutation ออก** และถ้า *จงใจ* ไม่แก้ (เช่น เคสที่เข้าถึงไม่ได้จริง) **ต้องเขียนบอกใน PR** ไม่ใช่เงียบ
- **Rule:** (1) 🔴 **ห้ามอ่าน "ถูกจับ N/N · รอด 0" ว่า "ครอบคลุม"** — ต้องเขียนกำกับเสมอว่า N คือ *รายการที่เลือกทดสอบ* (2) ไฟล์ที่เขียนมือทั้งไฟล์ต้องมี mutation อย่างน้อย **1 ตัวต่อ 1 ความรับผิดชอบ** (3) mutation ที่ "รอด" มีค่าเท่ากับบั๊กที่ยังไม่มีเทสต์ — ต้องปิดด้วยเทสต์ใหม่ ไม่ใช่ด้วยคำอธิบาย
- **Tests:** `_mutation_row_action_menu.mjs` ขยายจาก 14 → **39 mutation** หลังรีวิว (+ เทสต์ที่เพิ่มเพื่อปิดช่อง: แผงล้นจอแนวตั้ง · ขอบขวา · `Esc` ที่โฟกัสไม่อยู่ที่ปุ่ม · ลำดับ z-index ของฉากหลัง · `@click.stop`)
- **Date Added:** 2026-09-15

### 🖱️ `.click()` บนปุ่มที่ `disabled` ไม่ยิง event เลย (ทั้งเบราว์เซอร์และ jsdom) ⇒ เทสต์เขียวเพราะไม่ได้ทดสอบอะไร
- **Context/Problem:** เทสต์ "ไอเทมที่ถูก disable ต้องไม่ยิง `@select`" ใช้ `item.click()` แล้วเขียวมาตลอด — จนเอา mutation "ถอด guard `if (item.disabled) return`" ไปวาง ปรากฏว่า **เทสต์ยังเขียว**
- **Root Cause:** HTML spec กำหนดว่าการ `click()` บน **form control ที่ disabled** ต้อง **return ทันทีโดยไม่ dispatch event** ⇒ ทั้งเบราว์เซอร์จริงและ jsdom ไม่ยิง `click` ออกมาเลย ⇒ handler ถูกเรียก **0 ครั้ง** ⇒ assertion `expect(emitted).toBeUndefined()` ผ่าน **ด้วยเหตุผลผิด** (ไม่ใช่เพราะ guard ทำงาน แต่เพราะไม่มี event ตั้งแต่แรก)
- **Correct Pattern/Solution:** ยิง event เองเพื่อข้ามข้อจำกัดของ spec — พร้อม **assert ว่าปุ่ม disabled จริง** เพื่อไม่ให้เทสต์ผ่านเพราะปุ่มบังเอิญไม่ disabled
  ```js
  expect(item).toHaveProperty('disabled', true)                  // ยืนยันสมมติฐานก่อน
  item.dispatchEvent(new MouseEvent('click', { bubbles: true }))  // ข้ามข้อจำกัดของ .click()
  await nextTick()
  expect(emitted).toBeUndefined()
  ```
- **Rule:** (1) 🔴 **การทดสอบว่า "guard ทำงาน" ต้องทำให้ event ไปถึง guard ให้ได้ก่อน** — ถ้า UI บล็อกไม่ให้ event เกิดแต่แรก เทสต์นั้นพิสูจน์ guard ไม่ได้เลย (2) เมื่อ mutation "ถอด guard" **ไม่ถูกจับ** ให้สงสัยก่อนว่า **event ไม่เคยไปถึงโค้ดนั้น** (3) เทสต์ที่ assert "ไม่เกิดอะไรขึ้น" ต้องพิสูจน์ด้วยว่าสภาพตั้งต้นเอื้อให้เกิดได้
- **Tests:** `RowActionMenu.spec.ts` → เคส "ไอเทมที่ disabled …" (dispatchEvent + assert `disabled` attribute + assert class `cursor-not-allowed`)
- **Date Added:** 2026-09-15

### 🧭 Safari (macOS) ไม่ย้ายโฟกัสมาที่ `<button>` เมื่อคลิกด้วยเมาส์ — อย่าผูก `Escape` กับ "โฟกัสอยู่ที่ปุ่ม"
- **Context/Problem:** ระหว่างแก้บั๊ก "ลูกศรของทั้งหน้าถูกเมนูยึด" จึงเพิ่ม `if (!ownsFocus()) return;` ไว้ต้น `onKeydown` **ครอบทุกคีย์** ⇒ เทสต์ 4 ตัวล้มทันทีเพราะหลังคลิกด้วยเมาส์ `document.activeElement` เป็น `<body>` ⇒ พอไล่ดูจริงพบว่าถ้าปล่อยไว้ **ผู้ใช้ Safari จะกด Esc แล้วเมนูไม่ปิดเลย**
- **Root Cause:** Safari บน macOS **ไม่ย้าย focus ไปที่ปุ่มเมื่อคลิกด้วยเมาส์** (ต่างจาก Chrome/Firefox) ⇒ `ownsFocus()` เป็น false แม้ผู้ใช้เพิ่งคลิกปุ่มนั้นเอง · ในทางกลับกัน **การยึดลูกศรคือบั๊กจริง** ที่ต้องเช็คโฟกัส ⇒ **สองคีย์นี้ต้องการเงื่อนไขคนละแบบ การใช้ guard ตัวเดียวกันครอบทั้งคู่จึงผิด**
- **Correct Pattern/Solution:** แยกเงื่อนไขตาม "คีย์นี้เป็นของใคร":
  - `Tab` / `Escape` ⇒ **ไม่มีเงื่อนไข** (เมนูที่เปิดอยู่มีฉากหลังคลุมทั้งหน้า = overlay บนสุด ⇒ Esc ที่ไหนก็ควรปิด)
  - `ArrowUp` / `ArrowDown` ⇒ **ต้องมี** `ownsFocus()` (ไม่งั้นไป `preventDefault()` ลูกศรของทั้งหน้าและกระชากโฟกัสจาก `<select>` ของตัวกรองเข้ามา)
  ข้อสังเกตจากเทสต์: jsdom **ก็ไม่ย้ายโฟกัสให้เช่นกัน** ⇒ เทสต์เส้นทางลูกศรต้อง `triggerEl().focus()` เอง
- **Rule:** (1) 🔴 **ห้ามใช้ guard "โฟกัสอยู่กับเราไหม" กับปุ่มที่เปิด overlay** — Safari จะพังเงียบ (2) ก่อนผูก logic กับ `document.activeElement` ให้ถามว่า "เบราว์เซอร์อื่นย้ายโฟกัสให้เหมือนกันไหม" (3) เมื่อเทสต์ล้มพร้อมกันหลายตัว ให้สงสัยว่า **สมมติฐานของเทสต์กับของเบราว์เซอร์ไม่ตรงกัน** ไม่ใช่รีบแก้เทสต์ให้ผ่าน
- **Date Added:** 2026-09-15

### ✂️ เมนู `position: absolute` ใช้ไม่ได้กับตารางที่ `overflow-hidden` + `overflow-x-auto` — ต้อง Teleport ไป `body` + `fixed`
- **Context/Problem:** ต้องซ่อนปุ่ม "ยกเลิกรายการ" (ทำลายข้อมูล) ไว้ในเมนูจุด 3 จุดกลางแถวตาราง แต่ DESIGN.md §5 **บังคับ** ให้ทุกตารางครอบ `page-card hidden overflow-hidden lg:block` และมี `overflow-x-auto` ⇒ เมนูที่วาง `absolute` ในเซลล์จะ **ถูกตัดหายทั้งแผงโดยไม่มี error ใด ๆ** (แย่กว่านั้น: ปุ่มยังกดได้ แต่แผงที่เปิดมาไม่ปรากฏ ⇒ ดูเหมือน "กดแล้วไม่มีอะไรเกิดขึ้น")
- **Root Cause:** `overflow: hidden/auto` สร้าง **clipping context** ให้ descendant ที่ `position: absolute` ทุกตัวที่ไม่มี containing block อยู่ข้างนอก · จะแก้ด้วย `z-index` ไม่ได้เลย (ไม่ใช่เรื่อง stacking) · และใน jsdom **มองไม่เห็นบั๊กนี้เลย** เพราะ jsdom ไม่ทำ layout/clipping
- **Correct Pattern/Solution:** `<Teleport to="body">` + `position: fixed` แล้วคำนวณพิกัดจาก `getBoundingClientRect()` ของปุ่มเอง + **ปิดเมื่อ scroll (capture) และ resize** (เพราะ `fixed` ไม่ขยับตามพ่อ ต้องปิดทิ้งแทน) — เป็นท่าเดียวกับ `MainLayout.vue` ⇒ **ท่า Teleport นี้คือ recipe ของ repo**
  ⚠️ ต้องมี **ฉากหลัง (backdrop) ที่มี z-index** ด้วย ไม่งั้นองค์ประกอบอื่นบนหน้า (header แบบ sticky) จะอยู่เหนือฉาก ⇒ คลิกนอกครั้งแรกไปโดนอย่างอื่นแทนที่จะปิดเมนู
  ⚠️ ทางเลือกที่มีอยู่ใน repo: `StudentList.vue:303` แก้ด้วยการ **ถอด `overflow-hidden` ออก** จาก `.page-card` ของตัวเอง — ใช้ได้กับหน้าที่ตารางไม่ต้องเลื่อนแนวนอนเท่านั้น
- **Rule:** (1) 🔴 **ห้ามวางเมนู/ดรอปดาวน์แบบ `absolute` ในตารางที่ครอบ `overflow-hidden`** (2) เทสต์ jsdom **พิสูจน์ clipping ไม่ได้** ⇒ อย่างน้อยต้อง assert ว่าแผงถูก teleport ออกนอกพ่อที่ clip (`host.contains(menu) === false`) และเป็น `fixed` แบบ **โทเคนทั้งคำ** (`classList.contains('fixed')` — `toContain('fixed')` ผ่านได้กับ `bg-fixed`!) (3) คอมโพเนนต์ที่ `fixed` ต้องผูก `scroll`(capture)/`resize` เพื่อปิดตัวเอง และ **ถอด listener ตอน unmount เทียบ `(type, fn, capture)`** ไม่ใช่เทียบชื่อ
- **Tests:** `RowActionMenu.spec.ts` → `createClippingHost()` + เคส "แผงหลุดออกจากพ่อที่ overflow-hidden" · เคสปิดเมื่อ scroll/resize · เคส listener cleanup เทียบ triple
- **Date Added:** 2026-09-15

### 🎨 Tailwind arbitrary value ที่มี `calc()` ต้องใส่ `_` แทนเว้นวรรค ไม่งั้นถูกทิ้งเงียบ ๆ
- **Context/Problem:** เขียน `max-h-[calc(100vh-1.5rem)]` เพื่อจำกัดความสูงเมนู ⇒ **ไม่มี error ไม่มี warning** แต่ CSS ไม่ถูกสร้าง ⇒ เพดานความสูงไม่มีผลจริง (เมนูยาวเกินจอล้น และไอเทมท้าย ๆ กดไม่ได้ — ซึ่งเป็นบั๊กที่เพดานนี้ตั้งใจกันไว้พอดี)
- **Root Cause:** Tailwind ตัดคำใน arbitrary value ด้วย **ช่องว่าง** ⇒ `calc(100vh-1.5rem)` ที่ไม่มีช่องว่างรอบ `-` ไม่ใช่ `calc()` ที่ถูกต้องตาม CSS ⇒ declaration ทั้งเส้นถูก **drop เงียบ ๆ** · ต้องเขียนช่องว่างเป็น `_` ซึ่ง Tailwind แปลงกลับให้
- **Correct Pattern/Solution:** `max-h-[calc(100vh_-_1.5rem)]` · เช่นเดียวกันกับ `grid-cols-[repeat(3,_minmax(0,_1fr))]`
- **Rule:** (1) arbitrary value ที่มี `calc()`/ฟังก์ชันหลายอาร์กิวเมนต์ ต้องใช้ `_` แทนเว้นวรรคทุกจุด (2) คลาสที่ Tailwind "ทิ้งเงียบ" ต้องมี **เทสต์ที่ assert ว่าคลาสนั้นติดอยู่จริง** — เทสต์จะไม่จับ "CSS ไม่ถูกสร้าง" แต่จะจับ "คลาสหายไปจาก template" (3) อาการ "ใส่คลาสแล้วไม่มีผล" ให้สงสัยว่า Tailwind ไม่รู้จักคลาสนั้นก่อนสงสัย CSS อื่น
- **Tests:** `RowActionMenu.spec.ts` → assert `max-h-[calc(100vh_-_1.5rem)]` และ `overflow-y-auto`
- **Date Added:** 2026-09-15

### 🗡️ ฆ่า mutation harness กลางคัน = ไฟล์ที่กำลัง mutate ค้างอยู่ในสภาพพัง และ **กู้ไม่ได้ถ้ายังไม่ commit**
- **Context/Problem:** หยุดสคริปต์ mutation ด้วย `TaskStop` ระหว่างรัน ⇒ `RowActionMenu.vue` (ไฟล์ใหม่ ยังไม่ถูก commit) **ค้างอยู่ในสภาพ mutated** — `:style="panelStyle"` กลายเป็น `:style="{ top: '0px', left: '0px' }"` · handler `SIGINT`/`SIGTERM` ที่เขียนไว้ **ไม่ได้ทำงาน** เพราะ process ถูกฆ่าก่อนถึงจังหวะ ⇒ **ไม่เหลือต้นฉบับที่ไหนเลย** (untracked file ⇒ `git checkout` กู้ไม่ได้) กู้กลับได้เพราะบังเอิญเทียบ anchor แล้วเห็นว่าผิดอยู่บรรทัดเดียว
- **Root Cause:** สคริปต์ mutation **ต้องแก้ไฟล์จริงโดยธรรมชาติ** ⇒ มีช่วงเวลาที่ working tree อยู่ในสภาพพังเสมอ · การพึ่ง `finally`/signal handler ครอบคลุมไม่ได้ทุกวิธีที่ process ตาย (SIGKILL, การฆ่า process group, เครื่องดับ) · และความเสี่ยงนี้ **สูงสุดกับไฟล์ใหม่ที่ยังไม่ commit** ซึ่งเป็นกรณีปกติของงานที่กำลังทำอยู่
- **Correct Pattern/Solution:** (1) **สำรองต้นฉบับออกไปนอก repo ก่อนเริ่ม** (`os.tmpdir()`) แล้วพิมพ์ path ให้เห็น (2) คืนไฟล์ใน `finally` **ต่อ iteration** (ไม่ใช่แค่ท้ายสคริปต์) ⇒ ช่วงที่ไฟล์พังสั้นลงเหลือเฉพาะระหว่างรันเทสต์ (3) ตรวจว่าคืนแล้วจริงด้วยการเทียบ anchor ทุกตัวก่อนรันรอบถัดไป
  ```js
  const BACKUP = resolve(tmpdir(), '_RowActionMenu.original.vue')
  writeFileSync(BACKUP, original, 'utf8')
  // …ในลูป:
  writeFileSync(COMPONENT, mutated, 'utf8')
  let result
  try { result = runSpec() } finally { restore() }   // ← คืนทันที
  ```
- **Rule:** (1) 🔴 เครื่องมือที่แก้ไฟล์ต้นฉบับ **ต้องสำรองออกนอก repo เสมอ** ถ้าไฟล์นั้นยังไม่ถูก commit (2) อย่าพึ่ง signal handler อย่างเดียว — `finally` ต่อ iteration คือด่านที่เชื่อถือได้กว่า (3) ถ้าไฟล์ค้าง mutated ให้ **เทียบ anchor** เพื่อหาว่าผิดบรรทัดไหน แทนการเขียนใหม่ทั้งไฟล์ — และถ้ากู้ไม่ได้จริง **ต้องบอกผู้ใช้ตรง ๆ ว่าไฟล์เสีย** ไม่ใช่รายงานว่างานเสร็จ
- **Tests:** `_mutation_row_action_menu.mjs` (บรรทัด `BACKUP` + `finally { restore() }`)
- **Date Added:** 2026-09-15

### 🧱 คอลัมน์ที่เพิ่มทีหลังต้อง ALTER และ **index ของมันต้องอยู่ในบล็อก ALTER ด้วย** — `CREATE TABLE IF NOT EXISTS` เป็น no-op บน DB ที่ deploy แล้ว
- **Context/Problem:** งาน F5 เพิ่ม `finance_receipts.batch_id` พร้อม index และ FK คู่ ถ้าเขียนทั้งหมดไว้ในบล็อก `CREATE TABLE IF NOT EXISTS finance_receipts` (ที่บรรทัด ~415) โค้ดจะ**ผ่านเทสต์ทุกตัว** เพราะ `conftest.py` สร้าง DB ใหม่เอี่ยมจาก `init_db` ⇒ บล็อกนั้นรันจริง **แต่พังทั้งระบบบน DB ที่ deploy F3 ไปแล้ว** ซึ่งเป็น DB จริงเพียงตัวเดียวที่มีข้อมูลผู้ใช้
- **Root Cause:** `CREATE TABLE IF NOT EXISTS` **ไม่ทำอะไรเลยถ้าตารางมีอยู่** ⇒ ทั้งคอลัมน์/index/FK ในบล็อกนั้นถูกข้ามเงียบ ๆ · และถ้าย้าย index ไปไว้ "ท้ายบล็อก CREATE TABLE" ก็ยังพังอยู่ดี เพราะบน DB เก่าบล็อกนั้นรัน **ก่อน** บล็อก Extra Alterations เสมอ ⇒ ได้ `column "batch_id" does not exist` **ตอนบูต** = ทุก replica บูตไม่ขึ้น (ตารางใหม่ไม่มีความเสี่ยงนี้ เพราะ `CREATE TABLE` สร้างคอลัมน์กับ index ให้ในคำสั่งเดียวกัน)
- **Correct Pattern/Solution:** แยก 3 คำสั่ง เรียงแบบนี้เท่านั้น (`backend/core/init_db.py:749-771`) — และ **คอมเมนต์กำกับว่าทำไม index ต้องอยู่ตรงนี้** ไม่งั้นคนถัดไปจะ "จัดระเบียบ" ย้ายมันกลับไป:
  ```python
  await conn.execute("ALTER TABLE finance_receipts ADD COLUMN IF NOT EXISTS batch_id INTEGER;")
  await conn.execute(  # ← หลัง ADD COLUMN เสมอ
      "CREATE INDEX IF NOT EXISTS idx_finance_receipts_batch"
      " ON finance_receipts(batch_id) WHERE batch_id IS NOT NULL AND deleted_at IS NULL;")
  await conn.execute("ALTER TABLE ... DROP CONSTRAINT IF EXISTS fk_...;")
  await conn.execute("ALTER TABLE ... ADD CONSTRAINT fk_... FOREIGN KEY ...;")
  ```
  `DROP CONSTRAINT IF EXISTS` + `ADD` มีช่วงแข่งกันข้าม replica (ยอมรับได้เมื่อคอลัมน์เพิ่งถูกเพิ่มด้วยค่า NULL ทั้งหมด ⇒ validate ผ่านทันที ไม่มีทางล้มเพราะข้อมูลเก่า และ replica ที่แพ้แค่ fail ตอนบูตแล้วเข้ามาใหม่)
- **Rule:** (1) 🔴 **ตารางที่มีอยู่ก่อนหน้า ⇒ ห้ามพึ่ง `CREATE TABLE IF NOT EXISTS` ให้เพิ่มอะไรให้** ต้องมี ALTER ทุกครั้ง (2) **index ของคอลัมน์ที่เพิ่ง ALTER ต้องอยู่ในบล็อก ALTER หลัง ADD COLUMN** — ไม่ใช่ใน CREATE TABLE (3) เทสต์ที่สร้าง DB ใหม่ **มองไม่เห็นกับดักนี้เลย** ⇒ ต้องยิง DDL กับ DB ที่มีข้อมูลเดิมจริงด้วย (ขั้นตอนตรวจในแผน F5 ข้อ 5) (4) ก่อน "จัดระเบียบ" DDL ให้ย้ายที่ ต้องอ่านคอมเมนต์ที่อธิบายลำดับก่อน
- **Tests:** `tests/test_finance_receipt_batches.py` (ทั้งไฟล์รันบน DB ที่ `init_db` สร้าง) + การยิง `init_db` ซ้ำกับ DB ที่มีข้อมูลเดิม
- **Date Added:** 2026-09-15

### 🔢 `COUNT(*) OVER (PARTITION BY …)` โกหกเมื่อมี `WHERE` กรองสมาชิกออก — "ขนาดชุด" ต้องมาจากคำขอที่สอง
- **Context/Problem:** ต้องแสดง "แสดง 12 จาก 20 ใบ" ในทะเบียนเอกสาร (`batch_size` = ขนาด**ทั้งชุด**, `visible count` = ที่รอดตัวกรอง) ทางที่สั้นที่สุดคือ window function ในคำขอเดิม ⇒ **ผ่านเทสต์ทุกตัวที่กรองไม่ตัดสมาชิกออก** แต่พอผู้ใช้กรองช่วงวันที่ (หรือปิด `include_voided`) ตัวเลขจะกลายเป็น "ขนาดของส่วนที่เห็น" ⇒ ป้ายบนจอบอกว่า "แสดง 20 จาก 20 ใบ" ทั้งที่ในชุดมี 20 และเห็นแค่ 3 = **คำโกหกที่ผู้ใช้ตรวจไม่ได้** (ผู้ใช้ไม่มีทางรู้ว่ามีใบอื่นซ่อนอยู่)
- **Root Cause:** window function คำนวณ **หลัง** `WHERE` ⇒ มันเห็นเฉพาะแถวที่รอดตัวกรอง ไม่เคยเห็นสมาชิกที่ถูกตัดออก · ตัวกรองเป็นการตัดสินใจของ**หน้าจอ** ส่วนขนาดชุดเป็น**ข้อเท็จจริงของข้อมูล** — สองอย่างนี้ต้องมาจากคนละคำขอ
- **Correct Pattern/Solution:** คำขอที่สองที่ **ไม่มีตัวกรองของหน้าจอ** นับจากทั้งชุด (`receipt_batches.py:_load_batch_counts`):
  ```sql
  SELECT batch_id,
         COUNT(*) FILTER (WHERE deleted_at IS NULL AND status = 'active') AS active_cnt,
         COUNT(*) FILTER (WHERE deleted_at IS NOT NULL OR status <> 'active') AS voided_cnt
  FROM finance_receipts WHERE room_id = $1 AND batch_id = ANY($2::int[]) GROUP BY batch_id
  ```
  ⇒ `batch_size = active_cnt + voided_cnt` · **ใบที่ถูกยกเลิกยังนับเป็นสมาชิกชุด** (ชุดคือบันทึกว่า "ออกพร้อมกัน" การถอดสมาชิก = เขียนประวัติใหม่ และชื่อ "20 ใบ" จะกลายเป็นคำโกหก) ⇒ `batch_voided_count` ทำให้หน้าจอบอกความจริงได้
- **Rule:** (1) 🔴 **ห้ามใช้ window function นับ "ขนาดของทั้งกลุ่ม" ในคำขอที่มีตัวกรองของหน้าจอ** — มันนับเฉพาะส่วนที่เหลือ (2) ตัวเลขที่ผู้ใช้ใช้ตัดสินใจ ต้องแยก "ของจริง" กับ "ที่เห็น" ให้ชัด และบอกทั้งคู่ (3) เก็บค่าที่ผู้ใช้เห็นเป็น**ค่าที่คำนวณจาก backend** ไม่ใช่ `items.length` ฝั่งจอ — ฝั่งจอเห็นน้อยกว่าเสมอเมื่อมีตัวกรอง
- **Tests:** `tests/test_finance_receipt_batches.py::test_true_batch_size_survives_the_date_filter` (ชุด 3 ใบคนละเดือน → กรองเดือนเดียว → `batch_size == 3` แต่ได้ 1 แถว) · mutation M4/M5 พิสูจน์ว่ามีฟัน
- **Date Added:** 2026-09-15

### 🔗 FK คู่ `(child_id, room_id)` + MATCH SIMPLE = กันเอกสารข้ามห้องที่ระดับ DB และ **ห้าม `ON DELETE SET NULL` เด็ดขาด**
- **Context/Problem:** "ชุดเอกสาร" ต้องกันไม่ให้ใบเสร็จของห้อง A ไปอยู่ในชุดของห้อง B — การเช็คใน service อย่างเดียวพลาดได้ทุกเมื่อที่มีคนเพิ่มเส้นทางเขียนใหม่ · แต่จะใส่ FK ธรรมดา (`batch_id REFERENCES ...`) ก็กันข้ามห้องไม่ได้ เพราะ FK ไม่รู้จัก `room_id`
- **Root Cause / ทางออก:** FK คู่ `FOREIGN KEY (batch_id, room_id) REFERENCES finance_receipt_batches(id, room_id)` บังคับว่า **คู่ (ชุด, ห้อง) ต้องมีอยู่จริง** ⇒ ย้ายใบข้ามห้อง = FK violation ตั้งแต่ที่ DB · ต้องมี `UNIQUE (id, room_id)` บนตารางปลายทาง (แม้ `id` เป็น PK แล้วก็ตาม — FK ต้องการ unique constraint บน**คู่คอลัมน์ที่อ้าง**) · และ **MATCH SIMPLE (ค่าเริ่มต้น)** = ถ้าคอลัมน์ใดเป็น NULL ให้ **ข้ามการตรวจทั้งแถว** ซึ่งเป็นพฤติกรรมที่ต้องการพอดี: เอกสารที่ยังไม่ถูกจัดชุด (`batch_id IS NULL`) ผ่านได้
  🔴 **`ON DELETE SET NULL` ใช้ไม่ได้กับ FK คู่** — Postgres จะพยายามตั้ง **ทุกคอลัมน์ใน FK เป็น NULL** รวม `room_id` ซึ่ง `NOT NULL` ⇒ ลบชุดจะ error ⇒ **"ยุบชุด" จึงต้องเป็น `UPDATE finance_receipts SET batch_id = NULL` ที่เขียนเองใน service** (ซึ่งตรงกับความต้องการอยู่แล้ว: ยุบชุดห้ามแตะเอกสาร)
- **Correct Pattern/Solution:**
  ```sql
  CONSTRAINT uq_receipt_batch_id_room UNIQUE (id, room_id),   -- เป้าของ FK คู่
  ...
  CONSTRAINT fk_receipts_batch_same_room FOREIGN KEY (batch_id, room_id)
      REFERENCES finance_receipt_batches(id, room_id)         -- ไม่มี ON DELETE
  ```
- **Rule:** (1) 🔴 **`ON DELETE SET NULL` บน FK คู่ = ระเบิดเวลา** (มันจะล้างคอลัมน์ที่เป็น NOT NULL ด้วย) (2) FK คู่ต้องมี `UNIQUE` บนคู่คอลัมน์ปลายทางเสมอ (3) MATCH SIMPLE คือสิ่งที่ทำให้ "ยังไม่จัดชุด" ผ่านได้ฟรี — **อย่าไปใส่ `MATCH FULL`** เพื่อ "เข้มขึ้น" เพราะจะบังคับให้ทุกใบต้องมีชุด (4) composite FK กันได้เฉพาะตอน**เขียน** `batch_id` — การอ่านยังต้องมี `WHERE room_id = $1` ของตัวเอง (ดู `_load_batch_row`)
- **Tests:** `tests/test_finance_receipt_batches.py::test_create_batch_rejects_receipt_of_another_room` + `::test_batch_is_scoped_to_the_room` · mutation M9 พิสูจน์ว่าด่านนี้มีฟัน
- **Date Added:** 2026-09-15

### 🧪 `noUncheckedIndexedAccess` ทำให้ **ไฟล์เทสต์** type-check ไม่ผ่านที่ `arr[0]` — ใช้ helper ที่ throw แทน `!`
- **Context/Problem:** เขียน `utils/__tests__/receiptGroups.spec.ts` ผ่าน vitest ทุกตัว (19 passed) แต่ `npm run type-check` ล้ม **39 error** ในไฟล์เดียว โดยไม่มี error ใน `receiptGroups.ts` หรือ `ReceiptList.vue` เลย
- **Root Cause:** `tsconfig.app.json` เปิด `noUncheckedIndexedAccess: true` และ **`vue-tsc --build` ครอบไฟล์ `__tests__/*.spec.ts` ด้วย** ⇒ `result.groups[0]` มีชนิด `T | undefined` ส่งต่อให้ฟังก์ชันที่รับ `T` ไม่ได้ · ที่ร้ายกว่าคือ **re-index ซ้ำ defeats narrowing**: `rows[1].kind === 'batch' && rows[1].items` — `rows[1]` ตัวที่สองถูกอ่านใหม่ ⇒ ชนิดกลับไปเป็น union เดิม ⇒ ได้ `Property 'items' does not exist on type 'ReceiptSoloRow<...>'` · เทสต์เดิมในโปรเจกต์รอดมาได้เพราะ index อยู่แต่ใน `expect(...)` ซึ่งรับ `unknown` ได้
- **Correct Pattern/Solution:** helper ที่ **โยน error พร้อมบอก index** (ไม่ใช่ `!` ซึ่งปิดปาก compiler โดยไม่บอกอะไรเมื่อสมมติฐานผิด):
  ```ts
  const at = <T>(arr: readonly T[], i: number): T => {
    const value = arr[i];
    if (value === undefined) throw new Error(`คาดว่ามีสมาชิกที่ index ${i} แต่มีแค่ ${arr.length} ตัว`);
    return value;
  };
  // แล้วเขียน: const group = at(result.groups, 0);
  // และสำหรับ narrowing: const row = at(rows, 1); if (row.kind !== 'batch') throw ...; row.items
  ```
  ⇒ ได้ทั้ง type ที่แคบลง (ผูกกับ **ตัวแปรตัวเดียว**) และข้อความที่บอกว่าอะไรผิด
- **Rule:** (1) 🔴 **ไฟล์เทสต์ก็ถูกตรวจชนิด** — "vitest เขียว" ไม่ได้แปลว่า `type-check` ผ่าน ต้องรันทั้งคู่ (2) **ห้ามใช้ `!` ในเทสต์** — ถ้าสมมติฐานผิดจะได้ `undefined is not a function` ลอย ๆ แทนที่จะรู้ว่าองค์ประกอบไหนหาย (3) narrowing ต้องผูกกับ **ตัวแปร** เสมอ (`const row = at(...)`) ไม่ใช่ index ซ้ำ (4) `npm run type-check` เป็นด่านที่ต้องรันก่อน `npm run build` เสมอในงาน frontend
- **Tests:** `frontend/src/utils/__tests__/receiptGroups.spec.ts` (helper `at()` ใช้ทั้งไฟล์)
- **Date Added:** 2026-09-15

### 🗡️ (เสริม) mutation harness ภาษา Python ก็ต้องสำรอง **ไฟล์ที่ยังไม่ commit** ออกนอก repo — และงาน F5 mutate ไฟล์ใหม่ทั้งไฟล์
- **Context/Problem:** บทเรียนก่อนหน้าสอนเรื่องนี้กับ harness ฝั่ง JS (`_mutation_row_action_menu.mjs`) แต่ `_mutation_credits.py` ซึ่งเป็นแบบอย่างของฝั่ง Python **ไม่มีการสำรอง** — มันอ่านต้นฉบับเข้า memory แล้วเขียนคืนใน `finally` เท่านั้น ⇒ ถ้า process ถูกฆ่า (SIGKILL/ปิดเครื่อง) ต้นฉบับหายถาวร · งาน F5 mutate `services/finance/receipt_batches.py` ซึ่ง **เป็นไฟล์ใหม่ที่ยังไม่ commit** ⇒ `git checkout` กู้ไม่ได้เลย
- **Root Cause:** การพึ่ง `finally` ครอบคลุมได้แค่เส้นทางที่ process ยังได้รัน Python ต่อ — ไม่ครอบ SIGKILL, การฆ่า process group, หรือเครื่องดับ · ความเสี่ยงสูงสุดคือ **ไฟล์ใหม่ที่ยังไม่ commit** ซึ่งเป็นสภาพปกติของงานที่กำลังทำ
- **Correct Pattern/Solution:** ก่อนเริ่มรัน harness ให้คัดลอกไฟล์ที่จะถูก mutate ไปไว้นอก repo เสมอ (ทำแล้วในงานนี้: `/tmp/f5_backup/` พร้อม `md5sum` ไว้เทียบ) และถ้าจำเป็นต้องกู้ ให้ **diff กับสำเนา** เพื่อดูว่าค้าง mutant ตัวไหน แทนการเขียนใหม่ทั้งไฟล์
- **Rule:** (1) 🔴 **ก่อนรัน mutation harness ทุกครั้ง ต้องสำรองไฟล์ที่จะถูกแก้ไปนอก repo** ถ้าไฟล์นั้นยังไม่ commit (2) เก็บ `md5sum` ไว้เทียบ (3) ถ้าไฟล์ค้าง mutated และกู้ไม่ได้ **ต้องบอกผู้ใช้ตรง ๆ ว่าไฟล์เสีย** ไม่ใช่รายงานว่างานเสร็จ
  ⚠️ **ภาคปฏิบัติที่พลาดจริงในงาน F5:** สำรอง **หลังจาก** harness เริ่มรันไปแล้ว ⇒ สำเนาที่ได้คือ **ตัว mutant** ไม่ใช่ต้นฉบับ (จับได้เพราะ `diff` สำรอง↔ไฟล์จริง เหลือ "บรรทัดที่หายไป 1 บรรทัด" = รูปร่างของ mutant M2 พอดี) ⇒ **ต้องสำรองก่อนสั่งรัน** และเมื่อต้องการตรวจว่า "ไฟล์จริงสะอาดไหม" **อย่าใช้สำเนาเป็นหลักฐาน** ให้ใช้ `grep -rn "MUTANT"` + ตรวจว่า target string ของ mutant ทุกตัวยังอยู่ครบ (สคริปต์ที่รันจบโดยไม่มี `STALE`/`AMBIG` คือหลักฐานว่าไฟล์ถูกคืนครบ)
- **Tests:** — (เป็นขั้นตอนปฏิบัติ ไม่ใช่เทสต์)
- **Date Added:** 2026-09-15

### 🧪 mutation harness ที่ตัดสินผลจาก **exit code ของคำสั่งที่มี pipe** = ตาบอดทั้งรอบ — และ "ผลบวกลวง" มีสองโหมดตรงข้ามกัน
- **Context/Problem:** `_mutation_auto_issue_receipts.py` (งาน F5/PR-2) ให้ผล **สองรอบที่ขัดกันเอง**: รอบแรก "จับได้ 5/5" · รอบที่สอง (หลังแก้ harness) "รอด 0/5" ⇒ อย่างน้อยหนึ่งรอบต้องผิด · จุดตัดสินคือการ **รัน mutant เดียวซ้ำด้วยมือ** แล้วดู output ดิบ:
  ```
  --- grep ใน container ---
  375:                    if True:  # MUTANT          ← mutant ไปถึง process ที่เทสต์จริง
  --- pytest ---
  FAILED tests/test_finance_http.py::test_batch_confirm_payments_opt_out_issue_receipts
  1 failed in 5.05s                                ← M1 ถูกจับจริง ⇒ รอบที่สองตาบอด
  ```
- **Root Cause:** คำสั่งรันเทสต์ลงท้ายด้วย `... 2>&1 | tail -25` ⇒ **`sh` เป็น dash และ exit code ของ pipeline คือของคำสั่งสุดท้าย (`tail`) ไม่ใช่ของ pytest** ⇒ `proc.returncode` เป็น **0 เสมอ** ⇒ ทุก mutant ถูกอ่านเป็น "เทสต์ผ่าน" แล้วถอยไปรันทั้งไฟล์ก็เป็น 0 อีก ⇒ รายงาน "รอด (ไม่มีเทสต์จับ)" **ทุกตัว** · และ dash **ไม่มี `PIPESTATUS`** ให้กู้ ⇒ พิสูจน์ด้วยสองบรรทัด: `sh -c "false | tail -1"` → **0** · `sh -c "false"` → **1**
  🔴 **พบซ้ำในของที่ merge ไปแล้ว — และโหมดนั้นอันตรายกว่ามาก:** `_mutation_receipt_batches.py` (PR-1 · merge แล้ว) กับ `_mutation_credits.py` มี pipe **ตัวเดียวกัน** แต่ **เขียนผลลัพธ์กลับด้าน** — ทั้งคู่ `return proc.returncode == 0, tail` แล้วเอา member แรกไปใช้เป็น **`caught_by`** ⇒ `returncode` ที่ถูก pin เป็น 0 ⇒ "จับได้" ทุกตัว ⇒ **รายงาน CATCH 100% เสมอ** และสาขา "ถอยไปรันทั้งไฟล์" ก็ **ไม่มีวันทำงาน** (dead code ไปด้วย)
  ⇒ PR-1 รายงาน **"จับได้ 9/9"** · **"ถูกจับ 7/7 · รอด 0"** · **"จับได้ 4/4 · รอด 0"** = ตัวเลข 100% ที่ **ถูกรับประกันทางคณิตศาสตร์ตั้งแต่ก่อนรัน mutant ตัวแรก** ไม่ใช่ผลของการทดสอบ — และมัน merge ผ่านโดยไม่มีใครเอ๊ะ เพราะ "เขียวเต็ม" อ่านเหมือนความสำเร็จ
  ```
  --- ยืนยันกับเวอร์ชันที่ merge แล้ว (HEAD) ---
  $ git show HEAD:backend/tests/_mutation_receipt_batches.py | grep -nE 'tail -25|return proc.returncode'
  35:           "-p no:cacheprovider -q --no-header -x {targets} 2>&1 | tail -25"]
  160:    return proc.returncode == 0, tail
  ```
  ⚠️ **root cause เดียวกันให้ผลตรงข้ามกันได้ ขึ้นกับว่า caller ตั้งชื่อ boolean ว่าอะไร** — harness ของ PR-2 ตั้งว่า `passed`/`state` ⇒ 0 อ่านเป็น "ผ่าน" ⇒ **SURVIVE ทั้งรอบ** (ผิดจนดูออก จึงถูกจับได้) · harness ของ PR-1 ตั้งว่า `caught_by` ⇒ 0 อ่านเป็น "จับได้" ⇒ **CATCH ทั้งรอบ** (ผิดจนดูไม่ออก) ⇒ **โหมดอันตรายที่สุดคือ "CATCH ทั้งรอบ" ไม่ใช่ "SURVIVE ทั้งรอบ"** เพราะ SURVIVE ทั้งรอบมีคนสงสัยและไปตรวจ แต่ CATCH ทั้งรอบถูกใช้เป็น *หลักฐานยืนยันว่าเทสต์แข็ง* แล้วปิดงาน
  💡 **สัญญาณเตือนที่เชื่อได้กว่า exit code:** "ผลออกมาสมบูรณ์แบบ 100% ตั้งแต่รอบแรก" ⇒ ให้ **สงสัย harness ก่อนภูมิใจในเทสต์**
- **Correct Pattern/Solution:** สามด่าน ต้องผ่านครบทั้งสามจึงจะออกเสียง:
  1. **ตัด pipe ทิ้ง** — `subprocess.run(capture_output=True, text=True)` เก็บ stdout ครบอยู่แล้ว ⇒ ให้ **Python** ตัด tail เอง (`splitlines()[-30:]`) ไม่ใช่ `tail` ใน shell
  2. **แยกสามสถานะ** และรับเฉพาะ exit 1 เป็น "ล้มจริง":
  ```python
  # pytest: 0 = ผ่านหมด · 1 = มีเทสต์ล้ม · 2 = ถูกขัดจังหวะ · 3 = internal error
  #         4 = ใช้ flag ผิด · 5 = ไม่เก็บเทสต์เลย   ⇒ รับเฉพาะ 1
  if not PYTEST_SUMMARY_RE.search(out):   # `\b\d+ (?:passed|failed)\b`
      return "infra", f"exit={rc} · ไม่พบบรรทัดสรุปของ pytest\n{tail}"
  if rc == 0:  return "pass",  tail
  if rc == 1:  return "fail",  tail
  return "infra", f"exit={rc}\n{tail}"         # ← สถานะที่สาม ไม่นับเป็น "จับได้"
  ```
     ด่านที่ 3 นี้คือ **"หลักฐานว่า pytest ผลิตบรรทัดสรุปเอง"** ⇒ กัน `pip install` สำเร็จที่เป็น exit 0, `no tests ran` (exit 5), `ERROR: not found` (exit 4) และ collection error ทุกแบบ · จงใจ **ไม่** รับ `N error` เป็น "ล้ม" เพราะ collection error ไม่ใช่เทสต์ล้ม ⇒ ด่านนี้พลาดแล้ว **ล้มดัง** (ทุกตัวกลายเป็น INFRA) ไม่มีทางพลาดเงียบ
  3. **คืนไฟล์เมื่อถูกฆ่า** — `finally` ไม่รันเมื่อถูก SIGTERM ⇒ ติด `signal.signal(SIGTERM, … sys.exit(130))` + ด่าน pre-flight ที่ปฏิเสธการเริ่มถ้าไฟล์ตั้งต้นมี marker ของ mutant ค้าง (ไม่งั้นรอบถัดไปจะอ่านไฟล์ที่พังเป็น "pristine" แล้ว md5 self-check **ผ่านทั้งที่ baseline เสีย**)
- **Rule:** (1) 🔴 **exit code ของคำสั่งที่มี pipe คือของ pipe ไม่ใช่ของโปรแกรม** — ห้ามใช้ตัดสินผลอะไรทั้งสิ้น และ **shell ต้องเป็น POSIX sh เสมอในบริบทนี้ ⇒ ไม่มี `PIPESTATUS`** (2) 🔴 **เมื่อสองรอบให้ผลขัดกัน ห้ามเลือกข้าง ห้ามเฉลี่ย** — ให้รัน **หนึ่งหน่วยซ้ำด้วยมือ** แล้วอ่าน output ดิบ (ถูกกว่าการเถียงกัน 1 นาที) (3) 🔎 **ต้องพิสูจน์ว่า mutation ไปถึง process ที่เทสต์จริง** (`grep` + `md5sum` **ใน container**) ไม่งั้น "รอด" กับ "ไม่ได้ใส่ mutant" แยกกันไม่ออก (4) **ผลบวกลวงมีสองโหมด และโหมด "CATCH ทั้งรอบ" อันตรายกว่า** เพราะ "รอดทั้งรอบ" มีคนสงสัยแล้วไปตรวจ แต่ "CATCH ทั้งรอบ" ถูกใช้เป็น **หลักฐานว่าเทสต์แข็งแล้วปิดงาน** ⇒ ผลสมบูรณ์แบบ 100% ตั้งแต่รอบแรก = สงสัย **ตัวตัดสินผล** ก่อน และเมื่อแก้ harness ตัวหนึ่งแล้ว ให้ `grep -rn '| tail' backend/tests/ bot_discord/ frontend/` หา harness ตัวอื่นที่พกบั๊กเดียวกัน (เจอ 2 ตัวในงานนี้) (5) **เก็บ tail ทุก mutant** แม้จะผ่าน — เป็นหลักฐานเดียวที่ทำให้ตรวจย้อนหลังได้ (6) เครื่องมือที่ "พังแล้วรายงานว่าสำเร็จ" อันตรายกว่าเครื่องมือที่พังเฉย ๆ ⇒ ทุก harness ต้องมี guard ที่พิสูจน์ว่าตัวเองทำงาน
- **Tests:** `backend/tests/_mutation_auto_issue_receipts.py::run_pytest` (ฟังก์ชันคืน 3 สถานะ) · **แก้ตามกันแล้วในงานนี้**: `_mutation_receipt_batches.py` และ `_mutation_credits.py` (ตัด pipe + 3 สถานะ + summary gate + pre-flight `MUTANT` + `signal` handler) — `_mutation_jsonb_meta.py` ไม่มีบั๊กนี้ (ไม่ pipe และอ่านบรรทัดสรุป)
- **Date Added:** 2026-09-15

### 🚦 ด่านที่ **เทียบเท่า** (ถอดออกแล้วสถานะ DB เหมือนเดิมเป๊ะ) ต้องมี **"ข้อความ"** เป็น observable — ไม่งั้นเทสต์จับไม่ได้เลย
- **Context/Problem:** `_assert_receipt_seq_budget` (ด่านล่วงหน้าของเลขเอกสารใน `batch_confirm_payments`) ยิงก่อนเข้าลูปเพื่อให้ครูได้ 400 ที่บอกว่า "ต้องใช้ N เลข แต่เหลือ M — ยังไม่มีรายการใดถูกบันทึก" · แต่ **ถอดด่านนี้ออกก็ยังได้ 400 เหมือนเดิม** เพราะด่านจริงใน `_issue_one` (`seq > RECEIPT_SEQ_MAX`) ยังอยู่ และ transaction ทั้งก้อน rollback เหมือนกัน ⇒ สถานะ DB สุดท้าย **เท่ากันทุกตาราง** ⇒ เทสต์ที่ตรวจแต่ DB จับ mutant นี้ไม่ได้ **ไม่มีทางเลย**
- **Root Cause:** สิ่งที่ด่านนี้ผลิตเพิ่มขึ้นมาไม่ใช่ "สถานะ" แต่เป็น **"คุณภาพของข้อความที่มนุษย์อ่านตอนถือเงินสดอยู่หน้าห้อง"** — การตรวจระดับ DB มองไม่เห็นความต่างชนิดนี้โดยธรรมชาติ ไม่ใช่เพราะเทสต์อ่อน
- **Correct Pattern/Solution:** ยอมรับว่าด่านนี้เป็น **UX gate ไม่ใช่ security gate** (เขียนบอกไว้ใน docstring ตรง ๆ) แล้ว **ล็อกข้อความของมันเป็นสัญญา** ด้วยเทสต์ที่แยกของตัวเอง:
  ```python
  assert "(ต้องใช้ 3 เลข แต่เหลือ 1 เลข)" in detail     # ตัวเลขที่ขาด — มีแต่ด่านนี้ที่รู้
  assert "ยังไม่มีรายการใดถูกบันทึก" in detail          # คำสัญญาที่ต้องเป็นความจริง
  ```
  ⇒ mutant M3 ถูกจับ **เพราะข้อความ** ซึ่งเป็น observable เดียวที่มีแต่โค้ดนั้นผลิต
- **Rule:** (1) 🔎 ก่อนสรุปว่า "mutant รอด = เทสต์หลอกตัวเอง" ให้ถามก่อนว่า **mutant นั้นเปลี่ยน observable ที่เทสต์เอื้อมถึงได้จริงไหม** — ถ้าไม่เปลี่ยน = equivalent mutant ไม่ใช่ความผิดของเทสต์ (2) ถ้า **ต้องการ** ให้ด่านที่เทียบเท่าถูกจับ ต้อง **สร้าง observable ที่มีแต่โค้ดนั้นผลิต** (ข้อความ · รหัสข้อผิดพลาด · ฟิลด์เฉพาะ) — **ห้าม**ไปเติม assertion บนสถานะที่เท่ากันอยู่แล้ว (3) ด่าน UX ที่ "ซ้ำซ้อน" กับด่านจริงไม่ใช่โค้ดขยะ — มันเปลี่ยน **สิ่งที่มนุษย์เห็นในวินาทีที่ตัดสินใจ** ซึ่งเป็นคุณค่าเดียวที่มันมี ⇒ ต้องมีเทสต์คุม**ข้อความ** ไม่ใช่คุมสถานะ (4) 🔴 ตัวเลขในข้อความ (เช่น "ต้องใช้ 3 เลข") ต้องคำนวณจากของจริง ไม่ใช่ค่าคงที่ — เทสต์ที่ล็อกข้อความจะจับได้ทันทีถ้ามีคน hardcode
- **Tests:** `tests/test_finance_http.py::test_batch_confirm_payments_seq_budget_precheck_names_the_shortfall` (เทสต์นี้เกิดมาเพื่อ mutant M3 โดยเฉพาะ) · เทียบกับ `::test_batch_confirm_payments_seq_overflow_does_not_take_money` ที่คุม **สถานะ DB** ของเส้นทางเดียวกัน
- **Date Added:** 2026-09-15

### 🔁 ตัวนับที่เพิ่มเข้ามา "เผื่อไว้" ในเส้นทางที่ทุก iteration สร้าง transaction ใหม่ = สาขาที่ **ไม่มีทางเข้า**
- **Context/Problem:** ตอนออกใบเสร็จทุกรายการใน `batch_confirm_payments` มีตัวนับ `reused` และสาขา `new_ids` (เฉพาะใบที่ออกใหม่จริง เอาไปจัดชุด) — ดูเหมือนเป็นสาขาที่ต้องมีเทสต์คุม · แต่ในเส้นทางนี้ **ทุก iteration ของลูปเรียก `_confirm_single_payment` ซึ่ง `INSERT INTO finance_transactions ... RETURNING id` ใหม่เสมอ** ⇒ `trans_id` ไม่เคยซ้ำ ⇒ `_find_existing(student_payment_id, legacy_transaction_id, 'receipt')` **ไม่มีทาง match** ⇒ `reused` เป็น 0 ตลอดกาลในเส้นทางนี้
- **Root Cause:** `_issue_one` เป็นฟังก์ชันกลางที่ถูกเรียกจากหลายเส้นทาง (บางเส้นทาง reuse ได้จริง เช่นออกซ้ำจากทะเบียน) ⇒ สาขา `reused` **จำเป็นสำหรับผู้เรียกอื่น** แต่ **ตายในเส้นทางนี้** · การอ่านโค้ดแค่ `_issue_one` จึงสรุปผิดได้ทั้งสองทาง (คิดว่าเทสต์คุมอยู่ / คิดว่าโค้ดตาย)
- **Correct Pattern/Solution:** พิสูจน์ด้วยการอ่าน **ผู้เรียก** ไม่ใช่ตัวฟังก์ชันกลาง (`collections.py:159` = `INSERT ... RETURNING id` ไม่มีสาขา update) แล้ว **เขียนความจริงลงคอมเมนต์** แทนการเขียนเทสต์ที่แกล้งทำเป็นคุมสาขานั้น:
  ```python
  if out["reused"]:
      reused += 1
  else:
      new_ids.append(out["receipt"]["id"])
  # (คอมเมนต์ต้องบอกว่า: เส้นทางนี้ trans_id ใหม่ทุกใบ ⇒ reused = 0 เสมอ)
  ```
- **Rule:** (1) 🔴 **ก่อนเขียนเทสต์ที่อ้างว่าคุมสาขาหนึ่ง ให้พิสูจน์ก่อนว่าสาขานั้นเข้าถึงได้จากเส้นทางที่กำลังทดสอบ** — เทสต์ที่พิสูจน์ไม่ได้จะกลายเป็นความเชื่อว่ามีคนเฝ้าอยู่ทั้งที่ไม่มี (2) ตัวนับ/สาขาที่ "เผื่อไว้" ต้องมีคอมเมนต์บอกว่า **ตอนนี้ไม่มีทางเข้า และทำไม** (3) อย่าลบสาขาทิ้งเพื่อความสะอาด — มันเป็นสัญญาของฟังก์ชันกลางที่ผู้เรียกอื่นพึ่ง (4) `M5 (ปล่อย trans_id = None)` ถูกพิสูจน์ว่าเป็น equivalent mutant **ด้วยเหตุผลเดียวกัน**: `_resolve_event` ไม่ระบุ id จะคืน "งวดล่าสุด" ซึ่งคืองวดที่เพิ่งสร้าง ⇒ ผลเท่ากัน — ยืนยันแล้วทั้งด้วยการอ่านโค้ดและการรัน harness (EQUIV)
- **Tests:** `tests/test_finance_http.py::test_batch_confirm_payments_issues_one_receipt_per_bill` (assert `reused_count == 0` ทุกกรณี) · `_mutation_auto_issue_receipts.py` M5 = EQUIV (รอดตามคาด)
- **Date Added:** 2026-09-15

### 🕳️ ด่านล่วงหน้าที่ "ดักก่อน" ทำให้เทสต์ atomicity ที่เคยมีฟัน **กลายเป็นเทสต์เปล่า** โดยไม่มีใครรู้
- **Context/Problem:** `test_batch_confirm_payments_seq_overflow_does_not_take_money` ถูกเขียนขึ้นเป็น **"เทสต์ที่มีค่าที่สุดของงานนี้"** เพราะมันพิสูจน์ว่า "ได้ทั้งเงินและใบเสร็จ หรือไม่ได้ทั้งคู่" · แต่ mutant M2 (ย้ายการออกใบเสร็จไป **หลัง `conn.transaction()`**) **รอดทั้งไฟล์ — 53 passed** ⇒ เทสต์นั้นไม่ได้พิสูจน์ atomicity อย่างที่คิด
- **Root Cause:** เทสต์นั้นแยกแยะได้ **เพราะ** การออกใบเสร็จล้ม (เลขเต็ม) — แต่พอเพิ่มด่านล่วงหน้า `_assert_receipt_seq_budget` ที่ **ยิงก่อนเข้าลูป** (ก่อนเงินถูกแตะแม้แต่บาทเดียว) เคส "เลขเต็ม" จึงถูกล้มด้วยด่านนั้นเสมอ **ไม่ว่า** การออกใบเสร็จจริงจะอยู่ในหรือนอกธุรกรรม ⇒ เงื่อนไขที่เทสต์ใช้แยกแยะถูก **กลืนไปโดยด่านใหม่** และเทสต์ก็ยังเขียวอยู่เหมือนเดิมทุกประการ — **การเพิ่มด่านทำให้เทสต์อ่อนลงโดยไม่มีสัญญาณใด ๆ**
- **Correct Pattern/Solution:** เพื่อทดสอบ atomicity ต้องให้ความล้มเหลวเกิด **หลัง** การเขียนครั้งแรก ⇒ ใช้ **fault injection**:
  ```python
  real = ReceiptsMixin._issue_one
  calls = {"n": 0}
  async def flaky(*a, **kw):
      calls["n"] += 1
      if calls["n"] == 2:
          raise ValueError("จำลอง: ออกใบเสร็จใบที่ 2 ไม่สำเร็จ")  # ValueError ⇒ router แปลเป็น 400
      return await real(*a, **kw)
  monkeypatch.setattr(ReceiptsMixin, "_issue_one", flaky)
  ...
  assert resp.status_code == 400
  assert calls["n"] == 2      # 🔑 พิสูจน์ว่าความล้มเหลว "เกิดจริง" ที่ใบที่ 2
  # แล้ว deep verify: บิลยัง pending · balance เท่าเดิม · 0 transactions ·
  #                    0 receipts (ใบที่ 1 ต้องถูก rollback ด้วย) · last_seq ไม่ถูกกิน
  ```
  ⇒ หลังเพิ่มเทสต์นี้ M2 กลายเป็น CATCH ทันที (ก่อนหน้า: SURVIVE ทั้งไฟล์)
- **Rule:** (1) 🔴 **ทุกครั้งที่เพิ่มด่านที่ยิง "เร็วขึ้น" ให้ถามว่าเทสต์เดิมตัวไหนเคยใช้เงื่อนไขที่ด่านใหม่ดักไว้เป็นตัวแยกแยะ** — ด่านใหม่จะกลืนพลังของเทสต์นั้นเงียบ ๆ (2) การทดสอบ atomicity ต้องให้ failure เกิด **หลัง** write แรกสำเร็จ ไม่งั้นเทสต์พิสูจน์แค่ "ด่านล่วงหน้าทำงาน" (3) **ต้อง assert ว่าความล้มเหลวที่ฉีดเข้าไปเกิดขึ้นจริง** (`calls["n"] == 2`) ไม่งั้นเทสต์อาจเขียวเพราะฉีดไม่ติด (4) ใช้ exception ชนิดที่ router map เป็น 4xx ที่รู้จัก (เช่น `ValueError` → 400) ไม่ใช่ปล่อยเป็น 500 ซึ่ง `TestClient` จะโยนกลับและกลบความหมาย (5) 🧬 **mutant ที่ "รอด" คือของขวัญ** — มันชี้จุดที่เทสต์ให้ความมั่นใจเกินจริง ถ้าปิดช่องได้ให้ปิด **ก่อน** merge ไม่ใช่รายงานแล้วผ่านไป
- **Tests:** `tests/test_finance_http.py::test_batch_confirm_payments_receipt_failure_takes_no_money` (เทสต์นี้เกิดมาเพื่อ M2 โดยเฉพาะ) · `_mutation_auto_issue_receipts.py` M2 = CATCH (ก่อนหน้า = SURVIVE)
- **Date Added:** 2026-09-15

### 🔑 "เพิ่ม route ที่ข้ามการตรวจสมาชิก" — ความเสี่ยงไม่ได้อยู่ที่ route ใหม่ แต่อยู่ที่ route เก่าที่ **ไม่มีเทสต์คุมสัญญา**
- **Context/Problem:** F5/PR-3 ต้องให้บอท (ซึ่งไม่ผูกกับ `users` เลย) ดึง PDF ใบเสร็จไปแนบใน Discord ⇒ ต้องมี route ที่ **ข้าม `require_member`** ได้ · งานนี้เลือกใช้ `dependencies=[Depends(get_current_user_or_bot)]` แล้วส่ง `user_id=None` ลง service เฉพาะสาขาที่ `is_bot_system is True` · **แต่รีโปมี auth dependency สองตัวที่สัญญาต่างกัน** และเทสต์เดิม **ไม่มีตัวไหน** ล็อกว่า route PDF เก่าต้องปฏิเสธบอทระบบ:
  | dependency | principal ที่เป็นบอทแต่ไม่มีใน `users` | principal ที่มีใน `users` แต่ไม่ใช่สมาชิก |
  |---|---|---|
  | `get_current_user` | **404** ("ไม่พบบัญชีผู้ใช้ที่ผูกกับ Discord ID นี้") | ผ่าน auth → 403 ที่ `require_member` |
  | `get_current_user_or_bot` | **ผ่าน** (`user_id=None, is_bot_system=True`) | ผ่าน auth → 403 ที่ `require_member` |
  ⇒ ถ้ามีคน "ลดความซ้ำซ้อน" ด้วยการสลับ dependency ของ route เก่าเป็นตัวใหม่ **จะไม่มีเทสต์ตัวใดล้มเลย** และประตูหลังก็เปิดโดยไม่มีสัญญาณ
- **Root Cause:** การทดสอบเชิงพฤติกรรมผูกกับ **สิ่งที่ route ทำ** ไม่ได้ผูกกับ **สิ่งที่ route ต้องไม่ทำ** · "บอทระบบยิง route นี้ต้องได้ 404" เป็นสัญญาที่มีตัวตนจริง แต่ไม่มี observable ใดในเทสต์เดิมผลิตมันออกมา ⇒ ช่องว่างนี้จะถูกเปิดโดย refactor ที่ดูบริสุทธิ์
- **Correct Pattern/Solution:** เขียน **เทสต์แฝด** ประกบกันเสมอเมื่อเพิ่มทางที่ข้ามด่าน: ตัวหนึ่งพิสูจน์ว่า **ทางใหม่เปิด** อีกตัวพิสูจน์ว่า **ทางเก่ายังปิด** — และตัวหลังต้องยิงด้วย principal ชนิดเดียวกับที่ทางใหม่รับ (บอทระบบ) ไม่ใช่ principal ทั่วไป
  ```python
  # ทางใหม่: บอทระบบต้องได้ 200
  assert resp.status_code == 200 and resp.headers["content-type"] == "application/pdf"
  # ทางเก่า: บอทระบบต้องยังถูกปฏิเสธ (404 = ไม่พบบัญชี — ไม่ใช่ 401/403)
  assert client.get(WEB_PDF_PATH, headers=_bot_headers()).status_code == 404
  ```
  + เทสต์เชิงโครงสร้างที่ล็อก **"มีไฟล์เดียวเท่านั้นที่ถือธงข้ามด่าน"** (`test_the_membership_bypass_lives_in_exactly_one_place`) ⇒ ตรวจ **เซตของไฟล์** ไม่ใช่จำนวนบรรทัด (จำนวนบรรทัดพังทันทีที่มี refactor ที่ไม่ผิด)
  ⚠️ **อย่าล็อกด้วยจำนวนบรรทัด/`len(offenders) == 3`** — เทสต์จะกลายเป็นตัวขวาง refactor ที่ถูกต้อง แล้วคนจะไปแก้เทสต์แทนที่จะอ่านมัน
- **Rule:** (1) 🔴 **ทุกครั้งที่เพิ่ม route/สาขาที่ข้ามด่านความปลอดภัย ต้องมีเทสต์ที่พิสูจน์ว่า "ประตูที่เหลือยังปิด"** — ไม่ใช่แค่ประตูใหม่ที่เปิดได้ (2) ตัวเทสต์ต้องยิงด้วย principal **ชนิดเดียวกับที่ช่องใหม่รับ** ไม่งั้นมันพิสูจน์คนละเรื่อง (3) **404 กับ 403 ไม่ใช่เรื่องเดียวกัน**: 404 ของ `get_current_user` = "ไม่รู้จักบอทตัวนี้" ซึ่งเป็นพฤติกรรมที่ต้องการ ⇒ เขียน docstring อธิบายไว้ ไม่งั้น reviewer จะอ่านเป็นบั๊ก (4) เทสต์เชิงโครงสร้างให้ยืนยัน **เซตของไฟล์** และตัดบรรทัดคอมเมนต์ออกก่อนนับ — ไม่งั้นคอมเมนต์ในอนาคตจะทำให้เทสต์ล้มทั้งที่โค้ดถูก
- **Tests:** `backend/tests/test_finance_system_pdf.py::test_system_pdf_serves_pdf_to_unregistered_bot_principal` (ประตูใหม่) · `::test_old_web_pdf_route_still_refuses_bot_system_principal` (ประตูเก่า — **เทสต์นี้เกิดมาเพื่อเหตุผลนี้เท่านั้น**) · `::test_the_membership_bypass_lives_in_exactly_one_place` · `_mutation_system_pdf.py` M1/M2/M8 = CATCH
- **Date Added:** 2026-09-15

### 🏷️ `get_audit_context(request, {"user_id": None})` เขียน `"user_id:None"` ลง DB — ตรวจด้วย `in` ไม่ใช่ truthiness
- **Context/Problem:** ระหว่างส่ง actor ของบอทระบบเข้าชั้น audit เขียนแบบตรงไปตรงมาว่า `get_audit_context(request, user_ctx)` โดยที่ `user_ctx = {"user_id": None, "is_bot_system": True}` ⇒ audit log เก็บ `actor_identifier = "user_id:None"` ซึ่งอ่านแล้วเหมือนมีผู้ใช้ id `None` อยู่ในระบบ · ร่องรอยการเงินที่บอกผิดว่ามีคนทำ = แย่กว่าไม่มีร่องรอย
- **Root Cause:** ตัวช่วยตัดสินว่า "มี user หรือไม่" เขียนว่า
  ```python
  actor_identifier = f"user_id:{user_ctx['user_id']}" if user_ctx and "user_id" in user_ctx else ...
  ```
  ⇒ เงื่อนไขคือ **"มีคีย์ไหม"** ไม่ใช่ **"ค่ามีจริงไหม"** · `{"user_id": None}` มีคีย์ ⇒ ผ่านเงื่อนไข ⇒ f-string ประกอบ `None` ออกมาเป็นสตริง · ข้อนี้ **อ่านโค้ดผ่านตาแล้วไม่เห็น** เพราะรูปประโยคถูกต้องทุกตัวอักษร
- **Correct Pattern/Solution:** ที่จุดเรียก ให้ส่ง `None` ไปทั้งก้อนเมื่อเป็นบอทระบบ ⇒ ตัวช่วยจะตกไปใช้ `x-actor-id` ตามที่ควร
  ```python
  client_source, actor = get_audit_context(request, None if is_bot_system else user_ctx)
  ```
  แล้ว **ล็อกด้วยเทสต์ที่อ่าน DB จริง** ไม่ใช่แค่ status code:
  ```python
  assert row["user_id"] is None
  assert row["actor_identifier"] == "discord-bot:auto-attach"
  assert "None" not in (row["actor_identifier"] or "")   # ← ตัวที่จับ mutant ได้จริง
  ```
- **Rule:** (1) 🔴 **"มีคีย์" ไม่เท่ากับ "มีค่า"** — ทุกที่ที่ส่ง `dict` บางส่วนเข้าไปในโค้ดที่ตัดสินด้วย `in`/`and` ต้องทดสอบด้วยค่าจริง `None` ไม่ใช่เดาจากการอ่าน (2) audit ของเส้นทางเงินต้อง assert **ทั้ง** `user_id` และ `actor_identifier` และ **ต้องมี assertion ที่ปฏิเสธสตริง `"None"` แบบตรง ๆ** — assertion สองตัวแรกผ่านได้ทั้งที่ค่าเพี้ยน (3) เมื่อเจอว่า helper มีสัญญาที่ไม่ตรงความต้องการ ให้ **แก้ที่จุดเรียก** ไม่ใช่แก้ helper — helper มีผู้เรียกอื่นที่พึ่งพฤติกรรมเดิม
- **Tests:** `backend/tests/test_finance_system_pdf.py::test_system_pdf_audit_records_the_bot_actor` · `_mutation_system_pdf.py` M6 = CATCH
- **Date Added:** 2026-09-15

### 📄 นับ "หน้า" ในไฟล์ PDF ที่รวมจาก HTML — `'<div class="doc'` นับได้ 2 ต่อหน้า เพราะไปโดน `doc-title`
- **Context/Problem:** เทสต์ dedupe ของ PR-3 ต้องพิสูจน์ว่า "ส่งเลขซ้ำ 3 ครั้ง → ได้ 1 ใบ ไม่ใช่ 3 ใบ" วิธีที่นึกออกทันทีคือ `html.count('<div class="doc')` แล้ว assert `== 1` — **ได้ 2** ทั้งที่เทมเพลตถูกต้อง ⇒ เทสต์ล้มด้วยข้อความที่ชี้ไปผิดที่ (เหมือน dedupe พัง) ทั้งที่ dedupe ทำงานดี
- **Root Cause:** เทมเพลต (`backend/templates/finance/receipt.html`) มี **สอง** div ที่ขึ้นต้นด้วยสตริงเดียวกัน: `<div class="doc doc-break">` (ตัวคั่นหน้า, บรรทัด 116) และ `<div class="doc-title">` (บรรทัด 135) ⇒ ตัวนับของเทสต์คือ "จำนวน div ที่ขึ้นต้นด้วย doc" ไม่ใช่ "จำนวนหน้า" และทั้งสองค่าเท่ากันโดยบังเอิญเฉพาะเคส 1 หน้า
- **Correct Pattern/Solution:** ล็อก **ตัวคั่นหน้าที่มีชื่อคลาสเต็ม** แล้วบวกหนึ่ง (หน้าแรกไม่มีตัวคั่น) — และเขียนกับดักนี้ลง docstring ของ helper ทันที เพราะคนถัดไปจะนับแบบเดิมอีก
  ```python
  DOC_BREAK = '<div class="doc doc-break">'
  def _page_count(html: str) -> int:
      """นับหน้า = ตัวคั่นหน้า + 1
      ⚠️ ห้ามนับ `'<div class="doc'` — `<div class="doc-title">` ก็ขึ้นต้นด้วยสตริงนั้น
         ⇒ ใบเดียวจะนับได้ 2 ซึ่งอ่านแล้วเหมือน "มี 2 หน้า" (พลาดมาแล้วรอบหนึ่ง)"""
      return html.count(DOC_BREAK) + 1
  ```
- **Rule:** (1) 🔴 **ตัวนับต้องยึดสตริงที่ "ไม่กำกวม" ไม่ใช่คำนำหน้าที่สั้นที่สุดที่ดูเหมือนพอ** — คลาส HTML เป็นคำนำหน้าที่ซ้อนกันโดยธรรมชาติ (`doc` / `doc-break` / `doc-title`) ให้ใช้ค่าที่มีเครื่องหมายคำพูดปิดกำกับ (2) เมื่อ assertion ล้มแล้วค่าที่ได้เป็น "สองเท่าของที่คาด" ให้ **สงสัยตัวนับก่อนสงสัยโค้ดที่ถูกทดสอบ** — รูปร่างของผลลัพธ์บอกใบ้ตัวคูณ (3) เขียนกับดักที่เพิ่งเจอลง docstring ของ helper **พร้อมคำว่าเคยพลาด** — บทเรียนที่ไม่มีร่องรอยการพลาดจะถูกลบทิ้งในการ refactor ครั้งถัดไป
- **Tests:** `backend/tests/test_finance_system_pdf.py::test_system_pdf_dedupes_repeated_receipt_numbers` (assert `_page_count(html) == 1` + audit `new_values == {"receipt_nos": [...], "count": 1}`)
- **Date Added:** 2026-09-15

### 🧬 เทสต์ "ห้ามมี SQL ใน router" ต้องใช้ `ast` — `grep` จะฟ้องโค้ดที่ถูก เพราะ docstring ของไฟล์นั้น **พูดถึง** คำต้องห้าม
- **Context/Problem:** PR-3 ล็อกว่า router ใหม่ต้องอ่านอย่างเดียว 100% วิธีแรกที่คิดได้คือ `grep -c "INSERT INTO\|UPDATE " routers/finance/system.py` แล้ว assert เป็น 0 — **ใช้ไม่ได้** เพราะ docstring ของ router ไฟล์นั้นอธิบายเงื่อนไขว่าห้ามเขียน DB ⇒ มีคำว่า `INSERT`/`UPDATE` อยู่ในนั้นเพื่อ **ห้าม** ตัวเอง · ถ้าตัดบรรทัดที่ขึ้นต้นด้วย `#` ทิ้งก็ยังเหลือ docstring ⇒ เทสต์จะบังคับให้คนเขียน **ลบคำอธิบายความปลอดภัยออก** เพื่อให้เทสต์เขียว ซึ่งกลับหัวกลับหาง
  ⚠️ และช่องที่**แย่กว่า**คือ: เทสต์ที่ยิง HTTP ไม่มีทางรู้ว่า router แอบเปิด connection เขียน DB ในเส้นทางที่เทสต์ไม่ได้เรียก
- **Root Cause:** `grep` มองไม่เห็นความต่างระหว่าง **สตริงที่รันจริง** กับ **ข้อความที่ใช้สื่อสารกับมนุษย์** · และการตรวจ "ไฟล์นี้แตะ DB ไหม" เป็นคำถามเชิงโครงสร้าง ไม่ใช่เชิงพฤติกรรม ⇒ เครื่องมือเชิงข้อความตอบไม่ได้ทั้งสองทาง (ฟ้องเกิน + พลาด)
- **Correct Pattern/Solution:** เดิน AST แล้วดูแค่ **string literal ที่รันได้** — ตัด docstring ออกด้วยการเทียบกับ `ast.get_docstring` ของทุก node ที่มี พร้อม **assert ชนิดที่สอง**: ทั้งไฟล์ต้องไม่มี **การเรียก** เมธอดที่แตะ DB เลย (นี่คือช่องที่การ grep หาสตริง `INSERT` มองไม่เห็นเด็ดขาด)
  ```python
  docstrings = {n.body[0].value.value for n in ast.walk(tree)
                if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and n.body and isinstance(n.body[0], ast.Expr)
                and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str)}
  literals = [n.value for n in ast.walk(tree)
              if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value not in docstrings]
  assert not [s for s in literals if re.search(r"\b(INSERT|UPDATE|DELETE)\b", s, re.I)]
  assert not [n for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Attribute)
              and n.func.attr in {"execute", "fetch", "fetchrow", "fetchval", "executemany"}]
  ```
  ⇒ mutant M7 (แอบยัด `UPDATE finance_receipts` เข้า router) **ถูกจับทันที** ทั้งที่เป็น hole ที่เทสต์พฤติกรรมมองไม่เห็น — พิสูจน์ว่าเทสต์นี้มีฟันจริง ไม่ใช่พิธีกรรม
- **Rule:** (1) 🔴 **คำถามเชิงโครงสร้าง ("ไฟล์นี้แตะ DB ไหม" / "มีกี่ประตูหลัง") ต้องตอบด้วย `ast` ไม่ใช่ `grep`** — และต้อง **แยก docstring ออกจากสตริงที่รัน** เพราะไฟล์ที่เขียนกฎความปลอดภัยไว้มักมีคำต้องห้ามอยู่ในตัว (2) เทสต์โครงสร้างต้องมี **การเรียกเมธอด** เป็นด่านที่สอง ไม่ใช่แค่หาสตริง — สตริงหาง่ายและถูกหลบง่าย (3) 🧬 **เทสต์ที่เป็น "พิธีกรรม" จะไม่มีวันถูกจับได้ว่าหลอกตัวเอง** ⇒ ต้องมี mutant ที่เล็งเทสต์นั้นโดยตรง (M7) ไม่ใช่หวังว่าจะมีตัวอื่นจับให้ (4) การ grep ซอร์สในเทสต์ต้องรันบน **AST/บรรทัดโค้ด** เสมอ ถ้าจำเป็นต้อง grep จริง ให้ตัดบรรทัดคอมเมนต์ **และ** docstring ออกก่อน
- **Tests:** `backend/tests/test_finance_system_pdf.py::test_system_pdf_router_contains_no_database_access` · `_mutation_system_pdf.py` M7 = CATCH
- **Date Added:** 2026-09-15

### ⏱️ ใส่ `asyncio.create_task` ให้ลูปฟัง Redis = เปลี่ยนสัญญาของ **ทั้งระบบ** ไม่ใช่แค่จุดที่แก้
- **Context/Problem:** `cogs/redis_listener.py` เดิมเป็นลูป **sequential** — อ่าน event จาก Redis แล้ว `await` งานทั้งหมด · งานแนบ PDF ต้องยิง Gotenberg ซึ่งตั้ง timeout ไว้ 60 วิ (ฝั่ง Gotenberg เอง 120 วิ) ⇒ ถ้า await ตรง ๆ การแจ้งเตือนอื่น **ทั้งระบบ** จะหยุดรอ 60–120 วินาที · งานนี้จึงห่อเฉพาะเคสที่มี `receipt_nos` ด้วย `asyncio.create_task` + semaphore
- **Root Cause:** ลูปนี้เป็น **จุดคอขวดเดียวของทุกการแจ้งเตือน** — ใครก็ตามที่เพิ่มงานช้าเข้าไปในเส้นทางนี้ ยืดเวลาของ **ทุกฟีเจอร์** ไม่ใช่แค่ของตัวเอง · และการเพิ่ม concurrency ให้ลูปที่เดิม sequential เป็นการ **เปลี่ยนสัญญาที่คนอื่นพึ่งอยู่โดยไม่รู้ตัว** (เช่น ลำดับการส่งข้อความ, การที่ event ถัดไปไม่เริ่มก่อนตัวก่อนหน้าจบ)
- **Correct Pattern/Solution:** เมื่อจำเป็นต้องทำ ให้ทำแบบ **แคบที่สุดและมีร่องรอย**:
  - ห่อเฉพาะ **สาขาที่ต้องช้า** (`data.get("receipt_nos")`) ไม่ใช่ทั้งลูป ⇒ เส้นทางเดิม (บิลเดียว) ยัง sequential เหมือนเดิมเป๊ะ
  - มี **semaphore** กันงานค้างสะสม และ **เก็บ reference ของ task** ไว้ (task ที่ไม่มีใครอ้างถึงอาจถูก GC ทิ้งกลางทาง)
  - เขียน **ทำไม** ไว้ที่จุดนั้น ไม่ใช่แค่ **อะไร** — และใส่ใน checklist ของ reviewer ว่าการเปลี่ยน concurrency ต้องถูกมองเห็น
  - ล็อกด้วยเทสต์ที่พิสูจน์ "ไม่ await" ไม่ใช่เทสต์ที่พิสูจน์ "ทำงานถูก" — เคสที่ต้องพิสูจน์คือ **ไม่บล็อก** ซึ่งเป็น observable คนละตัวกับผลลัพธ์
- **Rule:** (1) 🔴 **ก่อนเพิ่มงานที่อาจช้าลงในลูป sequential ให้ถามก่อนว่า "ลูปนี้เป็นคอขวดร่วมของใครบ้าง"** — ถ้าเป็นของทั้งระบบ การ await คือการทำให้ฟีเจอร์อื่นพังเพราะฟีเจอร์เรา (2) การเปลี่ยน concurrency model ต้องมี **คอมเมนต์ + เทสต์ที่ยืนยันพฤติกรรมใหม่** และ mutant ที่ย้อนกลับไป await ต้อง **ถูกจับ** (BM4) (3) จำกัดขอบเขตให้แคบที่สุด: เปิด concurrency เฉพาะสาขาที่ต้องการ ไม่ใช่ทั้งลูป (4) semaphore + เก็บ task reference เป็นของบังคับ ไม่ใช่ของประดับ
- **Tests:** `bot_discord/tests/test_pdf_attach.py::ProcessEventConcurrencyTest::test_payment_with_receipts_is_not_awaited_inline` · `_mutation_pdf_attach.py` BM4 = CATCH
- **Date Added:** 2026-09-15
- **📌 ต่อยอด (F6/PR-6, 2026-09-16):** 🔴 **เพดาน 60 วิ / 9 MB / semaphore 2 ช่อง ถูกย้ายจาก "เส้นทางที่พบยาก" มาอยู่บน "เส้นทางที่ยิงทุกครั้ง"**
  - เดิมมีแค่เคลียร์หนี้เป็นชุดที่ออกใบเสร็จอัตโนมัติ ⇒ เกิดไม่กี่ครั้งต่อวัน · ตอนนี้ **ทุก** การบันทึกรายจ่าย/รายรับ ที่ออกใบสำคัญจ่าย/ใบรับเงิน จะ trigger การดึง Gotenberg
  - ⇒ (ก) **คิวใน `_pdf_semaphore` จะยาวขึ้นจริง** — 2 ช่องคือเพดานที่ตั้งไว้ตอนที่งานหายาก ถ้าพบว่าข้อความการเงินมาช้า ให้ ++ ค่านี้ก่อนไปสงสัย Gotenberg (ข) **อัตราที่ "แนบไม่ได้" จะสูงขึ้นตามปริมาณ** ⇒ ข้อความ "แนบไม่ได้" จะไม่ใช่เหตุการณ์หายากอีกต่อไป (ค) กติกาเดิมยังต้องคง: **ไฟล์แนบพัง = ข้อความต้องออก** — ห้ามให้ความถี่ที่สูงขึ้นเปลี่ยนกติกานี้
  - 📌 การขยายขอบเขตของเส้นทางที่ใช้ฟังก์ชันร่วม **ต้องถูกอ่านเป็น "งานใหม่"** ไม่ใช่ "เปิดสวิตช์" — เพราะมันเปลี่ยนภาระของทรัพยากรที่แชร์กัน (semaphore · Gotenberg · timeout budget) โดยที่โค้ดดูเหมือนเดิม
  - ⚠️ และ **จุด publish ต้องอยู่หลัง commit ของ transaction** (`add_transaction`) เสมอ — ไม่งั้นบอทอาจขอ PDF ด้วยเลขที่ยังไม่ commit ⇒ 404 ⇒ ไม่มีไฟล์ (ความล้มเหลวที่กลืนกับ "Gotenberg ล่ม" จนแยกไม่ออก)
  - **Tests:** `_mutation_pdf_attach.py` BM7 = CATCH

### 🐳 เทสต์ฝั่งบอท: image ของบอท **ไม่มี pytest** ⇒ ใช้ stdlib `unittest` ใน image เดิม ไม่ต้องสร้าง image ใหม่
- **Context/Problem:** ฝั่ง backend รันเทสต์ด้วย `docker-compose.test.yml` + Postgres แต่ฝั่งบอทไม่มีโครงนั้นเลย · และ `bot_discord` ก็ไม่มี `tests/` มาก่อน · ทางเลือกที่ดูสะอาดคือสร้าง test image / เพิ่ม pytest เข้า requirements ซึ่งแตะ image ที่ deploy จริงเพื่อประโยชน์ของเทสต์เท่านั้น
- **Root Cause:** image ของบอทเป็น **production image** (python:3.12-slim + aiohttp + discord.py + redis) — ไม่มีและไม่ควรมี pytest · แต่เทสต์ชุดนี้ **ไม่ต้องใช้ Postgres และไม่ต้องใช้ Discord จริง** (mock ทั้งคู่) ⇒ ความต้องการของเทสต์ไม่ได้บังคับให้ต้องมีเครื่องมือเพิ่มเลย
- **Correct Pattern/Solution:** รัน stdlib `unittest` **ใน image เดิม** ด้วย volume mount ⇒ ไม่ต้อง build อะไรใหม่ ไม่แตะ image ที่ deploy
  ```bash
  docker run --rm -v "$PWD/bot_discord:/app:z" -w /app \
      classroom-classroom-bot:latest python -m unittest tests.test_pdf_attach -v
  ```
  ⇒ และใน harness ให้ใช้ **บรรทัดสรุปที่ unittest ผลิตเอง** (`OK` / `FAILED`) เป็นด่าน "เทสต์รันจริง" แบบเดียวกับที่ฝั่ง backend ใช้ `N passed`:
  ```python
  UNITTEST_SUMMARY_RE = re.compile(r"^(?:OK|FAILED)\b", re.MULTILINE)
  ```
  ⚠️ **ต้องเป็น `^` + `MULTILINE`** ไม่ใช่ `in` — คำว่า `OK` โผล่ในข้อความอื่นได้ง่าย
  ⇒ ผลจริง: **BM1–BM6 = CATCH 6/6** ทั้งที่ไม่มี pytest เลย
- **Rule:** (1) 🔴 **อย่าเพิ่ม dependency เข้า production image เพื่อประโยชน์ของเทสต์** — ถ้าเทสต์ไม่ต้องใช้ DB/เครือข่าย ให้ใช้ stdlib runner ใน image เดิม (2) ฝั่งบอทไม่มีตู้ Postgres ให้แย่งกัน ⇒ harness ฝั่งบอท **รันพร้อมกับฝั่ง backend ได้** ต่างจาก `_mutation_*.py` ฝั่ง backend ที่ต้องรันทีละตัว (3) ด่าน "เทสต์รันจริง" ของ unittest คือ `^(OK|FAILED)` ที่ต้นบรรทัด — ไม่ใช่การเช็คคำว่า `OK` แบบ substring (4) ทุก harness ต้องมีด่านนี้ ไม่งั้น container/import ที่พังจะถูกอ่านเป็น "mutant ถูกจับ" ซึ่งเป็นผลบวกลวงที่อันตรายที่สุด
- **Tests:** `bot_discord/tests/_mutation_pdf_attach.py::run_unittest` · `bot_discord/tests/__init__.py` (มีคำอธิบายเหตุผลเดียวกันกำกับ)
- **Date Added:** 2026-09-15

### ⚠️ `pytestmark = pytest.mark.asyncio` ระดับโมดูล + เทสต์ **sync** = warning ที่ไม่มีไฟล์ไหนในรีโปเป็นแบบนั้น
- **Context/Problem:** เทสต์เชิงโครงสร้างสองตัวของ PR-3 ไม่ต้อง `await` อะไรเลย (อ่านไฟล์ + เดิน AST) ⇒ เขียนเป็น `def` ธรรมดา · ผลคือ pytest ออกรายงานว่ามี warning ทั้งที่ตัวเลขเทสต์ผ่านครบ:
  ```
  PytestWarning: The test <...> is marked with '@pytest.mark.asyncio' but it is not an async function.
  ```
- **Root Cause:** ไฟล์เทสต์ทุกไฟล์ของรีโปนี้ตั้ง `pytestmark = pytest.mark.asyncio` **ระดับโมดูล** ⇒ mark ถูกฉีดให้ **ทุก** ฟังก์ชันในไฟล์ รวมตัวที่ไม่ใช่ async · และเมื่อ `asyncio_mode` เป็น strict ตัว mark จึงเป็นคำสัญญาที่เทสต์ไม่ทำตาม
- **Correct Pattern/Solution:** เปลี่ยนเป็น `async def` (ไม่ต้องมี `await` ข้างในก็ได้) แล้วเขียนคอมเมนต์ว่าทำไม — **ดีกว่า** การไปใส่ `filterwarnings` หรือถอด mark ระดับโมดูล เพราะ:
  - การปิด warning ทั้งไฟล์จะปิดให้เทสต์ async ตัวอื่นไปด้วย = ลบสัญญาณของทั้งไฟล์
  - การถอด `pytestmark` แล้วไปใส่ mark รายตัว จะแตะเทสต์เดิมที่ไม่เกี่ยวกับงาน
  ```python
  async def test_system_pdf_router_contains_no_database_access(db_pool):
      """... (คอมเมนต์: ไฟล์นี้ตั้ง `pytestmark = pytest.mark.asyncio` ระดับโมดูล
         ⇒ เทสต์ sync ในไฟล์นี้จะได้ PytestWarning และไม่มีไฟล์ไหนในรีโปทำแบบนั้น)"""
  ```
- **Rule:** (1) 🔴 **ในไฟล์ที่มี `pytestmark` ระดับโมดูล ให้เขียนเทสต์ทุกตัวเป็น `async def` เสมอ** แม้ไม่ต้อง `await` — warning ไม่ได้ทำให้เทสต์ล้ม แต่มันกลายเป็นเสียงรบกวนที่ทำให้ warning ของจริงถูกมองข้าม (2) **ห้ามปิด warning ด้วย `filterwarnings` เมื่อต้นเหตุคือเทสต์เขียนไม่ตรงกับ mark ของไฟล์** — การปิดจะไปปิดของเทสต์ตัวอื่นด้วย (3) ก่อนสรุปว่า "สไตล์นี้โอเค" ให้ `grep` ดูว่า **ไฟล์อื่นในรีโปทำแบบเดียวกันไหม** — ถ้าไม่มีเลย ให้ถือว่านี่คือความผิดปกติที่ต้องแก้ ไม่ใช่ความหลากหลายที่ต้องยอมรับ (4) เกณฑ์ "เทสต์ผ่าน" ของงานนี้คือ **ผ่านโดยไม่มี warning** ไม่ใช่ผ่าน
- **Tests:** `backend/tests/test_finance_system_pdf.py::test_system_pdf_router_contains_no_database_access` และ `::test_the_membership_bypass_lives_in_exactly_one_place` (ทั้งคู่เป็น `async def` ที่ไม่มี `await` โดยเจตนา) · รันเต็มไฟล์: **18 passed, 0 warnings**
- **Date Added:** 2026-09-15

### 🧾 เทสต์ "ห้าม `None` ขึ้นกระดาษ" ที่เขียนว่า `">None<" not in html` **แคบเกินไป** — mutation harness จับได้ว่าเทสต์หลอกตัวเอง
- **Context/Problem:** งาน F6/PR-4 (ยุบใบเสร็จหลายใบเป็นหน้าเดียว) · ผมเขียนเทสต์กันกับดัก `format(None)` ไว้แบบนี้:
  ```python
  assert ">None<" not in html, "ห้ามมี None หลุดขึ้นกระดาษ"
  ```
  แล้วเขียน mutant ที่ให้หัวใบพิมพ์ `{{ d.receipt_no }}` ตรง ๆ (ซึ่งเป็น `None` สำหรับใบที่ถูกยุบ) · **mutant รอด** — เทสต์ทั้ง 24 ตัวในไฟล์เขียวหมด ทั้งที่กระดาษจริงมีคำว่า `เลขที่ None` บนหัวใบ
- **Root Cause:** `>None<` เป็นการเดา **บริบทของ HTML ที่ค่า None จะไปโผล่** (คือ "เป็นเนื้อหาทั้งหมดของ element") ซึ่งจริงเฉพาะกับ `<td>None</td>` แบบในตาราง · แต่เทมเพลตนี้พิมพ์ `เลขที่ {{ … }}` ⇒ ผลลัพธ์คือ `เลขที่ None</div>` ซึ่ง **ไม่มี `>` นำหน้าคำว่า None** ⇒ สตริงที่หาไม่มีทางเจอ · ที่ร้ายกว่าคือ assertion นี้ **ดูเหมือนเข้มงวด** (มี `<` `>` ครบ) จึงไม่มีใครสงสัย
- **Correct Pattern/Solution:** ค้นหาคำที่ **ไม่ควรปรากฏบนกระดาษเลย** ให้ตรง ๆ ไม่ต้องเดาแท็กของมัน:
  ```python
  assert "None" not in html, "ห้ามมีคำว่า None หลุดขึ้นกระดาษ (หัวใบ/ท้ายใบ/ช่องไหนก็ตาม)"
  assert "เลขที่ รวม 2 ฉบับ" in html, "หัวใบของใบที่ถูกยุบต้องเป็น 'รวม N ฉบับ'"
  ```
  ตัวที่สอง (**positive assertion**) สำคัญพอกัน: `"None" not in html` บอกได้แค่ว่า "ไม่ผิดแบบนี้" ส่วน `"เลขที่ รวม 2 ฉบับ"` บอกว่า "ถูกแบบนี้" — ถ้าวันหน้าคนเปลี่ยนไปพิมพ์ค่าว่างหรือ `-` ตัวแรกจับไม่ได้ ตัวที่สองจับได้
  - ✅ ตรวจก่อนว่าคำนั้นไม่ปรากฏโดยชอบธรรมในเทมเพลต: `grep -n "None" templates/finance/receipt.html` เจอแต่ในคอมเมนต์ `{# … #}` ของ Jinja ซึ่งถูกตัดทิ้งตอนเรนเดอร์ (และ CSS ใช้ `none` ตัวเล็ก) ⇒ ปลอดภัย
- **Rule:** (1) 🔴 **assertion เชิงลบต้องค้นหาคำที่ห้ามปรากฏโดยตรง ไม่ใช่เดา markup รอบ ๆ มัน** — `">None<"`, `'="None"'`, `">-<"` ล้วนเป็นกับดักชนิดเดียวกัน (2) **ทุก assertion เชิงลบต้องมี positive assertion คู่กัน** ที่บอกว่าสภาพที่ถูกต้องหน้าตาอย่างไร ไม่งั้นการลบฟีเจอร์ทิ้งก็ทำให้เทสต์เขียว (3) 🔴 **"เทสต์เขียว" ไม่ใช่หลักฐานว่ามีฟัน — ต้องมี mutant ที่ควรถูกจับแล้วรอด ถึงจะรู้** · รอบแรกจับได้ 13/14 และตัวที่รอดคือตัวที่เผยว่า assertion นี้ไร้ฟัน (4) ก่อนใช้คำใดเป็น "คำต้องห้าม" ให้ `grep` ในเทมเพลตก่อน — คำที่โผล่ในคอมเมนต์ Jinja ปลอดภัย คำที่โผล่ใน CSS/ข้อความจริงใช้ไม่ได้
- **Tests:** `backend/tests/test_finance_receipt_merge.py::test_merged_page_renders_without_a_paid_total_row` (จับ mutant หัวใบ **และ** ท้ายใบ) · `::test_unmerged_page_shows_no_trace_of_the_merge_feature` (จับ mutant ที่ทำให้ใบเดี่ยวขึ้นป้าย "รวมเอกสาร 0 ฉบับ") · harness: `backend/tests/_mutation_receipt_merge.py` — รอบสอง **M13/M15/M16/M17 จับได้ทั้ง 4**
- **Date Added:** 2026-09-15

### 🔑 การยุบเอกสารด้วย `student_id` (FK) ไม่ใช่ `issued_to_name` (สตริง snapshot) — และเหตุใด `student_id IS NULL` ต้องมีด่านของตัวเอง
- **Context/Problem:** ใบเสร็จเก็บทั้ง `student_id` (FK) และ `issued_to_name` (สตริงที่ `_display_name` ประกอบตอนออกเอกสาร) · เวลาจะยุบ "ใบของคนเดียวกัน" ให้เป็นหน้าเดียว ทั้งสองคีย์ดูใช้ได้เท่ากัน และ `issued_to_name` ดู "ตรงกว่า" เพราะเป็นชื่อที่พิมพ์อยู่บนกระดาษจริง
- **Root Cause:** `issued_to_name` เป็น **snapshot ที่มนุษย์อ่าน** ไม่ใช่ตัวตน · ในห้องเรียนจริงมีสองกรณีที่ทำให้มันชนกัน: (ก) ชื่อเล่นเปลี่ยนกลางเทอม ⇒ ใบเก่ากับใบใหม่ของ **คนเดียวกัน** ได้ชื่อไม่ตรงกัน (ข) นักเรียนสองคนในห้องเดียวกัน **ชื่อเล่นซ้ำกันได้จริง** ("ไอซ์") ⇒ ใบของ **สองคน** ได้ชื่อตรงกัน · กรณี (ข) ร้ายแรงกว่ามาก: มันรวมใบเสร็จของสองบ้านไว้บนกระดาษใบเดียว และผู้ปกครองคนหนึ่งจะถือเลขใบเสร็จของอีกบ้านไป · ส่วน `student_id = NULL` มาจาก `ON DELETE SET NULL` ⇒ ลบนักเรียนคนหนึ่งแล้วใบของคนที่ถูกลบ **ทุกคน** กลายเป็น NULL พร้อมกัน ⇒ ยุบรวมกันหมดเป็นหน้าที่ไม่มีเจ้าของ
- **Correct Pattern/Solution:**
  ```python
  def _merge_key(d):
      if d["doc_type"] not in _MERGEABLE_DOC_TYPES: return None
      if d.get("student_id") is None:               return None   # 🔴 ด่านของตัวเอง ห้ามยุบ
      return (d["student_id"], d["doc_type"], d.get("status"))
  ```
  วิธีทำให้เทสต์มีฟันจริง: **fixture ต้องตั้งใจให้ `issued_to_name` ของสองคนเหมือนกันเป๊ะ** ⇒ ถ้ามีคนเปลี่ยนคีย์ไปใช้ชื่อ mutant จะยุบสองคนรวมกันและเทสต์ล้มทันที (ถ้าปล่อยให้ชื่อต่างกันโดยธรรมชาติ เทสต์จะผ่านทั้งสองแบบ = ไม่ได้ทดสอบอะไร)
  - `status` ต้องอยู่ในคีย์เพราะแบนเนอร์ "ยกเลิก" วางไว้บนสุดของ **หน้า** ไม่ใช่บนสุดของ **บรรทัด** ⇒ ยุบปนเมื่อไรใบที่เงินถูกคืนแล้วจะอ่านเหมือนใบปกติ
  - 🚫 **`invoice` ไม่อยู่ใน `_MERGEABLE_DOC_TYPES` โดยเจตนา**: มันเป็น aggregate ต่อคนอยู่แล้ว และ `line_items` ของมันเป็น snapshot หลายบรรทัดที่มี "รวมทั้งสิ้น" ของตัวเอง ⇒ ยุบสองใบ = เอาสองช่วงเวลามาบวกกัน ได้ยอดที่ไม่ได้ค้าง ณ เวลาใดเลย
- **Rule:** (1) 🔴 **คีย์ "เอนทิตีเดียวกัน" ต้องเป็น FK ที่ DB คุมความไม่ซ้ำ ไม่ใช่สตริงที่มนุษย์อ่าน** (ชื่อ/อีเมล/เบอร์โทร ล้วนเปลี่ยนได้และซ้ำได้) (2) **คอลัมน์ที่เป็น `ON DELETE SET NULL` ต้องมีด่าน "ห้ามยุบเมื่อ NULL" เป็นการเฉพาะ** — การรวมของที่ไม่มีเจ้าของเข้าด้วยกันไม่ใช่การยุบ แต่คือการสร้างเอกสารปลอม (3) เทสต์ของ invariant ชนิดนี้ต้อง **จัด fixture ให้ค่าที่ผิดจะชนกันจริง** (ชื่อซ้ำ) ไม่งั้นเป็นเทสต์เปล่า (4) ก่อนให้ฟีเจอร์ใหม่ยุบ/รวมข้อมูล ให้ถามก่อนว่า **"ของที่ถูกรวมมีแนวคิดระดับเดียวกันจริงหรือไม่"** — `collection_amount`/`paid_total_after`/`remaining` เป็นแนวคิด **ต่อบิล** ⇒ ใบที่ยุบต้องตั้งเป็น `None` ทั้งหมดและ **ห้ามให้เทมเพลตพิมพ์มัน** (ดูบทเรียน `format(Undefined)` ด้านบน — ที่นี่คือ `format(None)` ตัวเดียวกันที่ระเบิดเป็น 500 ไม่ใช่แค่ตัวเลขเพี้ยน)
- **Tests:** `backend/tests/test_finance_receipt_merge.py::test_merge_never_crosses_students` (ชื่อซ้ำ), `::test_merge_never_groups_null_student_id`, `::test_merge_never_mixes_voided_with_active`, `::test_invoice_documents_are_never_merged`, `::test_merged_context_pins_bill_only_keys_to_none` · mutants M1/M2/M4/M8
- **Date Added:** 2026-09-15

### 📄 การยุบเอกสารเปลี่ยน **ลำดับหน้า** — ต้องล็อกด้วยเทสต์ ไม่ใช่ปล่อยเป็นพฤติกรรมบังเอิญ
- **Context/Problem:** ผู้ใช้ติ๊กใบเสร็จแบบสลับคน `[A1, B1, A2]` แล้วกดรวมไฟล์ · ผลลัพธ์คือ `A1, A2` อยู่หน้าแรก แล้ว `B1` อยู่หน้าที่สอง — **ไม่ใช่** `A1, B1, A2` ตามที่ติ๊ก แต่ก็ไม่ใช่การเรียงตามเลขที่เอกสารอย่างที่อาจกลายเป็นได้โดยบังเอิญ (ถ้าเขียน `sorted()` หรือ `groupby()` ที่เรียงมาก่อน)
- **Root Cause:** การจัดกลุ่มต้องรักษา **"ตำแหน่งที่กลุ่มปรากฏครั้งแรก"** — เอกสารที่ไม่ถูกยุบและกลุ่มที่ถูกยุบต้องแชร์ลำดับเดียวกัน ไม่ใช่ถูกดันไปคนละส่วนของไฟล์ · ถ้าไม่ตั้งใจเขียน วิธีที่ "ดูสะอาดกว่า" (เช่น `documents.sort(key=…)` หรือ iterate กลุ่มแล้วค่อยต่อท้าย) จะเรียงใหม่เงียบ ๆ ⇒ เอกสารที่ติ๊กเป็นอันดับแรกไปอยู่ท้ายไฟล์ และคนที่กำลังเทียบกระดาษกับจอจะสับสน
- **Correct Pattern/Solution:** สร้างลิสต์ `order` ที่เก็บ **"ครั้งแรกที่เจอคีย์นี้"** แล้วค่อยเติมสมาชิกเข้าถุง:
  ```python
  order, buckets = [], {}
  for d in docs:
      key = cls._merge_key(d)
      if key is None:  order.append(("doc", d)); continue
      if key not in buckets: buckets[key] = []; order.append(("group", buckets[key]))
      buckets[key].append(d)
  ```
  ⇒ ลำดับของ `order` = ลำดับที่ผู้ใช้เลือก และสมาชิกในกลุ่มเรียงตามที่ติ๊กมาด้วย
- **Rule:** (1) 🔴 **เมื่อการจัดกลุ่มมีผลต่อ "ลำดับที่ผู้ใช้เห็น" ต้องมีเทสต์ล็อกไว้ว่าลำดับนั้นคือลำดับที่ผู้ใช้ให้มา** ไม่ใช่ลำดับที่โค้ดบังเอิญผลิต (2) เอกสารที่ **ไม่** ถูกจัดกลุ่มต้องไม่ถูกดันไปรวมกันท้ายไฟล์ — มันต้องอยู่ตำแหน่งเดิมในสาย (3) ใช้ `dict` (เรียงตามการใส่คีย์ตั้งแต่ Python 3.7) หรือลิสต์คู่ อย่าใช้ `groupby()` จาก `itertools` เพราะมันบังคับว่าข้อมูลต้องเรียงตามคีย์ก่อน ⇒ ได้พฤติกรรม "เรียงใหม่" มาโดยไม่ตั้งใจ
- **Tests:** `backend/tests/test_finance_receipt_merge.py::test_grouping_preserves_the_order_the_user_selected` (mutant M9 = `sorted(order, key=…receipt_no…)` ต้องถูกจับ)
- **Date Added:** 2026-09-15

### 🖨️ ตรวจ "ใบเดี่ยวไม่เปลี่ยนแม้แต่ไบต์" ด้วย `git show HEAD:<ไฟล์>` + Jinja ตัวที่สอง — และทำไมมันเป็นได้แค่การตรวจด้วยมือ
- **Context/Problem:** ฟีเจอร์ยุบใบเสร็จแตะเทมเพลตกลางที่ **ทุก** เอกสารการเงินใช้ (`receipt.html`) · สัญญาที่ต้องรักษาคือ "เอกสารที่ไม่ถูกยุบต้องได้กระดาษเหมือนเดิมทุกไบต์" ไม่งั้นใบเสร็จที่ออกไปแล้วจะพิมพ์ซ้ำไม่ตรงกับใบที่ผู้ปกครองถืออยู่
- **Root Cause / วิธีตรวจ:** เทมเพลตเวอร์ชันก่อนหน้าอยู่ใน git ⇒ ดึงออกมาเรนเดอร์ใส่ env คนละตัวด้วย context ก้อนเดียวกัน แล้วเทียบสตริงตรง ๆ:
  ```python
  old_src = subprocess.run(["git", "show", "HEAD:backend/templates/finance/receipt.html"], …).stdout
  (Path(tmp) / "receipt.html").write_text(old_src, encoding="utf-8")
  old_tpl = jinja2.Environment(loader=jinja2.FileSystemLoader(tmp),
                               autoescape=jinja2.select_autoescape(["html"])).get_template("receipt.html")
  assert old_tpl.render(**payload) == render_receipts_html([ctx])   # ต้องเท่ากันทั้งสตริง
  ```
  ⚠️ `payload` ต้องประกอบให้ตรงกับโครงที่ `render_receipts_html` ส่งจริง (`documents`, `page_title`, `font_family`, `font_faces`) ไม่งั้น diff จะมาจากคีย์ที่ขาด ไม่ใช่จากเทมเพลต
- **Rule:** (1) ✅ **เทมเพลตที่ต้อง "ไม่เปลี่ยนพฤติกรรมของเส้นทางเดิม" ให้พิสูจน์ด้วย `git show HEAD:` เทียบสตริงเต็ม** อย่าเชื่อสายตาและอย่าเชื่อแค่ diff (2) 🔴 **แต่การเทียบแบบนี้เป็นได้แค่การตรวจด้วยมือ ห้ามใส่เป็นเทสต์ในชุด** — มันผูกกับ `git` และกับว่าคอมมิตฐานคืออะไร ซึ่ง CI ไม่รับประกัน ⇒ เทสต์อัตโนมัติให้กันที่ **พฤติกรรม** แทน: เอกสารที่ไม่ถูกยุบต้องไม่มีร่องรอยของสาขาใหม่ (`"รวมเอกสาร" not in html`) (3) เทคนิค "สอง Jinja Environment คนละ loader" ใช้ตรวจ **เทมเพลตสองเวอร์ชันพร้อมกัน** ได้ทั่วไป ไม่จำกัดแค่กรณีนี้ (4) ใช้ `{%-` / `-%}` ควบคุมช่องว่างเพื่อให้สาขาเดิมคงสภาพ **ทุกไบต์** — การเพิ่ม `{% if %}` หลายบรรทัดลงในเทมเพลตที่มีอยู่จะพา newline/indent เข้าไปในผลลัพธ์ถ้าไม่ตัด
- **Tests:** ตรวจด้วยมือด้วย `/tmp/pr4_eyeball.py` (รันบน host + Gotenberg ชั่วคราว) · เทสต์อัตโนมัติ: `::test_unmerged_page_shows_no_trace_of_the_merge_feature`, `::test_group_of_one_is_byte_identical_to_single_document` (ระดับ context)
- **Date Added:** 2026-09-15

### 🧩 `{%-` / `-%}` ใน Jinja ต้องเลือก **ด้าน** ให้ถูก — และคอมเมนต์ที่อ้างตัวปิดคอมเมนต์จะปิดตัวเองกลางคัน
- **Context/Problem:** ต้องเพิ่มสาขาใหม่ 3 จุดลงใน `templates/finance/receipt.html` โดย **สาขาเดิมของใบเดี่ยวต้องออกมาเหมือน HEAD ทุกไบต์** (สัญญาที่พิสูจน์ด้วย `git show HEAD:` — ดูหัวข้อก่อนหน้า) · รอบแรกที่เขียน ตรวจด้วยตาผ่าน diff ปกติ **ดูเหมือนไม่มีอะไรผิด** แต่พอเรนเดอร์เทียบสตริงเต็มได้ **7 จุดต่าง** ทุกจุดเป็น "บรรทัดว่างเกินมา 1 บรรทัด"
- **Root Cause:** ทุกแท็กที่ **ยืนครองบรรทัดของตัวเอง** (`{% if %}`, `{% else %}`, `{% endif %}`, `{# … #}`) จะพา `\n` + indent ของบรรทัดนั้นเข้าไปในผลลัพธ์เสมอ — Jinja ไม่ได้ "กลืน" บรรทัดของแท็กให้ · และ `{# … #}` **ยาวหลายบรรทัด** ก็ปล่อย `\n      ` ทั้งหัวและท้าย
- **วิธีแก้ (เลือกด้านให้ถูก):**
  | อยากได้ | ใช้ | ผล |
  |---|---|---|
  | แท็กกิน "บรรทัดของตัวเอง" ทั้งบรรทัด | `{%- … %}` หรือ `{%- … -%}` | ตัด `\n`+indent หน้าแท็ก (**และ** หลัง ถ้ามี `-` ท้าย) |
  | คอมเมนต์ที่ต้องคง `\n      ` **หน้า**บรรทัดถัดไปไว้ | `{# … -#}` | ตัดเฉพาะท้าย |
  | คอมเมนต์ที่ต้องคง `\n      ` **หลัง**ไว้ | `{#- … #}` | ตัดเฉพาะหัว |
  🔴 **ห้ามใช้ `{%-` กับคอมเมนต์ที่ตามหลังข้อความที่ต้องคงช่องว่างไว้** — มันจะกิน `\n      ` ที่ต้องเหลือหน้าบรรทัดถัดไป (ใบเดี่ยวเสียการขึ้นบรรทัด) · และถ้าใส่คอมเมนต์ไว้ **หลัง** `%}` บนบรรทัดเดียวกัน (`{%- if x -%}  {# … #}`) ต้องมี `-` **ท้าย** `%}` ด้วย ไม่งั้นช่องว่าง 2 ตัวนั้นเข้าผลลัพธ์เป็น "เว้นวรรคท้ายบรรทัด"
- **กับดักที่เจ็บที่สุด:** คอมเมนต์ของ Jinja ปิดที่ `#}` **ตัวแรกที่เจอ** ⇒ ถ้าเขียนอธิบายเรื่อง whitespace control แล้วพิมพ์ตัวปิดคอมเมนต์ลงไปในเนื้อความ (เช่น `` `-#}` ``) คอมเมนต์จะ **ปิดกลางคัน** แล้วที่เหลือกลายเป็น HTML จริงบนกระดาษ — **ไม่มี error ไม่มี warning** และ diff ปกติก็ยังดู "น่าจะถูก" · วิธีเขียน: **ห้ามพิมพ์ตัวเปิด/ตัวปิดคอมเมนต์ตรง ๆ ในข้อความ** ให้บรรยายเป็นคำ ("ขีดนำ + ปีกกา")
- **Rule:** (1) 🔴 **เทมเพลตที่สัญญาว่า "สาขาเดิมไม่เปลี่ยน" ต้องเทียบสตริงเต็มเท่านั้น** — `diff` แบบตาสังเกตเห็น "บรรทัดว่างเกิน" ได้ยากมากและดูไม่ออกว่ากระทบจริงหรือไม่ (2) หลังเติมแท็กทุกครั้ง ให้ **นับบรรทัดว่างก่อน/หลัง** ด้วยสตริงเทียบ ไม่ใช่ด้วยตา (3) ถ้าจำนวน mutant ของเทมเพลตอ้างข้อความที่ถูกจัดใหม่ ⇒ **`old` ของ mutant จะ STALE เงียบ ๆ** ต้องอัปเดตแล้วรันซ้ำก่อนเชื่อผล (harness มีด่าน STALE/AMBIG ไว้แล้ว — เชื่อมัน) (4) ตัวปิดคอมเมนต์/ตัวเปิดคอมเมนต์ห้ามปรากฏในเนื้อความคอมเมนต์
- **Tests:** `/tmp/pr4_eyeball.py` ข้อ ② (เทียบ full string กับ `git show HEAD:`) · ตัวจับอัตโนมัติไม่มีโดยเจตนา (ดูหัวข้อก่อนหน้า) · mutant ที่ต้องรันซ้ำหลังแก้เทมเพลต: `M12, M13, M15, M16, M17`
- **Date Added:** 2026-09-15

### 🧬 Mutant ที่ **ไม่คอมไพล์** ไม่ได้แปลว่า "จับไม่ได้" — มันแปลว่า **ไม่มีอะไรถูกทดสอบเลย** และ `infra` ก็อ่านไม่ออกว่าเป็นแบบนั้น
- **Context/Problem:** `_mutation_credits.py` ตัว M12 ("ถอด audit log ของการยกเลิกรายการ") แทนที่ **แค่ kwargs สองบรรทัด** ของคำสั่ง `await service_logger.log(...)` ด้วยสตริง `None  # MUTANT: ไม่บันทึก audit` ⇒ โค้ดที่ได้กลายเป็น
  ```python
  await service_logger.log(
      None  # MUTANT: ไม่บันทึก audit
      old_values=old_values,          # ← ไม่มีจุลภาคคั่น
  ```
  ⇒ **SyntaxError** ตอน import ⇒ `tests/conftest.py` พัง ⇒ pytest ไม่เก็บเทสต์เลย ⇒ ไม่มีบรรทัดสรุป ⇒ harness อ่านเป็น `infra`
- **Root Cause:** การแทนที่ "บางส่วนของ expression" ด้วยค่าที่ไม่ใช่ expression ที่ถูกไวยากรณ์ · harness จับได้ถูกต้องว่า "ไม่พบบรรทัดสรุป" (`PYTEST_SUMMARY_RE`) ⇒ **ไม่นับเป็น CATCH** ซึ่งถูกแล้ว — แต่ผลลัพธ์ที่ได้คือ mutant ตัวนั้น **ไม่เคยพิสูจน์อะไรมาตลอด** และรายงานว่า "infra พัง" ซึ่งอ่านคล้าย "รอบนี้เก็บข้อมูลไม่ได้" ไม่ใช่ "โค้ดบรรทัดนี้ไม่มีเทสต์คุ้มอยู่เลย"
  🔴 นี่คือ **ผลลบปลอม** (false negative) ที่อันตรายพอกับผลบวกลบปลอม — ทั้งคู่ทำให้เชื่อว่า "ตรวจแล้ว"
- **Rule:** (1) 🔴 **mutant ต้องเป็นโปรแกรมที่ถูกต้อง** — ถ้าจะลบทั้งคำสั่ง ให้แทน **ทั้งคำสั่ง** (รวมบรรทัดปิด `)`) ด้วย `pass` ไม่ใช่แทนแค่กลางคำสั่ง (2) ก่อนเพิ่ม mutant ใหม่ ให้ `python -m py_compile` ไฟล์ที่ mutate แล้วหรือไม่ก็ตรวจว่า harness รายงาน `CATCH`/`SURVIVE` ไม่ใช่ `INFRA` — `INFRA` ที่ค้างหลายรอบ = สัญญาณว่า mutant ตัวนั้นเสีย ไม่ใช่โครงสร้างพื้นฐานล่ม (3) `infra` ≠ `survive` ≠ `catch`: **`infra` ต้องถูกตามหาสาเหตุเสมอ** อย่าปล่อยผ่านเพราะ "เดี๋ยวก็ผ่าน"
- **Tests:** `backend/tests/_mutation_credits.py` M12 (แก้เป็นแทนทั้งคำสั่งด้วย `pass` แล้ว)
- **Date Added:** 2026-09-15

### 🎯 Mutant ที่วาง **ผิดตำแหน่ง** = dead code ⇒ รายงาน SURVIVE ปลอม และทำให้เข้าใจผิดว่าเทสต์อ่อน
- **Context/Problem:** `_mutation_pr5_docs.py` M8 ตั้งใจจำลอง "ลืม `json.loads`" ของ `_parse_voucher_snapshot` โดย **แทรกบรรทัดใหม่ต่อท้ายฟังก์ชัน**:
  ```python
  if isinstance(raw, str):
      return None  # MUTANT: ลืม json.loads
  return raw if isinstance(raw, dict) else None
  ```
  harness รายงาน **SURVIVE** ⇒ เกือบสรุปว่า "เทสต์งบประมาณไม่ได้ตรวจการคลี่ snapshot จริง" และเกือบไปแก้เทสต์ที่ **ไม่ได้ผิด**
- **Root Cause:** ฟังก์ชันจริงมี `json.loads` อยู่ **ก่อนหน้า** บรรทัดที่แทรกไปแล้ว:
  ```python
  if isinstance(raw, str):        # ← ของจริง แปลง str → dict ตรงนี้
      try:
          raw = json.loads(raw)
      except (ValueError, TypeError):
          return None
  return raw if isinstance(raw, dict) else None   # ← mutant แทรกก่อนบรรทัดนี้
  ```
  ⇒ ถึงบรรทัดของ mutant ค่า `raw` **เป็น dict แล้วเสมอ** ⇒ `isinstance(raw, str)` เป็น False ตลอด ⇒ บรรทัดนั้นเป็น **dead code** ที่ไม่เปลี่ยนพฤติกรรม = equivalent mutant ปลอม
  🔴 อาการที่สังเกตได้: **mutant ที่ควรตายกลับรอด พร้อมกับที่ mutant ตัวอื่นที่แตะพื้นที่เดียวกันถูกจับ** (M9 "ไม่คลี่ snapshot" ถูกจับ) ⇒ ความขัดแย้งนี้คือสัญญาณว่าตัวที่รอดนั้น **ไม่เคยมีผล** ไม่ใช่เทสต์อ่อน
- **กับดักพี่น้อง (เจอพร้อมกัน):** mutant ที่ "แก้ **อาร์กิวเมนต์** ของคำสั่ง แต่ไม่แก้ **ตัวแปรต้นทาง**" ก็เป็น dead code แบบเดียวกัน — เช่นถ้าจะจำลอง "คิดปีจาก `issued_at_db`" แต่ไปแก้แค่ค่าที่ส่งเข้า `INSERT INTO receipt_sequences` ขณะที่บรรทัดคำนวณ `year_be` ยังใช้ `event_at_db` ⇒ เลขที่ประกอบขึ้นยังถูก ⇒ รอดทั้งที่โค้ดที่ตั้งใจทดสอบไม่ถูกแตะ
  ⇒ **mutant ต้องแก้ที่ "แหล่งความจริง" ของค่า ไม่ใช่ที่ "จุดที่ค่าไหลผ่าน"**
- **Rule:** (1) 🔴 **ก่อนเพิ่ม mutant ให้ยืนยันว่าบรรทัดที่จะแก้ถูก *execute* จริงในเส้นทางที่เทสต์วิ่ง** — อ่านฟังก์ชันทั้งตัว ไม่ใช่แค่หาคำที่ตรง (2) 🔴 **mutant ที่รอดต้องถูกตรวจ "ตำแหน่ง" ก่อนสรุปว่าเทสต์อ่อน** — ถามว่า "บรรทัดนี้ทำงานเมื่อไร" ถ้าคำตอบคือ "ไม่มีทาง" ⇒ **mutant เสีย ไม่ใช่เทสต์เสีย** (3) เกณฑ์ตัดสิน: `old` ต้อง**ไม่ซ้ำ** (harness มีด่าน AMBIG) **และ** ต้องอยู่ **หลัง** การแปลงค่าใด ๆ ที่ทำให้เงื่อนไขของ mutant เป็นเท็จเสมอ (4) 🚫 **ห้ามแก้เทสต์จากผลของ mutant ที่ยังไม่ได้ตรวจตำแหน่ง** — จะกลายเป็นการเขียนเทสต์หลอกตัวเองเพิ่มอีกชั้น (5) เมื่อ mutant แก้ *อาร์กิวเมนต์* ให้ตรวจด้วยว่าตัวแปรต้นทางถูกแก้จริง ไม่งั้นเป็นการทดสอบที่ไม่มีวันล้ม
- **Tests:** `_mutation_pr5_docs.py` M8 (ย้ายไปปิด `json.loads` ตัวจริงที่ `receipts.py:1336-1340` ⇒ CATCH) · M22 (mutate บรรทัดคำนวณ `year_be` ไม่ใช่แค่ kwargs ⇒ CATCH)
- **Date Added:** 2026-09-15

### 🗓️ เทสต์ที่ให้ **อินพุตสองตัวเป็นค่าเดียวกัน** จะพิสูจน์ "แหล่งที่มา" ของค่าไม่ได้เลย
- **Context/Problem:** `test_voucher_timezone_year_comes_from_the_thai_calendar_day` มี docstring ว่า *"ล้มถ้า issuer ใช้ `issued_at_db`"* แต่ตัวเทสต์ส่ง
  ```python
  event_at_db=datetime(2026, 12, 31, 17, 30, tzinfo=timezone.utc),
  issued_at_db=datetime(2026, 12, 31, 17, 30, tzinfo=timezone.utc),   # ← ค่าเดียวกัน
  ```
  ⇒ สลับแหล่งที่มาแล้วผลเท่าเดิม · mutation M6 (สลับเป็น `issued_at_db`) **รอด แม้ถอยไปรันทั้งไฟล์** ⇒ ตัวเลข "ปีของเหตุการณ์" ไม่มีเทสต์คุมเลยทั้งสอง issuer
- **Root Cause:** การทดสอบว่า "ค่ามาจากแหล่ง A ไม่ใช่แหล่ง B" ต้องทำให้ **A ≠ B** มิฉะนั้นการทดสอบเป็น tautology · และการที่ผู้เขียนใส่ค่าเดียวกันลงไปทั้งสองที่เกิดจาก **สร้างเทสต์จากเส้นทาง production** ซึ่งทั้งสองค่าเป็น `now` เกือบเท่ากันเสมอ ⇒ คัดลอกความบังเอิญนั้นเข้ามาในเทสต์
  ⚠️ และมีอีกชั้น: ความต่างต้องข้าม **ขอบเขตที่วัด** (ปี พ.ศ. / วันไทย) ไม่ใช่ต่างแค่ระดับวินาที — ส่ง 17:30:00 กับ 17:30:01 ก็ยังแยกไม่ออก
- **Rule:** (1) 🔴 **เทสต์ที่อ้างว่าพิสูจน์แหล่งที่มา ต้องมีอินพุตที่ให้ผลต่างกันจริงในทุกแหล่ง** — เขียนค่าคาดหวังของ "แหล่งที่ผิด" ลงคอมเมนต์ด้วย (เช่น "ถ้าใช้ issued_at จะได้ `PV-2570-0001`") เพื่อให้คนอ่านตรวจได้ทันที (2) 🔴 **หนึ่งเทสต์ หนึ่งหน้าที่** — "วันไทยถูกใช้" กับ "ค่ามาจาก event ไม่ใช่ issued" เป็นสองข้อสันนิษฐานที่ต้องแยกเทสต์ เพราะค่าที่จับข้อหนึ่งมักทำให้อีกข้อเป็น tautology (3) ผูกกับ **ฟังก์ชันพี่น้อง**: ถ้า issuer สองตัวเป็นฟังก์ชันคนละตัว เทสต์ของตัวหนึ่ง **ไม่ได้คุม** อีกตัว — ต้องเขียนคู่กัน (M6/M22) (4) เปิดทางให้เทสต์ override เวลาได้ (`**overrides` ใน helper) ตั้งแต่แรก ไม่งั้นจะแยกแหล่งไม่ได้เลย (5) 🧪 ผลพลอยได้: mutation harness คือเครื่องมือเดียวที่จับ tautology แบบนี้ได้ — เทสต์แบบนี้ **เขียวตลอดกาล** ไม่ว่าจะพังยังไง
- **Tests:** `test_voucher_year_comes_from_the_event_not_the_issue_time` (ใหม่) · `test_income_year_comes_from_the_event_not_the_issue_time` (ใหม่) · mutant M6/M22
- **Date Added:** 2026-09-15
- **Tests:** `backend/tests/_mutation_credits.py` M12 (แก้เป็นแทนทั้งคำสั่งด้วย `pass` แล้ว)
- **Date Added:** 2026-09-15

### 🖥️ อย่าต่อ `| tail -N` ท้าย mutation harness — ตารางสรุปพิมพ์ไว้ **ก่อน** รายละเอียดของ mutant ที่มีปัญหา
- **Context/Problem:** รัน harness หลายตัวรวดเดียวแล้วต่อ `| tail -40` ต่อตัว เพื่อให้ output สั้น ⇒ เห็นแค่ traceback ของ M12 แล้ว **ไม่เห็นตารางสรุป** ⇒ สรุปผิดว่า "harness ล้มกลางคัน ไม่ได้รันจนจบ" ทั้งที่ความจริงมัน **รันจบครบทุกตัว** และตารางสรุปอยู่เหนือขึ้นไป 40 บรรทัด
- **Root Cause:** ลำดับการพิมพ์ของ harness คือ `ตารางสรุป` → แล้วจึง `── {ชื่อ mutant} [{สถานะ}] ──` + tail ของ pytest (30 บรรทัด) ต่อ mutant ที่ `SURVIVE`/`INFRA`/`STALE`/`AMBIG` ⇒ **mutant ที่มีปัญหาตัวเดียวก็กิน `tail` หมดหน้าต่างแล้ว**
- **Rule:** (1) 🔴 **เขียน output ของ harness ลงไฟล์เต็ม ๆ แล้วค่อยอ่าน** (`> /tmp/harness.txt 2>&1`) อย่าตัดด้วย `tail` (2) ถ้าจำเป็นต้องตัด ให้ `grep -A 30 "ผล         mutation"` หรือตัดที่ **หัว** ไม่ใช่ท้าย (3) บรรทัด `จับได้ N/M | รอด … | infra พัง …` คือ **สัญญาณเดียวที่เชื่อได้** — ไม่มีบรรทัดนี้ = ยังไม่รู้ผล ห้ามเดาจาก exit code
- **Tests:** n/a (บทเรียนเรื่องกระบวนการรัน ไม่ใช่ตัวโค้ด) — แต่เป็นเหตุผลที่ต้องรัน `_mutation_credits` ใหม่แบบเก็บ output เต็ม
- **Date Added:** 2026-09-15

### 🔍 ห้ามรันการตรวจแบบ static ใส่ไฟล์ ขณะที่ mutation harness กำลังรันอยู่ — mutant ที่ live จะอ่านเป็น "โค้ดจริง"
- **Context/Problem:** ระหว่างที่ harness รันอยู่ ผมรันสคริปต์ pre-flight ที่ไล่เช็กว่า `old` ของทุก mutant ยังอยู่ในไฟล์จริงไหม (เพื่อหา STALE ล่วงหน้า) ⇒ ได้ผลว่า `M1 ถอด advisory lock ออกจาก top_up_credit` เป็น **STALE** และเกือบสรุปว่า "mutant ตัวนี้ไม่เคยทดสอบอะไรมาตั้งแต่คอมมิต `c7ac0d5`" · ความจริงคือ **harness กำลังถือ mutant ของอีกตัวอยู่** ⇒ บรรทัดนั้นถูกแทนด้วย `pass  # MUTANT: …` ชั่วคราว ⇒ สตริงเป้าหมาย "หาย" ตามที่ควรจะเป็น
  🔁 เกิด **สองครั้ง** ในเซสชันเดียว: อีกครั้งคือ `git diff --stat` แสดง `services/finance/credits.py | 2 +-` ซึ่งเกือบถูกอ่านเป็น "มีคนแก้ไฟล์นี้"
- **Root Cause:** harness ทำงานโดย **แก้ไฟล์จริงบนดิสก์** แล้วคืนใน `finally` ⇒ ระหว่างรัน ไฟล์เหล่านั้น **ไม่ใช่สภาพตั้งต้น** · ทุกเครื่องมือที่อ่านดิสก์ (`git diff`, `git status`, `grep`, สคริปต์ตรวจของตัวเอง) จะเห็น mutant เป็น "โค้ดปัจจุบัน"
- **Rule:** (1) 🔴 **ก่อนอ่าน `git diff` / รันสคริปต์ตรวจ static ใด ๆ ให้ยืนยันก่อนว่าไม่มี harness รันอยู่** — `pgrep -af "_mutation_"` ต้องว่าง และ `grep -rn MUTANT backend/services` ต้องไม่เจอ (2) ถ้าจำเป็นต้องตรวจระหว่างรัน ให้ตรวจ **ก็อปปี้นอก repo** ไม่ใช่ไฟล์จริง (3) 🚫 **ห้าม commit/deploy ระหว่างที่ harness รัน** — `git status` ที่ขึ้นไฟล์แปลก ๆ คือสัญญาณว่ากำลังถูก mutate ไม่ใช่สัญญาณว่ามีคนแก้ (4) ผลลัพธ์ที่ได้จากการตรวจระหว่างรัน **เป็นโมฆะทั้งดุ้น** ไม่ใช่ "น่าสงสัย" — ต้องรันใหม่หลัง harness จบ
- **Tests:** n/a (บทเรียนกระบวนการ) — พิสูจน์ได้ด้วย: ระหว่าง harness รัน `grep -rn MUTANT backend/services` เจอบรรทัดที่ถูกแทนชั่วคราว
- **Date Added:** 2026-09-15

### 🧰 `backend/tests/_mutation_*.py` **ไม่ได้ใช้วิธีรันเดียวกัน** — ต้องอ่าน docstring ของแต่ละตัว
- **Context/Problem:** รัน `python3 backend/tests/_mutation_jsonb_meta.py` จาก host แล้วได้
  `FileNotFoundError: [Errno 2] No such file or directory: '/app'` พร้อม traceback ที่ชี้ไปใน `subprocess.run` ⇒ ดูเผิน ๆ เหมือน harness พังหรือเหมือนโค้ดที่เพิ่งแก้ไปทำพัง · ความจริงคือ **รันผิดวิธี**
- **Root Cause:** `_mutation_jsonb_meta.py` เรียก pytest เองด้วย `subprocess.run(..., cwd="/app")` (:73) ⇒ **ต้องรันจากในคอนเทนเนอร์** ตามที่ docstring ของมันเขียนไว้ (:6-8) · ส่วน harness ตัวอื่น (`_mutation_receipt_merge`, `_mutation_credits`, `_mutation_receipt_batches`, `_mutation_system_pdf`, `_mutation_auto_issue_receipts`) **รันจาก host** แล้ว shell ออกไปสั่ง `docker compose … test_runner` เอง — คนละสัญญากันคนละแบบในโฟลเดอร์เดียวกัน
- **Rule:** (1) 🔴 **ก่อนรัน harness ทุกครั้ง ให้เปิด docstring 16 บรรทัดแรกดูก่อน** ว่ามันบอกให้รันที่ไหน (2) อาการ `FileNotFoundError` ที่ path เป็น `/app` หรือ `/repo` = **รันผิดที่** ไม่ใช่บั๊กในโค้ดที่เพิ่งแก้ (3) ถ้า harness ระบุคำสั่งเต็มใน docstring ให้ **ลอกทั้งคำสั่ง** รวม `-T` (no TTY) และ `export PYTHONDONTWRITEBYTECODE=1` (4) harness ที่รันในคอนเทนเนอร์จะเขียนไฟล์ผ่าน volume mount — ตรวจ `git status` ว่าคืนสภาพจริงก่อนไปต่อเสมอ (ตัวนี้มี `finally` คืนไฟล์ให้แล้ว)
- **Tests:** n/a (บทเรียนกระบวนการ)
- **Date Added:** 2026-09-15

### 🧷 `@classmethod` ที่พารามิเตอร์แรก **ไม่ได้ชื่อ `cls`** ⇒ `TypeError` ตอน **เรียก** ไม่ใช่ตอน import
- **Context/Problem:** เขียน helper ตัวหนึ่งของใบสำคัญจ่ายเป็น
  ```python
  @classmethod
  def _voucher_channel_text(d: dict) -> Optional[str]:   # ← พารามิเตอร์แรกชื่อ d
      kind = d.get("account_kind")                        # ← และ body ไม่เคยใช้ cls
  ```
  ⇒ ผ่าน import · ผ่าน type-check · ผ่านทุกเทสต์ที่ไม่แตะเส้นทางนี้ · แต่ **ทุกครั้งที่เรนเดอร์ใบสำคัญ** ได้
  `TypeError: ReceiptsMixin._voucher_channel_text() takes 1 positional argument but 2 were given` ที่บรรทัดที่เรียก ⇒ **500 ตอนพิมพ์ PDF** ซึ่งไม่มีเทสต์ไหนแตะมาก่อน
- **Root Cause:** `@classmethod` ผูก instance/class เป็นพารามิเตอร์ตัวแรก **เสมอ** โดยไม่สนว่าชื่ออะไร — ผู้เขียนตั้งชื่อว่า `d` เพราะคิดว่าเป็นฟังก์ชันอิสระที่รับ dict · ผลคือตอนเรียกแบบ `cls._voucher_channel_text(d)` ส่งอาร์กิวเมนต์ 2 ตัวเข้า signature ที่รับ 1 ⇒ พัง
  🔴 และเพราะ **ไม่มีการใช้ `cls` ใน body** จึงไม่มีสัญญาณเตือนใด ๆ จาก linter · และ **ไม่มีเทสต์ไหนรู้เรื่อง** จนกว่าจะมีเทสต์ที่เรนเดอร์ใบสำคัญจริง
- **Rule:** (1) 🔴 **ใช้ `@classmethod` ก็ต่อเมื่อ body ใช้ `cls` จริง** — ถ้าไม่ใช้ ให้ `@staticmethod` (และถ้าตั้งใจให้รับ `self`/`cls` ให้ตั้งชื่อพารามิเตอร์แรกให้ตรง) (2) 🔴 **`TypeError` เรื่องจำนวนอาร์กิวเมนต์ไม่โผล่ตอน import** ⇒ การที่โมดูล import ผ่านไม่ได้แปลว่าเมธอดเรียกได้ — ต้องมีเทสต์ที่ **เรียก** มัน (3) เมื่อ helper ถูกเรียกจาก **เทมเพลต/เส้นทางเรนเดอร์** ให้มีเทสต์ที่เรนเดอร์เอกสารชนิดนั้นอย่างน้อย 1 ตัวเสมอ (4) ถ้าเจอ `TypeError: takes N positional arguments but M were given` ที่ **เรียกใช้** ไม่ใช่ import — ตรวจ decorator ก่อนตรวจ call site
- **Tests:** `backend/tests/test_finance_transaction_documents.py::test_voucher_channel_text_never_invents_a_channel` + mutant `M20` ใน `_mutation_pr5_docs.py` (สลับ `@staticmethod` → `@classmethod` ต้องล้ม)
- **Date Added:** 2026-09-15

### 🗓️ ส่ง `str` ให้พารามิเตอร์ SQL ที่ปลายทางเป็น `DATE` ⇒ `'str' object has no attribute 'toordinal'`
- **Context/Problem:** helper ของเทสต์สร้างงบประมาณด้วย
  ```python
  await conn.fetchval("INSERT INTO finance_budgets (…, start_date, end_date, …) VALUES (…, $5, $6, …)",
                      room_id, cat_id, "monthly", year, "2020-01-01", "2035-12-31", amount)
  ```
  ⇒ 4 เทสต์ล้มพร้อมกันด้วย `asyncpg.exceptions.DataError: invalid input for query argument $5: '2020-01-01' ('str' object has no attribute 'toordinal')`
- **Root Cause:** Postgres อนุมานชนิดของ `$5` จาก **คอลัมน์ปลายทาง** (DATE) ไม่ใช่จากค่าที่ส่ง ⇒ asyncpg จึงเตรียมตัวเข้ารหัสเป็น `date` และเรียก `.toordinal()` บนค่าที่ได้ — ซึ่งสตริงไม่มี · **ไม่ใช่ปัญหาเรื่องรูปแบบสตริง** (ISO ถูกต้องแล้ว) แต่เป็นเรื่อง **ชนิดของออบเจ็กต์ Python**
  🔴 นี่คือหลักฐานเชิงประจักษ์ของกฎ `docs/rules/backend.md` — *"Date params must be typed `date`/`datetime`, never `str`"* — ซึ่งเดิมทีเป็นกฎที่ "รู้กัน" แต่ไม่มีเทสต์ไหนพิสูจน์ว่าทำไม
- **Rule:** (1) 🔴 **ส่ง `datetime.date` object เสมอ** ให้พารามิเตอร์ที่ปลายทางเป็น DATE — `date.fromisoformat("2020-01-01")` ไม่ใช่ `"2020-01-01"` (2) **การเติม `::date` ที่ฝั่ง SQL ไม่ช่วย** — cast เกิดที่ Postgres หลัง asyncpg เข้ารหัสแล้ว ⇒ ยังพังที่เดิม (3) อาการนี้ **ขึ้นกับชนิดของคอลัมน์ปลายทาง** ⇒ คำสั่งเดียวกันย้ายไปคอลัมน์ TEXT แล้วจะผ่าน ⇒ อย่าดูแค่ "SQL หน้าตาถูก" (4) `Model(**payload)` ที่มีฟิลด์ `date` จะแปลงให้อัตโนมัติ — กับดักนี้เกิดกับ **raw SQL ในเทสต์/สคริปต์** เป็นหลัก
- **Tests:** `_insert_budget` ใน `backend/tests/test_finance_transaction_documents.py` (ลงวันที่เป็น `date` object · มี comment อธิบายกับดักนี้ไว้ที่ตัว helper)
- **Date Added:** 2026-09-15

### 🎭 `except UniqueViolationError` ชั้นที่ 2 ของ issuer ใหม่ = mutant ที่ **รอดอย่างชอบธรรม** (equivalent) — ต้องพิสูจน์ก่อนสรุปว่าเทสต์หลอกตัวเอง
- **Context/Problem:** issuer ทั้งสองตัวใหม่ (`_issue_income_doc`, `_issue_payment_voucher`) ลอกรูป "จับ `UniqueViolationError` แล้วคืนใบที่ชนะ" มาจาก `_issue_one` · แผนกำหนด mutant M7 = *"ถอด SAVEPOINT รอบ INSERT ของ issuer"* แล้วคาดว่าเทสต์ยิงซ้ำจะได้ 500 ⇒ **harness รายงาน SURVIVE**
- **Root Cause (ทำไมมันรอด — วิเคราะห์แล้วไม่ใช่เพราะเทสต์อ่อน):**
  1. `_lock_room_money(conn, room_id)` เป็นคำสั่งแรกของทุก issuer ⇒ issuer ของห้องเดียวกันถูก **serialize** ⇒ ไม่มีการชนกันจริง
  2. `add_transaction` **สร้างแถว `finance_transactions` ใหม่ทุกครั้ง** ⇒ `legacy_transaction_id` ใหม่เสมอ ⇒ `_find_existing_voucher` / `_find_existing_income` (**ชั้นที่ 1**) hit ทุกครั้งที่เรียกซ้ำ ⇒ ทางเข้าไปถึงชั้นที่ 2 **ไม่มีอยู่จริง** ผ่าน route ใด ๆ
  ⇒ การถอด SAVEPOINT จึงไม่เปลี่ยนพฤติกรรมที่สังเกตได้เลย = **equivalent mutant** ไม่ใช่ร่องรอยของเทสต์ที่ไม่มีฟัน
  📌 เทียบเคียงกับ `_issue_deposit` M9 ที่พิสูจน์ว่าเป็น equivalent มาก่อนแล้ว — และ **ต่าง** จากเคส `_issue_one` ที่ **มี** เทสต์จำลองการแข่งจริง (`test_the_loser_of_the_race_gets_the_winning_receipt_not_a_500`)
- **Rule:** (1) 🔴 **mutant ที่รอดต้องถูกวินิจฉัยก่อนแก้เทสต์เสมอ** — แยกให้ออกระหว่าง "เทสต์ไม่มีฟัน" กับ "โค้ดบรรทัดนั้นไม่มีทางถูกเรียก" (2) 🔴 **อย่าลบโค้ดที่เป็น defensive contract ทิ้งเพียงเพราะพิสูจน์ด้วยเทสต์ไม่ได้** — ชั้นที่ 2 มีไว้รองรับวันที่ข้อสันนิษฐาน (1) หรือ (2) เปลี่ยน (เช่น มีคนถอด advisory lock ออก หรือเพิ่ม route ที่ออกเอกสารซ้ำจาก transaction เดิม) ⇒ คงโค้ดไว้ แล้ว **บันทึก SURVIVE พร้อมเหตุผลลงรายงาน** (3) จำนวน "จับได้ N/M" ไม่ใช่ตัวชี้วัดคุณภาพโดยลำพัง — **ต้องรายงาน N ที่รอดพร้อมเหตุผลทุกตัว** (4) ถ้าต้องการให้ mutant นี้ "ถูกจับ" จริง ต้องเขียนเทสต์ที่ **ข้าม route** ไปเรียก issuer สองครั้งด้วย `transaction_id` เดียวกันพร้อมกัน — ซึ่งเป็นเทสต์ที่ Artificial จนต้องชั่งน้ำหนักกับคุณค่าที่ได้
- **Tests:** M7 ใน `_mutation_pr5_docs.py` (รายงาน SURVIVE + rationale เขียนกำกับไว้ในไฟล์ ไม่ใช่เงียบ)
- **Date Added:** 2026-09-15

### 🧨 `_issue_deposit` **ยัง** จับ `UniqueViolationError` โดยไม่มี SAVEPOINT — กับดักที่ยัง live และเป็นเหตุผลที่ issuer ใหม่ต้องลอกรูปจาก `_issue_one`
- **Context/Problem:** หลังเขียน issuer ใหม่สองตัว กลับไปตรวจ `_issue_deposit` (`receipts.py:934-965`) พบว่ายังเป็น
  ```python
  try:
      row = await conn.fetchrow("INSERT INTO finance_receipts …")
  except asyncpg.UniqueViolationError:
      raced = await cls._find_existing_deposit(conn, transaction_id)   # ← อ่าน conn ต่อ
  ```
  โดยไม่มี `async with conn.transaction():` ครอบ ⇒ ถ้า handler นี้ถูกกระตุ้นจริง จะได้ `InFailedSQLTransactionError` (25P02) ⇒ **500** ไม่ใช่ใบเดิม
- **Root Cause:** หลักการเดียวกับหัวข้อ 💥 ที่ `docs/skills.md:1389` — แต่ **การมีอยู่ของหัวข้อนั้นไม่ได้กันบั๊กนี้** เพราะตอนเขียน `_issue_deposit` ผู้เขียนลอกรูปมาจาก `_issue_one` **เฉพาะส่วน handler** ไม่ได้คัดลอก SAVEPOINT · และมัน **รอดการทดสอบ** เพราะ `idx_student_credits_idem` (`credits.py:226`) ยิงก่อนเสมอ ⇒ เส้นทางนี้ไม่เคยถูกเข้า
  🔴 **นี่คือรูปแบบความล้มเหลวที่อันตราย: "มีบทเรียนเขียนไว้แล้ว แต่โค้ดที่เขียนทีหลังยังทำผิด"** — บทเรียนที่ไม่ผูกกับเทสต์จะไม่ถูกบังคับใช้
- **Rule:** (1) 🔴 **issuer ใหม่ทุกตัวต้องคัดลอกรูป SAVEPOINT จาก `_issue_one` (`receipts.py:718`) ไม่ใช่จาก `_issue_deposit`** — และ issuer ทั้งสองตัวของ F6 ทำถูกแล้ว (`:1068`, `:1198`) (2) 🔴 เมื่อจะ "ลอกรูปจากฟังก์ชันพี่น้อง" ให้ลอกจาก **ตัวที่ถูกต้องที่สุด** ไม่ใช่ตัวที่อยู่ใกล้ที่สุด — ตรวจว่ามันมี SAVEPOINT/ด่าน/lock ครบไหมก่อน (3) 🚧 **`_issue_deposit` ยังเป็นหนี้ทางเทคนิคที่ต้องแก้** (ควรมี SAVEPOINT เหมือนพี่น้อง) — ถ้าแตะไฟล์นี้ครั้งหน้าให้แก้พร้อมกัน · **ห้ามลบทิ้ง** เพราะมันเป็น defensive contract (4) บทเรียนใน `docs/skills.md` **ไม่มีผลบังคับใช้ด้วยตัวเอง** ⇒ ถ้าอยากให้กฎถูกบังคับ ต้องมี **เทสต์เชิงโครงสร้าง** (แบบ `_mutation_*` หรือ `ast` check) ตามหลัง
- **Tests:** issuer ใหม่ทั้งสองมี SAVEPOINT (`receipts.py:1068`, `:1198`) · `_issue_deposit` **ยังไม่มีเทสต์คุมเส้นทางนี้** (ตาม M7/M9 ที่เป็น equivalent) ⇒ ยังเป็นช่องว่างที่บันทึกไว้
- **Date Added:** 2026-09-15

### 📮 `response_model` ตัดฟิลด์ที่ service คืน **เงียบ ๆ** — เจอเป็นครั้งที่ 3 และเป็นคลาสของบั๊กที่หาไม่เจอด้วยเทสต์ service
- **Context/Problem:** `add_transaction` ถูกแก้ให้คืน `{"status","message","receipt_no","doc_type","doc_type_label"}` แต่ `routers/finance/transactions.py:17` ยังประกาศ `response_model=SuccessResponse` ⇒ ฟิลด์เลขเอกสาร **ถูกตัดทิ้งที่ชั้น serialization** ⇒ frontend ได้ `receipt_no: undefined` **โดยไม่มี error ใด ๆ ทั้งฝั่ง server และ client**
  🔁 ก่อนหน้านี้เกิดแบบเดียวกันกับ `BatchPaymentConfirmResponse` และ `TransactionCreateResponse` — **สามครั้งในโปรเจกต์เดียว**
- **Root Cause:** FastAPI ใช้ `response_model` เป็น **ตัวกรองขาออก** — ฟิลด์ที่ service คืนแต่ schema ไม่ประกาศจะถูก **ทิ้งเงียบ** ไม่ error ไม่ warning · เทสต์ระดับ service (`await add_transaction(...)` แล้ว `assert result["receipt_no"]`) **ผ่านหมด** เพราะมันไม่ผ่านชั้น serialization ⇒ เทสต์ที่ดู "ครอบคลุม" จึงมองไม่เห็นบั๊กนี้เลย
- **Rule:** (1) 🔴 **ทุกครั้งที่ service เปลี่ยนรูปร่างของ dict ที่คืน ให้ไล่ขึ้นไปแก้ `response_model` ที่ router ด้วย** — ทั้งสองที่ต้องถูกแก้พร้อมกันเสมอ (2) 🧪 **เทสต์ต้องยิงผ่าน HTTP (`client.post(...)`) ไม่ใช่เรียก service ตรง** เมื่อสัญญาที่ต้องการคือ "client เห็นอะไร" — เทสต์ service พิสูจน์ไม่ได้ว่าฟิลด์รอดชั้น serialization (3) เมื่อเพิ่ม response schema ใหม่ ให้ **สืบทอดจาก `SuccessResponse`** เพื่อไม่ให้สัญญาเดิม (`status`/`message`) หลุด (4) อาการปลายทางที่ต้องสงสัย: frontend ได้ค่า `undefined` ทั้งที่ backend log แสดงว่าคืนค่าแล้ว ⇒ ให้ตรวจ `response_model` เป็นอันดับแรก
- **Tests:** `backend/tests/test_finance_transaction_documents.py::test_add_transaction_response_carries_the_document_number` (ยิงผ่าน HTTP จริง)
- **Date Added:** 2026-09-15

### 🧩 เทมเพลตที่แตกเป็น partial + `{% include %}`: **ทุกคีย์ที่ partial อ้างต้องถูกตั้งเสมอ** และ **ต้องเปิด `keep_trailing_newline`**
- **Context/Problem:** ต้องให้ใบสำคัญจ่ายและใบเสร็จใช้ **เทมเพลตคนละตัว** ในไฟล์ HTML เดียว (ผู้ใช้ติ๊กเลือกปนกันได้) ⇒ แตกเนื้อในของ `receipt.html` ออกเป็น `_receipt_body.html` + `_voucher_body.html` แล้วให้ shell เรียก `{% include d.body_template %}` · เกิดปัญหาสองชั้นพร้อมกัน
- **Root Cause (สองกลไกที่ต้องแก้ทั้งคู่):**
  1. **คีย์ที่หายไปไม่ได้เรนเดอร์ว่างเสมอ** — `{{ d.foo }}` บนคีย์ที่ไม่มีเรนเดอร์เป็นสตริงว่าง (**ไม่ error**) แต่ `"{:,.2f}".format(d.amount)` หรือ `d.amount|round(2)` บน `Undefined` **ระเบิดเป็น `TypeError` ⇒ 500** ⇒ partial ที่อ้างคีย์ใหม่ต้องมั่นใจว่า `_document_context` ตั้ง **ทุก** คีย์ แม้ค่าจะเป็น `None`/`[]` — และกับดักคือ **มันพังเฉพาะเอกสารชนิดนั้น** ไม่พังตอน import หรือตอนรันเทสต์ชนิดอื่น
  2. **Jinja ตัด newline ท้ายไฟล์ของทุกเทมเพลตทิ้ง** (`keep_trailing_newline` default = `False`) ⇒ ไบต์ของไฟล์ partial **ไม่เท่ากับ** ไบต์ที่เรนเดอร์ออกมา ⇒ การตรวจ "ไฟล์ตรงกับผลลัพธ์" ด้วยการอ่านไฟล์ดิบ ๆ จะ false positive/negative สลับกันไม่คงที่
- **Rule:** (1) 🔴 **partial ต้องประกาศสัญญาคีย์ของตัวเองไว้ใน docstring ของผู้เรียก** และ `_document_context` ต้องตั้งครบทุกคีย์แบบไม่มีเงื่อนไข (2) 🔴 **ตั้ง `keep_trailing_newline=True` ที่ `pdf.py:_get_template`** เพื่อให้ "ไบต์ของไฟล์ = ไบต์ที่เรนเดอร์" — เป็นเงื่อนไขที่ทำให้ตรวจ template แบบ byte-compare ได้ (3) อย่าใช้ `{{ }}` กับค่าที่จะถูกส่งเข้า `.format()`/filter ตัวเลข โดยไม่มีการรับประกันว่าคีย์มีอยู่ (4) เทมเพลตใหม่ทุกตัวต้องมี **เทสต์ที่เรนเดอร์มันจริง** ไม่ใช่แค่ import
- **Tests:** `test_voucher_renders_with_voucher_wording` · `test_voucher_without_an_approver_leaves_the_slot_blank` · `test_voucher_prints_explicit_text_when_no_budget_covers_it` (ทั้งสามจับ `Undefined` ที่หลุดเข้า formatter)
- **Date Added:** 2026-09-15

### 🕳️ `{% include Undefined %}` **โยน error** แต่ `{{ Undefined }}` เรนเดอร์เป็นช่องว่าง — และ "default ที่ปลอดภัย" อาจเป็นการทำลายด่านกันความผิดพลาด
- **Context/Problem:** หลังแยก `receipt.html` เป็น shell + `{% include d.body_template %}` **full backend suite ล้ม 1 ตัว**:
  `tests/test_finance_receipts.py::test_receipt_template_declares_one_font_face_per_weight` →
  `jinja2.exceptions.UndefinedError: 'dict object' has no attribute 'body_template'` (โยนจาก `loaders.py:197 get_source` ⇒ `template = Undefined` ⇒ `template.split("/")` พัง)
  เทสต์ตัวนั้นสร้าง context **ด้วยมือ** แล้วส่งเข้า `render_receipt_html` ⇒ ผ่าน production มาไม่ถึง แต่ผ่านเทมเพลตตรง ๆ
- **Root Cause:** Jinja มีสองพฤติกรรมที่ต่างกันสุดขั้วกับ `Undefined`:
  | สำนวน | พฤติกรรม |
  |---|---|
  | `{{ d.missing }}` | เรนเดอร์เป็น **สตริงว่าง** (default `Undefined`) — เงียบ |
  | `{% include d.missing %}` | **โยน `UndefinedError`** เพราะต้องใช้ค่าเป็น *ชื่อไฟล์* |
  | `"{:,.2f}".format(d.missing)` | **โยน `TypeError`** เพราะเรียก `__format__` บน `Undefined` |
  ⇒ การแยก partial เปลี่ยน "คีย์ที่ลืม" จาก *เงียบ* เป็น *ระเบิด* — ซึ่ง **เป็นผลดี** แต่มีราคาคือทุก caller ที่ประกอบ context เองต้องอัปเดต
- **กับดักที่ต้องระวัง (สำคัญกว่าตัวบั๊ก):** ทางแก้ที่ดู "ปลอดภัย" คือใส่ default — `{% include d.body_template or '_receipt_body.html' %}` · **ห้ามทำเด็ดขาดในกรณีนี้** เพราะมันเปลี่ยนความล้มเหลวแบบ *เสียงดัง* ให้กลายเป็น *เอกสารผิดที่ไม่มีใครรู้*: ถ้า `_document_context` ลืมตั้งคีย์นี้ให้ใบสำคัญจ่าย ระบบจะ **พิมพ์ถ้อยคำใบเสร็จทั้งใบโดยไม่มี error** ซึ่งคือกับดักที่การแยก body template ถูกออกแบบมาป้องกันตั้งแต่แรก ⇒ **default ที่นี่ = ถอดด่านกันความผิดพลาดออก** (เทียบ `docs/rules/testing.md`: อย่าทำให้เทมเพลตกลืน Undefined)
- **Rule:** (1) 🔴 **แยกให้ออกระหว่าง "คีย์ที่ผู้ใช้ปลายทางต้องกรอก" กับ "คีย์ที่โค้ดต้องตั้งเสมอ"** — อย่างหลังต้อง **ไม่มี default** และต้องพังให้ดัง (2) 🔴 **เมื่อย้ายเทมเพลตไปเป็น partial ให้ `grep` หาทุกที่ที่เรนเดอร์เทมเพลตนั้นโดยไม่ผ่าน `_document_context`** (เทสต์คือผู้ต้องสงสัยอันดับหนึ่ง) — full suite จะจับได้ก็ต่อเมื่อมีเทสต์นั้นอยู่ (3) ถ้าเทมเพลตมี `{% include %}`, `{% extends %}`, `{% import %}` ที่อ้างคีย์ ⇒ คีย์นั้นเป็น **บังคับเชิงโครงสร้าง** ไม่ใช่ optional (4) เมื่อเทสต์ล้มเพราะฟีเจอร์ใหม่ **ให้แก้ที่เทสต์ถ้าข้อสันนิษฐานของเทสต์เก่า** — อย่าแก้ที่ production เพื่อให้เทสต์เก่าผ่าน (5) 🧪 ผลพลอยได้: เทสต์ที่ประกอบ context เองคือ **canary ฟรี** สำหรับสัญญาคีย์ของเทมเพลต — อย่าลบมัน
- **Tests:** `test_finance_receipts.py::test_receipt_template_declares_one_font_face_per_weight` (เติม `"body_template": "_receipt_body.html"` + คอมเมนต์อธิบายว่าห้ามใส่ default) · ตรวจด้วย `python -m pytest -q /app/tests/test_finance_receipts.py::test_receipt_template_declares_one_font_face_per_weight /app/tests/test_finance_money_lock.py` → 40 passed
- **Date Added:** 2026-09-15

### 🎯 เทสต์ที่คาด **400 ด้วยเหตุ A** จะกลายเป็น **false positive** ทันทีที่มีการเพิ่มด่าน B ก่อนถึง A
- **Context/Problem:** `test_finance_http.py:434` และ `:455` POST **รายจ่าย** แล้วคาดว่าได้ 400 จาก *ยอดเกินงบ* / *หมวดหมู่ผิด* · เมื่องาน F6 เพิ่มด่าน "ต้องระบุผู้เบิก/ผู้รับเงิน" **ก่อน** ด่านเดิมในเส้นทาง ⇒ ทั้งสองเทสต์ยัง **เขียว** แต่เขียวเพราะ **ด่านผู้เบิก** ไม่ใช่เพราะด่านที่มันตั้งใจทดสอบ ⇒ ความสามารถในการจับ regression ของงบประมาณ/หมวดหมู่ **หายไปเงียบ ๆ**
- **Root Cause:** เทสต์ที่ assert แค่ **สถานะ** (`== 400`) โดยไม่ assert **ข้อความ/สาเหตุ** จะถูก "ด่านใหม่ที่มาก่อน" กลืนได้เสมอ · และการเพิ่มด่านใหม่ **ไม่ทำให้เทสต์เดิมล้ม** ⇒ ไม่มีสัญญาณเตือนใด ๆ ว่าความหมายของเทสต์เปลี่ยนไป
- **Rule:** (1) 🔴 **เมื่อเพิ่มด่าน validation ใหม่ ให้ไล่หาทุกเทสต์ที่ยิง payload ชนิดนั้นแล้วคาด error** และ **เติมข้อมูลให้ผ่านด่านใหม่** เพื่อให้มันยังทดสอบสิ่งที่มันตั้งใจ (2) 🔴 **เทสต์ negative ควร assert ที่ข้อความ/รหัสของสาเหตุ** ไม่ใช่แค่สถานะ — ไม่งั้นมันจะกลายเป็น false positive ทุกครั้งที่มีด่านใหม่ (3) ถ้าเป็นไปได้ ให้วางด่านใหม่ **หลัง** ด่านเดิมเพื่อลด blast radius — แต่ต้องเลือกอย่างตั้งใจ ไม่ใช่บังเอิญ (4) เวลาประเมิน "เทสต์เขียว" ต้องถามด้วยว่า **เขียวเพราะเหตุที่ตั้งใจหรือเพราะเหตุอื่น**
- **Tests:** `test_finance_http.py:434,455` (เติม `payee_name` แล้ว) · `test_finance_budgets.py::_create_tx_api` (เติมที่เดียวครอบทุกผู้เรียก) · `test_discord_notifications.py:277`
- **Date Added:** 2026-09-15

### 📦 **ย้าย/แตกไฟล์เทมเพลต = ทำให้ mutation harness กลายเป็น STALE เงียบ ๆ** — และ STALE อ่านเผิน ๆ เหมือน "ผ่าน"
- **Context/Problem:** PR-5 แตก `templates/finance/receipt.html` เป็น shell (`<style>` + `.doc` frame + `{% include d.body_template %}`) แล้วย้ายเนื้อในทั้งดุ้นไป `_receipt_body.html` **โดย indent ไม่เปลี่ยนแม้แต่ไบต์** · ผลคือ harness สองตัวที่ผูก anchor กับ *path* ของไฟล์เดิมกลายเป็นใช้ไม่ได้ทันที
  - `_mutation_credits.py` M14 — `"templates/finance/receipt.html"` → anchor `{%- elif d.doc_type == 'deposit' -%}` ไม่มีอยู่ในไฟล์นั้นอีก
  - `_mutation_receipt_merge.py` — `TEMPLATE = "templates/finance/receipt.html"` ⇒ **ทุก** mutant ที่ใช้ค่านั้น (17 ตัว) กลายเป็น STALE พร้อมกัน
- **Root Cause:** harness เหล่านี้ระบุ **`(path, anchor_text)`** ⇒ ตัวชี้เป็น *ตำแหน่งไฟล์* ไม่ใช่ symbol · การย้ายโค้ดไปไฟล์อื่นทำให้ anchor ไม่เจอ **โดยไม่มีการเตือนใด ๆ จาก Python หรือ pytest** · และผลลัพธ์ที่ได้คือ `STALE`/`ข้าม: anchor ไม่ชัด` ซึ่ง **ถ้าไม่ตั้งใจอ่านจะดูคล้าย "ไม่มีปัญหา"** — ต่างจาก `SURVIVE` ที่ดึงสายตาได้
  - ⚠️ กับดักที่ร้ายกว่าคือ: mutation ตัวนั้น **ไม่ถูกทดสอบเลย** แต่ harness ยังคืน exit code 0 ถ้าไม่มี mutant อื่นรอด ⇒ CI/คนอ่านสรุปว่า "mutation ครบ"
- **Rule:** (1) 🔴 **ทุกครั้งที่ย้ายหรือแตกไฟล์ ให้ `grep -n "<ชื่อไฟล์เดิม>" backend/tests/_mutation_*.py` ทันที** แล้วอัปเดต path ให้ชี้ไฟล์ที่ anchor ไปอยู่จริง (2) 🔴 **การย้ายไฟล์แบบ "indent เดิมทุกไบต์" เป็นกรณีที่อันตรายที่สุด** เพราะ anchor ยังถูกต้องสมบูรณ์ — มีแต่ *path* ที่ผิด ⇒ ต้องแก้ path เท่านั้น ห้ามไปแก้ anchor (3) **STALE ต้องถูกอ่านเป็นความล้มเหลว ไม่ใช่ความไม่เกี่ยวข้อง** — harness ที่ขึ้น STALE คือ harness ที่ **ไม่ได้ทำหน้าที่ของมัน** (4) harness ที่ครอบ mutation จำนวนมากด้วยค่าคงที่ตัวเดียว (เช่น `TEMPLATE`) จะพังทั้งชุดพร้อมกัน ⇒ **ให้ค่าคงที่ตัวเดียวเป็นจุดที่ต้องตรวจก่อนเสมอ** (5) การรัน "harness ของ PR เก่าทั้งหมด" หลังงานที่แตะไฟล์ร่วม **ไม่ใช่พิธีกรรม** — รอบนี้มันคือสิ่งที่จับ STALE ได้ และถ้าไม่รัน จะไม่มีใครรู้เลยตลอดไป
- **Tests:** `_mutation_credits.py` (M14) · `_mutation_receipt_merge.py` (`TEMPLATE` → `templates/finance/_receipt_body.html` ⇒ 17/17 หลังแก้)
- **Date Added:** 2026-09-15

### 🔁 บทเรียนที่บันทึกไว้แล้ว **ไม่ได้บังคับใช้ตัวเอง** — ต้องผูกมันเข้ากับขั้นตอน ไม่ใช่ไว้ในหัว
- **Context/Problem:** บทเรียน "`_mutation_jsonb_meta.py` ต้องรัน **ใน** คอนเทนเนอร์ ไม่ใช่จาก host" ถูกเขียนลงไฟล์นี้ **ไปแล้ว** (หัวข้อ 🧰 ด้านบน, วันเดียวกัน) — แต่หลังจากนั้น **ในเซสชันเดียวกัน** ผมก็ยังรันมันจาก host ผ่าน loop เดียวกับ harness ตัวอื่น ⇒ `FileNotFoundError: '/app'` · mutant ตัวแรกถูกเขียนลงดิสก์แล้ว crash ก่อน pytest จะได้รัน ⇒ **harness ตัวนั้นไม่ได้ตรวจอะไรเลย** และ `finally` คืนไฟล์ให้อย่างเรียบร้อย ⇒ ไม่มีร่องรอยเหลือให้เห็น นอกจาก traceback ใน log
- **Root Cause:** "รู้แล้ว" ≠ "กันได้" · เมื่อรันของหลายอย่างพร้อมกันเป็นชุด (loop/template command) **ความต่างเฉพาะตัวของแต่ละตัวจะถูกกลืน** — ผมคัดลอกคำสั่งเดียวใช้กับทั้ง 6 harness ทั้งที่เอกสารบอกไว้ชัดแล้วว่ามันไม่เหมือนกัน
- **Rule:** (1) 🔴 **ก่อนรันเป็นชุด ให้ดึง "วิธีรัน" ของแต่ละตัวออกมาเทียบกันก่อน** (`grep -nE 'cwd=|docker|sys\.executable' backend/tests/_mutation_*.py`) แล้วจัดกลุ่ม — ตัวที่รันในคอนเทนเนอร์ต้องแยกคิว (2) 🔴 **exit code ที่ไม่ใช่ 0 พร้อม traceback = ยังไม่ได้ทดสอบอะไร** ห้ามนับเป็น "ผ่าน" หรือ "ไม่เกี่ยวข้อง" · และให้ตรวจว่า **harness ตัวนั้นพิมพ์ผลของ mutant ครบทุกตัวหรือไม่** ก่อนเชื่อสรุป (3) เพดานของ loop ที่รันของต่างชนิดกันคือ **ความสม่ำเสมอ** — ถ้าไม่สม่ำเสมอ ให้เขียนคำสั่งแยกกันตรง ๆ ดีกว่ารวบเป็น loop สวย ๆ (4) เมื่อเขียนบทเรียนลงไฟล์แล้ว **รอบถัดไปที่ทำงานชนิดเดียวกัน ต้องเปิดอ่านก่อนลงมือ** ไม่งั้นไฟล์นี้เป็นแค่บันทึก ไม่ใช่เครื่องมือ
- **Tests:** n/a (บทเรียนกระบวนการ) — หลักฐาน: `>>> _mutation_jsonb_meta exit=1` + `FileNotFoundError: '/app'` ใน `/tmp/mut_existing.txt`
- **Date Added:** 2026-09-15

### 🙈 `cmd || echo "✅ สำเร็จ"` **โกหกได้** — เมื่อ `cmd` ล้มเหลวด้วยเหตุอื่นที่ไม่ใช่ "ไม่มีอะไรให้ทำ"
- **Context/Problem:** หลังลบโฟลเดอร์ชั่วคราว ผมตรวจว่าลบหมดด้วย `ls <path> 2>/dev/null || echo "ลบแล้ว"` แล้วเห็น "ลบแล้ว" ⇒ สรุปว่าสะอาด · ความจริงคือ **shell ยังมี cwd เป็นโฟลเดอร์ที่เพิ่งลบไป** ⇒ ทุก relative path พังด้วย `getcwd` error · `ls` ล้มเหลวเพราะ *หาที่ไม่เจอ* ไม่ใช่เพราะ *ไฟล์ไม่มี* และ `rm -f` ก่อนหน้าก็ไม่ลบอะไรเลย (แต่ `-f` กลืน error เงียบ) · `git status` ตอนนั้นก็พังด้วย `fatal: Unable to read current working directory` แต่ข้อความ "✅" ถูกพิมพ์ไปแล้ว
- **Root Cause:** `A || B` **ไม่แยกแยะสาเหตุของความล้มเหลว** — มันแค่บอกว่า "A ไม่สำเร็จ" · และคำสั่งที่ "สำเร็จโดยไม่ทำอะไร" (`rm -f` กับ path ที่ไม่มี, `grep` ไม่เจอ, `ls` ผิดที่) **Exit code 0 ทำให้ดูเหมือนงานเสร็จ** ⇒ ได้หลักฐานปลอมที่ดูน่าเชื่อถือกว่าการไม่มีหลักฐาน
- **Rule:** (1) 🔴 **คำยืนยันต้องมีรูปที่ล้มเหลวได้** — ใช้ `if [ -e path ]; then ยังอยู่; else ลบแล้ว; fi` แทน `ls path || echo ลบแล้ว` เพราะรูปแรก **แยก "ไม่มีไฟล์" ออกจาก "คำสั่งพัง" ได้** (2) 🔴 **หลังลบ/ย้าย ให้ `cd` กลับไปที่ที่รู้จักแน่ ๆ ก่อนตรวจ** (`cd <repo root> && …`) — อย่าเชื่อ cwd ที่ค้างมาจากคำสั่งก่อน (3) อย่าใช้ `-f` กลืน error แล้วสรุปว่า "ลบแล้ว" — ให้ตรวจผลลัพธ์จริง (4) 🔴 **`A || B` ที่ B เป็นข้อความยืนยันความสำเร็จ คือกับดักเดียวกับ STALE-อ่านเป็น-ผ่าน** — ในทั้งสองกรณี ระบบรายงาน "เรียบร้อย" ในสถานะที่ **ไม่มีอะไรเกิดขึ้นเลย** ซึ่งแย่กว่า error ตรง ๆ เพราะไม่มีใครไปตรวจต่อ (5) ถ้าต้องลบไฟล์ที่ root สร้าง ให้ `docker run --rm -v <dir>:/t alpine rm -rf /t/...` — แต่อย่าลืมว่ามันก็คืน 0 เหมือนกัน ⇒ ยังต้องตรวจด้วย `if [ -e ]`
- **Tests:** n/a (บทเรียนกระบวนการ) — เจอตอนเก็บกวาด `_preview_render.py`/`_preview_out/` ของการตรวจ PDF ด้วยตา
- **Date Added:** 2026-09-15

### 🏷️ ฟังก์ชันที่ถูกใช้ร่วมสองเส้นทาง ซ่อน "ค่าคงที่ที่ผูกกับความหมายของเส้นทางแรก" ไว้
- **Context/Problem:** F6/PR-6 ให้ `notify_finance_transaction` (ข้อความรายการเงิน) แนบไฟล์ โดย **reuse `_deliver_payment_message`** ตัวเดียวกับ `notify_finance_payment` (F5/PR-3) เพราะตรรกะ "ไฟล์แนบพัง = ข้อความต้องออก" ต้องเหมือนกันเป๊ะ · แต่ฟังก์ชันนั้นมี `embed.add_field(name="🧾 ใบเสร็จ", value=ATTACH_FAILED_NOTE)` ฮาร์ดโค้ดอยู่ ⇒ เมื่อใช้กับ **ใบสำคัญจ่าย** ข้อความจะบอกว่า "แนบ **ใบเสร็จ** ไม่ได้" ทั้งที่เอกสารคือใบสำคัญจ่าย — และบนเส้นทางที่แปะ PDF ใบสำคัญจ่ายให้ **ทุกครั้งที่บันทึกรายจ่าย**
- **Root Cause:** ตอนเขียนฟังก์ชันนี้ครั้งแรก (PR-3) มันมีผู้เรียก **หนึ่งราย** ⇒ `"ใบเสร็จ"` ไม่ใช่ค่าคงที่ แต่เป็น **คำพ้องของโดเมนของผู้เรียก** · การเพิ่มผู้เรียกรายที่สองที่โดเมนต่างกัน ทำให้บรรทัดเดิมกลายเป็น **คำโกหกที่ไม่มีใครเห็น** — ไม่มี exception ไม่มี log ไม่มีเทสต์ล้ม เพราะมัน "ทำงานถูก" ตามโค้ด
- **Correct Pattern/Solution:** ทำให้ป้ายเป็น **พารามิเตอร์ที่มี default = พฤติกรรมเดิม** แล้วให้ผู้เรียกรายใหม่ส่งของตัวเอง
  ```python
  async def _deliver_payment_message(self, channel, content, embed, files,
                                     attach_label: str = "🧾 ใบเสร็จ"):
  ```
  ผู้เรียกเดิม (`FINANCE_PAYMENT`) ไม่ต้องแก้แม้แต่ไบต์เดียว · ผู้เรียกรายใหม่ส่ง `attach_label="🧾 เอกสาร"` (คำกลาง เพราะ "ใบสำคัญจ่ายไม่ใช่ใบเสร็จ")
- **Rule:** (1) 🔴 **ก่อน reuse ฟังก์ชันให้เส้นทางที่สอง ให้ grep คำภาษาไทย/ชื่อ field ทุกตัวในฟังก์ชันนั้น แล้วถามว่า "คำนี้ยังจริงกับผู้เรียกรายใหม่ไหม"** — ตรรกะที่ reusable กับ **ถ้อยคำ** ที่ reusable เป็นคนละเรื่อง · (2) 🔴 ป้ายที่ผู้ใช้อ่านและผูกกับ *ชนิด* ของสิ่งของ **ต้องเป็นพารามิเตอร์ ไม่ใช่ค่าคงที่ในฟังก์ชันที่แชร์กัน** (3) การเพิ่มผู้เรียกรายที่สอง **ไม่ใช่ "การเปิดสวิตช์" แต่เป็น "งานใหม่"** — ต้องมีเทสต์ของเส้นทางใหม่ที่ยืนยัน *ถ้อยคำ* ไม่ใช่แค่ "มี call เกิดขึ้น" (4) ⚠️ เมื่อแก้บรรทัดที่ **เป็น anchor ของ mutation harness** ต้องอัปเดต anchor ด้วย ไม่งั้นรอบถัดไปขึ้น STALE ซึ่งอ่านเผิน ๆ เหมือน "ผ่าน" (เคสจริง: BM1 ของ `_mutation_pdf_attach.py`)
- **Tests:** `bot_discord/tests/test_pdf_attach.py::NotifyFinanceTransactionTest::test_field_is_labelled_เอกสาร_not_ใบเสร็จ` · `::test_message_survives_discord_rejecting_the_file` · `_mutation_pdf_attach.py` BM12 = CATCH
- **Date Added:** 2026-09-16

### 🎛️ handler ที่ฮาร์ดโค้ดไว้ในฟังก์ชัน generic = "ทางแยกที่สอง" ที่เงียบสนิท — เทสต์ที่ยืนยันแค่ "มี call" จับไม่ได้
- **Context/Problem:** `_spawn_pdf_task(server_id, data)` (PR-3) รันงานเบื้องหลังโดยเรียก `self.action_service.notify_finance_payment` **ฮาร์ดโค้ดไว้ข้างใน** · PR-6 ต้องการให้เส้นทางที่สอง (`FINANCE_TRANSACTION`) ใช้กลไกเดียวกันแต่ส่ง **embed คนละรูปร่าง** ⇒ ถ้าปล่อยให้ฮาร์ดโค้ด ข้อความรายการเงินจะกลายเป็น embed "✅ จ่ายเงินแล้ว" **โดยไม่มี error เลย** (ชื่อฟิลด์ต่างกัน แต่ `discord.Embed` รับได้หมด) · และเทสต์ที่เขียนว่า `assert action_service.notify_finance_payment.called` **จะผ่านด้วย** เพราะมี call เกิดขึ้นจริง — แค่ผิดตัว
- **Root Cause:** ฟังก์ชันถูกออกแบบตอนที่มี **ปลายทางเดียว** ⇒ "จะเรียกอะไร" ถูกฝังเป็นค่าคงที่ · เมื่อมีปลายทางที่สอง ความรู้เรื่อง "ต้องเรียกอะไร" อยู่ที่ **ผู้เรียกเท่านั้น** ⇒ การฮาร์ดโค้ดคือการ **ทิ้งข้อมูลที่ผู้เรียกรู้** แล้วเดาแทน · อาการจึงเป็นการเลือกผิดแบบเงียบ ซึ่งเทสต์แนว "presence" แยกไม่ออกจากการเลือกถูก
- **Correct Pattern/Solution:** handler เป็น **พารามิเตอร์บังคับ** (ไม่มี default — default คือการเชิญให้ฮาร์ดโค้ดกลับ):
  ```python
  def _spawn_pdf_task(self, handler, server_id: int, data: dict) -> None:
      async def runner():
          async with self._pdf_semaphore:
              await handler(server_id, data)
  ```
  และ **เทสต์ที่จับได้จริง** ต้องฉีด handler ปลอมของตัวเองเข้าไป แล้วยืนยันว่า *ตัวนั้น* ถูกเรียก (`SpawnPdfTaskTest.test_spawn_pdf_task_uses_the_passed_handler`) — ไม่ใช่ยืนยันว่า `action_service` ถูกเรียก
- **Rule:** (1) 🔴 **ฟังก์ชัน generic ที่ "ทำงานกับ callback" ต้องรับ callback เป็นพารามิเตอร์เสมอ** — ห้ามฮาร์ดโค้ดแม้ตอนนี้จะมีปลายทางเดียว (2) 🔴 **เทสต์ของฟังก์ชัน generic ต้องฉีดของปลอมของตัวเอง ไม่ใช่ใช้ของจริง** — ใช้ของจริง = เทสต์พิสูจน์ว่า "มี call" ซึ่งผ่านทั้งตอนเลือกถูกและเลือกผิด (3) 🔴 **เทสต์ที่ยืนยัน "ชนิดของสิ่งที่ถูกส่ง" ต้องเทียบกับตัวตน/รูปร่าง ไม่ใช่จำนวนครั้ง** — `await_count == 1` ไม่ได้แปลว่าส่งถูก (4) ถ้า embed สองชนิดใช้ field คนละชื่อ **Discord จะไม่ฟ้อง** ⇒ ความผิดพลาดนี้ต้องถูกจับด้วยเทสต์เท่านั้น ไม่มี runtime guard ให้พึ่ง (5) 🟡 เทสต์ที่ "ทดสอบ Python เอง" (เช่น assert ว่าเรียกด้วย arity เก่าแล้วได้ `TypeError`) **ไม่ใช่เทสต์ของโปรเจกต์** — ตัดทิ้งเป็น noise (เคสจริง: `test_passing_handler_is_required` ที่เขียนแล้วลบ)
- **Tests:** `bot_discord/tests/test_pdf_attach.py::SpawnPdfTaskTest::test_spawn_pdf_task_uses_the_passed_handler` · `::ProcessEventConcurrencyTest::test_two_document_events_never_cross_wires` · `_mutation_pdf_attach.py` BM8 = CATCH · BM9 = CATCH
- **Date Added:** 2026-09-16

### 💥 mutant ที่ **syntax พัง** รายงานเป็น INFRA — ซึ่งอ่านเผิน ๆ เหมือน "เทสต์จับได้" ทั้งที่ไม่มีเทสต์ตัวไหนได้รันเลย
- **Context/Problem:** BM12 ของ `_mutation_pdf_attach.py` แทนที่ **หลายบรรทัด** ด้วย anchor ที่ไม่กินบรรทัด `)` ปิด ⇒ โค้ดที่ได้เหลือ `)` เกินมาหนึ่งตัว · ผลคือ `SyntaxError: unmatched ')'` ตอน import ⇒ `unittest` **ไม่รันเทสต์เลย** และไม่พิมพ์ `OK`/`FAILED` · สคริปต์รายงานว่า *"จับได้ 11/12 | รอดผิดคาด 0 | infra พัง 1"* — ตัวเลข "11/12" ทำให้ภาพรวมดูดี และบรรทัด INFRA ถูกอ่านข้ามถ้าไม่ตั้งใจ
- **Root Cause:** harness มี **สองสถานะที่ต่างกันโดยสิ้นเชิง** ปนกันในคำว่า "ไม่ผ่าน": (ก) เทสต์รันแล้วล้ม = mutant ถูกจับจริง (ข) เทสต์ไม่ได้รัน = ไม่มีข้อมูลอะไรเลย · ทั้งสองให้ exit code ≠ 0 เหมือนกัน ⇒ **exit code เพียงอย่างเดียวแยกไม่ออก** ต้องใช้ "บรรทัดสรุปที่ test runner ผลิตเอง" (`OK`/`FAILED` ของ unittest · `N passed/failed` ของ pytest) เป็นประตูบังคับ
- **Correct Pattern/Solution:** (1) ทุก harness **ต้องมี regex ประตู** `PYTEST_SUMMARY_RE` / `UNITTEST_SUMMARY_RE` — ไม่เจอ = `infra` **ไม่ว่า exit code จะเป็นอะไร** (2) **anchor ที่แทนที่หลายบรรทัดต้องกินบรรทัดปิด (`)` / `]` / `}`) มาด้วยเสมอ** แล้วเขียนคอมเมนต์กำกับไว้ในไฟล์ harness (3) 🔴 **รายงานผลแยก INFRA ออกจาก SURVIVE ให้ชัดในบรรทัดสรุป** และ **พิมพ์รายละเอียดของ INFRA/SURVIVE/STALE ท้ายสุด** — อย่าให้ตัวเลขรวมกลืนความล้มเหลวประเภทนี้
- **Rule:** (1) 🔴 **"ไม่มีหลักฐานว่าเทสต์รัน" ≠ "เทสต์จับได้"** — การอ่าน infra พังเป็นผลบวกคือผลบวกลวงที่อันตรายที่สุดในงาน mutation testing (2) 🔴 mutant ที่ล้มเหลวเพราะ **ภาษาผิด (SyntaxError/ImportError) ไม่ใช่เพราะพฤติกรรมผิด** = ผลทดลองเสีย ต้องแก้ anchor แล้วรันใหม่ **ห้ามนับเป็น CATCH** (3) ตรวจ anchor หลายบรรทัดด้วยการนับ `count == 1` **ก่อน** เขียนไฟล์ และถ้า mutant สร้างโค้ดที่คอมไพล์ไม่ผ่าน ให้ถือว่านั่นคือความผิดของ harness ไม่ใช่ของเทสต์
- **Tests:** `bot_discord/tests/_mutation_pdf_attach.py` BM12 (หลังแก้ anchor = CATCH · ก่อนแก้ = INFRA)
- **Date Added:** 2026-09-16

### 🪤 anchor สั้นที่ **เหมือนกันเป๊ะในสองฟังก์ชัน** ⇒ AMBIG · harness จะ "ไม่ทดสอบอะไรเลย" แต่รายงานว่าผ่าน
- **Context/Problem:** N1/N2 ของ `backend/tests/_mutation_discord_txn_docs.py` เล็งบล็อก
  ```
  if receipt_nos:
      payload["receipt_nos"] = receipt_nos
  ```
  ซึ่ง `notify_payments_confirmed` (F5/PR-3) มี **เหมือนกันทุกไบต์** กับ `notify_new_finance` (F6/PR-6) — เป็นผลจาก "ลอกรูปจากของเดิม" ซึ่งเป็นสิ่งที่เราตั้งใจทำ
- **Root Cause:** การ **ลอกรูปแบบเดิมโดยเจตนา** (เพื่อไม่ให้สัญญาเก่าเปลี่ยน) ทำให้โค้ดสองที่เหมือนกัน ⇒ anchor ที่อ้างถึง "รูปที่ลอกมา" **ไม่ unique โดยธรรมชาติ** · และถ้า harness ใช้ `.replace()` ทั้งไฟล์ mutating ทั้งสองที่ ผลที่ได้คือ **mutant สองตัวพร้อมกัน** ซึ่งอาจทำให้เทสต์ล้มด้วยเหตุอื่น ⇒ ดูเหมือน "จับได้" ทั้งที่พิสูจน์ไม่ได้ว่าจับ *กลไกที่ตั้งใจ*
- **Correct Pattern/Solution:** ลาก **บรรทัดที่ทำให้บริบทไม่ซ้ำ** เข้ามาใน anchor — ในเคสนี้คือบรรทัด `await cls._publish("FINANCE_TRANSACTION", …)` ที่มีชื่อ event ต่างกัน:
  ```python
  _INSERT_KEY  = '        if receipt_nos:\n            payload["receipt_nos"] = receipt_nos\n'
  _PUBLISH_TXN = '        await cls._publish("FINANCE_TRANSACTION", server_id, payload,\n'
  # anchor = _INSERT_KEY + _PUBLISH_TXN   ← ตอนนี้ unique
  ```
  แล้ว **ตรวจ `count == 1` ด้วยสคริปต์ก่อนรัน** (harness มีด่าน AMBIG อยู่แล้ว — ใช้มัน อย่าข้าม)
- **Rule:** (1) 🔴 **ก่อนเขียน anchor ให้ grep ข้อความนั้นทั้งไฟล์** — ถ้าเจอ > 1 ที่ ต้องเติมบริบทให้ unique **ทันที** อย่ารอให้ harness ฟ้อง (2) 🔴 **AMBIG ต่างจาก STALE**: STALE = ตกยุค, AMBIG = ยังเจอแต่ **พิสูจน์ไม่ได้ว่า mutate อะไร** — ทั้งคู่ต้องหยุด ไม่ใช่ "รันต่อแบบเดา" (3) 🔴 **การลอกรูปโค้ดจากฟังก์ชันเดิมเป็นสิ่งที่ถูกต้อง** แต่ต้องรู้ว่า **มันสร้าง anchor ที่ซ้ำโดยธรรมชาติ** ⇒ harness ของฟีเจอร์ที่ "ลอกรูป" ต้องใส่บริบทที่แยกฟีเจอร์ (ชื่อ event/ชื่อฟังก์ชัน) ลงใน anchor เสมอ (4) 🟡 จำนวน mutant ที่จับได้ **ไม่ได้บอกความครอบคลุม** — มันบอกแค่ "ในบรรดาตัวที่เลือกมา จับได้กี่ตัว"
- **Tests:** `backend/tests/_mutation_discord_txn_docs.py` N1, N2 (anchor ที่มี `_PUBLISH_TXN` = CATCH · anchor สั้น = AMBIG)
- **Date Added:** 2026-09-16

### 🧱 "จอขาว" ที่ไม่มี error ฝั่งเซิร์ฟเวอร์ = `response_model` ตัดคีย์ → Vue **throw ตอน render** → ทิ้งทั้งหน้า (ครั้งที่ 4 และเป็นครั้งแรกที่ถึงมือผู้ใช้)
- **Context/Problem:** ผู้ใช้รายงานบนมือถือ (Android/Chrome) ว่า *"กดดูใบสำคัญจ่ายแล้วไปหน้าขาว ๆ แปลก ๆ"* — หน้าค้างที่ skeleton `v-if="isLoading"` ("กำลังโหลดข้อมูล") บนพื้นขาว · **ไม่มี error ใน network tab, ไม่มี 5xx, log ฝั่งเซิร์ฟเวอร์สะอาด และเทสต์ 1,100+ บรรทัดของฟีเจอร์นี้เขียวทั้งหมด**
  🔎 ต้นเหตุ: `ReceiptDetailResponse` (`models/finance_schemas.py`) ประกาศไว้แค่ 4 ฟิลด์ **ไม่ได้ประกาศฟิลด์ของใบสำคัญเลย** (9 ตัว: `budgets`/`category_name`/`approver_name`/`attachment_count`/`account_name`/`account_kind`/`bank_name`/`bank_account_no`/`bank_account_name`) ทั้งที่ `_shape_receipt_detail` ตั้งค่าครบทุกคีย์พร้อมคอมเมนต์กำกับว่า *"ทุกคีย์ถูกตั้ง **เสมอ**"*
  ⇒ พิสูจน์ในคอนเทนเนอร์: `ReceiptDetailResponse.model_validate(payload)` แล้วเทียบคีย์ — `ถูกตัดทิ้ง: ['account_kind','account_name','approver_name','attachment_count','bank_account_name','bank_account_no','bank_name','budgets','category_name']`
  ⇒ ฝั่งหน้าจอ `detail.budgets` เป็น `undefined` ⇒ `ReceiptDetail.vue` เข้าถึง `detail.budgets.length` **throw ระหว่าง render** ⇒ Vue ทิ้ง subtree ทั้งหน้า เหลือแต่สถานะ `isLoading` ค้าง
- **Root Cause:** **สามกลไกซ้อนกัน** และต้องแยกให้ออก ไม่งั้นแก้ผิดจุด:
  1. `response_model=` เป็น **ตัวกรองขาออก** — คีย์ที่โมเดลไม่ประกาศถูกทิ้ง **เงียบ ๆ** (ไม่มี warning ไม่มี error) ⇒ ดู `docs/rules/backend.md`
  2. ฝั่ง Vue: property access บน `undefined` **ในเทมเพลต** ไม่ได้เป็นแค่ค่าผิด — มัน **throw** และ Vue ทิ้ง subtree ⇒ อาการที่ผู้ใช้เห็นคือ "หน้าค้าง/จอขาว" ไม่ใช่ "ช่องว่าง"
  3. 🔴 **เทสต์เขียวเพราะทุกเทสต์ของใบสำคัญวิ่งผ่านเส้นทาง `GET /{no}/pdf` ซึ่งไม่ประกาศ `response_model`** (คืน binary stream) ⇒ **เส้นทาง PDF กับเส้นทาง JSON ใช้ service ตัวเดียวกันแต่ผ่านชั้น serialization คนละแบบ** ⇒ เทสต์ของเส้นทางหนึ่ง **พิสูจน์อะไรเกี่ยวกับอีกเส้นทางไม่ได้เลย**
  📌 นี่เป็นครั้งที่ 4 ของคลาสนี้ในโปรเจกต์ (`BatchPaymentConfirmResponse` → `TransactionCreateResponse` → `ReceiptResponse.is_receipt` → `ReceiptDetailResponse`) แต่ครั้งนี้ต่างจากสามครั้งก่อนตรงที่ **ผู้ใช้เห็น** เพราะปลายทางเป็นการ throw ไม่ใช่แค่ค่าที่หายไป
- **Correct Pattern/Solution:**
  - แยกฟิลด์ของใบสำคัญออกเป็น **`VoucherFields`** แล้วให้ `ReceiptDetailResponse(ReceiptListItem, VoucherFields)` สืบทอด — ชนิดเอกสารใหม่ที่ใช้ฟิลด์ชุดเดียวกัน (`ReceiptBatchDetailResponse.receipts`) ได้ไปด้วย **โดยอัตโนมัติ** และมีที่เดียวให้เพิ่มฟิลด์
  - 🔴 **คีย์ที่ "ไม่มีค่า" ต้องเป็น `null`/`[]` ไม่ใช่ "ไม่มีคีย์"** — สองอย่างนี้แยกกันไม่ออกเลยจากฝั่งหน้าจอ (ทั้งคู่กลายเป็น `undefined`) ⇒ `_shape_receipt_detail` ตั้งครบทั้งสองสาขาอยู่แล้ว สิ่งที่ขาดคือ **การประกาศที่ชั้น response model**
  - 🔴 `budgets` ต้องเป็น **ลิสต์ว่าง = "ไม่อยู่ในงบที่ตั้งไว้"** ซึ่งต่างจาก "ยังไม่ได้ตั้งงบ" ⇒ ห้ามให้คีย์นี้หายไปแล้ว frontend ตีความเป็นอย่างใดอย่างหนึ่ง
  - 🔴 เทสต์ที่คุมสัญญานี้ **ต้องยิงผ่าน HTTP JSON** (`GET /finance/receipts/{no}`) — และให้เขียนเทสต์คู่กันสำหรับ **ทุกเส้นทางที่ใช้ response model ตัวเดียวกัน** (`receipt-batches/{id}` ที่นี่) เพราะการสืบทอดช่วยได้แค่ครึ่งเดียว อีกครึ่งคือ `SELECT` ที่ต้องมีคอลัมน์ครบ (`R.voucher_snapshot` เคยตกหล่น → `budgets = []` + `account_kind = None` เงียบ ๆ = หน้าจอพิมพ์ "ไม่อยู่ในงบประมาณที่ตั้งไว้" ซึ่ง **โกหก**)
- **Rule:** (1) 🔴 **ทุกครั้งที่ service ตั้งคีย์ใหม่ ต้องถามว่า "คีย์นี้รอด `response_model` ของ **ทุก** route ที่คืนโมเดลนี้ไหม"** — ไม่ใช่แค่ route ที่เพิ่งแก้ (2) 🔴 **เทสต์ที่ยิงเส้นทาง PDF ไม่นับเป็นเทสต์ของสัญญา JSON** — ถ้า route คู่กันใช้ service เดียวกันแต่มี/ไม่มี `response_model` ต่างกัน ให้เขียนเทสต์ **ทั้งสองเส้น** (3) 🔴 `.length`/`[0]` บนคีย์ที่ backend "รับประกัน" ให้เขียน **ไม่มี `?.` โดยเจตนา** — ให้มัน throw แล้วรู้ตัว ดีกว่าเติม `?.` แล้วเงียบ ๆ ตกลงสาขาที่พิมพ์ข้อความผิด (4) 🟡 อย่าเติม `?.` เพื่อ "กันจอขาว" ก่อนรู้ต้นเหตุ — การกลบจะซ่อนบั๊กข้อมูลที่แย่กว่าจอขาว (ดูหัวข้อถัดไป)
- **Tests:** `backend/tests/test_finance_transaction_documents.py::test_voucher_detail_json_carries_every_snapshot_field` · `::test_detail_json_keeps_the_voucher_keys_on_every_document_type` (parametrize income/payment_voucher) · `::test_voucher_detail_json_reports_an_unknown_account_kind_verbatim` · `backend/tests/test_finance_receipt_batches.py::test_batch_detail_carries_the_voucher_fields_of_its_members`
- **Mutation:** `backend/tests/_mutation_detail_response_fields.py` M1–M5 (ถอดฟิลด์ออกจาก `VoucherFields`/`VoucherBudget`), M9–M10 (SELECT ตกหล่น / model แคบเกิน) — **10/10 CATCH**
- **Date Added:** 2026-09-16

### 🪤 `d.x === null` **ไม่จับ** `undefined` — ด่านที่เขียนว่า "ถ้าไม่มีค่า" แต่คืนสาขาผิดให้ **ทุกแถว**
- **Context/Problem:** `ReceiptDetail.vue`'s `voucherChannel` เขียนว่า `if (d.account_kind === null) return null` แล้วตกไปต่อท้ายด้วย `return 'โอนเข้าบัญชี'` ⇒ เมื่อ `account_kind` มาเป็น `undefined` (เพราะ `response_model` ตัดทิ้ง — ดูหัวข้อก่อนหน้า) การเทียบ `=== null` เป็น **false** ⇒ ใบสำคัญจ่าย**ทุกใบ** รวมใบที่จ่ายเงินสด ขึ้นว่า "โอนเข้าบัญชี" — **เอกสารบอกเงินสด แต่จอบอกโอน** ซึ่งเป็นข้อมูลผิดเงียบ ๆ ที่อันตรายกว่าจอขาว เพราะไม่มีใครรู้ว่าผิด
- **Root Cause:** `undefined` กับ `null` เป็นคนละค่าใน JS และ `=== null` แยกออกจากกัน **การเลือกใช้ `=== null` แทน falsy check คือการสมมติว่า "คีย์มีอยู่แต่ไม่มีค่า"** — สมมติฐานนั้นพังทันทีที่ชั้น serialization ตัดคีย์ทิ้ง (ซึ่งเป็นเรื่องปกติของ FastAPI/Pydantic) หรือเมื่อ TS ประกาศ optional field
- **Correct Pattern/Solution:** ใช้ falsy check (`!d.account_kind`) เมื่อเจตนาคือ "ไม่มีค่า/ไม่รู้จัก" — และสงวน `=== null` ไว้เฉพาะเมื่อ **ต้องการแยก `null` ออกจาก `undefined` จริง ๆ** (ซึ่งในโปรเจกต์นี้แทบไม่เคยจำเป็น เพราะสัญญาคือ "คีย์มีเสมอ ค่าเป็น `null`")
  ⚠️ **falsy check แก้ได้แค่ครึ่งเดียว** — `!d.account_kind` เป็นจริงเฉพาะ `undefined`/`null`/`''` **ไม่ใช่** `'e_wallet'` ⇒ ถ้าปล่อยให้ค่าที่ไม่รู้จัก "ตกไปสาขาสุดท้าย" มันจะถูกตีความเป็น `'โอนเข้าบัญชี'` อยู่ดี ⇒ ต้องมี **ด่านปิดท้ายแบบ whitelist** `if (d.account_kind !== 'transfer') return null` หลังสาขา `'cash'`
  🔴 ด่านนี้ **ตายที่ระดับชนิด** (`AccountKind = 'cash' | 'transfer'` ⇒ TS เห็นเป็น `never`) **แต่ไม่ตายที่ runtime** — ฝั่ง backend `VoucherFields.account_kind: Optional[str]` (**ไม่ใช่ `Literal`**) โดยเจตนา เพื่อให้ค่าใหม่ไม่ทำให้หน้า detail เป็น 500 ⇒ ค่าที่ TS ไม่รู้จักมาถึงที่นี่ได้จริง นี่คือจุดที่ "ชนิดฝั่ง client" กับ "สัญญาจริงของ API" ไม่ตรงกัน และ **ห้ามเชื่อชนิด**
  🔴 **แต่พอมี whitelist แล้ว falsy check กลายเป็นบรรทัดตาย — ต้องลบทิ้ง** ⇒ รหัสที่ส่งจริงคือ `if (!d) return null;` แล้วตามด้วยสาขา `'cash'` + whitelist เท่านั้น
  พิสูจน์ด้วย mutation ไม่ใช่ด้วยตา: สลับ `!d.account_kind` ↔ `d.account_kind === null` แล้ว **เทสต์เขียวทั้ง 8 ตัว** ⇒ ไล่หาคำตอบต่อจนพบว่าทั้งสองเวอร์ชันให้ผล **เหมือนกันทุกค่าบนโดเมน** `[None, '', 'cash', 'transfer', 'e_wallet', 'CASH', 'transfer ']` เมื่อมี whitelist อยู่ ⇒ เป็น **equivalent mutant ของแท้** ไม่ใช่เทสต์อ่อน
  ⇒ บทเรียนซ้อน: **เมื่อ mutant รอด ให้ถามว่า "เทสต์อ่อน" หรือ "โค้ดมีสองด่านที่ทำงานทับกัน"** — ถ้าอย่างหลัง ทางแก้ที่ถูกคือ **ลบด่านที่ซ้ำ** ไม่ใช่หาเทสต์มาเขียนให้มัน (หาไม่ได้ เพราะไม่มีพฤติกรรมให้จับ)
- **Rule:** (1) 🔴 **ก่อนเขียน `=== null` ให้ถามว่า "ค่านี้เป็น `undefined` ได้ไหม"** — ถ้าได้ (optional field / มาจาก API) ให้ใช้ falsy check (2) 🔴 **falsy check ไม่ใช่ whitelist** — ถ้าปลายทางของ `if` เป็นการ *อ้างข้อเท็จจริง* ("โอนเข้าบัญชี") ต้องมีด่าน `!== 'ค่าที่รู้จัก'` ปิดท้ายเสมอ (3) 🔴 **พอเพิ่มด่านที่กลืนเคสเดิมได้ครบ ต้องลบด่านเดิมที่ซ้ำออก** ไม่งั้นจะเหลือบรรทัดที่ mutation พิสูจน์ไม่ได้ว่ามีประโยชน์ (4) 🔴 **ค่าที่ไม่รู้จักต้องไม่ทำให้ทั้งหน้าพัง และต้องไม่ถูกแต่งขึ้นเอง** — `str` ที่ชั้น schema + whitelist ที่ชั้น UI ไม่ใช่ `Literal` + `=== 'x'` (5) 🧪 เทสต์ที่พิสูจน์ว่าด่านนี้มีฟัน: ยัดค่าที่ไม่รู้จักเข้า DB ตรง ๆ แล้วยืนยันว่าได้ 200 + ค่าตามจริง (ไม่ใช่ 500 และไม่ใช่การเดาค่า)
- **Tests:** `frontend/src/utils/__tests__/voucherChannel.spec.ts` (8 เคส — เคส `undefined` **ต้องแยกจาก `null`** ไม่งั้นเทสต์เขียวทั้งที่โค้ดเดิมก็เขียว) · `backend/tests/test_finance_transaction_documents.py::test_voucher_detail_json_reports_an_unknown_account_kind_verbatim`
- **Mutation:** `_mutation_detail_response_fields.py` M8 (ใส่ `pattern="^(cash|transfer)$"` ให้ `account_kind` ⇒ เทสต์ต้องล้ม) · ฝั่ง frontend F1–F5 (ถอด `!d` · ถอด whitelist · ถอดสาขา `'cash'` · ให้ค่าที่ไม่รู้จักตกไป `'โอน'` · ถอดตัวกรอง non-string) — **5/5 CATCH** หลังลบด่านซ้ำออกแล้ว (ก่อนลบ F1 รอด = equivalent mutant)
- **Date Added:** 2026-09-16

### 🪤 router ที่ **สร้าง response เอง** แทนที่จะคืน dict ของ service = คีย์ใหม่หายเงียบ ๆ ตลอดไป
- **Context/Problem:** `POST /classroom/join` (`routers/room_router.py`) ไม่ได้ `return result` แต่ประกอบ `JoinRoomResponse(...)` ขึ้นใหม่ทีละฟิลด์ ⇒ `room_name` ที่ `RoomManagementService.join_room` คืนมา **ทุกเส้นทาง** ไม่ถูกส่งต่อ · `JoinRoomResponse` ก็ไม่ได้ประกาศฟิลด์นั้น · ฝั่ง `Lobby.vue:227` ส่ง `result.room_name` เข้า `authStore.setRoom(...)` ทันทีที่เข้าห้องสำเร็จ ⇒ **ชื่อห้องกลายเป็น `undefined` และถูกเก็บลง localStorage โดยไม่มี error ใด ๆ** — ผู้ใช้เห็นชื่อห้องหายบนหัวจอจนกว่าจะรีเฟรช (ซึ่งรอบนั้นมาจาก API อื่นจึงมีค่า)
  🔎 ตรวจไม่เจอตอนคอมไพล์เพราะ `frontend/src/types/classroom.ts` ประกาศ `room_name: string` (**ไม่ใช่ `string | null`**) ตามคอมเมนต์ของมันเองที่อ้างว่า *"มาจาก dict ที่ `join_room` คืนค่า"* ⇒ **สัญญาฝั่ง TS เป็นคำโกหกที่เขียนด้วยความตั้งใจดี** และไม่มีอะไรตรวจสอบ
  🔎 เจอตอน **สแกนคู่ route** หลังแก้จอขาว: เทสต์ทุกตัวของ `/join` ยิงผ่าน `RoomManagementService.join_room` ตรง ๆ ไม่มีตัวใดยิง HTTP
- **Root Cause:** **router สองแบบในโปรเจกต์นี้ให้ความคุ้มครองไม่เท่ากัน** — แบบ `return result` ปล่อยให้ `response_model` เป็นตัวตัดสิน (เพิ่มคีย์ใน service = เพิ่มใน response ทันที เว้นแต่ `response_model` ตัด — อีกกับดักหนึ่ง) ส่วนแบบ **ประกอบเอง** จะ **ตรึงชุดคีย์ไว้ที่ router โดยที่ `response_model` ไม่มีทางเตือน** เพราะโมเดลก็ไม่ประกาศฟิลด์นั้นเช่นกัน ⇒ สองชั้นพร้อมใจกันทิ้ง และการทิ้งนี้ **เงียบทั้งสองชั้น**
- **Correct Pattern/Solution:** เติม `room_name` **ทั้งสองที่** — โมเดล (`JoinRoomResponse`) และจุดประกอบ response (`result.get("room_name")`) · ใช้ `.get()` ไม่ใช่ `["room_name"]` เพราะเป็นเส้นทาง "ขอเข้าร่วม" ที่ยังไม่ได้เป็นสมาชิก ก็ยังต้องได้ชื่อห้องกลับไป
  🔴 **ทางเลือกที่ถูกกว่าคือเปลี่ยน router ให้ `return result`** แล้วให้ Pydantic เป็นคนกรอง — แต่ **ห้ามทำในคอมมิตแก้บั๊ก** เพราะมันเปลี่ยนพฤติกรรมเมื่อ service เพิ่มคีย์ใหม่ (จะหลุดออกไปทั้งดุ้น) ⇒ เป็นการรีแฟกเตอร์ที่ต้องมีเทสต์คุมเอง
- **Rule:** (1) 🔴 **router ที่ประกอบ response เอง ต้องมีเทสต์ยิงผ่าน HTTP** — เทสต์ที่เรียก service ตรง ๆ พิสูจน์ไม่ได้ว่า router ส่งต่อครบ (2) 🔴 **เวลา service เพิ่มคีย์ใหม่ ให้ grep หา router ที่ประกอบ response ของโมเดลนั้น** แล้วเติมด้วยมือ · `response_model` ไม่เตือนในกรณีนี้ (3) 🔴 **TS interface ที่ประกาศฟิลด์เป็น non-optional ทั้งที่มาจาก API = คำโกหกที่คอมไพเลอร์เชื่อ** — ถ้าจะประกาศ `room_name: string` ต้องมีเทสต์ที่พิสูจน์ว่ามีค่าจริง
- **Tests:** `backend/tests/test_room.py::test_join_http_response_carries_the_room_name`
- **Mutation:** `_mutation_detail_response_fields.py` M6 (ถอด `room_name=result.get(...)` จาก router) · M7 (ถอด `room_name` จาก `JoinRoomResponse`) — **จับได้ทั้งคู่**
### 🎭 "ด่านกันซ้ำสองชั้นที่คืนผลเหมือนกันเป๊ะในระดับ API" — mutant ที่ปิดชั้นแรกจะ **รอด** ทั้งที่ช่องว่างไม่ได้อยู่ที่เทสต์
- **Context/Problem:** M4 ของ `_mutation_credits.py` ปิด `if existing_id is not None:` (`credits.py` — ด่าน idempotency_key ชั้นที่ 1 ของ `top_up_credit`) ⇒ เทสต์ทั้งไฟล์ (72 ตัว) **เขียวหมด** · เทสต์ที่มีอยู่ (`test_top_up_with_same_idempotency_key_is_not_a_second_payment`) ยืนยันครบว่าผู้ใช้ไม่ถูกหักเงินซ้ำ — และมันถูกต้อง · ปัญหาคือมัน **ผ่านได้ทั้งสองทาง**
- **Root Cause:** `top_up_credit` มีด่านกันซ้ำ **สองชั้น** และทั้งคู่ให้ผล **เหมือนกันเป๊ะในระดับ API**:
  - **ชั้นที่ 1** — อ่านก่อนเขียน เจอคีย์เดิม ⇒ คืนผลลัพธ์เดิม + `reused: true` (ไม่แตะ DB)
  - **ชั้นที่ 2** — `except asyncpg.UniqueViolationError` ที่ดัก **นอก** `conn.transaction()` ⇒ ไปหาแถวที่ชนะแล้วคืนผลเดียวกัน + `reused: true`
  ⇒ ไม่มีฟิลด์ใดใน response ต่างกันเลย · **สิ่งที่ต่างจริงคือ "ร่องรอย"**: ชั้นที่ 2 ต้อง rollback ทั้ง transaction ซึ่ง **รวมบรรทัด audit ที่เขียนไปแล้ว** ⇒ คำขอที่จบที่ชั้นที่ 2 **ไม่มีร่องรอยใน `audit_logs` เลย** ทั้งที่ระบบตอบ 200 และตั้งใจบันทึกทุกครั้งที่รับเงิน (ธง `reused` เขียนไว้ที่ `credits.py:221` ด้วยซ้ำ)
- **Correct Pattern/Solution:** 🔑 **เมื่อสองเส้นทางให้ผลลัพธ์เท่ากัน ให้เลื่อนไปยืนยัน "ผลข้างเคียงที่ไม่ควรเท่ากัน" แทน** — ในเคสนี้คือร่องรอย audit:
  ```python
  async def _reused_flags():
      rows = await conn.fetch(
          """SELECT new_values->>'reused' AS reused FROM audit_logs
             WHERE room_id = $1 AND entity_type = 'STUDENT_CREDIT'
             ORDER BY created_at, id""", room_id)
      return [r["reused"] for r in rows]

  assert await _reused_flags() == ["false"]        # ครั้งแรก
  ... ยิงซ้ำคีย์เดิม ...
  assert await _reused_flags() == ["false", "true"]  # 🔑 ต้องมี **สอง** บรรทัด
  ```
  เทสต์นี้เป็นตัวเดียวที่แยก "ถูกกันที่ชั้นที่ 1" ออกจาก "ถูกกันที่ชั้นที่ 2" ได้ ⇒ หลังเพิ่ม M4 พลิกเป็น **CATCH**
  ⚠️ `audit_logs.new_values` เป็น **JSONB** ⇒ query ด้วย `new_values->>'reused'` ได้ (คอลัมน์นี้เป็น JSONB จริง ต่างจาก `metadata` ที่ asyncpg คืนเป็น `str`)
- **Rule:** (1) 🔴 **mutant ที่ "รอด" ไม่ได้แปลว่าเทสต์อ่อนเสมอ — ต้องพิสูจน์ก่อนว่าโค้ดสองทาง "เทียบเท่ากันจริง" หรือแค่ "เทียบเท่าในสิ่งที่เทสต์มอง"** (2) 🔴 **เทสต์ที่ยืนยันแค่ response ของเส้นทางที่มี guard ซ้อนกัน คือเทสต์ที่พิสูจน์ไม่ได้ว่า guard ตัวไหนทำงาน** ⇒ ต้องหา **ผลข้างเคียงที่ guard ทั้งสองทำไม่เหมือนกัน** (ร่องรอย audit / row ที่ถูกเขียน / ลำดับที่กิน) มาเป็นตัวชี้ (3) 🔴 **`except UniqueViolationError` ที่ไม่มี SAVEPOINT จะ rollback ทั้ง transaction** ⇒ ทุกอย่างที่เขียนไปก่อนหน้าหายหมด · นี่ไม่ใช่แค่เรื่อง exception แต่เป็น **ความต่างที่สังเกตได้** ซึ่งต้องมีเทสต์คุม (4) 🟡 คอมเมนต์ที่พิสูจน์ความเทียบเท่า **ต้องมีกลไกใน harness รองรับ** ไม่งั้นมันเป็นแค่คำอ้าง — ดูบทเรียนถัดไป
- **Tests:** `backend/tests/test_finance_credits.py::test_repeated_top_up_leaves_an_audit_row_flagged_reused` (เพิ่มใหม่) · `_mutation_credits.py` M4 = CATCH (ก่อนหน้า = SURVIVE 72 passed)
- **Date Added:** 2026-09-16

### 🟡 harness ที่ไม่มีสถานะ "เทียบเท่า" จะรายงาน equivalent mutant เป็น **ความล้มเหลว** — และคอมเมนต์ที่พิสูจน์ไว้จะไม่มีผลอะไรเลย
- **Context/Problem:** `_mutation_credits.py` รู้จักแค่ CATCH / SURVIVE / INFRA · M9 (ปิด idempotency ชั้นแรกของใบ DEP) เป็น equivalent mutant ที่ **มีคอมเมนต์พิสูจน์ครบถ้วนอยู่ในไฟล์แล้ว** (ผู้เรียกมีเพียงรายเดียว + `top_up_credit` return เร็วที่ idempotency_key ก่อนสร้าง transaction ⇒ `existing` ไม่มีทางไม่เป็น `None` ผ่านเส้นทางที่มี route จริง) — แต่ harness พิมพ์ **`❌ รอด`** ⇒ คนอ่านเห็น "รอด 1" แล้วสรุปว่ามีช่องว่างของเทสต์ **ทั้งที่ไม่มี** · และคอมเมนต์นั้นก็ **ไม่เคยถูกบังคับใช้** เพราะไม่มีโค้ดอ่านมัน
- **Root Cause:** harness ไม่มีที่ให้ **ประกาศความคาดหวัง** ⇒ สถานะ "รอด" ถูกตีความเป็นความล้มเหลวเสมอ · ยิ่งไปกว่านั้นตัว **ข้อความ verdict** ยังคงเป็นถ้อยคำของเส้นทาง catch ⇒ เกิดบรรทัดที่ **ขัดกันเองในตัว**: `🟡 M9 …: รอด ❌ เทสต์หลอกตัวเอง`
- **Correct Pattern/Solution:** เติมสมาชิกตัวที่ 6 `expect` แล้ว normalize ค่าเริ่มต้น **โดยไม่แตะแถวเดิมแม้แต่ไบต์เดียว**:
  ```python
  MUTATIONS = [m if len(m) == 6 else (*m, "catch") for m in MUTATIONS]
  ```
  แล้วแยกสถานะเป็น 4 ทาง พร้อม **ดักเคสตรงข้าม**:
  ```python
  if infra:                       status, icon = "INFRA", "🛑"
  elif expect == "equiv":
      status = "SURPRISE" if caught_by else "EQUIV"
      icon   = "⚠️" if caught_by else "🟡"
  else:                           status, icon = ("CATCH","✅") if caught_by else ("SURVIVE","❌")
  ```
  🔑 **`SURPRISE` จำเป็นพอ ๆ กับ `EQUIV`** — mutant ที่ **ถูกจับทั้งที่ประกาศว่าเทียบเท่า** แปลว่าคำอ้างนั้น **ผิด** (หรือมีเทสต์ใหม่มาคุมมันแล้ว) ⇒ ต้อง exit ≠ 0 และพิมพ์รายละเอียด ไม่ใช่รายงานเป็น CATCH แล้วผ่านไป (ไม่งั้นคำอ้างที่ผิดจะมีชีวิตต่อไปเรื่อย ๆ)
  🔑 **ข้อความ verdict ต้องผูกกับ status ไม่ใช่ผูกกับ `caught_by`** — รื้อ `verdict` ให้เป็นกลาง (`"รอด"`) ตอนจับผล แล้วค่อยแต่งถ้อยคำตาม status ทีหลัง
  🔑 `EQUIV` ต้อง **ไม่ถูกนับเป็นความล้มเหลว** และ **ไม่ถูกพิมพ์ในบล็อกรายละเอียดท้ายสุด** (ซึ่งมีไว้สำหรับสิ่งที่ต้องลงมือแก้) · แต่ต้องมีตัวเลขของตัวเองในบรรทัดสรุป
- **Rule:** (1) 🔴 **ทุก harness ต้องมีกลไก "ประกาศความคาดหวัง" และต้องมีสถานะ EQUIV แยกจาก SURVIVE** — ไม่มี = ตัวเลข "รอด" จะปน "ช่องว่างจริง" กับ "เทียบเท่าที่พิสูจน์แล้ว" เข้าด้วยกันจนแยกไม่ออก (2) 🔴 **คอมเมนต์ที่พิสูจน์ความเทียบเท่าโดยไม่มีโค้ดรองรับ = คำอ้างลอย ๆ** — ต้องมีธง `expect` ที่บังคับใช้จริง (3) 🔴 **declared-equivalent ที่ถูกจับ ต้องเป็นความล้มเหลวของ "คำอ้าง" ไม่ใช่ความสำเร็จ** ⇒ มีสถานะ `SURPRISE` และ exit ≠ 0 (4) 🔴 **ข้อความที่พิมพ์ต้องไม่ขัดกับไอคอนของตัวเอง** — `🟡` แล้วต่อด้วย `❌ เทสต์หลอกตัวเอง` คือบั๊กชนิดเดียวกับที่ทั้งงานนี้ตั้งใจกำจัด (5) 🟡 **การเพิ่มสมาชิกใน tuple ต้อง normalize ค่าเริ่มต้น** ไม่ใช่แก้แถวทั้ง 14 ด้วยมือ — แก้มือแล้วลืมแถวเดียวคือ harness พังทั้งตัว (`ValueError: too many values to unpack`) และต้องอัปเดต **ทุกจุดที่ unpack** ให้ตรงกัน
- **Tests:** `backend/tests/_mutation_credits.py` (M9 = EQUIV · M4 = CATCH · สรุป `จับได้ 1/2 | รอด 0 | เทียบเท่า 1 | คำอ้าง equiv ถูกหักล้าง 0 | infra พัง 0` · exit 0)
- **Date Added:** 2026-09-16

### 🛠️ เปรียบเทียบกิจกรรม (Intersection/Union/ลบ) + แผนภาพเวน - **ค่า `datetime-local` ถูกเก็บเป็นสตริงดิบใน JSONB ⇒ ต้องจัดรูปแบบตอน "อ่าน" โดยยึด declared type ไม่ใช่เดาจากรูปร่างค่า**
- **Context/Problem:** ฟิลด์ที่ผู้จัดกิจกรรมสร้างเอง (`metadata.dynamic_fields`) ชนิด `datetime` ถูกเก็บค่าลง `activity_participants.metadata['df_N']` **ตรง ๆ ตามที่ `<input type="datetime-local">` ส่งมา** คือ `"2026-10-01T13:00"` ⇒ ตอน export Excel เซลล์ก็ได้สตริงนั้นทั้งสภาพ · ครูเปิดไฟล์แล้วอ่านไม่ออกว่าเป็นวันไหน (และ `T` กลางสตริงทำให้เข้าใจว่าเป็นรหัสอะไรสักอย่าง) · ผู้ใช้ขอไว้ว่าต้องออกมาเป็น `1 ตุลาคม 2569 13:00 น.`
  🔎 บั๊กเดียวกันนี้กระทบ **ทั้ง export เดี่ยวและ export รวม** — แก้ที่เดียวไม่พอ
- **Root Cause:** ตอน **เขียน** ค่าถูกเก็บแบบ round-trip ได้ (สตริง ISO) ซึ่งถูกต้องสำหรับเก็บ · แต่ตอน **อ่าน** ไม่มีใครแปลงกลับเป็นรูปแบบที่คนอ่าน ⇒ **"เก็บให้เครื่องอ่าน" กับ "แสดงให้คนอ่าน" เป็นคนละความรับผิดชอบ** และไม่มีชั้นไหนรับผิดชอบอันหลัง
  🔎 และการ "เดาจากรูปร่างค่า" (`ถ้าดูเหมือน ISO ก็แปลง`) เป็นทางตัน: ฟิลด์ชนิด `input` ของครูก็บังเอิญพิมพ์ `2026-10-01` ได้ ⇒ จะถูกแปลงมั่วทั้งที่ผู้ใช้ตั้งใจให้เป็นข้อความ
- **Correct Pattern/Solution:** แยกโมดูลกลาง `backend/services/activity/thai_date.py` (ไม่ผูกกับ MRO ของ mixin — ทั้ง export เดี่ยวและรวมต้องเรียกได้) แล้วเพิ่ม `_format_typed_value(field, value, dynamic_types)` ที่ตัดสินจาก **`dynamic_fields[].type == 'datetime'` ที่ประกาศไว้** (บวกคีย์เดิม `check_in_time`):
  ```python
  if (dynamic_types or {}).get(field) == "datetime" or field == "check_in_time":
      return format_thai_datetime(value)
  return value   # ชนิดอื่น/ค่าที่ parse ไม่ได้ → คืนเดิมไม่แตะ
  ```
  🔴 **naive = เวลานาฬิกาไทยอยู่แล้ว** (ค่ามาจาก `datetime-local` ของผู้ใช้ไทย) ⇒ `_render` เลื่อนเฉพาะเมื่อ `dt.tzinfo is not None` — **ห้าม `.astimezone()` บนค่า naive ตรง ๆ** ไม่งั้นเวลาไทย 13:00 จะกลายเป็น 06:00
  🔴 **วันที่ล้วนต้องไม่ถูกเติม `00:00 น.`** — `datetime.fromisoformat('2026-10-01')` *สำเร็จ* (ได้เที่ยงคืน) ⇒ ต้องแยกด้วย `_is_date_only` **ก่อน** แล้วส่งเข้า `format_buddhist_date` ไม่งั้นผู้ใช้ที่กรอกแค่วันที่จะเห็นเวลาปลอมโผล่มา
  🔴 **ค่าที่ parse ไม่ได้ต้องคืนเดิม** (`"หลังเลิกเรียน"`, `""`, `None`) — ฟิลด์เหล่านี้เป็น free text ได้ การกลืนค่าเป็นค่าว่างคือการทำข้อมูลหาย
- **Rule:** (1) 🔴 **ค่าที่ "เก็บให้เครื่อง" ต้องมีจุดแปลงเป็น "รูปแบบคนอ่าน" ที่ชัดเจน ไม่ใช่พึ่งดวงตาว่ามันดูอ่านออก** (2) 🔴 **กรองด้วย declared type เสมอเมื่อค่าอยู่ในฟิลด์ที่ผู้ใช้พิมพ์เองได้** — เดาจากรูปร่างค่าคือการแก้ที่สร้างบั๊กใหม่ (3) 🔴 **naive datetime ในระบบนี้ = เวลานาฬิกาไทย** ห้าม `.astimezone()` ตรง ๆ (4) 🔴 **แก้การจัดรูปแบบในไฟล์ export ต้องแก้ให้ครบทุกจุดที่อ่านค่า** — เดี่ยวกับรวมเป็นคนละลูป (ตรงกับบทเรียน "แก้ให้ครบทุกจุดในไฟล์เดียว") (5) 🟡 ทุก assertion เชิงลบต้องมีคู่บวก — เทสต์ต้องมีเคส `type: 'input'` ที่ค่าเป็น ISO เหมือนกันแล้ว **ต้องไม่ถูกแปลง** เพื่อพิสูจน์ว่ากรองด้วย declared type จริง
- **Tests:** `backend/tests/test_activity_compare.py` (กลุ่ม datetime: `DATETIME_FIELD` จัดรูปแบบ / `INPUT_FIELD` ไม่ถูกแตะ / `+00:00`/`Z` เลื่อนเป็น +7 / `"หลังเลิกเรียน"` คงเดิม)
- **Date Added:** 2026-09-19

### 🛠️ เปรียบเทียบกิจกรรม (Intersection/Union/ลบ) + แผนภาพเวน - **endpoint ที่เปิดด้วย `require_member` ต้องคืน "allowlist ของชื่อ" ไม่ใช่ participant record แล้วหวังว่า `response_model` จะกรอง**
- **Context/Problem:** `POST /activities/compare` ต้องเปิดให้ **สมาชิกห้องทุกคน** อ่าน (เป็นข้อมูลรายชื่อเพื่อการมองเห็น เหมือน `get_activity`) แต่ `activity_participants` ที่ JOIN มากับ `users` มีฟิลด์ Type A (PII) ติดมาด้วย (`blood_group`, `shirt_size`, `food_insensitivity` ฯลฯ)
- **Root Cause:** ทางเลือกที่ดูง่ายคือ `return {"regions": [...records ทั้งก้อน...]}` แล้วให้ `response_model` ตัดฟิลด์ที่ไม่ประกาศ — **แต่นั่นคือการพึ่งด่านที่เคยล้มเหลวมาแล้ว 5 ครั้งในโปรเจกต์นี้** และที่แย่กว่าคือมันกลับทิศ: `response_model` เป็น **allowlist ขาออก** ที่ตกลงว่าอะไร "ออกได้" ไม่ใช่ด่านที่รับประกันว่าอะไร "ไม่รั่ว" · วันที่ใครเพิ่มฟิลด์ PII ใหม่แล้วประกาศในโมเดล (เพื่อ endpoint อื่น) ฟิลด์นั้นจะไหลออกทางนี้ทันทีโดยไม่มีสัญญาณ
- **Correct Pattern/Solution:** ให้ **service** คืนสำเนาที่กรองแล้วด้วย allowlist ของตัวเอง (`sets.slim_member` — เฉพาะ 8 ฟิลด์ชื่อ) แล้ว **ไม่เรียก `_mask_participants_pii` เลย** เพราะไม่มี PII ตั้งแต่ต้นทาง
  ```python
  COMPARE_MEMBER_FIELDS = ("student_id", "student_no", "first_name", "last_name",
                           "nickname", "first_name_en", "last_name_en", "nickname_en")
  ```
  🔴 และ `except Exception` สุดท้ายของ route นี้ **ห้าม echo `str(e)`** — ต่างจาก route export ที่ทำได้ เพราะ route ถูกเรียกโดยสมาชิกธรรมดา ⇒ ข้อความอย่าง DSN/hostname จะถึงมือคนที่ไม่ควรเห็น
- **Rule:** (1) 🔴 **ข้อมูลที่ออกจาก endpoint ต้องถูกเลือกที่ service ด้วย allowlist ของตัวเอง** — `response_model` เป็นสัญญา ไม่ใช่ด่านความปลอดภัย (2) 🔴 **route ที่สิทธิ์ต่ำกว่าต้องไม่ echo `str(e)`** (3) 🟡 endpoint อ่านอย่างเดียวไม่ต้องเขียน audit log — อย่าเขียนเพราะ "รู้สึกว่าครบ" (จะกลายเป็น noise ที่กลบร่องรอยจริง)
- **Tests:** `backend/tests/test_activity_compare.py` (assert ว่า body **ไม่มี** คีย์ PII + ยืนยันว่าคีย์ที่ควรมีอยู่ครบหลังผ่าน serialization)
- **Date Added:** 2026-09-19

### 🛠️ เปรียบเทียบกิจกรรม (Intersection/Union/ลบ) + แผนภาพเวน - **`flatten_members` อ่าน metadata ผิดกิจกรรม เพราะ record ที่ติดมากับ region มีแค่ของ "กิจกรรมแรกที่เจอ"**
- **Context/Problem:** เทสต์ `test_export_combined_activity_fields_toggle_and_prefix` ล้มด้วย `assert '20:00' == '08:30'` — คอลัมน์ฟิลด์เฉพาะกิจกรรมของ **ทั้งสองกิจกรรม** แสดงค่าเดียวกันคือของกิจกรรมแรก
- **Root Cause:** `build_regions` จัดกลุ่มคนตาม mask โดยเก็บ `seen[student_id] = record` **ตัวแรกที่เจอ** (จำเป็น เพราะคนเดียวกันมีหลาย record — หนึ่งต่อกิจกรรม) · ต่อมา `flatten_members` คัดลอก record เดียวนั้นติดตัวคนไป ⇒ `_combined_field_value` อ่าน `df_1` จาก record ของกิจกรรม A แม้กำลังเขียนคอลัมน์ของกิจกรรม B
  🔎 จุดที่หลอกตา: โครงสร้าง `{"members": [...]}` **ดูเหมือน** มีข้อมูลครบของทุกกิจกรรม ทั้งที่จริงมีแค่กิจกรรมเดียว ⇒ รหัสที่ "อ่านจาก region" จึงดูถูกต้องสมบูรณ์
- **Correct Pattern/Solution:** `flatten_members(regions, members_by_activity=None)` join กลับกับ record รายกิจกรรม แล้วแนบ `person["records_by_activity"] = {activity_id: record}` ⇒ `_combined_field_value` อ่านจาก `records_by_activity[entry["activity_id"]]` (ถอยไปใช้ `person` ถ้าไม่มี)
  ```python
  record = (person.get("records_by_activity") or {}).get(entry["activity_id"], person)
  ```
- **Rule:** (1) 🔴 **เมื่อโครงสร้างข้อมูล "ยุบรวม" หลายแหล่งเป็นชิ้นเดียว ต้องเขียนไว้ให้ชัดว่ายุบแล้วเหลืออะไร** — ไม่งั้นโค้ดที่อ่านต่อจะเข้าใจผิดอย่างมั่นใจ (2) 🔴 **คอลัมน์ที่ผูกกับ entity ต้องอ่านค่าจาก record ของ entity นั้น** ไม่ใช่จาก record ที่ "ติดมา" กับ container (3) ✅ เทสต์ที่จับบั๊กนี้ได้เป็นเทสต์ที่ **seed ค่าต่างกันจริงในสองกิจกรรม** (08:30 กับ 20:00) — ถ้า seed ค่าเดียวกันจะผ่านทั้งที่โค้ดผิด ⇒ **ข้อมูลเทสต์ที่แยกแยะไม่ได้ = เทสต์ที่พิสูจน์ไม่ได้**
- **Tests:** `backend/tests/test_activity_compare.py::test_export_combined_activity_fields_toggle_and_prefix` · `::test_export_combined_activity_field_blank_for_non_member`
- **Date Added:** 2026-09-19

### 🛠️ เปรียบเทียบกิจกรรม - **พิกัดป้ายบนแผนภาพต้อง "พิสูจน์ด้วยคณิตศาสตร์" ไม่ใช่ดูจากภาพ — ป้ายชี้ผิดภูมิภาคคือบั๊กที่หน้าจอดูปกติทุกอย่าง**
- **Context/Problem:** แผนภาพเวนวาดมือด้วย SVG ⇒ ตำแหน่งป้ายของแต่ละภูมิภาค (7 ตำแหน่งเมื่อเลือก 3 กิจกรรม) เป็นตัวเลขที่ต้องฮาร์ดโค้ด เพราะภูมิภาคที่เกิดจากวงกลมตัดกันไม่มี "จุดกึ่งกลาง" ที่คำนวณจาก DOM ได้
- **Root Cause:** ตัวเลขพิกัด **ผิดแล้วจับไม่ได้ด้วยตา** — หน้าจอยังสวย กดได้ ไม่มี error ใน console แต่ชื่อคนไปโผล่ผิดวง ⇒ ครู export ผิดกลุ่มโดยเชื่อแผนภาพ · และการ "ดูภาพแล้วรู้สึกว่าโอเค" พิสูจน์ไม่ได้และพลาดทันทีที่ใครขยับพิกัดเป็นสิบ pixel
- **Correct Pattern/Solution:** แยกเรขาคณิตออกเป็นโมดูลบริสุทธิ์ `frontend/src/utils/activityDiagram.ts` แล้วเขียนเทสต์ที่ **ยืนยันด้วยคณิตศาสตร์** ว่าจุด anchor ของ mask นั้นอยู่ในวงตามบิตของ mask **เท่านั้น**:
  ```ts
  const inside = (p, c, r) => Math.hypot(p[0]-c[0], p[1]-c[1]) < r
  expect(centers.map(c => inside(point, c, r) ? 1 : 0))
    .toEqual(centers.map((_, i) => (mask >> i) & 1 ? 1 : 0))
  ```
  เทสต์ยังบังคับด้วยว่า (1) mask ของ N=2/N=3 มี **ครบ** 3/7 ภูมิภาค (2) วงกลมทุกวงอยู่ใน canvas (3) **วงต้องทับกันจริง** (`0 < ระยะห่าง < 2r`) — ข้อนี้จับเคสที่ไม่มีใครคิดถึง: ถ้าเอา N=3 ไปวางเป็นสามเหลี่ยมด้านยาว ภูมิภาคกลางจะ **ว่างเปล่าทางเรขาคณิต** ⇒ ป้ายกลางลอยนอกวงทั้งสาม (4) `regionMask` ตรงกับบิตที่ backend ใช้ (บิตที่สาม = 4 ไม่ใช่ 3 — *ไม่ใช่* ลำดับ "ตัวเดี่ยวก่อน แล้วคู่")
  🔴 บิตต้องคิดจาก **กิจกรรมที่เรียงตาม id** ทั้งสองฝั่ง (`sets.build_regions` กับ `regionMask`) — ไม่งั้นกิจกรรมที่ 3 กับคู่ (1,2) จะสลับ mask กัน
- **Rule:** (1) 🔴 **พิกัด/เรขาคณิตที่ฮาร์ดโค้ดต้องมีเทสต์เชิงคณิตศาสตร์ ไม่ใช่เทสต์ "คืนค่าเท่าที่เขียนไว้"** (เทสต์หลังคือการลอกโค้ดมาไว้ในเทสต์) (2) 🔴 **แยกเรขาคณิตออกจากคอมโพเนนต์** เพื่อให้เทสต์ได้โดยไม่ต้อง mount (3) 🔴 **การจับคู่ "ชุด ↔ ตำแหน่ง" ที่พึ่ง "ลำดับ" ต้องเขียนลำดับนั้นให้ชัดทั้งสองฝั่ง** (4) 🟡 คลาส Tailwind ที่ใช้วาด SVG (`fill-*`/`stroke-*`) ต้องเป็น **literal ในไฟล์** และควร grep ในไฟล์ CSS ที่ build แล้วเพื่อยืนยันว่า JIT คอมไพล์จริง — `fill-brand-700` ไม่มีในชีตสรุปใด ๆ ถ้าเขียนเป็นสตริงประกอบ
- **Tests:** `frontend/src/utils/__tests__/activityDiagram.spec.ts` (27 เคส)
- **Date Added:** 2026-09-19

### 🛠️ เปรียบเทียบกิจกรรม - **ข้อความไทยไม่มีช่องว่างระหว่างคำ ⇒ เบราว์เซอร์ตัดบรรทัด "กลางชื่อ" ได้ — และ compiler ของ Vue ตัดช่องว่างตัวคั่นทิ้งจนไม่เหลือจุดตัดบรรทัดเลย**
- **Context/Problem:** ผู้ใช้รายงานว่า "บนคอมรายชื่อเป็นลิสต์เดียวยาว ๆ และมีการตัดชื่อ" ทั้งที่โค้ดฝั่งหน้าเขียนว่า `{{ names.join(', ') }}` ธรรมดา ๆ ซึ่ง **ทฤษฎีแล้วตัดบรรทัดได้เอง** ⇒ เป็นบั๊กที่อ่านโค้ดแล้ว "ดูถูกต้อง" ทั้งสองฝั่ง
- **Root Cause:** สองกลไกที่แยกกัน แต่รวมกันแล้วทำให้อ่านชื่อคนไม่ออก
  1. 🔴 **ภาษาไทยไม่มีช่องว่างระหว่างคำ** ⇒ UAX #14 ให้เบราว์เซอร์หาจุดตัดบรรทัดด้วย **พจนานุกรม/พยางค์** ⇒ ชื่อคนถูกตัด **กลางชื่อ** ได้ ("สมชาย" ขึ้นบรรทัดบน "สม" ตกบรรทัดล่าง "ชาย") ผู้ใช้เห็นชื่อขาดและแยกไม่ออกว่าชื่อไหนจบตรงไหน
  2. 🔴 **`whitespace: 'condense'` ของ Vue compiler ตัดช่องว่างท้าย element ทิ้ง** ⇒ `<span>, </span>` ที่ตั้งใจให้เป็นตัวคั่น **เหลือแค่ `,` ไม่มีช่องว่าง** ⇒ ไม่เหลือจุดตัดบรรทัดแม้แต่จุดเดียว ⇒ ทั้งรายชื่อกลายเป็นแถวเดียวยาวล้นจอ
- **Correct Pattern/Solution:** แยกเป็นคอมโพเนนต์ `RegionMemberNames.vue` ที่บังคับสองอย่างคู่กัน
  ```html
  <span class="whitespace-nowrap">{{ name }}</span>
  <span v-if="index < names.length - 1">{{ ', ' }}</span>
  ```
  - `whitespace-nowrap` ที่ **แต่ละชื่อ** ⇒ ชื่อหนึ่งไม่ถูกตัดกลางคำเด็ดขาด (ชื่อที่ยาวเกินคอลัมน์ยอมให้ล้นออกเล็กน้อย ดีกว่าตัดกลางคำ)
  - ตัวคั่นต้องเป็น **interpolation** `{{ ', ' }}` — ถ้าเขียนเป็นข้อความตรง ๆ (`, `) Vue จะ trim ทิ้ง
- **Rule:** (1) 🔴 **ข้อความไทยต้องคุมจุดตัดบรรทัดเอง อย่าปล่อยให้เบราว์เซอร์ตัดตามพจนานุกรม** — ทุกครั้งที่แสดง "รายชื่อคน" ให้ห่อแต่ละชื่อด้วย `whitespace-nowrap` + คั่นด้วยช่องว่าง (2) 🔴 **ห้ามเขียนตัวคั่นที่มีช่องว่างเป็นข้อความตรง ๆ ในเทมเพลต Vue** — ต้องเป็น interpolation ไม่งั้นช่องว่างถูก condense ทิ้งแบบเงียบ ๆ (3) 🔴 **เทสต์ที่ยืนยันได้คือเทสต์ที่ตรวจ "ชิ้นส่วน DOM" ไม่ใช่ `wrapper.text()`** — การ assert ข้อความรวมผ่านทั้งที่ช่องว่างหาย เพราะ `'สม,หญิง'` กับ `'สม, หญิง'` ต่างกันแค่ช่องเดียวที่ตามองข้าม ⇒ ต้องอ่าน `root.children` แล้วแยก "ชื่อ" กับ "ตัวคั่น" ออกมาแล้ว assert
  ⚠️ **jsdom ไม่มี layout engine** ⇒ พิสูจน์ไม่ได้ว่าจริง ๆ เบราว์เซอร์ตัดบรรทัดตรงไหน สิ่งที่พิสูจน์ได้คือ **กลไกที่ทำให้ตัดได้** (nowrap + ช่องว่าง) — ต้องเขียนข้อจำกัดนี้ไว้ในเทสต์ ไม่ใช่ปล่อยให้อ่านเป็น "พิสูจน์แล้วว่าตัดบรรทัดสวย"
- **Tests:** `frontend/src/components/activities/__tests__/RegionMemberNames.spec.ts`
- **Date Added:** 2026-09-19

### 🛠️ เปรียบเทียบกิจกรรม - **ป้ายบน SVG ต้องมี "เพดานความกว้าง/ความสูง" และพิสูจน์ว่าทุกคู่ไม่ทับกันได้โดยไม่ต้องรู้ข้อมูล**
- **Context/Problem:** ผู้ใช้ขอให้ป้ายบนแผนภาพแสดงชื่อให้ครบทุกคน (เดิมย่อเป็น 3 ชื่อ + `+N`) ⇒ ต้องให้ป้ายสูงขึ้น/กว้างขึ้นได้
- **Root Cause:** ป้ายแต่ละอันวางที่ anchor ของภูมิภาคตัวเอง ระยะห่างระหว่าง anchor ที่ใกล้กันที่สุดเมื่อเลือก 3 กิจกรรมคือ **150 หน่วย** ⇒ ถ้าป้ายโตเกินครึ่งของระยะนั้น ป้ายจะ **ทับกัน** แล้วอ่านชื่อผิดภูมิภาค ซึ่งเป็นความผิดพลาดแบบเดียวกับ "พิกัดป้ายผิด" — หน้าจอดูปกติ ไม่มี error
  🔎 จุดที่หลอกตา: ตอนมีชื่อไม่กี่ชื่อป้ายเล็ก **ดูไม่มีปัญหาเลย** ⇒ บั๊กจะโผล่เฉพาะกับห้องที่มีคนเยอะ (ซึ่งเป็นเคสจริงที่ครูใช้ และเป็นเคสที่คนเขียนเทสต์มักไม่ seed)
- **Correct Pattern/Solution:** จำกัด `PILL_MAX_W = 130` (< 150) และ `PILL_MAX_LINES = 2` แล้วพิสูจน์ด้วย **"กรอบใหญ่ที่สุดที่เป็นไปได้"** ซึ่งคำนวณจาก anchor ล้วน ๆ **ไม่ต้องรู้ว่ามีสมาชิกกี่คน**:
  ```ts
  export function maxPillBox(count: number, mask: number): PillBox | null
  // เทสต์: ทุกคู่ของ mask ต้องไม่ทับกัน + ทุกกรอบต้องอยู่ใน canvas
  ```
  การจัดบรรทัดทำในฟังก์ชันบริสุทธิ์ `layoutPill(names)` ที่ **ตัดชื่อท้ายบรรทัดออกก่อนเติม `+N`** — ถ้าเติมเลย ตัวเลข "ยังมีอีก N คน" จะถูก `fitLine` ตัดทิ้ง ⇒ รายชื่อขาดโดยไม่มีอะไรบอก
- **Rule:** (1) 🔴 **กรอบที่โตได้ต้องมีเพดาน และเพดานต้องพิสูจน์ได้จากค่าคงที่ ไม่ใช่จากข้อมูลตัวอย่าง** — "ผมลองกับ 3 คนแล้วไม่ทับ" ไม่ใช่การพิสูจน์ (2) 🔴 **การย่อข้อความ (truncate) ต้องมาพร้อมตัวเลขบอกว่าตัดไปเท่าไร และตัวเลขนั้นต้องไม่ถูกตัดทิ้งเอง** (3) ✅ ป้ายคือ "ป้ายแผนภาพ" ไม่ใช่รายชื่อ — ข้อมูลครบต้องอยู่ในที่ที่รับประกันได้ (`<title>`/aria ของป้าย + รายการภูมิภาคด้านล่าง) ไม่ใช่ยัดในป้าย (4) 📱 **จอแคบให้ใช้ "ความกว้างขั้นต่ำ + เลื่อนแนวนอน" ไม่ใช่ "ซ่อน" และไม่ใช่ "ย่อจนอ่านไม่ออก"** — ซ่อนแล้วผู้ใช้ไม่รู้ว่ามีของที่เขาขอ; ย่อจาก 640px → 340px ทำให้ตัวอักษร 11px เหลือ ~5.8px
- **Tests:** `frontend/src/utils/__tests__/activityDiagram.spec.ts` (`maxPillBox` / `layoutPill` / `pillBaselineY`)
- **Date Added:** 2026-09-19

### 🕶️ `tsconfig` ที่ `extends` แล้ว **เขียน `include` ทับ** ⇒ ambient declaration หายจากโปรเจกต์ทดสอบ — type-check แดงแต่ `dev` ทำงานปกติ
- **Context/Problem:** ตรวจระบบ 2026-09-23 (L3) — เขียนเทสต์ตัวแรกที่ import `@/stores/auth` (`frontend/src/stores/__tests__/auth.spec.ts`) แล้ว `npm run type-check` แดงทันทีด้วย
  `TS7016: Could not find a declaration file for module 'thai-address-database'` **ชี้ไปที่ `Onboarding.vue` ซึ่งไม่ได้ถูกแก้เลยแม้แต่บรรทัดเดียว**
  🔎 อันตรายเป็นพิเศษเพราะ `npm run dev` และ `npm run build` ของแอปยังทำงานปกติ ⇒ อาการเดียวที่เห็นคือ CI แดง ซึ่งถ้าไม่มี CI (ดู T7) จะไม่มีใครรู้เลยจนกว่าจะมีคนบังเอิญรัน `type-check`
- **Root Cause:** `tsconfig.vitest.json` `extends` จาก `tsconfig.app.json` แต่ **เขียน `include` ทับทั้งก้อน**:
  ```json
  // tsconfig.app.json    → "include": ["env.d.ts", "src/**/*", "src/**/*.vue"]
  // tsconfig.vitest.json → "include": ["src/**/__tests__/*", "env.d.ts"]   ← ทับของเดิม
  ```
  คอมเมนต์เดิมเขียนว่า *"Application code imported in tests is automatically included via module resolution"* — **จริงสำหรับไฟล์ที่ถูก `import` แต่ไม่จริงสำหรับ ambient declaration** เพราะ `src/types/thai-address-database.d.ts` ไม่มีไฟล์ไหน import มันจึงไม่ถูกดึงเข้ามาในโปรเจกต์ vitest เลย
  🔑 **ทำไมเพิ่งโผล่ตอนนี้:** เทสต์ 9 ตัวเดิมไม่มีตัวไหนแตะ store/router ⇒ `Onboarding.vue` ไม่เคยเข้าโปรเจกต์ vitest มาก่อน พอเทสต์ใหม่ import `@/stores/auth` → `@/router` → `import('@/views/auth/Onboarding.vue')` (dynamic import ก็นับ) ⇒ กราฟถูกดึงเข้ามาครั้งแรก
- **Correct Pattern/Solution:** ambient `.d.ts` ต้อง **ระบุ path ตรง ๆ** ในทุกโปรเจกต์ที่ต้องเห็นมัน
  ```json
  "include": ["src/**/__tests__/*", "src/**/*.d.ts", "env.d.ts"]
  ```
  🔑 วิธีหาให้แน่ว่าโปรเจกต์ไหนพัง — **รันแยกโปรเจกต์ อย่าเดาจาก output ของ `--build`** (มันรวม error ของทุกโปรเจกต์มาที่เดียว):
  ```bash
  npx vue-tsc -p tsconfig.app.json    --noEmit   # ✅ ผ่าน (include src/**/* ⇒ เห็น shim)
  npx vue-tsc -p tsconfig.vitest.json --noEmit   # ❌ แดง 2 จุด ⇒ ชี้ชัดว่าเป็นโปรเจกต์นี้
  ```
- **Rule:** (1) 🔴 **`extends` ที่เขียน `include` ทับ = สูญเสีย glob เดิมทั้งก้อนโดยไม่มีอะไรเตือน** — ก่อนเพิ่ม/แก้ `include` ให้เทียบกับโปรเจกต์แม่เสมอ (2) 🔴 **ambient declaration ไม่ใช่ module** — ถ้าไม่มีใคร `import` มันจะไม่มีวันถูกดึงเข้ามา ต้องอยู่ใน `include` เท่านั้น (3) ✅ **`--build` รวม error หลายโปรเจกต์ ⇒ รันแยก `-p` เพื่อระบุตัวต้นเหตุ** ไม่ใช่เดาจากบรรทัดที่ error ชี้ (4) ✅ **เทสต์ที่ import store/router จะลาก view ทั้งกราฟเข้ามา** — คาดไว้ล่วงหน้าว่าอาจเปิดปัญหาที่ซ่อนอยู่ในโปรเจกต์ทดสอบ
- **Tests:** `frontend/src/stores/__tests__/auth.spec.ts` (ตัวที่ทำให้กราฟถูกดึงเข้ามาครั้งแรก) — พิสูจน์ด้วย `npx vue-tsc -p tsconfig.vitest.json --noEmit` ก่อน/หลังแก้
- **Date Added:** 2026-09-25

### 🫥 ฟังก์ชันที่ "กลืน error แล้วไม่บอกใคร" = **สถานะว่างสองความหมายที่แยกออกจากกันไม่ได้**
- **Context/Problem:** ตรวจระบบ 2026-09-23 (L3) — `authStore.fetchProfile()` เป็น `void` และกลืน error ด้วย `console.error` เฉย ๆ ⇒ `Onboarding.vue` ขึ้น **ฟอร์มว่างเปล่า** โดยไม่บอกอะไร เมื่อดึงโปรไฟล์ไม่สำเร็จ
  🔎 **ผู้ที่ได้รับผลกระทบจริงคือคนที่มีข้อมูลอยู่แล้ว** — ล็อกอินเครื่องใหม่ หรือเน็ตสะดุดตอนเปิดหน้า (ซึ่งเกิดทุกครั้งที่ deploy เพราะ backend รีสตาร์ท) ⇒ เข้าใจว่า "ข้อมูลหาย" แล้ว **กรอกทับข้อมูลเดิมของตัวเอง** เพราะหน้าจอไม่แสดงอะไรผิดปกติเลย
- **Root Cause:** ผู้เรียกแยก **"ดึงเสร็จและยังไม่มีข้อมูล"** กับ **"ดึงไม่สำเร็จ เลยยังไม่มีข้อมูล"** ไม่ออก เพราะทั้งสองกรณีทิ้ง store ไว้ในสภาพเดียวกันเป๊ะ (ค่าว่าง) — ข้อมูลที่ใช้แยกถูกกลืนไปกับ `console.error`
  ⚠️ **มุมที่มองข้ามง่าย:** ปัญหาไม่ใช่ "ไม่มี error handling" — มี `catch` ครบ และมี `finally` ที่ปลดล็อกฟอร์มพร้อมคอมเมนต์อธิบายเจตนาด้วยซ้ำ ⇒ **โค้ดดูตั้งใจดีแล้ว** สิ่งที่ขาดคือ "การส่งต่อความล้มเหลวให้ผู้ที่ต้องตัดสินใจจากมัน"
- **Correct Pattern/Solution:** ให้ฟังก์ชัน **คืนค่าที่บอกผล** แล้วให้ผู้เรียกเลือกนโยบายเอง
  ```ts
  const fetchProfile = async (): Promise<boolean>   // true = ไม่มีความล้มเหลว · false = ดึงไม่สำเร็จ
  ```
  - ⚠️ **ห้ามเปลี่ยนเป็น throw แทน** — มีผู้เรียก 11 จุดทั่วแอป (layout, callback, lobby) ⇒ จุดที่ไม่ได้เตรียมรับจะกลายเป็น unhandled rejection
  - ⚠️ **`true` ของเส้นทาง "ถูกข้าม" (ไม่มี token / มีคำขอค้างอยู่) ต้องนิยามให้ชัด** ว่าแปลว่า "ไม่มีอะไรต้องรายงาน" ไม่ใช่ "ดึงข้อมูลมาแล้ว" — เขียนใน docstring ไม่งั้นผู้เรียกที่ตามมาจะตีความผิด
  - 🔑 **การล้มเหลวต้องไม่ล้างค่าเดิม** — ข้อมูลเก่าที่จริง ดีกว่าฟอร์มว่าง (ถ้าล้าง จะกลายเป็นข้อมูลหายจริง ซึ่งแย่กว่าเดิม)
  - 🔑 **ต้องมีทางออกให้ผู้ใช้** — กล่องยืนยันมีทั้ง "ลองใหม่" **และ** "กรอกเอง" ไม่งั้นคนที่ Backend ล่มถาวรจะออนบอร์ดไม่ได้เลย
- **Rule:** (1) 🔴 **ความล้มเหลวที่ถูกกลืน = สถานะที่ตีความได้สองทาง ⇒ ต้องส่งต่อให้ผู้ที่มีอำนาจตัดสินใจ** (2) 🔴 **`void` + `console.error` ไม่ใช่ error handling** — มันคือการซ่อน ถ้าผู้เรียกต้องตัดสินใจจากผลลัพธ์ ต้องคืนค่า (3) ✅ **เทสต์ที่พิสูจน์เรื่องนี้ได้ต้องยืนยัน "สิ่งที่ผู้ใช้เห็น" ไม่ใช่แค่ค่าที่คืน** — เขียนเทสต์ premise ที่ยืนยันว่าค่าที่อ่านจาก store แยกสองกรณีไม่ออกจริง (ถ้าวันหนึ่งมีคนใส่ fallback จนแยกออกได้ เทสต์นี้จะเตือนให้กลับมาทบทวนว่ายังต้องมีค่าที่คืนไหม)
- **Tests:** `frontend/src/stores/__tests__/auth.spec.ts` (6 ตัว · ถอดการแก้ออก (`return true/false` → `undefined`) แล้วรันซ้ำ → **5/6 fail**; ตัวที่ยังผ่านคือเทสต์ premise ซึ่งถูกต้อง เพราะมันยืนยันเฉพาะสิ่งที่มองเห็นจาก store ไม่ได้ขึ้นกับค่าที่คืน)
- **Date Added:** 2026-09-25

### 🔢 `ast` `col_offset` เป็น **byte offset (UTF-8)** ไม่ใช่ offset ตัวอักษร — พังเงียบในไฟล์ภาษาไทย
- **Context/Problem:** เขียนสคริปต์แปลง call site ของบอท 44 จุด (M10) โดยใช้ `ast` หาขอบเขตของ "อาร์กิวเมนต์ตัวแรก" แล้วแทรก `embed=...(`, `)` ตรงตำแหน่ง `args[0].col_offset` / `args[0].end_col_offset`
  อาการ: ไฟล์ที่เขียนออกมา **parse ไม่ผ่าน** และวงเล็บปิดไปโผล่ **ท้ายบรรทัด** แทนที่จะปิดหลังสตริง
  ```
  return await interaction.followup.send(embed=info_embed("🎉 ยังไม่มีกิจกรรม...ครับ", ephemeral=True)
                                                  ^ SyntaxError: invalid syntax
  ```
  🔎 **ทำไม `col_offset` (ตัวเปิด) ดูเหมือนถูก แต่ `end_col_offset` (ตัวปิด) ผิด:** ตัวเปิดอยู่หลัง `send(` ซึ่งเป็น ASCII ล้วน ⇒ byte offset == offset ตัวอักษร บังเอิญตรง · ตัวปิดอยู่ **หลัง** ข้อความไทย ⇒ ไม่ตรง
- **Root Cause:** CPython เก็บ `col_offset`/`end_col_offset` เป็น **UTF-8 byte offset** (ระบุในเอกสารตั้งแต่ 3.8) ส่วนการ slice สตริงใน Python นับเป็น **ตัวอักษร**
  ⇒ ไฟล์นี้เป็นภาษาไทย และอักขระไทยกิน **3 byte/ตัว** ⇒ offset เพี้ยนแบบคูณสาม
  ตัวอย่างจริง (บรรทัด 114 ตัวอักษร แต่ 191 byte): `end_col_offset` = **173** ในขณะที่ตำแหน่งตัวอักษรจริงอยู่ราว 100
  ⚠️ **นี่คือ "พังเงียบ" ไม่ใช่ "พังทันที":** ตราบใดที่ข้อความก่อนจุดตัดเป็น ASCII ล้วน โค้ดจะดูถูกต้อง — บั๊กจะรออยู่ในโค้ดและโผล่เฉพาะกับข้อความที่มีอักขระนอก ASCII **และ** อยู่หลังจุดที่ตัด
- **Correct Pattern/Solution:** แปลง byte offset → offset ตัวอักษรเสมอก่อนใช้กับสตริง
  ```python
  def pos(lineno: int, byte_col: int) -> int:
      line = lines[lineno - 1]                      # มี \n ต่อท้ายได้ ไม่กระทบ
      char_col = len(line.encode("utf-8")[:byte_col].decode("utf-8"))
      return starts[lineno - 1] + char_col
  ```
- **Rule:** (1) 🔴 **ห้ามเอา `col_offset`/`end_col_offset` ไป slice สตริงตรง ๆ ถ้าไฟล์อาจมีอักขระนอก ASCII** — decode ผ่าน byte ก่อน (2) ✅ **`ast.get_source_segment(src, node)` ปลอดภัยกว่า** เพราะไลบรารีจัดการ offset ให้เอง — ใช้เมื่อต้องการ *อ่าน* โค้ด (3) ✅ **ยืนยันผลด้วย `ast.parse` ของไฟล์ที่เขียนออกมาเสมอ** ก่อนจะไปดู diff — ในเคสนี้ syntax check จับได้ทันทีที่รัน `--apply` ครั้งแรก และ **ไม่มีไฟล์ใดถูกเขียนลงดิสก์** เพราะ error เกิดก่อนบรรทัด `write` (4) ⚠️ **สคริปต์แปลงโค้ดควร parse ไฟล์ผลลัพธ์ก่อนเขียนทับ** — ถ้าเขียนก่อนแล้วค่อยตรวจ จะเหลือไฟล์พังค้างไว้
- **Tests:** `bot_discord/tests/test_reply_embed.py` (รันหลังแปลง — 93/93 ผ่าน) + `ast.parse` ทุกไฟล์ที่แก้ 8/8 ผ่าน · ตรวจซ้ำด้วยสคริปต์ AST ว่า **เหลือ `send` ที่ไม่ใช้ embed 0 จุด**
- **Date Added:** 2026-09-25

### 💬 ข้อความ error ที่ความยาวมาจากปลายทาง = ข้อความที่ Discord ปฏิเสธ **ทั้งใบ**
- **Context/Problem:** ตรวจระบบ 2026-09-23 (M10) — บอทตอบกลับด้วยข้อความดิบ (`content=`) **44 จุดใน 8 ไฟล์** ในนั้น **21 จุดเป็น `f"❌ {e}"** โดย `e` มาจากชั้น API ⇒ ครูกดคำสั่งแล้ว **เงียบสนิท** ทั้งที่งานข้างหลังอาจสำเร็จแล้ว
- **Root Cause:** `content=` ของ Discord จำกัด **2,000 ตัวอักษร** และเมื่อเกิน **API ปฏิเสธทั้งข้อความ** (HTTP 400 `Invalid Form Body` / code 50035) → discord.py โยน `HTTPException`
  🔴 **`HTTPException` ไม่ใช่ `APIException`** ⇒ `except APIException` ที่คำสั่งเหล่านี้ใช้ดักอยู่ **ไม่จับ** ⇒ error หลุดพ้นไปทั้งดุ้น (รูปแบบเดียวกับ H8)
  🧨 **เข้าถึงได้โดยไม่มีใครทำอะไรผิด:** Traefik/proxy ตอบหน้า HTML แทน JSON ตอน backend ล่ม · traceback หลุด · backend ตอบ JSON ก้อนใหญ่ ⇒ เกิน 2,000 ทั้งนั้น
  ⚠️ **ที่สุดของกับดัก:** `discord.py` **ไม่ตรวจเพดานฝั่ง client เลย** — สร้าง `Embed(description="x"*5000)` ได้เงียบ ๆ ไม่มี exception ให้ดัก ⇒ เทสต์ที่คาดหวัง `ValueError` จะ **ผ่านแบบหลอก ๆ** เพราะไม่มีอะไรโยนให้ดัก
- **Correct Pattern/Solution:** รวมข้อความตอบกลับทุกจุดไว้ที่ **บ้านหลังเดียว** (`services/reply_embed.py`) แล้วบังคับเพดานที่นั่น
  ```python
  error_embed(f"❌ {e}")     # → clip() ที่ 1,000 ตัวอักษร (แน่นกว่าเพดาน 4,096)
  success_embed / warning_embed / info_embed
  ```
  - 🔑 **ย้ายเข้า embed = ยกเพดานขึ้นเท่าตัว** (2,000 → 4,096) ไม่ใช่แค่เปลี่ยนภาชนะ — และเป็นเหตุผลว่าทำไม `content=` ไม่ควรรับข้อความที่ความยาวไม่รู้ล่วงหน้า
  - 🔑 **งบ error แน่นกว่าปกติโดยเจตนา** — error 4,000 ตัวอักษรในมือครูอ่านไม่รู้เรื่อง ส่วนที่เกิน 1,000 แทบไม่เคยมีข้อมูลที่ต้องใช้ตัดสินใจ มีแต่ stack trace
  - ⚠️ **กัน embed ว่างเปล่าด้วย** — `f"❌ {e}"` ที่ `e` เป็นสตริงว่าง ได้ `"❌ "` ⇒ ถ้าปล่อยเป็น description ว่างจะเจอ HTTP 400 อีกทาง ("Cannot send an empty message")
  - 🔑 **เลือกสีตามความหมาย ไม่ใช่ emoji ที่นำหน้า** — `🗑️ ลบงาน ... ทิ้งแล้ว` และ `⏰ เปลี่ยนเวลา...เรียบร้อยแล้ว` ขึ้นต้นด้วยถังขยะ/นาฬิกา แต่เป็น "สำเร็จ" ทั้งคู่ ⇒ กฎอัตโนมัติตาม emoji ให้สีผิด 10 จุด ต้องอ่านข้อความจริงแล้วตัดสินรายจุด
  - ⚠️ **ไม่ใส่ `title` โดยปริยาย** — ข้อความเดิมมี emoji นำอยู่แล้ว (`"❌ ..."`) ใส่ title ทับจะได้ emoji ซ้ำสองที่
- **Rule:** (1) 🔴 **ข้อความที่ความยาวมาจากปลายทางต้องถูกจำกัดก่อนส่งเสมอ** — และจำกัดที่จุดเดียว ไม่ใช่กระจาย 44 ที่ให้เชื่อว่าทำถูก (2) 🔴 **`except APIException` ไม่ครอบ `HTTPException`** — เพดานที่เกินจะกลายเป็น "บอทไม่ตอบ" ที่ไม่มีร่องรอยในโค้ด (3) ✅ **เทสต์ต้อง "วัดค่าจริง" ไม่ใช่ "ดัก exception"** เมื่อไลบรารีไม่ตรวจให้ — เขียนเทสต์ premise ที่พิสูจน์ว่าไม่มีใครตรวจ แล้วจึงวัดความยาวของ embed ที่สร้างเสร็จ (4) ✅ **`content=` ควรถูกแทนด้วย embed ทั้งโปรเจกต์** ไม่ใช่แค่จุดที่พบปัญหา — บั๊กชนิดนี้เลือกจุดเกิดเอง
- **Tests:** `bot_discord/tests/test_reply_embed.py` (19 ตัว · ทำลาย `clip` → **14/19 ล้ม** ตัวที่รอดคือเทสต์ premise + ตัวที่ไม่เกี่ยวกับการตัด ซึ่งถูกต้อง) · `docker run --rm -e API_KEY=test-api-key … python -m unittest discover -s tests -t .` → **93/93 ผ่าน** · ตรวจซ้ำด้วย AST ว่าเหลือ `send` ที่ไม่ใช้ embed **0 จุด**
- **Date Added:** 2026-09-25

### 🛠️ `SELECT *` ไหลลง `audit_logs` - **ตาราง audit คือสำเนาข้อมูลส่วนบุคคลทั้งก้อน และผู้เรียกมี 31 จุด ⇒ ต้องดักที่ "ขอบเขตการเขียน log" ไม่ใช่ที่ผู้เรียก**
- **Context/Problem:** การตรวจระบบเมื่อ 2026-09-23 พบว่า `auth_service.process_user_login` ใช้ `SELECT * FROM users` แล้วส่งทั้งแถวเข้า `old_values` ของ `audit_logs` ⇒ **ข้อมูลสุขภาพ เบอร์โทรผู้ปกครอง วันเกิด และที่อยู่ของนักเรียน** ถูกคัดลอกไปอยู่ในตาราง audit (พบ `congenital_disease` 456 แถว, `phone_number_parent` 459 แถว) โดยไม่มีใครรู้ตัว
- **Root Cause:** สองชั้นที่ผลักความรับผิดชอบหากันไปมา
  1. 🔴 **`SELECT *` ที่ต้นทาง** — ผู้เขียนเดิมตั้งใจแค่ "หาว่ามี user นี้ไหม" แต่การเขียนสั้น ๆ ด้วย `SELECT *` ดึงคอลัมน์ส่วนตัวทั้ง 20+ คอลัมน์มาโดยปริยาย แล้ว `dict(row)` ก็พาไปลง log ต่อ
  2. 🔴 **`AuditLogger` ไม่มีด่านอะไรเลย** — มัน serialize ทุกอย่างที่ผู้เรียกส่งมา (`json.dumps(old_values, default=str)`) ด้วยเหตุผลว่า "audit ต้องครบ" ⇒ ไม่มีชั้นใดรับผิดชอบเรื่องความเป็นส่วนตัว
  🔎 **จุดที่หลอกตาและทำให้รอดสายตามาได้:** `audit_logs` *เป็นตารางที่ควรมี* และ *การ log ครบถ้วนเป็นสิ่งที่ docs สั่งไว้* ⇒ ไม่มีใครอ่านโค้ดแล้วสะดุด เนื่องจาก "ทำตามกฎ" ทุกบรรทัด ความเสียหายอยู่ที่ **ที่เก็บ** ไม่ได้อยู่ที่การกระทำ
  🔎 **ทำไมแก้ที่ `SELECT *` อย่างเดียวไม่พอ:** ผู้เรียก `service_logger.log()` มี **31 จุด** และ `grep old_values=` โผล่ในทุกโมดูล ⇒ คนถัดไปที่เขียน `old_values=dict(row)` จะเปิดรูเดิมอีก การแก้ทีละผู้เรียกคือการพึ่งวินัยของคนที่ยังไม่เกิด
- **Correct Pattern/Solution:** แก้สองชั้น โดยชั้นที่สองคือชั้นที่รับประกันได้
  ```python
  # ชั้น 1 — ต้นทาง: ระบุคอลัมน์เท่าที่ใช้
  _IDENTITY_COLS = "id, email, google_id, discord_id"
  existing_by_provider = await conn.fetchrow(
      f"SELECT {_IDENTITY_COLS} FROM users WHERE ...")

  # ชั้น 2 — ปลายทาง (core/logger.py): ทุกคนต้องผ่านด่านนี้
  old_values = redact_sensitive(old_values)
  new_values = redact_sensitive(new_values)
  ```
  - `redact_sensitive()` ไล่ลงทั้ง dict/list ที่ซ้อน ⇒ ครอบทั้ง `{"existing_by_provider": {...}}` และ `{"items": [{...}]}`
  - ใช้ **`"[REDACTED]"` แทนการลบคีย์ทิ้ง** — audit ต้องยังตอบได้ว่า "มีคนแก้ฟิลด์นี้" ซึ่งเป็นสาระของ audit แค่ไม่ต้องรู้ค่า (ลบคีย์ทิ้ง = ทำให้ log ตอบคำถามเดิมไม่ได้)
  - ต้องมี **pattern match** ด้วย (`password|secret|token|api_?key|_hash$`) ไม่ใช่แค่รายชื่อคีย์ตายตัว ⇒ คีย์ที่ยังไม่เกิดวันนี้ (`refresh_token`, `student_password`) ถูกปกปิดอัตโนมัติ โดยไม่ต้องมีใครมาจำได้ว่าให้มาเพิ่มชื่อ
  - `redact_sensitive()` **ต้องไม่ mutate input** — ผู้เรียกหลายเจ้ายังใช้ค่าจริงต่อหลัง log (เช่น `link_oauth_account` เอา `old_user['phone_number']` ไป `COALESCE` ต่อ)

  **ล้างย้อนหลัง** — `backend/scripts/purge_audit_pii.py` เรียก `redact_sensitive()` **ตัวเดียวกับ logger** ไม่เขียนกฎซ้ำเป็น SQL เพราะกฎสองชุดจะเพี้ยนออกจากกันในอนาคต (และ `jsonb_set` เติมคีย์ที่ไม่มีอยู่จริงได้ ⇒ ต้อง `?|` กรองก่อน)
- **Rule:** (1) 🔴 **ห้ามใส่ `SELECT *` ในเส้นทางที่ค่าจะไหลลง `audit_logs`** — ระบุคอลัมน์เสมอ (2) 🔴 **ด่านความเป็นส่วนตัวต้องอยู่ที่ `AuditLogger.log()` ชั้นเดียว** ไม่ใช่ที่ผู้เรียก เพราะผู้เรียกเพิ่มได้เรื่อย ๆ แต่ด่านเดียวคุมได้ทั้งหมด (3) 🔴 **การปกปิดต้องไม่ mutate payload ของผู้เรียก** (4) ⚠️ **การปกปิดที่ชั้น log ต้องไม่แตะข้อมูลที่เขียนลงฐานข้อมูลจริง** — เขียนเทสต์คู่กันเสมอ: "audit ได้ `[REDACTED]`" *และ* "ตาราง `users` ได้ค่าใหม่จริง" ไม่งั้นความผิดพลาดแบบ "ไปปกปิดผิดชั้น" จะเงียบสนิท
- **Tests:** `backend/tests/test_audit_log_redaction.py` (15 ตัว — ตัวชี้ขาดคือ `test_logger_redacts_a_whole_users_row` ที่จำลอง `SELECT *` กลับมา โดย **ไม่ผ่าน `auth_service` เลย** ⇒ พิสูจน์ว่าด่านอยู่ที่ logger จริง ไม่ใช่ที่ผู้เรียก)
- **Date Added:** 2026-09-24

### 🕳️ `except:` เปล่าไม่ได้แปลว่า "ดัก error" — มันแปลว่า "ดักทุกอย่างที่โยนได้"
- **Context/Problem:** ตรวจระบบ 2026-09-23 (L4) — เจอ bare `except` 3 จุด
  · `bot_discord/cogs/classroom_cmd.py` (×2 — `task_autocomplete`, `deleted_task_autocomplete`)
  · `backend/services/student/base.py` (`_parse_permissions`)
  ทั้งสามจุดจบด้วย `except:` แล้ว `return []`
- **Root Cause:** ตั้งแต่ Python 3.8 **`asyncio.CancelledError` สืบทอดจาก `BaseException` ไม่ใช่ `Exception`** และ `KeyboardInterrupt`/`SystemExit` ก็เช่นกัน
  ⇒ `except:` เปล่า **กลืนการสั่งยกเลิกงาน** · ตอน deploy (`pull_all.sh` ส่ง SIGTERM) หรือกด Ctrl-C งานที่กำลังรอ API จะถูกสั่งยกเลิกแล้ว **หายไปเงียบ ๆ** ⇒ ลูปไม่ยอมจบ บอทปิดไม่สนิท
  ⚠️ และเพราะไม่มี log อะไรเลย อาการ "ปิดบอทแล้วค้าง" จึงหาสาเหตุไม่ได้ — **การกลืน error ทำให้ symptom อยู่ห่างจาก cause มาก**
  🔎 **ทำไม `except Exception` ยังไม่พอ:** มันแก้เรื่อง `CancelledError` ได้ แต่ยังกลืน **bug ของเราเอง** (`KeyError`, `AttributeError`) ⇒ autocomplete ที่ "ขึ้นแต่รายการว่าง" เพราะคีย์ใน response เปลี่ยน จะดูเหมือน "ไม่มีข้อมูล" ไปตลอด
- **Correct Pattern/Solution:** แยก **"ความล้มเหลวที่คาดไว้"** ออกจาก **"ข้อผิดพลาดที่ไม่คาดคิด"** แล้วจัดการคนละแบบ
  ```python
  except APIException:
      return []                      # คาดไว้: API ล่ม = ไม่มีตัวเลือกให้เสนอ (เงียบ)
  except Exception:
      logger.exception(...)          # ไม่คาดคิด: คืน [] เหมือนกัน แต่ต้องมีร่องรอย
      return []
  ```
  🔑 **พฤติกรรมต่อผู้ใช้ไม่เปลี่ยน** (ยังได้ `[]` ทั้งคู่) — สิ่งที่เพิ่มคือ *ความสามารถในการวินิจฉัย* ไม่ใช่การเปลี่ยนสัญญา
  ```python
  # ฝั่ง backend: ระบุชนิดที่โยนได้จริง
  try:
      parsed = json.loads(perms)
  except json.JSONDecodeError:
      return []
  ```
  ⚠️ **เจอข้อบกพร่องข้างเคียงในฟังก์ชันเดียวกัน:** `_parse_permissions` ประกาศคืน `List[str]` แต่ `json.loads` คืนได้ทุกชนิด ⇒ ค่าที่เก็บเป็น JSON *สตริง* จะถูกคืนเป็นสตริง ผู้เรียกที่ `.includes()` จะกลายเป็น substring match ⇒ เติม `return parsed if isinstance(parsed, list) else []`
- **Rule:** (1) 🔴 **ห้ามใช้ `except:` เปล่าในโค้ด async เด็ดขาด** — มันกลืน `CancelledError` (2) 🔴 **`except Exception` ไม่ใช่คำตอบสุดท้าย** — ถ้ามีชนิดที่คาดไว้ ให้ระบุชนิดนั้น แล้วดัก `Exception` แยกเพื่อ log (3) ✅ **"เงียบต่อผู้ใช้" กับ "เงียบใน log" เป็นคนละเรื่อง** — อย่างแรกอาจถูก อย่างหลังผิดเสมอ (4) ✅ **แก้ `except` ที่ไหน ให้ตรวจสัญญาการคืนค่าของฟังก์ชันนั้นด้วย** — `except` ที่กว้างมักซ่อน type bug ไว้ข้าง ๆ
- **Tests:** `bot_discord/tests/test_autocomplete_errors.py` (8 ตัว · ย้อนกลับเป็น `except:` เปล่า → **4/8 ล้ม** = เทสต์ที่ยืนยันว่า `CancelledError`/`KeyboardInterrupt` ต้องหลุดออกไป; อีก 4 ตัวที่ผ่านคือตัวที่ล็อก *พฤติกรรมเดิม* ซึ่งถูกต้อง) · `backend/tests/test_student.py` Section 11 (5 ตัว — รวมเทสต์ที่บังคับให้ `json.loads` โยน `KeyboardInterrupt`/`CancelledError` แล้วยืนยันว่ามันหลุดออกไป)
- **Date Added:** 2026-09-25

### 🕳️ `except Exception as e: raise HTTPException(500, detail=str(e))` — โค้ดที่ "อ่านแล้วถูกต้องที่สุด" ในไฟล์ และเป็นบั๊กที่แพงที่สุด
- **Context/Problem:** ตรวจระบบ 2026-09-23 (M6/M7) พบว่า `routers/auth_router.py` ทุก endpoint ปิดท้ายแบบนี้
  ```python
  except Exception as e:
      raise HTTPException(status_code=500, detail=str(e))
  ```
  &#8594; ผลที่วัดได้จริง: ครูที่เปิดหน้าล็อกอินค้างไว้นานจน `code` หมดอายุ **เห็น "500 Internal Server Error"** ทั้งที่ฝั่งเซิร์ฟเวอร์ไม่พังอะไรเลย และในตาราง `audit_logs` ก็ไม่มีร่องรอยว่ามีคนล็อกอินไม่สำเร็จเพิ่มขึ้น — เพราะมันไม่ใช่ error ของระบบ จึงไม่มีใครเฝ้าดู
- **Root Cause:** `HTTPException` **สืบทอดจาก `Exception`** (ไม่ใช่ `BaseException`) ⇒ ตัวดักที่ตั้งใจไว้ "กันเซิร์ฟเวอร์พัง" กลับเป็นตัวแปลงคำตอบ 400 ที่ตั้งใจไว้ให้กลายเป็น 500
  ```python
  try:
      if not payload.code: raise HTTPException(400, "code is required")   # ← ตั้งใจตอบ 400
  except Exception as e:
      raise HTTPException(500, detail=str(e))                             # ← ถูกแปลงเป็น 500 ทันที
  ```
  🔎 **ทำไมอ่านโค้ดแล้วไม่เห็น:** ที่บรรทัด `raise HTTPException(400, ...)` ทุกอย่างถูกต้อง อ่านแล้วเข้าใจว่า "ตรงนี้ตอบ 400" และที่ตัวดักล่างก็ถูกต้อง "ดักทุกอย่างแล้วตอบ 500" — **ความผิดอยู่ที่ระยะห่างระหว่างสองบรรทัดนี้ ไม่ใช่ที่บรรทัดใดบรรทัดหนึ่ง** ⇒ ไม่มีบรรทัดไหนที่ "ดูผิด" ให้สะดุด
  🔎 **ความเสียหายจริงไม่ใช่รหัสผิด แต่คือการที่ระบบเฝ้าดูแยกไม่ออก** ระหว่าง "ผู้ใช้พิมพ์ผิด" กับ "ฐานข้อมูลล่ม" — สัญญาณเตือนถูกกลบด้วยความผิดพลาดของ request ธรรมดา ๆ
  🔎 **`str(e)` รั่ว**: ข้อความ exception ของ asyncpg/httpx มีชื่อตาราง ชื่อคอลัมน์ SQL ที่ล้มเหลว และบางครั้งก็มีที่อยู่ภายใน
- **Correct Pattern/Solution:** **ลำดับ `except` ต้องเป็น แคบ &#8594; กว้าง เสมอ** และต้องแยกให้ออกระหว่าง "ข้อความภายใน" กับ "ข้อความที่ตั้งใจให้ผู้ใช้เห็น"
  ```python
  except HTTPException:
      raise                          # 1) ที่ตั้งใจตอบ — ส่งต่อทั้งรหัสและข้อความ
  except ForbiddenError as e:
      raise HTTPException(400, detail=str(e))   # 2) ข้อความธุรกิจที่ตั้งใจให้ผู้ใช้เห็น
  except Exception:
      logger.exception("...")        # 3) ที่เหลือ — ลง log แล้วตอบข้อความกลาง
      raise HTTPException(500, detail="... ไม่สำเร็จ กรุณาลองใหม่อีกครั้ง")
  ```
  ⚠️ **กับดักที่โผล่มาระหว่างแก้** — กฎ "ห้ามส่งข้อความ exception ออกไป" ถ้าใช้แบบเหวี่ยงแห จะ **กลืนข้อความธุรกิจที่ตั้งใจให้ผู้ใช้เห็น** ไปด้วย · `link_oauth_account` โยน `ForbiddenError("บัญชีนี้ผูกกับ discord ID ... อยู่แล้ว กรุณาใช้ ID เดิม")` ซึ่งเป็นประโยคที่บอกผู้ใช้ว่าต้องทำอะไรต่อ ถ้ากลืนเป็น "ผูกบัญชีไม่สำเร็จ กรุณาลองใหม่" ผู้ใช้จะลองใหม่วนไปเรื่อย ๆ โดยไม่มีทางสำเร็จ · **`ForbiddenError` เป็นคลาสของโปรเจกต์เอง (ไม่ใช่ `HTTPException`) ⇒ ต้องมี `except` ของตัวเอง มันจะไม่ถูกจับโดยข้อ 1**
  ⚠️ งานนี้ **คงรหัสเดิมทุกตัว** (400 ยังเป็น 400) — การเปลี่ยนรหัสคือการเปลี่ยนสัญญาบนสายที่ frontend ผูกอยู่ เป็นงานคนละเรื่องที่ควรมีเทสต์คุมเอง
  📌 **M4 เรื่องเดียวกันในมุมข้อมูลออก**: `GET /me` คืน `dict(user)` ดิบ ๆ จาก `SELECT *` โดยไม่มี `response_model` ⇒ **คอลัมน์ไหนถูกเพิ่มเข้า SELECT ก็หลุดออก API ทันที** `response_model` ไม่ได้มีผลแค่ตอนกรองคำตอบ แต่คือ **สัญญาที่ประกาศไว้** ซึ่ง `/openapi.json` เอาไปสร้างชนิดฝั่ง client
- **Rule:** (1) 🔴 **`except` ต้องเรียง แคบ &#8594; กว้าง และ `HTTPException` ต้องมาก่อน `Exception` เสมอ** ในทุก handler ที่มี `try` — `HTTPException` เป็น `Exception` (2) 🔴 **ห้าม `detail=str(e)` ของ exception ที่ไม่รู้จัก** — ลง `logger.exception` แทน (3) 🔴 **ข้อความที่ตั้งใจให้ผู้ใช้เห็นต้องมี exception คลาสของตัวเอง** ไม่งั้นมันจะถูกกลืนไปกับข้อความกลางอย่างเงียบ ๆ และหายไปโดยไม่มีเทสต์ไหนจับ (4) 🔴 **SQL ต้องไม่อยู่ใน `routers/`** (`GET /me` เคยมี) — ไม่ใช่แค่เรื่องชั้นสถาปัตยกรรม แต่เพราะ **คนที่เพิ่มคอลัมน์ใน `SELECT *` ไม่มีทางรู้ว่ามันจะไปโผล่ที่ API** (5) ✅ **เทสต์ของงานนี้ต้องยิง HTTP จริง ไม่ใช่เรียก service** — บั๊กอยู่ที่ "ชั้นที่ประกอบ HTTP response" ซึ่งเทสต์ระดับ service มองไม่เห็นเลย (ชุดเทสต์ 1,000+ ตัวของโปรเจกต์เขียวทั้งหมดขณะที่บั๊กนี้ยังอยู่)
- **Tests:** `backend/tests/test_auth_http_error_contract.py` (12 ตัว · ผ่านโดยไม่มี warning) · **พิสูจน์ว่ามีฟันด้วย mutant 3 ตัวรวดเดียว** — ถอด `except HTTPException` ของ `discord_login` + ถอด `except ForbiddenError` + คืน `GET /me` กลับเป็น `SELECT *` ไม่มี `response_model` &#8594; **6/12 ล้ม** และตัวที่ล้มคือตัวที่ควรล้มเป๊ะ (ฝั่ง google ที่ไม่ได้แตะยังเขียว = เทสต์ไม่ได้ล้มเพราะมลพิษข้ามเทสต์) · ตัวชี้ขาด: `test_me_returns_exactly_the_declared_fields` (เทียบ **ชุดคีย์** ไม่ใช่แค่ presence ⇒ จับได้ทั้งตอนเพิ่มและตอนลบฟิลด์)
- **Date Added:** 2026-09-25

### 🐍 `await response.json()` **ก่อน** เช็ค status = ปล่อย exception ที่ **ไม่ใช่** `APIException` หลุดผ่านทุก `except APIException`
- **Context/Problem:** ตรวจระบบ 2026-09-23 (H8) — `bot_discord/services/api_client.py` เรียก `await response.json()` เป็นบรรทัดแรก แล้วค่อยเช็ค `response.status` ทีหลัง ⇒ เวลา backend ล่มและ Traefik ตอบหน้า HTML 502 มาแทน JSON ผู้ใช้บอทเห็น "ใช้คำสั่งไม่ได้" โดยไม่มีอะไรบอกสาเหตุ
  🔎 จุดที่หลอกตา: ตอน backend ตอบปกติดีทุกอย่างดูถูกต้อง และเทสต์ที่ mock `response.json()` ให้คืน dict ก็เขียวหมด ⇒ บั๊กโผล่เฉพาะตอน **พัง** ซึ่งเป็นตอนที่ไม่มีใครนั่งดู
- **Root Cause:** `aiohttp.ContentTypeError` **ไม่ได้สืบทอดจาก** `APIException` (เป็น subclass ของ `ClientResponseError`) ⇒ `except APIException` ทุกจุดในโค้ดบอทไม่ดักเลย ⇒ error กลายเป็น stack trace หรือบอทเงียบไปเฉย ๆ
  🔴 **ชั้นที่สองที่มองไม่เห็น:** ไม่มี `timeout` ใน `kwargs` เลย ⇒ aiohttp ใช้ default **5 นาที** ของตัวเอง ทั้งที่ interaction ของ Discord หมดอายุที่ **3 วินาที** ⇒ คำสั่งค้างเงียบ ๆ แล้วขึ้น "The application did not respond"
- **Correct Pattern/Solution:** แยกการอ่าน body ออกจากกันอย่างชัดเจน — ตั้ง `kwargs.setdefault("timeout", DEFAULT_TIMEOUT)` แล้วห่อ **ทั้ง** การส่งคำขอและการอ่าน body ด้วย `try/except APIException: raise` / `except (aiohttp.ClientError, asyncio.TimeoutError) as e: raise APIException(_describe_transport_error(e)) from e`
  ```python
  DEFAULT_TIMEOUT = aiohttp.ClientTimeout(total=15, connect=5)   # เพดาน 30 วิ เพราะ interaction ตายที่ 3 วิ
  PDF_TIMEOUT     = aiohttp.ClientTimeout(total=180, connect=5)  # Gotenberg ใช้เวลาหลายสิบวินาที
  ```
  `_describe_transport_error()` แปลงเป็นข้อความไทย **ห้ามให้ `str(exc)` ดิบหลุดขึ้นจอ Discord**
- **Rule:** (1) 🔴 **ห้ามอ่าน body ก่อนรู้ว่า status เป็นอะไร** — และ **ทุก** ทางที่ผิดพลาดต้องออกเป็น exception ชนิดเดียวที่ผู้เรียกดัก (`APIException`) (2) 🔴 **ไคลเอนต์ HTTP ต้องมี timeout ที่ตั้งเองเสมอ** — default ของไลบรารีไม่รู้จัก deadline ของผู้เรียก (3) ✅ พิสูจน์ว่าเทสต์แยกแยะได้จริง: รันกับ `git show HEAD:` เวอร์ชันเดิม → **9/21 fail** และในนั้นต้องมีข้อที่ล้มด้วย `ContentTypeError` จริง ไม่ใช่ `AttributeError` จาก stub ที่ไม่ครบ
  ⚠️ **stub ที่ไม่มี `.json()` ทำให้ได้ `AttributeError`** ซึ่งเป็นเหตุผลที่ไม่มีในโลกจริง ⇒ เทสต์ "จับบั๊กได้" แต่จับด้วยเหตุผลผิด พิสูจน์ไม่ได้ว่าแยกแยะบั๊กจริง ⇒ stub ต้อง `raise aiohttp.ContentTypeError` เมื่อ content-type ไม่ใช่ JSON
- **Tests:** `bot_discord/tests/test_api_client.py` (`BackendErrorTest`, `TransportErrorTest`, `RequestTimeoutTest`)
- **Date Added:** 2026-09-24

### 🎫 แถว `students` ที่ `status='pending'` **มี `user_id` ผูกอยู่แล้ว** ⇒ ด่าน "เป็นสมาชิกไหม" ที่ไม่กรอง `status` เปิดให้ "คนที่แค่ถูกเชิญ" อ่านข้อมูลทั้งห้อง
> 🔄 **อัปเดต 2026-11-01:** ครูเพิ่มนักเรียนแล้วแถวเป็น **`active`** ทันที (ไม่ใช่ `pending` อีก)
> ⇒ `pending` เหลือเฉพาะ **คำขอเข้าร่วม (self-join)** และ **คำขออ้างสิทธิ์ ghost** ที่รออนุมัติ
> **แต่บทเรียนนี้ยังใช้เต็มที่:** `pending` ยังมี `user_id` ผูกอยู่ และด่านที่เป็นสมาชิกต้องกรอง `status = 'active'` เสมอ
- **Context/Problem:** ตรวจระบบ 2026-09-23 (H4) — `StudentService.get_all_students` เช็คสมาชิกด้วย `SELECT 1 FROM students WHERE room_id = $1 AND user_id = $2 AND deleted_at IS NULL` ⇒ **ไม่มี `status`**
  🔎 จุดที่หลอกตา: แถวของ "คนที่ถูกเชิญ" **ไม่ใช่แถวว่าง** — มี `room_id`, มี `user_id` ครบ ⇒ query แบบ "มีแถวไหม" ตอบว่าใช่ ⇒ อ่านจากโค้ดแล้วดูเหมือนเช็คถูก
- **Root Cause:** ใน consent model นี้ `pending` = "คำเชิญที่ยังไม่รับ": แอดมินแอดชื่อที่ตรงกับบัญชีจริง ⇒ สร้างแถวที่มี `user_id` แล้ว แต่ `identity_claimed = FALSE` (ดู `RoomManagementService.accept_invite` ที่พลิกเป็น `active` + `identity_claimed=TRUE` เมื่อเจ้าตัวกดรับ) ⇒ **"ถูกเชิญ" ≠ "เป็นสมาชิก"**
  🔴 **ทำไมร้ายแรงกว่าปกติ:** `GET /{target_id}/students` **ไม่มี `require_permission` ครอบ** (มีแค่ `get_target` + `get_current_user`) ⇒ การเช็คใน service คือ **ด่านเดียวที่มีจริง ๆ** ไม่มีชั้นอื่นรับอีก — และ `rbac.require_permission` เองใช้ `status = 'active'` อยู่แล้ว จึงไม่มีใครเอะใจว่าที่อื่นพลาด
- **Correct Pattern/Solution:** เพิ่ม `AND status = 'active'` ใน membership check
  ⚠️ **แก้เฉพาะจุดที่คืนข้อมูลของ "คนอื่น"** — `/students/me` (`get_student_by_user_id`) **ไม่แก้โดยเจตนา** เพราะ match ด้วย `u.id = $2` ⇒ คืนได้แค่แถวของเจ้าตัวเอง และผู้ถูกเชิญต้องเห็นสถานะคำเชิญของตัวเองได้ ⇒ เขียนเทสต์ล็อกพฤติกรรมนี้ไว้กันคนเผลอ "แก้ให้สอดคล้องกัน" แล้วทำเส้นทาง invite พัง
- **Rule:** (1) 🔴 **ด่าน "เป็นสมาชิก" ต้องกรอง `status = 'active'` เสมอ** — การมีแถวไม่ได้แปลว่าเป็นสมาชิก (2) 🔴 **ก่อนเชื่อว่าด่านหนึ่งปลอดภัย ให้ดูว่ามีชั้นอื่นรับอีกไหม** — route ที่ไม่มี `require_permission` ทำให้โค้ดใน service เป็นจุดเดียวที่พลาดไม่ได้ (3) ✅ เทสต์ที่พิสูจน์ได้ต้องเดิน **เส้นทาง invite → accept จริง** (พลิก `status` แล้วต้องได้สิทธิ์) ไม่ใช่แค่ assert ว่า `pending` ถูกปฏิเสธ ⇒ ข้อหลังผ่านได้แม้ไปเช็คเงื่อนไขผิด
- **Tests:** `backend/tests/test_roster_active_only.py` (เอาคำสั่งกรองออกแล้วรันซ้ำ → 2/4 fail ด้วย `assert 200 == 403`)
- **Date Added:** 2026-09-24

### 🍬 SweetAlert2: argument ที่ 2 ของ `Swal.fire(a, b, c)` คือ **`html`** และ `title:` ก็เป็น innerHTML sink — ส่วน `text:` / `titleText:` ปลอดภัยโดยธรรมชาติ
- **Context/Problem:** ตรวจระบบ 2026-09-23 (H6) — ข้อความ error จาก backend, ชื่อนักเรียน, ชื่อกระเป๋า/หมวดงบที่ผู้ใช้พิมพ์เอง ถูก interpolate ลง `Swal.fire(...)` ตรง ๆ ⇒ ถูกตีความเป็นมาร์กอัป ไม่ใช่ข้อความ
  ⚠️ **Vue ช่วยไม่ได้:** ในเทมเพลต Vue escape ให้อัตโนมัติ แต่ `Swal.fire({...})` เป็น **JavaScript ที่ต่อสตริงเอง** ⇒ จุดที่ปลอดภัยที่สุดของแอปกลายเป็นจุดที่อันตรายที่สุด และอ่านจากโค้ดไม่ออก
  🔎 ผลกระทบที่ดู "แค่เรื่องเล็ก": เครื่องหมายคำพูดตัวเดียวในชื่อ (`กระเป๋า "ห้อง 1"`) หลุดออกจาก `value="…"` แล้ว **ฟอร์มแก้ไขพัง** — ผู้ใช้แก้ข้อมูลเดิมไม่ได้อีก
- **Root Cause:** ตำแหน่ง argument ถูกแมปแบบกำปั้นทุบดิน (dist `sweetalert2.all.js:3653-3656`):
  ```js
  ['title', 'html', 'icon'].forEach((name, index) => { ... params[name] = arg ... })
  ```
  ⇒ **argument ที่ 2 ลง `params.html` เสมอ** และ `:1910` `parseHtmlToContainer(params.title, title)` ⇒ `title:` ก็เป็น sink
  ตรงข้ามกับ `:1912-1913` `title.innerText = params.titleText` และ `:1463-1472` ที่ `text:` ตั้งด้วย `textContent` แล้ว **แยกทางกับ `html:` โดยสิ้นเชิง** (ไม่ใช่แค่ลำดับความสำคัญ)
- **Correct Pattern/Solution:** เรียงตามความปลอดภัย — เลือกอันแรกที่ทำได้
  1. **ข้อความล้วน** → object form + `text:` (และ `title:` → `titleText:`)
  2. **ต้องคงมาร์กอัปของเรา** (`<b>`, `<br>`, inline style) → `escapeHtml()` **เฉพาะค่าที่ interpolate** ไม่ใช่ทั้งก้อน
  ```ts
  html: `ลบ <b>${escapeHtml(displayName(student))}</b> ?`   // ✅
  html: escapeHtml(`ลบ <b>${name}</b> ?`)                    // ❌ มาร์กอัปหายหมด
  ```
- **Rule:** (1) 🔴 **ห้ามใช้ positional `Swal.fire(a, b, c)`** เมื่อ `b` มีค่าที่ผู้ใช้/backend กำหนด — ใช้ object form และเลือก `text:`/`titleText:` ก่อนเสมอ (2) 🔴 **`escapeHtml` ต้องห่อ "ค่า" ไม่ใช่ "เทมเพลต"** (3) ⚠️ **ห้ามแก้ด้วย wrapper กลางที่ครอบ `Swal.fire`** — 5 ไฟล์ประกาศ `const Toast = Swal.mixin({...})` **ตอน module eval** ⇒ `Toast.fire` จับ `Swal.fire` ไปแล้วก่อน wrapper จะถูกติดตั้ง ⇒ ต้องแก้ที่ **call site** (4) ✅ เทมเพลต Vue ที่ escape ให้ฟรี ≠ `Swal.fire({...})` ที่ต่อสตริงเอง — จุดหลังต้อง escape ด้วยมือทุกครั้ง
- **Tests:** `frontend/src/utils/__tests__/html.spec.ts` (เทียบกับ SweetAlert2 ตัวจริงใน jsdom; ทำ `escapeHtml` เป็น identity แล้วรันซ้ำ → 6/11 fail)
- **Date Added:** 2026-09-24

### 🧪 jsdom ไม่ implement `innerText` ⇒ เทสต์ที่ยืนยัน `titleText:` ของ SweetAlert2 **เขียวแบบหลอก ๆ**
- **Context/Problem:** เขียนเทสต์พิสูจน์ว่า `titleText:` ของ Swal ไม่ตีความ HTML (H6) แล้ว assert `title().textContent` ควรเท่ากับข้อความดิบ — แต่ได้ `''`
- **Root Cause:** `Dist` ของ SweetAlert2 ตั้งค่าด้วย `title.innerText = params.titleText` แต่ **jsdom ไม่มี `innerText`** (เป็นคุณสมบัติของ layout engine ที่ jsdom ไม่มี) ⇒ การ assign กลายเป็น property ใหม่ที่ไม่ผูกกับ DOM อะไรเลย
  🔴 **อันตรายที่แท้จริงไม่ใช่เทสต์ fail แต่คือเทสต์ *ผ่าน*:** ถ้า assert แค่ `querySelector('#pwn') === null` ข้อนั้นจะเป็นจริง **เสมอ** ไม่ว่าค่าที่ส่งมาจะเป็นอะไร (แม้แต่ `titleText` ที่ไม่ทำงานเลย) ⇒ เทสต์ให้ความมั่นใจปลอม
- **Correct Pattern/Solution:** polyfill ให้ jsdom เลียนแบบเบราว์เซอร์ แล้ว **เขียนข้อจำกัดนี้ไว้ในเทสต์**
  ```ts
  if (!('innerText' in HTMLElement.prototype)) {
    Object.defineProperty(HTMLElement.prototype, 'innerText', {
      get() { return this.textContent }, set(v) { this.textContent = v }, configurable: true,
    })
  }
  ```
- **Rule:** (1) 🔴 **เจอ DOM API ที่ jsdom ไม่รองรับ ให้ polyfill แล้ว assert ต่อ — อย่าลบ assertion ทิ้ง** เพราะการลบจะเหลือแต่ข้อที่จริงเสมอ (2) 🔴 **แยกให้ออกระหว่าง "พิสูจน์ว่าโค้ดถูก" กับ "พิสูจน์ว่าโค้ดไม่ได้ทำอะไรเลย"** — ข้อหลังผ่านง่ายและไร้ค่า (3) ✅ วิธีตรวจว่าข้อสอบมีพลังจริง: **ทำโค้ดที่ถูกให้พังแล้วรันซ้ำ** ต้องเห็น fail — ถ้าไม่ fail แปลว่ายังไม่ได้ทดสอบอะไร
- **Tests:** `frontend/src/utils/__tests__/html.spec.ts` (polyfill อยู่หัวไฟล์)
- **Date Added:** 2026-09-24

### 🗃️ `students` **ไม่มีคอลัมน์ชื่อ** — ชื่อ-นามสกุลมาจาก `users` ผ่าน `v_student_profiles` ใน `BASE_STUDENT_SELECT`
- **Context/Problem:** เขียนเทสต์ integration ของรายชื่อห้อง (H4) แล้ว insert `first_name, last_name` ลง `students` ตรง ๆ ⇒ `asyncpg.exceptions.UndefinedColumnError: column "first_name" of relation "students" does not exist` ทุกเทสต์
- **Root Cause:** ตาราง `students` เก็บ **ความสัมพันธ์กับห้อง** (`room_id`, `student_no`, `class_role`, `status`, `is_admin`, `permissions`, `identity_claimed`, `added_by`) ส่วนข้อมูลตัวบุคคลอยู่ที่ `users` และ `BASE_STUDENT_SELECT` (`services/student/base.py`) ประกอบกลับด้วย `LEFT JOIN v_student_profiles u ON u.student_id = s.id` — view นี้ `COALESCE(override ของห้อง, users)` (ตั้งแต่ 2026-11-01; เดิม join `users` ตรง ๆ)
  🔎 **ผลที่ตามมาในเทสต์:** แถว `students` ที่ไม่มี `user_id` จะให้ `first_name = NULL` — ถ้าใช้เป็น "เนื้อของรายชื่อ" ข้อมูลที่ทดสอบจะไม่เหมือนของจริง ⇒ helper ต้องสร้างแถว `users` คู่กันเสมอ
- **Correct Pattern/Solution:** helper เดียวที่สร้างทั้ง `users` และ `students` พร้อมกัน แล้วคืน `(user_id, discord_id)` ให้เทสต์เอา `discord_id` ไปทำ header ได้เลย
  ```python
  async def _add_member(pool, room_id, student_no, *, status, added_by=None):
      user_id, discord_id = await _insert_user(pool, ...)      # users = ข้อมูลบุคคล
      await conn.execute("INSERT INTO students (...) VALUES (...)", ...)  # students = ความเป็นสมาชิก
      return user_id, discord_id
  ```
  ⚠️ `added_by` เป็น **FK ไป `users(id)`** — ใส่ค่าคงที่อย่าง `1` ไม่ได้ ต้องส่ง id จริงเข้ามา
- **Rule:** (1) 🔴 **ก่อนเขียนเทสต์ integration ให้เปิด DDL จริง (`core/init_db.py`) และ `SELECT` ที่ service ใช้จริง** — อย่าเดาจากชื่อตาราง (2) 🔴 **helper ต้องสร้างข้อมูลให้ครบตามที่ query จริงต้องใช้** — แถวที่ "ครบพอให้ query ผ่าน" แต่ไม่เหมือนข้อมูลจริง จะทำให้เทสต์ผ่านด้วยข้อมูลที่ไม่มีทางเกิดใน production (3) ⚠️ **คอลัมน์ที่เป็น FK ต้องได้ id จริง** ไม่ใช่ค่าคงที่ที่บังเอิญตรง
- **Tests:** `backend/tests/test_roster_active_only.py` (`_insert_user` / `_insert_room` / `_add_member`)
- **Date Added:** 2026-09-24

### 🧩 discord.py **ไม่ตรวจเพดานของ `Embed` ฝั่ง client เลย** ⇒ เทสต์ที่รอ `ValueError` จะเขียวแบบหลอก ๆ (M11)
- **Context/Problem:** ตรวจระบบ 2026-09-23 (M11) — `/list_tasks` ต่อ `add_field` หนึ่งฟิลด์ต่อหนึ่งงานโดยไม่จำกัด ⇒ ห้องที่มีงานค้าง 26 ชิ้นขึ้นไป (ซึ่งปกติมากช่วงสอบ) ทำให้ Discord **ปฏิเสธทั้งข้อความ** ⇒ ครูเห็น "ไม่ตอบสนอง" ทั้งที่โหลดข้อมูลสำเร็จแล้ว
  🔎 ตอนเขียนเทสต์กันบั๊กนี้ ผมเขียนเทสต์ที่คาดหวัง `ValueError` จาก `add_field` เป็นอย่างแรก — **และมันก็คอมไพล์ผ่าน** เพราะไม่มีอะไรโยน
- **Root Cause:** discord.py **ไม่ตรวจเพดาน 25 ฟิลด์ / 256 ชื่อ / 1,024 ค่า ฝั่ง client** — `Embed.add_field` รับค่าที่เกินไปเงียบ ๆ (ยืนยันกับ 2.7.1: 26 ฟิลด์, 1,025 ตัวอักษร, ชื่อ 257 ตัวอักษร ผ่านหมด) การปฏิเสธเกิดที่ **API ของ Discord** เป็น HTTP 400 `Invalid Form Body` (error code 50035) ⇒ discord.py โยน `HTTPException`
  🔴 **ชั้นที่สอง:** คำสั่งนั้น `except APIException` เท่านั้น ⇒ `HTTPException` **ไม่ใช่** `APIException` ⇒ หลุดพ้นทุกด่าน (รูปแบบเดียวกับ H8)
  🔎 **กับดักที่แท้จริงคือ "เทสต์ที่ผ่านเพราะไม่มีอะไรเกิดขึ้น"** — ถ้า assert แค่ "ไม่มีการโยน exception" ข้อนั้นจะเป็นจริงเสมอไม่ว่าข้อมูลจะเกินเพดานแค่ไหน ⇒ ความมั่นใจปลอม (เทียบกับบทเรียน jsdom/`innerText` ที่เจอมาก่อนหน้า — เป็นกับดักชนิดเดียวกัน)
- **Correct Pattern/Solution:** วัด **ค่าจริงใน embed ที่สร้างเสร็จ** เทียบเพดานของ Discord แล้วบังคับเพดานเองในตัวสร้าง
  ```python
  MAX_FIELDS = 25; MAX_FIELD_NAME = 256; MAX_FIELD_VALUE = 1024; MAX_EMBED_CHARS = 6000
  case.assertLessEqual(len(embed.fields), MAX_FIELDS)   # ✅ วัดของจริง
  for f in embed.fields:
      case.assertLessEqual(len(f.name), MAX_FIELD_NAME)
  case.assertLessEqual(len(embed), MAX_EMBED_CHARS)     # ⚠️ เพดานที่ 2 ที่มองไม่เห็น
  ```
  - ⚠️ **เพดานมีสองชั้นจากข้อมูลชุดเดียวกัน:** 25 ฟิลด์ที่ `task_detail` ยาว ๆ ก็ยังเกิน 6,000 ตัวอักษร ⇒ ต้องคุมทั้งจำนวนฟิลด์ **และ** งบตัวอักษรรวม
  - ตัดแล้วต้อง **บอกว่าซ่อนไปกี่ชิ้น** ใน footer ไม่ใช่หายเงียบ ๆ
- **Rule:** (1) 🔴 **เพดานที่ไลบรารีไม่ได้บังคับ = ความรับผิดชอบของเรา** อย่าเขียนเทสต์ที่พึ่ง exception จากไลบรารี — วัดค่าจริงแทน (2) 🔴 **ตัวเลขเพดานของบุคคลที่สาม (Discord) ต้องเขียนเป็นเลขตรง ๆ ในเทสต์** ไม่ใช่ดึงจากค่าคงที่ของเรา ไม่งั้นเทสต์จะตรวจตัวเอง (3) ✅ วิธีพิสูจน์ว่าข้อสอบมีพลัง: ถอดเพดานออกแล้วรันซ้ำ ต้องเห็น fail ตรงจุดที่ล็อกบั๊ก
- **Tests:** `bot_discord/tests/test_task_embed.py` (`PremiseTest` ยืนยันว่า discord.py ไม่ตรวจ · `_assert_within_discord_limits` วัดค่าจริง · ถอดเพดานออก → 6/74 fail)
- **Date Added:** 2026-09-25

### 🔌 `while True` ที่สร้าง connection ใหม่ทุกรอบโดยไม่มี `finally` = รั่ว connection ทุกครั้งที่ reconnect (M12)
- **Context/Problem:** ตรวจระบบ 2026-09-23 (M12) — `RedisListener.listen_to_redis` เป็น `while True:` ที่สร้าง `aioredis.from_url(...)` ใหม่ทุกรอบ แต่ **ไม่มี `finally`** ปิดตัวเก่า ⇒ ทุกครั้งที่หลุดจะทิ้ง connection pool + pubsub ค้างไว้ทั้งชุด ⇒ reconnect ซ้ำ ๆ กิน connection ของ Redis จนหมด อาการที่ผู้ใช้เห็นคือ **"บอทเงียบ"** แล้ว Redis ปฏิเสธการเชื่อมต่อใหม่ — ซึ่งอ่านจาก log ของบอทไม่ออกเลยว่าต้นเหตุคือ connection ของตัวเอง
  🔴 **เกิดตอนบูตด้วย ไม่ใช่แค่ตอนเน็ตกระตุก** — ถ้าตู้ Redis ยังไม่ตื่น `ping()` จะล้ม แล้ววนซ้ำทุก 5 วินาที ⇒ **ตอน deploy (ที่ Redis กับบอทสตาร์ทพร้อมกัน) คือเคสที่เกิดชัวร์** ⇒ บั๊กที่ดูเหมือน "เน็ตมีปัญหาเป็นครั้งคราว" จริง ๆ แล้วเกิดทุกครั้งที่ deploy
- **Root Cause:** `try/except` ที่ครอบ **การใช้งาน** แต่ไม่ครอบ **การทำความสะอาด** — ตัวแปรถูกประกาศ **ใน** `try` ⇒ `except`/`finally` มองไม่เห็นของที่สร้างไปแล้วครึ่งทาง ⇒ ทางที่ผิดพลาดจึงไม่มีใครปิดให้
  ⚠️ **รายละเอียดที่พลาดง่าย:** `except Exception` **ไม่ดัก** `BaseException` ⇒ ถ้าออกจากลูปด้วย `CancelledError` (ตอนปิดบอท) บล็อก `finally` ต้องยังทำงาน — ซึ่งเป็นพฤติกรรมที่ต้อง **ออกแบบให้ถูก** ไม่ใช่บังเอิญ
- **Correct Pattern/Solution:** ประกาศตัวแปร **นอก** `try` แล้วปิดใน `finally` แบบ best-effort
  ```python
  while True:
      redis_client = None; pubsub = None      # ⬅️ นอก try เสมอ
      try:
          redis_client = aioredis.from_url(REDIS_URL, decode_responses=True)
          ...
      finally:
          if pubsub is not None:
              try: await pubsub.aclose()      # ⚠️ redis>=5: `close()` เป็น deprecated
              except Exception as e: logger.warning(...)   # ปิดไม่สำเร็จต้องไม่ฆ่า loop
  ```
  🔑 **ปิดแบบ best-effort โดยเจตนา** — ถ้าการปิดที่ล้มเหลวทำให้ loop ตาย บอทจะไม่ reconnect เลย **ซึ่งแย่กว่าการรั่ว** ⇒ ห่อ `try/except` แยกต่อ resource
- **Rule:** (1) 🔴 **ทุกลูปที่สร้าง resource ใหม่ต้องมี `finally` ที่บรรทัดเดียวกัน** ไม่ใช่พึ่ง GC หรือ context manager ที่ครอบไม่ถึง (2) 🔴 **ตัวแปรที่ต้องปิดต้องถูกประกาศก่อน `try`** ไม่งั้น `except`/`finally` เข้าถึงไม่ได้ (3) ⚠️ **การทำความสะอาดที่ล้มเหลวต้องไม่ทำให้ลูปตาย** (4) ✅ เทสต์ที่พิสูจน์ได้ต้อง**นับจำนวนรอบ** ไม่ใช่แค่ assert ว่าไม่โยน — ใช้ `CancelledError` จาก `from_url` เป็นทางออกที่ตั้งใจ เพราะ `except Exception` ไม่ดัก `BaseException` ⇒ `finally` ทำงานครบและรู้แน่ว่ารันกี่รอบ
- **Tests:** `bot_discord/tests/test_redis_listener_resources.py` (3 ตัว · ลบบล็อก `finally` ออก → 3/3 fail)
- **Date Added:** 2026-09-25

### 🔒 `followup.send()` **ไม่สืบทอด** `ephemeral` จาก `defer()` (M9)
- **Context/Problem:** ตรวจระบบ 2026-09-23 (M9) — `/finance debtors` และ `/finance collection` แสดง "ชื่อนักเรียน + ยอดเงิน" เป็นรายคน แต่ตอบแบบสาธารณะ ⇒ ครูรันในห้องประกาศแล้วทั้งเซิร์ฟเวอร์เห็นว่าใครค้างเท่าไร
  🔎 `my-debts` ทำถูกอยู่แล้ว ⇒ ปัญหาไม่ใช่ "ไม่รู้จัก ephemeral" แต่เป็น **ความไม่สม่ำเสมอระหว่างคำสั่งที่หน้าตาคล้ายกัน**
- **Root Cause:** `defer()` กับ `followup.send()` เป็นคนละการเรียก และ **`ephemeral` ไม่ไหลตามกัน** ⇒ `await interaction.response.defer()` เฉย ๆ แล้ว `followup.send(embed=..., ephemeral=True)` จะเหลือ **"Bot is thinking…" ค้างสาธารณะ** ในห้อง
  ⚠️ **ข้อความ error ก็ต้อง ephemeral ด้วย** — ข้อความ error อาจมีรายละเอียดภายใน
- **Correct Pattern/Solution:** คำสั่งที่เปิดเผยข้อมูลรายคนต้อง ephemeral **ทั้งเส้น** ตั้งแต่ `defer()`
  ```python
  await interaction.response.defer(ephemeral=True)          # ⬅️ ต้องมี
  ...
  await self._reply(interaction, embed, ephemeral=True)
  ```
  📌 **`/finance summary` ตั้งใจให้เป็นข้อความสาธารณะต่อไป** — เป็นยอดรวมของห้อง ไม่มีชื่อใคร · ถ้าวันหนึ่งมีคนเพิ่มชื่อลงใน embed นั้น ต้องพลิกเป็น ephemeral ด้วย
- **Rule:** (1) 🔴 **ข้อมูลรายคน = ephemeral ทั้งเส้น รวม `defer()`** (2) 🔴 **"ข้อมูลภาพรวม" กับ "ข้อมูลรายคน" เป็นคนละนโยบาย** — การรวมยอดไม่ต้อง ephemeral แต่พอมีชื่อต้องพลิกทันที ⇒ เขียนกติกานี้ไว้ใน docstring ของ cog ไม่ใช่ปล่อยให้เป็นความรู้ในหัว (3) ⚠️ คำสั่งที่หน้าตาคล้ายกันต้องมีนโยบายเหมือนกัน — ความไม่สม่ำเสมอคือร่องรอยของบั๊ก
- **Tests:** ยังไม่มีเทสต์อัตโนมัติ (ต้องมี Discord จริง) — อาศัย docstring ของ cog เป็นที่เก็บกติกา
- **Date Added:** 2026-09-25

### 🌿 ไฟล์ "หายไป" จากแบรนช์ ≠ ไฟล์หาย — commit ที่ถูก cherry-pick ไปอยู่คนละเส้นทาง
- **Context/Problem:** รันเทสต์บอททั้งชุดบนแบรนช์ `fix/audit-h4-roster-status` ได้ **40 ตัว** แต่คาดว่า **61** (37 + 21 + 3) ⇒ สงสัยว่า unittest discovery ข้ามโมดูลไปเงียบ ๆ (ซึ่งจะแปลว่าเทสต์ที่เขียนไว้ไม่เคยถูกรัน)
- **Root Cause:** `test_api_client.py` **ไม่ได้หายไป** — มันถูก commit ไว้บนแบรนช์ `fix/audit-h5-frontend-errors` ซึ่งมี **สามคอมมิตซ้อนกัน** (H5 frontend → H7 bot → H8+M8 bot) ส่วนแบรนช์ที่รันเทสต์นั้นแยกจาก `main` ⇒ เห็นแค่ 37 + 3 = 40 ซึ่ง **ตรงกับการ discovery พอดี** ⇒ discovery ไม่ได้ข้ามอะไรเลย
  🔎 **สิ่งที่ทำให้เกือบสรุปผิด:** ตัวเลข 40 "ดูน้อยกว่า" 61 จึงชวนให้ตั้งสมมติฐานว่าเครื่องมือพัง ทั้งที่คำอธิบายง่ายกว่าคือ **แบรนช์ต่างกัน**
- **Correct Pattern/Solution:** ก่อนสรุปว่าไฟล์/เทสต์หาย ให้ถาม git ตรง ๆ
  ```bash
  git log --oneline --all -- path/to/file          # ไฟล์นี้อยู่ในคอมมิตไหน
  git branch --contains <sha>                      # แบรนช์ไหนมีคอมมิตนั้น
  git cat-file -e <branch>:path/to/file && echo YES  # มีจริงบนแบรนช์นั้นไหม
  ```
  🔑 **และแก้ที่ต้นเหตุของความสับสน:** คอมมิตหลายเรื่องที่ซ้อนบนแบรนช์เดียวทำให้ **PR หนึ่งใบพาสามเรื่องไปด้วย** ⇒ แตกเป็นแบรนช์ละเรื่อง (`git branch -f` ย่อแบรนช์ที่ยังไม่ push ได้) แล้ว cherry-pick เรื่องที่เหลือลงแบรนช์ใหม่ที่แยกจาก `main`
- **Rule:** (1) 🔴 **ตัวเลขเทสต์ไม่ตรงให้ตรวจ "แบรนช์" ก่อน "เครื่องมือ"** — คำอธิบายที่ต้องสมมติว่าทุกอย่างพังมักไม่ใช่คำตอบ (2) 🔴 **หนึ่งคอมมิต = หนึ่งเรื่อง และหนึ่งแบรนช์ = หนึ่งเรื่อง** — คอมมิตที่ซ้อนกันจะทำให้ทั้งการนับเทสต์และการรีวิวสับสน (3) ✅ ยืนยันด้วยคำสั่ง git ที่ตอบตรงคำถาม แทนการเดาจากอาการ
- **Tests:** ไม่มี (เป็นบทเรียนกระบวนการ) — ตรวจด้วย `git log --all -- bot_discord/tests/test_api_client.py` แล้วเจอคอมมิตเดียวคือ `afb5c3e`
- **Date Added:** 2026-09-25

### ⚙️ GitHub Actions อ่าน `.github/workflows/` **ที่ราก repo เท่านั้น** — ไฟล์ในโฟลเดอร์ย่อยไม่เคยถูกรัน
- **Context/Problem:** ตรวจระบบ 2026-09-23 (T1) บันทึกไว้ว่า "ไม่มี CI เลย" ต่อมาพบไฟล์ `deploy.yml` **สามไฟล์** ⇒ เกือบสรุปผิดสองทาง: ทั้งที่ "ไม่มี CI" และ "มี CI ที่ deploy อัตโนมัติ"
- **Root Cause:** ไฟล์อยู่ที่ `backend/.github/workflows/deploy.yml`, `frontend/.github/...`, `bot_discord/.github/...` ⇒ **GitHub ไม่เคยอ่าน** เพราะ Actions ค้นหา workflow ที่ **`.github/workflows/` ของราก repository เท่านั้น** ⇒ ไฟล์เหล่านี้เป็นไฟล์ตาย
  🔎 **และถึงถูกอ่านก็ยังพัง:** ทุกไฟล์ `cd ~/classroom-management/classroom-management_backend` แต่ checkout จริงอยู่ที่ `~/classroom-management_project/classroom-management/` ⇒ path ไม่ตรง และคำสั่ง restart ทุกตัวถูกคอมเมนต์ทิ้งไว้
  🔑 **ข้อสรุปที่สำคัญต่อความปลอดภัย:** การ merge เข้า `main` **ไม่** ทำให้ production deploy — การ deploy ยังเป็น `./pull_all.sh` ที่รันมือจาก checkout ของ production เท่านั้น
- **Correct Pattern/Solution:** (1) ถ้าต้องการ CI ให้ย้ายไปที่ `.github/workflows/` ที่ราก (2) ถ้าไม่ใช้ ให้ **ลบไฟล์ตายทิ้ง** เพราะไฟล์ deploy ที่ไม่ทำงานคือกับดักความเข้าใจ — คนอ่านจะเชื่อว่ามี safety net ทั้งที่ไม่มี
  ⚠️ **อย่าเข้าใจผิดว่า "มีไฟล์ = มี CI"** — ต้องยืนยันว่า workflow ถูกสั่งรันจริง (ดูแท็บ Actions หรือ `gh run list`)
- **Rule:** (1) 🔴 **ยืนยันว่า CI ทำงานจริงก่อนเชื่อว่ามี** — ไฟล์ที่วางผิดที่ให้ความมั่นใจปลอมแบบเดียวกับเทสต์ที่ไม่เคยรัน (2) 🔴 **ไฟล์ deploy/infra ที่ไม่ได้ใช้ต้องถูกลบ** ไม่ใช่ปล่อยไว้ให้เข้าใจผิด (3) ✅ **"merge แล้ว deploy ไหม" ต้องตอบให้ได้ก่อนสั่ง merge** — คำตอบเปลี่ยนระดับความเสี่ยงของการกระทำทั้งหมด
- **Tests:** ไม่มี (ตรวจด้วย `git ls-files | grep -i workflow` แล้วเทียบกับกติกาของ GitHub Actions)
- **Date Added:** 2026-09-25

### 🧹 ลบโมดูลแล้วทิ้ง DDL ไว้ = ตาราง "งอกใหม่" ทุกครั้งที่บูต (L8)
- **Context/Problem:** ผลตรวจระบบ 2026-09-23 (L8) พบตาราง `mtn_locations` · `mtn_tickets` · `mtn_logs` ว่างเปล่าค้างอยู่ในฐานข้อมูล ทั้งที่ไม่มีโค้ดไหนอ่านเขียนเลย ⇒ เกือบสั่ง `DROP TABLE` ตรง ๆ แล้วปิดเรื่อง
- **Root Cause:** โมดูลซ่อมบำรุงถูกลบไปแล้วจริงในคอมมิต `93e8aa9` ("remove maintenance module" — ลบ `routers/maintenance_router.py` · `services/maintenance_service.py` · `models/maintenance_schemas.py`) **แต่ DDL ยังอยู่ใน `backend/core/init_db.py`** ซึ่งถูกรัน**ทุกครั้งที่ backend บูต** ⇒ `DROP TABLE` ครั้งเดียวได้ผลแค่จนถึง restart รอบถัดไป แล้ว `CREATE TABLE IF NOT EXISTS` จะสร้างตารางเปล่ากลับมา ⇒ **"ลบแล้วงอกใหม่"** ซึ่งแย่กว่าไม่ลบ เพราะทำให้เข้าใจว่าสะอาดแล้วทั้งที่ยังไม่
  🔴 **กับดักที่สองซ่อนอยู่ในเทสต์:** `conftest.py` ยัง `TRUNCATE TABLE users, rooms, mtn_locations CASCADE` ⇒ ถ้า DROP ตารางก่อนแก้โค้ด เทสต์**ทั้งชุด**จะพังทันทีด้วย `relation "mtn_locations" does not exist` — ไม่ใช่พังเฉพาะเทสต์ที่เกี่ยวข้อง เพราะมันเป็น autouse fixture ⇒ อาการที่เห็นคือ "เทสต์พังยกชุดทั้งที่งานเป็นแค่การเก็บกวาด"
  🔎 **สาเหตุที่มองข้ามง่าย:** `93e8aa9` ลบ **ไฟล์** ซึ่งเห็นได้จาก `git log --diff-filter=D --name-only` แต่ DDL **ไม่ใช่ไฟล์** — มันเป็นบรรทัดในไฟล์ที่ยังอยู่ ⇒ รีวิวด้วยการดูรายชื่อไฟล์ที่ถูกลบไม่มีทางเห็น
- **Correct Pattern/Solution:** ลบให้ครบ **สามที่** ไม่ใช่ที่เดียว
  1. **DDL** ใน `init_db.py`
  2. **fixture/เทสต์** ที่อ้างชื่อตาราง (`conftest.py`)
  3. **เอกสาร** ที่ยก SQL นั้นมาอ้าง (`CLAUDE.md` · `docs/skills.md`)
  ```bash
  grep -rn 'mtn_locations\|mtn_tickets\|mtn_logs' --include='*.py' --include='*.ts' --include='*.vue' --include='*.md' .
  # เจอแค่ init_db.py + conftest.py ⇒ ยืนยันว่าเป็นซากจริง ไม่มีใครใช้
  ```
  🔑 **ลำดับที่ถูกคือ "โค้ดก่อน ข้อมูลทีหลัง"** — merge + deploy โค้ดที่ถอด DDL **ก่อน** แล้วค่อย DROP ตาราง ถ้าสลับกัน deploy รอบถัดไปจะสร้างตารางคืนทันที
- **Rule:** (1) 🔴 **`CREATE TABLE IF NOT EXISTS` ในฟังก์ชันที่รันทุกบูต = การลบตารางใน DB ไม่ถาวร** — ต้องถอด DDL ก่อนเสมอ (2) 🔴 **การลบโมดูลต้องลบครบ โค้ด + DDL + fixture** ลบแค่ไฟล์ไม่พอ (3) ⚠️ **autouse fixture ที่อ้างตารางที่ถูกถอดจะพังยกชุด** ไม่ใช่พังเฉพาะเทสต์ที่เกี่ยวข้อง (4) ✅ ตรวจด้วย `grep` ทั้ง repo ก่อนสรุปว่า "ไม่มีใครใช้" — อย่าดูแค่รายชื่อไฟล์ที่ถูกลบใน git
- **Tests:** เทสต์ backend ทั้งชุด `1115 passed, 1 skipped, 0 failed` หลังถอด DDL — ยืนยันว่าไม่มีเทสต์ไหนพึ่งตาราง `mtn_*`
- **Date Added:** 2026-09-25

### 🩺 `/health` ที่คืน **200** ตอน DB ล่ม = healthcheck ที่โกหก (H9)
- **Context/Problem:** ผลตรวจระบบ 2026-09-23 (H9) พบว่า `health_check()` ใน `main.py` มีสาขา `except` ที่ `return {"status": "error"}` **โดยไม่ตั้ง HTTP status** ⇒ FastAPI คืน **200 พร้อม body ที่บอกว่า error** — ฟังดูเหมือนแค่เรื่องความสวยงามของ API แต่จริง ๆ แล้วมันปิดสวิตช์ safety net ทั้งตัวของ Swarm
- **Root Cause:** `docker-compose.app.yml` ผูก healthcheck ของ backend ไว้กับ `curl -f http://localhost:8000/health` และ **`curl -f` (fail) จะ exit != 0 เฉพาะเมื่อ HTTP status >= 400** ⇒ เมื่อ backend ต่อ DB ไม่ได้ มันยังตอบ 200 ⇒ `curl -f` **ผ่าน** ⇒ Swarm นับ task นั้นว่า `healthy` ทั้งที่ให้บริการจริงไม่ได้เลย
  🔴 **ผลที่ร้ายจริงอยู่ที่จังหวะ deploy:** `update_config: {order: start-first}` + `replicas: 3` ⇒ Swarm เห็น task ใหม่ "healthy" จึง**ฆ่า task เก่าที่ใช้งานได้จริงทิ้ง** ⇒ ผู้ใช้เจอ error จากทุก request แทนที่จะเป็น "deploy ล้ม แล้วของเก่ายังรับงานอยู่" — คือความเสียหายเต็มจำนวนจากการ deploy ที่ควรจะไม่มีผลกระทบ
  🔎 **ตระกูลเดียวกับบั๊ก frontend ที่ไม่มี healthcheck** (502 ตอน deploy) ต่างกันแค่ชั้น: อันนั้น task ใหม่ยังไม่ทันฟังพอร์ต อันนี้ task ใหม่ฟังพอร์ตแล้วแต่ตอบ error ทุกคำขอ
- **Correct Pattern/Solution:** `raise HTTPException(status_code=503, detail={"status": "error", "database": "disconnected"})` — และ `try` ต้องคร่อม**ทั้งบล็อก** (ทั้ง `acquire()` และ `fetchval()`) ไม่ใช่แค่ตอน acquire เพราะ connection ตายกลางทางเจอบ่อยกว่า
  ⚠️ **ผลข้างเคียงที่ตั้งใจไว้ (ไม่ใช่บั๊ก):** เมื่อ DB ล่มจริง task ที่ healthcheck ไม่ผ่านจะถูก Swarm ฆ่าแล้วเริ่มใหม่เป็นวงจร ซึ่งดูเหมือนแย่ แต่ถูกต้องกว่า — task นั้นให้บริการไม่ได้อยู่แล้ว และการตายทำให้เห็นใน `docker service ps` แทนที่จะเงียบ ๆ คืน 200 ให้ผู้ใช้เป็นคนเจอ error เอง
  ℹ️ **แก้ H9 แล้ว rolling update ยังมีสะดุดสั้น ๆ ได้ (วัดจริง: 3 จาก 45 ตัวอย่างเป็น `000`/`502`)** — healthcheck คุมแค่ตอน Swarm *ฆ่า task เก่า* ไม่ได้คุมตอน Traefik *เริ่มส่ง traffic ให้ task ใหม่* ⇒ อย่าคาดว่า 503 จะทำให้ deploy ไร้รอยต่อ
- **Rule:** (1) 🔴 **`except` ที่ `return` เฉย ๆ ใน healthcheck = healthcheck ที่ไม่เคย fail** — ต้อง `raise HTTPException` ให้ status ตรงกับความจริงเสมอ (2) 🔴 **แก้ status code แล้วต้องมีเทสต์ที่ยืนยันว่า "มีคนใช้ status นั้นจริง"** — ไม่งั้นวันหนึ่งมีคนถอด `-f` ออกหรืองัดไปยิง path อื่น แล้ว 503 ก็ไร้ความหมายโดยไม่มีใครรู้ (3) ⚠️ **body ของ `/health` เป็น public route (ไม่มี auth)** ⇒ ห้ามให้ exception ต้นทางรั่วออก เพราะข้อความจาก asyncpg อาจพา host/port/user ของ DB ติดมา — คืนค่าคงที่เท่านั้น
- **Tests:** `backend/tests/test_health_check.py` (ไฟล์ใหม่ 5 เทสต์) — ครอบทั้งเส้นปกติ (200), `acquire()` พัง (503), query พัง (503), ไม่รั่ว exception, และเทสต์ "สายไฟ" ที่**แกะ `docker-compose.app.yml` จริง** มาดูว่ามี `curl -f ... /health`
  🔬 **ยืนยันว่าเทสต์จับบั๊กจริง (mutation test):** เอา `return {"status": "error"}` กลับไปใส่ ⇒ **3 จาก 5 เทสต์ fail** พร้อมข้อความ `HTTP/1.1 200 OK` คู่กับ `ConnectionRefusedError` ใน log
  เทสต์ backend ทั้งชุดหลังแก้: `1120 passed, 1 skipped in 2639.73s`
  ⚠️ **กับดักตอนเขียนเทสต์ตัวสุดท้าย:** `test_runner` เมานต์แค่ `./backend:/app` ⇒ ราก repo **ไม่ได้อยู่ในคอนเทนเนอร์** (`parents[2]` ชี้ไปที่ `/`) ⇒ เทสต์จะ `skip` เงียบ ๆ ตลอดกาล ต้องเมานต์ไฟล์ compose เข้าไปแบบอ่านอย่างเดียว (`./docker-compose.app.yml:/repo/docker-compose.app.yml:ro`) และ **ห้ามใช้ `yaml` module** เพราะ `PyYAML` ไม่อยู่ใน `requirements.txt` (ยืนยันแล้ว) — แยกด้วย indent เอา ไม่คุ้มที่จะเพิ่ม dependency เข้า production image เพื่อให้เทสต์อ่านไฟล์ได้
- **Date Added:** 2026-09-26

### 🏷️ `docker stack deploy` ที่ไม่ได้ `export IMAGE_TAG` = ถอยหลังเงียบ ๆ 8 สัปดาห์
- **Context/Problem:** `docker-compose.app.yml` เขียน image ไว้ทั้งสามตัวเป็น `classroom-${ENV_NAME}-backend:${IMAGE_TAG:-latest}` ⇒ **`IMAGE_TAG` ไม่ใช่ค่าที่ compose หาเองจาก git** มันเป็นแค่ตัวแปร environment ที่ `pull_all.sh` เป็นคน `export` ให้
- **Root Cause:** `pull_all.sh` กับ `oh_shit.sh` ต่างก็ `export IMAGE_TAG=$(git rev-parse --short HEAD)` เอง แต่ **สคริปต์ไม่มี `set -e`** และคำสั่งนี้อยู่ *หลัง* งานอื่น ⇒ ถ้ารัน `docker stack deploy` **มือ** (เช่นตอนแก้แค่ `.env` หรือแก้ compose โดยไม่ต้อง build ใหม่) จะไม่มีใคร export ให้ ⇒ `${IMAGE_TAG:-latest}` ตกไปใช้ tag `:latest`
  🔴 **`classroom-{production,staging}-{backend,frontend,bot}:latest` ทั้ง 6 tag เก่ามาก** (ตรวจแล้ว: 8 สัปดาห์) และ **ไม่มีอะไร error** — `docker stack deploy` จะสำเร็จ, `docker service ls` จะขึ้น `3/3` สีเขียว ⇒ ได้ระบบที่ดูปกติแต่รันโค้ดย้อนหลังสองเดือน ซึ่งเป็นความผิดพลาดที่หาไม่เจอด้วยการดู service status
- **Correct Pattern/Solution:** ก่อน `docker stack deploy` ด้วยมือ **ทุกครั้ง**
  ```bash
  export IMAGE_TAG=$(git rev-parse --short HEAD)
  docker stack deploy -c docker-compose.app.yml ${ENV_NAME}_app
  ```
  🔑 **ทาสี `:latest` ทิ้งไม่ได้ ⇒ ต้องทาสี "ตัวที่รันจริง" แทน** — หลัง deploy ให้เทียบ `docker service inspect <svc> --format '{{.Spec.TaskTemplate.ContainerSpec.Image}}'` กับ `git rev-parse --short HEAD` ของ checkout เสมอ เพราะ `docker service ls` ไม่ได้โชว์ tag ให้ดู
  ✅ **ปิดกับดักที่ต้นทางแล้ว (2026-09-26):** เปลี่ยน `${IMAGE_TAG:-latest}` เป็น `${IMAGE_TAG:?"..."}` ⇒ "ลืม export" = **deploy ล้มดัง ๆ** แทนที่จะถอยไปรัน `:latest` เงียบ ๆ
  ```yaml
  image: classroom-${ENV_NAME}-backend:${IMAGE_TAG:?"IMAGE_TAG is required. Run pull_all.sh first"}
  ```
  ⚠️ **ข้อความ error ห้ามมีเครื่องหมายขีด `-` เท่านั้น** — ถ้ามี docker จะ "ไม่ฟ้อง error" แต่ตัดข้อความที่ขีดตัวแรก แล้วเอาส่วนที่เหลือไปเป็นชื่อ tag เงียบ ๆ ซึ่งแย่กว่าเดิม (ทดสอบกับ `docker stack config` จริง 2026-09-26)
    🔴 **ข้อจำกัดมีข้อเดียว: ห้ามมีขีด `-` ที่ตำแหน่งใดก็ได้** — parser อ่าน `-` เป็นไวยากรณ์ `:-` แล้วถือว่าข้อความข้างหลังคือ *ค่า default* ⇒ `${IMAGE_TAG:?a-b}` ไม่ error แต่ได้ tag `b` / `${IMAGE_TAG:?run pull-all now}` ได้ tag `all now`
    ❌ **แก้ 2026-09-26 (แก้ตัวเอง):** เอกสารนี้เคยเขียนว่า "ต้องใส่เครื่องหมายคำพูดด้วย" — **ไม่จริง** ทดสอบซ้ำ 6 แบบแล้ว ข้อความที่ไม่มีขีด **ล้มดัง ๆ เสมอ** ไม่ว่าจะใส่คำพูดหรือไม่ (`:` `=` `*` `/` `.` และเว้นวรรคใช้ได้หมด) ⇒ คำพูดเป็นเรื่องรสนิยม ไม่ใช่ข้อบังคับ
    📌 ที่สำคัญคือ **ข้อความที่ใช้จริงต้องไม่มีขีด** — และของจริงใน `docker-compose.app.yml` ก็ไม่มี จึงทำงานถูก แต่คำอธิบายที่ผิดทำให้คนแก้ต่อใส่ขีดโดยคิดว่าคำพูดช่วยได้ ⇒ ต้องแก้ให้ตรง
  🧪 **จะทดสอบ compose ต้องใช้ `docker stack config` — ห้ามใช้ `docker compose config`** (พิสูจน์ 2026-09-26) เพราะสองตัวนี้ **อ่าน `.env` ไม่เหมือนกัน**:
  | คำสั่ง | อ่าน `.env` | ผลกับไฟล์เดียวกัน + `.env` ที่มีค่าครบ |
  |---|---|---|
  | `docker compose config` | ✅ อ่าน | `img-FROMDOTENV:FROMDOTENV` (ผ่าน) |
  | `docker stack config` | ❌ **ไม่อ่าน** | ล้ม: `required variable IMAGE_TAG is missing a value` |
  ⇒ production deploy ด้วย `docker stack deploy` ⇒ **`docker compose config` ให้คำตอบคนละอย่างกับที่เครื่องจริงเจอ** = "ผ่านในเครื่อง แต่ล้มบนเครื่องจริง" ซึ่งเป็นความผิดพลาดที่แพงที่สุดแบบหนึ่ง · การทดสอบที่ตรงคือ `docker stack config -c docker-compose.app.yml` แล้ว `export` ค่าเองเหมือนที่ `pull_all.sh` บรรทัด 5 ทำ (นี่คือเหตุที่ตอนทดสอบในโฟลเดอร์ชั่วคราว `ENV_NAME` ออกมาเป็นค่าว่าง)
  ✅ **ไม่กระทบทาง rollback:** ทั้ง `pull_all.sh` (บรรทัด 24) และ `oh_shit.sh` (บรรทัด 17) ต่าง `export IMAGE_TAG` เองก่อน deploy ⇒ ยังทำงานปกติ (ตรวจแล้ว — สำคัญ เพราะถ้า `oh_shit.sh` ไม่ export การ rollback ฉุกเฉินจะพังทันที)
- **Rule:** (1) 🔴 **compose ที่อ้าง `${VAR}` ต้องมีคน `export` ให้ — ไม่มี = ค่า default ที่มักเป็น `latest`** และ `latest` ในเครื่องนี้คือ image เก่า ไม่ใช่ของใหม่ (2) 🔴 **`docker stack deploy` สำเร็จ + replica ครบ ≠ deploy ถูกเวอร์ชัน** — ต้องยืนยันที่ image tag/digest (3) ✅ แก้ `.env`/compose อย่างเดียวก็ต้อง `export IMAGE_TAG` เหมือนกัน — ไม่มีข้อยกเว้น
- **Tests:** ไม่มี (เป็นบทเรียน infra) — ตรวจด้วย `grep -rn 'IMAGE_TAG' --include='*.yml' --include='*.sh' .` แล้วเทียบว่า compose อ้าง แต่สคริปต์เป็นคนให้ค่า
- **Date Added:** 2026-09-26

### 🪤 ตัวตรวจที่ยิง "ใช้เครื่องมือนี้ได้ไหม" **ตอนที่กับดักยังติดอยู่** ⇒ ถอยไปใช้ทางสำรองเงียบ ๆ
- **Context/Problem:** เขียน `.github/workflows/ci-compose.yml` แล้วต้องเลือกว่า step ทดสอบจะ render compose ด้วย `docker stack config` (ตัวที่ production ใช้จริง) หรือถอยไป `docker compose config` (ตัวที่คิดว่า runner ใช้ได้) จึงเขียน probe ว่า `if docker stack config -c docker-compose.app.yml >/dev/null 2>&1; then …` **ก่อน** ที่จะ `export IMAGE_TAG`
- **Root Cause:** probe ถูกรันในสถานะที่ **กับดัก `${IMAGE_TAG:?...}` ยังไม่ถูกปลด** ⇒ `docker stack config` ล้ม **เพราะกับดักของเราเอง** ไม่ใช่เพราะเครื่องไม่มีความสามารถนั้น ⇒ ตัวแปร `RENDER` ตกไปที่ทางสำรอง **ทุกครั้ง** และยัง `echo` ข้อความที่ **อ้างความเท็จ** ว่า "docker stack config ใช้ไม่ได้กับ runner นี้"
  🔴 **จับได้เพราะรันบนเครื่องนี้ซึ่งเป็น swarm manager จริง** — ตามข้อความที่มันพิมพ์ มันควรใช้ `docker stack config` ได้ แต่กลับถอยไปใช้ตัวสำรอง ⇒ ความผิดพลาดแบบนี้ **มองไม่เห็นจากผลลัพธ์** (CI เขียวทั้งสองทาง) เห็นได้จาก **ข้อความที่มันรายงาน** เท่านั้น
  ⚠️ **โทษคือ "ทดสอบผิดตัว"** — ทั้ง workflow จะการันตีความถูกต้องของ compose ด้วย engine คนละตัวกับที่ production ใช้ ทั้งที่สามารถใช้ตัวจริงได้ · เป็นตระกูลเดียวกับ `docker compose config` vs `docker stack config` ที่อ่าน `.env` ไม่เหมือนกัน (หัวข้อข้างบน)
- **Correct Pattern/Solution:** ตั้งค่าให้ครบก่อน probe — ย้าย `export IMAGE_TAG=ci00000` ขึ้นไป **เหนือ** บล็อก `if` แล้วค่อย `unset` ทีหลังสำหรับเทสต์เคส "ไม่มี IMAGE_TAG"
  ✅ **ผลพลอยได้ที่แก้สมมติฐานเดิมของผม:** พอ probe ทำงานถูก **GitHub runner ก็ใช้ `docker stack config` ได้** (log: `ℹ️ ใช้ docker stack config (ตรงกับ production)`) ⇒ ข้อสันนิษฐานว่า "runner ไม่ได้อยู่ใน swarm mode จึงใช้ไม่ได้" **ไม่จริง** — ทางสำรองจึงไม่เคยถูกใช้เลย และ CI ได้ทดสอบด้วยคำสั่งเดียวกับ production จริง ๆ
- **Rule:** (1) 🔴 **probe ความสามารถของเครื่องมือ ต้องรันในสถานะที่ "ทุกอย่างพร้อม"** — ถ้าสิ่งที่กำลังทดสอบทำให้ probe ล้มได้เอง ผลลัพธ์จะเป็น false negative ที่ **ดูเหมือนข้อจำกัดของ environment** (2) 🔴 **`if cmd >/dev/null 2>&1` ทิ้งสาเหตุของความล้มเหลวทั้งหมด** ⇒ ถ้าผลของ probe เปลี่ยนเส้นทางที่เหลือของงาน ต้องเก็บ stderr ไว้โชว์อย่างน้อยตอนที่มันล้ม (3) ⚠️ **ข้อความ `echo` ที่อ้างเหตุผลต้องมีคนตรวจ** — "ใช้ไม่ได้กับ runner นี้" เป็นคำกล่าวอ้างเกี่ยวกับโลก ไม่ใช่คำอธิบายโค้ด
- **Tests:** ทดสอบ 4 กรณีกับไฟล์ที่จงใจทำให้พัง (ลบกับดัก / ใส่ขีด / เพิ่ม service ที่ 4 / ต้นฉบับ) แล้วยืนยันว่า CI บน runner จริงเลือก `docker stack config` — ดู PR #89
- **Date Added:** 2026-09-26

### 🔍 `grep` ทั้งไฟล์บน config ที่ **เอกสารตัวเอง** ⇒ นับเกิน เพราะคอมเมนต์มีแพตเทิร์นจริงอยู่
- **Context/Problem:** ตัวตรวจใน `.github/workflows/ci-compose.yml` ต้องยืนยันว่ากับดัก `${IMAGE_TAG:?...}` ยังอยู่ครบทั้ง 3 service (backend/frontend/bot_discord) เขียนด้วย `re.findall(r'\$\{IMAGE_TAG:\?([^}]*)\}', open('docker-compose.app.yml').read())` แล้ว assert `len(msgs) == 3`
- **Root Cause:** **คอมเมนต์ในไฟล์เดียวกันนั้นยกตัวอย่าง `${IMAGE_TAG:?...}` ไว้** (คำอธิบายกับดักที่เพิ่มใน PR #86/#87) ⇒ regex ทั้งไฟล์นับได้ **4** ทั้งที่กับดักจริงมี **3** ⇒ ตัวตรวจล้มทั้งที่ไฟล์ถูกต้อง 100%
  🔎 **นี่คือราคาของคอมเมนต์ที่ดี** — ยิ่งคอมเมนต์อธิบายแพตเทิร์นได้ชัดเท่าไร โอกาสที่ตัวตรวจแบบ "สแกนทั้งไฟล์" จะชนมันยิ่งสูง ⇒ **ไฟล์ที่เอกสารตัวเองได้ จะพังตัวตรวจแบบนี้เสมอ** ไม่ใช่เรื่องเฉพาะไฟล์นี้
- **Correct Pattern/Solution:** กรองเอา **เฉพาะบรรทัดที่ปฏิบัติการ** ก่อน แล้วค่อยจับแพตเทิร์น — ที่นี่คือ `re.match(r'\s*image:', l)` ⇒ ได้ 3 บรรทัดพอดี
  ```python
  img_lines = [l for l in lines if re.match(r'\s*image:', l)]
  if len(img_lines) != 3: sys.exit(1)          # จำนวน service ต้องครบ
  for l in img_lines:
      if not re.findall(r'\$\{IMAGE_TAG:\?([^}]*)\}', l): sys.exit(1)   # ทุกตัวต้องมีกับดัก
  ```
  ✅ **ได้ของแถมจากการเช็คแบบต่อบรรทัด:** ตรวจได้ทั้ง "กับดักหาย" และ "**service ใหม่ที่ไม่มีกับดัก**" ซึ่งแบบนับรวมทั้งไฟล์จับไม่ได้เลย (เพิ่ม service ที่ 4 แล้วนับได้ 4 = ผ่าน ทั้งที่ตัวใหม่ไม่มีกับดัก) — พอเพิ่มการเช็คจำนวนบรรทัด `image:` เป็น 3 ก็จับได้ทันที
- **Rule:** (1) 🔴 **ห้าม `grep`/regex ทั้งไฟล์บนไฟล์ที่คอมเมนต์อ้างโค้ดจริง** — ให้กรองบรรทัดที่ปฏิบัติการก่อนเสมอ (2) 🔴 **ตัวตรวจควรผูกกับ "บรรทัดที่ต้องมี" ไม่ใช่ "จำนวนที่เจอ"** — การนับรวมตอบไม่ได้ว่า *ตัวไหน* ขาด (3) ⚠️ **เขียนตัวตรวจแล้วต้องทดลองกับไฟล์ที่จงใจทำให้พังก่อน commit** ไม่งั้นความผิดพลาดจะย้ายจากโค้ดไปอยู่ในตัวตรวจ แล้ว CI จะเขียวตลอดกาลโดยไม่มีใครรู้ว่ามันตรวจอะไรอยู่
- **Tests:** 4 กรณีที่ต้องล้ม — ลบกับดักออกจาก `bot_discord` (`❌ บรรทัดนี้ไม่มีกับดัก`), ใส่ขีดในข้อความ error (`❌ ข้อความมีขีด`), เพิ่ม service ที่ 4 (`❌ บรรทัด image: มี 5 แต่ต้องมี 3`), และต้นฉบับที่ต้องผ่าน (`✅ กับดักครบ 3 จุด`)
- **Date Added:** 2026-09-26

### ⏰ `default` ในโค้ด ≠ ค่าที่มีผลจริง — และค่าที่ "ดูสมเหตุสมผล" ใน `.env.example` คือต้นทางที่ทำให้มันผิดต่อกันเป็นปี
- **Context/Problem:** ผู้ใช้รายงานว่า "จำไม่ได้ว่าล็อกอินอะไรไป ต้องล็อกอินใหม่แทบทุกครั้ง บางทีวันนึงก็ไปซะละ" ต้องตอบให้ได้ว่าอะไรทำให้ session ตาย — ไม่ใช่เดา
- **Root Cause:** `backend/core/config.py:27` ประกาศ `ACCESS_TOKEN_EXPIRE_MINUTES: int = 43200` (30 วัน) แต่มันคือ **`default` ของ pydantic-settings ซึ่ง `.env` ทับเสมอ** — และ `~/ops/deploy/classroom-management/.env:22` ตั้งไว้ **`1440` = 24 ชั่วโมงพอดี** ตรงกับคำว่า "วันนึงก็ไปซะละ" แบบไม่ต้องตีความ
  🔴 **ตัวการคือ `.env.example:26` ที่เขียน `1440` ไว้เหมือนกัน** ⇒ ค่าที่ "ดูตั้งใจ" ถูกคัดลอกต่อทุกครั้งที่ deploy ใหม่ และ **ไม่มีใครสงสัยเพราะมันดูเป็นตัวเลขที่ตั้งใจใส่** (24 ชม. ฟังดูสมเหตุสมผลสำหรับ access token)
  ⚠️ **และไม่มี refresh mechanism อยู่ในระบบเลยแม้แต่ตัวเดียว** ⇒ token ตายแล้วจบ ขั้นตอนคือ `401` → `frontend/src/services/api.ts` ลบ storage ทั้งชุด → เด้ง `/login` ⇒ ผู้ใช้ต้องล็อกอินมือเปล่า ซึ่งตรงกับที่เขาบอกว่า "ต้องล็อกอินใหม่"
  🔎 **`default` ในโค้ดที่ไม่มีใครเห็น = กับดัก** — โค้ดอ่านแล้วเหมือนตั้ง 30 วัน แต่ของจริง 1 วัน และ grep หา `ACCESS_TOKEN` ในโค้ดจะเจอแต่ `43200` ⇒ **อ่านโค้ดอย่างเดียวสรุปผิดได้ ต้องเปิด `.env` ของเครื่องที่รันจริง**
- **Correct Pattern/Solution:** ยืดเป็น 30 วัน **พร้อมเพิ่มกลไกต่ออายุ** ไม่งั้น 30 วันก็ยังตายอยู่ดี — `POST /api/auth/refresh` ที่รับ **เฉพาะ token ที่ยังไม่หมดอายุ** ⇒ ไม่ต้องมี grace window ของ token ที่ตายแล้ว จึงไม่ทำให้อายุของ token ที่หลุดยาวขึ้น
  ```python
  # backend/services/auth_service.py
  async def refresh_access_token(pool: asyncpg.Pool, user_id: int) -> str:
      exists = await conn.fetchval("SELECT 1 FROM users WHERE id = $1 AND deleted_at IS NULL", user_id)
      if not exists:                      # ถูกลบ/ปิดไปแล้วระหว่างถือ token — ห้ามต่ออายุให้
          raise HTTPException(status_code=404, detail="User not found")
      return create_access_token(data={"user_id": str(user_id)})
  ```
  ฝั่ง frontend (`refreshSession()` ใน `stores/auth.ts`) throttle **12 ชม.** และ **ล้มเหลวแล้วต้องเงียบ ห้ามล้าง token** — เน็ตกระตุกครั้งเดียวไม่ควรกลายเป็นการเตะผู้ใช้ออก (นี่คือบั๊กที่เขียนง่ายที่สุดในฟีเจอร์นี้)
  ⇒ ผลลัพธ์: ใช้งานต่อเนื่อง = ไม่มีวันหลุด · หยุดใช้ 30 วัน = ล็อกอินใหม่
- **Rule:** (1) 🔴 **ค่า config ที่มีผลจริงคือ `.env` ของเครื่องที่รัน — `default` ในโค้ดใช้ยืนยันไม่ได้** ต้องเปิดไฟล์นั้นดู (2) 🔴 **แก้ `.env.example` ด้วยทุกครั้งที่แก้ค่าจริง** ไม่งั้นเครื่องถัดไปรับค่าผิดต่อ — และค่าที่ผิดนั้นจะดู "ตั้งใจ" จนไม่มีใครตรวจ (3) ⚠️ **อายุ token ที่ยาวขึ้นโดยไม่มี refresh = แค่ยืดเวลาตาย ไม่ใช่การแก้** และ (4) 🔴 **auto-refresh ที่ล้มเหลวต้องไม่ล้าง session** — แยก "ต่ออายุไม่ได้" ออกจาก "ไม่ได้ล็อกอิน" ให้ขาด
- **Tests:** `backend/tests/test_auth_refresh.py` (7 เคส) ล็อกไว้ว่า token ใหม่ **ใช้งานได้จริง** (ยืนยันด้วยการยิง `/api/auth/me` ด้วย token นั้น ไม่ใช่แค่ดูว่าได้ string มา), `exp` ยาวขึ้น, `user_id` เป็น **str** เท่ากับตอน login, และ **token ที่หมดอายุแล้วต้องได้ 401** (พิสูจน์ว่าไม่มี grace window) · ฝั่ง frontend `stores/__tests__/roomState.spec.ts`
- **Date Added:** 2026-09-27

### 🧊 เปลี่ยน `ref` เป็น `computed` แล้ววิว ~20 ไฟล์ **ไม่รู้ตัว** — เพราะมันก็อปค่าใส่ `const` ตอน `setup()`
- **Context/Problem:** ต้องการให้ "ห้องที่เปิดอยู่" แยกตามแท็บ (สองแท็บอยู่คนละห้องพร้อมกันได้) จึงต้องเปลี่ยน `currentRoomId`/`currentRole`/`currentPermissions` จาก `ref` เป็น `computed` ที่คำนวณจาก `activeRoomId` + `rooms` — ตั้งใจว่าจะได้ **ไม่ต้องแตะวิวที่เรียกใช้ ~35 ไฟล์** เพราะชื่อกับชนิด (`number | null`) เท่าเดิม
- **Root Cause:** ชนิดเท่าเดิม **ไม่พอ** — วิวเหล่านี้ไม่ได้อ่าน store แบบ reactive แต่ **ดึงค่าออกมาใส่ `const` ตอน `setup()` ครั้งเดียว** แล้วใช้ `const` นั้นตลอดอายุ component:
  ```
  views/tasks/{TaskList,AddTask,EditTask}.vue · views/students/{StudentList,StudentProfile}.vue
  views/finance/{CreditList,DebtorList,FinancialStatements,ReceiptDetail,FinanceSettings,AddTransaction}.vue
  views/activities/{ManageActivity,CompareActivities}.vue · components/activities/ActivityForm.vue
  views/schedules/ScheduleManager.vue · views/roadmap/RoadmapView.vue · views/actions/SendMessage.vue
  ```
  ⇒ สลับห้องจาก dropdown แล้ว component **ไม่ remount** = ยังยิง API ของ **ห้องเดิม** ต่อ ⇒ **ข้อมูลผิดห้องแบบเงียบ ๆ ไม่มี error ให้เห็น** ซึ่งอันตรายกว่าพังดัง ๆ มาก
  🔎 **`computed` ทำให้ค่าทันสมัยขึ้น แต่ไม่ได้ทำให้คนที่ "ก็อปค่าไปแล้ว" ทันสมัยตาม** — การเปลี่ยนชนิดข้อมูลใน store ปลอดภัยเฉพาะกับผู้บริโภคที่ผูกแบบ reactive เท่านั้น การไล่แก้ 20 ไฟล์คือความเสี่ยงที่สูงกว่าทางอื่น
- **Correct Pattern/Solution:** **บังคับ remount ที่ระดับ layout จุดเดียว** แทนที่จะแก้ 20 ไฟล์:
  ```vue
  <!-- frontend/src/layouts/MainLayout.vue -->
  <RouterView :key="`${route.path}::${authStore.currentRoomId ?? 'none'}`" />
  ```
  ⇒ สลับห้องเมื่อไร วิวถูกสร้างใหม่ทั้งอันและอ่านค่าล่าสุดเสมอ · ไฟล์เดียว ครอบทุกวิวปัจจุบันและ**วิวที่จะเขียนเพิ่มในอนาคต** (ซึ่งถ้าล็อกด้วยเทสต์ไม่ได้ ก็ต้องกันด้วยโครงสร้างแบบนี้)
  🔴 **คอมเมนต์กำกับไว้ในไฟล์แล้ว** ว่าทำไม `:key` ต้องมี `currentRoomId` — ไม่งั้นคนที่มาลบ `:key` ทีหลังจะคืนบั๊กนี้ทั้งชุดโดยไม่มีอะไรฟ้อง
- **Rule:** (1) 🔴 **ก่อนเปลี่ยนค่าที่ store แจกจ่าย ต้องหา "คนที่ก็อปค่าไปใช้แล้ว" ให้ครบ** — `grep -rn 'const .* = .*Store\.'` คือคำตอบ ไม่ใช่ดูชนิดข้อมูล (2) 🔴 **`ref` → `computed` ไม่ breaking ที่ชนิด แต่ breaking ที่ "จังหวะเวลา"** (3) ✅ **ถ้าผู้บริโภคมีจำนวนมากและมีรูปแบบเดียวกัน ให้แก้ที่จุดรวม (layout/key) ไม่ใช่แก้ทีละไฟล์** (4) ⚠️ **ข้อมูลผิดห้องเงียบ ๆ ต้องถูกกันด้วยโครงสร้าง ไม่ใช่ด้วยวินัยของคนเขียนวิว**
- **Tests:** `frontend/src/stores/__tests__/roomState.spec.ts` (10 เคส) ล็อกสัญญา 6 ข้อ: ห้องเก็บใน `sessionStorage` ไม่ใช่ `localStorage` · แท็บใหม่ fallback ไปห้องล่าสุด · **สองแท็บถือคนละห้องจากรายการชุดเดียวกัน** · สิทธิ์เปลี่ยนตามห้องที่สลับไป · ห้องหลุดจากรายการ → `currentRoomId` เป็น `null` · **ผู้ใช้เดิมที่มีคีย์รุ่นเก่าถูกย้ายเข้าที่ ไม่ถูกเด้งกลับหน้าเลือกห้อง**
  🔴 **เทสต์ข้อสุดท้ายจับ regression จริงก่อน ship:** `readActiveRoomId()` เช็คแค่ `sessionStorage` กับ `last_room_id` ซึ่ง **ผู้ใช้ที่อัปเกรดยังไม่มีทั้งคู่** ⇒ `currentRoomId` เป็น `null` ⇒ router guard เด้งผู้ใช้เดิม **ทุกคน** กลับ `/lobby` แก้ด้วยการเพิ่ม `?? safeGetItem('current_room_id')` เป็น fallback สุดท้าย
- **Date Added:** 2026-09-27

### 🚦 `pull_all.sh` คืน exit 0 แล้ว **ยังตรวจไม่ได้** — ระหว่าง rollout มี replica เก่ากับใหม่ปนกัน
- **Context/Problem:** deploy production เสร็จ (`✅ อัปเดตเสร็จสมบูรณ์` exit 0) แล้วตรวจว่าโค้ดใหม่ขึ้นจริงด้วยการยิง `POST /api/auth/refresh` — ซึ่ง**ก่อน deploy ได้ 404** (route ยังไม่มี) และถ้าขึ้นจริงต้องได้ **401** ผลคือ
  ```
  docker service ls  →  production_app_backend  3/3  classroom-production-backend:d6ef166   ← ดูเหมือนเสร็จแล้ว
  docker ps          →  พบ container backend 4 ตัว (ไม่ใช่ 3)
  env ใน container   →  1440 × 3 (เก่า)  +  43200 × 1 (ใหม่)
  POST /refresh      →  404        ← เกือบสรุปว่า "deploy ล้มเหลว"
  ```
- **Root Cause:** `docker-compose.app.yml` ตั้ง `update_config: { parallelism: 1, order: start-first }` ⇒ **สร้าง task ใหม่ก่อน แล้วค่อยปิดตัวเก่า** ระหว่างนั้นจึงมี replica เก่า+ใหม่ทำงานพร้อมกันถึง 4 ตัว และ **Traefik ยัง load-balance ไปที่ตัวเก่าด้วย** ⇒ คำขอที่ยิงไปโดนตัวเก่าได้
  ⚠️ **`docker service ls` แสดง `3/3` ตั้งแต่ต้น** เพราะมันนับ "จำนวน task ที่รัน" ไม่ได้บอกว่า **task ที่รันเป็นเวอร์ชันไหน** — และ `{{.Image}}` ในคำสั่งนั้นก็อ่านจาก spec ซึ่งอัปเดตไปแล้วตั้งแต่ตอน deploy ไม่ใช่จาก container ที่รันจริง
  🔴 **นี่คือกับดัก "ตรวจแล้วดูเหมือนล้มเหลว"** ซึ่งอันตรายกว่า "ไม่ตรวจ" เพราะผลลัพธ์ที่ได้ **ผิดทางเดียวที่คนมักไม่ตรวจซ้ำ** — ถ้าสรุปว่า deploy ล้มแล้วสั่ง rollback (`oh_shit.sh`) ทั้งที่ของใหม่กำลังขึ้น จะได้ระบบที่ **ถอยหลังลง** โดยไม่มีใครรู้สาเหตุ
- **Correct Pattern/Solution:** รอให้ **ทุก container ที่รันอยู่เป็น env/เวอร์ชันใหม่หมด** ก่อนตรวจ — นับจาก `docker ps` (ของจริง) ไม่ใช่ `docker service ls` (ของ spec):
  ```bash
  for i in $(seq 1 60); do
    n_new=0; n_old=0
    for c in $(docker ps --filter "name=production_app_backend" --format '{{.ID}}'); do
      if docker inspect "$c" --format '{{range .Config.Env}}{{println .}}{{end}}' \
         | grep -q '^ACCESS_TOKEN_EXPIRE_MINUTES=43200'; then n_new=$((n_new+1)); else n_old=$((n_old+1)); fi
    done
    [ "$n_new" -ge 3 ] && [ "$n_old" -eq 0 ] && break     # ครบ 3 และไม่มีตัวเก่าเหลือ
    sleep 10
  done
  ```
  ✅ **ตรวจซ้ำหลังรอ:** 401 ทั้ง 6 ครั้งติดกัน · env ใหม่ 3/3 · `/health` 200 · หน้าเว็บ 200 · bot ต่อ gateway สำเร็จ ⇒ ยืนยันว่า deploy สำเร็จจริง
  ✅ **ทางตรวจที่เชื่อได้ที่สุดคือยิง endpoint ซ้ำหลายครั้ง** — ระหว่าง rollout จะได้ **404 สลับ 401** (แล้วแต่ replica) พอได้ค่าติดกันหมดจึงสรุปได้
- **Rule:** (1) 🔴 **`docker service ls` ขึ้น `3/3` ไม่ได้แปลว่า deploy จบ** — `start-first` มีช่วงที่เก่า+ใหม่ปนกัน (2) 🔴 **คำสั่งที่ `exit 0` แล้ว ยังไม่ใช่หลักฐานว่าโค้ดใหม่รับงาน** ต้องยืนยันที่ container จริง (`docker inspect` / `docker ps`) (3) ⚠️ **ผลตรวจที่ "ดูเหมือนพัง" ต้องตรวจซ้ำก่อนสรุป** โดยเฉพาะก่อนตัดสินใจอย่างกลับไม่ได้ (4) ✅ **ตรวจด้วย endpoint ที่ "ก่อน deploy ต้อง 404"** เป็นวิธีพิสูจน์ว่าโค้ดใหม่ขึ้นจริงโดยไม่ต้องมี credential ใด ๆ — ใช้ได้กับทุก deploy ที่เพิ่ม route
- **Tests:** ไม่มี (บทเรียน infra) — พิสูจน์ด้วย `docker ps` เทียบจำนวน container กับ `desired`, `docker inspect` เทียบ env ต่อ container, และยิง endpoint ซ้ำจนได้ค่าคงที่ · deploy 2026-09-27 (PR #92)
- **Date Added:** 2026-09-27

### 🧱 `CREATE TABLE IF NOT EXISTS` ไม่เคยสร้างคอลัมน์ใหม่บน DB จริง — และ migration ที่ไม่มี lock จะชนกันตอน 3 replica บูต
- **Context/Problem:** ระบบนี้ไม่มีระบบ migration มาเลย สคีมาทั้งหมดอยู่ใน `core/init_db.py` (958 บรรทัด, `CREATE TABLE IF NOT EXISTS` ทั้งไฟล์) ⇒ บน DB โปรดักชันที่มีตารางอยู่แล้ว ทุกบล็อกเป็น **no-op** สิ่งที่เพิ่ม "ข้างใน CREATE TABLE" จึงไม่ถูกสร้าง — เคยเจอจริงกับ `finance_receipts.batch_id` (มีเทสต์ล็อกไว้ที่ `test_init_db_upgrade_path.py`) แต่ไม่มีที่ให้เพิ่มคอลัมน์ยุคหน้า
- **Root Cause:** `IF NOT EXISTS` แปลว่า "ถ้าตารางมีอยู่ ไม่ต้องทำอะไร" ไม่ใช่ "ถ้าคอลัมน์ขาด ให้เติม" — และการ "แก้ init_db ให้มีของใหม่" ยังพังเงียบอีกชั้น: เทสต์ทุกตัวรันบน DB ที่ `init_db` สร้างใหม่เอี่ยม ⇒ เขียวหมด ขณะที่ DB จริงไม่ถูกแตะ
  🔎 กับดักที่สอง: backend รัน **3 replica** และทุกตัวเรียก setup ตอนบูตพร้อมกัน ⇒ runner ที่อ่าน "ยังไม่มีใคร apply" แล้วทุกตัวลงมือ รัน SQL ซ้ำและตายที่ PK ของตารางบันทึก version ทั้งที่สคีมาเรียบร้อยแล้ว
  🔎 กับดักที่สาม: ตั้ง regex ชื่อไฟล์เป็น `\d{3}` แต่เขียนไฟล์จริงเป็น `0001_` (4 หลัก) ⇒ loader คืนลิสต์ว่าง **ไม่มี error** — เทสต์ loader เป็นตัวจับ (ถ้าไม่มีเทสต์นี้ "ไม่มี migration" จะดูเหมือน "ระบบยังไม่ต้องมี migration")
- **Correct Pattern/Solution:**
  ```python
  # backend/core/migrations/runner.py
  await conn.execute("SELECT pg_try_advisory_lock($1)", APPLY_LOCK_KEY)  # ลูป 60 วิ
  applied = {r["version"]: r["checksum"] for r in await conn.fetch(...)}
  for m in pending:
      if stored := applied.get(m.version):
          if stored != m.checksum: raise MigrationDriftError(...)  # แก้ของเก่า = บูตไม่ขึ้น
          continue
      async with conn.transaction():          # ต่อไฟล์ ⇒ ล้มกลางทางไม่ทิ้งครึ่ง ๆ
          for stmt in m.statements: await conn.execute(stmt)
          await conn.execute("INSERT INTO schema_migrations ...")
  ```
  - `init_db()` = "DB ใหม่ต้องได้ทุกตาราง"; `apply_migrations()` = "DB เดิมต้องได้ของใหม่" — เรียกตามลำดับนี้ใน `main.py` lifespan
  - `conftest.py` ต้องเรียกทั้งสองด้วย ไม่งั้นตารางที่มาจาก migration ไม่มีในเทสต์
  - loader ปฏิเสธ `DROP TABLE`/`DROP COLUMN`/`TRUNCATE` และเลขไฟล์ซ้ำ ก่อนแตะ DB เลย
- **Rule:** (1) 🔴 **เปลี่ยนสคีมา = เขียน migration ใหม่เท่านั้น** ห้ามแก้ `init_db.py` ให้ตารางที่มีอยู่แล้วได้คอลัมน์ใหม่ (2) 🔴 **ห้ามแก้ migration ที่ apply แล้ว** — เขียนเลขถัดไป (3) 🔴 **ทุก runner ต้องถือ lock ก่อนอ่านสถานะ** ไม่ใช่แค่ตอนเขียน (4) 🔴 **`0` ที่คืนมาต้องแยกออกจาก "ไม่เคยรัน"** — log ให้เห็นจำนวนไฟล์ในโค้ดด้วย (5) ⚠️ **loader ที่ค้นไฟล์ผิดแบบคืนลิสต์ว่าง = ฟีเจอร์ที่ไม่มีใครรู้ว่าหาย** ต้องมีเทสต์ที่อ่านไฟล์จริงและ assert ว่าลิสต์ที่ได้เรียงถูก
- **Tests:** `backend/tests/test_migrations.py` — idempotent (รันซ้ำได้ 0 + แถวเดียว), rollback ต่อไฟล์, drift, **สอง pool apply พร้อมกันแล้วได้ `[0, 1]`**, loader ปฏิเสธคำสั่งทำลายข้อมูล/เลขซ้ำ/`SQL` ว่าง · `test_init_db_upgrade_path.py` ยังต้องเขียว
- **Date Added:** 2026-10-24

### 🧪 E2E ที่ "ผ่าน" ต้องยิง API จริง — และ `docker compose run > ไฟล์.json` พังเงียบเมื่อเครื่องไม่มี buildx
- **Context/Problem:** ก่อนงานนี้ `frontend/e2e/vue.spec.ts` เป็น scaffold ของ Vite (`h1 = "You did it!"`) ที่ตกทุกครั้ง ⇒ ไม่มีใครรัน e2e เลย ("e2e เขียว" ไม่เคยถูกพิสูจน์). ระบบล็อกอินด้วย OAuth เท่านั้น จึงไม่มีทางกดปุ่ม login ในเทสต์ได้โดยไม่พึ่ง provider จริง
- **Root Cause:**
  1. **ล็อกอิน:** OAuth callback ต้องมี secret + โดเมนจริง ⇒ e2e ที่เริ่มจากหน้า login จะเปราะและช้าโดยไม่ได้ทดสอบอะไรเพิ่ม
  2. **`docker compose run … > session.json`:** compose ใช้ **legacy builder** เมื่อเครื่องไม่มี buildx (VPS นี้และ runner ทั่วไป) ⇒ `#0 building with "default" instance…` ถูกพิมพ์ลง **stdout** ปนหัวไฟล์ JSON → `JSON.parse` ล้มด้วย `Unexpected end of JSON input` ทั้งที่ exit code ยังเป็น 0 บางครั้ง. รอบแรก "ดูเหมือนผ่าน" เพราะ image ถูก build ไปแล้วและ compose ไม่พิมพ์อะไร
  3. **project name:** compose ตั้งชื่อ project ตามชื่อโฟลเดอร์ ⇒ `docker-compose.e2e.yml` กับ `docker-compose.test.yml` อยู่โฟลเดอร์เดียวกัน = **project เดียวกัน** ⇒ `down --remove-orphans` ของฝั่งหนึ่งไปลบ container ของอีกฝั่ง (เห็นจริง: `up` เตือน orphan `classroom_test_postgres`) และชื่อ image/network ทับกัน
- **Correct Pattern/Solution:**
  ```yaml
  # docker-compose.e2e.yml
  name: classroom-e2e          # แยก project จาก docker-compose.test.yml
  e2e_seed:
    profiles: ["seed"]
    command: ["python", "/app/scripts/e2e_seed.py", "/out/session.json"]
    volumes:
      - ./frontend/e2e/.auth:/out
  ```
  ```bash
  mkdir -p frontend/e2e/.auth && rm -f frontend/e2e/.auth/session.json
  docker compose -f docker-compose.e2e.yml --profile seed run --rm --no-deps \
      --user "$(id -u):$(id -g)" e2e_seed        # เขียนไฟล์เอง ไม่พึ่ง stdout
  node -e "const s=require('./frontend/e2e/.auth/session.json'); if(!s.token) process.exit(1)"
  ```
  - ข้ามเฉพาะ OAuth: seed user/room/สมาชิกใน DB ของ E2E แล้วออก JWT ด้วย `create_access_token` **ตัวเดียวกับที่ login ใช้จริง**; `page.addInitScript` เขียน localStorage/sessionStorage ก่อนแอปโหลด ⇒ router guard, room bootstrap, API call, ฟอร์ม ถูกทดสอบจริงทั้งหมด
  - `--user $(id -u):$(id -g)` จำเป็นเพราะ image รันเป็น `appuser` (uid 1000) ซึ่งเขียนโฟลเดอร์ที่ runner สร้างไม่ได้
  - `sessionStorage` ใส่ผ่าน `page.addInitScript` ได้ (Playwright `storageState` รองรับแค่ localStorage)
- **Rule:** (1) 🔴 **อย่า redirect stdout ของคำสั่ง docker ลงไฟล์ข้อมูล** — ใช้ bind mount และให้โปรแกรมเขียนไฟล์เอง (2) 🔴 **compose ทุกไฟล์ในโฟลเดอร์เดียวกันต้องมี `name:`** ถ้าเป็นคนละ stack (3) 🔴 **เทสต์ที่ไม่มีข้อมูลต้อง skip พร้อมเหตุผล ไม่ใช่ผ่านหลอก** และต้องมีขั้นตอน validate ไฟล์ก่อนรันไม่งั้น skip จะกลายเป็นความเงียบ (4) ⚠️ `CI=1` เปลี่ยน `vite preview` เป็นพอร์ต 4173 ⇒ backend ต้อง allow origin นี้ใน CORS (ยิง API ตรง ไม่ผ่าน proxy)
- **Tests:** `frontend/e2e/smoke.spec.ts` (2 เคส: `/` → dashboard ไม่เด้ง login · สร้างงานแล้วเห็นในรายการ) รันกับ Postgres + backend image จริงผ่าน `docker-compose.e2e.yml` — ผ่าน 2/2 ด้วย `CI=1 npx playwright test --project=chromium`
- **Date Added:** 2026-10-24

### 🎨 Codemod สีทั้งระบบ: hex ไม่ได้อยู่ใน `class=` อย่างที่คิด — และด่านที่ไม่ได้พิสูจน์ว่าจับได้ คือด่านที่ไม่มี
- **Context/Problem:** ระบบมีชื่อสีดิบ `emerald-*`(100) `amber-*`(87) `red-*`(159) `sky-*`(13) `rose-*`(10) `blue-*`(3) กระจาย 45 ไฟล์ และ hex อีก 191 จุด — ต้องเปลี่ยนเป็น `ok/warn/danger/info` เพื่อให้ "สี" กลายเป็น "ความหมาย" และมีด่านกันถอยหลัง
- **Root Cause:**
  1. **hex ไม่ได้อยู่ในคลาส** — ค้น `class="…[#rrggbb]…"` ได้ **0 จุด** ตัวเลข 184 ที่คิดไว้มาจาก hex ทั้งหมด ซึ่งจริง ๆ อยู่ที่ `confirmButtonColor: '#1d4ed8'` (96 ครั้ง, 33 ไฟล์), `cancelButtonColor: '#78716c'` (38), HTML ที่ประกอบเองใน `Swal.fire({ html })` และสีกราฟ Chart.js ⇒ **Tailwind ไม่มีทางแตะค่าพวกนี้** ต้องมีไฟล์ค่าสีฝั่ง JS แยก (`src/constants/theme.ts`)
  2. **`#1d4ed8` vs `#1D4ED8`** — ตัวสะกดต่างกันสองแบบ จึง grep ตรง ๆ พลาดครึ่งหนึ่ง
  3. **แทรก import ผิดที่** — สคริปต์แทรกหลัง "บรรทัดที่ขึ้นต้นด้วย `import` บรรทัดสุดท้าย" ⇒ ไปตกกลาง `import type {\n  ThaiAddressModule,\n} from …` ทำให้ vue-tsc ฟ้อง `TS1003 Identifier expected` หลายไฟล์ ต้องยึด **บรรทัดที่จบคำสั่ง import จริง** (`^\s*\} from ['"]…['"];?$`) ไม่ใช่บรรทัดแรกของ import
  4. **สคริปต์ตรวจที่เขียนเองก็ผิดได้** — ตัว parse mutation fixture ที่ผมเขียนจับ description มาปนกับ code ⇒ รายงาน "77 จุดไม่ตรง" ทั้งที่ของจริงตรงหมด ต้องใช้ harness จริง (`node …/_mutation_row_action_menu.mjs` → 39/39) ไม่ใช่ script ad-hoc
- **Correct Pattern/Solution:**
  ```js
  // tailwind.config.js
  import colors from 'tailwindcss/colors'
  colors: { ok: colors.emerald, warn: colors.amber, danger: colors.red, info: colors.sky }
  ```
  ```ts
  // src/constants/theme.ts — ค่าที่ JS ต้องใช้ (Swal/Chart.js/inline style)
  export const UI_COLOR = { brand: '#1d4ed8', danger: '#dc2626', neutral: '#78716c', … }
  ```
  - codemod แทน `\b(emerald|amber|red|sky|rose|blue)-(\d{2,3})\b` → ชื่อความหมาย (ค่า hex เท่าเดิมทุกเฉด — ตรวจได้จาก CSS ที่ build แล้ว: `bg-ok-50` = `rgb(236 253 245)`)
  - ด่าน `scripts/check-brand-colors.mjs` (hex) และ `check-status-palette.mjs` (ชื่อสี) **ตัดคอมเมนต์ก่อนตรวจโดยรักษาจำนวนบรรทัด** ⇒ เลขบรรทัดที่รายงานยังตรง
  - ไฟล์ที่อนุญาตให้มี hex มี 3 ไฟล์เท่านั้น: `tailwind.config.js`, `src/constants/theme.ts`, `src/assets/main.css` (+ `Login.vue` สำหรับ SVG โลโก้ Google)
- **Rule:** (1) 🔴 **ด่านใหม่ต้องพิสูจน์ว่าจับได้จริง** — สร้างไฟล์ probe ที่ละเมิดกฎ, รัน, เห็น exit 1, ลบ probe (ทำทั้งสองด่านก่อนเชื่อ) (2) 🔴 **แทรก import ด้วย anchor ที่เป็นคำสั่งสมบูรณ์** ไม่ใช่ "บรรทัดล่าสุดที่ขึ้นต้นด้วย import" (3) ⚠️ ก่อน codemod ต้องนับของจริงด้วย regex ที่ตรงกับ **บริบทที่ค่าไม่ได้อยู่ในคลาส** — อย่าเชื่อตัวเลขจากความจำ (4) ⚠️ สีของบุคคลที่สาม (โลโก้ Google/Discord) เป็นข้อยกเว้นถูกต้อง — ใส่ `PROVIDER_COLOR` ไม่ใช่ปรับให้เข้ากับพาเลตต์เรา
- **Tests:** `npm run lint` (มี `lint:colors` + `lint:palette` ต่อท้าย), probe ยืนยันสองทาง (ไฟล์ละเมิด → exit 1 · คอมเมนต์เท่านั้น → exit 0), type-check/build/unit 215/215, mutation harness 39/39
- **Date Added:** 2026-10-24

### ⏰ เทสต์ที่ hardcode ช่วงวันที่ + ข้อมูลถูกสร้างที่ `NOW()` = ระเบิดเวลา (และ error ชี้ผิดที่)
- **Context/Problem:** `test_budget_overview_counts_revenue_from_credit_application` ตกเป็นตัวเดียวจาก 1,141 ตัว (ตรวจเมื่อ 2026-10-24) ด้วยข้อความ *"รายได้จากการหักเครดิตต้องถูกนับเข้างบ — ถ้าได้ 0 แปลว่าลืมแก้ `reference_type IN (...)`"* ⇒ ดูเหมือนโค้ดบั๊ก แต่ `budgets.py:488` มี `'student_credit_apply'` ครบแล้ว
- **Root Cause:** ตัวเทสต์สร้างงบ+ถาม overview ด้วยช่วง `2026-09-01 → 2026-09-30` **ตายตัว** ขณะที่รายการบัญชีจากการหักเครดิตถูกบันทึกด้วย `NOW()` ของ DB ⇒ เทสต์ผ่านเฉพาะเดือน ก.ย. 2026 และตกเองเมื่อเวลาเดินพ้นช่วง. อันตรายคือ **ข้อความ error ถูกเขียนไว้ให้ชี้ไปที่สาเหตุที่พบได้บ่อย** ซึ่งไม่ใช่สาเหตุจริงในครั้งนี้ — คนอ่าน log จะไปแก้ `budgets.py` ที่ถูกอยู่แล้ว
- **Correct Pattern/Solution:**
  ```python
  window_start = (date.today() - timedelta(days=7)).isoformat()
  window_end   = (date.today() + timedelta(days=7)).isoformat()
  ```
  ใช้ทั้งตอนสร้างงบและตอนถาม overview · ±7 วันกันเคสเทสต์รันข้ามเที่ยงคืน
- **Rule:** (1) 🔴 **ห้าม hardcode วันที่ในเทสต์ที่ข้อมูลถูกสร้างด้วย `NOW()`** — คำนวณจาก `date.today()` เสมอ (เหมือน `_make_bill(due_date=...)` ที่ต้องเป็นอนาคต) (2) ⚠️ **ข้อความ assert ต้องบอกอาการที่เห็น ไม่ใช่สาเหตุที่เดา** — ถ้าต้องชี้สาเหตุ ให้ขึ้นต้นด้วย "ถ้าได้ 0 **ทั้งที่** ช่วงวันที่ครอบคลุมวันนี้" (3) ⚠️ เทสต์ที่ "ผ่านมาตลอด" ไม่ได้พิสูจน์ว่ายังถูก — ต้องรันเต็มชุดเป็นรอบ ๆ (รอบนี้ใช้ 27 นาที)
- **Tests:** `test_finance_credits.py::test_budget_overview_counts_revenue_from_credit_application` ผ่าน · ชุดเต็ม 1140 passed / 1 skipped (ก่อนแก้) — ตัวที่ตกคือตัวนี้ตัวเดียว
- **Date Added:** 2026-10-24

### 🗺️ แยก `router/routes.ts` ออกมาแล้วเทสต์ได้ — แต่ import cycle ทำให้ `createRouter(undefined)` ระเบิดเฉพาะตอนเทสต์
- **Context/Problem:** P0.4 ย้ายตาราง route ออกจาก `router/index.ts` เป็น `router/routes.ts` เพื่อให้เทสต์ไล่ตรวจได้ว่า "ทุก route มี `meta.title` / เมนูชี้ path ที่มีจริง / catch-all อยู่ท้ายสุด" — พอ import `@/router/routes` ใน vitest ปรากฏ `TypeError: Cannot read properties of undefined (reading 'forEach')` ที่ `createRouterMatcher` ⇒ `routes` เป็น `undefined` ตอนสร้าง router
- **Root Cause:** วงจร import ที่ **มีอยู่ก่อนแล้ว** แต่ไม่เคยถูกเปิดเผย:
  `router/index.ts` → `router/routes.ts` → (static import) `MainLayout.vue` → `stores/auth.ts` → `router/index.ts`
  ในแอปจริง `main.ts` import router ก่อน จึงไม่พัง แต่เมื่อ **เทสต์ import `routes.ts` เป็นตัวแรก** ลำดับการประเมินกลายเป็น routes → layout → store → index ⇒ `index.ts` ถูกประเมิน **ระหว่างที่ `routes` ยังไม่ถูกกำหนดค่า** ⇒ `createRouter({ routes: undefined })`
  (เดิม `index.ts` import layout แบบ static เหมือนกัน แต่ไม่มีใคร import `routes.ts` ก่อน `index.ts`)
- **Correct Pattern/Solution:**
  ```ts
  // router/routes.ts — layout เป็น lazy chunk ด้วย (ไม่ใช่แค่ view)
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    children: [ … ],
  }
  ```
  - `routes.ts` กลายเป็นข้อมูลล้วน (import แค่ `routeTitles`) ⇒ ไม่มีทางเกิดวงจรตอน module load
  - `router/index.ts` เหลือแค่ `createRouter` + guard + `document.title` (`afterEach` อ่าน `meta.title`)
  - เพิ่ม `router/__tests__/routes.spec.ts` ที่ตรวจ: title ครบ, `routeTitles` ไม่มีคีย์ค้าง/ไม่ขาด, เมนูชี้ path จริง, catch-all เป็นตัวสุดท้ายและมีตัวเดียว, ทุกหน้าในแอปมี `navTab`
- **Rule:** (1) 🔴 **ไฟล์ที่เป็น "ข้อมูล" (route table/menu) ต้องไม่ import layout/component แบบ static** — ใช้ `() => import()` เสมอ ไม่งั้นเทสต์ที่ import ไฟล์ข้อมูลจะลากทั้งแอปเข้ามาและชนวงจร (2) 🔴 **`createRouter` รับ `routes: undefined` ได้โดยไม่ฟ้อง type ถ้าค่ามาจาก import ที่ยังไม่ init** — อาการคือ error ที่ `vue-router` ไม่ใช่ที่ไฟล์เรา ให้สงสัย import cycle ทันที (3) ⚠️ `lib` ของ tsconfig ยังเป็นชุดที่ไม่มี `Array.prototype.at` — ใช้ `arr[arr.length - 1]` ในโค้ด/เทสต์ (4) ⚠️ อย่าเขียนตัวอักษรควบคุมลงในซอร์สตรง ๆ (เช่นทำ regex แทนเรนจ์รหัสอักขระด้วยตัวอักษรจริง) — ไฟล์จะถูกมองเป็น binary (`file` ตอบ `data`) และเครื่องมือค้นหาจะเงียบ; ใช้ฟังก์ชัน `charCodeAt` แทน regex
- **Tests:** `src/router/__tests__/routes.spec.ts` (0→pass), `redirect.spec.ts` (37 เคส: `//evil.com`, `https://…`, backslash, encode, CR/LF, `/login`, path ยาวเกิน), `services/__tests__/apiStatus.spec.ts`, e2e `smoke.spec.ts` เพิ่ม 2 เคส: 404 (หน้าขาว → "ไม่พบหน้าที่ต้องการ" + ชื่อแท็บ) และ deep link ตอนยังไม่เลือกห้อง (`/students` → `/lobby?next=/students` → เลือกห้อง → กลับ `/students`) — unit 311/311 · e2e 4/4 · type-check/lint/build ผ่าน · ⚠️ vue-router **ไม่ encode `/` ใน query** ⇒ assert ต้องเป็น `?next=/students` ไม่ใช่ `%2Fstudents`
- **Date Added:** 2026-10-24

### 📖 เอกสารที่เขียนมือจะเน่า — สารบัญ 228 หัวข้อต้องสร้างด้วยสคริปต์ + ด่าน CI และ glossary ต้องยอมรับว่า UI ยังไม่ตรง
- **Context/Problem:** P0.5 ตรวจ `docs/` แล้วพบสามแบบของ "เอกสารไม่ตรงของจริง": (1) `docs/system_prompt.md` สั่งว่า frontend ใช้ **DaisyUI** (ไม่ได้ติดตั้งเลย) และเรียกระบบว่า "4-Layer" ทั้งที่มี `stores/`, `layouts/`, `router/`, `utils/`, `constants/`, `components/ui/` รวม 9 ชั้น (2) เอกสารอ้าง `docs/skill.md` (ไม่มีไฟล์ — ชื่อจริง `skills.md`) 4 จุด และมี `[cite: N]` หลงเหลือจาก PDF ต้นทางใน `system_prompt.md` + `rules/testing.md` (3) `docs/skills.md` โตถึง 3,260 บรรทัด / 228 หัวข้อโดยไม่มีสารบัญ ⇒ หาเรื่องที่เคยแก้ไม่เจอ = กลับไปทำผิดซ้ำ
- **Root Cause:** เอกสารถูกเขียนครั้งเดียวตอนตั้งโปรเจกต์ แล้วโค้ดเดินต่อโดยไม่มีด่านใดตรวจความสอดคล้อง ⇒ ข้อความที่ผิด "อ่านแล้วสมเหตุสมผล" จึงอยู่รอดได้นานกว่าบั๊ก (บั๊กมีเทสต์จับ เอกสารไม่มี). สารบัญแบบเขียนมือก็เป็นปัญหาเดียวกัน: ทุกงานใหม่เพิ่มหัวข้อ 1 อัน ⇒ สารบัญเน่าทันทีที่ลืมอัปเดต
- **Correct Pattern/Solution:**
  - `scripts/skills-toc.mjs` — อ่านหัวข้อ `###` จริง (ข้าม code fence), สร้างลิงก์ anchor แบบ GitHub (ตัด emoji/เครื่องหมาย, คง `\p{M}` ของไทย, ซ้ำเติม `-1`), เขียนทับเฉพาะช่วง `<!-- TOC:START -->` … `<!-- TOC:END -->`
  - `.github/workflows/ci-docs.yml` รัน `node scripts/skills-toc.mjs --check` เมื่อ `docs/**` เปลี่ยน ⇒ ลืมอัปเดตสารบัญ = PR แดง (ไม่มี `npm ci` — สคริปต์ใช้ Node ล้วน)
  - `docs/glossary.md` = แหล่งเดียวของคำที่ผู้ใช้เห็น พร้อมตารางแปลง "ค่าใน DB → คำไทย" จาก constants จริง (`STATUS_LABELS`, `ACTIVITY_STATUS_LABELS`, `DOC_TYPE_LABELS`) ไม่ใช่คิดคำขึ้นเอง
  - `docs/system_prompt.md` §6 เพิ่มกฎ "append only ไฟล์เดียว" + "งานหนึ่งงาน = PR หนึ่งอัน" และ §8 แทนข้อบังคับ webhook ด้วยข้อความว่า n8n ตายแล้ว (รายงานในแชทแทน)
- **Rule:** (1) 🔴 **เอกสารที่อ้างว่า "ต้องทำแบบนี้" ต้องชี้ไฟล์/ฟังก์ชันจริงได้** — ถ้าเขียนชื่อ tool/โฟลเดอร์ ให้ `grep` ยืนยันก่อน (DaisyUI ผ่านมาได้เพราะไม่มีใครเช็ค) (2) 🔴 **รายการที่โตทุกงาน (สารบัญ, glossary, changelog) ต้องมีตัวสร้าง + `--check`** อย่าฝากไว้กับความจำ (3) ⚠️ **glossary ต้องบันทึกความไม่ตรงที่ยังแก้ไม่เสร็จด้วย** — เจอจริง: `StudentList.vue` ใช้ "ใช้งาน/ปิดใช้งาน" ขณะที่ backend ใช้ "กำลังเรียน/พ้นสภาพ" และ `TaskList.vue` เรียก `done` ว่า "ส่งแล้ว" ขณะที่ toast เรียก "เสร็จแล้ว" ⇒ เขียนกำกับว่า "ยังไม่ตรง (แก้ใน P1)" ดีกว่าเขียนคำที่ยังไม่มีในระบบแล้วอ้างว่าถูกต้อง (4) ⚠️ `docs/skill.md` ≠ `docs/skills.md` — ชื่อไฟล์ผิดหนึ่งตัวอักษรทำให้ agent ใหม่หาความรู้ไม่เจอและเริ่มจากศูนย์
- **Tests:** `node scripts/skills-toc.mjs --check` → `✅ สารบัญตรงกับหัวข้อจริง (229 หัวข้อ)` · `grep -rn "DaisyUI\|docs/skill\.md\|\[cite:" docs/ CLAUDE.md frontend/src` เหลือเฉพาะข้อความในหัวข้อนี้ที่เล่าเรื่องเดิม (ไฟล์จริง = 0) · สคริปต์รันซ้ำได้ผลเท่าเดิม (idempotent) · พิสูจน์ด่าน: เติมหัวข้อปลอม 1 บรรทัด → `--check` exit 1 แล้วคืนไฟล์ → exit 0
- **Date Added:** 2026-10-24

### 🏷️ ป้ายสถานะเดียวกันถูกเขียนซ้ำ 3 วิว — ternary สองทางทำให้ "รออนุมัติ" กลายเป็น "พ้นสภาพ"
- **Context/Problem:** P1 ตามด้วย glossary ที่บันทึกไว้ตั้งแต่ P0.5: `StudentList.vue` ใช้ "ใช้งาน / รออนุมัติ / ปิดใช้งาน", `StudentProfile.vue` ใช้ "กำลังศึกษา / พ้นสภาพ", `Lobby.vue` ใช้ "ใช้งาน / รออนุมัติ / ปิดใช้งาน" และ `TaskList.vue` เรียก `done` ว่า "ส่งแล้ว" ทั้งที่ backend (`STATUS_LABELS`) และ `docs/glossary.md` กำหนด "กำลังเรียน / รออนุมัติ / พ้นสภาพ" กับ "ยังไม่เสร็จ / เสร็จแล้ว" ไว้แล้ว
- **Root Cause:** ข้อความสถานะเป็น string ที่เขียนใน template ตรง ๆ ไม่มีแหล่งเดียว ⇒ แต่ละหน้าเขียนคำใหม่ตามบริบทที่คนเขียนคิดตอนนั้น และไม่มีเทสต์ไหนสนใจคำพวกนี้ เพราะข้อความเหล่านี้ไม่เคยถูก assert อาการที่ร้ายกว่าคำเพี้ยนคือ `StudentProfile.vue` เขียน ternary 2 ทาง (`active ? … : พ้นสภาพ`) บนสถานะ 3 ค่า ⇒ นักเรียนที่ยัง **รออนุมัติ** ถูกแสดงเป็น **พ้นสภาพ** พร้อมป้ายแดง ซึ่งเป็นข้อมูลผิด ไม่ใช่แค่คำไม่สวย (ประเภทเดียวกันกับ `Lobby.vue` ที่ fallback ของสถานะไม่รู้จักก็ใช้คำ "ปิดใช้งาน")
- **Correct Pattern/Solution:**
  ```ts
  // frontend/src/constants/statusLabels.ts — แหล่งเดียวของคำไทย
  export const STUDENT_STATUS_LABELS = { active: 'กำลังเรียน', pending: 'รออนุมัติ', inactive: 'พ้นสภาพ' } as const;
  export const TASK_STATUS_LABELS = { pending: 'ยังไม่เสร็จ', done: 'เสร็จแล้ว' } as const;
  export function studentStatusLabel(status: string) {
    return STUDENT_STATUS_LABELS[status as keyof typeof STUDENT_STATUS_LABELS] ?? UNKNOWN_STATUS_LABEL;
  }
  ```
  - วิวทุกที่ (`StudentList`, `StudentProfile`, `Lobby`, `TaskList`) เรียกฟังก์ชัน/ค่าคงที่นี้ ไม่เขียนคำซ้ำ
  - ป้ายโทนสีทำเป็น 3 ทางเสมอเมื่อสถานะมี 3 ค่า (เขียว/เหลือง/เทา) — "พ้นสภาพ" เป็นสถานะปกติ ไม่ใช่ error จึงไม่ใช้ `danger-*`
  - เทสต์ `constants/__tests__/statusLabels.spec.ts` ล็อกคำตรงกับ glossary + fallback ของสถานะที่ไม่รู้จัก
  - `docs/glossary.md` เปลี่ยนจาก "⚠️ ยังไม่ตรง (แก้ใน P1)" เป็นตัวชี้ไฟล์จริงทั้งฝั่ง backend และ Vue
- **Rule:** (1) 🔴 **ข้อความที่ผู้ใช้เห็นและมาจากค่า enum ต้องมีแหล่งเดียว** — ถ้าคำเดียวกันโผล่เกินหนึ่งไฟล์ ให้ย้ายเข้า `constants/` ก่อนแก้หน้าถัดไป (2) 🔴 **สถานะ 3 ค่าห้ามใช้ ternary 2 ทาง** — เขียน `if` ครบทุกค่า + fallback "ไม่ทราบสถานะ" เสมอ; อาการที่เห็นคือข้อมูลผิดเงียบ ๆ ไม่ใช่ crash (3) ⚠️ สถานะ "ปิด/พ้นสภาพ" ใช้โทนกลาง (stone) ไม่ใช่แดง — แดงสงวนไว้ให้ข้อผิดพลาด/เลยกำหนด (4) ⚠️ คำอธิบายกำหนดส่ง ("ส่งวันนี้", "เลยกำหนดมา 3 วัน") ไม่ใช่ป้ายสถานะ จึงไม่ต้องย้ายเข้า constants แต่ต้องไม่ใช้คำซ้ำกับป้ายสถานะ (`done` = "เสร็จแล้ว" ไม่ใช่ "ส่งแล้ว")
- **Tests:** `npm run type-check` · `npm run lint` (0 warnings, `lint:colors` 117 ไฟล์, `lint:palette` 117 ไฟล์) · `npm run test:unit -- --run` → 17 ไฟล์ / **315 passed** (เพิ่ม 4 เคส) · `npm run build` ผ่าน
- **Date Added:** 2026-10-27

### 🔤 ภาษาไทยไม่มีตัวพิมพ์ใหญ่ — `uppercase` ไม่ทำอะไร แต่ `tracking-*` แยกสระออกจากพยัญชนะ
- **Context/Problem:** P1 เก็บ typography ตาม DoD "0 uppercase บนข้อความไทยใน `src/`" พบ 41 บรรทัดใน 10 ไฟล์ที่ใช้ `uppercase tracking-[0.16em]` / `tracking-wider` กับ label ไทย เช่น "งานค้าง" (Dashboard), "กรุ๊ปเลือด" (StudentProfile), "รวมเดบิต" (FinancialStatements), "ชื่อรายการ" (CollectionList) รวมถึงหัวตาราง `.data-table thead th` และ `<label>` ใน SweetAlert HTML string
- **Root Cause:** คลาสชุดนี้ออกแบบมาสำหรับ label อังกฤษ (ตัวพิมพ์ใหญ่ + ระยะห่างระหว่างตัวอักษร) แล้วถูกคัดลอกมาใช้กับข้อความไทยเพราะ "หน้าตาดูเป็น eyebrow" — ภาษาไทยไม่มี concept ตัวพิมพ์ใหญ่ `uppercase` จึงเป็น no-op แต่ `letter-spacing` **เพิ่มช่องว่างระหว่างพยัญชนะกับสระ/วรรณยุกต์ที่เกาะอยู่** ทำให้คำอ่านช้าลงและหน้าตาไม่เป็นธรรมชาติ อาการจึงไม่ใช่ "พัง" แต่คือ "อ่านไม่สบาย" ซึ่งไม่มีใครเปิด issue
- **Correct Pattern/Solution:**
  - ลบ `uppercase`/`tracking-*` ออกจาก element ที่มีข้อความไทย — label อังกฤษ (`eyebrow`) ยังใช้ได้
  - `.data-table thead th` ใน `src/assets/main.css` ถอด `uppercase tracking-wider` ออกแล้ว (หัวคอลัมน์เป็นไทยเกือบทั้งหมด)
  - เพิ่มด่าน `scripts/check-thai-typography.mjs` → `npm run lint:thai` ใน `lint` chain: ตัดคอมเมนต์ก่อนตรวจ, ตรวจบรรทัดที่มีอักษรไทย (หรือป้ายไทยใน 2 บรรทัดถัดไป), รายงาน `ไฟล์:บรรทัด`
  - พิสูจน์ด่านด้วยไฟล์ปลอม 1 บรรทัด → exit 1 แล้วลบไฟล์ทิ้ง
- **Rule:** (1) 🔴 **ข้อความไทยห้ามมี `uppercase` หรือ `tracking-*`** — ไม่ใช่เพราะมันเปลี่ยนตัวอักษร แต่เพราะ letter-spacing ทำให้สระ/วรรณยุกต์ห่างจากพยัญชนะ (2) ⚠️ เขียน `class` ให้อยู่บรรทัดเดียวกับหรือติดกับข้อความไทย — ด่านตรวจแบบ window 2 บรรทัด ถ้าข้อความอยู่ไกลกว่านั้นจะหลุด (3) ⚠️ อย่าแก้ด้วยการยุบช่องว่างทั้งบรรทัด (`re.sub(r'  +', ' ')`) เพราะจะลบ **indentation** ของ template — ยุบเฉพาะช่องว่างภายในบรรทัด (`(?<=\S) {2,}`) และจัด `class="... "` ให้ปิด quote ติดคำสุดท้าย
- **Tests:** `npm run lint` → `lint:thai` ผ่าน (115 ไฟล์) · `lint:colors` 117 · `lint:palette` 117 · type-check · unit 315/315 · build ผ่าน
- **Date Added:** 2026-10-27

### 🚪 "รายการว่าง" มีสามสาเหตุ — ทางออกต้องตรงกับสาเหตุ ไม่ใช่ข้อความเดียว
- **Context/Problem:** P1 ตาม DoD "0 `border-dashed`" พบกล่องเส้นประ 14 จุดใน 10 ไฟล์ (ActivityForm, ExtraInfoRows ×2, DynamicFieldManager, BatchApplyModal, MainLayout, Dashboard, ExportStudent, RoadmapView ×4, FinanceDashboard, StateBlock ×2) และพบว่า `StateBlock` ใช้กรอบเส้นประทั้ง "ผิดพลาด" และ "ไม่มีข้อมูล" ส่วน `StudentList` ใช้ hint ก้อนเดียวตัดสินจาก `searchQuery` ตัวเดียว และ `TaskList` ขึ้นว่า "ยังไม่มีงานในหมวดหมู่นี้เลย" แม้ห้องจะมีงานเสร็จแล้วเต็มไปหมด
- **Root Cause:** (1) สถานะว่างถูกตัดสินจาก `filtered.length === 0` ซึ่งรวม "ยังไม่มีข้อมูลจริง" กับ "มีข้อมูลแต่ถูกกรองออก" เป็นก้อนเดียว ⇒ ข้อความ/ปุ่มทางออกจึงผิดสำหรับอย่างน้อยหนึ่งกรณี (StudentList บอกให้ "เพิ่มนักเรียนคนแรก" ทั้งที่แค่พิมพ์คำค้นผิด) (2) เส้นประถูกใช้เป็นภาษาภาพของ "ช่องที่ยังกรอกไม่ครบ" (เหมือน placeholder ของฟอร์ม) ⇒ กล่องข้อมูลว่างดูเหมือนฟอร์มที่รอ input ไม่ใช่คำตอบสุดท้ายของระบบ
- **Correct Pattern/Solution:**
  - `StateBlock` เป็นการ์ดขอบทึบทั้งสอง variant: error = `border-danger-200 bg-white`, empty = `border-stone-200 bg-white` — ลบ `border-dashed` ออกจาก `src/` ทั้งหมด (14 จุด)
  - empty state เป็น computed ที่แยกสาเหตุและให้ "ทางออก 1 ปุ่ม":
    ```ts
    // StudentList: ค้นหาไม่เจอ → ล้างคำค้นหา | ซ่อนพ้นสภาพทั้งหมด → เปิดตัวกรอง | ว่างจริง → เพิ่มคนแรก
    if (searchQuery.value.trim()) return { action: 'clearSearch', … }
    if (!showInactive.value && inactiveCount.value > 0) return { action: 'showInactive', … }
    return { action: null, … }
    ```
    `TaskList` ใช้ `tasks.length === 0` (ว่างจริง → สร้างงาน) เทียบกับ `filteredTasks.length === 0` (กรองแล้วไม่เจอ → ปุ่ม "ดูงานทั้งหมด" ตั้ง `filter = 'all'`)
  - ห้ามซ่อนทางออก: ถ้าไม่มีปุ่มใน `StateBlock` slot อย่างน้อยต้องมีลิงก์/ปุ่มเดียวที่พาผู้ใช้ออกจากภาวะว่าง
- **Rule:** (1) 🔴 **`filtered.length === 0` ใช้ตัดสิน "ไม่มีข้อมูล" ไม่ได้** — ต้องแยกด้วยข้อมูลตั้งต้น (`all.length === 0`) ก่อนเสมอ (2) 🔴 **ห้ามใช้ `border-dashed` ใน `src/`** — ขอบทึบคือภาษาของการ์ด; เส้นประสื่อ "ยังกรอกไม่ครบ" ซึ่งผิดความหมายของ empty/error (3) ⚠️ empty state ต้องมีทางออกที่ตรงสาเหตุ (ล้างตัวกรอง/เปิดตัวกรอง/สร้างรายการแรก) ไม่ใช่ข้อความปลอบอย่างเดียว
- **Tests:** `npm run type-check` · `npm run lint` (`lint:thai` 115 ไฟล์, `lint:colors`/`lint:palette` 117 ไฟล์) · `npm run test:unit -- --run` → 17 ไฟล์ / 315 passed · `npm run build-only` ผ่าน · `grep -rn border-dashed src/` = 0 (เหลือเฉพาะคอมเมนต์ห้ามใช้ใน `StateBlock.vue`)
- **Date Added:** 2026-10-27

### 🌳 ประวัติแบบ multi-root: `--is-ancestor` ใช้ตอบ "ลำดับ" ได้หลัง monorepo เท่านั้น — และ PR ของ component ชนเลขกับ PR ของ root
- **Context/Problem:** งาน backfill 56 versions ตั้งแต่ commit แรก `35bcbba` (19 มี.ค. 2026) ต้องเลือก commit ให้ tag ทุก version ก่อนมี tag อะไรเลย และต้องพิสูจน์ว่าตัวเลขที่เขียนใน CHANGELOG มีหลักฐาน ตอนตรวจครั้งแรกมีสองกับดัก: (1) manifest ที่ใช้ `git merge-base --is-ancestor` ตรวจ "cut ก่อนหน้านี้เป็นบรรพบุรุษของ cut ถัดไป" กับ **ทุกคู่** จะฟ้องผิดเกือบทั้งช่วงต้น เพราะประวัติช่วงนั้นมี 4 root (bot, backend, frontend_php, frontend_ts) ซึ่ง imported เข้า monorepo ด้วย `git subtree` เมื่อ 28 ก.ค. 2026 (`backend` ← `3bdc233` จาก `9cc4f78` · `frontend_ts` ← `1f5a670` จาก `5e91fb1` · `frontend_php` ← `0042242` จาก `6517051` · `bot` ← `474330e` จาก `68eb30f`) ⇒ commit ของ bot วันที่ 20 มี.ค. กับ commit ของ backend วันที่ 8 พ.ค. **ไม่เคยเป็นบรรพบุรุษของกันและกัน** (2) `gh pr view 12` คืน "fix Redis pub/sub" ที่ merge 6 ส.ค. แต่ manifest เขียนว่า PR #15–#19 คือช่วงนั้น — เพราะเลข PR ของ repo ย่อย (`bot PR #1`, `backend PR #9`–`#12`) เป็นเลขชุดเดียวกันกับ PR ของ monorepo (ซึ่งก็มี #1–#12 ของตัวเอง)
- **Root Cause:** `--is-ancestor` ตอบคำถาม "A มาก่อน B ใน DAG นี้หรือเปล่า" ไม่ใช่ "A เกิดก่อน B ตามปฏิทิน" — พอมีหลาย root ที่ถูก import เข้ามา ความสัมพันธ์เชิงบรรพบุรุษจึงมีเฉพาะ **ภายใน root เดียวกัน** และเริ่มเชื่อมข้าม root ได้ก็ต่อเมื่อถึงจุด subtree merge (28 ก.ค.) เท่านั้น ฝั่ง PR ก็เป็นปัญหา namespace: ทั้ง 4 repo ย่อยและ monorepo ต่างนับ PR ตั้งแต่ 1 ⇒ `#12` มีสองความหมาย และถ้าเขียนรวมกันจะตรวจ coverage ไม่ได้เลย
- **Correct Pattern/Solution:**
  - แยกด่านตรวจเป็นสองระดับ: **ทุก cut** ต้อง `git cat-file -e <cut>^{commit}` + `merge-base --is-ancestor <cut> HEAD` (ต้อง checkout ได้จาก HEAD จริง) · **ความต่อเนื่องเชิงเส้น** บังคับเฉพาะคู่ที่ major ≥ 1 เท่านั้น (หลัง monorepo แล้ว 38 คู่เรียงกันจริง) — โค้ดจริงอยู่ใน `scripts/version-manifest.mjs:63-77`
  - tag ก่อน 5.0.0 ชี้ **snapshot ของ component ที่ represent ที่สุดของวันนั้น** และ CHANGELOG/Release body ต้องระบุ component tips ของวันนั้นด้วย ไม่ใช่ปล่อยให้คนอ่านเข้าใจว่ามันคือ snapshot ของทั้งระบบ
  - refs ของ component ใช้ prefix ที่แยก namespace ชัดเจน (`bot PR #1`, `backend PR #9-#11`) และ regex ที่ตรวจ coverage นับเฉพาะ `/^PR #(\d+)/` (`version-manifest.mjs:82`) ⇒ component PR ไม่ถูกนับซ้ำกับ PR ของ root
  - เมื่อเลข PR ขัดกัน ให้ **ยืนยันกับ GitHub** ทีละอัน (`gh pr view 12 --json title,mergedAt,body`) อย่าเชื่อไฟล์ที่ dump ไว้ก่อนหน้า
- **Rule:** (1) 🔴 **อย่าใช้ ancestry ตอบคำถามเรื่องเวลา/ลำดับใน repo ที่มีหลาย root** — ใช้ cut commit + วันที่ + component tip แทน และจำกัดด่าน linearity ไว้หลังจุดที่ประวัติรวมเป็นเส้นเดียว (2) 🔴 **เลข PR ไม่ unique ข้าม repo** — ถ้าโปรเจกต์เคยเป็นหลาย repo ให้ใส่ prefix ของ component ทุกครั้งที่อ้าง PR ย่อย (3) ⚠️ tag ย้อนหลังที่ชี้ commit ของ component เดียว ต้องบอกในข้อความ tag/Release ว่าเป็น snapshot บางส่วน ไม่ใช่ของทั้งระบบ
- **Tests:** `node scripts/version-manifest.mjs` → `manifest 56 แถว, วันที่เรียงขึ้น, cut มีจริงและ reachable` · `ความต่อเนื่องหลัง 5.0.0: 38 คู่` · `PR coverage: 95 merged PR ถูกนับครบพอดีครั้งเดียว` · `CHANGELOG มี section ครบ 56 versions` · `gh pr view 12/15/16/19` ยืนยันว่า #12 = Redis fix (6 ส.ค.) และ #15–#19 = web→Discord page + 404 auth saga
- **Date Added:** 2026-10-31

### 🐳 `ARG GIT_SHA` ต้องอยู่ *หลัง* `COPY . .` — provenance ที่ทำ cache พังทุก commit คือ provenance ที่ไม่มีใครอยาก deploy
- **Context/Problem:** ต้องการให้ `GET /api/version` ตอบได้ว่ารัน commit ไหนอยู่จริง ไม่ใช่แค่เลข version ที่เขียนในไฟล์ ซึ่งต้องส่ง commit hash เข้าไปตอน `docker build` (`pull_all.sh` ตั้ง `IMAGE_TAG=$(git rev-parse --short HEAD)` แล้วส่ง `--build-arg GIT_SHA=${IMAGE_TAG}`) ถ้าวาง `ARG GIT_SHA` ไว้ต้นไฟล์ Dockerfile ก่อน `COPY --chown=appuser:appuser . .` ทุก commit ที่เปลี่ยนค่า build arg จะทำให้ layer ของ `COPY` + `pip install` เป็น cache miss ⇒ build backend ช้าใหม่ทุกครั้ง แม้เปลี่ยนแค่คอมเมนต์
- **Root Cause:** ค่าของ `ARG`/`ENV` ที่ประกาศก่อนคำสั่งหนึ่ง ๆ เป็นส่วนหนึ่งของ cache key ของคำสั่งนั้น ๆ — commit hash เปลี่ยนทุก commit ⇒ layer ที่อยู่ใต้ `ARG` ถูก invalidate ทั้งหมด และเพราะ backend image เป็นตัวที่ `pip install` หนักที่สุด อาการจึงเป็น "deploy ช้าลงทั้งระบบเพราะเพิ่มฟีเจอร์ดู version"
- **Correct Pattern/Solution:**
  ```dockerfile
  COPY --chown=appuser:appuser . .

  # 🔖 provenance — วางหลัง COPY เพื่อไม่ให้ cache พังทุกครั้งที่ commit เปลี่ยน
  ARG GIT_SHA=unknown
  ENV GIT_SHA=$GIT_SHA
  ```
  - `backend/core/config.py` อ่าน `os.getenv("GIT_SHA", "unknown")` ⇒ รันนอก container ได้ค่า `unknown` โดยไม่ crash และ UI แสดง `dev`
  - `backend/routers/version_router.py` ตอบ `{version, git_sha, service}` พร้อม `Cache-Control: no-store` — ถ้า proxy แคช response ไว้ จะได้ sha เก่าข้าม deploy ซึ่งแย่กว่าไม่มี endpoint
  - เทสต์ต้อง assert ทั้งค่าและ header (`test_version.py`) ไม่ใช่แค่ status 200
- **Rule:** (1) 🔴 **build arg ที่เปลี่ยนทุก commit ต้องอยู่หลัง layer ที่แพงที่สุดเสมอ** — วางไว้ต้นไฟล์ = ปิด cache โดยไม่รู้ตัว (2) 🔴 **endpoint บอกเวอร์ชันต้อง `no-store`** ไม่งั้น Cloudflare/Traefik ที่แคชอยู่จะตอบข้อมูลเก่าข้าม deploy (3) ⚠️ ค่า default ของ provenance ต้องเป็นค่าที่ทำให้ระบบยังรันได้ (`unknown`) ไม่ใช่ `""` หรือไม่มี default ซึ่งจะพังตอนรัน local/test
- **Tests:** `docker build --build-arg GIT_SHA=$(git rev-parse --short HEAD) -t … ./backend` แล้ว `curl /api/version` → `{"version":"9.13.0","git_sha":"<short sha>","service":"backend"}` · build รอบสองโดยไม่เปลี่ยนโค้ด → ทุก layer cache hit (ดู `CACHED` ที่ `COPY`) · `pytest backend/tests/test_version.py` ผ่าน
- **Date Added:** 2026-10-31

### 🚩 `gh release create` โยน tag ให้ที่ HEAD ถ้าไม่ใส่ `--verify-tag` — และมันจะขโมย "Latest" ให้กับ release ย้อนหลัง
- **Context/Problem:** ต้องสร้าง GitHub Release ย้อนหลัง 55 อันจาก tag ที่ชี้ commit เก่า ๆ ถ้าใช้ `gh release create v0.1.0 --notes-file …` ตรง ๆ บน tag ที่มีอยู่แล้ว gh จะสร้าง tag **ใหม่ที่ HEAD ของ default branch** ถ้า tag นั้นยังไม่มี — ซึ่งในงาน backfill ที่สร้าง tag ไปก่อนแล้วจะไม่พัง แต่ในกรณีที่สคริปต์รันซ้ำ/ข้ามขั้น มันจะผลิต release ที่ผูกกับ commit ผิดแบบเงียบ ๆ อีกปัญหาคือ GitHub ตัดสิน "Latest" จาก **วันที่สร้าง release** ไม่ใช่วันที่ tag ⇒ การ backfill ย้อนหลังทำให้ release เก่ากลายเป็น Latest และกลบ v9.13.0 ตัวจริง
- **Root Cause:** `gh release create` มีพฤติกรรม "create tag if missing" เป็นค่าเริ่มต้น เพื่อความสะดวกของเคสปกติ (tag ใหม่ที่ HEAD) — ซึ่งเป็นสิ่งที่ตรงข้ามกับความต้องการของ backfill ที่ tag ต้องชี้ commit ในอดีตทุกกรณี ส่วน "Latest" เป็นสถานะที่ GitHub คำนวณจาก release ล่าสุดที่สร้าง ไม่ได้ผูกกับ SemVer และไม่มีทางแก้ย้อนหลังได้ในคำสั่งเดียว (ต้อง `gh release edit --latest=false`)
- **Correct Pattern/Solution:**
  ```bash
  gh release create "$tag" \
    --verify-tag \
    --title "v$version — $theme" \
    --notes-file "$notes" \
    --latest=false \
    ${is_zero_major:+--prerelease}
  ```
  - `--verify-tag` = ถ้าไม่มี tag ให้ **ล้มเหลว** ไม่ใช่สร้าง tag เอง ⇒ ป้องกัน release ผูก commit ผิด
  - `--latest=false` ทุกอัน แล้วค่อยสร้าง/แก้ release ล่าสุดจริงด้วย `--latest` เฉพาะ v9.13.0
  - v0.x ใส่ `--prerelease` — ตรงกับความหมาย SemVer และ GitHub จะไม่เอาไปเป็น Latest
  - **backdate ไม่ได้**: `createdAt` เป็นค่าฝั่งเซิร์ฟเวอร์ ⇒ ต้องเขียนวันที่เดิมไว้ในหัวข้อ และใส่บรรทัด `_Backfilled on 2026-10-31 from commit <sha>_` ใน body เพื่อไม่ให้เข้าใจผิดว่า release เกิดวันนั้นจริง
  - สคริปต์ต้อง **idempotent**: เช็ค `git rev-parse -q --verify "refs/tags/$tag"` และ `gh release view "$tag"` ก่อนสร้าง ⇒ รันซ้ำไม่พังและไม่สร้างซ้ำ
- **Rule:** (1) 🔴 **backfill release ต้องมี `--verify-tag` เสมอ** — ปล่อยให้ gh สร้าง tag เองคือการเสี่ยงผูก release กับ commit ผิดโดยไม่มี error (2) 🔴 **release ย้อนหลังต้อง `--latest=false`** และเฉพาะตัวล่าสุดจริงเท่านั้นที่ได้ `--latest` (3) ⚠️ อย่าแก้ `createdAt` ด้วย API เพื่อให้ดูย้อนหลัง — มันไม่ใช่ความจริง และทำให้ timeline ของ repo อ่านผิด
- **Tests:** `bash -n scripts/backfill-releases.sh` · รัน `tags` ซ้ำสองครั้ง → จำนวน tag เท่าเดิม (idempotent) · `gh release view v0.1.0 --json tagName,isPrerelease` → tag ชี้ `1fc2e0d`, `isPrerelease: true` · `gh release list --limit 200 --json tagName,isLatest --jq '[.[]|select(.isLatest)]|length'` → `1` และเป็น `v9.13.0` (⚠️ `gh release view --json isLatest` ใช้ไม่ได้ — ไม่มี field นี้ ต้องใช้ `gh release list` หรือ `gh api .../releases/latest`)
- **Date Added:** 2026-10-31

### 🔢 เลขเวอร์ชันถูกเขียนไว้ 5 ที่ — ถ้าไม่มีด่าน มันจะเพี้ยนภายในสองงาน
- **Context/Problem:** หลังเพิ่มระบบ versioning เลข `9.13.0` ต้องตรงกันใน `VERSION`, `backend/core/config.py :: PROJECT_VERSION`, `frontend/package.json :: version`, `frontend/package-lock.json :: version` และ `frontend/package-lock.json :: packages[""].version` รวมถึงต้องมี `## [9.13.0]` ใน `CHANGELOG.md` — แก้มือทั่วไปจะลืม `packages[""]` (ซึ่ง `npm install` เขียนเองแต่การแก้มือไม่แตะ) และลืม config.py ที่ทำให้ `/api/version` ตอบเลขเก่า
- **Root Cause:** เลขเวอร์ชันเป็นข้อมูลเดียวกันที่ถูกคัดลอกไว้หลาย ecosystem (Python settings, npm manifest, npm lockfile, เอกสาร) โดยไม่มีใครเป็นเจ้าของ ⇒ "แก้ที่เดียว" เป็นเรื่องของวินัย ไม่ใช่ของโครงสร้าง และไม่มีอะไรฟ้องเมื่อไม่ตรง เพราะทุกฝ่ายยังรันได้ปกติ (แค่รายงานเลขผิด)
- **Correct Pattern/Solution:**
  - `VERSION` ที่ root เป็นแหล่งเดียว — `release.sh` เป็นตัว sync ไปยัง 4 จุดที่เหลือ (Python อ่าน/เขียน JSON ตรง ๆ ไม่ใช้ `npm version` เพื่อไม่ให้เกิด commit/tag ของ npm เอง)
  - `.github/workflows/ci-version.yml` เป็นด่าน: เทียบ `VERSION` กับทั้ง 4 จุด + ตรวจว่ามี `## [<version>]` ใน CHANGELOG + รัน `scripts/version-manifest.mjs` + `bash -n release.sh rollback.sh` — ใช้ `paths` filter ให้รันเฉพาะเมื่อแตะไฟล์ที่เกี่ยวข้อง
  - `release.sh` ตรวจก่อน commit: SemVer ถูกต้อง · อยู่บน `main` · tree สะอาด · `HEAD == origin/main` · มี section ใน CHANGELOG · tag ยังไม่มี ⇒ **ถ้า Release notes ว่างจะไม่มีการ tag เกิดขึ้นเลย**
  - `--dry-run` ต้องทำงานโดยไม่เขียนไฟล์/ไม่ push เพื่อให้ตรวจก่อนได้
- **Rule:** (1) 🔴 **ข้อมูลเดียวกันที่ต้องอยู่หลายไฟล์ ต้องมีแหล่งเดียว + ตัว sync + ด่าน CI** (2) 🔴 **ออก release ต้องตรวจ CHANGELOG ก่อน tag** — tag ที่มี release notes ว่างแก้ไม่ได้โดยไม่ลบ tag ซึ่งแย่กว่าการรอ 1 นาที (3) ⚠️ `package-lock.json` มี `version` สองที่ (`version` และ `packages[""].version`) — แก้ที่เดียวจะไม่ตรงกัน
- **Tests:** `echo 1.29.1 > VERSION && ./release.sh --dry-run` → sync ครบ 4 ไฟล์, ไม่ commit/tag · แก้ `VERSION` เป็น `1.30.0` โดยไม่เพิ่ม CHANGELOG section → ล้มทันทีพร้อมบอกชื่อ section ที่ขาด · CI `ci-version.yml` เขียวบน PR ที่เพิ่มงานนี้
- **Date Added:** 2026-10-31

### 🧪 `monkeypatch.setattr(app.state, …)` พังตอน teardown บน pytest 9 — และ CI ที่ `pip install pytest` ไม่ pin จะเปลี่ยนใต้เท้าคุณเอง
- **Context/Problem:** `test_health_check.py` สลับ `app.state.db_pool` เป็น pool ปลอมเพื่อจำลอง DB ล่มด้วย `monkeypatch.setattr(app.state, "db_pool", …)` เทสต์ทั้ง 3 ตัว **PASSED** แต่สรุปออกมาเป็น `2 failed, 1140 passed, 3 errors` เพราะ ERROR ตอน teardown: lifespan shutdown ใน fixture `client` เรียก `await app.state.db_pool.close()` แล้วได้ `KeyError: 'db_pool'`
- **Root Cause:** pytest 9 เปลี่ยน `MonkeyPatch.setattr` ให้จดค่าเดิมด้วย `inspect.getattr_static` แทน `getattr` เพื่อไม่ให้แตะ descriptor แต่ Starlette `State` เก็บ attribute ใน dict `_state` และเปิดให้เข้าถึงผ่าน `__getattr__` เท่านั้น ⇒ `getattr_static` **มองไม่เห็น** `db_pool` ⇒ monkeypatch ถือว่า "เดิมไม่มี attribute นี้" แล้วตอน undo สั่ง `delattr(obj, "db_pool")` ลบของจริงทิ้ง ปัญหาไม่ได้มาจากโค้ดที่ทดสอบเลย — เกิดจากพฤติกรรมของ pytest รุ่นใหม่ + image ที่ติดตั้ง `pytest` แบบไม่ pin (entrypoint เดิม: `pip install pytest pytest-asyncio httpx`) ⇒ CI ที่เคยเขียวเมื่อสัปดาห์ก่อนพังเองโดยไม่มีใครแก้โค้ด
- **Correct Pattern/Solution:**
  ```python
  @pytest.fixture
  def swap_db_pool():
      original = app.state.db_pool
      def _swap(pool):
          app.state.db_pool = pool
      yield _swap
      app.state.db_pool = original   # คืนด้วย setattr ตรง ๆ ไม่พึ่ง monkeypatch undo
  ```
  - ห้าม `monkeypatch.setattr` กับ object ที่ attribute ถูกซ่อนหลัง `__getattr__` (Starlette `State`, `SimpleNamespace` แบบ custom, ORM proxy) — ถ้าจะสลับ ให้จดค่าเดิมและคืนเองด้วย `setattr` เสมอ
  - pin เวอร์ชันของเครื่องมือเทสต์ใน `docker-compose.test.yml` entrypoint: `pytest==9.2.0`, `pytest-asyncio==1.4.1`, `httpx==0.28.1` (ยืนยันด้วย `pip index versions` และรันซ้ำแล้วเขียว)
- **Rule:** (1) 🔴 **toolchain ของเทสต์ต้อง pin** — `pip install pytest` เปล่า ๆ ทำให้ผลของ "เทสต์เดิม" เปลี่ยนได้เอง (2) 🔴 **ห้าม monkeypatch attribute ของ Starlette `State`** — ใช้ fixture ที่จด/คืนค่าเอง (3) ⚠️ อ่านบรรทัดสรุปให้ครบ: `PASSED [ 82%] ERROR [ 82%]` แปลว่า logic ถูกแต่ teardown พัง — อย่าดูแค่จำนวน passed
- **Tests:** `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "… pytest -q /app/tests/test_health_check.py"` → `5 passed` และ **ไม่มี ERROR** · รันทั้งชุดซ้ำแบบไม่มี `errors` ใน summary · `grep -rn "monkeypatch.setattr(app.state" backend/tests` → ว่าง
- **Date Added:** 2026-10-31

### 🚀 สคริปต์ deploy ที่ `git reset --hard` ตัวเอง จะรัน “สำเนาเก่า” ต่อจนจบ — และ rebuild image ด้วย tag เดิมไม่ทำให้ Swarm recreate task
- **Context/Problem:** deploy staging ด้วย `pull_all.sh` จาก checkout ที่ยังอยู่ commit เก่า (`d6ef166`) ทั้งที่บน `main` มี `--build-arg GIT_SHA=${IMAGE_TAG}` อยู่แล้ว ผลคือ `/api/version` ตอบ `{"version":"9.13.0","git_sha":"unknown"}` — ตัวเลขเวอร์ชันถูก แต่ **provenance หลอก** ต่อให้ build image ใหม่ด้วย tag เดียวกันแล้ว `docker stack deploy` ซ้ำ ก็ยังได้ `unknown` เพราะ task ไม่ถูกสร้างใหม่
- **Root Cause:** สองชั้นซ้อนกัน (1) `pull_all.sh` เรียก `git reset --hard origin/$BRANCH` **บน repo ที่ตัวเองกำลังรันอยู่** — bash อ่านสคริปต์แบบ incremental จาก file descriptor เดิม ⇒ ไฟล์ถูกแทนที่ (inode ใหม่) แต่ process ยังอ่านสำเนาเก่าจนจบ ⇒ build ที่รันคือคำสั่งเวอร์ชันเก่า (ไม่มี build-arg) (2) Docker Swarm ตัดสินใจ update service จาก **spec** (ชื่อ image:tag) ไม่ใช่ digest ของ image ในเครื่อง ⇒ เขียนทับ tag เดิมด้วย image ใหม่ไม่ทำให้ task ใหม่เกิด — `docker inspect <container>` ยังเป็น env เก่า
- **Correct Pattern/Solution:**
  ```bash
  # ① reset checkout “ก่อน” เรียกสคริปต์ — แล้วสคริปต์จะรันตัวที่ต้องการจริง
  cd ~/ops/deploy/classroom-staging
  git fetch origin && git reset --hard origin/main
  ./pull_all.sh

  # ② ถ้าจำเป็นต้อง rebuild ด้วย tag เดิม ให้บังคับ recreate
  docker service update --force --image classroom-${ENV_NAME}-backend:${IMAGE_TAG} ${ENV_NAME}_app_backend
  ```
  - ตรวจด้วย **หลักฐานจากของที่รันอยู่** ไม่ใช่จาก log ที่อ่านว่า “success”: `curl -s .../api/version` และ `docker inspect <container> --format '{{json .Config.Env}}' | grep GIT_SHA`
  - สคริปต์ deploy ที่ดีไม่ควรแก้ไฟล์ของตัวเองระหว่างรัน — ถ้าจำเป็น ให้ pre-step อยู่ข้างนอก (แบบข้อ ①) และคง idempotent ไว้
- **Rule:** (1) 🔴 **ห้าม `git reset/checkout` repo ที่สคริปต์กำลังรันอยู่** — รันสคริปต์ที่อัปเดตแล้วจาก checkout ใหม่แทน (2) 🔴 **image tag เดิม ≠ deploy ใหม่** — Swarm เทียบ spec ไม่เทียบ digest (3) ⚠️ `git_sha` เป็นค่าเดียวที่พิสูจน์ได้ว่า “ภาพที่รันอยู่คือ commit ที่คิดหรือเปล่า” — ถ้าเป็น `unknown` ให้ถือว่า deploy ยังไม่สำเร็จ
- **Tests:** `curl -s https://<api>/api/version` → `git_sha` = `git rev-parse --short HEAD` ของ checkout · `docker ps -q -f name=<stack>_app_backend | xargs docker inspect --format '{{json .Config.Env}}' | grep -c 'GIT_SHA=<sha>'` = จำนวน replica
- **Date Added:** 2026-10-31

### 🗓️ วันที่ date-only กับ timestamp ต้องใช้ตัวจัดรูปคนละตัว — และอักษรย่อไทยต้องข้ามสระนำ
- **Context/Problem:** `toLocaleDateString('th-TH', …)` ถูกเขียนซ้ำใน 10 กว่าวิว บางที่ลืม `timeZone: 'Asia/Bangkok'` และบางที่เอา `formatThaiDate()` (ซึ่งตัด 10 ตัวแรกของ ISO) ไปใช้กับ `created_at`/`issued_at` ที่เป็น timestamp ⇒ ใบเสร็จที่ออก 18:30 UTC แสดงเป็นวันก่อนหน้า · avatar ของชื่อไทยขึ้นเป็นสระนำ ("เก่ง" → "เ", "โอม" → "โ", "ใหม่" → "ไ") เพราะใช้ `charAt(0)`
- **Root Cause:** วันที่ในระบบมีสองชนิดที่หน้าตาคล้ายกันแต่ความหมายต่างกัน — `YYYY-MM-DD` (date-only, ไม่มีโซน) กับ ISO timestamp ที่มี `Z`/offset (จุดเวลาสัมบูรณ์) การใช้ `new Date()` กับชนิดแรกทำให้ UTC ดันวันข้าม และการใช้ตัวตัดสตริงกับชนิดที่สองก็ตัดวันที่ UTC ออกมา · อีกด้านหนึ่ง `charAt(0)` มองภาษาไทยเป็นลำดับรหัสตัวอักษร ไม่ใช่หน่วยเสียง — สระนำจึงถูกเลือกก่อนพยัญชนะต้นเสมอ
- **Correct Pattern/Solution:**
  - `src/utils/datetime.ts` เป็นแหล่งเดียว: `formatThaiDate(iso, 'short'|'long')` สำหรับ date-only (อ่าน `slice(0,10)` ไม่ผ่าน Date) · `formatThaiDateTime()` / `formatThaiTime()` / `formatThaiDateTimeParts()` สำหรับ timestamp (ผ่าน `new Date(iso)` + `timeZone: BANGKOK_TZ`) · `todayIso()` / `bangkokHour()` / `daysFromThaiToday()` / `relativeThaiDay()` สำหรับ "วันนี้" ตามเวลาไทย
  - `src/utils/avatar.ts` → `avatarInitial(name, fallback)` ข้ามสระนำ `เ แ โ ใ ไ` และ combining marks, ชื่อละตินทำเป็นตัวพิมพ์ใหญ่; ใช้ร่วมกันใน StudentList / StudentProfile / useAppShell / GlobalLayout
  - view ห้ามเรียก `toLocaleDateString` / `toLocaleTimeString` ตรง ๆ อีก — ถ้าต้องการรูปแบบใหม่ ให้เพิ่มฟังก์ชันใน `datetime.ts` แล้วมีเทสต์ล็อกโซนเวลา
- **Rule:** (1) 🔴 **date-only → `formatThaiDate`; timestamp → `formatThaiDateTime`** ห้ามใช้ข้ามกัน (2) 🔴 **ห้าม `charAt(0)` กับชื่อไทย** — ใช้ `avatarInitial` (3) ⚠️ "วันนี้" ของระบบคือ `todayIso()` ไม่ใช่ `new Date().toDateString()` ของอุปกรณ์
- **Tests:** `src/utils/__tests__/datetime.spec.ts` (UTC ข้ามวัน/ข้ามเดือน, fake timer ของ `bangkokHour`/`daysFromThaiToday`) · `avatar.spec.ts` (เก่ง→ก, โอม→อ, ใหม่→ห, แอน→อ, Aomsin→A, ค่าว่าง→fallback) · `grep -rn "toLocaleDateString" frontend/src/views` → ไม่เหลือ
- **Date Added:** 2026-11-01

### 🧩 prop ชื่อ `ariaLabel` ไม่ผูกกับ attribute `aria-label` ในเทมเพลต — vue-tsc มองเป็น attribute ธรรมดา
- **Context/Problem:** สร้าง `AppTabs` ที่ประกาศ prop `ariaLabel: string` แล้วเรียกใช้เป็น `aria-label="กรองสถานะงาน"` — runtime ใช้งานได้ แต่ `vue-tsc` ฟ้อง `TS2345: Property 'ariaLabel' is missing` เพราะตัวแปลงเทมเพลตของ Vue ไม่ map kebab-case attribute ที่ขึ้นต้นด้วย `aria-` ไปเป็น prop แบบ camelCase ให้ (attribute `aria-*` ถูกถือเป็น DOM attribute ตามสเปก)
- **Root Cause:** ชื่อ prop ชนกับ namespace ของ attribute ที่ HTML กำหนดความหมายไว้แล้ว — `aria-label` มีความหมายของมันเอง (มีผลกับ accessibility) การใช้ชื่อเดียวกันเป็น prop ทำให้เกิดความกำกวมระหว่าง "prop ของคอมโพเนนต์" กับ "attribute ที่ต้องส่งต่อ"
- **Correct Pattern/Solution:**
  ```vue
  <!-- ❌ prop: ariaLabel → เทมเพลต :aria-label ไม่ถูก map -->
  <!-- ✅ ตั้งชื่อ prop ให้ไม่ชน แล้วผูกเองข้างใน -->
  <script setup lang="ts">
  defineProps<{ groupLabel: string }>()
  </script>
  <template>
    <div role="group" :aria-label="groupLabel">…</div>
  </template>
  ```
  - ถ้าต้องการให้ผู้เรียกส่ง `aria-label` ได้จริง ให้ประกาศ `aria-label` เป็น **attribute** (fallthrough attrs) ไม่ใช่ prop — หรือใช้ `useAttrs()` แล้วผูก `v-bind="$attrs"` ที่ element ที่ถูกต้อง
- **Rule:** (1) 🔴 **ห้ามตั้งชื่อ prop เป็น `ariaLabel`/`a11yLabel` แล้วหวังว่า `aria-label` จะผูกให้** (2) ⚠️ prop ที่เกี่ยวกับ accessibility ให้ตั้งชื่อเชิงบทบาท (`label`, `groupLabel`, `closeLabel`) แล้วผูก `aria-*` ภายในคอมโพเนนต์ (3) ทุกครั้งที่สร้างคอมโพเนนต์ใหม่ ให้รัน `npm run type-check` — ของแบบนี้ผ่าน runtime แต่ตกตอน build
- **Tests:** `src/components/ui/__tests__/uiPrimitives.spec.ts` — ตรวจ `role="group"` มี `aria-label` จาก prop `groupLabel` และ `IconButton` มี `aria-label` จาก `label`
- **Date Added:** 2026-11-01

### 🔄 หน้ารายละเอียด/แก้ไข: โหลดไม่สำเร็จต้องเป็นการ์ดในหน้า — ไม่ใช่ `router.push` ออกพร้อม Swal
- **Context/Problem:** `EditTask` และ `EditStudent` เดิมจัดการ error ตอนโหลดด้วย `Swal.fire(...)` แล้ว `router.push('/tasks'|'/students')` ทันที ⇒ ผู้ใช้ที่เน็ตสะดุดกะพริบเดียวถูกพาออกไปโดยไม่ทันอ่านข้อความ ไม่มีทางลองใหม่ และไม่รู้ว่า "ไม่มีข้อมูล" หรือ "โหลดพลาด"
- **Root Cause:** ใช้รูปแบบของ "ผลของการกระทำ" (Swal + นำทาง) กับ "สภาพของการโหลดหน้า" ซึ่งควรเป็นสถานะที่แสดงค้างในหน้า — ต่างกันที่ผู้ใช้ยังมีตัวเลือก (ลองใหม่/ออกเอง) ในกรณีหลัง
- **Correct Pattern/Solution:**
  ```vue
  <SkeletonRows v-if="isLoading" … />
  <StateBlock v-else-if="hasError" variant="error" hint="…" @retry="fetchItem">
    <RouterLink to="/items" class="btn-ghost-ui">กลับรายการ</RouterLink>
  </StateBlock>
  <form v-else …>
  ```
  - ตั้ง `hasError.value = false` **ตอนเริ่ม** ทุกรอบที่โหลด และ `isLoading.value = true` ด้วย (retry ต้องเห็น skeleton อีกครั้ง)
  - `catch` ไม่ต้องเด้งออก · เก็บข้อความดิบไว้ใน console ถ้าต้อง debug แต่ผู้ใช้เห็นข้อความไทยที่บอกทางแก้
  - ปุ่มย้อนในกล่อง error เป็น **ทางออกของสถานะนั้น** ไม่ใช่ปุ่มย้อนซ้ำกับ `headerBack` (ข้อยกเว้นเดียวที่ P1.4 อนุญาต)
- **Rule:** (1) 🔴 **ห้าม `router.push` ออกจากหน้าเพราะโหลดข้อมูลพลาด** — ให้ผู้ใช้เห็นและกดลองใหม่ (2) ⚠️ Swal สงวนไว้กับผลลัพธ์ที่ต้องตัดสินใจ (ยืนยันลบ, เลือกกรอกเอง/ลองใหม่) (3) ทุกหน้ารายละเอียดต้องมีครบ 3 สถานะ: skeleton → error(StateBlock) → เนื้อหา/ว่าง
- **Tests:** ตรวจด้วย `npm run type-check` + เปิดหน้าแก้ไขงานด้วย id ที่ไม่มีอยู่ (backend ตอบ 404) → ต้องเห็นการ์ด error พร้อมปุ่ม "ลองอีกครั้ง" และ "กลับรายการงาน" โดย URL ยังอยู่ที่เดิม
- **Date Added:** 2026-11-01

### 🎨 `text-stone-400` ผ่านตาแต่ตกคอนทราสต์ — และ `stone-500` บนพื้น `stone-100` ก็ยังตก
- **Context/Problem:** P1.8 ตรวจ WCAG AA ก่อนแก้พบว่า `text-stone-400` ถูกใช้ **265 จุด** ทั้งเป็นคำอธิบาย, placeholder, ไอคอนประกอบ และชื่องานที่ทำเสร็จ (ขีดฆ่า) — ดู "จาง ๆ อ่านออก" แต่คอนทราสต์จริงคือ **2.52:1 บนพื้นขาว** และ **2.41:1 บน paper** ต่ำกว่าขั้นต่ำ 4.5:1 เกือบครึ่ง
- **Root Cause:** `stone-400 = #A8A29E` ถูกใช้เป็น "ตัวอักษรเบา" ตามสไตล์ดีไซน์ยุคแรก โดยไม่เคยวัดกับพื้นจริง · และการแก้แบบเหมารวมเป็น `stone-500` (#78716C) ทำให้เกิดกับดักที่สอง: **`stone-500` บน `stone-100` (#F5F5F4) = 4.40:1** ยังตกอยู่ดี แม้บนขาว/paper จะผ่าน (4.80 / 4.59)
- **Correct Pattern/Solution:**
  | คู่สี | อัตราส่วน | ใช้ได้ไหม |
  |---|---|---|
  | `stone-400` / ขาว | 2.52 | ❌ ยกเว้นเฉพาะ `disabled:` |
  | `stone-500` / ขาว | 4.80 | ✅ ข้อความเบา, placeholder, ไอคอนประกอบ |
  | `stone-500` / paper, `stone-50` | 4.59 | ✅ (เฉียดเกณฑ์ — อย่าจางกว่านี้) |
  | `stone-500` / `stone-100` | 4.40 | ❌ ใช้ `stone-600` (6.99) แทน |
  - `.field` ใส่ `placeholder:text-stone-500` + `min-h-11` ที่เดียว (แก้ทุกฟอร์มพร้อมกัน — select/input สูง 42px มาก่อน)
  - ชิปพื้น `bg-stone-100` ทุกตัวใช้ `text-stone-600`
  - ตัวเลขวัดทั้งหมดอยู่ในคอมเมนต์ของ `src/assets/main.css` และ `DESIGN.md §2`
- **Rule:** (1) 🔴 **ห้ามใช้ `text-stone-400` กับข้อความ/ไอคอนที่ผู้ใช้ต้องอ่าน** — ยกเว้น `disabled:` เท่านั้น (2) ⚠️ ก่อนใส่สีอ่อน ให้ดูพื้นหลังจริง: `stone-500` บน `stone-100` ยังตก (3) ริงโฟกัสกลางใช้ `:where(...):focus-visible` + `!important` — **ข้อยกเว้นเดียว** ของโปรเจกต์ เพราะ specificity ของ `:where()` เป็นศูนย์ ต้องชนะ `focus-visible:outline-none` ของ utility
- **Tests:** `node scripts/check-tap-targets.mjs` (viewport 360×800) — 23 route ผ่าน 0 จุดต่ำกว่า 44px หลังแก้ `.field`/`AppHeader`/ปุ่มเลือกคอลัมน์ · type-check/lint/unit 357/build ผ่าน
- **Date Added:** 2026-11-01

### 📝 ฟอร์มยาว: ร่าง `sessionStorage` + ตัวกันออกจากหน้า + หน้ายืนยันที่ค้างอยู่ — สามอย่างที่ต้องมาคู่กัน
- **Context/Problem:** P1.9 เจอว่าฟอร์ม "เพิ่มนักเรียน" (17 ช่อง) และ "เพิ่มงาน" ใช้ง่ายบนเดสก์ท็อป แต่บนมือถือพังแบบเงียบ: ผู้ใช้กรอกครึ่งทางแล้วกด back มือถือ/สลับแอป → ข้อมูลหายทันที · และเมื่อบันทึกสำเร็จ ระบบเด้ง `Swal` ปิดเอง 1.5 วิ แล้ว `router.push('/tasks')` ⇒ ผู้ใช้ที่พิมพ์ช้าอ่านข้อความไม่ทัน และไม่รู้ว่า "เลขที่/กำหนดส่ง" ที่เพิ่งสร้างคืออะไร
- **Root Cause:** (1) ไม่มีที่เก็บร่าง — state อยู่ใน memory ของ component เท่านั้น (2) ไม่มี guard — `vue-router` ปล่อยให้ออกจากหน้าได้ทุกเมื่อ และ `beforeunload` ไม่ถูกดัก (3) ผลลัพธ์สำคัญถูกแสดงด้วยป๊อปอัปที่หายเอง แทนที่จะเป็นสถานะของหน้า
- **Correct Pattern/Solution:**
  ```ts
  // src/composables/useFormDraft.ts — ใช้ร่วมทุกฟอร์ม
  const draft = useFormDraft(state, () => `cls:draft:add-task:${roomId}:task`, () => canManage.value)
  onMounted(() => { if (draft.restore()) step.value = 0 })   // กู้ "หลัง" โหลดข้อมูลอ้างอิงเสร็จ
  useUnsavedGuard(isDirty)                                   // beforeunload
  onBeforeRouteLeave(() => confirmLeave(isDirty))            // Swal ยืนยัน (SweetAlert2 เท่านั้น)
  // บันทึกสำเร็จ
  draft.clear()
  ```
  - **`sessionStorage` ไม่ใช่ `localStorage`** — ร่างเป็นข้อมูลที่ยังไม่ยืนยัน ถ้าอยู่ข้ามวันผู้ใช้จะเจอข้อมูลเก่าโดยไม่รู้ที่มา และบนเครื่องที่ใช้ร่วมกันจะรั่วข้อมูล
  - **key ต้องคำนวณสดทุกครั้ง** (`() => \`...${roomId.value}...\``) — คำนวณครั้งเดียวตอน setup แล้วเปลี่ยนห้อง/แท็บ ร่างจะปนกัน (มีเทสต์ล็อกไว้)
  - **`enabled()` ต้องผูกโหมด** — หน้าแก้ไข (`mode === 'edit'`) ห้ามเขียนทับร่างของโหมดสร้าง
  - **`isDirty()` ต้องเป็น false หลังบันทึกสำเร็จ** ไม่งั้นผู้ใช้เจอคำถาม "ออกโดยไม่บันทึก" ทั้งที่ส่งไปแล้ว
  - **ปุ่ม disabled + touched** = ต้องมาคู่กัน: ปุ่ม disabled ทำให้ผู้ใช้กด submit ไม่ได้ ⇒ ข้อความ error จะไม่ขึ้นเลยถ้ารอ `showErrors` จาก submit · ให้แสดงข้อความเมื่อ `showErrors || touched.field` (ตั้ง `touched` ที่ `@blur` หรือตอนสลับแท็บ/ติ๊กผู้เข้าร่วม)
  - **หน้ายืนยันสำเร็จ (`FormSuccess`)** ค้างบนจอพร้อม 2 ทาง: "ดูรายการ" หลัก + "เพิ่มอีก" รอง · ใช้ `role="status" aria-live="polite"` เพราะหน้าไม่เปลี่ยน ไม่มีอะไรบอกโปรแกรมอ่านจอว่าสำเร็จแล้ว
  - **ไม่ทำ wizard กับทุกฟอร์ม** — `ActivityForm` เป็น workspace 2 คอลัมน์ที่ต้องเห็นรายชื่อนักเรียนตลอดเวลา การซอยเป็น 3 ขั้นจะซ่อน roster ⇒ ที่นั่นใช้ร่าง + guard + inline validation แต่คงเลย์เอาต์เดิม (บันทึกเหตุผลไว้ในคอมเมนต์ ไม่ใช่ปล่อยว่าง)
  - ฟอร์มที่มี `Set`/`Record` (ActivityForm) ใช้ "กระจก" (`reactive` ที่ serialize ได้) + `watch` คัดลอกไปกลับ และกรอง `selectedNos` ด้วยรายชื่อที่โหลดได้จริงก่อนกู้ กันบันทึกไปหานักเรียนที่ถูกลบแล้ว
- **Rule:** (1) 🔴 ฟอร์มที่กรอกเกิน 3 ช่องต้องมีร่าง `sessionStorage` ที่ key ผูกห้อง + ชนิดฟอร์ม (2) 🔴 บันทึกสำเร็จ = `draft.clear()` เสมอ ไม่งั้นเปิดฟอร์มครั้งหน้าจะเจอข้อมูลเก่า (3) ⚠️ อย่าใช้ `Swal` เป็นที่แสดงผลลัพธ์ที่ผู้ใช้ต้องอ่านต่อ — ใช้ `FormSuccess` (4) `run-s lint:*` ล็อก types ของ `vi.fn` ด้วย `vi.fn<Fn>()` (oxlint rule `require-mock-type-parameters`)
- **Tests:** `src/composables/__tests__/formDraft.spec.ts` (11 เทสต์: debounce, key สด, enabled=false, restore JSON พัง, guard beforeunload, confirmLeave) · `FormSuccess.spec.ts` (4) · type-check / lint 5 ด่าน / unit 372 · build ผ่าน
- **Date Added:** 2026-11-01

### 🎯 "การ์ดบอก 34 กดแล้วเจอ 5": ตัวเลขบนลิงก์ต้องเป็นจำนวนของปลายทางเอง
- **Context/Problem:** P1.10 ไล่ตรวจทุกการ์ดที่กดได้แล้วเจอบั๊กเดียวสองแบบ: (1) แบนเนอร์ "มี **N** หมวดที่ใช้เกินงบเดือนนี้" ลิงก์ไป `/finance/budgets` เปล่า ๆ ⇒ เห็นงบทั้งห้องรวมถึงหมวดที่ไม่เกิน · (2) KPI "งานทั้งหมด / งานค้าง" บนแดชบอร์ด **กดไม่ได้เลย** ทั้งที่ตัวเลขนั้น ๆ อยู่ในรายการงาน
- **Root Cause:** ตัวเลขคำนวณจากฟิลด์หนึ่ง (`over_count`, `status === 'pending'`) แต่ปลายทางถูกเลือกด้วย "หน้าปลายทางคือหน้าของเรื่องนี้" ไม่ใช่ "ปลายทางกรองด้วยเงื่อนไขเดียวกับที่ตัวเลขใช้" ⇒ พอข้อมูลจริงโตขึ้น ตัวเลขกับการ์ดก็เลิกสัมพันธ์กันโดยไม่มีใครเห็นในเทสต์ (เพราะไม่มีเทสต์ข้าม endpoint)
- **Correct Pattern/Solution:**
  ```ts
  // หน้ารายการ: อ่านตัวกรองจาก query แบบ fail-closed — ไม่พึ่ง "ค่าเริ่มต้น" ของหน้า
  const FILTER_VALUES = ['all', 'pending', 'done'] as const
  const parseFilter = (v: unknown) =>
    typeof v === 'string' && (FILTER_VALUES as readonly string[]).includes(v) ? v : 'pending'

  // ตัวนับบนการ์ดใช้เงื่อนไขเดียวกับตัวกรองปลายทาง เช่น is_over ⇔ over_count
  const visibleItems = computed(() =>
    overOnly.value ? items.value.filter((i) => i.is_over) : items.value)
  ```
  - **ตัวเลขที่พูดถึง = ส่งเงื่อนไขมาด้วยเสมอ** (`/tasks?filter=all` ไม่ใช่ `/tasks`) · ค่าเริ่มต้นของหน้าปลายทางอาจเปลี่ยนได้ทุกเมื่อ
  - **`?over=1` เทียบ `=== '1'`** ไม่ใช่ `query.over !== undefined` — URL ที่ถูกแก้มือ (`?over=0`) ต้องไม่กลายเป็น "กรอง"
  - **ลิงก์ที่พูดถึง "เดือนนี้" ต้องพาเดือน/ปีที่กำลังดูก่อนนี้มาด้วย** (`?month=&year=`) ไม่งั้นผู้ใช้ที่เลือกกันยายนอยู่ จะถูกพาไปดูงบของเดือนปัจจุบัน
  - **แยก empty 2 สาเหตุ:** "ยังไม่มีงบเลย" (ทางออก = ตั้งงบ) กับ "มีงบแต่ไม่มีใบไหนเกิน" (ทางออก = ล้างตัวกรอง) — เดิมใช้กล่องเดียวและซ่อนทางออก
  - **การ์ดที่ไม่มีปลายทางที่ตัวเลขตรงกัน = ไม่กด** แล้วใส่คอมเมนต์เหตุผล (รหัสห้องเรียน) — อย่าทำให้กดได้เพราะ "ดูทันสมัย"
  - **ไทล์นำทาง ≠ การ์ดสถิติ:** ไทล์ "งบประมาณ" ที่มีชิป "เกิน N" ยังคงพาไปลิสต์งบทั้งหมดได้ เพราะชื่อไทล์ไม่ได้อ้างจำนวน · ถ้าอยากให้กดแล้วกรอง ต้องเปลี่ยนชื่อไทล์ให้บอก (เช่น "งบที่ใช้เกิน N")
- **Rule:** (1) 🔴 ทุกการ์ด/แบนเนอร์ที่แสดงจำนวนและกดได้ ต้องส่งตัวกรองที่เปลี่ยนจำนวนนั้นเป็น 0 ได้จริง แล้วเหลือจำนวนแถวเท่ากับตัวเลขบนการ์ด (2) ⚠️ URL query ที่หน้าปลายทางอ่าน ต้องมีค่าตายตัวที่ถูกปฏิเสธได้ — อย่าเดาจาก "มี key ไหม" (3) ตัวเลขที่บอกจำนวนต้องมี empty state ของตัวเองเมื่อกรองแล้วไม่เจอ
- **Tests:** ตรวจมือ: Dashboard → "งานทั้งหมด" เห็นจำนวน = `tasks.length` · "งานค้าง" = นับเฉพาะ pending · การเงิน → เปลี่ยนไปเดือนอื่น → กดแบนเนอร์เกินงบ → ช่วงของ PeriodPicker ตรงกับแดชบอร์ด และชิป "แสดงเฉพาะงบที่ใช้เกิน (N)" = จำนวนการ์ดจริง · type-check / lint 5 ด่าน / unit 372 / build ผ่าน
- **Date Added:** 2026-11-01

### ⋯ ปุ่มแถวมีได้ปุ่มเดียว "ที่เหลือซ่อนในเมนู" — และเมนูต้อง Teleport ออกจากตาราง
- **Context/Problem:** แถว/การ์ดหลายหน้าวางปุ่มหรือไอคอนเรียงกัน 2–3 อันโดย `ลบ` อยู่ติดปุ่มที่กดบ่อย · `StudentList` มี dropdown มือเขียน **2 สำเนา** (ตารางเดสก์ท็อป + การ์ดมือถือ) ที่ใช้ `absolute` ⇒ เมนูล้นออกนอก `overflow-hidden` ของตาราง จึงถูกตัดหายทั้งแผง
- **Root Cause:** (1) ปุ่มทำลายข้อมูลกับปุ่มใช้งานปกติมีน้ำหนักเท่ากัน ⇒ กดพลาด (2) การวางแผงด้วย `absolute` อาศัย stacking/overflow ของพ่อแม่ ซึ่ง `DESIGN.md` บังคับให้ตารางครอบ `overflow-hidden` + `overflow-x-auto` อยู่แล้ว — ขัดกันเชิงโครงสร้าง ไม่ใช่เรื่อง z-index
- **Correct Pattern/Solution:**
  ```vue
  <!-- ปุ่มหลัก 1 ปุ่ม + เมนูสำหรับที่เหลือ -->
  <button class="btn-ghost-ui" @click="openEdit(item)">แก้ไข</button>
  <RowActionMenu
    :label="`ตัวเลือกของ ${item.category_name}`"
    :items="[
      { key: 'delete', label: 'ลบงบประมาณ', icon: 'bi-trash3-fill', tone: 'danger' },
    ]"
    @select="handleAction(item, $event)"
  />
  ```
  - ไอเทมที่มี `to` เรนเดอร์เป็น `RouterLink` เอง · ไอเทมที่ไม่มี `to` ต้องดัก `@select` **พร้อม `$event` (key)** เสมอ — เขียน `@select="handle(item)"` แล้ววันหนึ่งมีไอเทมที่ 2 จะเรียก handler เดิมกับทุกไอเทม
  - `RowActionMenu` ใช้ `Teleport to="body"` + `position: fixed` จาก `getBoundingClientRect()` ⇒ หลุดจาก `overflow-hidden` และปิดเองเมื่อคลิกนอก/Esc/Tab/scroll/resize
  - **สิทธิ์ต้องเปลี่ยนรูปทรง ไม่ใช่แค่ซ่อน:** ผู้ใช้ที่ไม่มีสิทธิ์เขียนเห็น "ประวัติ" เป็นปุ่มเดียว (ไม่ใช่ปุ่ม "เติม" ที่ disabled + เมนูว่าง)
  - หลังย้ายเป็นคอมโพเนนต์ ต้องเก็บกวาดของเก่าให้ครบ: state (`openDropdown`), `document.addEventListener('click', …)` + `onUnmounted`, `<transition name="fade">` และ `<style scoped>` ที่ไม่มีใครใช้แล้ว
- **Rule:** (1) 🔴 แถว/การ์ดมีปุ่มหลักได้ 1 ปุ่ม · ปุ่มทำลายข้อมูลต้องอยู่ในเมนูหรือมี `Swal` ยืนยัน (2) 🔴 อย่าเขียน dropdown ในตารางเอง — `RowActionMenu` เท่านั้น (3) ⚠️ หน้าไดนามิกต้องมี `aria-label` ที่บอกว่าเป็นของแถวไหน (`ตัวเลือกของ ลุงเดช`) ไม่ใช่ "เมนูเพิ่มเติม" ซ้ำกันทุกแถว
- **Tests:** เปิดตารางนักเรียน/งบประมาณ/เครดิต/ตั้งค่าการเงิน → เมนูของแถวล่างสุดต้องไม่ถูกตัด · Esc และคลิกนอกปิดเมนู · type-check / lint 5 ด่าน / unit 372 / build ผ่าน
- **Date Added:** 2026-11-01

### 🐳 จำนวน service ในไฟล์ deploy เป็น "สัญญา" ที่ต้องอัปเดตมือ — gate ที่ hardcode `3` คือ gate ที่ล้มตอนเพิ่มของถูก
- **Context/Problem:** P2.3 เพิ่ม `push_worker` (service ที่ 4 ที่ใช้ `image:`) เข้า `docker-compose.app.yml` ⇒ `ci-compose` ล้มด้วย `❌ บรรทัด image: มี 4 บรรทัด แต่ต้องมี 3` ทั้งที่ compose ถูกทุกบรรทัด · และตอนตรวจ tag ในผล render ใช้ `grep -qE 'image: classroom-ci-(backend|frontend|bot):ci00000'` ซึ่ง **ผ่านเมื่อเจอแค่ตัวเดียว** ⇒ service ที่สอง/สามจะหายไปโดยไม่มีใครรู้
- **Root Cause:** สองตัวเลขที่ควรเป็น "สัญญา" ถูกเขียนเป็นค่าคงที่แบบไม่ตั้งใจ: (1) จำนวนบรรทัด `image:` ตั้งไว้ที่ 3 ตอนที่ยังมี 3 service (2) การเช็ค tag ใช้ alternation ตัวเดียวแทนการวนทีละ service ⇒ gate นี้บอกได้แค่ "ยังมีของเดิมอยู่" ไม่ใช่ "ทุก service ถูก tag"
- **Correct Pattern/Solution:**
  ```python
  # ตัวเลขนี้ "ตั้งใจให้ต้องอัปเดตมือ" — เพื่อให้คนเพิ่ม service ได้ทบทวนด้วยว่า image ของตัวเองมีกับดัก :? ครบ
  EXPECTED_IMAGE_LINES = 4  # backend · frontend · bot_discord · push_worker (2026-11-01)
  if len(img_lines) != EXPECTED_IMAGE_LINES:
      ... sys.exit(1)
  ```
  ```bash
  # เช็คทีละ service — ไม่ใช่ alternation ที่ผ่านด้วยตัวเดียว
  for svc in backend frontend bot; do
    grep -qE "image: classroom-ci-${svc}:ci00000" /tmp/rendered.yml || { echo "❌ ${svc} ไม่ติด tag"; exit 1; }
  done
  # service ที่ใช้ image ร่วม (push_worker ใช้ image เดียวกับ backend) ต้องนับจำนวนบรรทัดที่ตรง
  [ "$(grep -cE 'image: classroom-ci-backend:ci00000' /tmp/rendered.yml)" -lt 2 ] && exit 1
  ```
  - **เพิ่ม service = แก้ `EXPECTED_IMAGE_LINES` ใน PR เดียวกัน** และใส่ comment ว่าใครเป็นใคร (ไม่ใช่แค่ตัวเลข)
  - **service ที่ใช้ image ร่วมกัน** (worker, cron) ต้องตรวจด้วย *จำนวนครั้งที่เจอ* ไม่ใช่ `grep -q`
  - หลักเดียวกับ `test_route_auth_audit.py` (`expected = 147`): ตัวเลขที่ต้องพิมพ์เองคือ **ฟังก์ชันของด่าน ไม่ใช่ความไม่สะดวก** — มันบังคับให้คนอ่านว่า "ที่เพิ่มมาคืออะไร" ก่อนปล่อยผ่าน
- **Rule:** (1) 🔴 gate ที่นับจำนวนของในไฟล์ config ต้องมีชื่อค่าคงที่ + comment อธิบายว่าประกอบด้วยอะไร (2) 🔴 ห้ามเช็ค "มีอย่างน้อยหนึ่งใน N" ด้วย regex alternation — ต้องวนทีละตัวหรือนับจำนวน (3) ⚠️ เมื่อเพิ่ม service ให้ตรวจทั้ง "มีกับดัก `:?`" และ "ติด tag เดียวกันในผล render"
- **Tests:** `gh pr checks` ของ PR #116 — ก่อนแก้: `ตรวจ compose + กับดัก IMAGE_TAG fail 6s` · หลังแก้: `pass 9s` และยังตรวจกับดัก/ไม่มี `IMAGE_TAG` ต้องล้มครบตามเดิม
- **Date Added:** 2026-11-01

### 🔔 "อ่านแล้ว" ไม่ใช่คอลัมน์ของประกาศ — มันคือแถวแจ้งเตือนของ *ผู้ใช้คนนั้น*
- **Context/Problem:** P2.4 ทำประกาศ (announcement) ที่ fan-out เป็น `notifications` หนึ่งแถวต่อสมาชิก ต้องตอบว่า "ประกาศนี้ยังไม่อ่านสำหรับฉันไหม" และมีปุ่ม "ทำเครื่องหมายว่าอ่านแล้ว" — ถ้าเพิ่มคอลัมน์ `read_at` บน `announcements` จะได้แค่ค่าที่ใช้ร่วมกันทั้งห้อง
- **Root Cause:** สถานะ "อ่านแล้ว" เป็นข้อมูล **รายคู่ (ผู้ใช้ × ประกาศ)** ไม่ใช่รายประกาศ · และตอน fan-out เราก็สร้างคอลัมน์ที่ใช้แทนได้อยู่แล้ว (`notifications.read_at`) ⇒ ตารางที่สอง (`announcement_reads`) คือการทำดัชนีซ้ำของข้อมูลชุดเดียว ซึ่งจะเพี้ยนทันทีที่มีคนอ่านผ่านกระดิ่งแทนหน้าประกาศ
- **Correct Pattern/Solution:**
  ```sql
  -- สถานะอ่าน = แถวแจ้งเตือนของฉันเอง (แหล่งเดียวกับกระดิ่ง)
  EXISTS (
      SELECT 1 FROM notifications n
       WHERE n.room_id = a.room_id AND n.user_id = $2
         AND n.entity_type = 'announcement' AND n.entity_id = a.id::text
         AND n.read_at IS NULL
  ) AS is_unread
  ```
  - **อ่าน = `UPDATE notifications SET read_at = COALESCE(read_at, NOW())`** ⇒ กดซ้ำไม่ทำให้เวลาอ่านเปลี่ยน
  - **ไม่ 404 เมื่อไม่มีแถว** — สมาชิกที่เพิ่งเข้าร่วมห้องทีหลังไม่มีแถวแจ้งเตือนของประกาศเก่า ⇒ คืน `marked: false` ไม่ใช่ error (ผู้ใช้อ่านประกาศเก่าจบก็ไม่ควรเจอ 404)
  - **ผลข้างเคียงที่ต้องรู้ตอนเขียนเทสต์:** สมาชิกที่ถูกเพิ่ม *หลัง* ประกาศจะ `is_unread = false` เสมอ — เทสต์ "อ่านแล้ว/ยังไม่อ่าน" ต้องสร้างสมาชิกให้ครบ **ก่อน** สร้างประกาศ (พลาดจุดนี้แล้วเทสต์ล้มด้วย `assert False is True` ที่ดูเหมือนบั๊กของโค้ด)
  - **`entity_id` เป็น `text` ใน `notifications`** ⇒ ต้อง cast `a.id::text` ตอนเทียบ ไม่งั้น Postgres หา index/เทียบชนิดไม่ได้
- **Rule:** (1) 🔴 สถานะรายคู่ห้ามเก็บเป็นคอลัมน์รายตัว หาแถวที่มีอยู่แล้ว (notification/attendance/read-receipt) ก่อนสร้างตารางใหม่ (2) 🔴 endpoint "ทำเครื่องหมาย" ต้อง idempotent และไม่ 404 เพราะไม่มีแถว (3) ⚠️ ประกาศใหม่ fan-out ใน transaction เดียวกับการสร้างประกาศ — ถ้าแยก transaction จะมีช่วงที่ประกาศมองเห็นได้แต่ไม่มีแจ้งเตือน
- **Tests:** `backend/tests/test_announcement_router.py` — `test_list_marks_unread_then_read` (สร้างสมาชิก 2 คนก่อนประกาศ → คนหนึ่งอ่าน อีกคนยัง unread) · `test_mark_read_is_idempotent` · audit `new_values` ใน `test_update_writes_audit_without_refanout` อ่านด้วย `json.loads()` เพราะ asyncpg คืน JSONB เป็น `str`
- **Date Added:** 2026-11-01

### 🔔 Service worker ที่แคช `/api/` = เครื่องใช้ร่วมรั่วข้อมูล · และ navigation ต้อง network-first
- **Context/Problem:** P2.5 เพิ่ม PWA ให้ระบบนี้ — service worker ตัวแรกของ repo ถ้าเขียนแบบ "แคชทุกอย่างที่ผ่านมา" ตอนออฟไลน์แอปจะเร็วขึ้นจริง แต่ห้องคอมพิวเตอร์ของโรงเรียนใช้เบราว์เซอร์ร่วมกัน ⇒ response `/api/...` ของบัญชีหนึ่งค้างอยู่ใน Cache Storage ของ origin และผู้ใช้คนถัดไปที่ล็อกอินจะเปิดอ่านได้แม้ไม่ได้ตั้งใจ
- **Root Cause:** Cache Storage **ไม่ได้ผูกกับผู้ใช้หรือ session** — มันผูกกับ origin และคงอยู่ข้ามการล็อกเอาต์/ล้าง storage ของแอป (การลบทำได้เฉพาะโค้ดของเราเอง) ⇒ กฎ "แคชเพื่อความเร็ว" ของ static asset ใช้กับ endpoint ที่มีตัวตนผู้ใช้ไม่ได้เด็ดขาด · อีกด้านหนึ่ง ถ้า cache `index.html` แบบ cache-first หลัง deploy หน้าเว็บจะขอ `/assets/<hash เก่า>.js` ที่เซิร์ฟเวอร์ลบไปแล้ว ⇒ จอขาวจนกว่าจะล้าง cache
- **Correct Pattern/Solution:**
  ```js
  // public/sw.js — ด่านแรกของ fetch handler คือ "อะไรที่ไม่แคช"
  if (request.method !== 'GET') return;                  // เขียน=ห้ามคิดถึง cache
  if (new URL(request.url).origin !== self.location.origin) return;
  if (url.pathname.startsWith('/api/')) return;          // ★ ข้อมูลผู้ใช้
  if (url.pathname === '/sw.js') return;                 // ตัว SW เอง

  if (request.mode === 'navigate') return event.respondWith(networkFirstShell(request));
  if (url.pathname.startsWith('/assets/')) return event.respondWith(cacheFirst(request, STATIC));
  event.respondWith(staleWhileRevalidate(request, STATIC));
  ```
  ```nginx
  # frontend/nginx.default.conf — สามชั้นแคชที่ทำให้ SW อัปเดตได้จริง
  location = /sw.js                { add_header Cache-Control "no-store" always; }
  location = /manifest.webmanifest { default_type application/manifest+json;
                                     add_header Cache-Control "no-cache" always; }
  location /assets/                { add_header Cache-Control "public, max-age=31536000, immutable" always; }
  location /                       { add_header Cache-Control "no-cache" always; }
  ```
  - **`no-store` ที่ `/sw.js` ยังแก้ปัญหา Cloudflare ให้ด้วย** — CF เคารพ `Cache-Control` ของ origin ⇒ ไม่ต้องไปตั้ง cache rule ในแดชบอร์ด (สำคัญเพราะ Cloudflare ของระบบนี้เป็น Flexible SSL พอร์ต 80 และห้ามแตะ)
  - **`cache.put()` โยน TypeError ถ้า response ผ่าน redirect** (`redirected === true`) ⇒ เช็ค `!response.redirected` ก่อนเสมอ ไม่งั้น navigation ที่เด้งไป `/login` จะทำให้ handler พังทั้งตัว
  - **`renotify: true` โดยไม่มี `tag` = Chrome โยน TypeError** (และ push event ล้มทั้งอัน) ⇒ ใส่ `renotify` เฉพาะเมื่อ payload มี `tag`
  - **`notificationclick` → `client.navigate()` ถูกบล็อกได้** ⇒ `try/catch` แล้วพอแค่ `focus()`
  - **`skipWaiting()` ใน install** เพราะตัวรับ `push` ต้องเป็นรุ่นล่าสุดเร็วที่สุด — ราคาที่จ่ายคือแท็บเก่าอาจอ้าง chunk ที่หายหลัง deploy ซึ่งเกิดแบบเดียวกันอยู่แล้วถ้าไม่มี SW
  - **`import.meta.env.PROD` กันการลงทะเบียนใน dev** — ไม่งั้น Vite dev จะค้างไฟล์แบบ cache-first และอาการคือ "แก้โค้ดแล้วหน้าไม่เปลี่ยน" ซึ่งหาสาเหตุยากมาก
- **Rule:** (1) 🔴 service worker **ห้ามแคช `/api/`** และห้ามแคชข้อมูลผู้ใช้ใด ๆ ลง Cache Storage (2) 🔴 navigation = network-first + fallback จาก cache เท่านั้น (3) ⚠️ ทุก `add_header` ของ nginx ต้องมี `always` ไม่งั้น header หายบน response 4xx/5xx (4) ⚠️ ไฟล์ `sw.js` อยู่ `public/` ⇒ ไม่ผ่าน bundler/type-check — ต้อง `node --check` และอ่านด้วยตา
- **Tests:** `node --check public/sw.js` · `docker run --rm -v $PWD/nginx.default.conf:/etc/nginx/conf.d/default.conf:ro nginx:alpine nginx -t` · ตรวจ `dist/` มี `sw.js`, `manifest.webmanifest`, `icons/*` หลัง `npm run build` · unit 9 ตัว (`src/services/__tests__/pwa.spec.ts`)
- **Date Added:** 2026-11-01

### 📲 `beforeinstallprompt` ยิงครั้งเดียวตอนโหลดหน้า — ฟังให้ทัน และ iOS ไม่มี event เลย
- **Context/Problem:** P2.5 ต้องมีแถบชวนติดตั้งแอป แต่ถ้าฟัง event ใน `onMounted` ของคอมโพเนนต์ แถบจะไม่ขึ้นเลยบน Chrome บางรุ่น (event ถูกยิงจบไปก่อน Vue mount) · และบน iPhone แถบจะไม่ขึ้นตลอดกาลถ้าเช็คแค่ event เพราะ Safari ไม่รองรับ `beforeinstallprompt` — ผู้ใช้ iOS จึงไม่มีทางรู้ว่าติดตั้งได้
- **Root Cause:** (1) `beforeinstallprompt` เป็น browser event ที่เกิดตอน parser โหลดหน้า ไม่ใช่ตอนแอปพร้อม ⇒ ตัวจับต้องอยู่ระดับโมดูลที่ถูก import จาก `main.ts` ก่อน `createApp().mount()` (2) iOS ติดตั้งผ่านเมนู "แชร์ → เพิ่มไปยังหน้าจอโฮม" เท่านั้น — ไม่มี API ใดให้เรียกกล่องติดตั้งได้
- **Correct Pattern/Solution:**
  ```ts
  // services/pwa.ts — เก็บ event ที่ระดับโมดูล (ไม่ใช่ใน component)
  let deferredPrompt: BeforeInstallPromptEvent | null = null
  export function captureInstallPrompt(): void {
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault()                       // บล็อกแถบของเบราว์เซอร์ — เราจะเสนอเอง
      deferredPrompt = e as BeforeInstallPromptEvent
    })
  }

  // main.ts — ต้องเรียก **ก่อน** createApp()
  captureInstallPrompt()
  ```
  ```ts
  // เงื่อนไขแสดงแถบ — ต้องผ่านครบทุกข้อ
  if (!matchMedia('(pointer: coarse)').matches) return  // เดสก์ท็อปไม่ต้อง
  if (isStandalone()) return                            // ติดตั้งแล้วไม่ต้อง
  if (localStorage.getItem(DISMISS_KEY) === '1') return // เคยกดปิดแล้ว
  visible.value = isIOS() || getInstallPrompt() !== null
  ```
  - **`isStandalone()` ต้องเช็คสองอย่าง** — `display-mode: standalone` (Android/เดสก์ท็อป) **และ** `navigator.standalone` (iOS) เพราะ iOS ไม่รายงาน display-mode ให้
  - **iOS: เปลี่ยนปุ่มจาก "ติดตั้ง" เป็น "วิธีติดตั้ง"** แล้วแสดงคำแนะนำเมนูแชร์ — ซ่อนปุ่มไปเฉย ๆ = ผู้ใช้ไม่มีทางรู้
  - **คีย์ "กดปิดแล้ว" อยู่ localStorage เฉพาะเครื่อง และไม่อยู่ใน `ALL_LOCAL_STORAGE_KEYS`** — การกดปิดไม่ใช่ข้อมูลบัญชี ไม่ควรถูกล้างตอนล็อกเอาต์ (ไม่งั้นแถบโผล่ทุกครั้งที่ล็อกอินใหม่)
  - **สร้าง PNG ไอคอนโดยไม่ต้องมี ImageMagick**: เครื่องนี้ไม่มี `convert`/`rsvg-convert`/Pillow ⇒ `scripts/generate-icons.mjs` ใช้ Chromium ของ Playwright เรนเดอร์ SVG แล้ว screenshot (`omitBackground: true` สำหรับไอคอนมุมโค้ง, พื้นทึบเต็มจัตุรัสสำหรับ maskable/apple)
  - **maskable ≠ แค่พื้นเต็ม** — ต้องเผื่อที่ตัด (safe zone 80%) ⇒ รูปเล็กลง (`padRatio 0.24`) ไม่งั้น Android จะตัดขอบรูปหาย อย่าใช้ไฟล์เดียวกับ `any`
- **Rule:** (1) 🔴 ฟัง `beforeinstallprompt` ที่ระดับโมดูลก่อน `createApp()` (2) 🔴 ต้องรองรับ iOS ด้วยคำแนะนำเมนูแชร์ ไม่ใช่ซ่อนปุ่ม (3) ⚠️ maskable icon ต้องแยกไฟล์และเผื่อ safe zone (4) ⚠️ ไอคอน PNG ต้อง commit ไว้ — สคริปต์สร้างไว้ทำใหม่ตอนเปลี่ยนโลโก้/สีเท่านั้น ไม่รันใน CI
- **Tests:** `src/services/__tests__/pwa.spec.ts` (9 ตัว: base64url มี `-`/`_` ไม่มี padding, `display-mode`/`navigator.standalone`, `pointer: coarse`, dev ไม่ลงทะเบียน SW, ไม่มี event → `unavailable`) · ตรวจสายตา: `public/icons/icon-192.png`
- **Date Added:** 2026-11-01

### 📡 สตรีม SSE ฝั่ง browser: `EventSource` แนบ `Authorization` ไม่ได้ — ใช้ `fetch()` แล้วแยก frame เอง
- **Context/Problem:** P2.6 ต้องแสดงแจ้งเตือนใหม่ทันทีโดยไม่ poll ทุก 30 วิ ทางเลือกมาตรฐานคือ `EventSource` แต่มัน **แนบ header เองไม่ได้** ⇒ ต้องส่ง JWT ทาง query string ซึ่งจะไปอยู่ใน access log ของ nginx/Cloudflare และทุก proxy กลางทาง — token ที่ไม่หมดอายุเร็วกลายเป็นร่องรั่วถาวร
- **Root Cause:** สเปก `EventSource` ไม่มีช่องให้ส่ง header และไม่มีวิธีอื่นเลย · ทางออกเดียวคืออ่านสตรีมด้วย `fetch()` แล้วแยก frame เอง ซึ่งต้องรับผิดชอบเองทั้งหมด: การ buffer ที่ตัดกลาง frame, CRLF, บรรทัด comment (`: ping`), การ reconnect และการหยุดเมื่อ 401/403
- **Correct Pattern/Solution:**
  ```ts
  // services/notificationStream.ts — ตัวแยก frame เป็นฟังก์ชันบริสุทธิ์ (ทดสอบได้โดยไม่มีเน็ต)
  export function createSseParser(handle: (event: string, data: string) => void) {
    let buffer = ''
    return {
      push(chunk: string) { buffer += chunk.replace(/\r\n/g, '\n'); drain() },
      flush()             { if (buffer.trim()) parseFrame(buffer, handle); buffer = '' },
      reset()             { buffer = '' },
    }
  }
  // drain(): ตัดทีละ frame ที่คั่นด้วย '\n\n' แล้วเรียก parseFrame
  // parseFrame(): event= ว่าง → 'message' · หลายบรรทัด data: ต่อด้วย '\n' · ':' นำหน้า = ข้าม
  ```
  ```ts
  const response = await fetch(NotificationService.streamUrl(roomId), {
    headers: { Accept: 'text/event-stream', Authorization: `Bearer ${token}` },
    signal: abortController.signal,
    cache: 'no-store',           // คนละคนกันจะได้ของของกัน
  })
  if (response.status === 401 || response.status === 403) { stopForever(); return }
  ```
  - **401/403 ต้องหยุด ไม่ใช่ต่อใหม่** — token หมดอายุ/ไม่ใช่สมาชิกแล้ว การ backoff วนจะกลายเป็นคำขอไม่จำกัดที่ไม่มีวันสำเร็จ
  - **สัญญาณในสตรีมมีแค่ "มีของใหม่"** (`{id,user_id,room_id}`) ⇒ ฝั่งหน้าเรียก list API ใหม่ ไม่ patch จาก payload — สิทธิ์ตรวจที่ API เดียว และลำดับ/ตัวเลขยังถูกต้อง
  - **`event: ready` จาก backend = จุดเดียวที่แจ้ง "ต่อติดแล้ว"** ⇒ อย่าเรียก `onSignal` ซ้ำหลัง `fetch()` สำเร็จ ไม่งั้นทุก reconnect จะดึงรายการสองรอบ
  - **`visibilitychange`:** มือถือระงับ connection ตอนอยู่เบื้องหลัง ⇒ ซ่อน = `stop()`, กลับมา = `start()` + ดึงรายการใหม่ (สตรีมที่ "เปิดอยู่" อาจตายไปแล้วโดยไม่มี error)
  - **สลับห้องต้องทิ้งผลของคำขอเก่า** — ใช้เลข `seq` ใน store และเทียบก่อนเขียน state ทุกครั้ง ไม่งั้นห้องใหม่จะโดน override ด้วยข้อมูลห้องเก่าที่กลับมาช้า
- **Rule:** (1) 🔴 ห้ามส่ง token ทาง query string เพื่อใช้ `EventSource` (2) 🔴 ตัวแยก frame ต้องเป็นฟังก์ชันบริสุทธิ์ + เทสต์ที่ป้อน **chunk ตัดกลาง frame** ไม่ใช่ทั้ง frame ทีเดียว (3) ⚠️ 401/403 = หยุดถาวร, error อื่น = backoff ถึง 30 วิ (4) ⚠️ เก็บ `seq` ต่อคำขอใน store เมื่อมีตัวกรอง/ห้องที่สลับได้
- **Tests:** `src/services/__tests__/notificationStream.spec.ts` (10 ตัว: ตัดกลาง frame, CRLF, comment/heartbeat, data หลายบรรทัด, flush frame สุดท้าย, reset, frame ไม่มี data)
- **Date Added:** 2026-11-01

### 🧹 `vue-tsc` ผ่าน ≠ `npm run lint` ผ่าน — oxlint เข้มกว่าเรื่อง mock และ catch ที่ไม่ใช้ค่า
- **Context/Problem:** PR P2.5 เขียวทุกด่านในเครื่อง แต่ CI แดงที่ job `type-check + lint + unit tests + build` ด้วย 10 error ล้วนมาจากไฟล์ที่ type-check ผ่านหมด: `vi.fn()` ไม่มี type parameter (กฎ `eslint-plugin-vitest/require-mock-type-parameters`) และ `catch (err)` ที่ไม่ใช้ค่า (กฎ `no-unused-vars`) ใน `public/sw.js`
- **Root Cause:** (1) `vue-tsc` ตรวจชนิด ไม่ตรวจสไตล์/การใช้งาน — `vi.fn()` มีชนิดถูกต้องเสมอแม้จะไม่ระบุพารามิเตอร์ (2) ไฟล์ใน `public/` ไม่ได้อยู่ใน `tsconfig` เลย ⇒ ไม่มีใครตรวจจนกว่า oxlint จะไล่โฟลเดอร์ทั้งโปรเจกต์ (3) `npm run type-check` ไม่ได้รัน `lint` ให้
- **Correct Pattern/Solution:**
  ```ts
  const register = vi.fn<() => Promise<never>>()                 // ระบุชนิดที่ mock
  const handle = vi.fn<(event: string, data: string) => void>()
  addListener: vi.fn<() => void>()
  ```
  ```js
  // public/sw.js — ใช้ optional catch binding เมื่อไม่ได้อ่าน error
  try { … } catch { … }
  ```
  - **ก่อน push ให้รัน `npm run lint` เอง** โดยเฉพาะเมื่อเพิ่มไฟล์ใหม่ใน `public/` หรือไฟล์เทสต์ — CI จะรัน `oxlint .` ทั้งโปรเจกต์
  - **`oxlint --fix` ลบ `/* eslint-disable */` ที่ไม่ตรง rule ออกได้** ⇒ อย่าพึ่ง disable comment เป็นทางแก้
- **Rule:** (1) 🔴 ทุก `vi.fn()` ต้องมี type parameter (2) 🔴 `catch` ที่ไม่ใช้ค่าให้เขียน `catch {` (3) ⚠️ `public/` ไม่ถูก type-check — ต้อง `node --check` + lint อย่างน้อย
- **Tests:** CI job `type-check + lint + unit tests + build` · `npm run lint` ในเครื่อง
- **Date Added:** 2026-11-01

### 🏠 หน้าหลัก "คำขอเดียว" — ทุกตัวเลขต้องนับด้วย predicate เดียวกับลิสต์ปลายทาง
- **Context/Problem:** `Dashboard.vue` เดิมเรียก `getAllTasks()` แล้วนับ `status === 'pending'` ฝั่งเบราว์เซอร์ ⇒ (ก) ดึงงานทั้งห้องมาเพื่อใช้แค่ 2 ตัวเลข (ข) ตัวเลขบนการ์ดกับลิสต์ที่กดเข้าไปใช้โค้ดคนละชุด — วันที่มีคนแก้ filter ที่หน้างาน ตัวเลขจะไม่ตรงโดยไม่มีอะไรฟ้อง
- **Root Cause:** "นับ" กับ "แสดงรายการ" แยกกันคนละที่ และทั้งคู่ไม่มีใครผูกกับคนที่สาม ⇒ ไม่มี invariant ที่ DB บังคับ ⇒ ตัวเลขเป็นเพียง *ความเห็น* ของโค้ด ณ ขณะนั้น
- **Correct Pattern/Solution:**
  ```python
  async with pool.acquire() as conn:
      # snapshot เดียว: COUNT กับรายการ/ตัวเลขอื่น ๆ เห็น DB ณ จุดเวลาเดียวกัน
      async with conn.transaction(isolation="repeatable_read", readonly=True):
          await require_member(conn, room_id, user_id)   # ← ก่อนทุก query
          today = await conn.fetchval("SELECT (NOW() AT TIME ZONE 'Asia/Bangkok')::date")
          counts = await conn.fetchrow(
              """
              SELECT COUNT(*) FILTER (WHERE status = 'pending')                    AS pending_total,
                     COUNT(*) FILTER (WHERE status = 'pending' AND due_date = $2)   AS due_today,
                     COUNT(*) FILTER (WHERE status = 'pending' AND due_date < $2)   AS overdue
              FROM tasks WHERE room_id = $1 AND deleted_at IS NULL
              """,
              room_id, today,
          )
  ```
  - **`COUNT(*) FILTER` หลายก้อนใน query เดียว** — ไม่ใช่ 3 query (ซึ่งใน read-committed จะเห็น snapshot คนละใบ) และ predicate ทุกก้อนต้อง **คัดลอกจาก `WHERE` ของ endpoint ปลายทาง** คำต่อคำ
  - **`readonly=True`** กันเผลอเขียนใน path อ่านทั้งก้อน — ถ้า service หลุดเขียน จะ error ทันทีไม่ใช่มีผลข้างเคียงเงียบ ๆ
  - **ตัวอย่าง ≠ ความยาวของตัวเลข:** `items … LIMIT 3` ใช้โชว์ตัวอย่าง ส่วน `pending_total` นับทั้งหมด — อย่าให้ฝั่งหน้าใช้ `items.length` แทนตัวเลข
  - **"วันนี้" คำนวณใน SQL** (`NOW() AT TIME ZONE 'Asia/Bangkok')::date`) ไม่ใช่วันที่จาก Python/นาฬิกาเซิร์ฟเวอร์ — งานที่ครบกำหนด "วันนี้" ตามเวลาไทยจะถูกนับแม้ UTC ยังเป็นเมื่อวาน (เทสต์ `test_today_uses_bangkok_date` ล็อกไว้)
  - **ไม่มีแถวของตัวเอง ≠ error:** ผู้ดูแลที่ไม่มีแถว `students` ยังเปิดหน้าหลักได้ ⇒ คืน `{"has_profile": False, ...}` ไม่ใช่ 403/404
  - **`NUMERIC` จาก asyncpg เป็น `Decimal`** ⇒ `float(row["base_hours"])` ก่อนส่งเข้า Pydantic
- **Rule:** (1) 🔴 endpoint สรุปต้องอ่านใน `repeatable_read` + `readonly` (2) 🔴 ตัวเลขทุกตัวต้องมีเทสต์ที่สร้างข้อมูลขอบเขตไว้ (done / soft-deleted / ของคนอื่น / เก็บถาวรแล้ว) แล้วยืนยันว่านับตรง (3) ⚠️ การ์ดที่ไม่มี endpoint รองรับให้ **ไม่กด** ดีกว่ากดไปหน้าว่าง
- **Tests:** `backend/tests/test_home_summary_router.py` (8 ตัว: นับตรง predicate, Bangkok date, note/activities/schedule, `has_profile=False`, บิลของฉันเท่านั้น, ประกาศยังไม่อ่าน, คนนอก 403)
- **Date Added:** 2026-11-01

### 🔎 ตัวกรองที่ซ้อนบนลิสต์ที่แบ่งหน้า — ต้องกรองฝั่ง backend และต้องเป็น "แกนที่สอง" ไม่ใช่แท็บที่ห้า
- **Context/Problem:** P3.2 ต้องทำให้การ์ดบนหน้าหลัก ("ครบกำหนดวันนี้"/"เลยกำหนด"/"ประกาศยังไม่อ่าน") กดแล้วเห็นของครบตามตัวเลข แต่ `/tasks` มีแท็บสถานะ 3 แท็บอยู่แล้ว และ `/announcements` แบ่งหน้าด้วย `before_id` — ถ้าตัวกรองใหม่ไปปนกับแท็บสถานะ หรือกรองฝั่งเบราว์เซอร์หลังโหลดหน้าแรก ตัวเลขบนการ์ดกับจำนวนที่ผู้ใช้เห็นจะไม่ตรงกันทันที
- **Root Cause:** (1) "สถานะ" กับ "กำหนดส่ง" เป็นคนละแกนของข้อมูล — รวมเป็นแท็บเดียวจะได้ 5 แท็บบนจอ 360px และเลือกสถานะ+วันที่พร้อมกันจะกลายเป็นชุดค่าผสมที่ต้องอธิบาย (2) ลิสต์ที่โหลดมาแค่ 20 แถวแรกเป็น *หน้าต่าง* ไม่ใช่ *ทั้งหมด* — กรองในหน่วยความจำจึงได้ "เหลือ 2 ใบ" ทั้งที่ยังมีอีก 10 ใบรออยู่หน้า 2 และ `has_more` ก็ยังบอกว่า "มีต่อ" ทั้งที่ผู้ใช้เห็นว่าหมด
- **Correct Pattern/Solution:**
  ```python
  # backend/services/announcement_service.py — predicate เดียว ใช้ซ้ำทั้ง WHERE และ is_unread
  _UNREAD_PREDICATE = """
      EXISTS (
          SELECT 1 FROM notifications n
          WHERE n.room_id = a.room_id
            AND n.user_id = $2                 -- ⚠️ เลข placeholder ต้องตรงกับลำดับ args ของ **ทุก** query ที่ฝัง fragment นี้
            AND n.entity_type = 'announcement'
            AND n.entity_id = a.id::text
            AND n.read_at IS NULL
      )
  """
  # เงื่อนไขเปิด/ปิดตัวกรองแบบไม่ต้องมี query สองชุด
  #   AND (NOT $5::boolean OR {_UNREAD_PREDICATE})
  #   ⇒ ระบุ ::boolean ให้ชัด ไม่งั้น asyncpg เดา type ของ $5 ไม่ได้เมื่ออยู่ใน OR กับ subquery
  ```
  ```ts
  // frontend/src/views/tasks/TaskList.vue — แกนที่สองเป็น "ชิปเหนือแท็บ" + ผูกกับ URL
  const dueFilter = ref<TaskDueFilter | null>(parseDueFilter(route.query.filter))
  const filter = ref<TaskFilter>(dueFilter.value ? 'pending' : parseFilter(route.query.filter))
  // ตัวกรองกำหนดส่งเป็น "มุมมองของงานค้าง" ⇒ สถานะต้องเป็น pending เสมอ
  watch(() => route.query.filter, (raw) => { /* อ่าน query ใหม่ — component ไม่ remount */ })
  ```
  - **ตัวกรองที่เปลี่ยน "ชุดข้อมูล" ต้องไปที่ backend** (`unread_only`); ตัวกรองที่เปลี่ยนแค่ "มุมมองของชุดเดิม" ทำฝั่งหน้าได้ (`today`/`overdue` บนลิสต์งานที่ไม่แบ่งหน้า)
  - **predicate ฝั่งหน้าต้องคัดลอก SQL ฝั่ง backend คำต่อคำ** (`status='pending' AND due_date = today`) และเทียบวันที่แบบ **ISO string** ไม่แปลง `Date` (กัน TZ เลื่อนวัน)
  - **เปลี่ยนตัวกรอง = โหลดใหม่ทั้งชุด** ไม่ patch รายการเดิม — การเก็บถาวร/อ่านแล้วเปลี่ยนชุดข้อมูล ไม่ใช่แค่ซ่อนแถว
  - **กดการ์ดซ้ำระหว่างอยู่หน้าเดิม** → `watch(route.query.*)` เพราะ Vue Router ไม่ remount component
  - **404 ≠ ไม่มีข้อมูล:** `GET /finance/me/debts` ตอบ 404 เมื่อผู้ใช้ยังไม่มีแถว `students` (ยังไม่ผูกบัญชี) — หน้า `MyDebts.vue` ต้องแยกข้อความนี้จาก "ค้างชำระ 0 บิล" ไม่งั้นนักเรียนใหม่จะอ่านว่า "จ่ายครบแล้ว"
- **Rule:** (1) 🔴 ลิสต์ที่แบ่งหน้า ห้ามกรองในหน่วยความจำ — เพิ่ม query param ที่ backend และนับด้วย predicate เดียวกัน (2) 🔴 filter fragment ที่มี placeholder ต้องมีเลข parameter ตรงกันทุก query ที่ฝัง fragment (3) 🔴 `$n::boolean` ใน `(NOT $n OR ...)` เสมอ (4) ⚠️ แกนที่สองของตัวกรอง = ชิปแยก ไม่ใช่แท็บเพิ่ม (5) ⚠️ 404 จาก endpoint "ของฉัน" = ยังไม่มีโปรไฟล์ ไม่ใช่ไม่มีข้อมูล
- **Tests:** `backend/tests/test_announcement_router.py::test_list_unread_only_matches_home_summary_count` (ลิสต์กรอง = ตัวเลขการ์ด, เก็บถาวรไม่ถูกนับทั้งสองฝั่ง) · `frontend/src/services/__tests__/home.spec.ts` (6 ตัว: home/summary คำขอเดียว, `/finance/me/debts` ไม่หลุดไป `/debtors`, `unread_only` ไปถึง backend)
- **Date Added:** 2026-11-01

### 🤖 บอทสร้างช่องเองตอนเข้าร่วม — "เติมเฉพาะค่าว่าง" และ mute ต้องบังคับที่ backend
- **Context/Problem:** เซิร์ฟเวอร์ Discord ใหม่เงียบสนิทจนกว่าแอดมินจะตั้งช่องครบ 3 คำสั่ง (`/set_channel`, `/set_birthday_channel`, `/set_minor_channel`) — บอทไม่ส่งอะไรเลยจึงไม่มีใครรู้ว่าต้องตั้ง (Dead-end UI ในรูปของ "ความเงียบ") และเมื่อมีช่องแล้วก็ไม่มีทาง "ปิดบอทแค่บางช่อง" โดยไม่ถอดสิทธิ์ทั้งเซิร์ฟเวอร์
- **Root Cause:** (1) การตั้งค่าบังคับให้มนุษย์ทำก่อนจึงจะเกิดผล ⇒ ต้อง **สร้างช่องเองตอน `on_guild_join`** (2) การบันทึกช่องผ่าน endpoint ที่ต้องมีผู้ใช้ (`get_current_user` + `MANAGE_CLASSROOM_SETTINGS`) ใช้ไม่ได้ตอน join เพราะ **ยังไม่มีใครล็อกอินสั่ง** (3) "mute" ที่ทำแค่ซ่อนข้อความฝั่ง UI จะไม่หยุดลูปส่งของบอทจริง
- **Correct Pattern/Solution:**
  ```python
  # bot_discord/services/guild_setup.py — idempotent ต่อช่อง + ไม่ล้มทั้งงานเพราะช่องเดียว
  existing = {channel.name: channel for channel in guild.text_channels}
  for name, topic in CHANNEL_SPECS:
      channel = existing.get(name)
      if channel is None:
          try:
              channel = await guild.create_text_channel(name=name, topic=topic)
          except discord.Forbidden:
              continue          # ช่องอื่นยังต้องได้สร้าง
      ensured[name] = channel.id
  ```
  ```python
  # backend/services/classroom_sync/room.py — เติมเฉพาะคอลัมน์ที่ยัง NULL
  for channel_type, channel_id in channels.items():
      column = cls.CHANNEL_TYPE_COLUMNS.get(channel_type)
      if room[column] is None:
          updated[channel_type] = int(channel_id)
      else:
          kept[channel_type] = int(room[column])   # ไม่ทับของแอดมิน
  ```
  ```sql
  -- ลูปสรุปรายวัน: ช่องที่ mute ต้องหลุดจาก "รายชื่อห้องที่ต้องแจ้ง" ตั้งแต่ query
  AND NOT (announcement_channel_id = ANY(muted_channel_ids))
  ```
  - **`POST /{target_id}/channels/auto` ใช้ `verify_api_key` (system RPC)** เพราะ `on_guild_join` ไม่มีบริบทผู้ใช้ — และ **ต้อง `GET /{target_id}` ตอบ `muted_channel_ids`** ให้บอทตัดสินใจใน `_get_announcement_channel`
  - **mute = ไม่ fallback ไปช่องอื่น** — fallback มีไว้เฉพาะ "ยังไม่ได้ตั้งช่อง" เท่านั้น ถ้า mute แล้วยังตกไปช่องประกาศ การ mute ช่องวันเกิดจะไม่มีความหมาย
  - **ยังไม่ผูกห้อง (`/setup_room`) = 404 ปกติ** ⇒ บอท log ระดับ info แล้วรอ `setup_room` มาบันทึกช่องให้ (ห้ามโยน error จน join ล้ม)
  - **รับ mute เฉพาะช่องที่เป็นช่องแจ้งเตือนของห้องอยู่แล้ว** — กัน `muted_channel_ids` กลายเป็นถังขยะ ID ที่ไม่มีใครตรวจ และกัน mute ช่องของห้องอื่น
- **Rule:** (1) 🔴 งานอัตโนมัติที่เกิดเอง (webhook/join) ต้อง idempotent และ **ไม่ overwrite ค่าที่มนุษย์ตั้งไว้** (2) 🔴 mute/quiet ต้องบังคับที่แหล่งข้อมูล (SQL/service) ไม่ใช่แค่ฝั่ง UI (3) ⚠️ ระบบที่ "ไม่มีผู้ใช้ในบริบท" ให้ใช้ system RPC ที่มี auth แยก (API key) ไม่ใช่ปลอม identity ของเจ้าของเซิร์ฟเวอร์
- **Tests:** `bot_discord/tests/test_guild_setup.py` (7 ตัว: สร้างครบ/ใช้ช่องเดิม/ช่องเดียวล้มไม่ลากทั้งชุด/ไม่มีสิทธิ์/บันทึกถูก path/404 = False/ไม่ยิงเปล่า) · `bot_discord/tests/test_action_service_mute.py` (8 ตัว: mute แล้วเงียบ, **ไม่ fallback**, ข้อมูลเก่าไม่มีคีย์) · `backend/tests/test_room_channels_auto.py` (10 ตัว: เติมเฉพาะว่าง, ไม่ทับของแอดมิน, info channel, mute/unmute, 400/403, ลูปข้ามช่อง mute)
- **Date Added:** 2026-11-01

### 👤 "ของฉัน" ต้องมีคอลัมน์ผู้ทำก่อน — ฟีด/สถิติส่วนตัวสร้างจากแหล่งที่ระบุตัวตนได้เท่านั้น
- **Context/Problem:** P3.3 ต้องทำ `GET /me/activity` (ไทม์ไลน์ของฉัน) และ `GET /me/stats` (งานเสร็จ/ชั่วโมงกิจกรรม/จ่ายแล้ว) ตามแผนที่ยกมาจากระบบอื่น — แต่ตรวจสคีมาจริงแล้ว `tasks` ไม่มี `completed_by`/`done_at` (งานเป็นของทั้งห้อง) และ `daily_notes` ไม่มีทั้งผู้เขียนและ `created_at` ⇒ สองตัวเลขแรกของแผน **คำนวณไม่ได้เลย**
- **Root Cause:** แผนจากระบบอื่นถือว่าทุกแถวมีเจ้าของ แต่ระบบนี้มีโมดูลระดับห้อง (ตารางเรียน/งาน/โน้ต) ที่ทุกคนใช้ร่วมกันโดยออกแบบ — ถ้าฝืนนับ "งานของฉัน" จะได้ตัวเลขที่แต่งขึ้น ซึ่งแย่กว่าไม่มีตัวเลข เพราะผู้ใช้เอาไปใช้ตัดสินใจได้ทันทีที่เห็น
- **Correct Pattern/Solution:**
  ```python
  # backend/services/me_activity_service.py — ฟีดรวมเฉพาะแหล่งที่ map ถึง students.user_id ได้
  SELECT 'payment' AS kind, R.id, COALESCE(FC.title,'ชำระเงิน') AS title,
         R.receipt_no AS reference, COALESCE(R.event_at, R.issued_at) AS happened_at, ...
    FROM finance_receipts R
    JOIN students S ON S.id = R.student_id AND S.user_id = $2 AND S.room_id = $1
   WHERE R.room_id = $1 AND R.deleted_at IS NULL
     AND R.doc_type = 'receipt' AND R.status = 'active'
  UNION ALL
  SELECT 'activity', A.id, A.title, ... , P.created_at, ...
    FROM activity_participants P
    JOIN activities A ON A.id = P.activity_id
    JOIN students S ON S.id = P.student_id AND S.user_id = $2
   WHERE A.room_id = $1 AND A.deleted_at IS NULL
     AND P.deleted_at IS NULL AND P.status <> 'cancelled'
  ```
  ```python
  # keyset 3 คีย์ — สองตารางมี id คนละชุด จึงต้องมี kind คั่น
  ORDER BY happened_at DESC, kind DESC, entity_id DESC
  WHERE ($3::timestamptz IS NULL
         OR (happened_at, kind, entity_id) < ($3::timestamptz, $4::text, $5::integer))
  # cursor = base64("ISO|kind|id") — decode ผิด = 400 ไม่ใช่ 500
  ```
  - **ชื่อฟิลด์บอกขอบเขต:** ตัวเลขระดับห้องที่ใส่เพื่อบริบทตั้งชื่อ `room_tasks_done` / `room_tasks_pending` — ห้ามเรียก `tasks_done` เฉย ๆ (แอปจะเข้าใจว่าเป็นของฉันทันที)
  - **ไม่มีแถว `students` ≠ error:** คืน `has_profile: False` + ตัวเลขส่วนตัว 0 (ผ่าน `require_member` ได้เฉพาะ SUPER_ADMIN ถ้าไม่มีแถว ⇒ เทสต์ต้อง monkeypatch `SUPER_ADMIN_ID`)
  - **`voided` และ `cancelled` ต้องกรองใน predicate ของฟีด** — ใบเสร็จที่ยกเลิกยังมี `amount` เต็มจำนวน ถ้าหลุดจะทำให้ยอด "จ่ายแล้ว" สูงเกินจริง
  - **`NULL::date` / `NULL::float8` / `NULL::text` ใน `UNION ALL`** เพื่อให้ asyncpg รู้ชนิดคอลัมน์ของ branch ที่ไม่มีค่านั้น
- **Rule:** (1) 🔴 ก่อนสร้างฟีด/สถิติ "ของฉัน" ให้ตรวจว่าตารางต้นทางมีคีย์ระบุตัวตนจริง — ไม่มี = ตัดออก ไม่ใช่เดา (2) 🔴 `UNION ALL` ที่ต้องแบ่งหน้าต้องมีคีย์ที่ทำให้เรียงลำดับได้ทั้งหมด (timestamp + kind + id) (3) 🔴 cursor ที่ถอดไม่ได้ = 400 (4) ⚠️ ตัวเลขต่างระดับ (ห้อง vs คน) ต้องต่างชื่อ
- **Tests:** `backend/tests/test_me_endpoints.py` (9 ตัว: ของฉันเท่านั้น · cancelled/voided หาย · เดินหน้าครบ 5 แถวไม่ซ้ำ · cursor เสีย = 400 · 403 · สถิติตรง DB รวม Decimal→float · ไม่มีโปรไฟล์ = 0 แต่เห็นงานของห้อง)
- **Date Added:** 2026-11-01

### 🔖 ปุ่ม "บันทึกไว้" ที่กดซ้ำได้ — partial unique + soft delete ต้อง "คืนชีพ" แถวเดิม ไม่ใช่ INSERT ซ้ำ
- **Context/Problem:** P3.4 ทำบุ๊กมาร์ก "บันทึกไว้" ให้ประกาศและกิจกรรม ผู้ใช้กดบันทึก/เลิกบันทึก/บันทึกใหม่ได้ไม่จำกัด และอาจกดซ้ำจากสองแท็บพร้อมกัน สคีมาจึงมี unique index แบบ partial (`WHERE deleted_at IS NULL`) คู่กับ soft delete — ซึ่งเป็นชุดค่าผสมที่ "ดูถูก" แต่พังได้สามทาง: (1) กดซ้ำแล้วได้ 500 จาก unique violation (2) ลบแล้วบันทึกใหม่แล้วเกิดแถวที่สองที่ยัง live (3) audit บอกว่า "สร้าง" ทั้งที่จริงคือ "กู้คืน"
- **Root Cause:** partial unique index รู้จักแค่ `WHERE` ของแถวที่ **ยัง live** — แถวที่ soft delete แล้วไม่กิน key จึงไม่มีอะไรกันการ INSERT แถวใหม่ซ้อนกับแถวที่กู้คืนได้ ถ้า service เขียน `INSERT ... ON CONFLICT DO NOTHING` จะได้ "ไม่สร้างซ้ำแต่ก็ไม่บอกว่ามีอยู่แล้ว" และถ้าใช้ `ON CONFLICT (cols) DO UPDATE` จะไปชนกับ index ที่ partial (Postgres ไม่ยอม infer เฉย ๆ) ส่วน `201 Created` ที่ตอบทุกครั้งจะโกหก client ที่ใช้รหัสสถานะตัดสินว่าจะเด้งหรือไม่
- **Correct Pattern/Solution:**
  ```sql
  -- 0004_bookmarks.py — unique index ครอบเฉพาะแถว live
  CREATE UNIQUE INDEX IF NOT EXISTS uq_bookmarks_live
      ON bookmarks (user_id, room_id, entity_type, entity_id)
      WHERE deleted_at IS NULL;
  -- index เรียงตามที่หน้าจอใช้จริง (created_at, id)
  CREATE INDEX IF NOT EXISTS idx_bookmarks_user_room_created
      ON bookmarks (user_id, room_id, created_at DESC, id DESC)
      WHERE deleted_at IS NULL;
  ```
  ```python
  # add_bookmark — หนึ่งคน × หนึ่งรายการ = หนึ่งแถวตลอดชีพ
  restored = await conn.fetchrow(
      """UPDATE bookmarks SET deleted_at = NULL, created_at = NOW()
          WHERE user_id = $1 AND room_id = $2 AND entity_type = $3 AND entity_id = $4
            AND deleted_at IS NOT NULL
        RETURNING id, created_at""", ...)
  if restored is not None:
      row, created, restored_only = restored, True, True   # กดใหม่ = สร้าง "ใหม่" ต่อสายตาผู้ใช้
  else:
      existing = await conn.fetchrow("SELECT id, created_at FROM bookmarks WHERE ... AND deleted_at IS NULL")
      if existing is not None:
          row, created, restored_only = existing, False, False   # ซ้ำ = ไม่มีผลข้างเคียง
      else:
          row = await conn.fetchrow("INSERT INTO bookmarks (...) VALUES (...) RETURNING id, created_at", ...)
  ```
  ```python
  # router — 201 เฉพาะตอนสร้างจริง
  if not data["created"]:
      response.status_code = 200
  return BookmarkCreateResponse(**data)
  ```
  ```sql
  -- ลิสต์: hydrate จากตารางต้นทางด้วย LEFT JOIN — แต่ "ห้ามกรอง" ใน JOIN
  -- (กรองแบบ AN.deleted_at IS NULL ใน WHERE จะทำให้แถวที่เป้าหมายหายหลุดจากลิสต์ทั้งแถว)
  LEFT JOIN announcements AN ON m.entity_type = 'announcement' AND AN.id = m.entity_id AND AN.room_id = $2
  LEFT JOIN activities    AC ON m.entity_type = 'activity'    AND AC.id = m.entity_id AND AC.room_id = $2
                            AND AC.deleted_at IS NULL
  -- "ถูกลบแล้ว" ต้องเป็นธง available ไม่ใช่การซ่อน — ผู้ใช้ต้องกดลบที่ค้างได้
  CASE WHEN m.entity_type = 'announcement' THEN (AN.id IS NOT NULL) ELSE (AC.id IS NOT NULL) END AS available
  ```
  - **ตรวจเป้าหมายก่อนบันทึกเสมอ:** `entity_id` ต้องอยู่ใน `room_id` เดียวกัน ⇒ ข้ามห้อง = 404 (บุ๊กมาร์กเป็นทางลัด ไม่ใช่ประตูหลัง)
  - **ลบของคนอื่น = 404** (`WHERE user_id = ...` อยู่ใน UPDATE) ไม่ใช่ 204 เงียบ ๆ — ไม่บอกว่ามีอยู่
  - **`created_at` รีเซ็ตตอนคืนชีพ** เพื่อให้ "เพิ่งกดเมื่อกี้" ขึ้นบนสุดตามที่ผู้ใช้จำได้
- **Rule:** (1) 🔴 unique partial + soft delete ⇒ กดซ้ำต้อง UPDATE คืนชีพก่อน INSERT เสมอ (2) 🔴 endpoint ที่กดซ้ำได้ต้องตอบ `created` flag และรหัส 200/201 ให้ตรง (3) 🔴 LEFT JOIN เพื่อ hydrate ห้ามกลายเป็น INNER JOIN โดยไม่ตั้งใจ — ใช้ `available` flag (4) ⚠️ index ของลิสต์ต้องตรง `ORDER BY` ของ keyset `(created_at, id)` ไม่งั้น sort ทั้งตาราง
- **Tests:** `backend/tests/test_bookmarks.py` (11 ตัว: hydrate ชื่อ/วันที่แบบ Bangkok · activity ใช้ `activity_date` · กดซ้ำ 201→200 created=false แถวเดียว · ลบแล้วกลับมาคืนแถวเดิม · ลบของคนอื่น 404 ไม่แตะแถว · เป้าหมายไม่มี/ข้ามห้อง 404 · entity_type ผิด 422/400 · เดินหน้าครบ · cursor เสีย 400 · 403 · state lifecycle · ประกาศที่เก็บถาวรยัง available)
### 🪑 ความจุกิจกรรม + คิวสำรอง: ที่นั่งต้องถูกจองใต้ `FOR UPDATE` ของแถวกิจกรรม ไม่ใช่ในหน่วยความจำ
- **Context/Problem:** P4.1 เพิ่ม `activities.capacity` + `activity_participants.queue_position` (สถานะใหม่ `waitlisted`) ตามแบบจากระบบอื่นที่ **ผู้เรียนกดลงทะเบียนเอง** — แต่ระบบนี้ผู้ดูแลห้องเป็นคนใส่รายชื่อ (เพิ่มทีละคน / batch / สร้างทั้งชุด / แทนที่ทั้งชุด) ⇒ มี **4 ทางเข้า** ที่แต่ละทางต้องจองที่นั่งด้วยกติกาเดียวกัน ถ้าต่างคนต่างนับเองจะได้กิจกรรมที่ "ยืนยันแล้ว 41 คนจากที่นั่ง 40"
- **Root Cause:** "นับแล้วแทรก" เป็นสองคำสั่งที่แยกกันได้ — สองคำขอพร้อมกันนับได้ 39 ทั้งคู่แล้วแทรกทั้งคู่ = 41 และโค้ด 4 ทางที่เขียนเงื่อนไขซ้ำกันเองจะเพี้ยนคนละแบบตอนมีคนแก้ที่เดียว
- **Correct Pattern/Solution:**
  ```python
  # backend/services/activity/capacity.py — ตรรกะบริสุทธิ์ตัวเดียวที่ทุกทางเรียก
  SEATED_STATUSES: Tuple[str, ...] = ("confirmed", "attended")   # "นั่งได้" ≠ "confirmed" เท่านั้น

  def plan_seats(requested, capacity, seated, next_queue):
      # capacity is None → ไม่จำกัด · เต็ม → ("waitlisted", next_queue++)
      ...
  ```
  ```python
  # ล็อก "แถวกิจกรรม" 1 แถวเป็นจุดนับ-แล้ว-แทรก (ไม่ใช่ล็อก activity_participants ทั้งตาราง)
  row = await conn.fetchrow(
      "SELECT room_id, capacity FROM activities WHERE id = $1 AND deleted_at IS NULL FOR UPDATE", activity_id)
  capacity = row["capacity"]
  counts = await cls._capacity_counts(conn, activity_id)      # SELECT … COUNT(*) FILTER (WHERE …)
  resolved, queue = plan_seats([status], capacity, counts["seated"], counts["max_queue"] + 1)[0]
  ```
  ```python
  # คืนที่นั่ง = เลื่อนคิว "ใน transaction เดียวกัน" + แจ้งเตือน + audit — ไม่แยกงานเบื้องหลัง
  if old["status"] in SEATED_STATUSES:            # ยกเลิก/ลบ/ย้ายลงคิว
      promoted = await cls._free_seats_after_removal(conn, …, freed_slots=1)
  ```
  - **`attended` คือข้อเท็จจริงที่เกิดแล้ว** — อยู่ในชุด "นั่งได้" แต่ **ห้ามถูกเด้งลงคิว** ตอนเกินความจุ (demote เฉพาะ `confirmed` และเลือกใหม่สุดก่อน)
  - **`updated_at`/คิวต้องถูกเขียนใน revive path ด้วย:** `UNIQUE (activity_id, student_id)` เป็น **full unique** (ไม่ได้กรอง `deleted_at`) ⇒ แถว soft-delete ยังกินคีย์ การเพิ่มคนเก่ากลับมาเป็นการ `UPDATE … SET deleted_at = NULL` ⇒ ถ้าไม่ใส่ `queue_position` ในคำสั่งนั้น คนที่กลับมาจะได้เลขคิวเก่าค้างโดยไม่มีใครรู้
  - **`_build_activity_response` ต้องมี fallback:** ลิสต์กิจกรรม **ไม่โหลดผู้เข้าร่วม** ⇒ ถ้าคำนวณ `confirmed_count` จาก `len(participants)` เฉย ๆ ตัวเลขจะเป็น 0 ทั้งที่ห้องเต็ม · ให้ใช้ `COUNT(*) FILTER` ใน SQL ของลิสต์แล้ว fallback เมื่อ `participants == []`
  - **เพิ่มความจุ = ต้องเลื่อนคิวทันที** (ไม่ใช่รอคนยกเลิก) และ **`capacity` DTO สองความหมาย:** ตอน PATCH ส่ง `0` = "ยกเลิกเพดาน" (เพราะ `None` ที่ส่งมาตรง ๆ ถูก `exclude_unset`/`clean` ตัดทิ้ง) · ตอน POST ไม่ส่ง = ไม่จำกัด
  - **`_promote_waitlist(capacity=None)` เดิมหมายถึง "ไปล็อกแถวเอง"** — พอต้องรองรับ "ไม่จำกัดความจุ = เลื่อนทั้งคิว" ความหมายชนกัน ⇒ แยกธง `lock=True/False` ชัด ๆ ดีกว่าเดาจากค่า `None`
  - **ความจุที่ตั้งต่ำกว่าคนที่ยืนยันแล้ว = 400 ไม่ใช่การเด้งคนออกเงียบ ๆ** — ระบบไม่รู้ว่าคนไหนควรไป ผู้ดูแลต้องเลือกเอง
  - ระบบนี้ **ไม่มีการลงทะเบียนเอง** ⇒ คิวเกิดจาก "ผู้ดูแลเพิ่มเกินความจุ" และไม่ต้องมี endpoint ให้ผู้เรียนกด join
- **Rule:** (1) 🔴 สถานะที่ "กินที่นั่ง" ต้องประกาศครั้งเดียว (`SEATED_STATUSES`) ทุกที่อ้างค่านั้น (2) 🔴 การนับ+จองต้องอยู่ใน transaction ที่ถือ `FOR UPDATE` บนแถวแม่ (3) 🔴 ทุกทางที่ปล่อยที่นั่ง (ลบ/ยกเลิก/ลดจำนวน/แทนที่ทั้งชุด) ต้องผ่านฟังก์ชันเลื่อนคิวตัวเดียว (4) ⚠️ ฟิลด์ตัวเลขที่ API คืน ต้องพิสูจน์ว่า query ที่ให้ค่านั้นรันจริงในเส้นทางนั้น (ลิสต์ vs รายละเอียด)
- **Tests:** `backend/tests/test_activity_capacity.py` (22 ตัว: `plan_seats` 4 · สร้าง/batch/เพิ่มทีละคนเกินความจุ · ลบ/ยกเลิก/`attended` · แทนที่ทั้งชุดแล้ว demote ใหม่สุด · PATCH เพิ่ม/ลด/`0` · ลิสต์และรายละเอียดคืนตัวเลขถูก · HTTP 400 · **concurrency 5 คำขอพร้อมกันเข้าความจุ 2 → นั่ง 2 คิว 1..3 ไม่ซ้ำ**)
- **Date Added:** 2026-11-01

### 🎟️ เช็คอินด้วย QR: บัตรต้องผูกกับกิจกรรม และเวลาเช็คอินต้องเดินคู่กับสถานะทุกทาง
- **Context/Problem:** P4.2 เพิ่ม `POST /activities/{id}/checkin/qr` (สแกนบัตรหรือส่ง `participant_id`) ให้ทีมงานหน้างานกดยืนยันว่า "มาแล้ว" — ต้องตอบได้ว่า **เมื่อไร** และ **ใครกด** (`activity_participants.checked_in_at` / `checked_in_by`) เพราะก่อนหน้านี้มีแต่ `status='attended'` ที่ตอบย้อนหลังไม่ได้เลย
- **Root Cause:** สถานะ `attended` ถูกตั้งได้จาก **3 ทาง** (QR · PATCH ผู้เข้าร่วม · batch update) ถ้าเติมเวลาเฉพาะทาง QR รายงานจะได้ "มาแล้วแต่ไม่มีเวลา" แบบสุ่ม และถ้าบัตรผูกแค่ `participant_id` ใครแก้ตัวเลขก็สแกนข้ามกิจกรรม/ข้ามห้องได้
- **Correct Pattern/Solution:**
  ```python
  # backend/services/activity/qr.py — บัตร = ข้อมูล + ลายเซ็นที่ผูกทั้ง "กิจกรรม" และ "คน"
  PREFIX = "CLS-EVT1"
  key = sha256(f"cls-activity-qr:v1:{settings.SECRET_KEY}".encode()).digest()  # แยกโดเมน ไม่ต้องมี env ใหม่
  sig = hmac.new(key, f"{activity_id}:{participant_id}".encode(), sha256).hexdigest()
  token = f"{PREFIX}:{activity_id}:{participant_id}:{sig}"
  ok   = hmac.compare_digest(sig_from_token, expected_sig)                     # ไม่ใช่ ==
  ```
  ```python
  # สแกนซ้ำ = สำเร็จ (200) ไม่ใช่ error · ไม่ทับเวลาครั้งแรก
  if participant["status"] == "attended":
      return {..., "already_checked_in": True}
  UPDATE activity_participants
     SET status = 'attended', queue_position = NULL,
         checked_in_at = COALESCE(checked_in_at, CURRENT_TIMESTAMP),
         checked_in_by = $2, updated_at = CURRENT_TIMESTAMP
  ```
  ```python
  # PATCH ผู้เข้าร่วม / batch — เติม/ล้างเวลาในคำสั่งเดียวกับที่เปลี่ยน status
  #   ${len(values) + 1} ← ต้องใช้ placeholder สำหรับ user_name ห้าม f-string ชื่อลง SQL
  if new_status == "attended":
      set_clauses += ["checked_in_at = COALESCE(checked_in_at, CURRENT_TIMESTAMP)", f"checked_in_by = ${n}"]
  elif old_status == "attended":
      set_clauses += ["checked_in_at = NULL", "checked_in_by = NULL"]
  ```
  - **ไม่มี CHECK (attended) ⟺ (checked_in_at IS NOT NULL)** — แถว `attended` ยุคก่อน P4.2 ไม่มีเวลาจริง `ADD CONSTRAINT` ต้องสแกนทั้งตารางใต้ ACCESS EXCLUSIVE และถ้าจะให้ผ่านต้อง **แต่งเวลา** ⇒ ประกาศกติกาใน service แทน: `checked_in_at` = เวลาของการเช็คอินที่บันทึกเวลาได้จริง; แถวเก่า NULL โดยเจตนา
  - **ไม่มีวันหมดอายุของบัตร** เพราะบัตรอาจพิมพ์ติดป้ายชื่อ — แลกด้วยการออกบัตรต้องมี `MANAGE_ACTIVITIES` และทุกสแกนบันทึกว่าใครกด (บัตรที่หลุดต้องใช้ผ่านบัญชีทีมงาน) · **หมุน `SECRET_KEY` = บัตรที่พิมพ์ไว้ทั้งหมดใช้ไม่ได้**
  - **คิวสำรองสแกนได้เฉพาะเมื่อมีที่นั่งจริง** — ไม่งั้น 400 "กิจกรรมเต็ม" (ไม่ใช่แอบเกินเพดาน) · การเช็คอินของคนในคิว **ไม่ทำให้ที่ว่างเพิ่ม** ⇒ ไม่เรียกเลื่อนคิว
  - **คำขอที่ไม่มีทั้ง token และ participant_id = 422 ที่ schema** (`model_validator`) ไม่ใช่ปล่อยลงไปถึง service
  - ใช้พาธ `checkin` (เอกพจน์) แยกจาก `checkins` (แผ่นเช็คชื่อเดิม) — ตัวหลังคือการเช็คชื่อออฟไลน์บนกระดาษ ยังอยู่ครบ
- **Rule:** (1) 🔴 ฟิลด์ที่ต้อง "เดินคู่กับสถานะ" (เวลา/ผู้กด) ต้องถูกเขียนใน **ทุก** เส้นทางที่เปลี่ยนสถานะนั้น — เขียน helper ไม่ได้ก็ต้องมีเทสต์ยืนยันทีละทาง (2) 🔴 token ที่ผูกกับ entity ต้องตรวจทั้งค่าใน token และ entity ที่ URL ชี้มา (3) 🔴 สแกนซ้ำต้อง idempotent และคืน 200 + flag ไม่ใช่ 4xx (4) ⚠️ อย่าเพิ่ม CHECK constraint ที่ทำให้ต้องเดาข้อมูลย้อนหลัง
- **Tests:** `backend/tests/test_activity_qr_checkin.py` (24 ตัว: roundtrip · token กิจกรรมอื่น/แก้ลายเซ็น/รูปแบบผิด · ออกบัตรข้าม `cancelled` · สแกนครั้งแรกบันทึกเวลา+ผู้กด+audit · **สแกนซ้ำ 200 `already_checked_in` แถวเดียว เวลาเดิม** · สแกนด้วย `participant_id` · `cancelled` 400 · คิวสำรองมีที่นั่ง/เต็ม · PATCH attended เติมและย้อนกลับล้าง · batch เติม · HTTP 200/400/404/422)
- **Date Added:** 2026-11-01

### 🔗 ลิงก์แชร์: route สาธารณะต้องแยก router และ `null` ที่ถูกกรองทิ้งคือจุดตายของ PATCH
- **Context/Problem:** P4.3 ให้แต่ละกิจกรรมมีลิงก์แชร์ที่ส่งให้ผู้ปกครอง/นักเรียนเปิดดูได้โดยไม่ต้องล็อกอิน พร้อมเพิ่ม `category` และ `registration_deadline` ที่ต้อง "ล้างค่าได้" — สองเรื่องนี้พังคนละแบบ: ลิงก์สาธารณะพังเพราะไปวางใต้ `/api/classroom` ที่ทุก route บังคับ login, และการล้างค่าใน PATCH พังเงียบเพราะโค้ดเดิมกรอง `None` ทิ้งก่อนถึงชั้น SQL
- **Root Cause:**
  - route ภายใต้ `/api/classroom` ต้องมีทั้ง `get_current_user` และ `target_id` (room/server) — คนที่เปิดลิงก์ไม่มีทั้งสองอย่าง และ `test_route_auth_audit` จะแดงทันทีถ้าไปใส่ `Depends(None)` ให้ผ่าน
  - `clean = {k: v for k, v in update_data.items() if v is not None}` — บรรทัดนี้ตัดเจตนา "ส่ง null มาล้างค่า" ออกไปโดยไม่มีใครเห็น ⇒ `{"category": null}` กลายเป็น "ไม่ส่ง" และค่าจริงยังอยู่
  - การตรวจกติกาข้ามฟิลด์ (`registration_deadline <= activity_date`) ถ้าเทียบกับค่าใน DB อย่างเดียว จะปฏิเสธคำขอที่ **ย้ายทั้งสองวันพร้อมกันอย่างถูกต้อง**
- **Correct Pattern/Solution:**
  ```python
  # main.py — namespace ของตัวเอง + ไม่มี auth dependency โดยเจตนา
  app.include_router(shared_activity_router.router, prefix="/api/shared", tags=["Shared"])
  ```
  ```python
  # tests/test_route_auth_audit.py — public route ต้องมีเหตุผลใน allowlist ไม่ใช่ "ลืมใส่ auth"
  ("GET", "/api/shared/activity/{token}"): "ผู้เปิดคือผู้ปกครองที่ไม่มีบัญชี … ตอบเฉพาะข้อมูลงาน ไม่มี PII",
  ```
  ```python
  # activities.py — null คือคำสั่งล้างสำหรับฟิลด์ที่ "ไม่มีค่าใช้การได้"
  for nullable_key in ("category", "registration_deadline"):
      if nullable_key in update_data and update_data[nullable_key] is None:
          clean[nullable_key] = None
  # …แล้วตรวจกติกากับ "ค่าหลังแก้" ไม่ใช่ค่าเดิม
  validate_registration_deadline(fields["registration_deadline"],
                                 fields.get("activity_date", old["activity_date"]))
  ```
  - **โทเคนแชร์เก็บใน DB ไม่ใช่ HMAC stateless** (ต่างจากบัตร QR ใน P4.2) เพราะต้อง *เพิกถอนได้รายใบ*: `share_token = NULL` = ลิงก์ตายทันที · partial unique index `WHERE share_token IS NOT NULL` กันโทเคนชนกันข้ามห้อง
  - **`POST /share` ต้อง idempotent** (คืนลิงก์เดิม) และมี `rotate: true` เป็นทางเดียวที่ทำให้ลิงก์เก่าตาย — ถ้าออกใหม่ทุกครั้ง ผู้ใช้กดแชร์ซ้ำจะฆ่าลิงก์ที่ส่งไปแล้วโดยไม่รู้ตัว
  - **หน้าสาธารณะห้ามมี PII** — คืนแค่ตัวเลข (`confirmed_count` / `waitlisted_count` / `seats_left`) ไม่มีชื่อผู้เข้าร่วม และ `Cache-Control: no-store` เพราะเพิกถอนได้ทุกเมื่อ
  - **อย่าเขียนโทเคนลง `audit_logs`** — audit เก็บ `has_share_link` / `rotated` เท่านั้น (ผู้ที่อ่าน audit ได้ต้องไม่เห็นความลับของคนอื่น)
  - **`has_share_link` เป็น boolean ที่ SQL คำนวณ** (`(share_token IS NOT NULL)`) — อย่าเลือก `share_token` ออกมาทั้งคอลัมน์แล้วหวังว่า Pydantic จะกรอง เพราะ `_build_activity_response` ส่ง dict ดิบต่อ
- **Rule:** (1) 🔴 route ที่ไม่ต้อง auth ต้องอยู่ namespace แยก + มีเหตุผลใน `PUBLIC_ROUTES` และเทสต์ count ถูกปรับพร้อมคอมเมนต์ (2) 🔴 ฟิลด์ที่ส่ง `null` เพื่อล้างค่าได้ ต้องมีบรรทัด pass-through ชัด ๆ และประกาศว่าฟิลด์ไหนใช้ `null` ฟิลด์ไหนใช้ `0` (3) 🔴 ตรวจกติกาข้ามฟิลด์กับ "สถานะหลังแก้" (4) ⚠️ ความลับที่เพิกถอนได้ เก็บใน DB; ความลับที่ไม่ต้องเพิกถอนจึงใช้ HMAC
- **Tests:** `backend/tests/test_activity_meta.py` (37 ร่วมกับ route audit: หมวด normalize/ปฏิเสธค่าที่ไม่รู้จัก · deadline หลังวันจัด 400 · เท่ากันผ่าน · PATCH ตั้ง/ล้างด้วย `""` และ `null` · ย้ายสองวันพร้อมกัน · กรองลิสต์ด้วยหมวด · ออกลิงก์ซ้ำได้อันเดิม · rotate ทำให้ลิงก์เก่า 404 · เพิกถอน · ต้องมี MANAGE_ACTIVITIES · **โทเคนไม่โผล่ใน `audit_logs`** · หน้าสาธารณะไม่มีกุญแจ PII · `is_registration_open` 5 กรณี · HTTP public 200/404 + `no-store`)
- **Date Added:** 2026-11-01

### 🌐 หน้าสาธารณะนอก MainLayout: guard มีสองรายการ และ `build` จับ template error ที่ `type-check` มองไม่เห็น
- **Context/Problem:** P4.4 เพิ่มหน้า `/share/activity/:token` ที่ผู้ปกครองเปิดได้โดยไม่ล็อกอิน — route ประกาศ `requiresAuth: false` แล้วแต่ผู้ใช้ที่ล็อกอินอยู่แต่ **ยังไม่เลือกห้อง** กลับถูกเด้งไป `/lobby`, และบัญชีที่ยังไม่กรอกโปรไฟล์ถูกเด้งไป `/onboarding` ทั้งที่ควรเปิดลิงก์ได้
- **Root Cause:**
  - `router/index.ts` มี **สองรายการที่ต้องแก้แยกกัน**: `isRoomlessGlobal` (ข้ามการบังคับ onboard) และ `isGlobalRoute` (ข้ามการบังคับเลือกห้อง) — เติมที่เดียวแล้วยังพังอีกจุด
  - `routes.spec.ts` ถือว่า **ทุก named route ระดับบนสุดที่ไม่ใช่รายการยกเว้น = หน้าในแอป** ⇒ ต้องมี `navTab` ในชุด `home|students|tasks|finance|more` หน้าสาธารณะที่ไม่มีแท็บล่างจึงพังเทสต์ทันที (ถูกต้องแล้ว — ให้เติมชื่อลงรายการยกเว้นพร้อมเหตุผล)
  - template expression หลายประโยคต้องคั่นด้วย `;` — `vue-tsc` ผ่านแต่ `vite build` ตก (`Unexpected token, expected ","`) เพราะตัว compile template คนละตัวกัน
- **Correct Pattern/Solution:**
  ```ts
  // router/index.ts — เติม "/share/" ให้ครบทั้งสองรายการ
  const isRoomlessGlobal = … || to.path.startsWith('/share/') || isNotFound;
  const isGlobalRoute   = … || to.path.startsWith('/share/') || isNotFound;
  ```
  ```vue
  <!-- ✅ หลายประโยคใน template ต้องมี ; -->
  @click="filter = 'all'; categoryFilter = 'all';"
  ```
  - หน้าสาธารณะวาง **ก่อน** catch-all `/:pathMatch(.*)*` เสมอ ไม่งั้นจะถูกตีเป็น 404
  - `title` ของหน้าใช้ `routeTitles` (กติกาเดิม) — ห้ามพิมพ์ข้อความใน route
  - ใช้ helper บริสุทธิ์ที่รับ `todayIso` เป็นพารามิเตอร์สำหรับป้ายเวลา (`utils/activityDeadline.ts`) — **ห้ามเรียก `new Date()` ในฟังก์ชันที่ต้องการเทสต์** ไม่งั้นเทสต์ผ่านวันนี้แล้วตกพรุ่งนี้
- **Rule:** (1) 🔴 เพิ่ม route ที่ไม่ต้องล็อกอิน = แก้ guard **ทั้งสองรายการ** + เทสต์ router (2) 🔴 ตรวจ template ด้วย `npm run build` ก่อน push เสมอ — `type-check` ไม่ใช่ด่านเดียวกัน (3) ⚠️ ป้ายที่ขึ้นทุกการ์ด = ป้ายที่ไม่มีความหมาย: แสดง "ใกล้ปิดรับ" เฉพาะ ≤7 วันหรือเลยกำหนด
- **Tests:** `frontend/src/utils/__tests__/activityDeadline.spec.ts` (7 · none/closed/soon/open · ขอบเขต 7 วัน · ข้อความป้าย · ข้ามเดือน/ปี) · `src/router/__tests__/routes.spec.ts` (ยกเว้น `shared-activity` พร้อมเหตุผล)
- **Date Added:** 2026-11-01

### 🗓️ ปีการศึกษา/เทอมสำหรับกรองสถิติ: `window` เป็นคำสงวน และ `date AT TIME ZONE` ต้อง cast ก่อน

- **Context/Problem:** P5 เพิ่ม `academic_years`/`academic_terms` และให้ `/me/stats?year_id=&term_id=` กรอง "ตามวันที่ของเหตุการณ์" (ใบเสร็จ `COALESCE(event_at, issued_at)`, กิจกรรม `activity_date`) ตัวเลขบนหน้าจอเดิมดูถูกทุกช่อง แต่เทสต์ที่ยิง HTTP จริงเจอ error SQL สองแบบที่ mock ไม่มีทางเห็น
- **Root Cause:**
  1. **`WINDOW` เป็นคำสงวนของ PostgreSQL** (WINDOW clause ของ `SELECT`) ⇒ `WITH window AS (SELECT ...)` ล้มด้วย `asyncpg.exceptions.PostgresSyntaxError: syntax error at or near "window"` ทั้งที่หน้าตาอ่านรู้เรื่อง ⇒ เปลี่ยนชื่อ CTE เป็น `win` **แล้วเขียนคอมเมนต์กันคนเปลี่ยนกลับ**
  2. **`date AT TIME ZONE 'Asia/Bangkok'` ไม่ได้แปลว่า "เที่ยงคืนเวลาไทย"** — Postgres แปลง `date` → `timestamptz` ด้วย **TimeZone ของ session** ก่อน (`DATE '2026-11-01'` → `2026-11-01 00:00+00` เมื่อ session เป็น UTC) แล้วค่อยแปลงเป็นเวลาท้องถิ่น ⇒ ได้ `2026-11-01 07:00` ไม่ใช่เที่ยงคืน ⇒ ขอบเขตล่างเลื่อนไป 7 ชั่วโมงแบบเงียบ ๆ **เทสต์ขอบเขตจับได้**: ใบเสร็จที่จ่าย `00:30` ของวันถัดไปหลุดเข้ามาในเทอมก่อนหน้า (`assert 1099.0 == 100.0`)
- **Correct Pattern/Solution:**
  ```sql
  -- ✅ อ่าน "วันตามปฏิทินไทย" เป็นจุดเวลาสัมบูรณ์
  WHERE COALESCE(R.event_at, R.issued_at)
            >= ((W.date_from)::timestamp AT TIME ZONE 'Asia/Bangkok')
    AND COALESCE(R.event_at, R.issued_at)
            <  (((W.date_to) + 1)::timestamp AT TIME ZONE 'Asia/Bangkok')  -- end_date รวมวันสุดท้าย
  ```
  - `(d::timestamp) AT TIME ZONE 'Asia/Bangkok'` = "เวลานาฬิกาที่ Bangkok ขณะนั้น" ⇒ ได้ `timestamptz` ตรงกับที่ผู้ใช้กรอก ไม่ขึ้นกับ session TZ · สำนวนนี้มีอยู่แล้วใน `services/finance/receipts.py` และ `services/finance/budgets.py` — เวลาจะเขียน query ช่วงวันที่ใหม่ ให้ลอกจากที่นั่น
  - ช่วงเทอม/ปีคือ `start_date` ถึง `end_date` **แบบรวมวันสุดท้าย** ⇒ ใช้ `< (end_date + 1)` ไม่ใช่ `<= end_date`
  - **ไม่มีปีปัจจุบัน = ไม่กรอง** (`date_from`/`date_to` = NULL, `term: null`) ห้ามเดาเป็นปีแรก/ปีล่าสุด — ห้องใหม่ที่ยังไม่ตั้งปฏิทินต้องได้ตัวเลขทั้งก้อน ไม่ใช่ 0
  - `year_id` อย่างเดียว = "ทั้งปี" (ไม่ต้องส่ง `term_id`); ส่งทั้งคู่แต่เทอมไม่ได้อยู่ในปีนั้น = `ValidationError` 400 ไม่ใช่เงียบ ๆ ใช้เทอมนั้น
  - ฝั่งหน้า: โหมด "อัตโนมัติ" คือ **ไม่ส่งพารามิเตอร์เลย** — ส่ง `0`/`undefined` แทนได้ 404 หรือกลายเป็น "กรองด้วยปี id 0" · `PUT /academic/current` ต้องส่ง `year_id: null` จริงเพื่อ "ปลด" (null ≠ ไม่ส่งฟิลด์)
- **Rule:** (1) 🔴 อย่าตั้งชื่อ CTE/คอลัมน์ว่า `window`, `user`, `order`, `group`, `all` — เป็นคำสงวน และ error ที่ได้ไม่บอกใบ้ว่ามาจากชื่อ (2) 🔴 เปรียบเทียบ `timestamptz` กับวันตามปฏิทิน ต้อง cast เป็น `::timestamp` ก่อน `AT TIME ZONE` เสมอ (3) 🔴 ตรรกะวัน/เทอมต้องมีเทสต์ขอบเขตปลายวัน (23:59 ไทยเข้า / 00:00 ของวันถัดไปไม่เข้า) เพราะนี่คือจุดที่ timezone พังเงียบ
- **Tests:** `backend/tests/test_academic_periods.py` (28 — CRUD · สมาชิกอ่านได้แต่เขียนไม่ได้ · คนนอกห้อง 403 · ซ้ำ/ช่วงกลับด้าน/ค.ศ. ถูกปฏิเสธพร้อมใบ้ +543 · เทอมทับกัน/หลุดจากปี/ชื่อซ้ำ · มีปีปัจจุบันปีเดียว · ลบปี soft-delete เทอมและปลด current · `set_current` เทอมต้องอยู่ในปี · **สถิติ bounds ด้วยเวลาไทย** · ไม่มีปีปัจจุบัน = 42.0 ทั้งหมด · ค่าเริ่มต้นใช้ปีปัจจุบัน · audit ทุกการเขียน) · `frontend/src/services/__tests__/academic.spec.ts` (10 — path/method/body ครบ รวม `year_id: null` และ "ไม่ส่งตัวกรองเลย")
- **Date Added:** 2026-11-01

### 🧾 audit_logs มีคอลัมน์ `ip_address`/`user_agent` ครบแต่ไม่มีโค้ดเขียน — และกับดัก TestClient ตัวที่สอง

- **Context/Problem:** P6.1 ต้องให้ audit บอกได้ว่า "บันทึกนี้มาจากเครื่อง/เบราว์เซอร์ไหน" ไม่ใช่แค่ `user_id:N` ตรวจโค้ดกลับพบว่า `audit_logs` มีคอลัมน์ `ip_address VARCHAR(45)` และ `user_agent TEXT` **ตั้งแต่ต้น แต่ `grep ip_address backend/` เจอแค่ที่นิยามใน `core/logger.py`** — ไม่มีผู้เรียกส่งค่ามาเลยสักจุด (277 จุดใน 40+ ไฟล์) และ `INSERT` ก็ไม่ระบุคอลัมน์ `user_agent` ด้วยซ้ำ
- **Root Cause:**
  1. คอลัมน์มีอยู่ ≠ ถูกใช้ — **สคีมาที่ "รอไว้ก่อน" จะไม่มีวันถูกเติมเอง** ต้องมีเทสต์ที่ยืนยันค่าในแถวจริง (อ่าน audit_logs แล้ว assert) ไม่ใช่แค่เทสต์ว่า INSERT ไม่ error
  2. `request.client.host` ตอนอยู่หลัง Traefik คือ IP ของ proxy (ทุกคนเท่ากัน) และ header ที่ proxy เติมให้ (`X-Forwarded-For`, `CF-Connecting-IP`) **client ปลอมได้ถ้ายิงข้าม proxy**
  3. `TestClient(app)` ที่สร้างตัวที่สองในเทสต์เดียวกันไปสร้าง **event loop ใหม่** ⇒ `asyncpg` pool ที่ผูกกับ loop ของ fixture พังด้วย `Future ... attached to a different loop` / `another operation is in progress` (ไม่ใช่ error ที่บอกสาเหตุจริงเลย)
- **Correct Pattern/Solution:**
  ```python
  # 1) ตั้ง context ครั้งเดียวต่อ request แล้วให้ AuditLogger อ่าน fallback เอง
  #    ⇒ ไม่ต้องแก้ผู้เรียก 277 จุด (ค่าที่ผู้เรียกส่งมาชนะเสมอ)
  @app.middleware("http")
  async def bind_request_audit_context(request: Request, call_next):
      token = set_request_audit_context(build_request_audit_context(
          peer_ip=request.client.host if request.client else None,
          headers=request.headers, method=request.method,
          path=request.url.path, trusted_hops=settings.TRUSTED_PROXY_HOPS))
      try:
          return await call_next(request)
      finally:
          reset_request_audit_context(token)     # 🔴 reset เสมอ ไม่งั้นค่าค้างข้ามคำขอ

  # 2) ค่าเริ่มต้นของ TRUSTED_PROXY_HOPS ต้องเป็น 0 (ไม่เชื่อ header เลย)
  #    XFF อ่านจาก "ขวา" เท่านั้น: entries[len(entries) - trusted_hops]
  #    (entry ซ้ายสุด = ของที่ client เขียนมาเองได้ทั้งหมด)
  #    CF-Connecting-IP ใช้ได้เฉพาะ trusted_hops >= 2 (CF + Traefik)

  # 3) TestClient ตัวที่สอง: ยืม portal ของตัวที่ lifespan เปิดอยู่
  borrowed = TestClient(app, client=("203.0.113.9", 43210))   # กำหนด TCP peer
  borrowed.portal = running_client.portal                     # loop เดียวกัน
  ```
  - audit endpoint: **ตัด query string** และแทน segment ที่ยาว ≥ 20 (`share token`) ด้วย `{token}` — audit_logs เป็นตารางที่คนอ่านได้กว้างกว่าข้อมูลจริง ไม่ควรกลายเป็นที่เก็บโทเคน
  - `User-Agent` เป็นข้อความที่ผู้ใช้ควบคุม ⇒ ตัดที่ 512 ตัวอักษรก่อนลง DB
- **Rule:** (1) 🔴 คอลัมน์ obs/audit ที่เพิ่มแล้ว **ต้องมีเทสต์ที่อ่านค่าจาก DB** ไม่งั้น "มีคอลัมน์" คือทั้งหมดที่ทำได้ (2) 🔴 `TRUSTED_PROXY_HOPS` ค่าเริ่มต้น 0 และห้ามใส่ `:-2` เป็น fallback ใน compose — ลืมตั้งควรได้ "ไม่มี IP" ไม่ใช่ "IP ปลอมที่ดูน่าเชื่อถือ" (3) 🔴 header ที่เป็นข้อความอิสระ ต้องผ่าน `ipaddress.ip_address()` ก่อนเก็บ
- **Tests:** `backend/tests/test_audit_request_context.py` (23 — resolve ของ 10 เคส spoof/1–2 hops/IPv6+port/header ตัวพิมพ์ใหญ่ · query string ถูกตัด · token ถูก mask · UA ถูกตัดที่ 512 · ยิง HTTP จริงแล้วอ่าน `ip_address`/`user_agent`/`endpoint_or_command` จาก DB · context ถูก reset หลังคำขอ · ค่าที่ผู้เรียกส่งมาชนะ context)
- **Date Added:** 2026-11-01

### 🔍 หน้าดู audit_logs: OFFSET ใช้กับตารางที่โตตลอดเวลาไม่ได้ และ "สิทธิ์ใหม่" ไม่ถึงคนที่มีบทบาทอยู่แล้ว

- **Context/Problem:** P6.2 เพิ่มหน้าดูบันทึกกิจกรรมให้ประธาน/รอง/เลขา ตรวจย้อนว่าใครทำอะไร ทำตามแผนง่าย ๆ คือ "เพิ่ม `VIEW_AUDIT_LOGS` ใน `roles.json` แล้วเขียน query `LIMIT/OFFSET`" — ทั้งสองอย่างคือกับดักที่ทำให้ฟีเจอร์ดูเสร็จแต่ใช้งานจริงไม่ได้
- **Root Cause:**
  1. **`students.permissions` เป็น snapshot** ที่ถูกเขียนตอนมอบหมายบทบาท ⇒ การเพิ่มสิทธิ์ใน `config/roles.json` / `AVAILABLE_PERMISSIONS` มีผลกับ **การมอบหมายครั้งหน้าเท่านั้น** สมาชิกที่มีบทบาทอยู่แล้วยังได้ 403 ทั้งที่ UI แสดงสิทธิ์ใหม่แล้ว
  2. `audit_logs` มีแถวใหม่แทรกหัวตารางตลอดเวลา ⇒ `OFFSET 40` ของหน้าถัดไปไม่ใช่แถวเดิม (เห็นซ้ำ/ข้าม) และถ้าเรียงด้วย `created_at` เดียว แถวที่เขียนใน transaction เดียวกัน (เวลาเท่ากัน) จะถูกตัดหายเป็นช่วง ๆ
  3. หน้าดูที่เขียน audit ของ "การดู" **ทุกครั้งที่เรียก** จะพองตารางที่กำลังอ่านอยู่ (เลื่อน 50 หน้า = 50 แถวของตัวเองปนในรายการ)
  4. ตัวกรองที่ส่งค่าว่าง (`service_name=''`) ผ่าน `($n::text IS NULL OR service_name = $n)` **ไม่ใช่ "ไม่กรอง"** — มันคือ "กรองหาค่าว่าง" ⇒ ได้หน้าว่างที่ดูเหมือน "ไม่มีบันทึก"
  5. `permissions` ที่ asyncpg คืนมาเป็น **สตริง** (ไม่มี jsonb codec) ⇒ เทสต์ backfill ที่ assert กับ list จะพัง/หลอก
- **Correct Pattern/Solution:**
  ```python
  # 1) migration additive: เติมสิทธิ์ให้บทบาทเดิม (ไม่แก้ roles.json ของเก่า)
  UPDATE students SET permissions = COALESCE(permissions, '[]'::jsonb) || '["VIEW_AUDIT_LOGS"]'::jsonb
   WHERE deleted_at IS NULL AND class_role IN ('president','vice_president','secretary')
     AND NOT COALESCE(permissions, '[]'::jsonb) ? 'VIEW_AUDIT_LOGS'   -- idempotent

  # 2) keyset 2 คีย์ + index ที่รองรับ
  CREATE INDEX IF NOT EXISTS idx_audit_logs_room_created
      ON audit_logs (room_id, created_at DESC, id DESC);
  ... WHERE room_id = $1 AND ($8::timestamptz IS NULL OR (created_at, id) < ($8, $9))
  ORDER BY created_at DESC, id DESC LIMIT $10        -- ขอ limit+1 เพื่อรู้ has_more

  # 3) cursor ทึบ: base64("<iso>|<uuid>") — ถอดไม่ได้ = ValidationError (400) ไม่ใช่ 500
  # 4) เขียนแถว VIEW เฉพาะเมื่อ cursor is None (= เปิดหน้า/กรองใหม่) หลังอ่านข้อมูลเสร็จ
  ```
  - ฝั่งหน้า: `cleanFilters()` ตัดคีย์ว่างออก **ก่อน** สร้าง query — และ `resetAndLoad()` ทุกครั้งที่เปลี่ยนตัวกรอง (ทิ้ง cursor เสมอ)
  - `EditStudent.vue` มี `AVAILABLE_PERMISSIONS` **สำเนาของตัวเอง** — เพิ่มสิทธิ์ฝั่ง backend แล้วลืมที่นี่ = มอบสิทธิ์ผ่าน UI ไม่ได้ (พบว่าขาด 3 ตัว: `HARD_DELETE_STUDENTS`, `MANAGE_ACTIVITIES`, `VIEW_AUDIT_LOGS`)
- **Rule:** (1) 🔴 เพิ่มสิทธิ์ใหม่ = 3 ที่พร้อมกัน: `core/rbac.py::AVAILABLE_PERMISSIONS` + `config/roles.json` + **migration เติมให้ของเดิม** (2) 🔴 รายการที่โตตลอดเวลาใช้ keyset `(sort_key, tiebreaker)` ไม่ใช่ OFFSET และ tiebreaker ต้องอยู่ใน index ด้วย (3) 🔴 ตัวกรองฝั่งหน้า ห้ามส่งสตริงว่าง (4) 🔴 หน้าดูข้อมูลไม่ควรเขียนแถว audit ของทุกหน้า — หน้าแรกพอ
- **Tests:** `backend/tests/test_audit_logs_api.py` (15 — แยกห้อง · 403 · admin bypass · เดินครบทุกหน้าไม่มีซ้ำ · แถวใหม่แทรกหัวไม่ทำให้หน้าถัดไปทับ · 422 ของ limit · service/action/คำค้น + `%` เป็นอักษรจริง · ขอบเขตวันไทย · cursor เสีย 400 · VIEW เขียนครั้งเดียว · options · migration เติมเฉพาะประธาน/รอง/เลขาและ idempotent) · `frontend/src/services/__tests__/audit.spec.ts` (5 — target_type · ตัดตัวกรองว่าง · cursor ตามเดิมเป๊ะ · `/options` · limit เป็นตัวเลข)
- **Date Added:** 2026-11-01

### 🚦 จำกัดความเร็วต้อง fail-open — และ `/health` ต้องไม่กลายเป็นสวิตช์ฆ่าตัวเอง

- **Context/Problem:** P6.3 เพิ่มการจำกัดความเร็วให้ endpoint ที่ไม่ต้องล็อกอิน (`/api/auth/*/login`, `/api/shared/activity/{token}`) และ endpoint ที่เดาโทเคนได้ (`POST .../checkin/qr`) พร้อมให้ `/health` รายงาน Redis และ heartbeat ของ push worker
- **Root Cause:**
  1. **การจำกัดความเร็วที่ผูกกับ Redis เป็น single point of failure** — ถ้าเลือก fail-closed (Redis ล่ม = ปฏิเสธทุกคำขอ) การที่ Redis ล่มหนึ่งครั้งจะทำให้ไม่มีใครล็อกอินได้เลย ซึ่งรุนแรงกว่าการถูกยิงถล่มชั่วคราว
  2. **`INCR` อย่างเดียวไม่พอ** — ถ้า `INCR` สร้าง key ในจังหวะที่ตัวก่อนหน้าหมดอายุพอดี key นั้นจะ **ไม่มี TTL** ⇒ ตัวนับค้างตลอดกาล ผู้ใช้ใช้ครบเพดานครั้งเดียวแล้วถูกบล็อกถาวร
  3. **`/health` ที่คืน 503 เพราะ Redis/worker** จะทำให้ Swarm ฆ่า backend ที่ให้บริการได้ดีทิ้งเป็นวงจร — ความเสียหายที่ใหญ่กว่าปัญหาเดิม (บทเรียน H9: 503 ต้องผูกกับ "ให้บริการไม่ได้" เท่านั้น)
  4. route `.../checkin/qr` มี **สอง method ที่ path เดียวกัน** (GET ออกบัตร, POST สแกน) ⇒ เทสต์ที่หา route ด้วย path อย่างเดียวจะไปตรวจ GET แล้วสรุปผิดว่า POST ยังไม่ได้ติด rate limit
  5. `TestClient` รัน lifespan ⇒ `app.state.redis` ถูกตั้งเป็น client จริงทุกครั้งที่เปิด fixture; เทสต์ที่ลืมคืนค่าเดิมจะทำให้เทสต์ถัดไปใช้ Redis ปลอมของคนก่อนหน้า
- **Correct Pattern/Solution:**
  ```python
  # 1) fail-open + เตือนครั้งเดียวต่อ scope (ไม่งั้น log ท่วมทุกคำขอล็อกอิน)
  try:
      allowed, _remaining, retry_after = await consume(redis, ...)
  except Exception:
      if scope not in _warned_scopes:
          _warned_scopes.add(scope); logger.warning("Redis ล่ม — ข้าม rate limit", exc_info=True)
      return                      # ผ่าน

  # 2) fixed window: SET NX EX ก่อน แล้ว INCR — TTL ต้องมีเสมอ
  created = await redis.set(key, 1, ex=window, nx=True)
  count = 1 if created else int(await redis.incr(key))
  ttl = int(await redis.ttl(key))
  if ttl < 0: await redis.expire(key, window); ttl = window      # กันตัวนับค้างถาวร
  if count > limit: raise HTTPException(429, headers={"Retry-After": str(max(1, ttl))})

  # 3) /health: DB = 503 เท่านั้น · Redis/worker = ข้อมูลประกอบ (ยัง 200)
  return {"status": "ok", "database": "connected", "redis": redis_status,
          "push_worker": {"last_beat_seconds_ago": worker_age}}
  ```
  - dependency: `dependencies=[rate_limit("auth_login")]` (นับตาม IP) · `rate_limit_per_user(...)` ต้องประกาศ **หลัง** `get_current_user`
  - test route lookup: `method in route.methods` — path เดียวกันมี GET+POST
  - FakeRedis ใน `tests/_fake_redis.py` (ขึ้นต้น `_` ⇒ pytest ไม่เก็บ) รองรับเฉพาะคำสั่งที่ใช้จริง; ถ้าโค้ดใช้คำสั่งใหม่จะ `AttributeError` แทนการแอบต่อ Redis จริง
- **Rule:** (1) 🔴 ชั้นลดโหลดต้อง fail-open; ชั้นยืนยันตัวตนเท่านั้นที่ fail-closed (2) 🔴 ตัวนับใน Redis ต้องมี TTL ทุกเส้นทาง — `INCR` เดี่ยว ๆ ไม่ใช่ (3) 🔴 `/health` เป็น 503 เฉพาะเมื่อ "ให้บริการไม่ได้จริง"; Redis/worker ที่ตายแค่ทำให้ฟีเจอร์ลดลง (4) 🔴 `RATE_LIMIT_ENABLED=false` เป็นทางปิดฉุกเฉิน — ไม่ต้องแก้โค้ด
- **Tests:** `backend/tests/test_rate_limit.py` (19 — เพดาน/remaining/ไม่ปนบัคเก็ต/TTL หายแล้วตั้งคืน · 429 + `Retry-After` ≥ 1 · นับตาม `user_id` · ปิดด้วย setting · Redis ล่ม = ผ่าน · route จริงมี dependency ครบทั้ง 4 (กรองตาม method) · ยิง app จริงแล้วเห็นตัวนับ · heartbeat: TTL/อายุ/นาฬิกาเพี้ยน/ไม่มี redis · `/health` ยัง 200 เมื่อ Redis ล่ม)
- **Date Added:** 2026-11-01

### 🛡️ nginx `add_header` ไม่ merge ระหว่างระดับ — security header หายเงียบเฉพาะ location ที่ตั้ง Cache-Control

- **Context/Problem:** P6.4 เพิ่ม security headers ของ frontend (nosniff · X-Frame-Options · Referrer-Policy · Permissions-Policy · CSP report-only) โดยเขียนครั้งเดียวที่ระดับ `server {}` ใน `frontend/nginx.default.conf` ซึ่งอ่านแล้วดูถูกต้อง — แต่จะไม่มีผลกับเกือบทุก response จริง
- **Root Cause:**
  1. **`add_header` ของ nginx สืบทอดแบบ all-or-nothing** — directive จะถูกสืบทอดก็ต่อเมื่อระดับลูก **ไม่มี** `add_header` ของตัวเองเลย ถ้า `location /assets/ { add_header Cache-Control …; }` มีแม้แต่บรรทัดเดียว **ทั้งชุดจาก `server {}` หายหมด** ⇒ หน้าหลักมี CSP แต่ JS/ฟอนต์ไม่มี และ `curl -I /` ที่คนใช้ตรวจก็เห็นครบ (ตรวจผิดจุดแล้วผ่าน)
  2. **`include` ไฟล์ที่ไม่ได้ COPY เข้า image = nginx start ไม่ขึ้น** (`open() "/etc/nginx/snippets/security-headers.conf" failed`) ⇒ crash-loop ตอน deploy ซึ่งแรงกว่าปัญหาที่จะแก้
  3. **คอมเมนต์ที่อธิบาย header ทำให้ด่านตรวจหลอกตัวเองได้** — ไฟล์อธิบายมี `add_header … nosniff` อยู่ในคอมเมนต์ ⇒ สคริปต์ที่ grep ทั้งไฟล์จะผ่านแม้ directive จริงหาย
  4. **CSP ในหน้า SPA ต้องคิดถึง `style-src`** — Vue ผูก `:style="…"` เป็น style attribute ซึ่งถูกจัดอยู่ใต้ `style-src` ⇒ policy ที่ไม่มี `'unsafe-inline'` จะรายงานทุกแถบความคืบหน้า (report-only จึงไม่บล็อก แต่รายงานจะท่วมจนดูของจริงไม่ออก)
  5. `<script type="application/ld+json">` ใน `index.html` **ไม่ใช่สคริปต์ที่รัน** ⇒ ไม่ต้อง hash/nonce และไม่ทำให้ `script-src 'self'` ล้มเหลว
- **Correct Pattern/Solution:**
  ```nginx
  # snippets/security-headers.conf — include ทุกที่ที่มี add_header
  add_header X-Content-Type-Options "nosniff" always;
  add_header X-Frame-Options "DENY" always;
  add_header Referrer-Policy "strict-origin-when-cross-origin" always;
  add_header Permissions-Policy "camera=(self), microphone=(), geolocation=(), payment=(), usb=(), display-capture=()" always;
  add_header Content-Security-Policy-Report-Only "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: blob: https:; connect-src 'self' https://classapi.singto1597.xyz https://classtestapi.singto1597.xyz; worker-src 'self'; manifest-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'; object-src 'none'" always;
  ```
  ```nginx
  server {
      server_tokens off;
      include /etc/nginx/snippets/security-headers.conf;   # เผื่อ location ใหม่ที่ไม่มี add_header
      location /assets/ {
          include /etc/nginx/snippets/security-headers.conf;  # 🔴 ต้องมี ไม่งั้น Cache-Control ทำให้ header หายทั้งชุด
          add_header Cache-Control "public, max-age=31536000, immutable" always;
      }
  }
  ```
  - `Dockerfile`: `COPY nginx-security-headers.conf /etc/nginx/snippets/security-headers.conf` — **ห้ามวางใน `/etc/nginx/conf.d/`** เพราะ `*.conf` ที่นั่นถูก include ระดับ `http {}` ทั้งหมด
  - ด่าน CI (`ci-compose.yml`): ตัดคอมเมนต์ก่อนตรวจ · เดินหา block ด้วยการนับปีกกา · ตรวจว่า **ทุก `location` + `server` มี `include`** · ตรวจ `server_tokens off` · ตรวจว่าไม่มี `Content-Security-Policy` (บังคับใช้) หลุดเข้ามาก่อนกำหนด · ตรวจ `COPY` ใน Dockerfile ไป path เดียวกับ `include`
  - ตรวจของจริงก่อน merge: `nginx -t` ในคอนเทนเนอร์ที่เมานต์ไฟล์เข้า path จริง **และ** `wget -S` ยิงทุก path (`/`, `/assets/x`, `/sw.js`) — ไม่ใช่ดูแค่ `/`
- **Rule:** (1) 🔴 ใช้ `add_header` ที่ระดับ `server {}` ไม่ปลอดภัยถ้ามี `location` ที่ตั้ง header เอง — ต้อง `include` snippet เป็นราย location (2) 🔴 header ที่ "ตั้งแล้วไม่มีผล" คือความล้มเหลวที่มองไม่เห็น — ต้องมีด่านกับดักตรวจ ไม่ใช่พึ่งความจำ (3) 🔴 CSP ขึ้นก่อนด้วย `-Report-Only` เสมอ แล้วค่อยเปลี่ยนชื่อ header เมื่อรายงานเงียบจริง (4) `server_tokens off;` ไม่ปิด `Server: nginx` แต่ปิดเวอร์ชัน — อย่าคาดว่าจะหายไปทั้ง header
- **Tests:** `.github/workflows/ci-compose.yml` step "nginx security headers ต้องครบทุก location" (ไฟล์/ค่า header/CSP report-only + directive ครบ/`connect-src` มี API/`server_tokens`/include ครบทุก location/`COPY` path ตรง) · ตรวจมือก่อน merge: `docker run … nginx -t` + `wget -S` ทั้ง 4 path เห็น header ครบและ `Cache-Control` ไม่หาย
- **Date Added:** 2026-11-01

### 📊 สถิติของ worker ต้องแยก "รอบล่าสุด" ออกจาก "สถานะคิว" — และ `null` ≠ `0`

- **Context/Problem:** P6.5 ต้องการการ์ดให้ผู้ดูแลเห็นการส่ง push (`sent/retry/dropped/stale/quiet`) ตามแผน P6 ถ้าอ่านจากตาราง `push_outbox` อย่างเดียวจะได้ "สถานะปัจจุบัน" แต่ตอบคำถามที่ผู้ดูแลถามจริงไม่ได้สองข้อ: (1) รอบล่าสุดเกิดอะไรขึ้น (2) มีอะไรถูก *เลื่อน* เพราะช่วงงดรบกวนกี่รายการ
- **Root Cause:**
  1. **`deferred` ไม่ใช่สถานะใน DB** — quiet hours เลื่อน `next_attempt_at` เฉย ๆ โดยไม่แตะ `status`/`attempts` (ตั้งใจ: การเลื่อนไม่ใช่ความล้มเหลว) ⇒ แถวยังเป็น `pending`/`retry` และแยกจาก "รอส่งปกติ" ด้วย SQL ไม่ออก ⇒ ตัวเลขนี้มีได้จาก worker รอบล่าสุดเท่านั้น
  2. **`gone` (410 อุปกรณ์หาย) ถูกแปลงเป็น `stale`** ซึ่งเป็นสถานะเดียวกับอุปกรณ์ที่ถูกลบฝั่งเรา ⇒ อยากเห็น "ถูกถอดเพราะ 410" ต้องมาจากสถิติรอบของ worker ไม่ใช่ `GROUP BY status`
  3. **"ยังไม่เคยรัน" กับ "รันแล้วแต่ไม่มีงาน" ให้ตัวเลขชุดเดียวกันถ้าใช้ 0 แทนทั้งคู่** — การ์ดจะดูปกติทั้งที่ worker ตายมาเป็นชั่วโมง (กฎเหล็กข้อ 5)
  4. **`last_round` เป็นของทั้งระบบ ไม่ใช่ของห้อง** — worker ตัวเดียวส่งให้ทุกห้อง ⇒ ถ้าเอาไปวางข้างตัวเลขคิวรายห้องโดยไม่กำกับ ผู้ป่วยอ่านผิดทันที (การ์ด "34 กดแล้วเจอ 5" เวอร์ชันสถิติ)
  5. **ไม่มี TTL = ค่าค้างหลอก** — worker ตายตอน 02:00 แต่หน้าเว็บตอนเที่ยงยังขึ้น "รอบล่าสุดส่งสำเร็จ 20 ครั้ง"
  6. **worker ที่ปิดอยู่เพราะยังไม่ตั้ง VAPID ก็ยังวนลูป** ⇒ รายงานเลขศูนย์ทุก 5 วิ ซึ่งอ่านเหมือน "ทำงานปกติแต่ไม่มีงาน" ทั้งที่ push ทั้งระบบไม่ทำงาน
- **Correct Pattern/Solution:**
  ```python
  # core/worker_stats.py — worker เขียน, API อ่าน (container คนละตัว)
  LAST_ROUND_KEY = "push_worker:stats:last_round"
  LAST_ROUND_TTL_SECONDS = 3600
  await redis.set(LAST_ROUND_KEY, json.dumps({"at": now, "enabled": push_enabled, **totals}), ex=TTL)

  # read: payload ไม่ครบ = None ทั้งก้อน (ไม่เดาเป็นศูนย์)
  try:   data = json.loads(raw); counts = {k: int(data[k]) for k in KEYS}
  except (ValueError, KeyError, TypeError): return None
  ```
  ```sql
  -- services/push_stats_service.py — ตัวนับของ "ห้องนี้" จาก DB (query เดียว)
  SELECT COUNT(*) FILTER (WHERE o.status = 'retry')   AS retry,     -- จะลองใหม่
         COUNT(*) FILTER (WHERE o.status = 'dropped') AS dropped,   -- ยอมแพ้
         COUNT(*) FILTER (WHERE o.status = 'stale')   AS stale,     -- ยอมแพ้ (อุปกรณ์)
         COUNT(*) FILTER (WHERE o.status = 'sent'
                            AND o.sent_at >= NOW() - make_interval(hours => 24)) AS sent_24h,
         COUNT(*) FILTER (WHERE o.status IN ('pending','retry')
                            AND o.next_attempt_at <= NOW()) AS due_now
  FROM push_outbox o JOIN notifications n ON n.id = o.notification_id
  WHERE n.room_id = $1
  ```
  - `oldest_due_seconds` วัดจาก `created_at` (รอมานานแค่ไหน) **ไม่ใช่** `next_attempt_at` (เลยกำหนดกี่วินาที) — คนละคำถาม
  - `sent` แบบสะสมตลอดชีพโตตลอดกาล ⇒ ใช้หน้าต่าง 24 ชม. ให้ตัวเลขมีความหมาย
  - worker เรียก `record_last_round(...)` **ทุกรอบ รวมรอบที่ไม่มีงาน** และใส่ `enabled = push_service.push_enabled()` ไปด้วย
  - API: `redis = getattr(request.app.state, "redis", None)` + `try/except` แยกรอบละค่า ⇒ Redis ล่มได้การ์ดยังแสดงคิวจาก DB (200)
  - UI: `last_round === null` → "ยังไม่ได้รับรายงาน" · `enabled === false` → "ยังไม่ได้เปิดระบบส่ง" · heartbeat เก่า > 600 วิ → "เงียบผิดปกติ" — สามข้อความนี้ต้องไม่ซ้ำกัน
- **Rule:** (1) 🔴 สถานะที่ "ไม่ถูกบันทึกใน DB โดยเจตนา" (deferral) ต้องมีช่องทางรายงานของตัวเอง อย่าฝืนเพิ่มสถานะลงตารางเพื่อให้รายงานง่าย (2) 🔴 `0` กับ `null` ต้องแยกความหมายทุกชั้น: Redis → Pydantic (`Optional`) → UI (ข้อความ ไม่ใช่เลข 0) (3) 🔴 ตัวเลขระดับระบบที่วางข้างตัวเลขระดับห้องต้องมีป้ายกำกับในหน้าจอ ไม่ใช่แค่ใน comment (4) 🔴 สถิติ/observability ต้อง fail-open — Redis ล่มห้ามทำให้หน้าตั้งค่าล้ม
- **Tests:** `backend/tests/test_push_stats.py` (15 — สิทธิ์ 403/200 · retry แยกจาก dropped/stale · pending อนาคตไม่นับ due · `oldest_due` วัดเวลารอ · `sent_24h` กรองหน้าต่าง · ไม่ข้ามห้อง · last_round มี `deferred`/`enabled`/`at` · ไม่มีรายงาน = null · รายงานศูนย์ = 0 · Redis ล่มยัง 200 · TTL คงอยู่ · payload เสีย/ไม่ครบ = null) · `frontend/src/components/settings/__tests__/PushStatsCard.spec.ts` (7 — ตัวเลขแยกกลุ่ม · null ≠ ตารางศูนย์ · กำกับ "ใช้ร่วมทุกห้อง" · disabled ≠ silent · heartbeat เก่า · ของค้าง · error block)
- **Date Added:** 2026-11-01

### 🚦 อยู่หลัง Cloudflare ไม่ได้แปลว่า origin ถูกปิด — ต้องยิง TCP จากภายนอกก่อนตั้ง `TRUSTED_PROXY_HOPS` และเปิด rate limit

- **Context/Problem:** P6.3 เพิ่ม rate limit โดยคีย์เป็น IP ที่ `client_identity()` อ่านจาก audit context (ค่าเดียวกับ `audit_logs`) และ P6.1 เปิดให้ `TRUSTED_PROXY_HOPS=2` อ่าน `CF-Connecting-IP` ได้ ก่อน deploy P0–P6.5 ต้องตัดสินว่าจะเปิดสองค่านี้บน production หรือไม่ เพราะหน้าเว็บเข้าผ่าน `https://class.singto1597.xyz` (Cloudflare) อยู่แล้ว จึงดูเหมือนปลอดภัย
- **Root Cause:** Cloudflare เป็น *ทางเข้าที่สะดวก* ไม่ใช่ *ประตูที่ปิด* — ถ้าพอร์ต 80 ของ origin เปิดรับจากอินเทอร์เน็ตตรง ๆ ผู้โจมตีข้าม DNS/Cloudflare ไปยิง `http://109.123.238.121` พร้อม `Host:` ของโดเมนได้ และ **Traefik ไม่ได้ล้าง `CF-Connecting-IP`** ⇒ ถ้าตั้ง hops = 2 ระบบจะเชื่อ IP ที่ผู้โจมตีพิมพ์มาเอง ทั้งใน `audit_logs` และในคีย์ของ rate limit (สืบผิดทาง + ใช้เพดานของเหยื่อ)
  ทางกลับกัน ถ้าปล่อย hops = 0 ทุกคำขอได้ IP ของ Traefik ⇒ `auth_login` 10/60 วิ กลายเป็น **เพดานรวมทั้งโรงเรียน** ⇒ ช่วงเช้าที่นักเรียนล็อกอินพร้อมกันได้ 429 ทั้งโรงเรียน
- **Measurement (ทำก่อนตัดสิน):**
  ```bash
  # 1) IP สาธารณะของเครื่อง
  curl -s https://api.ipify.org; echo    # → 109.123.238.121
  # 2) TCP check จากโหนดภายนอก 3 โหนด (check-host.net) ไป :80
  #    → ต่อติดทั้ง 3 โหนด RTT ~0.20–0.24 s
  # 3) ยิง HTTP ตรงไปที่ IP พร้อม Host ของโดเมน
  curl -s -o /dev/null -w '%{http_code}\n' -H 'Host: classapi.singto1597.xyz' http://109.123.238.121/api/version
  #    → 200 (Traefik ตอบเอง ไม่ผ่าน Cloudflare)
  ```
  ถ้าข้อ 2 หรือ 3 สำเร็จ ⇒ **ห้ามตั้ง hops > 0** ไม่ว่า Cloudflare จะเปิด proxy ส้มอยู่หรือไม่
- **Correct Pattern/Solution:**
  ```bash
  # ไฟล์เดียวที่คุมค่าเหล่านี้คือ .env ของ checkout สำหรับ deploy (env_file: .env)
  TRUSTED_PROXY_HOPS=0          # รอจนพอร์ต 80 รับเฉพาะ IP ของ Cloudflare
  RATE_LIMIT_ENABLED=false      # ยังไม่เปิด — เพราะ hops=0 ⇒ บัคเก็ตเดียวทั้งระบบ
  ```
  ลำดับที่ถูกต้อง (ห้ามสลับ):
  1. ไฟร์วอลล์รับ TCP 80 จากช่วง IP ของ Cloudflare เท่านั้น (`https://www.cloudflare.com/ips/`) — ต้องใช้ sudo
  2. ตรวจซ้ำจากโหนดภายนอกว่า `nc -zv <ip> 80` **ไม่ติด** แต่ผ่านโดเมนยังใช้งานได้
  3. ตั้ง `TRUSTED_PROXY_HOPS=2` → deploy → ตรวจ `audit_logs` ว่ามี IP จริงของผู้ใช้ (ไม่ใช่ IP ของ Traefik)
  4. จึงเปิด `RATE_LIMIT_ENABLED=true` และทดสอบ spoof: ยิง `CF-Connecting-IP: 1.2.3.4` จากภายนอก ต้องไม่กระทบบัคเก็ตของผู้ใช้จริง
- **Rule:** (1) 🔴 "มี Cloudflare อยู่หน้า" ไม่ใช่หลักฐานว่า origin ถูกปิด — ต้องพิสูจน์ด้วยการยิงจากภายนอก (2) 🔴 `TRUSTED_PROXY_HOPS` กับ rate limit เป็นคู่แฝด: เปิด hops โดยไม่เปิด rate limit ได้ แต่เปิด rate limit ตอน hops=0 คือการปิดล็อกอินทั้งโรงเรียน (3) 🔴 ค่าเหล่านี้อยู่ใน `.env` ของ checkout ที่ deploy ไม่ใช่ `.env.example` หรือ checkout ที่แก้โค้ด (4) เมื่อปิด rate limit ต้องเขียนเหตุผลใน `.env` เอง ไม่ใช่ในแชท — คนถัดไปจะเห็นก่อนแก้
- **Tests/Verification:** ตรวจค่าที่ container ได้รับจริง `docker inspect <container> | grep -E '^(RATE_LIMIT_ENABLED|TRUSTED_PROXY_HOPS)='` · ยืนยัน origin จากภายนอกก่อน/หลังไฟร์วอลล์ (TCP + HTTP ตรง) · `curl -s https://classapi.singto1597.xyz/health` ยัง ok หลังเปลี่ยนค่า
- **Date Added:** 2026-11-02

### 🚀 service ใหม่ที่อ่านตารางจาก migration ต้องรอสคีมา — และ `rollback.sh` จะพามันไปกับ image เก่าที่ไม่มีโมดูลนั้น

- **Context/Problem:** P2 เพิ่ม service `push_worker` (image เดียวกับ backend, `command: python -m workers.push_worker`, 1 replica) ลงใน `docker-compose.app.yml` เดียวกัน ใน deploy แรกที่ service นี้เกิดพร้อม migration 0002 (`push_outbox`) มัน **crash-loop สองรอบ** ก่อนฟื้นเอง
- **Root Cause:**
  1. `pull_all.sh` → `docker stack deploy` สร้าง task ของทุก service **พร้อมกัน** ⇒ worker เริ่มทำงานก่อน backend replica แรกจะ apply migration เสร็จ (migration รันใน lifespan ของ backend และถือ advisory lock ⇒ ใช้เวลาหลายวินาที)
  2. worker ไม่มี guard — `SELECT … FROM push_outbox` ทันทีที่ลูปแรกเริ่ม ⇒
     ```
     asyncpg.exceptions.UndefinedTableError: relation "push_outbox" does not exist
     ```
     exit 1 → Swarm `restart_policy: any` สร้างใหม่จนผ่าน (รอบนี้ใช้ ~ไม่กี่วินาทีหลัง migration เสร็จ)
  3. **กับดักที่สอง:** `rollback.sh <tag>` ไม่ได้ใช้ compose ของ tag นั้น — มัน deploy `docker-compose.app.yml` **ของ HEAD ปัจจุบัน** ด้วย `IMAGE_TAG=<tag>` ⇒ ถอยไป tag ก่อน P2 (เช่น `c196c5b`) จะได้ service `push_worker` ที่รัน image เก่าซึ่ง **ไม่มีไฟล์ `workers/push_worker.py`** ⇒ `ModuleNotFoundError` วนไม่หยุด (แอปหลักไม่ล่ม แต่ log/health รกและอ่านยาก)
- **Correct Pattern/Solution:**
  ```python
  # workers/push_worker.py — รอสคีมาก่อนเริ่มลูป (ยังไม่แก้ในรอบ deploy; บันทึกเป็นงานถัดไป)
  while not await pool.fetchval("SELECT to_regclass('public.push_outbox') IS NOT NULL"):
      logger.warning("push_outbox ยังไม่มี — รอ migration ของ backend")
      await asyncio.sleep(2)
  ```
  ```bash
  # ถอยไป tag ก่อน P2 ต้องลบ service ใหม่ก่อน deploy
  docker service rm production_app_push_worker
  ./rollback.sh c196c5b --yes
  # ตรวจว่าไม่มี service ตกค้าง: docker service ls | grep push_worker
  ```
  ทางเลือกที่ทำให้ rollback ปลอดภัยถาวร: ให้ `rollback.sh` ตรวจ `.env`/compose ว่า service ใหม่เป็นของ tag นั้นจริง หรือเก็บ compose ต่อ tag ไว้ (แต่จะขัดกับ zero-downtime ที่ใช้ไฟล์เดียว) — จนกว่าจะตัดสิน ต้องจำกฎลบ service มือ
- **Rule:** (1) 🔴 service ที่อ่านตารางซึ่งอีก service สร้าง ต้อง **รอ/retry สคีมาเอง** อย่าพึ่ง restart backoff (log เต็ม traceback และ health อาจแดงก่อนฟื้น) (2) 🔴 rollback = สลับ *image* ไม่ได้สลับ *compose* ⇒ service ที่เกิดหลัง tag ปลายทางต้องถูกลบมือก่อน (3) 🔴 migration ต้อง **additive** จริงจึงจะถอย image โดยไม่ถอย DB ได้ — รอบนี้ migration 0002–0009 เป็น additive ทั้งหมด จึงถอยโค้ดได้โดยไม่ต้องกู้ฐานข้อมูล
- **Tests/Verification:** `docker service ps production_app_push_worker` ดูประวัติ task (failed → running) · `docker service logs --since 10m production_app_push_worker` ไม่มี traceback ใหม่ · `/health` → `push_worker.last_beat_seconds_ago` ≤ 5 · ทดสอบ rollback บน staging ก่อน: `docker service rm staging_app_push_worker` แล้ว `./rollback.sh <tag ก่อน P2> --yes` ต้องไม่มี service ค้าง
- **Date Added:** 2026-11-02

### 🎪 กิจกรรม = ทะเบียนบันทึกผู้เข้าร่วม ไม่ใช่ระบบรับลงทะเบียน — อย่ายืม capacity/waitlist/QR/ลิงก์แชร์มาจากระบบที่ให้ผู้เรียนกดสมัครเอง

- **Context/Problem:** P4 นำกลไก "event registration" (ความจุ · คิวสำรอง · วันปิดรับ · ลิงก์แชร์สาธารณะ · บัตร QR) จากรายงาน PiriVoice/PRSC มาใช้กับกิจกรรมของระบบนี้ โดยไม่ได้ตรวจว่าผู้ใช้หลักคือใคร ใน PiriVoice นักเรียนเป็นคนกดสมัครเอง → ความจุ/คิว/เดดไลน์จึงมีความหมาย แต่ในระบบนี้ **ครู/ผู้ดูแลห้องเป็นคนใส่รายชื่อ** (เพิ่มทีละคน · batch · สร้างทั้งชุด · แทนที่ทั้งชุด) กิจกรรมมีไว้เพื่อ *เก็บว่าใครไปบ้างและได้กี่ชั่วโมง* ไม่มีใครจากภายนอก "จอย" เข้ามาได้ ⇒ ฟีเจอร์ทั้งชุดกลายเป็นภาระที่ไม่มีใครใช้ ออกแบบผิดตั้งแต่โจทย์ และหน้าสาธารณะยังเป็น route เดียวที่ไม่มี auth
- **Root Cause:** คัดลอก *กลไก* จากรายงานโดยไม่ได้ทบทวน *สัญญาของโดเมน* — ชื่อตาราง/คำใน UI ("รับสมัคร", "ที่นั่งเหลือ", "คิวสำรอง") ฟังดูเข้าท่า จึงไม่มีใครถามว่า "ใครเป็นคนกดปุ่มรับสิทธิ์" คำตอบคือไม่มี เพราะรายชื่อมาจากครู
- **Correct Pattern/Solution (2026-11-02):**
  - ถอนที่ **แหล่งความจริง** ไม่ใช่ซ่อน UI: ลบ `services/activity/{capacity,qr,share}.py`, `routers/shared_activity_router.py`, mixin ใน `ActivityService`, schema/route/frontend component ที่เกี่ยวข้อง และเทสต์ของฟีเจอร์นั้น
  - **คอลัมน์ใน DB ไม่ DROP** (`activities.capacity/registration_deadline/share_token`, `activity_participants.queue_position`) เพราะ repo ใช้ migration แบบ additive เท่านั้น — หยุดใช้แล้วทิ้งไว้เป็นประวัติ ไม่เขียน INSERT/SELECT อีก
  - เหลือเฉพาะความหมายที่ตรงโดเมน: `category` (หมวดกิจกรรม) · `metadata.required_fields` (ฟิลด์ไดนามิก) · `checked_in_at/checked_in_by` (บันทึกว่าใครกดว่ามาแล้ว) · `status` 3 ค่า (`confirmed/cancelled/attended`)
  - `test_route_auth_audit.py` ตัวเลข route 172 → 167 — ตัวเลขนี้ตั้งใจให้แก้มือ; `PUBLIC_ROUTES` ว่างลงชั่วคราวเพราะไม่มี route สาธารณะเหลือ (เหลือแค่ login/health/version)
  - หน้าสาธารณะ `/share/activity/:token`, `ShareLinkCard`, `utils/activityDeadline.ts` และเทสต์ของมันถูกลบทั้งไฟล์ — ไม่ทิ้ง helper ที่ไม่มีผู้เรียกให้คนรุ่นหลังเข้าใจผิดว่ายังใช้อยู่
- **Rule:** (1) 🔴 ก่อนยกฟีเจอร์จากรายงานระบบอื่น ให้ตอบก่อนว่า **ใครเป็นคนสร้างข้อมูลนั้นและใครได้ประโยชน์** — ถ้าเป็นคนละคนกับระบบเรา กลไกมักผิดทั้งชุด (2) 🔴 ระบบบันทึก (ledger) ไม่ต้องมีความจุ: "เต็ม" ไม่มีความหมายเมื่อครูเป็นคนใส่ชื่อ (3) 🔴 ถอนฟีเจอร์ = ลบโค้ด/สคีมา DTO/route/เทสต์/คำใน glossary ให้ครบ แต่ **ไม่ DROP คอลัมน์** (4) 🔴 route สาธารณะที่ไม่มีผู้ใช้จริงคือพื้นที่โจมตีฟรี — การลบมันดีกว่าการใส่ rate limit ให้
- **Tests/Verification:** `grep -rn "capacity\|waitlist\|queue_position\|registration_deadline\|share_token\|shared/activity" backend frontend/src docs` ต้องเหลือเฉพาะไฟล์ migration กับประวัติใน `test_route_auth_audit.py` · `test_route_auth_audit.py` นับ 167 route · ชุดเทสต์ activities เดิมผ่าน (ไม่มีการอ้างคอลัมน์ที่หยุดใช้) · frontend `type-check` + `lint` + `test:unit` + `build` ผ่าน
- **Date Added:** 2026-11-02

### 🧬 mixin ใหม่ที่ตั้งชื่อ helper ซ้ำกับ mixin เดิม = override เงียบ ๆ ผ่าน MRO (จับได้หลังเทสต์อีกชุดล้มทั้งไฟล์)

- **Context/Problem:** งานระบบค่าปรับเพิ่ม `FinesMixin` (Phase 3) ที่มี `@staticmethod _shape_batch(row)` สำหรับ "ชุดค่าปรับ" (fine_batches) เข้าไปใน `FinanceService` ซึ่งเดิมมี `ReceiptBatchesMixin._shape_batch(row)` สำหรับ "ชุดเอกสาร" (`finance_receipt_batches`) อยู่แล้ว ผลคือ `test_finance_receipt_batches.py` **ล้มทั้ง 11 เทสต์** ด้วย `KeyError: 'fine_type_id'` ที่ `services/finance/fines.py` ทั้งที่โค้ดชุดเอกสารไม่ถูกแก้แม้แต่บรรทัดเดียว
- **Root Cause:** `FinanceService` ประกอบจาก mixin หลายสิบตัวแบบ MRO และทุกเมธอดเรียกผ่าน `cls.<helper>` ⇒ ตัวที่อยู่ในคลาสที่ **มาก่อนใน MRO** ชนะเสมอ `FinesMixin` ถูกวางก่อน `ReceiptBatchesMixin` ใน `class FinanceService(WaiversMixin, RefundsMixin, FinesMixin, ...)` ดังนั้น `cls._shape_batch(...)` ใน `receipt_batches.py` ไปเรียก `FinesMixin._shape_batch` ที่อ่านคอลัมน์ของ `fine_batches` — Python ไม่เตือน ไม่มี import error มีแค่ `KeyError` ตอนรัน
- **Correct Pattern/Solution:**
  - เปลี่ยนชื่อเป็น `_shape_fine_batch` (และเพิ่ม docstring เตือน) — ชื่อ helper ภายใน mixin ต้อง **ระบุโดเมน** ไม่ใช่คำกลาง ๆ
  - ตรวจด้วยสคริปต์ก่อน commit: ไล่ `^    (async )?def (\w+)\(` ในทุกไฟล์ใต้ `services/finance/` แล้วรายงานชื่อที่ซ้ำกัน (ตอนนี้เหลือศูนย์) — ทำเป็นนิสัยเมื่อเพิ่ม mixin ใหม่
  - เทสต์ที่จับได้คือชุดของ mixin **อีกตัว** ไม่ใช่ชุดของตัวที่แก้ ⇒ อย่าด่วนสรุปว่าความล้มเหลวอยู่ที่ไฟล์เดียวกับที่เพิ่งแก้ ให้ตาม traceback ไปที่ `cls.` ที่ MRO เลือกผิด
- **Rule:** (1) 🔴 helper ใน mixin ต้องมีชื่อเฉพาะโดเมน (`_shape_fine_batch`, `_shape_receipt_batch`) — ห้ามใช้ชื่อกลางเหมือน mixin ตัวอื่น (2) 🔴 `cls.<helper>` ใน mixin คือ MRO dispatch ไม่ใช่ lexical ⇒ การทดสอบ mixin เดี่ยว ๆ ไม่พอ ต้องมีชุดทดสอบของ mixin อื่นที่ใช้ชื่อเดียวกันด้วย (3) 🔴 เมื่อเพิ่ม mixin ให้รันเช็กชื่อซ้ำก่อน merge
- **ซ้ำอีกครั้ง (2026-11-24, P6):** `BaseMixin._student_display_name(conn, student_id)` (ใหม่) ถูก `FinesMixin._student_display_name(row)` ที่อยู่ก่อนใน MRO กลืน ⇒ `TypeError: takes 1 positional argument but 2 were given` ใน `waivers.py`/`refunds.py` ทั้งที่ **ชื่อและอาร์กิวเมนต์เขียนถูก** บทเรียนจากรอบแรกช่วยได้แค่ "ให้สงสัย MRO" — ตัวแก้คือ **ตั้งชื่อให้ยาวและเฉพาะเจาะจงกว่าเดิม** (`_resolve_student_name`) ไม่ใช่พยายามจำรายชื่อที่ห้ามใช้ ⇒ เขียน docstring เตือนชื่อที่ชนไว้ในตัวฟังก์ชันใหม่ด้วย
- **Tests/Verification:** `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "python -m pytest -q /app/tests/test_finance_receipt_batches.py /app/tests/test_fine_payments_credits.py"` ผ่านทั้งคู่ · สคริปต์หาชื่อซ้ำคืนรายการว่าง · `test_route_auth_audit.py` จำนวน route 167 → 186 (ค่าปรับเพิ่ม 19 route) · รอบที่สอง: `test_fine_waivers.py` + `test_fine_refunds.py` + `test_fines_issue.py` = 81 passed
- **Date Added:** 2026-11-24

### 🧲 ฟิลด์ที่ frontend ต้องใช้ แต่ `response_model` ไม่ประกาศ = Pydantic กรองทิ้งเงียบ ๆ (HTTP 200, เทสต์เขียว, UI พัง)

- **Context/Problem:** Phase 5 ต้องให้หน้าหนี้/รายการหนี้พาไป `/finance/fines/{id}` แทนหน้าโปรเจกต์เก็บเงินที่ซ่อนอยู่ ⇒ `get_student_debts` ถูกแก้ให้ `SELECT FC.collection_kind, F.id AS fine_id` (LEFT JOIN `fines`) ซึ่งคืนค่าได้ถูกต้องเมื่อเรียก service ตรง ๆ แต่ endpoint ประกาศ `response_model=StudentDebtProfileResponse` และ `StudentDebtItem` (ใน `models/finance_schemas.py`) ไม่มีสองฟิลด์นี้ ⇒ FastAPI **ตัดออกให้อัตโนมัติ** ผลลัพธ์คือ API ตอบ 200 และหน้าจอยังพาไปหน้าโปรเจกต์ผิดโดยไม่มี error ใด ๆ
- **Root Cause:** `response_model` คือ allowlist ไม่ใช่ passthrough — FastAPI serialize ตาม schema เท่านั้น การเพิ่มคอลัมน์ใน SQL/service ไม่ไหลถึง HTTP อัตโนมัติ และเทสต์เดิมของ endpoint เช็กแค่ status/ยอดรวม จึงไม่มีอะไรฟ้อง
- **Correct Pattern/Solution (2026-11-24):**
  - เพิ่มฟิลด์ใน Pydantic model พร้อม default ที่ปลอดภัยสำหรับแถวเก่า: `collection_kind: str = "project"`, `fine_id: Optional[int] = None`
  - เพิ่มเทสต์ระดับ HTTP ที่ **ตรวจค่าฟิลด์** ไม่ใช่แค่ status — `test_my_debts_exposes_fine_link_fields` สร้างบิลโปรเจกต์ + บิลค่าปรับแล้วยืนยัน `collection_kind`/`fine_id` ของทั้งสองแถว (ค่าปรับมีค่า, โปรเจกต์เป็น `None`)
  - ฝั่ง Vue ใช้ `fine_id` เป็นตัวชี้ขาด (`item.fine_id ? '/finance/fines/{id}' : '/finance/collections/{id}'`) และโชว์ชิป "ค่าปรับ" จาก `collection_kind`
- **Rule:** (1) 🔴 เมื่อเพิ่มคอลัมน์ให้ query ที่ endpoint ใช้ ต้องเปิดไฟล์ `models/` ที่ตรงกับ `response_model` ทุกครั้ง — SQL ส่งมาแล้วแต่ schema ตัดทิ้งได้ (2) 🔴 เทสต์ของ endpoint ที่ UI พึ่งพา **ต้อง assert ค่าฟิลด์ที่ UI ใช้** ไม่ใช่แค่ 200/ยอดรวม (3) 🔴 ฟิลด์ใหม่ใน response ต้องมี default สำหรับแถวที่ไม่มีค่า เพื่อไม่ให้ client เก่าพัง
- **Tests/Verification:** `docker compose -f docker-compose.test.yml run --rm test_runner sh -c "... pytest -q /app/tests/test_finance_me_endpoints.py"` ผ่านทั้ง 10 เทสต์ · `npm run type-check` ผ่าน (types ฝั่ง Vue มี `collection_kind?`/`fine_id?`) · ตรวจด้วย `curl .../me/debts` เห็นสองฟิลด์
- **Note (Excel):** งานเดียวกันเพิ่มชีต "รายงานอายุหนี้" ใน `export.py` ⇒ เทสต์ที่ assert รายชื่อแผ่นแบบเป๊ะ (`test_finance_http.py::test_web_export_finance_excel_200`, `test_finance_v2_read.py`) ล้มทันที ลำดับแผ่นคือสัญญาของไฟล์ที่ส่งนักบัญชี (ดูบทเรียน `test_finance_journal_export.py` เดิม) — แก้ที่เทสต์ให้ตรงลำดับจริง **ก่อน** merge เท่านั้น
- **Date Added:** 2026-11-24

### 📣 "ส่งวันละครั้ง" ต้องจองสิทธิ์ใน DB ไม่ใช่ใน memory — และตัวเช็กเวลาต้องเป็น `>=` ไม่ใช่ `==`

- **Context/Problem:** P6 เพิ่ม worker เตือนผู้ค้างชำระ (`finance_reminder_worker`, ตรวจทุก 5 นาที, ส่งเมื่อถึง 09:00 Asia/Bangkok) พร้อมสองช่องทาง: แจ้งในแอปต่อคน และสรุป Discord ต่อห้อง ขณะทดสอบเจอสามกับดักที่ไม่โผล่จนกว่าจะรันจริง:
  1. ถ้ากันซ้ำด้วยตัวแปรใน process (`last_sent_date`) การรีสตาร์ท worker กลางวัน = ส่งซ้ำทั้งห้องทันที (และ `replicas: 2` ก็ส่งซ้ำ)
  2. ถ้าเช็ก `now.hour == 9 and now.minute == 0` ลูป 5 นาที **ไม่เคยตรงเป้า** เมื่อรอบตื่นเลื่อนไป 09:01 (งานรอบก่อนช้า 40 วินาที)
  3. ถ้าตื่น 09:01 แล้วส่งสำเร็จ ตัวแปร `last_sent_date` ถูกตั้ง ⇒ วันถัดไป 09:00 ส่งได้ แต่ถ้า **ตายก่อนตั้งค่า** รอบถัดไป 09:05 จะส่งซ้ำ — ความถูกต้องขึ้นกับลำดับสองบรรทัดที่คนแก้ทีหลังมองไม่เห็น
- **Correct Pattern/Solution:**
  ```python
  # 1) จองสิทธิ์ส่งกับ DB — migration 0010 มี unique (room_id, dispatch_key, channel)
  claimed = await conn.fetchval(
      """INSERT INTO reminder_dispatch_log (room_id, dispatch_key, channel, payload)
         VALUES ($1, $2, $3, $4::jsonb)
         ON CONFLICT (room_id, dispatch_key, channel) DO NOTHING
         RETURNING id""",
      room_id, f"discord:digest:{as_of.isoformat()}", "discord", json.dumps(payload),
  )
  if claimed is None:
      return  # ส่งไปแล้ววันนี้ — ไม่ว่าจะโดยรอบก่อน, replica อื่น, หรือโปรเซสที่ตายไปแล้ว

  # 2) ถึงเวลาหรือยัง = >= (ไม่ใช่ ==) — ลูปตื่นช้าได้เสมอ
  def is_due(now, hour, minute) -> bool:
      return (now.hour, now.minute) >= (hour, minute)
  ```
  - `pending_publishes` เก็บ (server_id, payload) แล้วยิง `ActionService` **หลัง commit** — ไม่ให้ Redis ล่มแล้ว DB จำว่าส่งแล้ว
  - worker จับ `UndefinedTableError` ด้วย **SQLSTATE** (`getattr(exc, "sqlstate", None) == "42P01"`) ไม่ใช่ `isinstance` — ทนทั้ง asyncpg จริงและตัวจำลองในเทสต์
  - เวลาตั้งชื่อ config แบบ namespaced: `FINANCE_REMINDER_TZ` (ไม่ใช่ `TZ`) — container มักมี `TZ=UTC` อยู่แล้ว อ่านค่านั้นจะเลื่อนเส้นแบ่ง "วันนี้" ไป 7 ชั่วโมงเงียบ ๆ
- **กับดักแยก (ฝั่งบอท):** Discord `embed.add_field(value=...)` มีเพดาน **1,024** ตัวอักษร แต่ `description` **4,096** ⇒ รายชื่อ 20 คน × (เลขที่ + ชื่อไทย+ชื่อเล่น + ยอด) เกิน 1,024 ได้ง่าย แล้ว Discord ตอบ `HTTPException` = **ข้อความหายทั้งใบ** (ไม่ใช่ตัดเนื้อหา) ⇒ ใส่รายการยาวใน description และมีเทสต์วัด `len(description) <= 4096` ด้วยข้อมูลจำลองชื่อ 100 ตัวอักษร 20 คน
- **Rule:** (1) 🔴 "วันละครั้ง" คือคุณสมบัติของ **ข้อมูล** ไม่ใช่ของ process — ใช้ unique index + `ON CONFLICT DO NOTHING RETURNING` เป็นด่านแรก (2) 🔴 ตัวเช็กนาฬิกาในลูปเป็น `>=`; ตัวเช็ก "ทำวันนี้แล้ว" อยู่ที่ DB (3) 🔴 publish ภายนอก DB หลัง commit เสมอ (4) 🔴 อย่าจอง embed field ให้ข้อมูลที่ยาวไม่จำกัด — ใช้ description + เทสต์ความยาว (5) 🔴 worker ใหม่จับ `42P01` ผ่าน `sqlstate` และ log แล้วรอรอบถัดไป **ห้าม exit**
- **Tests/Verification:** `pytest -q /app/tests/test_finance_reminders.py` = 11 passed (เลือกบิลเลยกำหนด/ใกล้ครบ, dedupe สองช่องทาง, นักเรียนไร้บัญชีอยู่ใน Discord อย่างเดียว, แบ่งส่วน 20+5, worker ก่อนเวลา/หลังเวลา/42P01) · bot: `python -m unittest tests.test_action_service_finance_events -v` = 11 passed (ช่อง minor/announcement, ไม่ `@everyone`, ป้ายไทย, เพดาน description, payload ขาดฟิลด์, mute)
- **Date Added:** 2026-11-24

### ⏰ ค่าปรับ "อัตโนมัติ" ต้องผูกกับ **บิลต้นทาง** ด้วย unique index — และยอดบิลต้องมาจาก `FC.amount` เสมอ

- **Context/Problem:** P6.5 ให้ระบบออกค่าปรับจ่ายล่าช้าเองทุกวันจาก worker ตัวเดียวกับที่ส่งเตือนผู้ค้างชำระ เจอสองเรื่องที่ออกแบบผิดแล้วเจ็บ:
  1. ถ้ากันซ้ำด้วย `NOT EXISTS (SELECT 1 FROM fines WHERE source_payment_id = ...)` เฉย ๆ worker สองรอบที่เริ่มพร้อมกัน (หรือ replica สองตัว) ต่างมองไม่เห็นแถวของกันและกัน ⇒ ออกค่าปรับซ้ำสองใบให้บิลเดียว และถ้าใช้ `status <> 'cancelled'` ใน unique index ด้วย ครูที่ยกเลิกค่าปรับจะได้มันกลับมาใหม่ทุกเช้า (ลูปไม่มีวันจบ)
  2. ถ้าสร้าง `fee_collections` แถวเดียวแล้วพยายามให้ "ยอดต่อคน" ต่างกัน บิลจะเก็บยอดของแถวนั้น — แต่ทุก query ผู้ค้างชำระทั้งระบบคำนวณ `FC.amount - SP.paid_amount` ⇒ ยอดค้างของนักเรียนจะไม่ตรงกับบิลจริงทันที
- **Correct Pattern/Solution:**
  ```python
  # 1) ด่านกันซ้ำจริง = unique index ที่ผูกกับบิลต้นทาง *ถาวร*
  #    migration 0011:
  CREATE UNIQUE INDEX uq_fines_late_fee_source
      ON fines (source_payment_id)
      WHERE source_payment_id IS NOT NULL AND deleted_at IS NULL;
  #    ⚠️ ไม่ใส่ status <> 'cancelled' โดยเจตนา — ยกเลิกแล้วห้ามระบบออกใหม่เอง

  # 2) insert ใต้ savepoint ต่อบิล + จับ UniqueViolationError = "มีคนออกไปแล้ว"
  try:
      async with conn.transaction():          # savepoint
          await cls._issue_one_late_fee(...)
  except asyncpg.UniqueViolationError:
      stats["skipped"] += 1                   # worker อีกตัวชนะ — ไม่ใช่ error

  # 3) ยอดต่อคน = แคมเปญรายคน (FC.amount ตรงกับบิล) ไม่ใช่ FC แถวเดียว
  INSERT INTO fee_collections (room_id, title, amount, due_date, collection_kind)
  VALUES ($1, $2, $3, $4, 'project');        # 1 คน = 1 แถว
  ```
  - "เรียกเก็บเองรายคน" ใช้กลไกเดียวกัน: 1 รายการ = 1 แถว + `idempotency_key = "{key}:{student_id}"` + partial unique index
  - ค่าปรับล่าช้า **ห้ามปรับซ้อนค่าปรับ**: query กรอง `FC.collection_kind = 'project'` และแถวใหม่ของค่าปรับเป็น `kind='fine'` (โหมด `late_fee_mode` ค้างที่ default `'none'`)
  - ใบแจ้งหนี้ของค่าปรับที่ "ระบบ" ออก ต้องส่ง `user_id=None` ไม่ใช่ `0` — `finance_receipts.issued_by` เป็น FK ไป `users`
  - ค่าปรับที่ระบบออกต้องมี `fines.created_by = NULL` + `auto_late_fee = TRUE` + audit actor `"ระบบ (ค่าปรับล่าช้าอัตโนมัติ)"` เพื่อแยกจากค่าปรับที่ครูออกในรายงาน
- **Rule:** (1) 🔴 ตัวกันซ้ำของ "เกิดได้ครั้งเดียวตลอดชีพ" ต้องเป็น unique index บน **กุญแจทางธุรกิจ** (บิลต้นทาง) — `NOT EXISTS` เป็นแค่การลดงาน (2) 🔴 อย่าใส่ `status <> 'cancelled'` ใน index ที่กันการออกซ้ำ — จะกลายเป็นลูป (3) 🔴 ยอดบิล/ยอดค้างทั้งระบบอ่าน `FC.amount` ⇒ ยอดต่างกันต่อคน = แถวต่อคน (4) 🔴 งานที่ "ลองใหม่ได้ทุกวัน" ต้อง idempotent ที่ DB ต่อรอบ/ต่อ replica ไม่ใช่ที่ memory (5) 🔴 FK ที่ชี้ `users` ห้ามใช้ `0` แทน "ระบบ" — ใช้ `NULL`
- **Tests/Verification:** `pytest -q /app/tests/test_finance_late_fees.py /app/tests/test_finance_custom_charges.py` = 15 passed (เลือกบิลตามผ่อนผัน, fixed/percent/เพดานยอดค้าง, accrual 11002/49001, INV-, auto_late_fee, เรียกซ้ำไม่ออกใหม่, เตือนเจ้าของบิล, worker เรียกก่อนเตือน, ยอดต่อคน/รวมซ้ำ, 403, all-or-nothing) ร่วมกับชุดการเงินเดิม 179 passed
- **Date Added:** 2026-11-24

### 🚀 `pull_all.sh` ไม่มี `set -e` ⇒ build ล้มแต่ deploy ต่อ — "สำเร็จ" หลอก ๆ ที่ของเก่ายังรัน

- **Context/Problem:** deploy 2026-11-25 (P1–P6.5, commit `6616a4e`) เจอสองชั้นซ้อนกัน:
  1. container บนเครื่องนี้ resolve DNS ไม่ได้ (`docker run redis:7-alpine nslookup deb.debian.org` timeout — `/etc/resolv.conf` ใน container ชี้ DNS ของ ISP แต่ query จาก bridge ไม่ถึง) ⇒ `docker build` ล้มที่ `apt-get update` (`Temporary failure resolving 'deb.debian.org'`) แม้ host จะใช้เน็ตปกติ
  2. `pull_all.sh` **ไม่มี `set -e`** ⇒ build ทั้ง 3 ตัวล้ม แต่สคริปต์ยังรัน `docker stack deploy` ต่อและพิมพ์ `✅ อัปเดตเสร็จสมบูรณ์` — ผลคือ service spec ชี้ image ที่ไม่มีอยู่ ส่วน task เก่ายังรัน (zero-downtime จึงดูปกติ) และ service **ใหม่** (`finance_reminder_worker`) ขึ้น `No such image` วนไม่หยุด
  - กับดักการตรวจ: `docker service ls` โชว์ image จาก **spec** ไม่ใช่ image ที่ task รันจริง ⇒ ต้องดู `docker service ps <svc>` หรือ `/api/version`
- **Correct Pattern/Solution:**
  ```bash
  set -euo pipefail                 # build/deploy ล้ม = หยุดทันที ไม่มี "สำเร็จ" ปลอม

  # build ให้ออกเน็ตได้บนเครื่องที่ container DNS พัง (override ได้เมื่อย้ายเครื่อง)
  BUILD_NETWORK="--network=${DOCKER_BUILD_NETWORK:-host}"
  docker build $BUILD_NETWORK --build-arg GIT_SHA=$IMAGE_TAG -t ... ./backend

  # docker stack deploy ไม่ตรวจ image ให้ — ตรวจเองก่อนแตะของที่รันอยู่
  docker image inspect classroom-${ENV_NAME}-backend:${IMAGE_TAG} >/dev/null

  # deploy แล้วต้องรอ replicas นิ่งเป็น x/x (4/3 ระหว่าง rollover ยังไม่นับ)
  docker stack services ${ENV_NAME}_app --format '{{.Name}} {{.Replicas}}'

  # ⚠️ แต่ x/x อย่างเดียวหลอกได้ (บทเรียนรอบถัดมา): start-first ทำให้ระหว่าง rollover
  #    task เก่ายังรันครบ ⇒ เห็น 3/3 + `paused` ก็ได้ · ต้องอ่าน UpdateStatus ของ swarm
  docker service inspect <svc> --format \
      '{{if .UpdateStatus}}{{.UpdateStatus.State}}{{else}}none{{end}}'   # completed = จบจริง
  ```
  - 🔴 **กับดัก `FailureAction: pause`** (`docker-compose.app.yml` ตั้งค่ากับ backend/frontend):
    ถ้า task ใหม่ขึ้นไม่ได้ swarm **หยุด** การอัปเดต (`UpdateStatus=paused`) แต่ task เก่ายังรัน
    ครบ ⇒ `Replicas=3/3` + ทุกคำขอ `200` = **ภาพหลอกแบบเดียวกับ build ล้มแล้ว deploy ต่อ**
    สคริปต์ต้อง fail-fast เมื่อเจอ `paused` / `rollback_*` ไม่ใช่รอจนหมดเวลา
  - `/api/version` ที่ยิงผ่าน Cloudflare จะได้ **ค่า cache เก่า** — ตรวจระหว่าง deploy ให้ยิงตรง `curl -H "Host: <api domain>" http://127.0.0.1/api/version` แล้วค่อยยืนยันผ่านโดเมนจริงพร้อม cache-buster `?t=$(date +%s)`
  - หลัง deploy ดู log backend ว่ามี `✅ apply migration ...` และ `Application startup complete.` ก่อนประกาศว่าเสร็จ
- **Rule:** (1) 🔴 สคริปต์ deploy ต้อง `set -euo pipefail` — ไม่มีข้อยกเว้น (2) 🔴 ก่อน `stack deploy` ต้อง `docker image inspect` ให้ครบทุก image (3) 🔴 หลัง deploy ต้องรอ **ทั้ง** `UpdateStatus.State ∈ {completed, none}` **และ** task นิ่ง `x/x` (ต้องเห็นพร้อม 2 ครั้งติดกัน) — `x/x` เดี่ยว ๆ ไม่ใช่หลักฐานว่าเวอร์ชันใหม่ขึ้นแล้ว (4) 🔴 build ในเครื่องนี้ใช `--network=host` ถ้า container DNS ยังพัง — ห้ามสรุปว่า build ผ่านจาก exit code ของสคริปต์ที่ไม่มี `set -e`
- **Tests/Verification:** 2026-11-25 — rerun `./pull_all.sh` บน staging หลังแก้ (build ด้วย host network, image ครบ, รอ `x/x`) · staging + production ขึ้น `git_sha=6616a4e` · production log: `✅ apply migration 0010_fines_accrual` → `0011_late_fees_custom_charges`
  - รอบถัดมาเจอว่า loop เก่าตัดสินเร็วเกิน: สคริปต์จบแล้ว `staging_app_backend` ยัง `UpdateStatus=updating` + `4/3` ⇒ อ่าน state จาก swarm เพิ่ม ซ้อมบน staging ที่ `ea2f714`: ตอนสคริปต์ exit ทุก service `completed` และ `/api/version` = `ea2f714` ทันที
- **Date Added:** 2026-11-25

### 🧮 unique index บน "บรรทัดของเหตุการณ์" ต้องคีย์ด้วย `line_kind` ใน predicate — 1 บิลมีสิทธิ์มีทั้งบรรทัดเงินสดและบรรทัดเครดิตในครั้งเดียว
- **Context/Problem:** ออกแบบ `finance_payment_event_lines` (บรรทัดของเหตุการณ์รับเงิน 1 ครั้ง) แล้วอยากกัน "บิล 1 ใบถูกปิดซ้ำสองบรรทัดใน event เดียว" จึงเขียน `UNIQUE (event_id, student_payment_id) WHERE student_payment_id IS NOT NULL` — สมเหตุสมผลเมื่อคิดว่า 1 บิลถูกปิดครั้งเดียว แต่ **พังทันที** กับเคสที่ผู้ปกครองจ่าย "เงินสด 60 + ใช้เครดิต 40" ไปปิดบิลใบเดียวกัน: บรรทัด `bill` (ผูก `finance_transaction_id`) และ `credit_apply` (ผูก `credit_entry_id`) อ้าง `student_payment_id` **ตัวเดียวกัน** ⇒ unique โยน `UniqueViolationError` ทั้งที่ข้อมูลถูกต้อง
- **Root Cause:** บรรทัดไม่ได้ unique ด้วยคู่ (event, บิล) แต่ด้วย **(event, บิล, ชนิดบรรทัด)** — `line_kind` เป็นส่วนหนึ่งของเอกลักษณ์ของแถว ไม่ใช่แค่คอลัมน์ประกอบ และ **Postgres ไม่รู้เรื่องนี้** ถ้าไม่ใส่ลง predicate ⇒ ตัว index กลายเป็นข้อห้ามที่เข้มกว่ากฎธุรกิจ
- **Correct Pattern/Solution:**
  ```sql
  CREATE UNIQUE INDEX idx_finance_payment_event_lines_bill
      ON finance_payment_event_lines(event_id, student_payment_id)
      WHERE line_kind = 'bill' AND student_payment_id IS NOT NULL;
  ```
  - `credit_apply` / `credit_topup` อยู่นอก predicate ⇒ ชนิดเดียวกันยังกันซ้ำกันเองได้ถ้าต้องการในอนาคต แต่ข้ามชนิดกันได้
  - ใช้ partial index คู่กับ CHECK ที่บังคับรูปทรงของแต่ละ `line_kind` (`bill` ต้องมี `finance_transaction_id`, `credit_apply` ต้องมี `credit_entry_id`) — CHECK กัน "แถวพิการ", unique กัน "แถวซ้ำ"
- **Rule:** (1) 🔴 ก่อนตั้ง unique บนตารางที่มีคอลัมน์ "ชนิด/สถานะ" (`line_kind`, `doc_type`, `entry_type`, `role`) ให้ถามว่า **แถวชนิดต่างกันอ้าง parent เดียวกันได้ legitimately ไหม** — ถ้าได้ ชนิดนั้นต้องอยู่ใน predicate (2) 🔴 เทสต์ต้องมีเคส "ชนิดต่างกันผ่าน" **และ** "ชนิดเดียวกันซ้ำถูกกัน" — เทสต์เฉพาะเคสซ้ำจะไม่จับ index ที่เข้มเกิน (3) 🔴 partial index กับ NULL: predicate ต้องมี `NOT NULL` guard เสมอ ไม่งั้น `NULL` ทุกแถว "ไม่ซ้ำกัน" ตามนิยาม Postgres และด่านหลุดเงียบ ๆ (บทเรียนซ้ำกับ `COALESCE(...,0)` ข้างต้น)
- **Tests/Verification:** `backend/tests/test_finance_schema_v2.py` — `test_event_line_unique_allows_cash_and_credit_for_same_bill` (insert bill 60 + credit_apply 40 ของบิลเดียวกัน ► ผ่าน, แล้ว insert `bill` ที่สอง ► `UniqueViolationError`) และ `test_migration_0013_creates_indexes` ตรวจ `indexdef` ว่ามี `line_kind` อยู่ใน predicate (กันคนแก้ index กลับในอนาคต)
- **Date Added:** 2026-11-25

### 🔁 `ON CONFLICT` บน partial unique ต้องประกาศ predicate ตรงเป๊ะ — และ `DO UPDATE` ต้องไม่แตะชื่อที่ครูแก้เอง
- **Context/Problem:** งานซิงก์นักเรียนเข้า `finance_people` (ปุ่ม "ซิงก์รายชื่อ") เขียน upsert ครั้งเดียวทั้งห้องด้วย `INSERT ... SELECT ... FROM students` แล้ว `ON CONFLICT (room_id, student_id) DO UPDATE SET display_name = EXCLUDED.display_name, updated_at = NOW()` — เจอ `asyncpg.exceptions.InvalidColumnReferenceError: there is no unique or exclusion constraint matching the ON CONFLICT specification` และถ้าแก้ให้ผ่านแบบนั้นจริง ชื่อที่ครูแก้ด้วยมือ (`'ชื่อที่ครูตั้งเอง'`) จะถูกทับทุกครั้งที่กดซิงก์
- **Root Cause:** (1) index ที่รองรับ upsert เป็น **partial** (`idx_finance_people_student WHERE student_id IS NOT NULL AND deleted_at IS NULL`) — Postgres แมตช์ `ON CONFLICT (คอลัมน์)` กับ index ที่มี predicate ไม่ได้ ถ้าไม่ระบุ `WHERE` เดียวกันในคำสั่ง (คอลัมน์ตรงกันไม่พอ semantics "แถวไหนถูกกันซ้ำ" ต้องตรงด้วย) (2) `DO UPDATE` ทุกคอลัมน์ = ประกาศว่า "ระบบเป็นเจ้าของค่า" ซึ่งผิดสำหรับ `display_name` ที่ผู้ใช้แก้ได้ (3) นับ created/updated จาก `RETURNING (xmax = 0)` — ถ้าใช้ `conn.status` หรือ COUNT ในลูปจะนับผิด/timeout
- **Correct Pattern/Solution:**
  ```sql
  INSERT INTO finance_people (room_id, person_type, student_id, display_name, roles)
  SELECT $1, 'student', S.id, <ชื่อที่ประกอบจาก first_name/nickname>, ARRAY['receive']
  FROM students S LEFT JOIN v_student_profiles P ON P.student_id = S.id
  WHERE S.room_id = $1 AND S.status = 'active' AND S.deleted_at IS NULL
  ON CONFLICT (room_id, student_id) WHERE student_id IS NOT NULL AND deleted_at IS NULL
  DO UPDATE SET updated_at = NOW()        -- 🔑 แตะแค่ timestamp ไม่ทับชื่อ
  RETURNING (xmax = 0) AS inserted;
  ```
  - `created = count(inserted=True)`, `updated = ที่เหลือ` ⇒ idempotent รอบสองได้ `created=0`
  - ชื่อ default ประกอบด้วย `COALESCE(first_name, first_name_en, 'นักเรียน #' || student_no)` — **ห้ามอ้าง `v_student_profiles.display_name`** เพราะ view ไม่มีคอลัมน์นี้ (มีแค่ first/last/nickname ไทย-อังกฤษ)
- **Rule:** (1) 🔴 ทุกครั้งที่ upsert กับ index ที่มี `WHERE` ให้คัดลอก predicate มาใส่ `ON CONFLICT (...)` แบบคำต่อคำ — ใช้ predicate ให้ห่างกันแม้ช่องว่าง (2) 🔴 `DO UPDATE` ต้องระบุคอลัมน์ที่ **ระบบเป็นเจ้าของเท่านั้น** — ถ้าคอลัมน์นั้นผู้ใช้แก้ได้ ให้คงค่าเดิมและอัปเดตแค่ `updated_at` (3) 🔴 เทสต์ idempotency ต้องมี 3 รอบ: รอบแรก created>0, รอบสอง created=0/updated=จำนวนเดิม, แก้ค่าที่ผู้ใช้เป็นเจ้าของแล้วรอบสาม **ค่ายังอยู่**
- **Tests/Verification:** `backend/tests/test_finance_people.py` — `test_sync_students_is_idempotent` (รอบ 1 `created == active_count`, รอบ 2 `created == 0` + `updated == active_count` + จำนวนแถวเท่าเดิม, แก้ `display_name` เป็น `'ชื่อที่ครูตั้งเอง'` แล้วซิงก์รอบ 3 ► ชื่อไม่เปลี่ยน) และ `test_sync_only_active_students` (`status='left'` ไม่ถูกสร้าง)
- **Date Added:** 2026-11-25

### 🧮 จัดสรรเงิน: คิดเป็น "สตางค์จำนวนเต็ม" และเศษจากปัดต้องไปเป็นเครดิต — ห้ามยัดเข้าบิล
- **Context/Problem:** งาน P1.5 (`services/finance/allocation.py`) ต้องแบ่งเงินสด + เครดิตลงบิลเปิดหลายใบ และ P2.1 ต้องเขียนผลชุดเดียวกับที่จอพรีวิวโชว์ — ถ้าคำนวณด้วย `float` และ/หรือมีสองโค้ดคำนวณ จะเจอ "จอโชว์หัก 500 แต่ระบบหัก 700" โดยไม่มีอะไรฟ้อง และบิล 333.33 × 3 กับเงิน 1000.00 มีเศษ 1 สตางค์ที่ต้องมีคำตอบชัดเจน
- **Root Cause:** (1) `Decimal` จาก asyncpg ต้องผ่าน `to_satang()` (quantize `ROUND_HALF_UP` แล้ว × 100) ก่อนเข้าเครื่องคำนวณทุกครั้ง — `Decimal(float)` ตรง ๆ ได้เศษ binary (2) `cash_left` จากส่วนที่บิลจ่ายครบแล้ว **ไม่ใช่**เงินที่เอาไปเพิ่มบรรทัดถัดไปได้ เพราะ `outstanding_stang` เป็นเพดาน ⇒ ถ้าไม่แปลงเป็น `credit_added` จะได้ `bill_after` ติดลบหรือสมการ `amount_received + credit_used = total_applied + credit_added` ไม่ผ่าน CHECK ของ `finance_payment_events`
- **Correct Pattern/Solution:**
  - engine เดียว = pure function ที่รับ `outstanding_stang` (ผู้เรียกรับผิดชอบหัก `paid_amount` + `written_off_amount`) และคืน plan ที่มี `_stang` ทุกยอด + `assert_plan_equation()` ปิดท้าย
  - วนบิลตาม `due_date ASC NULLS LAST, collection_id ASC` · **เงินสดก่อนเครดิตในบิลเดียวกัน** · 1 บรรทัด = 1 แหล่งเงิน
  - เศษที่เหลือ: `excess_action='credit'` → `credit_added` · `'none'` → `AllocationError("EXCESS_NOT_ALLOWED")` ตั้งแต่ preview
  - ตัวอย่างจริง: 333.33 × 3 ด้วยเงิน 1000.00 ⇒ applied 999.99 + credit_added 0.01 (ไม่หาย ไม่เกิน)
- **Rule:** (1) 🔴 เงินทุกจุดใน engine เป็น `int` สตางค์ — แปลงกลับเป็น string 2 ตำแหน่งเฉพาะตอนตอบ (2) 🔴 preview กับ commit ต้องเรียกฟังก์ชันเดียวกัน และ commit ต้องโหลดซ้ำใต้ `_lock_room_money` (preview เป็น snapshot ไม่ใช่สัญญา) (3) 🔴 warning ของนโยบายที่ผู้ใช้คาดไม่ถึง (เช่น `CREDIT_UNUSED_BECAUSE_CASH_COVERED`) ต้องมีเสมอ — ห้ามเงียบ
- **Tests/Verification:** `backend/tests/test_finance_allocation.py` — `test_rounding_never_loses_a_satang` (333.33 ×3: applied 999.99 + credit_added 0.01 = 1000.00), `test_preview_endpoint_matches_pure_function` (ยิง API จริงแล้วเทียบบรรทัดต่อบรรทัดกับ `build_allocation_plan`) และ `test_preview_does_not_write`
- **Date Added:** 2026-11-25

### 🧾 เอกสารระดับ event: `INSERT … RETURNING` ใช้ alias ไม่ได้ และ idempotency ต้องคีย์ที่ `payment_event_id` ไม่ใช่ `student_payment_id`
- **Context/Problem:** P2.1 ออกใบเสร็จ **1 ใบต่อ 1 รายการรับเงิน** (`finance_receipts.payment_event_id` ไม่ NULL, `student_payment_id` เป็น NULL, `layout_version=2`) จึงเขียน `_issue_event_receipt` เลียนแบบ `_issue_one` โดยประกาศรายการคอลัมน์ครั้งเดียว (`_EVENT_DOC_COLUMNS = "R.id, R.room_id, …"`) แล้วใช้ทั้งใน `SELECT … FROM finance_receipts R` และ `INSERT … RETURNING {_EVENT_DOC_COLUMNS}` — เทสต์ตัวแรกพังทันทีด้วย `asyncpg.exceptions.UndefinedTableError: missing FROM-clause entry for table "r"` แม้ SQL จะดูถูกทุกบรรทัด
- **Root Cause:** `RETURNING` ของ `INSERT` ไม่มี FROM clause ให้ alias `R` อ้างถึง — alias ใช้ได้เฉพาะคำสั่งที่มี `FROM finance_receipts R` จริง ⇒ ชุดคอลัมน์ "เดียวกัน" ใช้ข้ามบริบทไม่ได้ การแชร์ string เดียวจึงพังเฉพาะจุด RETURNING (SELECT ผ่าน) ทำให้ error ดูเหมือน schema ผิดทั้งที่ DDL ถูก
- **Correct Pattern/Solution:**
  ```python
  _EVENT_DOC_COLUMNS = """R.id, R.room_id, R.receipt_no, ..."""
  _EVENT_DOC_RETURNING = _EVENT_DOC_COLUMNS.replace("R.", "")  # RETURNING ไม่มี alias
  ```
  - idempotency 3 ชั้นของเอกสาร event: (1) `_find_event_document(event_id, doc_type)` ก่อนจองเลข (2) `idx_finance_receipts_event_active (payment_event_id, doc_type) WHERE payment_event_id IS NOT NULL AND deleted_at IS NULL` (3) savepoint รอบ INSERT + `except UniqueViolationError` **นอก** savepoint แล้วอ่านใบที่ชนะ
  - เลขเอกสารจองด้วย upsert `receipt_sequences … ON CONFLICT DO UPDATE … RETURNING last_seq` และ `raise` เมื่อเกิน `RECEIPT_SEQ_MAX` **ใน transaction** ⇒ เลขที่จองไปถูก rollback ไม่ถูกเผา
  - ปี พ.ศ. ใช้ `_thai_year_be(event_at)` ของ **เหตุการณ์รับเงิน** ไม่ใช่ `CURRENT_TIMESTAMP` ตอนออกเอกสาร
- **Rule:** (1) 🔴 คอลัมน์ที่แชร์ระหว่าง `SELECT … FROM t A` กับ `INSERT … RETURNING` ต้องมีสำเนาที่ไม่มี alias — เขียนคอมเมนต์กำกับไว้ (2) 🔴 อย่าเลียนแบบ `_issue_one` ตรง ๆ สำหรับเอกสารระดับ event: `student_payment_id` เป็น NULL ⇒ index เดิม (`idx_finance_receipts_tx_active`) และ unique ของ legacy **ไม่กันซ้ำให้** ต้องมี unique ของ event เอง (3) 🔴 เอกสารที่อ้าง FK ของ event ต้องอ่านกลับด้วย `payment_event_id` ไม่ใช่ `legacy_transaction_id` (DEP ของ event ผูกธุรกรรม top-up แค่แถวเดียว แต่ replay ต้องคืนใบเดิมของ event)
- **Tests/Verification:** `backend/tests/test_finance_payment_events.py` — `test_event_commits_single_bill_and_issues_one_receipt` (REC 1 ใบ `layout_version=2`, `student_payment_id IS NULL`), `test_event_uses_credit_and_cash_on_same_bill` (บรรทัด `bill` + `credit_apply` บนบิลเดียวผ่าน partial index), `test_idempotent_replay_returns_same_documents` (ยิงซ้ำ ► REC/DEP ยัง 1 ใบ, `reused=true`, notify ครั้งเดียว), `test_receipt_number_year_from_event_at` (2024-12-31T17:00Z ► `REC-2568-…`)
- **Date Added:** 2026-11-25

### 🔒 เมธอดเขียนใหม่ต้องลงทะเบียนใน `_MONEY_PATHS` และยึด `_lock_room_money` — ถ้า RBAC อยู่ใน helper ต้องเพิ่ม helper ใน `_LOCKING_HELPERS`
- **Context/Problem:** P1.2 เพิ่ม `PeopleMixin` 5 เมธอดที่เขียนข้อมูล (`create_person`/`update_person`/`delete_person`/`sync_students`/`update_settings`) แต่ไม่ได้ยึดล็อกห้อง — จับได้ตอนรัน regression ของ P2.1 (`test_money_path_list_covers_every_manage_finance_entry_point` ฟ้องทั้ง 5 ตัว) ขณะเดียวกัน P2.1 `create_payment_event` ยึดล็อกถูกต้องแต่ตัวตรวจกลับ **มองไม่เห็น** เพราะ RBAC + ล็อกอยู่ใน helper `_create_locked` ไม่ได้อยู่ในเมธอดนอก
- **Root Cause:** ตัวตรวจเป็นเชิงโครงสร้าง (อ่านซอร์ส) สองชั้น: (1) ไล่เมธอดที่มี literal `require_permission(conn, target_room_id, user_id, "MANAGE_FINANCE")` **และ** `async with conn.transaction():` ในเมธอดเดียวกัน แล้วเทียบกับ `_MONEY_PATHS` (2) สำหรับ path ที่ลงทะเบียนแล้ว บังคับว่า `await _lock_room_money(` (หรือชื่อใน `_LOCKING_HELPERS`) ต้องมาก่อน marker การเขียนเงิน ⇒ เมธอดที่แยก RBAC ไป helper จะหลุดชั้น (1) และ path ที่ไม่ลงทะเบียนจะไม่มีใครตรวจ ordering ให้เลย
- **Correct Pattern/Solution:**
  - ทุกเมธอดที่เขียนข้อมูลการเงิน (รวมทะเบียนคน/ค่าเริ่มต้นที่หน้าจอรับเงินอ่าน) ต้องมี `await _lock_room_money(conn, target_room_id)` เป็นคำสั่งแรกใน transaction หลัง RBAC
  - ลงทะเบียน `(module, Class, method)` ใน `_MONEY_PATHS` ทันทีใน PR เดียวกัน
  - ถ้าเมธอดนอก delegator ไป helper ที่ถือ RBAC + ล็อก (`create_payment_event` → `_create_locked`) ให้เพิ่มชื่อ helper ใน `_LOCKING_HELPERS` — เทสต์ `test_locking_helpers_take_the_lock_first` จะบังคับว่า helper นั้นล็อกก่อนเขียนเงินจริง
  - ⚠️ ห้ามใส่ `_confirm_single_payment` ใน `_LOCKING_HELPERS` — มัน *รับ* ล็อกต่อจากผู้เรียก ไม่ใช่ผู้ยึด
- **Rule:** (1) 🔴 PR ที่เพิ่มเมธอดเขียนการเงินต้องอัปเดต `_MONEY_PATHS`/`_LOCKING_HELPERS` ในไฟล์เทสต์เดียวกัน — ตัวตรวจชั้น (1) ไม่จับ path ที่ RBAC อยู่ใน helper (2) 🔴 helper ที่แชร์ชื่อแบบ substring (`f"{helper}("`) ห้ามตั้งชื่อขึ้นต้นด้วยชื่อในรายการเดิม (3) 🔴 อย่าปล่อย regression แดงข้ามแพ็กเกจ — failure แบบนี้คือช่อง deadlock จริง ไม่ใช่ noise
- **Tests/Verification:** `backend/tests/test_finance_money_lock.py` — ทั้งชุด 91 passed หลังเติมล็อกใน `people.py` + ลงทะเบียน `people.*`/`payment_events.create_payment_event` + `_create_locked` เป็น locking helper
- **Date Added:** 2026-11-25

### 🧾 เทมเพลต v2: dispatch ที่ `_document_context` จุดเดียว + เลย์เอาต์ snapshot ที่ไม่ JOIN บิลสด — และทะเบียนเดิมต้องกรอง `layout_version`
- **Context/Problem:** P2.2 เพิ่มเทมเพลตใบเสร็จ v2 (`_receipt_body_v2.html`) สำหรับใบ `layout_version=2` ที่มี `line_items` หลายบรรทัด (`bill_amount`/`amount_applied`/`bill_remaining`/`source`) แต่ต้องไม่แตะใบ legacy แม้ไบต์เดียว ขณะที่ `_document_context` เดิมสร้าง context รอบ "บิล" (`collection_id`, `student_payment_id`, `remaining`) ซึ่งไม่มีคีย์ของ v2 เลย และทะเบียน `GET /finance/receipts` ยังไม่รู้จักเลย์เอาต์ใหม่
- **Root Cause:** (1) context ของ legacy คำนวณ `collection_amount`/`remaining` จากบิล/แคมเปญ — ใบ v2 ไม่มีบิลเดียว ⇒ ถ้าใช้ร่วมกันจะได้ช่องว่าง/ตัวเลขผิด และถ้า JOIN `fee_collections` สด การแก้ชื่อบิลภายหลังจะเปลี่ยนกระดาษที่แจกไปแล้ว (2) `Undefined is not none` เป็น True ⇒ context v2 ที่ขาดคีย์ที่เทมเพลต `format()` จะ 500 (3) ถ้ากรอง `layout_version=1` ที่ `get_receipt` ด้วย ใบ v2 จะเปิด/พิมพ์ไม่ได้เลย
- **Correct Pattern/Solution:**
  - dispatch **ที่ `_document_context` จุดเดียว**: `if int(d.get("layout_version") or 1) >= 2: return cls._document_context_v2(d)` — เส้นทางพิมพ์ใบเดียว (`render_receipt_pdf`) และพิมพ์รวม (`_document_contexts`) ใช้ทั้งคู่ ⇒ ไม่มีทาง "พิมพ์เดี่ยวกับพิมพ์รวมได้กระดาษคนละแบบ"
  - context v2 ตั้งคีย์ legacy **ครบทุกตัว** (เป็น `None`/`[]`) บวกคีย์ v2 (`credit_used`, `credit_added`, `amount_received`, `balance_before/after`, `channel_text`, `body_template`) ⇒ partial ใหม่ใช้ `is not none` กับทุกช่องได้โดยไม่ต้อง default
  - `body_template` = ทางแยกของ partial (ไม่ใช่ `is_receipt`) — v2 REC/DEP → `_receipt_body_v2.html`, ชนิด v2 อื่นที่ยังไม่มีเทมเพลตถอยไป partial เดิม + `logger.warning` ครั้งเดียวต่อ doc_type (พิมพ์ได้ ดีกว่า 500)
  - ยอดบนใบ: แถว "รวมทั้งสิ้น" พิมพ์ `d.amount` (ค่าที่บันทึก) **ไม่ใช่ผลบวกของบรรทัดที่แสดง** — ตัดเกิน 20 บรรทัดแล้วยอดยังถูก; คำอ่านคิดใหม่จาก `baht_text(amount)` ไม่เชื่อ `amounts_in_words` ใน snapshot
  - ทะเบียนเดิม: `get_receipts` เพิ่ม `AND R.layout_version = 1` **ที่เดียว** — `get_receipt` **ห้ามกรอง** ไม่งั้นใบ v2 เปิด/พิมพ์ไม่ได้
  - `ReceiptLineItem.amount` ต้องเป็น `Optional[float]` (snapshot v2 มี `amount_applied` ไม่มี `amount`) และ `ReceiptDetailResponse` ต้องประกาศ `layout_version` — `response_model` ตัดฟิลด์ที่ไม่ได้ประกาศทิ้งเงียบ ๆ
- **Rule:** (1) 🔴 เอกสาร v2 พิมพ์จาก snapshot (`line_items` + `document_meta`) เท่านั้น — ห้าม JOIN บิล/แคมเปญสด (2) 🔴 dispatch อยู่ที่ `_document_context` จุดเดียว ห้ามสร้างสาขาที่สามใน partial legacy (3) 🔴 ทะเบียน = กรอง layout 1 / detail = ไม่กรอง (4) 🔴 เพิ่มฟิลด์ใน response ต้องประกาศใน Pydantic model ด้วย ไม่งั้นถูกตัดทิ้ง
- **Tests/Verification:** `backend/tests/test_finance_receipt_v2_template.py` — `test_v2_context_uses_snapshot_not_live_bill` (แก้ `fee_collections.title` แล้วพิมพ์ซ้ำ ► ชื่อเดิม), `test_v2_dispatch_selects_v2_body`, `test_legacy_receipt_context_unchanged`, `test_legacy_receipt_html_byte_stable`, `test_registry_hides_v2_documents` (ทะเบียนเห็นเฉพาะ layout 1 แต่ `get_receipt` คืนใบ v2), `test_v2_deposit_html_prints_balance`, `test_v2_body_handles_missing_optional_keys`, `test_font_faces_count_still_two`
- **Date Added:** 2026-11-25

### 💸 หน้าจอรับเงิน v2: `idempotency_key` เกิดตอนกดครั้งแรก และพรีวิวที่ช้ากว่าการพิมพ์คือยอดที่ผิด
- **Context/Problem:** P2.3 สร้าง `ReceiveMoneyModal` ที่ยิง `POST /finance/payment-events/preview` ระหว่างพิมพ์ (debounce 350ms) แล้ว commit ด้วย `POST /finance/payment-events` — ระหว่างทางมีกับดัก 4 ข้อที่ทำให้ "เงินถูกบันทึกผิด" ไม่ใช่แค่หน้าจอเพี้ยน: (1) สร้าง `idempotency_key` ตอนเปิดแผ่น ⇒ ผู้ใช้แก้ยอดแล้วกดยืนยัน คีย์ยังตรงกับรอบที่ไม่ได้ส่ง ⇒ เน็ตหลุดแล้วกดซ้ำได้รายการเดิมทั้งที่ยอดเปลี่ยน (หรือแย่กว่า: สร้างใหม่ทุก retry ⇒ เงินก้อนเดียวเขียนสองรอบ) (2) พรีวิวที่ยิงไม่ทันกันแล้วตอบกลับสลับลำดับ ⇒ ตารางจัดสรรที่เห็นเป็นของค่ายอดเก่า แต่ปุ่มยืนยันส่งยอดใหม่ (3) ใช้ `type="number"` ⇒ ล้อเมาส์/ลูกศรเปลี่ยนยอดเงินได้โดยไม่ตั้งใจ (4) ระหว่าง commit มีคนอื่นปิดบิล ⇒ commit ตอบ 409 ซึ่งถ้าเงียบแล้วกดซ้ำด้วยยอดเก่าจะได้ error ซ้ำไม่จบ
- **Root Cause:** ทุกข้อคือ "สถานะที่ผู้ใช้เห็น" กับ "ข้อมูลที่ backend จะเขียน" ถูกแยกจากกันโดยไม่มีตัวกลางยืนยัน: คีย์ idempotency เป็นสัญญาระดับ **การกด 1 ครั้ง** (ไม่ใช่ระดับฟอร์ม ไม่ใช่ระดับ modal), preview เป็น **snapshot** ที่หมดอายุได้ทันทีที่ข้อมูลบิลเปลี่ยน, และ `<input type=number>` ให้เบราว์เซอร์แก้ค่าด้วยการเลื่อนโดยไม่ผ่าน `input` event ตามที่คาด
- **Correct Pattern/Solution:**
  - `MoneyInput.vue`: `type="text"` + `inputmode="decimal"` + sanitize เอง (เลข + จุดเดียว + ทศนิยม ≤2 **ตัดทิ้งไม่ปัด**) — ค่าว่าง/`.` เดี่ยว = `null` ไม่ใช่ 0; blur จัดรูปด้วย `formatAmount`, focus ถอด comma เพื่อให้เคอร์เซอร์ทำงาน
  - debounce 350ms + `createLatestGuard` ของ preview: เปลี่ยนยอด/ติ๊กเครดิต/เลือกบิล ⇒ **ล้าง `preview` ทันที** (ปุ่มยืนยันปิด) แล้วค่อยยิงใหม่ ⇒ ไม่มีทางกดยืนยันด้วยผลพรีวิวที่ล้าสมัย
  - `attemptKey.value ??= newIdempotencyKey()` **เฉพาะใน `submit()`** — คงค่าเดิมเมื่อล้มเหลว/409, ตั้ง `null` เฉพาะสำเร็จหรือปิดแผ่น/เปลี่ยนนักเรียน
  - 409 จาก preview **หรือ** commit ⇒ `getIndividualAccount` ใหม่ + พรีวิวใหม่ + บอกผู้ใช้ว่าบิลเปลี่ยน — ห้าม resubmit เงียบ ๆ ด้วยยอดเก่า; `403/404` แยกข้อความ ไม่ยัดเป็น error กลาง
  - ยอดรวมท้ายตาราง (`BillAllocationTable`) ใช้ `total_applied/credit_used/credit_added` จาก **ผลพรีวิว** ไม่ใช่ผลบวกบรรทัดที่แสดง (engine อาจจัดสรรบิลที่หน้าจอยังไม่รู้จัก)
  - เครดิตล้วน (`receipt_no = null`) ⇒ ไม่มีปุ่มดาวน์โหลด REC และ hint บอกเหตุผล; เงินทุกช่องใน payload เป็น string 2 ตำแหน่ง (`roundMoney(x).toFixed(2)`) ไม่ใช่ number
- **Rule:** (1) 🔴 คีย์ idempotency = ต่อ "การกดยืนยัน 1 ครั้ง" — สร้างใน `submit()` เท่านั้น และห้ามสร้างใหม่ใน retry (2) 🔴 เปลี่ยน input ใด ๆ ของพรีวิวต้องล้าง `preview` ก่อนยิงใหม่ — ปุ่มยืนยันต้องผูกกับผลพรีวิวล่าสุดเสมอ (3) 🔴 409 = โหลดใหม่ ห้ามส่งซ้ำด้วยยอดเดิม (4) 🔴 เงินทุกช่องกรอกผ่าน `MoneyInput` ไม่ใช่ `<input type="number">` (5) 🔴 ยอดรวมบนจอต้องมาจาก backend ไม่ใช่บวกเอง
- **Tests/Verification:** `frontend/src/components/finance/__tests__/ReceiveMoneyModal.spec.ts` (debounce 350ms ยิงครั้งเดียวด้วยยอดล่าสุด, retry ใช้ key เดิม + payload ครบ, 409 ⇒ โหลดบัญชี/พรีวิวใหม่, เครดิตล้วนไม่มีปุ่ม REC), `MoneyInput.spec.ts` (ตัดทศนิยมที่ 3, ค่าว่าง = null, blur จัดรูป, ค่าภายนอกสะท้อนเข้าช่อง), `BillAllocationTable.spec.ts` (totals จาก backend, แยกเงินสด/เครดิต, โหมด manual), `src/services/__tests__/finance.spec.ts` (URL preview/commit + ไม่ใช่ `/payments/batch`)
- **Date Added:** 2026-11-25

### 📱 PromptPay QR: CRC16 ต้องคำนวณรวม `"6304"` และ "เลขที่เก็บใน DB" กับ "เลขที่ส่ง API" เป็นคนละรูปแบบ
- **Context/Problem:** P2.4 สร้าง PromptPay QR จาก server (`services/finance/qr.py` + `segno`) โดยเก็บเลขพร้อมเพย์ใน `finance_payment_channels.promptpay_id_masked` เพราะ schema 0012 ไม่มีคอลัมน์ full ID — ระหว่างทำมี 5 กับดักที่ทำให้ "QR สแกนไม่ผ่าน" หรือ "เลขเต็มหลุด API" โดยไม่มี error ให้เห็น:
  (1) คำนวณ CRC ก่อนต่อ tag `63` ⇒ ได้เลข 4 หลักที่ไม่ตรงกับที่ธนาคารตรวจ (payload ดูสมบูรณ์ทุกไบต์)
  (2) เบอร์ `0812345678` ใส่ tag `01` ตรง ๆ ⇒ ต้องแปลงเป็น `0066` + 9 หลัก (13 หลัก) ก่อน
  (3) `segno.make_qr()` **ไม่รับ kwarg `micro`** (มีเฉพาะ `segno.make`) ⇒ TypeError ตอนเรียก ไม่ใช่ตอน import
  (4) mask หลังเก็บ: คอลัมน์ชื่อ `promptpay_id_masked` แต่เก็บ **canonical เต็ม** ⇒ ถ้า `SELECT` แล้วส่ง dict ตรง ๆ เลขจะหลุดทุก endpoint
  (5) 🔴 **อักขระล่องหนจาก copy/paste** (ZWSP `U+200B`, BOM `U+FEFF`, soft hyphen `U+00AD`) ติดมากับเลข 15 หลักที่ "ดูเหมือนตัวเลขล้วน" ⇒ `_DIGITS_ONLY.fullmatch` ล้ม และผู้ใช้เห็น "ต้องเป็นตัวเลขล้วน" ทั้งที่ตาพิมพ์ถูก (เคสจริง 2026-12-01: e-wallet 15 หลักที่ผู้ใช้ copy มาจากเอกสารอื่น) — `str.strip()` **ไม่** กำจัด U+200B เพราะไม่ใช่ whitespace
- **Root Cause:** EMVCo กำหนดให้ CRC คำนวณจากข้อมูล **รวม tag และความยาวของฟิลด์ CRC เอง**; ช่องทางมือถือของ PromptPay ใช้รหัสประเทศ `0066` ไม่ใช่ `0`; และชื่อคอลัมน์ใน migration สื่อความหมายไม่ตรงกับเนื้อหา (ข้อจำกัดที่บันทึกไว้ใน brief P2.4 — ถ้าต้องการ mask at-rest จริงต้องเพิ่มคอลัมน์ใน migration 0014 ไม่ใช่แก้ 0012)
- **Correct Pattern/Solution:**
  - `with_crc_tag = "".join(parts) + "6304"` → `crc16_ccitt(with_crc_tag.encode("ascii"))` → ต่อท้าย `f"{crc:04X}"` (ตัวพิมพ์ใหญ่ ไม่มี `0x`)
  - `normalize_promptpay_id`: ตัดช่องว่าง/`-` **และอักขระ Unicode category `Cf`** (`unicodedata.category(ch) != "Cf"` — ZWSP/BOM/soft hyphen/RLM ฯลฯ), แปลงเลขไทย `๐–๙` และ fullwidth `０–９` เป็น ASCII, แล้ว 10 หลักขึ้นต้น `0` หรือ 11 หลักขึ้นต้น `66` → `"0066" + 9 หลัก`; 13/15 หลักเก็บตามเดิม; อื่น ๆ → `QrError("INVALID_PROMPTPAY_ID")`
  - shaping ทุกครั้ง: `mask_promptpay_id(canonical)` (0066 → `081-XXX-5678`, 13 → `*********0123`, 15 → `***********2345`) และ `mask_account_number` (เก็บ 4 ท้าย) — เขียนลง `new_values`/`old_values` ของ audit ด้วยค่าที่ mask แล้วเท่านั้น
  - `qr_mode` เป็นตัวตัดสิน: `open` + amount → `QR_MODE_MISMATCH`, `fixed` + ไม่มี amount → `QR_MODE_MISMATCH`, ยอดต้อง quantize 2 ตำแหน่งไม่เปลี่ยนค่า (>0, ≤99,999,999.99)
  - `render_qr_svg` = `segno.make_qr(payload, error="m")` + `save(kind="svg", xmldecl=False, border=2, scale=4)`; route ตอบ `image/svg+xml` + `Cache-Control: no-store`
  - preview QR คืนเฉพาะ `{"svg": …}` — **ห้ามคืน payload** แม้ api-v2 §5 จะระบุ (payload มีเลขเต็ม)
  - active ≤ 3 + primary 1 ตัว: นับ/เคลียร์ใต้ `_lock_room_money` ใน transaction เดียวกัน และ `UPDATE … is_primary=FALSE` **ก่อน** insert/update ตัวใหม่ (partial unique ชนทันทีถ้าสลับลำดับ) — ลงทะเบียน 3 เมธอดใน `_MONEY_PATHS` ด้วย
- **Rule:** (1) 🔴 CRC ของ EMVCo คำนวณรวม `"6304"` เสมอ — ใช้ golden vector ล็อกไว้ในเทสต์ (2) 🔴 เบอร์มือถือต้อง canonical 13 หลัก `0066…` ก่อนใส่ tag `01` (3) 🔴 ห้ามคืน `promptpay_id_masked`/`account_number_masked` จาก DB ตรง ๆ — ต้องผ่าน mask ทุกครั้ง (4) 🔴 `segno.make_qr` ไม่มี `micro`; ถ้าต้องบังคับ bust ใช้ `segno.make(..., micro=False)` (5) 🔴 ห้าม log payload/เลขเต็ม แม้ใน audit (6) 🔴 ข้อมูลตัวเลขที่ผู้ใช้ **copy/paste** เข้ามาต้องกำจัด `Cf` ก่อนตรวจรูปแบบเสมอ — `strip()` ไม่พอ
- **Tests/Verification:** `backend/tests/test_finance_qr.py` (CRC `b"123456789"` = 0x29B1, golden open/fixed 100.00/1250.50, เบอร์ 5 รูปแบบ → canonical เดียว, e-wallet 15 หลักที่ปน ZWSP/BOM/soft hyphen/เลขไทย/fullwidth → canonical เดียว, mask ไม่มีเลขเต็ม, amount/mode guards, SVG ไม่มี `<script>`), `backend/tests/test_finance_payment_channels.py` (mask ใน DB/response/audit, custom_qr 400, active ≤ 3, primary 1 ตัว + promote, QR 400 เมื่อปิดใช้งาน/ไม่ใช่พร้อมเพย์/open+amount/fixed ไม่มี amount, `no-store`, QR ไม่เขียน DB, RBAC, soft delete, concurrency 2 คำขอ)
- **Date Added:** 2026-11-25

### 💳 ฟอร์มแก้ไขข้อมูลที่ API คืนมาแบบ mask: "เว้นว่าง" ต้องละคีย์ ไม่ใช่ส่ง `null`
- **Context/Problem:** P2.5 ทำแท็บ “ช่องทางชำระเงิน” ในหน้า `/finance/settings` ให้แก้เลขบัญชี/เลขพร้อมเพย์ได้ แต่ backend (P2.4) คืนแค่ `account_number_masked`/`promptpay_id_masked` เพราะเก็บเลขเต็มไว้ใช้สร้าง QR — ระหว่างทำมี 4 กับดักที่ทำให้ “แก้ชื่อช่องทาง” แล้วบัญชีพัง:
  (1) prefill ค่า mask ลงช่องกรอก ⇒ กดบันทึกแล้ว backend เก็บ `081-XXX-5678` เป็นเลขจริง
  (2) ส่ง `{ promptpay_id: null }` เพราะคิดว่า “ไม่ได้แก้” ⇒ backend `exclude_unset` ตีความเป็น “ล้างค่า”
  (3) ใช้ `isAdmin` gate ปุ่ม ⇒ เหรัญญิกที่มี `MANAGE_FINANCE` แต่ไม่ใช่แอดมินมองเห็นแต่กดไม่ได้
  (4) แสดง SVG ด้วย `v-html` หรือค้าง object URL ⇒ XSS ในอนาคต / Blob ค้างหน่วยความจำ
- **Root Cause:** response ของ endpoint ที่อ่าน (GET) เป็น **สแนปช็อตที่ mask แล้ว** ไม่ใช่ค่าที่แก้ได้ — ฟอร์ม edit ต้องถือว่า “ช่องลับไม่รู้ค่าเดิม” และใช้สัญญา `exclude_unset` ของ PATCH เป็นกลไกคงค่าเดิม; ส่วนสิทธิ์เขียนเป็นของ service ไม่ใช่บทบาทแอดมินของหน้า
- **Correct Pattern/Solution:**
  - ช่อง `account_number`/`promptpay_id` ตอนแก้ = `''` เสมอ + `placeholder` เป็นค่า mask + hint “เว้นว่าง = คงเลขเดิม”
  - payload update สร้าง object ด้วยมือ: ใส่ `account_number`/`promptpay_id` **เฉพาะเมื่อผู้ใช้กรอก** (`if (form.x.trim()) payload.x = form.x.trim()`); ห้ามส่ง `*_masked` กลับทุกกรณี
  - สร้างใหม่ (POST) ต่างจากแก้: ส่งฟิลด์ทุกตัวตามชนิด ฟิลด์ที่ไม่ใช้ = `null` และใส่เลขเต็มที่ผู้ใช้พิมพ์
  - `is_primary` ต้องมาคู่ `is_active` — ปุ่ม “ตั้งเป็นหลัก” disable เมื่อ inactive และ `@change` บน checkbox เปิดใช้งานยกเลิก primary ให้เอง
  - ปุ่มเขียนทุกปุ่ม gate ด้วย `authStore.canManageFinance`; QR/รายการเปิดให้สมาชิกอ่าน (`require_member`)
  - QR: `responseType: 'blob'` → `URL.createObjectURL` → `<img :src>` (**ห้าม `v-html`**); revoke ใน `closeQr()` ที่เรียกจาก `@close`, `onBeforeUnmount` และก่อนสร้างใหม่; fixed ต้องกรอกยอด (text + `inputmode=decimal` + ตรวจ ≤2 ตำแหน่ง) ก่อนเรียก API, open ไม่ส่ง `amount`
  - `active ≤ 3`: ปุ่มเพิ่ม disable เมื่อครบ, การเปิดช่องทางที่ 4 ฟ้องก่อนยิง API — แต่ยัง show 400 จาก backend (มีคนแก้พร้อมกัน) และ reload หลัง error ทุกครั้ง
  - แท็บใช้ `AppTabs v-model` + `settingsTab` เป็น `ref` local; เนื้อหาเดิมทั้งหมดอยู่ใน `<template v-if="settingsTab === 'general'">` — ต้องไม่ย้าย/รีเซ็ต state ของกระเป๋า/หมวดหมู่
- **Rule:** (1) 🔴 ห้าม prefill ค่า `*_masked` ลงช่องกรอกหรือส่งกลับ backend (2) 🔴 ฟิลด์ลับที่เว้นว่าง = **ละคีย์ออก** ไม่ใช่ `null` (3) 🔴 QR ต้องแสดงผ่าน `<img>` + object URL และ revoke ทุกเส้นทาง (4) 🔴 ปุ่มเขียนการเงินใช้ `canManageFinance` ไม่ใช่ `isAdmin` (5) 🔴 ปุ่มทำลายข้อมูล (ลบ) ต้องอยู่ใน `RowActionMenu` ไม่ติดกับ “แก้ไข”
- **Tests/Verification:** `frontend/src/components/finance/__tests__/PaymentChannelsSettings.spec.ts` (mask-only render, ซ่อนปุ่มเขียน, disable ที่ 3, เปิดที่ 4 ไม่ยิง API, payload สร้าง PromptPay ครบ, แก้แล้วไม่มี key `promptpay_id`/`account_number`, เปลี่ยนชนิดไม่ได้, ลบต้องยืนยัน + reload, ตั้งหลัก, QR open ไม่ส่ง amount, fixed ต้องมียอด, revoke ตอนปิด, badge, error+retry), `frontend/src/services/__tests__/finance.spec.ts` (URL ทั้ง 5 + `responseType=blob` + `amount=250.50`) — `npm run test:unit` 504 ผ่าน
- **Date Added:** 2026-11-25

### 🧾 ใบแจ้งหนี้ v2 + ใบรับทราบยอดค้าง: ถ้อยคำบนกระดาษเป็นสัญญา และ `response_model` เติมฟิลด์ให้เอง
- **Context/Problem:** P2.6 เปลี่ยน INV เป็น `layout_version=2` (snapshot ช่องทาง ≤3 + QR + ACK ใหม่) แล้วเทสต์เดิม 3 ตัวแดงทั้งที่ข้อมูลถูก: (1) `test_line_items_survive_the_jsonb_round_trip` — Pydantic เติมฟิลด์ optional ของ `ReceiptLineItem` (9 ตัว: `cash_amount`, `bill_remaining`, …) ให้ทุกบรรทัด ⇒ `set(items[0])` ของใบแจ้งหนี้ไม่ใช่ `{title, amount, due_date}` อีก (2) `test_get_receipt_detail_and_list_filters` — ทะเบียนกรอง `layout_version = 1` ⇒ INV v2 ที่เพิ่งออกหายจากรายการทั้งที่ผู้ใช้กดออกสำเร็จ (3) `test_invoice_pdf_uses_billing_wording_not_receipt_wording` — เทมเพลต v2 เขียน "เรียน" และไม่มี "เรียกเก็บจาก"/"ผู้รับแจ้ง" ทั้งที่มาตรฐาน A4 (ฟอร์ม INV) ใช้สองคำนี้คำต่อคำ
- **Root Cause:** (1) `response_model` เป็น **ตัวกรอง + ตัวเติมค่า default** ไม่ใช่แค่ตัดฟิลด์ — การเพิ่มฟิลด์ optional ให้โมเดลเดียวที่รับสองรูปข้อมูล (legacy 3 คีย์ / v2 หลายคีย์) ทำให้รูปแคบเปลี่ยนรูปเงียบ ๆ; (2) P2.2 ตั้งสมมติฐาน "ทะเบียนเดิมใช้เลย์เอาต์เดิม ⇒ ซ่อน v2 ทั้งหมด" แต่ P2.6 ทำให้ INV เป็น v2 ⇒ สมมติฐานกลายเป็น "ผู้ใช้ออกใบแล้วหาไม่เจอ"; (3) ป้ายบนกระดาษไม่ใช่แค่สไตล์ — เทสต์เดิมยึดถ้อยคำของ **แบบฟอร์ม A4** ("เรียกเก็บจาก" = ผู้ถูกเรียกเก็บ, "ผู้รับแจ้ง" = ผู้ได้รับ **การแจ้ง** ไม่ใช่ผู้รับเงิน) ⇒ เทมเพลตที่คิดถ้อยคำเองทำให้สัญญากับเอกสารมาตรฐานแตกระหว่างเฟส
- **Correct Pattern/Solution:**
  - `line_items: Optional[List[Union[ReceiptInvoiceLineItem, ReceiptLineItem]]]` — ตัวแรก `model_config = ConfigDict(extra="forbid")` มี 3 คีย์เดิม วาง **ซ้าย** (แคบก่อนกว้าง): dict ใบแจ้งหนี้จับตัวแรกและ serialize 3 คีย์; dict v2 มีคีย์เกิน ⇒ fail ⇒ ตกไปตัวที่สองและได้ฟิลด์ครบเหมือนเดิม ห้ามแก้เทสต์เดิมเพื่อตามโมเดล
  - ทะเบียนเดิม: `AND (R.layout_version = 1 OR R.doc_type = 'invoice')` — INV ต้องเห็นเพราะเป็นทางเดียวที่ผู้ใช้ตามหาใบที่เพิ่งออก; REC/DEP v2 ยังซ่อน (P2.2 test ยึด) จน P5.1/P5.2 registry ใหม่มาแทน
  - `_document_context_invoice_v2` ต้อง re-hydrate คีย์ legacy ที่ `_document_context_v2` ตั้งเป็น `None` เสมอ — เคสจริง: `collection_title` ("ยอดค้างชำระรวม N รายการ") ถูกสร้างใน `_shape_receipt_detail` แต่ context v2 ล้างทิ้ง ⇒ ใบหายหัวข้อ
  - ถ้อยคำ INV ยึด A4: `<td class="k">เรียกเก็บจาก</td>` + ท้ายใบ "ต้นฉบับ — สำหรับผู้รับแจ้งเก็บไว้ตรวจสอบยอด"; **ห้าม** ใส่ "ผู้รับเงิน" (คนละคำกับ "ผู้รับแจ้ง") และไม่เพิ่มช่องเซ็นผู้รับ
- **Rule:** (1) 🔴 เพิ่มฟิลด์ optional ให้โมเดลที่รับหลายรูปข้อมูล = ต้องแยก subtype ด้วย `extra="forbid"` แล้ว Union เรียงแคบ→กว้าง (2) 🔴 เปลี่ยน layout ของเอกสารชนิดใด ต้องทบทวนตัวกรองทะเบียนของชนิดนั้นทันที — "ซ่อน v2" ไม่ใช่กฎถาวร (3) 🔴 context v2 ต้องตั้งคีย์ legacy ครบ **ด้วยค่าจริง** ไม่ใช่ `None` เมื่อแถวยังมีค่านั้น (4) 🔴 ป้ายบนกระดาษลอกจากมาตรฐาน A4 คำต่อคำ; "ผู้รับแจ้ง" ≠ "ผู้รับเงิน"
- **Tests/Verification:** `backend/tests/test_finance_invoice_channels_ack.py` (snapshot ≤3/primary first, mask, QR fixed/open, 400 ไม่เผาเลข, ACK total/entries/ไม่ขยับเงิน/idempotent/all-or-nothing), `test_finance_invoices.py` (line item 3 คีย์), `test_finance_receipts.py` (ทะเบียนเห็น INV, ถ้อยคำ INV), `test_finance_receipt_v2_template.py`
- **Date Added:** 2026-11-25

### 📥 รับเงินหลายคน: แยก "core ของ event" ออกจาก RBAC โดยไม่ให้เส้นเดิมเปลี่ยนไบต์ + มอนคีย์ปิดแค่ทางเดียว
- **Context/Problem:** P2.7 ต้องให้ bulk เรียก "เนื้อใน" ของ `create_payment_event` (P2.1) ซ้ำหลายคน **ใน transaction เดียว** แต่ระหว่างทำมี 5 กับดักที่ทำให้เงินผิดหรือเทสต์หลอกตัวเอง:
  (1) จะเรียก `create_payment_event` ตรง ๆ ต่อคนไม่ได้ — มันเปิด `conn.transaction()` เองและ publish Discord เอง ⇒ transaction ซ้อน + แจ้งเตือน N ครั้ง
  (2) ถ้าคัดลอกเนื้อในมาไว้ใน `bulk_receive.py` สองสำเนาจะเพี้ยนจากกันเงียบ ๆ (เงินส่วนที่คัดลอกพลาด = ไม่มีอะไรฟ้อง)
  (3) เทสต์ numbering-rollback แดงด้วย `AttributeError: type object 'PaymentEventsMixin' has no attribute '_display_name'` — ทั้งที่โค้ดถูก
  (4) `reference_no` เป็น index ไม่ใช่ unique ⇒ ถ้าเช็ค replay ด้วย `SELECT` เฉย ๆ สองคำขอพร้อมกันจะผ่านทั้งคู่
  (5) `api.ts` แปลง `detail` เป็น `String(...)` ⇒ error รายคนกลายเป็น `"[object Object]"` และเขียนทับ object เดิม ⇒ หน้าจอไฮไลต์แถวที่พังไม่ได้
- **Root Cause:** เส้นเดี่ยว (`_create_locked`) ถือกติกา 3 อย่างที่ขาดไม่ได้ — **RBAC**, **`_lock_room_money`**, **idempotency** — แต่เนื้อในตั้งแต่ตรวจนักเรียนจนออก REC/DEP เป็นของกลางที่ bulk ใช้ซ้ำได้; การแยกต้องเลือกให้ "ของกลางไม่ทำ RBAC/ล็อก/แจ้งเตือน" และ caller ทุกเส้นต้องทำเอง · ส่วน `cls._display_name` resolve ผ่าน MRO ของคลาสที่ **ผูก** ไว้ ⇒ patch ที่ mixin ให้ `cls` เป็น mixin ไม่ใช่ `FinanceService`
- **Correct Pattern/Solution:**
  - `PaymentEventsMixin._commit_payment_event_locked(conn, *, target_room_id, req, …, reference_no=None)` = เนื้อในล้วน **caller ถือ `_lock_room_money` แล้ว**; คืน `(result, notify_payload)` และ **ไม่ publish** · `_create_locked` เหลือ RBAC → lock → idempotency → เรียก core → `_get_room_server_id` → คืน 3 ค่าเท่าเดิม (ไบต์ของ P2.1 ไม่เปลี่ยน)
  - `BulkReceiveMixin.create_bulk_payment_events` = conn → `require_permission(MANAGE_FINANCE)` → `_lock_room_money` **ครั้งเดียว** → วน `_commit_payment_event_locked` ต่อคนใน `conn.transaction()` เดียว → `ActionService.notify_payments_confirmed` **ครั้งเดียวหลัง commit** → audit `PAYMENT_EVENT_BULK`; ล้มกลางทาง = เขียน failed audit บน conn ใหม่แล้ว raise (ทั้งรอบ rollback)
  - คีย์ย่อยต่อคน `f"{bulk_key[:48]}:{student_id}"` (≤64) จากคีย์ของรอบเดียว — retry ยิงคีย์เดิม ⇒ replay ไม่ใช่เงินซ้ำ
  - replay ตรวจคู่: `SELECT id, idempotency_key, reference_no, status … WHERE room_id=$1 AND (reference_no=$2 OR idempotency_key = ANY($3))` ใต้ล็อกห้อง; `reused=true` **เฉพาะเมื่อ** เจอคีย์ครบทุกคน + `reference_no` ตรงทุกแถว + ทุกแถว active; เจอบางส่วน/เลขไม่ตรง = 409 (`IDEMPOTENCY_KEY_CONFLICT` / `REFERENCE_NO_CONFLICT`) ไม่ใช่ replay
  - `event_at` ทั้งรอบจาก `SELECT CURRENT_TIMESTAMP` **ครั้งเดียว** (ปี พ.ศ. บนใบเสร็จของทุกคนต้องตรงกัน) · `start_time` ส่ง `None` ต่อ item เพื่อให้ core ใช้เวลาเริ่มของตัวเอง
  - แปลง error รายคน: `AllocationError.code in {BILL_NOT_OPEN, BILL_CHANGED}` → 409, อื่น ๆ → 400, ทั้งหมดห่อ `BulkPaymentFailure` ที่พก `student_id`; router แปลงเป็น `detail = {code:'BULK_ITEM_FAILED', message, student_id, item_code}` (object) ⇒ frontend ไฮไลต์แถวได้
  - เทสต์ที่ต้อง patch method: ใช้ `FinanceService._commit_payment_event_locked` (คลาสที่มี MRO ครบ) **ไม่ใช่** `PaymentEventsMixin._…`
  - `api.ts`: `detail` ที่เป็น object (ไม่ใช่ array) → `error.message = detail.message` แต่ `response.data.detail` **คง object เดิม** (array 422 ยังรวมเป็นข้อความเหมือนเดิม) — ฟังก์ชันที่ใช้ `String(obj)` ต้องมีข้อยกเว้นนี้ ไม่งั้น `"[object Object]"`
  - UI ตาราง: `MoneyInput` บังคับ `label` ⇒ ในแถวตารางใช้ `<input inputmode="decimal" aria-label="ยอดที่ต้องเก็บของ …">` ธรรมดา; เพิ่ม `aria-label` ให้ checkbox/toggle ทุกตัวเพื่อให้เทสต์อ้างได้ (ไม่พึ่ง index ของ input)
  - พรีวิวรายคน (`Promise.allSettled`) ต้องถูก **ล้างทั้งชุด** เมื่อยอด/ติ๊ก/ตัวเลือกเปลี่ยน — ไม่งั้นยืนยันด้วยยอดที่ยังไม่เคยตรวจ
- **Rule:** (1) 🔴 ฟังก์ชัน core ที่แยกไว้ห้ามทำ RBAC/ล็อก/แจ้งเตือนเอง — เป็นหน้าที่ caller (2) 🔴 patch method ของ mixin ในเทสต์ต้องอ้างผ่าน `FinanceService` (3) 🔴 replay ต้องตรงทั้งชุดคีย์ + reference + active; เจอบางส่วน = 409 ห้ามเดาว่า replay (4) 🔴 `reference_no` ไม่ unique ใน DB — ตรวจใต้ล็อกห้องเสมอ (5) 🔴 อย่าให้ `String(object)` เล็ดลอดเป็นข้อความ error ของเงิน
- **Tests/Verification:** `backend/tests/test_finance_bulk_receive.py` 17 ตัว (event/REC ต่อคน, reference/event_at เดียว, all-or-nothing, numbering rollback, duplicate student, replay ผ่าน API ซ้ำ, reference conflict, notify ครั้งเดียว/ไม่แจ้งตอน replay, เครดิตล้วนไม่มี REC, ผสมเงินสด+เครดิต, ยอด 0 ไม่มีเครดิต, RBAC, ช่องทาง null, กระเป๋าต่างห้อง, เพดาน 100, error พก `student_id`), `frontend/src/components/finance/__tests__/BulkReceiveSheet.spec.ts` 8 ตัว, `src/services/__tests__/apiErrors.spec.ts` (+1 object detail)
- **Date Added:** 2026-11-25

### 👜 เงินสดรอส่งมอบ: กระเป๋าคือแถวปกติของ `finance_accounts` — idempotency ต้องพึ่ง journal metadata
- **Context/Problem:** P3.1 ทำ "เงินสดรอส่งมอบ" (custody) ซึ่งมี 5 กับดักที่ทำให้ยอด/journal เพี้ยนได้:
  (1) ถ้าคิดว่า custody เป็น "บัญชีแยกประเภทใหม่" จะต้องเพิ่ม ledger 11003 แล้ว reconciliation/`_scan_account_diffs` ทั้งชุดไม่รู้จักมัน
  (2) ถ้าเขียน `finance_transactions` ตอนส่งมอบ dashboard/งบประมาณจะนับเป็นรายรับ+รายจ่ายซ้ำ
  (3) partial unique `idx_finance_accounts_custody_owner` **ไม่ครอบ** แถวที่ `deleted_at` ไม่ null ⇒ INSERT ใหม่จะกลายเป็นกระเป๋าสองใบต่อคนในสายตาประวัติ
  (4) `finance_custody_handovers` (migration 0012) **ไม่มี** `idempotency_key` ⇒ ถ้า retry ด้วยคีย์เดิมจะได้แถวใหม่ + ยอดขยับซ้ำ
  (5) void ที่ void journal เดิมอย่างเดียว (ไม่เขียนใบกลับรายการ) ทำให้ยอดบัญชีไม่ตรงกับ journal
- **Root Cause:** custody ไม่ใช่แนวคิดบัญชีใหม่ — เป็น**แถวกระเป๋าปกติ**ที่ระบุเจ้าของชัดเจน (`is_custody` + `owner_person_id`) การส่งมอบจึงเป็นการโอนสินทรัพย์→สินทรัพย์ที่ใช้ machinery เดิมทั้งชุด; ส่วน idempotency ที่สคีมาไม่ได้รองรับต้องเก็บที่ **metadata ของ journal** ซึ่งถูกสร้างใน transaction เดียวกันและมี room lock serialize ให้อยู่แล้ว
- **Correct Pattern/Solution:**
  - กระเป๋า custody = `INSERT finance_accounts (…, is_custody=TRUE, is_primary=FALSE)`; **ห้ามตั้ง `is_primary`** (partial unique `(room_id, account_kind)` จะชนกระเป๋าหลัก)
  - `_ensure_custody_account_locked` = หาแถว active → ถ้าไม่มี หาแถว soft-deleted ยอด 0 แล้ว **ฟื้น** (`deleted_at=NULL`) → ถ้ายอดไม่ 0 คืน 409 → ค่อย INSERT ใหม่
  - handover: RBAC → `_lock_room_money` → idempotency (`journal_entries.metadata->>'idempotency_key'` + `status='active'`) → ล็อกกระเป๋าครั้งละชุด `WHERE id = ANY(...) ORDER BY id FOR UPDATE` → guard ยอดต้นทาง **ก่อน UPDATE** → `UPDATE balance ±` (ให้ DB คำนวณ DECIMAL) → `INSERT finance_custody_handovers` → `_insert_journal_entry(reference_type='custody_handover', lines=[Dr to, Cr from])` → ผูก `journal_entry_id`
  - **ห้าม** `INSERT INTO finance_transactions` และห้ามออก REC/PV/INC/DEP ของ handover
  - void: คืนยอดสองฝั่ง → guard **ยอดปลายทาง** (`to.balance < amount` ⇒ 409) → `UPDATE journal_entries SET status='voided', deleted_at=NOW()` → เขียน journal กลับรายการ `custody_handover_void` (Dr from / Cr to) → ตั้ง handover `voided`
  - `get_custody_movements` UNION handover (out = ลบ, in = บวก) + `finance_transactions` ของกระเป๋า (expense = ลบ) แล้วเรียง `occurred_at DESC, id DESC` จำกัด 500
  - เพิ่ม 3 เมธอดเขียนใน `_MONEY_PATHS` — และ**รันตัวตรวจ completeness ซ้ำเสมอ** เพราะมันจับช่องว่างของแพ็กเกจก่อนหน้าได้ (P3.1 เจอ `issue_acknowledgements` ของ P2.6 ที่ล็อกถูกแต่มิได้ลงทะเบียน)
- **Rule:** (1) 🔴 custody = กระเป๋าธรรมดา ไม่มี ledger/ตารางใหม่ (2) 🔴 handover ห้ามแตะ `finance_transactions` (3) 🔴 idempotency ของ handover อยู่ที่ journal metadata ใต้ room lock — ห้ามใช้ `created_at`/`amount` เป็นคีย์ (4) 🔴 void ต้องทั้ง void ใบเดิมและเขียนใบกลับรายการ (5) 🔴 เพิ่มเมธอดเขียนเงินแล้วต้องลง `_MONEY_PATHS` และรันตัวตรวจ completeness
- **Tests/Verification:** `backend/tests/test_finance_custody.py` 13 ตัว (1 กระเป๋า/คน + ห้าม primary, receive role, RBAC member 403, balanced journal + ไม่มี finance_transactions, ทิศ custody→main, ยอดไม่พอไม่เหลือร่องรอย, idempotent replay, 409 payload ต่าง, void คืนยอด + void journal เดิม + ใบกลับรายการ, void guard ปลายทางใช้เงิน, movements เรียงใหม่→เก่า, room scope 404, ตัวตรวจ `_MONEY_PATHS`), `test_finance_money_lock.py` ผ่านทั้งไฟล์
- **Date Added:** 2026-11-25

### 💳 เครดิตต้องเกิดพร้อมใบรับเงิน: `payment_event_id` เขียนตอน INSERT และ `manual+[]` = ไม่ปิดบิล
- **Context/Problem:** P3.3 ยุบ "เติม/หักเครดิต" ให้เดินผ่าน payment event แหล่งเดียว แต่เจอกับดัก 3 ข้อ:
  (1) P2.1 เขียน `student_credits.payment_event_id` ด้วย `UPDATE` **หลัง** INSERT แถว apply
  (2) allocation engine (P1.5) ปฏิเสธ `bill_selection='manual'` + `bill_ids=[]`
  (3) แถวเครดิตที่มาจาก event ถูกกด "ยกเลิก" แล้วได้ 500/409 จากเส้นทางเดิม
- **Root Cause:** (1) `student_credits` เป็น append-only ledger — แถวต้องรู้ที่มาของตัวเองตั้งแต่เกิด; การ `UPDATE` ภายหลังทำให้เกิดหน้าต่างที่แถวมีอยู่แต่ไม่มีเจ้าของ และขัดกติกา ledger ของ P1.1. (2) "manual + ว่าง" ไม่ใช่ข้อมูลผิด แต่คือ**เลือกไม่ปิดบิลสักใบ** — เคสเดียวกับ "เติมเครดิตล้วน" ที่เงินทั้งก้อนต้องกลายเป็น `credit_added`; การ reject ไปบังคับให้ caller ต้องเดาบิลแทนครู. (3) การหักที่เกิดจาก event ผูกกับ REC/DEP/journal หลายใบ การ undo เฉพาะแถวเดียวจะทำให้ยอดไม่ตรง.
- **Correct Pattern/Solution:**
  - `_apply_plan_locked(..., payment_event_id=...)` รับ id แล้วใส่ใน **INSERT เดียว** ของ `student_credits`; คืน `credit_entry_id` ของทุก allocation เพื่อให้ caller ตรวจได้ว่าครบ (`payments` ต้องมี credit_entry_id ทุกแถว)
  - `_top_up_credit_locked(..., payment_event_id=None)` + `_create_excess_credit_locked` เขียน id ใน INSERT เหมือนกัน — legacy ยังส่ง `None`
  - allocation: `manual` + `[]` ⇒ `selected=[]`, `unselected=open_bills`, `total_applied_stang=0`; ถ้า `excess_action='none'` ยังถูกปฏิเสธที่ `EXCESS_NOT_ALLOWED` ⇒ ไม่มีทางกลืนเงินเงียบ ๆ
  - `_undo_credit_locked`: เจอ `payment_event_id IS NOT NULL` ⇒ raise `CreditEventManagedError` ⇒ router แปลง **409** (ก่อน `except ValueError` 400) — "ยกเลิกที่ใบรับเงิน"
  - response ของเครดิตเติม `payment_event_id` + `source_label` (`event`/`legacy`) ให้ UI ตัดสินใจได้โดยไม่เดา
  - FE: เติม = `createPaymentEvent` (`manual`, `[]`, `excess_action:'credit'`, `amount_received>0`); หัก = `createPaymentEvent` (`amount_received:'0.00'`, `use_credit:true`, `excess_action:'none'`, `auto`) ⇒ ไม่มี REC/transaction; idempotency key สร้างครั้งเดียวตอนเปิดแผ่น
  - `deposit_no` คือหลักฐานของ topup; ถ้า event เติมเครดิตล้วนได้ `receipt_no` กลับมา = ความผิดปกติ ให้ UI เตือนให้แจ้งผู้ดูแล
- **Rule:** (1) 🔴 `payment_event_id` ต้องอยู่ใน INSERT ของ `student_credits` — ห้าม UPDATE ภายหลัง (2) 🔴 `manual` + `[]` = ไม่ปิดบิล ไม่ใช่ error (3) 🔴 undo แถวที่มาจาก event = 409 และ UI ต้องไม่แสดงปุ่มยกเลิก (4) 🔴 เงินสด/เครดิตใช้ event เดียวกัน แต่เครดิตล้วนไม่มี REC/transaction
- **Tests/Verification:** `backend/tests/test_finance_credits.py` +9 (legacy row = NULL, event topup = DEP ไม่มี REC, event apply ไม่มี transaction/REC, undo event = 409, undo legacy ยังได้, detail เปิด `payment_event_id`, topup `manual+[]`, apply ไม่มีบิล = 400, money-lock shape), `test_finance_allocation.py` ปรับ `manual+[]`, `test_finance_payment_events.py` ยังเขียว, `frontend/…/CreditPanel.spec.ts` 4 + `credit-consolidation.spec.ts` 3
- **Date Added:** 2026-11-25

### 📜 ไทม์ไลน์การเงิน: UNION ต้องมีทั้งสองกิ่งเสมอ + cursor 3 คีย์ `(occurred_at, kind, id)`
- **Context/Problem:** P3.4 ทำหน้าประวัติการรับเงินที่รวม payment event + custody handover ไว้ไทม์ไลน์เดียว และเจอกับดัก 3 ข้อ:
  (1) ประกอบ SQL ตาม `kind` (ตัดกิ่ง UNION ที่ไม่ใช้ทิ้ง) แล้ว asyncpg ตอบ `IndeterminateDatatypeError: could not determine data type of parameter $5`
  (2) `occurred_at` ซ้ำได้ (event หลายรายการใน transaction เดียวกัน / seed batch) ⇒ `LIMIT/OFFSET` และ cursor คีย์เดียวจะข้ามหรือซ้ำแถว
  (3) รายการที่ถูกยกเลิก (`status='voided'`) ถ้าซ่อนจากประวัติจะอธิบายยอดที่หายไปไม่ได้
- **Root Cause:** (1) asyncpg เตรียม statement จาก SQL ที่ได้รับจริง — parameter ที่ **ไม่ถูกอ้างอิงสักที่** ใน statement จะถูกเดาชนิดไม่ได้ แม้ฝั่ง Python ส่งค่ามาพร้อม `::text` cast ก็ตาม (cast ต้องอยู่ใน SQL ที่รัน). (2) `occurred_at` ไม่ unique ⇒ ต้องมี tie-breaker ที่ **รวมแล้ว unique ตลอดกาล** = `(occurred_at, kind, id)` เพราะ id เป็น PK ของตารางตนและ kind แยกตาราง. (3) ประวัติการเงินเป็นหลักฐาน ไม่ใช่ยอดคงเหลือ.
- **Correct Pattern/Solution:**
  - **ใส่ทั้งสองกิ่ง UNION เสมอ** แล้วกรองชนิดด้วย parameter: กิ่ง event มี `AND $11::text <> 'handover'`, กิ่ง handover มี `AND $11::text <> 'event'` ⇒ ทุก `$n` ถูกอ้างอิงอย่างน้อยหนึ่งที่ และ `kind` ไม่ต้อง interpolate SQL
  - cursor = `base64url(f"{iso}|{kind}|{id}")` (ตัด `=` ท้าย); decode ผิดรูป/ไม่มี tz ⇒ `ValueError` → router 400; where = `(occurred_at, kind, id) < ($ts, $kind, $id)` เรียง `DESC` ตรงคอลัมน์
  - `COALESCE(event_at, created_at) AS occurred_at` ใช้ **ทั้ง select / filter วันที่ / cursor** — พลาดที่ใดที่หนึ่ง event เก่า (`event_at IS NULL`) จะหายจากทุกหน้า
  - วันไทย: `$n::date::timestamp AT TIME ZONE 'Asia/Bangkok'` (และ `($n::date + 1)::timestamp AT TIME ZONE 'Asia/Bangkok'` เป็นขอบบนแบบ exclusive) — เทียบ `date` กับ `timestamptz` ตรง ๆ = เที่ยงคืน UTC (07:00 ไทย)
  - ห้าม JOIN บรรทัด/เอกสารใน query หลัก (แถวทวีคูณทำให้ pagination เพี้ยน) ⇒ ได้หน้าแล้วค่อยโหลด batch ด้วย `= ANY($1::bigint[])` (สูงสุด 5 query/หน้า)
  - read-only service เป็น **module-level function** เมื่อ brief ห้ามแตะ `service.py` — เรียก `require_member` เอง ไม่ต้อง mixin/MRO และไม่ลง `_MONEY_PATHS`
  - FE: กลุ่มวันใช้ `Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Bangkok' })` บน timestamp (ห้าม `formatThaiDate` กับ timestamp) + "โหลดเพิ่ม" ส่ง `next_cursor` เดิมกลับ + `createLatestGuard` กันคำขอเก่า
- **Rule:** (1) 🔴 SQL ที่มีกิ่งเลือกตาม filter — อย่าตัดกิ่งทิ้งถ้ามันถือ parameter (2) 🔴 cursor ของไทม์ไลน์ = 3 คีย์ `(occurred_at, kind, id)` (3) 🔴 `COALESCE(event_at, created_at)` ต้องเหมือนกันทุกจุด (4) 🔴 voided ต้องแสดงพร้อมสถานะ ไม่ซ่อน (5) 🔴 read-only page ไม่มี `_lock_room_money`/audit
- **Tests/Verification:** `backend/tests/test_finance_payment_history.py` 12 ตัว (merge/เรียง, lines+docs batch, handover names, kind/student/person/receiver filter, cursor ไม่ซ้ำ/ไม่ข้ามทั้งเวลาเท่ากัน, ขอบวันไทย UTC 23:30, voided ยังแสดง, member 403, cursor ผิดรูป 400, ไม่แตะ money path), `frontend/src/views/finance/__tests__/payment-history.spec.ts` 6 ตัว
- **Date Added:** 2026-11-25

### 💸 ใบสำคัญจ่ายหลายบรรทัด: journal ต้องแยกต่อบรรทัด + PV ต้องมี `idempotency_key` ของตัวเอง
- **Context/Problem:** P4.1 ทำ "1 ใบเบิก = N บรรทัด" (คนละกระเป๋า/หมวด/งบ) แล้วเจอกับดักที่บังคับรูปโค้ด:
  (1) จะรวม journal เป็นก้อนเดียวเพื่อลดจำนวนแถว — แต่งบประมาณ/รายงานอ่านยอดใช้ต่อหมวดจาก `finance_transactions` (และกระทบยอดจาก journal) ⇒ ยอดหมวดเพี้ยนและย้อนทีละบรรทัดไม่ได้
  (2) PV ตาม index เดิมกันซ้ำด้วย `legacy_transaction_id` เท่านั้น ⇒ ใบหลายบรรทัดมี transaction หลายตัว การ retry อาจสร้าง PV ใบที่สอง
  (3) ตรวจครบทุกบรรทัด "ระหว่าง" เขียน ⇒ ผู้ใช้เห็น error หลังมีแถวค้าง (หรือแย่กว่า: เงินถูกหักไปแล้วครึ่งใบ)
- **Root Cause:** (1) งบประมาณเป็นมิติ **ต่อหมวด** ไม่ใช่ต่อใบ — `SUM(txn.amount) WHERE category_id` (และ `journal_lines → accounting_ledgers.legacy_category_id`) เป็นแหล่งเดียวของ "ใช้ไป" ⇒ aggregation ระดับใบทำลายมิติ. (2) unique index ของ PV (`idx_finance_receipts_voucher_active`) คีย์ `COALESCE(legacy_transaction_id,0)` และ `idx_finance_receipts_idem` คีย์ `(room_id, doc_type, idempotency_key)` แบบ partial ⇒ ต้องมีคีย์ที่ **หนึ่งใบเอกสารต่อหนึ่ง voucher** ไม่ใช่ต่อหนึ่ง transaction. (3) การตรวจหลังเริ่มเขียนทำให้ partial write เป็นไปได้ถ้าลืม rollback หรือทำ "ตรวจทีละบรรทัดแล้วข้าม".
- **Correct Pattern/Solution:**
  - **ตรวจทุกอย่างก่อนเขียนแถวแรก**: 1..50 บรรทัด, `amount = round(float(x),2) > 0`, หมวดเป็น `category_type='expense'` ของห้อง, งบผูกหมวดเดียวกับบรรทัด, กระเป๋าเป็นของห้อง, `is_custody` ใช้ได้เฉพาะ `funding_source='pass_through'`, แล้วรวมต่อกระเป๋า (`sums[wallet]`) เทียบ balance **ก่อน** insert → ผิด = `ValueError` → 400 ไม่เหลือร่องรอย
  - **ล็อกกระเป๋าทุกใบตาม id เรียงขึ้น** (`WHERE id = ANY(...) ORDER BY id FOR UPDATE`) หลัง `_lock_room_money` — สองคำขอที่ใช้กระเป๋าคู่เดียวกันคนละลำดับบรรทัดจะ deadlock ถ้าล็อกตามลำดับที่ผู้ใช้ส่ง
  - **journal ต่อบรรทัด**: `reference_type='expense_voucher'`, `reference_id=str(txn_id)`, metadata `{legacy_transaction_id, expense_voucher_id, line_no}`, Dr หมวด / Cr สินทรัพย์ — ตรงกับ `finance_expense_lines.finance_transaction_id`
  - **PV 1 ใบเสมอ**: `idempotency_key=f"pv:{voucher_id}"`, `layout_version=2`, `legacy_transaction_id` = txn **บรรทัดแรก**, `voucher_snapshot` (JSON **สตริง** — asyncpg ไม่มี codec) + `document_meta={voucher_id, request_hash, line_count, signatures, approver_fallback}`
  - **idempotency ของใบ**: คีย์ใน `finance_expense_vouchers` (`UNIQUE(room_id, idempotency_key)`); replay อ่านใบเดิม → เทียบ `document_meta.request_hash = sha256(model_dump(mode="json"))` → ตรง = คืนเดิม (`reused=true`) / ต่าง = `ExpenseVoucherIdempotencyConflict(ValueError)` → router จับ **ก่อน** `ValueError` → **409**
  - **SAVEPOINT ตอน insert PV** (รูป `_issue_one`/`_issue_income_doc` ไม่ใช่ `_issue_deposit`): `async with conn.transaction():` แล้วจับ `UniqueViolationError` → อ่านใบที่ชนะด้วย `idempotency_key` → คืน; ห้ามอ่าน `conn` ต่อใน transaction ที่ abort (`25P02`)
  - **3 ลายเซ็น** `prepared`=ผู้ใช้ปัจจุบัน (payload `user_name` ถ้าไม่มีอ่านโปรไฟล์เอง), `approved`=payload หรือ fallback ผู้ใช้ปัจจุบัน **พร้อมธง `document_meta.approver_fallback=true`**, `receiver`=payee; `signed_at=NULL`, `sort_order` 0/1/2; `doc_type='payment_voucher'`, `doc_id`=PV id
  - `event_at`/ปี พ.ศ. มาจาก `_as_utc(finance_transactions.created_at)` (naive UTC) แล้ว `astimezone(THAI_TZ)` — ไม่ใช่ `CURRENT_TIMESTAMP` ของแอป
  - mixin ใหม่ใช้ `_resolve_asset_ledger`/`_insert_journal_entry` (LedgerMixin) + `resolve_room_id` (BaseMixin) ⇒ วางใน MRO **ก่อน** ทั้งคู่; เพิ่มเมธอดใน `_MONEY_PATHS` แล้วรันตัวตรวจ completeness
- **Rule:** (1) 🔴 journal **ต่อบรรทัด** ห้ามรวมก้อนเดียว (2) 🔴 PV = 1 ใบต่อ voucher และมี `idempotency_key='pv:{id}'` (3) 🔴 ตรวจครบก่อนเขียนแถวแรก + ล็อกกระเป๋าตาม id ขึ้น (4) 🔴 409 ต้องแยกจาก 400 (จับ conflict ก่อน `ValueError`) (5) 🔴 ห้ามเรียก `_issue_payment_voucher` เดิมสำหรับใบหลายบรรทัด (snapshot shape เดิม)
- **Tests/Verification:** `backend/tests/test_finance_expense_voucher.py` 17 ตัว (2 txn + 2 journal Dr=Cr=350, ยอดกระเป๋าแยกใบ, PV 1 ใบ + anchor txn แรก + layout/idem, 3 signatures, replay ใบเดิม, payload ต่าง 409, ยอดรวมไม่ตรง 400, เงินไม่พอไม่มีร่องรอย, หมวดรายรับ 400, custody+room_fund 400, rollback ที่บรรทัด 2, member 403, ขอบเขตห้อง 403/404, เพดาน 50, `_MONEY_PATHS`, list/detail shape, งบ used=350 ไม่ใช่ 700), `test_finance_money_lock.py` ครบทั้งไฟล์, `test_finance_budgets.py` เขียว
- **Date Added:** 2026-11-25

### 🧾 เทสต์เอกสาร: shell มีถ้อยคำใน CSS comment — ห้าม assert "ไม่มีคำนั้น" ด้วยข้อความดิบ
- **Context/Problem:** P5.3 (document adapters) เขียน assertion ว่าใบ `DEP v2` ต้องไม่มีตารางของใบเสร็จ (`"ยอดเต็ม"`, `"รับครั้งนี้"`) และชุดพิมพ์ผสมต้องมี `<style>` ครั้งเดียว — เทสต์แดงทั้งที่เทมเพลตถูก เพราะ `receipt.html` เป็น shell ที่ถูกเรนเดอร์**ทุกใบ**: CSS comment มีวลี `"ยอดเต็มของรายการ"` และคอมเมนต์ใน `<style>` มีตัวอักษร `<style>` อยู่เอง ⇒ `html.count("<style>")` ได้ 2 และ `"ยอดเต็ม" not in html` เป็น False เสมอ
- **Root Cause:** Jinja ตัด `{# #}` ของ partial ออก แต่ **HTML/CSS comment ของ shell ไม่ถูกตัด** — shell ถูกเรนเดอร์ครั้งเดียวต่อไฟล์ PDF และ comment เหล่านั้นติดไปกับ output ทุกใบ (รวมถึงคอมเมนต์อธิบายที่เขียนขึ้นเพื่อนักพัฒนารุ่นถัดไป)
- **Correct Pattern/Solution:**
  - assert "ไม่มีตารางบิล" ด้วย **โครงสร้าง** เช่น `'<table class="items"' not in html` (partial ใบเสร็จใช้คลาสนี้เสมอ; CSS เขียน `.items` ไม่มี `class="` นำ)
  - assert "shell ถูกเรนเดอร์ครั้งเดียว" ด้วยค่าที่มีเฉพาะในโค้ดจริง เช่น `html.count("@page { size: A4;") == 1` หรือ `html.count("data:font/ttf;base64,") == 2` — ไม่ใช่ `<style>`
  - ถ้าต้อง assert ถ้อยคำบนกระดาษจริง ให้เลือกวลีที่ **ไม่มีทางอยู่ในคอมเมนต์** (เช่น `"ยังไม่ถูกหักปิดบิลใด"` ของ partial DEP) หรือ assert บน context dict ก่อนเรนเดอร์
  - baseline byte-stability ของ legacy: hash HTML ที่ **มาสก์ฟอนต์ base64** (`re.sub(r"url\('data:font/[^']+'\)", "url('<FONT>')", html)`) เพื่อไม่ให้ baseline พองด้วย data URI ~45KB × 2
- **Rule:** (1) 🔴 ห้าม assert การไม่มีอยู่ของคำไทย/แท็ก ด้วยการค้นใน HTML ที่ shell ครอบ — shell มีคอมเมนต์ทุกใบ (2) 🔴 นับ "ครั้งเดียวต่อไฟล์" ด้วย marker ของ shell จริง (`@page`, จำนวน `data:font/`) (3) 🔴 regression ของ legacy เก็บเป็น SHA-256 ของ HTML ที่มาสก์ฟอนต์แล้ว ไม่ใช่สำเนา HTML ทั้งก้อน
- **Tests/Verification:** `backend/tests/test_finance_document_adapters.py` (7 + 2 guard), `backend/tests/test_finance_legacy_pdf_regression.py` (5: digest receipt/voucher, ชุดผสม 2 legacy + 1 DEP v2, layout/event NULL, v2 ไม่ถูกยุบ)
- **Date Added:** 2026-11-25

### ✂️ ตารางการเงินที่สร้างก่อน migration ไม่มี `created_at` — อย่าเดาคอลัมน์จากตารางรุ่นใหม่
- **Context/Problem:** P6.2 เขียน endpoint "เตือนชื่อโครงการซ้ำ" แล้ว `SELECT id, title, status, created_at FROM fee_collections ... ORDER BY created_at DESC` ตามสัญชาตญาณว่า "ตารางการเงินทุกตารางมี `created_at`" — เทสต์ผ่านหมดยกเว้นสองตัวสุดท้ายที่ยิง endpoint จริง (`UndefinedColumnError: column "created_at" does not exist`) เพราะ `fee_collections` ถูกสร้างใน `init_db.py` รุ่นแรกและมีแค่ `id, room_id, title, amount, due_date, status, deleted_at` (migration 0012 เพิ่ม `fund_type`/`collection_kind`/`late_fee_*` แต่ไม่ได้เพิ่ม timestamp)
- **Root Cause:** สคีมามีสองรุ่นปนกัน — ตารางที่เกิดใน `init_db.py` (DML จริง) กับคอลัมน์ที่ migration เติมทีหลัง ⇒ การ "อ่านโค้ดข้าง ๆ ที่ query ตารางการเงินตารางอื่น" ไม่พอ ต้องเปิด DDL ของ **ตารางนั้น** (`grep -n "CREATE TABLE IF NOT EXISTS <table>" -A 30 core/init_db.py` และ `grep -rn "<table>" core/migrations/`)
- **Correct Pattern/Solution:**
  - ก่อน SELECT คอลัมน์ใดในฟังก์ชันใหม่ ให้เปิด DDL ของตารางนั้นจริง ไม่ใช่เดาจากตารางพี่น้อง
  - ถ้าต้องการ "ลำดับการสร้าง" และไม่มี `created_at` → ใช้ `id DESC` (SERIAL = ลำดับ insert จริง) และ **อย่าส่งคีย์ที่ไม่มีคอลัมน์** กลับใน response
  - ฟิลด์ response ที่ "อาจมีในอนาคต" ให้ `Optional[...] = None` + คอมเมนต์ว่าปัจจุบันไม่มีวันถูกส่งค่า — กัน Pydantic 422 และกันคนอ่านเข้าใจผิด
  - เทสต์ที่ผ่าน init_db แต่ไม่เคยยิง endpoint จะไม่จับ error นี้ — ต้องมีเทสต์ยิง HTTP จริงของฟังก์ชันใหม่อย่างน้อยหนึ่งตัวต่อ endpoint (P6.2 มี 2 ตัวจับได้)
- **Rule:** (1) 🔴 อย่าเดาว่าตารางการเงินมี `created_at`/audit column ครบ — ตรวจ DDL ของตารางนั้น (2) 🔴 ไม่มี timestamp → เรียงด้วย `id` และไม่คืนฟิลด์ที่ไม่มีจริง (3) 🔴 ฟังก์ชันใหม่ทุกตัวต้องมีเทสต์ยิง HTTP/บริการจริง ไม่ใช่แค่ import ผ่าน
- **Tests/Verification:** `backend/tests/test_finance_bill_adjustments.py` (18 ตัว — เพิ่ม 2 ตัวตรวจชื่อซ้ำเป็นตัวจับบั๊กนี้), `backend/tests/test_finance_outstanding_formula.py` (11 ตัว: debtors xfail(strict) per Gotcha 1, aging, summary, receipts breakdown, export, late-fee base, reminders, me/stats, home/summary, credits, revert), `test_finance_money_lock.py` เขียว
- **Date Added:** 2026-11-25

### 🧩 FIN-V2 ประกอบครบ: สิ่งที่เห็นได้เฉพาะเมื่อทุก package อยู่ด้วยกัน
- **Context/Problem:** เขียน 33 package แยก session ทำให้แต่ละ brief ล็อกพฤติกรรมของตัวเองได้ แต่มีกับดัก 5 อย่างที่ **ไม่ปรากฏ** ใน package ใด package เดียว — เห็นตอนประกอบ/ปิดรอบ (P6.5) เท่านั้น:
  (1) ยอดค้างที่มี "สูตร 3 พจน์" (`amount − paid − written_off`) อยู่หลายจุด ถ้าใครแก้จุดเดียวโดยไม่อัปเดต `test_finance_outstanding_formula.py` ตัวเลขจะไม่ตรงกันแบบเงียบ ๆ;
  (2) เอกสารสองยุค (layout 1/2) ใช้ shell HTML เดียวกัน ⇒ ถ้า adapter คืน context ไม่ครบ Jinja `is not none` จะกลายเป็น True และพิมพ์ผิดใบ;
  (3) redirect หน้าจอเก่าต้องพึ่ง **backend resolver** (`by-no`) ไม่ใช่ map ฝั่ง FE เพราะ CERT 4 ตัวอักษร/RPT ไม่มีเลขก่อน finalized;
  (4) void ที่พ่วงหลายเอกสารต้อง atomic ทั้งก้อน — ถ้า void REC สำเร็จแต่ DEP ค้าง ผู้ใช้เห็นใบเดียวถูกยกเลิก;
  (5) idempotency ของ v2 อยู่ที่ **DB unique** (`payment_event_id`, `idempotency_key`) ไม่ใช่ที่ service ⇒ retry ซ้อนจากหลาย replica ยังได้ใบเดิม
- **Root Cause:** แต่ละ package ทดสอบ "ของตัวเอง" ด้วย fixture ของตัวเอง; ความสอดคล้องข้าม package (สูตรที่ใช้ร่วมกัน, adapter contract, resolver, atomic rollback) ไม่มีเทสต์ไหนถือเป็นเจ้าของ ⇒ เจอตอนรันชุดรวม/QA เท่านั้น
- **Correct Pattern/Solution:**
  - **สูตร 3 พจน์** ทุก call site ต้องอ่านจาก `_open_bill_predicate()` + `COALESCE(...,0)` เดียวกัน — aging `grand_total` = dashboard `receivable_total` = หน้ารายชื่อ (มี parity test ล็อก)
  - **adapter เอกสาร** คืน context ครบทุกคีย์ที่ template อ่าน และ `layout_version=1` ต้องไม่เปลี่ยนไบต์ (hash ที่มาสก์ฟอนต์)
  - **`by-no` resolver** เป็น backend ตัวเดียวของ "เลข → (doc_type, doc_id)"; FE route `/finance/documents/by-no/:docNo` ต้องมาก่อน `/:docType/:docId` (static-before-dynamic)
  - **redirect legacy** ใช้ `router.replace` + `createLatestGuard` และ 404 แสดงทางออก (ไม่ใช่ error กลาง) — route `/finance/receipts` ไม่มี `name` เพื่อไม่ให้โค้ดใหม่ลิงก์มา
  - **void** ยกเลิกทุกเอกสาร/แถวใน transaction เดียว + audit นอก/ในตามกติกา read-only ที่ใช้ร่วมกัน
- **Rule:** (1) 🔴 เปลี่ยนสูตรค้างต้องอัปเดต parity test ทั้งชุด (2) 🔴 เอกสารใหม่ห้ามแก้ shell/partial legacy (3) 🔴 ทางเข้า legacy = redirect ของ, ไม่ใช่ map ฝั่ง FE (4) 🔴 void หลายเอกสารต้อง all-or-nothing (5) 🔴 grep `/finance/receipts` เหลือเฉพาะ redirect + คอมเมนต์
- **Tests/Verification:** `backend/tests/test_finance_outstanding_formula.py`, `test_finance_dashboard_ownership.py` (parity aging), `test_finance_legacy_pdf_regression.py` (byte stability), `frontend/src/router/__tests__/routes.spec.ts` (redirect + static-before-dynamic), `frontend/src/views/finance/__tests__/legacyReceiptRedirect.spec.ts`
- **Date Added:** 2026-11-25

### 🖨️ เอกสารสองยุคใช้ shell คนละไฟล์ — เลือกจาก `body_template` และอย่า assert `.doc { padding }` ด้วย substring
- **Context/Problem:** ปรับ partial v2 ทั้ง 8 ชนิดให้เป็นมาตรฐาน A4 โดย **ไม่แตะ `receipt.html`** (byte contract ของใบเก่า) ⇒ ต้องมี shell ใหม่ `receipt_v2.html` และเลือกใช้ตามเนื้อในของ bundle ระหว่างทางเจอ 4 กับดักที่เทสต์เดิม/quirk ของ Jinja ทำให้พังเงียบ:
  (1) `render_receipts_html` ต้องเลือก shell ด้วย `any(str(c.get("body_template") or "").endswith("_v2.html"))` **ไม่ใช่ `layout_version`** — RPT ไม่มี `layout_version` เลย แต่มี `body_template` (ถ้าเลือกด้วย layout_version RPT จะตกลงไป shell legacy);
  (2) กฎ `.doc` ของ legacy เขียนบรรทัดเดียว `.doc { padding: 14mm 14mm 10mm; }` แต่ v2 เขียนหลายบรรทัด ⇒ assertion แบบ substring ของ `.doc { padding: 13mm 15mm 11mm; }` **ไม่ match** (แก้เป็น `re.search(r"\.doc\s*\{[^}]*padding:\s*13mm 15mm 11mm", html)`);
  (3) แบนเนอร์/ตราประทับ VOID ต้อง **เป็นของ shell** (`.v2-doc.is-voided` เท่านั้น) — ถ้า partial ยังวาด `<div class="void-banner">` ของตัวเอง ใบที่ยกเลิกจะได้แบนเนอร์ซ้ำ 2 บล็อก;
  (4) CSS comment ของ shell v2 ต้องเป็น **อังกฤษล้วน** — เทสต์ INV/ACK นับคำไทย ("ผู้รับเงิน") ใน HTML ที่เรนเดอร์แล้ว ⇒ คอมเมนต์ไทยใน `<style>` จะกลายเป็น match และทำเทสต์ "ห้ามมีคำนั้น" แดง
- **Root Cause:** shell เดียวรับผิดชอบ typography/กระดาษของทุกเอกสาร แต่เอกสารสองยุคมีสัญญาคนละชุด; ตัวเลือก shell เดิมผูกกับ layout_version ของ REC/DEP เท่านั้น ทำให้เอกสารที่เกิดจาก service อื่น (RPT/PV/CERT/INC) ไม่มีธงนั้น
- **Correct Pattern/Solution:**
  - shell ใหม่ `receipt_v2.html` — `<style>` เดียว · `@page { size: A4; margin: 0; }` · `.doc` padding 13/15/11 · `.doc-break` คั่นหน้า · wrapper ชั้นในแยก `.v2-doc` (flex) กับ `.legacy-doc` (block) ⇒ legacy partial ใน bundle ผสมยังได้หน้าตาเดิม
  - เลือก shell จาก `body_template`; `_get_template(path)` + `@lru_cache(maxsize=2)` ให้ shell ทั้งสองถูกแคชแยกกัน
  - macro กลาง `_v2_macros.html` ต้อง `{% import ... as m with context %}` (ไม่ใช่ import เปล่า) เพื่อเห็น `brand_name`/`brand_sub`/`qr_data_uri` จาก context
  - เทสต์ที่ล็อก layout ให้ผูกกับ **ตัวที่แยกแยะได้จริง**: padding ใช้ regex, จำนวน `@page`/`</style>`/font data URI, จำนวน wrapper `class="doc(?: doc-break)?"`, และ partial ทั้ง 8 ต้องมีคำ `void-banner` **0 ครั้ง**
- **Rule:** (1) 🔴 legacy-only bundle ต้องได้ `receipt.html` เป๊ะ (digest ไม่ขยับ) (2) 🔴 เลือก shell ด้วย `body_template` endswith `_v2.html` (3) 🔴 VOID chrome เป็นของ shell เท่านั้น (4) 🔴 CSS comment ของ shell v2 = อังกฤษล้วน (5) 🔴 assert ค่า CSS ที่เขียนหลายบรรทัดด้วย regex ไม่ใช่ substring
- **Tests/Verification:** `backend/tests/test_finance_pdf_a4_shell.py` (เลือก shell legacy/v2 + RPT · `@page`/font/`.doc` counter · VOID ครั้งเดียว · partial 8 ไฟล์ไม่มี void-banner · mixed bundle `.legacy-doc` · โลโก้จริง), `test_finance_legacy_pdf_regression.py`, `test_finance_pdf_multi_doc.py`, `test_finance_invoice_channels_ack.py`, `test_finance_document_adapters.py`
- **Date Added:** 2026-11-25

### 🪪 ชื่อบนบิล/เอกสารการเงิน = ชื่อเต็มทางการ (คำนำหน้า + ชื่อ + นามสกุล) ไม่ต่อชื่อเล่น
- **Context/Problem:** บิลและเอกสารทุกชนิดพิมพ์ชื่อในรูป `ชื่อ(ชื่อเล่น)` เช่น `นายพัฒนพล(สิงโต)` ซึ่งไม่ทางการสำหรับเอกสารที่มอบให้ผู้ปกครอง/ใช้เป็นหลักฐานการเงิน
- **Root Cause:** ข้อความชื่อถูกประกอบกระจายอยู่หลายจุด — SQL ใน service หลายไฟล์ (`people.py`, `credits.py`, `base.py`, `export.py`, `receipts.py`, …) ต่อ nickname เอง และฝั่ง FE `displayName()` ไม่ได้รวม `prefix` ⇒ แก้จุดเดียวไม่พอ และลำดับคีย์ใน object ที่ส่งเข้า template ไม่สอดคล้องกัน
- **Correct Pattern/Solution:**
  - backend: helper กลาง `_full_name(row)` ใน `services/finance/helpers.py` = `prefix + first_name + last_name` (ไทยก่อน; ถ้าไม่มีชื่อไทยค่อยใช้คู่ `first_name_en/last_name_en`) — เอกสารทุกใบเรียกตัวนี้ ห้ามต่อ nickname
  - frontend: `frontend/src/utils/name.ts::displayName()` รวม `prefix` และไม่ต่อวงเล็บชื่อเล่น; type ที่ใช้บนจอเงิน (`StudentPaymentDetail`, `BasicStudent`, …) ต้องมี `prefix: string | null`
  - ชื่อเล่นยังใช้ได้ในบริบทไม่ทางการ (เช่น autocomplete/เพื่อน) แต่ **ห้ามขึ้นบนบิล/PDF/ใบแจ้งหนี้/ใบเสร็จ**
- **Rule:** (1) 🔴 เอกสารการเงินใช้ชื่อเต็มทางการเท่านั้น (2) 🔴 อย่าประกอบชื่อเองใน SQL/JS — ใช้ `_full_name`/`displayName` (3) 🔴 ฟิลด์ `prefix` ต้องมีใน response type ที่หน้าจอเงินใช้ ไม่งั้นพิมพ์ชื่อได้แต่ขาดคำนำหน้าแบบเงียบ ๆ
- **Tests/Verification:** type-check frontend ผ่าน · vitest `src/utils/__tests__/name.spec.ts` (ล็อกนโยบายชื่อ) + `src/views/finance` + `src/components/finance` + `src/router/__tests__/routes.spec.ts` เขียว · backend: `test_finance_receipts.py` (`issued_to_name` = ชื่อ-นามสกุลเต็ม), `test_finance_invoices.py` (`skipped[].student_name`), `test_finance_document_templates.py` (ชื่อบน PV/CERT/INC)
- **Date Added:** 2026-11-25

### 🖨️ "เอกสารทุกชนิดใช้ดีไซน์ใหม่" = ผู้ผลิตเอกสารต้องเขียน `layout_version = 2` เอง — ทะเบียนเดิมยังซ่อน layout 2
- **Context/Problem:** ผู้ใช้แจ้งว่าใบสำคัญจ่าย/ใบรับเงินล่วงหน้า/ใบรับเงินอื่น ๆ ยังพิมพ์เป็นดีไซน์เดิม ทั้งที่เทมเพลต v2 พร้อมแล้ว · สาเหตุคือ issuer ทั้ง 6 ตัวใน `receipts.py` (`_issue_one` REC, `_issue_invoice_aggregate`, `_issue_fine_invoice`, `_issue_deposit`, `_issue_income_doc`, `_issue_payment_voucher`) ยัง INSERT โดยไม่ระบุ `layout_version` ⇒ DEFAULT = 1 ⇒ adapter เลือก shell/partial legacy ให้เอกสารที่ **เพิ่งออกวันนี้**
- **Root Cause:** `layout_version` เดิมถูกเซ็ตจากเส้นทาง P4.1 (payment events) เท่านั้น — เส้นทางรับเงินเดิม (CollectionDetail ยังเรียก `issueReceipt`/`issueReceiptsBatch`) ไม่รู้จักคอลัมน์นี้ ⇒ เทมเพลตใหม่ "มีอยู่" แต่ไม่มีเอกสารใหม่ใบไหนถูกส่งไปใช้
- **Correct Pattern/Solution:**
  - ใส่ `layout_version` = `2` ตรง ๆ ใน INSERT ของ issuer **ทุกตัว** (ทั้งแบบมี `line_items` และไม่มี) พร้อมคอมเมนต์อ้างคำสั่งผู้ใช้ — อย่าพึ่ง DEFAULT และอย่าใช้ feature flag
  - **เอกสารที่ออกไปแล้ว (layout 1) ห้าม backfill** — byte contract บังคับว่าพิมพ์ซ้ำต้องตรงกระดาษที่แจกไปแล้ว (plan 2026-11-26 ยืนยัน) ⇒ อย่าเขียน migration ที่ UPDATE layout_version ของแถวเก่า
  - ทะเบียนเดิม `GET /finance/receipts` กรอง `layout_version = 1 OR doc_type = 'invoice'` ตามสัญญา P2.2 ⇒ หลังพลิก issuer เทสต์ที่ตรวจ **ตัวกรองของเส้นทางเดิม** จะได้ลิสต์ว่าง ต้อง `UPDATE finance_receipts SET layout_version = 1` ใน fixture (helper `_pin_legacy_layout`) พร้อมคอมเมนต์ — อย่าแก้ endpoint ให้โชว์ทุก layout
  - อย่าใส่ปี ค.ศ. ลงคอมเมนต์ CSS ของ shell v2 (`/* user request 2026-11-26 */`) — เทสต์ "เอกสารห้ามมีปี ค.ศ. บนกระดาษ" สแกน HTML ดิบ และจะจับคอมเมนต์นั้น
- **Rule:** (1) 🔴 issuer ทุกตัวต้องระบุ `layout_version = 2` เอง (2) 🔴 ห้าม backfill layout ของเอกสารเก่า (3) 🔴 ทะเบียนเดิม = legacy-only; เทสต์ต้องตรึง fixture ไม่ใช่ผ่อน endpoint (4) 🔴 shell CSS ห้ามมีเลขปี ค.ศ./คำไทย
- **Tests/Verification:** `backend/tests/test_finance_transaction_documents.py` (PV/DEP/INC/INV พิมพ์ดีไซน์ใหม่), `test_finance_receipt_batches.py` + `test_finance_receipts.py` + `test_finance_credits.py` (ตรึง legacy สำหรับตัวกรองเส้นทางเดิม), `test_finance_pdf_a4_shell.py`
- **Date Added:** 2026-11-26

### 🏷️ ใบสำคัญจ่ายยุคก่อน P4.1 ไม่มี `lines` — เปลี่ยนดีไซน์ห้ามทำข้อมูลงบ/ช่องทาง/ลายเซ็นหายจากกระดาษ
- **Context/Problem:** PV ที่ออกจากเส้นทางรายจ่ายเดิมเก็บ `voucher_snapshot` รูปแบน (`category_name`, `account_name`, `account_kind`, `bank_*`, `approver_name`, `attachment_count`, `budgets[]`) และ **ไม่มี** `lines`/`signatures`/`default_wallet` อย่าง P4.1 · เทมเพลต v2 จึงขึ้น "—" ทุกช่องและตัดบล็อกงบประมาณออก ⇒ การอัปดีไซน์กลายเป็นการลบข้อมูลการเงินออกจากหลักฐาน
- **Root Cause:** helper `_voucher_context_v2`/`_voucher_lines` ถูกเขียนคู่กับ snapshot รุ่นใหม่เท่านั้น และ `legacy` ไม่มีธงแยก — ค่าที่ `_shape_receipt` คลี่ไว้แล้ว (`account_kind` ฯลฯ) ไม่ถูกใช้
- **Correct Pattern/Solution:**
  - ตรวจรูป snapshot ด้วย `legacy = bool(snapshot) and "lines" not in snapshot` (ไม่ใช่มีคีย์ `default_wallet`)
  - เติม fallback: ผู้จัดทำ ← `issued_by_name`, ผู้อนุมัติ ← `approver_name`, ผู้รับเงิน ← payee, หมวด/กระเป๋า ← `category_name`/`account_name`, จำนวนหลักฐาน ← `attachment_count`, ช่องทาง ← `cls._voucher_channel_text(d)` (ฟังก์ชัน ReceiptsMixin ผ่าน MRO)
  - บล็อกงบ (`voucher_budgets` + `voucher_budget_section`) แสดง **เฉพาะ** snapshot เก่า — snapshot P4.1 มีงบรายบรรทัดในตารางหลักแล้ว ถ้าพิมพ์ซ้ำผู้ใช้เห็นวงเงินสองที่และนับซ้ำ
  - เทมเพลตต้องคงคำเตือนเดิม ("ไม่อยู่ในงบประมาณที่ตั้งไว้", "อยู่ในงบมากกว่าหนึ่งช่วง")
- **Rule:** (1) 🔴 snapshot ทุกรุ่นต้องพิมพ์ได้โดยไม่สูญข้อมูล (2) 🔴 แยกธง legacy ด้วยการไม่มี `lines` (3) 🔴 บล็อกงบเฉพาะ snapshot เก่า (4) 🔴 อย่า query งบใหม่ตอนพิมพ์ — อ่าน snapshot เท่านั้น
- **Tests/Verification:** `backend/tests/test_finance_transaction_documents.py` (PV snapshot เก่า: หมวด/ช่องทาง/งบ/ลายเซ็น/หลักฐาน), `test_finance_legacy_pdf_regression.py` (digest legacy ไม่ขยับ)
- **Date Added:** 2026-11-26

### 🧾 รับชำระหนี้ = Dr กระเป๋า / Cr ลูกหนี้ — ลูกหนี้เป็น asset แต่ไม่ใช่กระเป๋า ⇒ ต้องแยกก่อนจัดประเภท "โอนเงิน"
- **Context/Problem:** ประวัติการเงินขึ้น `รับเงิน: ... -฿40.00` ติดลบและมีชิป "ผู้ค้างชำระค่าโครงการ · โอนเงิน" ทั้งที่รับเงินเข้ามา 40 บาท
- **Root Cause:** classifier เดิมใช้ `asset_lines` รวมทุกบัญชี `account_type='asset'` — ลูกหนี้ 11001/11002 เป็น asset ด้วย ⇒ journal รับชำระหนี้มี asset 2 ขา (Dr กระเป๋า / Cr ลูกหนี้) ไปเข้าเงื่อนไข transfer (`len(asset_lines) >= 2`) ⇒ amount = ฝั่ง credit ลูกหนี้ และ frontend ใส่ลบให้ expense
- **Correct Pattern/Solution:**
  - หลังแยก `asset_lines` ให้แยกต่อด้วย `account_code in AR_LEDGER_CODES` → `ar_lines` / `cash_lines`; ทุกสาขา income/expense/transfer ใช้ `cash_*` เป็นตัวตัดสินและเป็นจำนวนเงิน
  - เพิ่มสาขาก่อน transfer: `cash_dr > 0 and ar_cr > 0` → income, amount = `cash_dr`, account = กระเป๋าที่เดบิต, category = ชื่อบัญชีลูกหนี้
  - journal ที่แตะแค่ลูกหนี้ (ออกบิล Dr AR / Cr revenue, ตัดหนี้สูญ) คืน `None` — ไม่ใช่เงินเคลื่อนไหว และถ้าโชว์เป็น income จะนับรายได้ซ้ำตอนรับเงินจริง · ยอดคงค้างยังอยู่ใน P&L/งบดุลเพราะอ่าน `journal_lines` ตรง ๆ
  - เทสต์เดิมที่คาดว่า "ออกบิลโผล่ในประวัติ" ต้องอัปเดตตามความหมายใหม่ของทะเบียน (เงินเข้าออกกระเป๋า) — ไม่ใช่ผ่อน classifier
- **Rule:** (1) 🔴 อย่านับลูกหนี้เป็นกระเป๋าเงิน (2) 🔴 สาขา AR-payment ต้องมาก่อน transfer (3) 🔴 AR-only journal = `None` ในทะเบียนเงินเคลื่อนไหว (4) 🔴 อย่า `return` ก่อนกรอง `transaction_type`
- **Tests/Verification:** `backend/tests/test_finance_v2_read.py::test_v2_reads_accrual_payment_as_income_not_transfer` (ล็อกการจำแนก + ไม่นับออกบิล), `test_finance_credits.py` (ทะเบียนเห็นแค่เติมเครดิต)
- **Date Added:** 2026-11-26

### 📐 ตาราง 8 คอลัมน์บนกระดาษ A4 ต้อง `table-layout: fixed` — ไม่งั้นกรอบยื่นเลยขอบขวา (ตรวจจาก PDF จริง)
- **Context/Problem:** PDF ใบสำคัญจ่าย (PV) ที่พิมพ์จาก staging แสดงตาราง "รายละเอียดการเบิก" ยาวเกินกล่องเนื้อหา ~18mm ⇒ เส้นกรอบขวาหายและช่อง "จำนวนเงิน" ถูกตัดตรงขอบกระดาษ ทั้งที่ใบเสร็จ/ใบรับเงินล่วงหน้า (6 คอลัมน์) ปกติดี
- **Root Cause:** `.bill-items` เป็น `table-layout: auto` + หัวคอลัมน์ `white-space: nowrap` ⇒ ความกว้าง min-content ของ 8 คอลัมน์ (หัว Thai ยาว + padding 14px ต่อคอลัมน์) เกิน 180mm ที่ `.doc` ให้ ⇒ เบราว์เซอร์ดันตารางกว้างขึ้น แล้ว `.bill-frame` ซึ่ง `overflow: visible` ปล่อยให้ล้นออกนอก margin — เทสต์ HTML ทุกตัวเขียวเพราะไม่มีตัวไหนวัดเรขาคณิตของ PDF
- **Correct Pattern/Solution:**
  - ตารางที่มีคอลัมน์มาก (PV) ใส่คลาส `pv-items` แล้วบังคับ `table-layout: fixed; width: 100%` + ลด padding แนวนอน + ให้หัวคอลัมน์ wrap (`white-space: normal`)
  - `.cell-muted` กลางเป็น `nowrap` (เหมาะกับเอกสารอื่น) ⇒ ในตาราง PV ต้อง override เป็น `normal` ไม่งั้นข้อความทับคอลัมน์ข้าง ๆ
  - ปรับความกว้างคอลัมน์ให้ช่องแคบ (หมวด/กระเป๋า/หลักฐาน) พอสำหรับ wrap 2 บรรทัด แล้วปล่อย "รายละเอียด" เป็นคอลัมน์ยืดหยุ่นที่เหลือ
  - **ตรวจด้วยการเรนเดอร์ PDF จริง**: รัน `html_to_pdf` ผ่าน Gotenberg local + `pymupdf` แล้ววัดความยาวเส้นแนวนอนที่ยาวสุด (ควรจบที่ขอบเนื้อหา x≈997 ที่ 130dpi ไม่ใช่ 1074) — HTML test อย่างเดียวจับบั๊กนี้ไม่ได้
  - snapshot ที่ไม่มีข้อมูล (เช่น ช่องทางของ DEP รุ่นเก่า) ⇒ **ซ่อนทั้งแถว** อย่าพิมพ์ `-`
- **Rule:** (1) 🔴 ตาราง >6 คอลัมน์ต้อง fixed layout (2) 🔴 อย่าให้หัวคอลัมน์ nowrap ในตารางกว้างจำกัด (3) 🔴 เปลี่ยนเทมเพลต PDF ต้องดู PDF จริงอย่างน้อยหนึ่งรอบก่อน merge
- **Tests/Verification:** `backend/tests/test_finance_pdf_a4_shell.py::test_voucher_table_uses_fixed_layout_so_the_frame_stays_inside_the_margins`, `test_finance_document_adapters.py::test_deposit_hides_channel_row_when_snapshot_has_none`
- **Date Added:** 2026-11-26

### 💰 เติมยอดอัตโนมัติในแผ่นรับเงินต้องหักเครดิตที่ตัดได้ (`ready_to_apply`) — เติมยอดคงค้างดิบทำให้เกินบิลทันที
- **Context/Problem:** ผู้ใช้ขอให้เปิดแผ่น "รับเงิน" (ทั้งหน้าบัญชีรายบุคคลแบบรวมและรายคน) แล้วช่อง "เงินสดที่รับ" เติมยอดคงค้างให้เอง · การเติม `outstanding_total` ตรง ๆ ดูถูก แต่พังเมื่อนักเรียนมีเครดิต
- **Root Cause:** `ReceiveMoneyModal` ติ๊ก "ใช้เครดิต" ให้เองเมื่อ `credit_balance > 0` และ preview ส่งทั้งเงินสด + เครดิตเข้าการจัดสรร ⇒ ถ้าเติมยอดคงค้างเต็ม เงินสด+เครดิต > ยอดบิล ⇒ `EXCESS_NOT_ALLOWED` ตั้งแต่เปิดแผ่น กดยืนยันไม่ได้จนกว่าผู้ใช้จะแก้ยอด
- **Correct Pattern/Solution:**
  - เติม `amount = outstanding_total − ready_to_apply` (backend คำนวณ `ready_to_apply = min(credit_balance, outstanding_total)` อยู่แล้ว) = เงินสดที่ยังต้องเก็บจริง
  - ไม่ใช้ `credit_balance` แทน `ready_to_apply` — เครดิตส่วนที่ไม่มีบิลให้ตัดไม่ควรเอามาหักยอดที่ต้องเก็บ
  - ยอดที่เติม ≤ 0 (เครดิตครอบทั้งหมด) ⇒ ปล่อยช่องว่าง ไม่ใช่ 0 — ใช้เครดิตล้วนได้ตามเดิม
  - เติมเฉพาะตอน `initialize()` (เปิดแผ่น/เปลี่ยนคน) — `refreshAccount()` หลัง 409 ห้ามทับยอดที่ผู้ใช้พิมพ์
- **Rule:** (1) 🔴 autofill เงินสด = คงค้าง − ready_to_apply (2) 🔴 อย่าแตะยอดที่ผู้ใช้แก้ตอน refresh (3) 🔴 เครดิตครอบหมด ⇒ ค่าว่าง
- **Tests/Verification:** `frontend/src/components/finance/__tests__/ReceiveMoneyModal.spec.ts` (เติมยอดคงค้างเมื่อไม่มีเครดิต, หัก ready_to_apply, เครดิตครอบหมด ⇒ null)
- **Date Added:** 2026-11-26

### 📎 ไฟล์หลักฐานการเงิน (รูป + PDF) — signed URL, atomic write, PDF sanitize/merge และกับดัก `response_model`
- **Context/Problem:** เพิ่มระบบแนบไฟล์หลักฐาน (รูป/PDF) ในการเงิน โดยลอกแบบ PRSC Issue Images (PR #120) และต้องต่อท้ายไฟล์แนบเข้า PDF ของเอกสารการเงินด้วย
- **Correct Pattern/Solution:**
  - **Signed URL ไม่ใช่ Bearer**: `<img src>`/แท็บ PDF ใหม่ส่ง header ไม่ได้ ⇒ HMAC-SHA256(`finance-file:v1:{id}:{variant}:{viewer}:{exp}`) ตัด 16 ไบต์ base64url · ผูก viewer + ตรวจสิทธิ์ซ้ำทุก GET (`require_member`) · exp ปัดรอบ 5 นาที (URL นิ่ง) · คืน path relative ให้ frontend เติม `VITE_API_BASE_URL`
  - **Atomic write**: `tmp/*.part` → `flush` → `os.fsync` → `os.replace` (FS เดียวกัน) · containment ใช้ `os.path.commonpath` **ไม่ใช่ `startswith`** (กัน `/data/media2`) · key ต้องผ่าน regex ที่ owner_type เป็น alternation ของค่าที่รู้จัก (fail-closed)
  - **เขียนไฟล์ก่อน INSERT**: crash = orphan file ที่ purge เก็บได้ ≠ แถวชี้ไฟล์หาย (ผู้ใช้เห็นไฟล์แตกตลอดกาล)
  - **PDF**: ตรวจ magic `%PDF-`, ปฏิเสธ encrypted, จำกัดหน้า, **เขียนใหม่ด้วย `PdfWriter`** (เก็บเฉพาะหน้า) ⇒ ตัด JS/embedded files · เสิร์ฟด้วย `Content-Security-Policy: sandbox`
  - **ต่อท้ายเอกสาร**: จุดเดียว `render_receipt_pdf` (PV/INC/CERT เรียกผ่านจุดนี้) · หา owner จาก `legacy_transaction_id`/`student_payment_id`/`payment_event_id` + voucher/income lines (`pv_receipt_id`/`inc_receipt_id`) + `related_receipt_id` 1 hop · dedupe ด้วย attachment id · รูป → หน้า A4 150dpi (Pillow), PDF → pypdf · ทำใน threadpool หลัง Gotenberg และไม่ถือ DB connection
  - **กับดัก `response_model`**: `TransactionCreateResponse` ต้องประกาศ `transaction_id` ไม่งั้น FastAPI ตัดทิ้งเงียบ ๆ ⇒ create-then-upload ทำไม่ได้โดยไม่มี error
  - **อัปหลังสร้าง record**: อัปเป็นชุดละ `MEDIA_MAX_UPLOAD_PER_REQUEST` (5) — 20 ไฟล์ × 20MB ไม่ควร buffer ในคำขอเดียว · อัปพลาด = record บันทึกแล้ว ห้าม throw เข้า catch หลัก (จะชวนผู้ใช้กดซ้ำ)
  - **ตัวนับในประวัติ**: `attachment_file_count` เป็นคนละตัวกับ `attachment_count` (จำนวนใบกระดาษที่พิมพ์บนเอกสาร) — อย่าใช้ชื่อทับกัน · journal synthetic id ติดลบห้ามส่งเข้าคิวรี
  - **เทสต์**: `conftest.py` ตั้ง `settings.MEDIA_STORAGE_DIR = tempfile.mkdtemp()` **ก่อน** import app (storage cache ผูก `(backend, dir)`)
- **Rule:** (1) 🔴 ไฟล์ส่วนตัวห้ามเสิร์ฟด้วย static/Bearer (2) 🔴 เขียนไฟล์ก่อน INSERT (3) 🔴 PDF ต้อง sanitize ก่อนเก็บ (4) 🔴 ทุกอัปโหลดต้องตรวจสิทธิ์/โควตาใน transaction เดียวและตรวจซ้ำทุก GET
- **Tests/Verification:** `backend/tests/test_media_storage.py`, `test_media_signing.py`, `test_finance_attachments.py`, `test_finance_attachments_api.py`, `test_document_attachments.py` · `frontend/src/components/finance/__tests__/FinanceFileUploader.spec.ts`
- **Date Added:** 2026-11-26

### 🧭 `scrollBehavior` ของ vue-router ไม่ช่วยเมื่อตัวเลื่อนคือ `<main>` — หน้าขาวหลังเปิดเอกสารจากลิสต์ยาว
- **Context/Problem:** ผู้ใช้ติ๊ก/เปิดแถวกลางลิสต์ทะเบียนเอกสาร แล้วจอเลื่อนลงล่างสุดจนดูเหมือนหน้าขาว
- **Root Cause:** `MainLayout`/`GlobalLayout` ใช้ `<main class="overflow-y-auto">` เป็นตัวเลื่อน ⇒ `window.scrollY` = 0 ตลอด · `scrollBehavior` ที่คืน `{ top: 0 }` ไปเรียก `window.scrollTo` (no-op) · `<main>` คง `scrollTop` เดิม → หน้า detail สั้นกว่าจึงค้างใต้จอ
- **Correct Pattern/Solution:**
  - ใส่ `data-scroll-container` ที่ `<main>` ของทั้งสอง layout
  - `router/scroll.ts::resetLayoutScroll()` ตั้ง `el.scrollTop = 0` เองแล้ว **คืน `false`** (ห้ามคืน `{ el }`/`{ top }` — vue-router ลงเอยที่ `window.scrollTo` อยู่ดี)
  - กดย้อนกลับ: ใช้ `savedPosition` ตั้ง `scrollTop` ใน `requestAnimationFrame` (ความสูงหน้าเปลี่ยนหลัง render)
  - checkbox ในลิสต์ที่คลิกแล้วเปิดแถว ต้อง `@click.stop` + `@mousedown.prevent` และ `onRowClick` เช็ค `closest('input,button,a,label,select')`
  - **ติ๊ก checkbox แล้ว Header หาย/จอขาวครึ่งจอ (ต้นตอจริง 2026-12-01):** `<input class="sr-only">` เป็น `position:absolute` — ถ้า `<label>` ที่ครอบ **ไม่มี `relative`** มันจะเกาะ containing block ไกลสุดคือ `<div class="relative h-[100dvh] overflow-hidden">` ของ layout · `overflow-hidden` **ยังเป็น scroll container** (แค่ห้ามผู้ใช้เลื่อนเอง) ⇒ เบราว์เซอร์แอบ `scrollTop` เปลือกนอกลงตอน focus ไปที่ input ของการ์ดล่าง ๆ · ทางแก้: (ก) shell ใช้ **`overflow-clip`** (ไม่เป็น scroll container เลย) (ข) `<main>` มี `relative` กัน absolute หลุดออกทั้งหน้า (ค) ทุก `<label>` ที่ครอบ sr-only input มี `relative` ⇒ input เกาะกล่องเล็กของตัวเอง
  - อย่าแก้ด้วย JS guard/`mousedown.prevent`/`tabindex=-1` — แก้ที่ CSS ต้นตอ (guard ที่เคยใส่ไว้ถูกลบแล้ว)
- **Rule:** (1) 🔴 ตัวเลื่อนของแอปคือ `<main data-scroll-container>` ไม่ใช่ window (2) 🔴 scrollBehavior ต้องคืน `false` หลังรีเซ็ต container เอง (3) 🔴 `sr-only` input ทุกตัวต้องมี `relative` ที่ ancestor ใกล้สุด (4) 🔴 shell layout ใช้ `overflow-clip` ไม่ใช่ `overflow-hidden`
- **Tests/Verification:** `frontend/src/router/__tests__/scroll.spec.ts` + Playwright: ติ๊ก checkbox ที่มองเห็นใน viewport → `main` และ shell ต้องมี `scrollTop` เท่าเดิม
- **Date Added:** 2026-11-27

### 🏷️ `displayName()` เติมคำนำหน้าแล้ว — หน้าจอห้ามต่อ `prefix` ซ้ำ ("นายนาย")
- **Context/Problem:** หน้านักเรียนขึ้น "นายนาย ชินภัทร จินะรักษ์" · หน้าบัญชีคำนำหน้าติดชื่อไม่มีช่องว่าง
- **Root Cause:** ตั้งแต่ `ad7b489` `displayName()` รวม `prefix` เข้าไปแล้ว แต่ 3 วิวเทมเพลตยัง `{{ student.prefix + ' ' }}{{ displayName(student) }}` · `auth.currentUserName` และ `AccountView` ต่อ `${prefix}${first_name}` เอง (ข้อมูล DB ถูกต้อง)
- **Correct Pattern/Solution:** แสดง `{{ displayName(x) }}` อย่างเดียว · ค่าที่ไม่ใช่ template (auth store, AccountView) เรียก `displayName({prefix, first_name, ...})`
- **Rule:** (1) 🔴 ห้ามต่อ prefix เองหน้า `displayName()` (2) 🔴 เปลี่ยนรูปแบบชื่อ = แก้ที่ `utils/name.ts` ที่เดียว
- **Tests/Verification:** `frontend/src/utils/__tests__/nameUsage.spec.ts`, `frontend/src/stores/__tests__/auth.spec.ts`
- **Date Added:** 2026-11-27

### 🎯 ทะเบียนเอกสาร: backend ตัดสิน `void_target` — frontend ห้ามเดา endpoint จาก `doc_type`
- **Context/Problem:** ผู้ใช้ต้องการกดยกเลิกเอกสาร **ทุกชนิด** จากทะเบียน (`/finance/documents`) เดิมปุ่มมีเฉพาะใบแจ้งหนี้ และเอกสารอื่นขึ้นข้อความ "ยกเลิกที่หน้าอื่น"
- **Root Cause:** เอกสารในทะเบียนเป็น "ภาพสะท้อน" ของ record ต้นทางคนละตาราง (REC/DEP←payment event, PV/CERT←expense voucher, INC←income batch, ACK←receipt_no, legacy←finance_transaction) ⇒ `doc_type` ไม่พอจะรู้ว่าเรียก endpoint ไหนด้วย id อะไร
- **Correct Pattern/Solution:**
  - backend: `services/finance/document_void_target.py::resolve_void_target()` (pure) ตัดสินกติกา — event ก่อน legacy, CERT ห้าม fallback legacy, RPT ใช้ `draft|final`, voided/deleted → `None`
  - list CTE ต้องเพิ่ม `legacy_transaction_id`, `document_meta->>'voucher_id'/'batch_id'`, `deleted_at` **ทั้งสองฝั่ง UNION** (ฝั่ง RPT ใส่ `NULL` ชนิดให้ตรง)
  - ประกาศ `void_target` ใน `DocumentListItem` **และ** `DocumentDetailResponse` (ลืม = FastAPI ตัดทิ้งเงียบ ๆ)
  - frontend: `utils/documentVoid.ts` เป็นจุด dispatch เดียว (`voidActionLabel`/`voidDialogCopy`/`dispatchDocumentVoid`) · legacy = `reasonRequired=false` (ไม่ส่ง reason ปลอม) · ใช้ `Boolean(void_target)` ไม่ใช่ `!== null` เพื่อรองรับ rolling deploy
  - หลัง void สำเร็จ ลบแถวที่เลือกซึ่งมี `method+id` เดียวกันด้วย (PV↔CERT ถูกยกเลิกพร้อมกัน)
- **Rule:** (1) 🔴 endpoint void เลือกจาก `void_target.method` เท่านั้น (2) 🔴 409/400 (บิลถูกอ้าง/กระเป๋าไม่พอ/RPT ไม่ใช่ฉบับล่าสุด) ต้องแสดงใน modal โดยไม่ปิด (3) 🔴 legacy revert ไม่รับ reason
- **Tests/Verification:** `backend/tests/test_finance_document_void_target.py`, `test_finance_document_registry.py::test_registry_void_target_per_doc_type`, `frontend/src/utils/__tests__/documentVoid.spec.ts`, `frontend/src/components/finance/__tests__/VoidReasonModal.spec.ts`
- **Date Added:** 2026-11-27

### 💰 ใบแจ้งหนี้รวมยอด/ใบรับทราบ ต้องนับ **ค่าปรับ** ด้วย — predicate ของเอกสารต้องตรงกับยอดที่หน้าจอโชว์
- **Context/Problem:** 2026-12-01 ผู้ใช้เปิดค่าปรับล่าช้า (ระบบออก 6 ใบ) แล้วออกใบแจ้งหนี้รวมต่อคน — ยอดบนใบ **ไม่รวมค่าปรับ** ขณะที่กล่องยืนยันก่อนออก (คำนวณจาก `outstanding_total` ของบัญชีรายบุคคล) รวมค่าปรับ ⇒ ตัวเลขสองที่ไม่ตรงกัน และผู้ปกครองเห็นยอดคนละชุด
- **Root Cause:** `_load_student_outstanding` / `_list_room_debtors` กรอง `FC.collection_kind = 'project'` (ออกแบบไว้ตั้งแต่ P6.1 เพราะค่าปรับมี INV- รายใบ) แต่ยอดค้างที่ผู้ใช้เห็น (`get_all_debtors`, บัญชีรายบุคคล, MyDebts, รายงานอายุหนี้) **ไม่กรอง kind** ⇒ "predicate drift" ที่เทสต์ P6.1 เคยเขียนเตือนไว้เอง (ยอดบนใบต้องเท่ากับหน้าลูกหนี้)
- **Correct Pattern/Solution:**
  - เอา `collection_kind = 'project'` ออกจากทั้งสอง query — ใบแจ้งหนี้รวมและ ACK (`_collect_ack_entries`) จึงนับทุกบิลอัตโนมัติ
  - ค่าปรับยังมี INV- รายใบของตัวเอง (`_issue_fine_invoice`) — ใบรวมคือ **ภาพยอดค้างทั้งหมด ณ วันออก** เอกสารสองชุดใช้คู่กันได้
  - `_AGGREGATE_TITLE_TEMPLATE` เปลี่ยน "ยอดค้างชำระรวม N โครงการ" → "**N รายการ**" (บรรทัดอาจเป็นค่าปรับ ไม่ใช่โครงการ)
  - "ออกทั้งห้อง" ต้องไม่ข้ามคนที่ค้างเฉพาะค่าปรับ — มีเทสต์บังคับ
- **Rule:** (1) 🔴 ยอดที่ใบแจ้งหนี้/ACK เรียกเก็บ = ยอดค้างที่หน้าลูกหนี้/บัญชีรายบุคคลโชว์ — predicate ต้องชุดเดียวกัน (2) 🔴 ห้ามกรอง `collection_kind` เฉพาะฝั่งเอกสาร เว้นแต่ UI กรองด้วยชุดเดียวกันและบอกผู้ใช้ (3) 🔴 เปลี่ยนชื่อหัวข้อเอกสารที่ผู้ใช้เห็น ต้องอัปเดตเทสต์ assertions ทุกจุดที่ยึดสตริงนั้น
- **Tests/Verification:** `backend/tests/test_finance_invoices.py` (ใบรวมนับค่าปรับ + ยอดเท่าหน้าลูกหนี้, ออกทั้งห้องได้ถึงคนที่ค้างเฉพาะค่าปรับ), `test_finance_receipts.py` (หัวข้อ "N รายการ"), `test_finance_acknowledgements.py`
- **Date Added:** 2026-12-01

### 📄 ใบรับทราบยอดค้างเกิน 1 หน้า: แบ่งแถวที่ backend (20/หน้า) ไม่ปล่อยให้ Chromium ตัดเอง
- **Context/Problem:** ผู้ใช้รายงาน 2026-12-01 ว่า ACK ที่มีรายชื่อเยอะจะล้นไปหน้าถัดไปโดย **ไม่มีหัวข้อไม่มีเลขหน้า** และช่องเซ็นไปเบียดอยู่ท้ายตารางหน้าแรก (ผู้ใช้ต้องการ: "หน้าแรก 20 รายการ ที่เหลือขึ้นหน้าใหม่ ยก Header + กำกับเลขหน้า")
- **Root Cause:** shell v2 เป็น `.doc` เดียวแบบ flex (`min-height:271mm`) — Chromium แตกหน้าได้เองเฉพาะ `thead` ของตาราง แต่ **หัวเรื่อง/แบรนด์/เลขหน้าไม่ถูกยกมา** และจำนวนหน้าไม่รู้ล่วงหน้าจึงเขียน "หน้า k/n" ไม่ได้ · ยังมีกับดัก padding: `.doc` มี `padding: 13mm…` ซึ่งมีผลเฉพาะหน้าแรก ⇒ หน้าถัดไปจะชิดขอบบนกระดาษ
- **Correct Pattern/Solution:**
  - `_ACK_ROWS_PER_PAGE = 20` ใน `invoice_documents.py` → `_document_context_invoice_v2` สร้าง `ack_pages` (slices + `page_no` + `start_index`) และ `multipage`
  - `_acknowledgement_body_v2.html` วนหน้า: หน้าแรกมี doc_header + info band (มีแถว "หน้า 1/n"); หน้าถัดไปเรียก `doc_header` ซ้ำ + `.ack-cont-meta` ("เลขที่ …" / "หน้า k/n") แล้วตารางไหลต่อ (เลขลำดับใช้ `start_index + loop.index`)
  - ยอดรวม/หมายเหตุ/ลายเซ็น/ท้ายกระดาษ อยู่ใน `{% if loop.last %}` เท่านั้น
  - shell: `.v2-doc.multipage { display: block }` + `.v2-doc.multipage .doc-content { display:block }` (ปิด flex ตอนแบ่งหน้า) และ `.ack-page + .ack-page { break-before: page; padding-top: 13mm }` เติมขอบบนหน้าที่ 2..N
  - `break-inside: avoid` ให้ `.sig-band`, `.bill-grand-band`, `.lower-band`, `.ack-cont-meta`
  - เทมเพลตมี fallback: ถ้า context ไม่มี `ack_pages` ใช้ `ack_entries` เป็นหน้าเดียว (กันเทมเพลตทดสอบ/เอกสารเก่าพัง)
- **Rule:** (1) 🔴 เอกสารที่รายการไม่จำกัดต้องแบ่งหน้าที่ backend/context ไม่ใช่พึ่ง browser — ไม่งั้นหัวข้อ/เลขหน้าหาย (2) 🔴 `padding` ของ `.doc` มีผลเฉพาะหน้าแรก ⇒ หน้าที่ 2+ ต้องเติม `padding-top` เอง (3) 🔴 ช่องเซ็น/ยอดรวมอยู่หน้าสุดท้ายเสมอ (4) 🔴 ตรวจ PDF จริงกับ Gotenberg (A4) ก่อนส่ง — HTML ที่ถูก ≠ กระดาษที่ถูก
- **Tests/Verification:** `test_finance_invoice_channels_ack.py` (ACK 21 คน → `ack_page_count=2`, 20+1 แถว, มี "หน้า 2 / 2", ลายเซ็น/ยอดรวมครั้งเดียว, ใบเดียวไม่มีเลขหน้า), `test_finance_pdf_a4_shell.py`; เรนเดอร์จริงด้วย Gotenberg 8.40 → `pdfinfo` = 2 หน้า A4 และตรวจ PNG ด้วยตา
- **Date Added:** 2026-12-01
