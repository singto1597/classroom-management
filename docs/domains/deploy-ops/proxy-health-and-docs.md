# Proxy, Health and Docs Tooling

> ขอบเขต: nginx/security headers, Cloudflare กับ `TRUSTED_PROXY_HOPS`, ตัวตรวจ config และเครื่องมือเอกสาร
>  semantics ของ `/health` และ rate limit ที่ผูกกับ proxy ดู `deploy-and-rollout.md`

## Do not run a repo-wide formatter on this repo
<!-- origin: L1360 sha:6dbfe1a1d96d -->
**Trigger:** จะรัน `npm run format` (`prettier --write src/`) หรือคำสั่งฟอร์แมตทั้งโปรเจกต์
**Rule:** `src/` ทั้งหมดไม่เคยถูกจัดฟอร์มด้วย Prettier ภายใต้ config ใดเลย ⇒ รันแล้ว rewrite ~67 ไฟล์ / ~4,000 บรรทัดที่ไม่เกี่ยวกับงาน และกลบการเปลี่ยนแปลงจริง. ไม่ใช่เรื่อง `semi` อย่างเดียว — วัดด้วย `prettier --check` แล้วต่างกันทั้ง `semi: true` และ `semi: false` (สลับ quote/`printWidth` ก็ยัง 72–73 ไฟล์) และไม่มี CI gate ตรวจ `prettier --check`. ฟอร์แมตทั้ง repo = การเปลี่ยนแปลงที่ต้องขออนุญาตและทำเป็นคอมมิตแยกตอน branch ว่าง. สไตล์ที่ยึดคือสไตล์ของโค้ดจริง (repo นี้ใช้เซมิโคลอน) ไม่ใช่สไตล์ใน config
**Correct pattern:** จัดฟอร์แมตไฟล์เดียวด้วย `npx prettier --write --semi true <file>` (flag ชนะ config). ถ้า diff หลุดแล้วให้ `git stash push -- <path>` (กู้คืนได้ ต่างจาก `git checkout --` ที่ทิ้งถาวร). ก่อนสรุปว่า config ไหนผิด ให้รัน `npx prettier --check` กับ config ผู้สมัครแต่ละตัวแล้วนับไฟล์จริง
**Verification:** `npx prettier --check "src/**/*.{ts,vue}"` จาก `frontend/` และ `git diff --stat` มีจำนวนไฟล์ตรงกับที่ตั้งใจแตะ; `git status` ไม่มีไฟล์อื่นโผล่

## A recorded lesson does not enforce itself
<!-- origin: L2714 sha:edec635676a6 -->
**Trigger:** รันงานหลายตัวเป็นชุด (loop/template command) โดยอิงบทเรียนที่เคยเขียนไว้ใน `.agents/skills/` หรือ `docs/domains/`
**Rule:** "รู้แล้ว" ≠ "กันได้" — เมื่อรันของหลายอย่างพร้อมกัน ความต่างเฉพาะตัวของแต่ละตัวจะถูกกลืน. ต้องดึง "วิธีรัน" ของแต่ละตัวออกมาเทียบก่อนจัดกลุ่ม (`grep -nE 'cwd=|docker|sys\.executable' backend/tests/_mutation_*.py`) และแยกคิวตัวที่ต้องรันใน container. exit code ≠ 0 พร้อม traceback = ยังไม่ได้ทดสอบอะไร ห้ามนับเป็นผ่าน และต้องตรวจว่า harness พิมพ์ผลของ mutant ครบทุกตัวหรือไม่. ถ้าคำสั่งไม่สม่ำเสมอกัน ให้เขียนแยกตรง ๆ ดีกว่ารวบเป็น loop สวย ๆ. ก่อนทำงานชนิดเดิมรอบถัดไป ต้องเปิดอ่านบทเรียนก่อนลงมือ
**Correct pattern:**
```bash
grep -nE 'cwd=|docker|sys\.executable' backend/tests/_mutation_*.py
# ตัวที่ต้องรันใน container แยกคำสั่ง ไม่ใช้ template เดียวกับตัวที่รันบน host
docker run --rm -v "$PWD/backend:/app" -w /app <image> python tests/_mutation_jsonb_meta.py
```
**Verification:** ทุก harness พิมพ์ผลครบทุก mutant; ไม่มี `FileNotFoundError`/`/app` ใน log; จำนวน mutant ที่รายงานตรงกับจำนวนที่นิยาม

