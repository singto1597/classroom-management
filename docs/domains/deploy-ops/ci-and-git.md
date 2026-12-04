# CI and Git

> ขอบเขต: การใช้ git/`gh`, การเปิด PR, release/version gate และ GitHub Actions ใน repo นี้
> หลักการ version ดู `docs/versioning.md`; คำสั่งทดสอบ/ฟอร์แมตดู `CLAUDE.md`

## Network commands need a retry loop
<!-- origin: L775 sha:3bec424c2839 -->
**Trigger:** `git push`, `gh pr create`, `git clone` หรือ `gh auth status` ขึ้น `dial tcp ... i/o timeout` — เครือข่ายของเครื่องนี้มีปัญหา DNS/egress เป็นพัก ๆ
**Rule:** อย่าประกาศ error จาก timeout ครั้งแรก. ห่อคำสั่ง network ด้วย loop ~5–8 รอบ เว้น ~20 วินาที และหยุดทันทีที่สำเร็จ. ใช้ `timeout 90 <cmd>` กันคำสั่งค้าง และรันเป็น background + `Monitor` เพื่อไม่ต้องรอเฉย ๆ
**Correct pattern:**
```bash
for i in $(seq 1 8); do
  timeout 90 git push -u origin "$branch" && break
  sleep 20
done
```
ทำแบบเดียวกันกับ `gh pr create`; ถ้าครั้งแรกผ่านก็ไม่ต้อง retry
**Verification:** คำสั่งจบด้วย exit 0 ภายในเพดานรอบ และไม่มี process ค้างหลัง `timeout`; ถ้ายังไม่ผ่านครบรอบจึงรายงานเป็น error พร้อมหลักฐาน

## Create a PR via REST when the `gh` token is invalid
<!-- origin: L881 sha:90294155801b -->
**Trigger:** `gh pr create` ได้ `HTTP 401: Requires authentication` แต่ `git push` ยังทำงานได้
**Rule:** `gh` เก็บ token แยกจาก git (`~/.config/gh/hosts.yml` อาจหมดอายุ) ขณะที่ git credential helper (`store`/`cache`) ยังมี PAT ใช้ได้ ⇒ ใช้ token ของ git ยิง GitHub REST API ตรง ๆ. ห้าม `cat ~/.git-credentials` หรือ echo token — ดึงผ่าน `git credential fill` แล้ว `unset`. body ที่มีภาษาไทย/emoji/quote ต้อง build JSON ด้วย Python `json.dumps` ไม่ยัดเข้า `-d` ตรง ๆ. ชื่อ branch ที่ push ต้องตรง `head`
**Correct pattern:**
```bash
CRED=$(printf "protocol=https\nhost=github.com\n\n" | git credential fill | sed -n 's/^password=//p')
BODY=$(python3 -c 'import json,sys; print(json.dumps({"title":sys.argv[1],"head":sys.argv[2],"base":"main","body":open(sys.argv[3]).read()}))' \
  "$TITLE" "$BRANCH" /tmp/pr_body.md)
curl -s -o /tmp/pr_response.json -w "%{http_code}" \
  -H "Authorization: token ${CRED}" -H "Accept: application/vnd.github+json" \
  -d "${BODY}" "https://api.github.com/repos/<owner>/<repo>/pulls"
unset CRED
```
อ่าน `html_url` จาก response แล้วแจ้งผู้ใช้ให้รัน `gh auth login -h github.com` เอง
**Verification:** HTTP code `201` และ `gh pr view <n> --json title,headRefName` ตรงกับที่ส่ง; ไม่มี token หลุดใน output หรือ shell history

