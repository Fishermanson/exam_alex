# คู่มือรันระบบสร้างข้อสอบอัตโนมัติ (Automation Runbook — คณิต/วิทย์ 125–150+ ข้อ, 7 วิชา 100 ข้อ)

เอกสารนี้เป็นขั้นตอนปฏิบัติงานมาตรฐาน (SOP) สำหรับ Scheduled Automation **`Alex Gifted Exam Builder`** (`alex-gifted-exam-builder`) เพื่อให้การสร้างข้อสอบอัตโนมัติทุกวันได้ครบตามเป้าหมายใน `exam_queue.json` (54 ชุด = **5,875+ ข้อ** โดย **คณิตศาสตร์และวิทยาศาสตร์ทำเกิน 100 ข้อได้ถึง 125–150+ ข้อ/ชั้น** ตามคลัง `Tiktok_Math` และ `Tiktok_Alex`) พร้อมอัปโหลดขึ้น Google Drive `Exam_html` (`1ozxWRhPY3mZcpSrUUyPHY0xPJEzAuRmH`) และแจ้งเตือนเข้า Telegram

---

## โควต้า 4 ระดับความยากต่อชุด (อ่านจาก `target_questions` และ `tier_targets` ใน `exam_queue.json`)
- **วิชาทั่วไป 7 วิชา (เป้า 100 ข้อ = 4 Batches × 25 ข้อ):** `basic 20` / `medium 30` / `hard 30` / `national 20`
- **คณิตศาสตร์ (เป้า 125–150+ ข้อ = 5–6 Batches × 25 ข้อ, `allow_exceed_target: true`):** อ้างอิง `Tiktok_Math` (ป.1=54, ป.2=60, ป.3=62, ป.4–ป.6=25 หัวข้อเข้มข้น) + `Asmopss_Asmo`
  - ป.1, ป.2, ป.3: เป้า **150 ข้อ** (`basic 30` / `medium 45` / `hard 45` / `national 30`)
  - ป.4, ป.5: เป้า **125 ข้อ** (`basic 25` / `medium 35` / `hard 40` / `national 25`)
  - ป.6 (เตรียม จภ. ม.1): เป้า **150 ข้อ** (`basic 25` / `medium 40` / `hard 45` / `national 40`)
- **วิทยาศาสตร์ (เป้า 125–150+ ข้อ = 5–6 Batches × 25 ข้อ, `allow_exceed_target: true`):** อ้างอิง `Tiktok_Alex` (79 ตอน) + `Sciencebysine` (95 คลิป ป.1–ป.6 + ม.1–ม.3 ต่อยอด) + `Asmopss_Asmo` STEM
  - ป.1, ป.2, ป.4: เป้า **125 ข้อ** (`basic 25` / `medium 35` / `hard 40` / `national 25`)
  - ป.3, ป.5: เป้า **150 ข้อ** (`basic 30` / `medium 45` / `hard 45` / `national 30`)
  - ป.6 (เตรียม จภ. ม.1): เป้า **150 ข้อ** (`basic 25` / `medium 40` / `hard 45` / `national 40`)

---

## ขั้นตอนการทำงานในแต่ละรอบ (1 รอบ = 1 Batch จำนวน 25 ข้อ)

### ขั้นที่ 1: เลือกคิวถัดไปจาก `exam_queue.json`
1. อ่านไฟล์ `d:\Antigravity_project\alex-gifted-tutor\exam_queue.json`
2. เลือกรายการแรกที่ `"status"` เป็น `"in_progress"` หรือ `"pending"` (เรียงจาก ป.1 ครบ 9 วิชา → ป.2 → ป.3 → ป.4 → ป.5 → ป.6)
   - หากทุกรายการเป็น `"done"` ครบ 54 ชุด (5,400 ข้อ) แล้ว ให้แจ้งสรุปทาง Telegram และจบการทำงาน