## `ast` column offsets are UTF-8 byte offsets, not character offsets
<!-- origin: L3004 sha:d4ef37f798ab -->
**Trigger:** เขียนสคริปต์ใช้ `ast` แทรก/ตัดโค้ดในไฟล์ที่มีข้อความไทย แล้ว slice สตริงด้วย `col_offset`/`end_col_offset`
**Rule:** CPython เก็บ offset เป็น **byte offset (UTF-8)** แต่การ slice สตริง Python นับเป็นตัวอักษร ⇒ อักขระไทย 3 byte/ตัวทำให้ offset เพี้ยนแบบคูณสาม. อาการคือ "พังเงียบ": ตราบใดที่ข้อความก่อนจุดตัดเป็น ASCII ล้วน โค้ดดูถูกต้อง บั๊กจะรออยู่ในโค้ดและโผล่เฉพาะเมื่อมีอักขระนอก ASCII หลังจุดตัด. ต้องแปลง byte → char ก่อนใช้กับสตริง หรือใช้ `ast.get_source_segment` เมื่อต้องการอ่านโค้ด. สคริปต์แปลงโค้ดต้อง `ast.parse` ไฟล์ผลลัพธ์ **ก่อน** เขียนทับ
**Correct pattern:**
```python
def pos(lineno: int, byte_col: int) -> int:
    line = lines[lineno - 1]
    char_col = len(line.encode("utf-8")[:byte_col].decode("utf-8"))
    return starts[lineno - 1] + char_col
```
**Verification:** `ast.parse` ผ่านทุกไฟล์ที่แก้; รันเทสต์ของโมดูลนั้นครบ; สคริปต์ AST ตรวจซ้ำว่าไม่มี call site เป้าหมายตกค้าง

## Never grep a whole self-documenting config file
<!-- origin: L3379 sha:2be60ca9f09d -->
**Trigger:** เขียนตัวตรวจที่สแกน `docker-compose.app.yml`, nginx config หรือไฟล์ที่มีคอมเมนต์อ้างโค้ดจริง
**Rule:** คอมเมนต์ในไฟล์เดียวกันมักยกตัวอย่างแพตเทิร์นจริง (เช่น `${IMAGE_TAG:?...}`) ⇒ regex ทั้งไฟล์นับเกินและตัวตรวจล้มทั้งที่ไฟล์ถูก. ต้องกรองเฉพาะ **บรรทัดที่ปฏิบัติการ** ก่อน (`re.match(r'\s*image:', line)`) แล้วค่อยจับแพตเทิร์นทีละบรรทัด. ตัวตรวจควรผูกกับ "บรรทัดที่ต้องมี" ไม่ใช่ "จำนวนที่เจอ" เพราะการนับรวมตอบไม่ได้ว่าตัวไหนขาด. ต้องทดลองกับไฟล์ที่จงใจทำให้พังก่อน commit ไม่งั้น CI จะเขียวตลอดกาลโดยไม่รู้ว่าตรวจอะไร
**Correct pattern:**
```python
img_lines = [l for l in lines if re.match(r'\s*image:', l)]
if len(img_lines) != EXPECTED_IMAGE_LINES:
    sys.exit(1)
for l in img_lines:
    if not re.findall(r'\$\{IMAGE_TAG:\?([^}]*)\}', l):
        sys.exit(1)   # ทุก service ต้องมีกับดัก
```
**Verification:** ทดสอบ 4 กรณี — ลบกับดัก, ใส่ขีดในข้อความ error, เพิ่ม service ที่ยังไม่มีกับดัก, ต้นฉบับ — ต้องล้ม 3 และผ่าน 1 ตามที่ออกแบบ