## Parallel agents translating the same enum need a cross-file sweep
<!-- origin: L1028 sha:f550283b9935 -->
**Trigger:** กระจายงานแปลป้าย/enum ให้หลายเอเจนต์พร้อมกัน (เช่น แปลง `class_role`, `students.status` เป็นคำไทย)
**Rule:** แต่ละเอเจนต์แปลอิสระ ⇒ ค่าเดียวกันได้คนละคำข้ามหน้า โดยไม่มีใครผิด. ต้องมี "รอบเก็บกวาดข้ามไฟล์" เป็นขั้นบังคับหลังงานขนาน. จับด้วยการ grep **ตัวป้าย** ไม่ใช่ตัว enum แล้วยึดฝั่งที่โค้ดอื่นอ้างอยู่แล้วเป็นมาตรฐาน (เช่น filter ของ `StudentList.vue` ผูกกับ `'ปิดใช้งาน'`) ไม่ใช่ยึดฝั่งที่แก้ทีหลัง. ทางแก้ระยะยาวคือ export `ROLE_LABELS` จาก `stores/auth.ts` แล้วให้ทุกหน้า import (ตอนนี้ยังประกาศซ้ำหลายที่และไม่ได้ export)
**Correct pattern:**
```bash
grep -rn "เลขานุการ" src/                 # เจอ 'เลขานุการ' และ 'เลขานุการ (เรขา)'
grep -rn "ปิดใช้งาน\|ระงับการใช้งาน" src/
grep -rn "> ADMIN\|> STAFF" src/          # chip ที่ยังไม่แปล
```
**Verification:** grep แต่ละแนวคำเหลือรูปแบบเดียว; filter/ตัวกรองที่ผูกกับข้อความเดิมยังทำงาน; ไม่มี chip อังกฤษดิบข้างป้ายไทยในหน้าเดียวกัน

## Fetch before reasoning about PR scope
<!-- origin: L2021 sha:391702edb18b -->
**Trigger:** จะเปิด PR, นับคอมมิต, หรือเขียนคำเตือนว่า branch มีกี่เรื่อง
**Rule:** `origin/main` เป็น ref ท้องถิ่นที่ขยับเฉพาะตอน fetch ⇒ `git log origin/main` / `git rev-list --count` ตอบ "ตอนที่ fetch ครั้งล่าสุด" ไม่ใช่ตอนนี้ และไม่มีการเตือนว่าค้าง. ต้อง `git fetch origin` ก่อนสรุป base/จำนวนคอมมิต/ขอบเขต PR เสมอ. ตัวเลขที่เชื่อได้คือ `gh pr view <n> --json changedFiles,additions,deletions,commits` เพราะ GitHub คำนวณจาก base จริง. ถ้า commit ที่ production รันอยู่ตรงกับ merge commit ของ PR ที่เพิ่ง merge ⇒ งานนั้น deploy แล้ว ไม่ใช่งานค้าง
**Correct pattern:**
```bash
git fetch origin
git merge-base --is-ancestor <sha> origin/main && echo merged
git diff --shortstat <sha> origin/main    # ว่าง = เนื้อหาตรงกันแล้ว
gh pr view <n> --json changedFiles,additions,deletions,commits
```
**Verification:** คำเตือนใน PR/คอมมิตต้องตรงกับความจริงหลัง fetch; ถ้าข้อความไหนกลายเป็นเท็จให้แก้ทันที

## Never swallow stderr on commands that mutate external state
<!-- origin: L2028 sha:a2b853504d6e -->
**Trigger:** ใช้ `gh pr edit`, `gh api`, `git push` หรือ `curl` แล้วรายงานว่าสำเร็จ/ล้มเหลว
**Rule:** `gh pr edit` ยิง GraphQL ที่ขอ `projectCards` ซึ่งถูก sunset ⇒ query ล้มทั้งก้อน (`Projects (classic) is being deprecated`) แม้ไม่ได้แตะ Projects. เลี่ยงด้วย REST: `gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -F body=@/tmp/body.md`. ห้ามกลบ stderr (`>/dev/null 2>&1`) หรือต่อ `| tail` แล้ว `&& echo "✅"` — เขียน log แล้วอ่าน `echo "exit=$?"` แยก. คำสั่งที่แก้ state ภายนอกต้อง **อ่านกลับมายืนยัน** ไม่เชื่อ exit code อย่างเดียว
**Correct pattern:**
```bash
gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -F body=@/tmp/body.md > /tmp/edit.log 2>&1
echo "exit=$?"
gh api repos/<owner>/<repo>/pulls/<n> --jq '.body' | head
```
**Verification:** body ที่อ่านกลับตรงกับไฟล์; `exit=0` พร้อม log ว่าง; ถ้า exit ≠ 0 ให้แสดง stderr ก่อนสรุป