### ขั้นที่ 2: กำหนดเป้าหมาย Batch ตาม `target_questions` และ `tier_targets` ของชุดนั้น
เปิดไฟล์เป้าหมาย `data/p{grade}/{subject}.json` (หากยังไม่มีให้สร้าง `{"grade": G, "subject": S, "version": 1, "lessons": [], "questions": []}`) แล้วคำนวณส่วนต่างของแต่ละระดับ (`tier_targets[t] - current_tier_count[t]`) เพื่อเติมครั้งละ **+25 ข้อ** เรียงจาก `basic` → `medium` → `hard` → `national` จนครบ `target_questions` (100 ข้อสำหรับ 7 วิชาทั่วไป, 125–150+ ข้อสำหรับคณิตศาสตร์และวิทยาศาสตร์):
- **รอบแรก (`current_questions < 25`):** ต้องสร้าง **Visual Summary Lessons** (4–6 บท พร้อม Inline SVG ครบทุกบท) ควบคู่กับข้อสอบ Batch แรกด้วยเสมอ
- **สำหรับคณิตศาสตร์ (`math`) และวิทยาศาสตร์ (`sci`):** ต้องเปิดอ่านหัวข้อและโจทย์ตั้งต้นจาก `d:\Antigravity_project\Tiktok_Math\curriculum_queue.json` (คณิต) และ `d:\Antigravity_project\Tiktok_Alex\curriculum_queue.json` (วิทย์) เพื่อให้ครอบคลุมทุกหัวข้อจริงในแต่ละระดับชั้น โดยสามารถต่อยอดโจทย์เกิน 100 ข้อได้ตาม `target_questions` (และเพิ่มต่อได้เมื่อต้องการเพราะ `allow_exceed_target: true`)

### ขั้นที่ 3: กฎคุณภาพบังคับทุกข้อ (Strict Quality Checklist)
- อ้างอิงเนื้อหาจาก `references/curriculum_p1_p3.md` (หรือ `p4_p6.md`), `references/source_bank_catalog.md`, และ `references/exam_difficulty_blueprint.md`
- **No Pure Recall:** ทุกข้อต้องคิดวิเคราะห์ สถานการณ์จำลอง หรือเชื่อมโยง 2–3 ขั้น
- **Inline SVG:** ทุกข้อที่ต้องใช้ภาพ/แผนภาพ/ตาราง/กราฟ/เรขาคณิต/การทดลอง ต้องมี valid-XML Inline `<svg viewBox="..." xmlns="http://www.w3.org/2000/svg">`
- **4 ตัวเลือกไม่ซ้ำ (`options.length === 4`)**, เฉลย `steps` + `trap` ครบ, ห้ามใช้ `<img src="http...">` ภายนอก

### ขั้นที่ 4: รัน Validate → Build → Publish GitHub Web App → Sync Google Drive → Notify Telegram
รันคำสั่ง 5 ขั้นตอนต่อไปนี้ตามลำดับ:
```powershell
python d:\Antigravity_project\alex-gifted-tutor\scripts\validate_bank.py --all --rebalance --sync-queue
python d:\Antigravity_project\alex-gifted-tutor\scripts\build_site.py --mode split
python d:\Antigravity_project\alex-gifted-tutor\scripts\publish_github.py --message "feat(exam): update <ITEM_ID> (<BEFORE> -> <AFTER> questions)"
python d:\Antigravity_project\alex-gifted-tutor\scripts\sync_drive.py --folder-id 1ozxWRhPY3mZcpSrUUyPHY0xPJEzAuRmH
python d:\Antigravity_project\alex-gifted-tutor\scripts\notify_telegram.py --id "<ITEM_ID>" --subject "<ชื่อวิชา ป.X>" --before <BEFORE> --after <AFTER>
```
- หาก `validate_bank.py` แจ้ง Error ใด ๆ ต้องแก้ไขให้ผ่าน 100% ก่อนรัน `build_site.py`
- `publish_github.py` จะ commit และ push ขึ้น `origin main` เพื่อให้ GitHub Actions อัปเดต Web App ที่ `https://fishermanson.github.io/exam_alex/` ให้อัตโนมัติ (iPad จะเห็นข้อสอบใหม่ทันทีที่เปิดแอป!)
- **หมายเหตุสำหรับ Scheduled Run (Sandbox):** หาก `publish_github.py` หรือ `notify_telegram.py` ถูกรันในโหมด Sandbox แล้วติดสิทธิ์ `.git/index.lock` หรือ `HTTP 403` ให้บันทึกและจบขั้นตอน Build + Google Drive Sync ตามปกติ — ระบบ **Windows Task Scheduler (`AlexGiftedAutoPublish`)** จะตรวจจับไฟล์ใหม่และรัน `publish_github.py` + `notify_telegram.py` ให้อัตโนมัติทุกวันเวลา `07:15` และ `19:15` (15 นาทีหลังจบรอบ) โดยที่คุณพ่อไม่ต้องกดรันเองครับ!