## Hand-written docs rot; generate the source of truth and gate it in CI
<!-- origin: L3581 sha:e19485dc834c -->
**Trigger:** เพิ่ม/แก้หัวข้อใน `.agents/skills/**/references/` หรือ `docs/domains/`, แก้ `docs/glossary.md`, หรือพบเอกสารอ้างเครื่องมือที่ไม่มีจริง
**Rule:** เอกสารที่เขียนมือและไม่มีด่านตรวจจะเน่าเงียบ ๆ (bug มีเทสต์จับ เอกสารไม่มี). เอกสารที่อ้างว่า "ต้องทำแบบนี้" ต้องชี้ไฟล์/ฟังก์ชันจริงได้ — เขียนชื่อ tool/โฟลเดอร์แล้วต้อง `grep` ยืนยัน (เช่นเคยอ้าง DaisyUI ที่ไม่ได้ติดตั้ง, อ้าง `docs/skill.md` ที่ไม่มีจริง). รายการที่โตทุกงาน (สารบัญ, glossary, changelog) ต้องมีตัวสร้าง + `--check`. glossary ต้องบันทึกความไม่ตรงที่ยังแก้ไม่เสร็จด้วย ("ยังไม่ตรง (แก้ใน P1)") ดีกว่าเขียนคำที่ยังไม่มีในระบบแล้วอ้างว่าถูกต้อง
**Correct pattern:** `scripts/check-agent-skills.mjs` ตรวจ frontmatter, line caps, manifest 305/305, archive sha256, origin markers และ symlink; `.github/workflows/ci-docs.yml` รัน `node scripts/check-agent-skills.mjs --strict` เมื่อ `.agents/**`, `.claude/**`, `docs/**`, `CLAUDE.md` เปลี่ยน. `docs/glossary.md` เป็นแหล่งเดียวของคำที่ผู้ใช้เห็น พร้อมตาราง "ค่าใน DB → คำไทย" จาก constants จริง (`STATUS_LABELS`, `ACTIVITY_STATUS_LABELS`, `DOC_TYPE_LABELS`)
**Verification:** `node scripts/check-agent-skills.mjs --strict` ผ่าน; เติม origin marker ปลอมหรือตัดหัวข้อออกแล้ว checker exit 1, คืนไฟล์แล้ว exit 0; `grep -rn "DaisyUI\|docs/skill\.md\|\[cite:" docs/ CLAUDE.md frontend/src` ไม่เหลือในไฟล์จริง

## nginx `add_header` does not merge across levels
<!-- origin: L4492 sha:64418367ed1e -->
**Trigger:** เพิ่ม security headers ใน `frontend/nginx.default.conf` หรือ `location` ใดตั้ง `add_header` เอง
**Rule:** `add_header` สืบทอดแบบ all-or-nothing — ถ้า `location` มี `add_header` แม้บรรทัดเดียว ทั้งชุดจาก `server {}` หายหมด ⇒ หน้าหลักมี CSP แต่ JS/ฟอนต์ไม่มี และ `curl -I /` ตรวจไม่เจอ. ต้อง `include` snippet เป็นราย `location` ทุกที่ที่มี `add_header`. `include` ไฟล์ที่ไม่ได้ `COPY` เข้า image = nginx start ไม่ขึ้น (crash-loop) ⇒ ต้อง `COPY` ไป path เดียวกับ `include` และห้ามวางใน `/etc/nginx/conf.d/` (ถูก include ระดับ `http {}`). คอมเมนต์ที่อ้าง `add_header` ทำให้ตัวตรวจแบบ grep ทั้งไฟล์หลอกตัวเองได้. CSP ของ SPA ต้องมี `style-src 'unsafe-inline'` เพราะ Vue ผูก `:style` เป็น style attribute; `<script type="application/ld+json">` ไม่ใช่สคริปต์ที่รัน จึงไม่ต้อง hash/nonce
**Correct pattern:**
```nginx
# snippets/security-headers.conf
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "camera=(self), microphone=(), geolocation=(), payment=(), usb=(), display-capture=()" always;
add_header Content-Security-Policy-Report-Only "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: blob: https:; connect-src 'self' https://classapi.singto1597.xyz https://classtestapi.singto1597.xyz; worker-src 'self'; manifest-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'; object-src 'none'" always;
```
```nginx
server {
    server_tokens off;
    include /etc/nginx/snippets/security-headers.conf;
    location /assets/ {
        include /etc/nginx/snippets/security-headers.conf;   # ต้องมี ไม่งั้น Cache-Control ทำให้ header หายทั้งชุด
        add_header Cache-Control "public, max-age=31536000, immutable" always;
    }
}
```
CSP ขึ้นด้วย `-Report-Only` ก่อน แล้วค่อยเปลี่ยนชื่อ header เมื่อรายงานเงียบจริง; `server_tokens off` ปิดเวอร์ชัน ไม่ได้ปิด `Server: nginx`. ด่าน CI (`ci-compose.yml`) ตัดคอมเมนต์ก่อนตรวจ เดินหา block ด้วยการนับปีกกา ตรวจว่าทุก `location` + `server` มี `include`, มี `server_tokens off`, ไม่มี `Content-Security-Policy` (บังคับใช้) หลุดเข้ามาก่อนกำหนด และตรวจว่า `COPY` ใน Dockerfile ตรงกับ `include`
**Verification:** `nginx -t` ใน container ที่เมานต์ไฟล์เข้า path จริง และ `wget -S` ยิงทุก path (`/`, `/assets/x`, `/sw.js`) เห็น header ครบและ `Cache-Control` ไม่หาย — ไม่ใช่ดูแค่ `/`