## A "missing" file is usually a different branch
<!-- origin: L3280 sha:ef4d23e277c6 -->
**Trigger:** จำนวนเทสต์ที่รันได้น้อยกว่าที่คาด หรือไฟล์/เทสต์ดูเหมือนหายไป
**Rule:** ตรวจ "แบรนช์" ก่อน "เครื่องมือ". คำอธิบายที่ต้องสมมติว่าทุกอย่างพังมักไม่ใช่คำตอบ — ไฟล์อาจถูก commit ไว้บนอีกแบรนช์ที่แยกจาก `main`. หนึ่งคอมมิต = หนึ่งเรื่อง และหนึ่งแบรนช์ = หนึ่งเรื่อง; คอมมิตหลายเรื่องซ้อนกันทำให้ PR หนึ่งใบพาหลายเรื่องและนับเทสต์สับสน. แตกแบรนช์ต่อเรื่อง (`git branch -f` ย่อแบรนช์ที่ยังไม่ push ได้) แล้ว cherry-pick ส่วนที่เหลือ
**Correct pattern:**
```bash
git log --oneline --all -- path/to/file          # ไฟล์นี้อยู่ในคอมมิตไหน
git branch --contains <sha>                      # แบรนช์ไหนมีคอมมิตนั้น
git cat-file -e <branch>:path/to/file && echo YES
```
**Verification:** จำนวนเทสต์ตรงกับผลรวมของไฟล์บนแบรนช์ที่รันจริง; `git log --all -- <file>` แสดงคอมมิตเดียวที่คาดไว้

## GitHub Actions only reads workflows at the repo root
<!-- origin: L3295 sha:c258755e593e -->
**Trigger:** จะสรุปว่า repo มี CI หรือ merge แล้ว deploy อัตโนมัติ
**Rule:** Actions ค้นหา workflow ที่ `.github/workflows/` **ของราก repository เท่านั้น** — ไฟล์ใน `backend/.github/`, `frontend/.github/`, `bot_discord/.github/` เป็นไฟล์ตาย และถึงถูกอ่านก็มี path/คำสั่ง restart ที่ไม่ตรงกับ checkout จริง. การ merge เข้า `main` **ไม่** ทำให้ production deploy — deploy ยังเป็น `./pull_all.sh` ที่รันมือจาก checkout ของ production. "มีไฟล์" ไม่เท่ากับ "มี CI": ต้องเห็น run จริง. ไฟล์ deploy/infra ที่ไม่ใช้ต้องลบ ไม่ใช่ปล่อยไว้ให้เข้าใจผิด
**Correct pattern:** ย้าย workflow ที่ต้องการไป `.github/workflows/` ที่ราก; ตรวจ `git ls-files | grep -i workflow` แล้วเทียบกับแท็บ Actions หรือ `gh run list`
**Verification:** `gh run list --workflow <name>` มี run จริง; ไม่มี workflow อยู่ใต้โฟลเดอร์ย่อย; ตอบได้ก่อน merge ว่า "merge แล้ว deploy ไหม"

## Probe capabilities only after prerequisites are satisfied
<!-- origin: L3368 sha:7d4a586630de -->
**Trigger:** เขียน probe เลือกเครื่องมือ (เช่น `docker stack config` vs `docker compose config`) ใน CI
**Rule:** probe ต้องรันในสถานะที่ "ทุกอย่างพร้อม" — ถ้าสิ่งที่กำลังทดสอบทำให้ probe ล้มได้เอง (เช่น กับดัก `${IMAGE_TAG:?...}` ยังไม่ถูกปลด) ผลจะเป็น false negative ที่ดูเหมือนข้อจำกัดของ environment. `if cmd >/dev/null 2>&1` ทิ้งสาเหตุทั้งหมด ⇒ ถ้าผลของ probe เปลี่ยนเส้นทางที่เหลือ ต้องเก็บ stderr ไว้โชว์เมื่อล้ม. ข้อความ `echo` ที่อ้างเหตุผล ("ใช้ไม่ได้กับ runner นี้") เป็นคำกล่าวอ้างเกี่ยวกับโลก ต้องมีคนตรวจ
**Correct pattern:**
```bash
export IMAGE_TAG=ci00000          # ตั้งค่าครบก่อน probe
if docker stack config -c docker-compose.app.yml >/tmp/render.log 2>&1; then
  RENDER="docker stack config"
else
  cat /tmp/render.log; RENDER="docker compose config"
fi
unset IMAGE_TAG                   # ใช้ทีหลังสำหรับเทสต์เคส "ไม่มี IMAGE_TAG"
```
**Verification:** log ระบุเลือก `docker stack config` (ตรงกับ production); ทดสอบกับไฟล์ที่จงใจพัง 4 แบบ (ลบกับดัก/ใส่ขีด/เพิ่ม service ที่ยังไม่มีกับดัก/ต้นฉบับ) แล้วผลถูกทุกกรณี
