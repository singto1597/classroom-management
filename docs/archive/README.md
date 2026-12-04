# Archive — legacy knowledge base

โฟลเดอร์นี้เก็บประวัติแบบ **frozen** ของ `docs/skills.md` เดิม (305 lessons, 5,226 บรรทัด) ที่ย้ายมาทั้งไฟล์เมื่อ **2026-12-04** โดยไม่แก้แม้แต่ไบต์เดียว

## ทำไมต้อง freeze

- ใช้เป็นหลักฐานย้อนหลังและเป็นแหล่งอ้างอิงของ migration manifest
- บทเรียนใหม่ **ห้าม append ที่นี่** — ให้เขียนลง `.agents/skills/<skill>/references/*.md` หรือ `docs/domains/*.md` ตามเจ้าของเรื่อง
- ถ้ากฎเดิมถูกแทนที่ ให้แก้ที่ skill/domain ใหม่ ไม่ใช่แก้ archive

## ไฟล์

| ไฟล์ | คืออะไร |
|---|---|
| `legacy-skills.md` | ไฟล์เดิมทั้งไฟล์ (byte-identical) — sha256 `9142401c5c69ae21f1a9f559daaf9b98a7e75627b7169415ea0982e93e59e85e` |
| `skills-migration-manifest.json` | manifest 305 entries: ทุกหัวข้อเดิมถูกจัดไป skill/domain/archive ครบ พร้อม `section_sha256` และ destination |

## กฎที่ CI ตรวจ

- `archive_sha256` ใน manifest ต้องตรงกับ hash ของ `legacy-skills.md`
- archive entries ใน manifest ต้องชี้บรรทัด/heading ที่มีจริงในไฟล์
- ห้ามมี reference ใหม่ชี้กลับมาที่ `docs/skills.md` — ใช้ `.agents/skills/...` หรือ `docs/domains/...` แทน

## อ่านต่อ

- โครงสร้างใหม่: `.agents/skills/README.md` (ถ้ามี) หรือ `CLAUDE.md`
- domain docs: `docs/domains/`
- กติกากลาง: `CLAUDE.md` หัวข้อ Agent Skills / anti-bloat contract