## Behind Cloudflare does not mean the origin is closed
<!-- origin: L4569 sha:3a02378b38f8 -->
**Trigger:** จะตั้ง `TRUSTED_PROXY_HOPS` หรือเปิด `RATE_LIMIT_ENABLED` บน production ที่มี Cloudflare อยู่หน้า
**Rule:** Cloudflare เป็นทางเข้าที่สะดวก ไม่ใช่ประตูที่ปิด — ถ้าพอร์ต 80 ของ origin เปิดจากอินเทอร์เน็ตตรง ๆ ผู้โจมตีข้าม DNS ไปยิง IP พร้อม `Host:` ของโดเมนได้ และ Traefik ไม่ล้าง `CF-Connecting-IP` ⇒ hops=2 จะเชื่อ IP ที่ผู้โจมตีพิมพ์มาเอง ทั้งใน `audit_logs` และคีย์ rate limit. ทางกลับกัน hops=0 ทำให้ทุกคำขอได้ IP ของ Traefik ⇒ เพดาน `auth_login` กลายเป็นเพดานรวมทั้งโรงเรียน. `TRUSTED_PROXY_HOPS` กับ rate limit เป็นคู่แฝด: เปิด hops ก่อนได้ แต่ห้ามเปิด rate limit ตอน hops=0. ค่าเหล่านี้อยู่ใน `.env` ของ checkout ที่ deploy (ไม่ใช่ `.env.example`) และเมื่อปิด rate limit ต้องเขียนเหตุผลใน `.env` เอง
**Correct pattern:** ลำดับห้ามสลับ — (1) ไฟร์วอลล์รับ TCP 80 จากช่วง IP ของ Cloudflare เท่านั้น (ต้องใช้ sudo) (2) ตรวจจากโหนดภายนอกว่า `nc -zv <ip> 80` ไม่ติด แต่ผ่านโดเมนยังใช้ได้ (3) ตั้ง `TRUSTED_PROXY_HOPS=2` → deploy → ตรวจ `audit_logs` ว่าเป็น IP จริงของผู้ใช้ (4) จึงเปิด `RATE_LIMIT_ENABLED=true` และทดสอบ spoof `CF-Connecting-IP: 1.2.3.4`
**Verification:** ก่อนตัดสินให้วัดจริง — `curl -s https://api.ipify.org`, TCP check จากภายนอก 3 โหนด, และ `curl -H 'Host: <api domain>' http://<origin-ip>/api/version`; ถ้าข้อหลังตอบ 200 แปลว่า origin เปิด ⇒ ห้ามตั้ง hops > 0. หลังเปลี่ยนค่า ตรวจ `docker inspect <container> | grep -E '^(RATE_LIMIT_ENABLED|TRUSTED_PROXY_HOPS)='` และ `curl https://<api domain>/health` ยัง ok
