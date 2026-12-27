# Alex Gifted Tutor — Web App ติวสอบ ป.1–ป.6 (9 วิชา)

เว็บแอปติวสอบแบบ Interactive PWA สำหรับ **ด.ช. ศุภโมก งามยิ่ง (น้อง Alex)** ห้องเรียนพิเศษวิทย์-คณิต โรงเรียนอนุบาลระยอง รองรับ **iPad Safari (Add to Home Screen)** และทำงานแบบ **Offline-First** พร้อมภาพ **Inline SVG** ครบทุกข้อที่ต้องใช้รูป

- 🌐 **Web App (GitHub Pages):** https://fishermanson.github.io/exam_alex/
- 📂 **ไฟล์สำรอง (Google Drive):** [Exam_html](https://drive.google.com/drive/folders/1ozxWRhPY3mZcpSrUUyPHY0xPJEzAuRmH)
- 🔐 **ระบบความปลอดภัย:** ล็อกหน้าจอด้วยรหัส **PIN 4 หลัก** (เก็บเป็น Salted Hash เท่านั้น ไม่บันทึกรหัสจริงในโค้ด)

---

## วิธีติดตั้งเป็นแอปบนหน้าจอ iPad (แนะนำ)
1. เปิดลิงก์ **https://fishermanson.github.io/exam_alex/** ด้วย **Safari** บน iPad
2. กรอกรหัส **PIN 4 หลัก** เพื่อปลดล็อก (ระบบจำสิทธิ์ไว้บนเครื่องนั้น ไม่ต้องกรอกซ้ำ)
3. กดปุ่ม **Share (ไอคอนสี่เหลี่ยมมีลูกศรชี้ขึ้น)** ด้านบนขวา → เลือก **"Add to Home Screen" (เพิ่มไปยังหน้าจอโฮม)** → กด **Add**
4. จะได้ไอคอน **"Alex Tutor"** รูปน้อง Alex บนหน้าจอ iPad กดเข้าเล่นเต็มจอ สลับระดับชั้น **ป.1–ป.6** ได้ครบ และมี **Service Worker (`sw.js`)** ช่วยแคชให้เล่นแบบออฟไลน์ได้

---

## ฟีเจอร์หลัก
- **ดีไซน์ธีมสีฟ้าสดใสสำหรับเด็กประถม (Sky & Ocean Blue Tactile UI):**
  - พาเลตต์สีฟ้าสดใสตัดเหลืองตะวัน (`#EAF6FF`, `#0EA5E9`, `#0284C7`, `#FACC15`) พร้อมก้อนเมฆ Inline SVG สบายตาและเหมาะกับวัยประถม
  - ปุ่มและการ์ดแบบ 3D Tactile กดยุบได้จริง (ปุ่มตัวเลือก ก–ง, การ์ด 9 วิชา, แป้น PIN และแถบเลือกระดับชั้น) สัมผัสง่ายบน iPad/Tablet
  - จับคู่ฟอนต์ `Mali` (หัวข้อเป็นกันเอง) กับ `Prompt` (โจทย์และตัวเลือกอ่านง่ายชัดเจน) พร้อมรองรับ `prefers-reduced-motion` และ `:focus-visible`
- **ระบบล็อกรหัส PIN 4 หลัก:** แป้นพิมพ์ตัวเลขขนาดใหญ่เหมาะกับ iPad + รองรับคีย์บอร์ดตัวเลขบน PC และมีปุ่ม `🔒` บนแถบเมนูสำหรับล็อกแอปใหม่ได้ทุกเมื่อ
- **ข้อสอบ 4 ระดับความยาก:**
  1. `basic` — **พื้นฐาน** (~20%)
  2. `medium` — **ปานกลาง** (~30%)
  3. `hard` — **ยากมาก / Gifted & วิทย์พลังสิบ** (~30%)
  4. `national` — **แข่งขันระดับประเทศ/นานาชาติ** (~20% — ASMO, ASMOPSS, TEDET, สสวท., สพฐ., Kangaroo Math, TMC, ICAS, Bebras, PMWC/IMSO)
- **ระบบหยุดพักและกลับมาทำต่อ (Pause & Resume):** กด `⏸️ หยุดพักไว้ทำต่อ` บันทึกสถานะอัตโนมัติใน `localStorage` เมื่อกลับมาจะถามยืนยันชัดเจน (`ใช่ ทำต่อจากข้อที่หยุดไว้` / `ไม่ใช่ เริ่มทำใหม่ตั้งแต่ข้อ 1`)
- **ทบทวนเฉพาะข้อที่ตอบผิด & สรุปจุดอ่อน:** แสดงคะแนนแยก 4 ระดับ, คำอธิบายทีละขั้น (Step-by-Step) และจุดหลอกโดยลุง Mater
- **ระบบ Log การเข้าใช้งาน + จับเวลาทำข้อสอบ + กราฟสถิติ & วิเคราะห์จุดอ่อน (`📊 สถิติ & Log`):**
  - บันทึกวัน-เวลาเริ่ม/จบ, ระดับชั้น, วิชา, ผลถูก/ผิด, เวลาที่ใช้ทำข้อสอบ (และเฉลี่ยวินาที/ข้อ) พร้อมตรวจจับอุปกรณ์อัตโนมัติ (**iPad / Tablet / Notebook / PC / Mobile**) และเลือกตั้งชื่ออุปกรณ์เองได้
  - แสดงกราฟ **Inline SVG 100% Offline**: กราฟสถิติถูก/ผิดครบ 9 วิชา, กราฟความแม่นยำ & สปีดแยก 4 ระดับความยาก และกราฟเวลาฝึกฝนรายวัน 7 วันล่าสุด
  - ระบบวิเคราะห์ปัญหาอัตโนมัติแยก 3 กลุ่ม: **🔴 ต้องรีบแก้ไข (Fix Now)**, **🟡 ควรเสริมความแม่น/สปีด (Reinforce)**, **🟢 จุดแข็ง & ต่อยอดเพิ่มเติม (Extend)** พร้อมปุ่มส่งออกรายงาน **CSV**
- **Offline-First 100%:** ใช้ Inline SVG, Web Audio API และ Pure-JS Canvas Confetti ไม่พึ่งพารูปภาพหรือไลบรารีกราฟภายนอก

---

## ภาพรวมเป้าหมายคลังข้อสอบ (ป.1–ป.6 × 9 วิชา = **5,875+ ข้อ**)

| วิชา | ป.1 | ป.2 | ป.3 | ป.4 | ป.5 | ป.6 | รวมเป้าหมาย |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **คณิตศาสตร์ (`math`)** *(เกิน 100 ได้)* | **75 / 150+** | 0 / 150+ | 0 / 150+ | 0 / 125+ | 0 / 125+ | 0 / 150+ | **850+ ข้อ** |
| **วิทยาศาสตร์ (`sci`)** *(เกิน 100 ได้)* | **25 / 125+** | 0 / 125+ | 0 / 150+ | 0 / 125+ | 0 / 150+ | 0 / 150+ | **825+ ข้อ** |
| **อีก 7 วิชา** *(อังกฤษ, ไทย, สังคม, ประวัติ, การงาน, สุขศึกษา, จีน)* | **5 / 700** | 0 / 700 | 0 / 700 | 0 / 700 | 0 / 700 | 0 / 700 | **4,200 ข้อ** |
| **รวมรายชั้น** | **105 / 975+** | **0 / 975+** | **0 / 1,000+** | **0 / 950+** | **0 / 975+** | **0 / 1,000+** | **5,875+ ข้อ** |

> อ้างอิงคลังเนื้อหาจาก `Asmopss_Asmo`, `Tiktok_Math` (251 หัวข้อ), `Tiktok_Alex` (79 หัวข้อ) และ Google Drive `Sciencebysine` (ป.1–ป.6 + ต่อยอด ม.1–ม.3 จภ.)

---

## โครงสร้างโปรเจกต์
```text
alex-gifted-tutor/
├── SKILL.md                  # ข้อกำหนดหลัก Persona, 4-Tier & Pipeline
├── exam_queue.json           # คิวควบคุมการผลิต 54 ชุด (ป.1–ป.6 × 9 วิชา)
├── assets/
│   └── alex_avatar.b64       # Avatar น้อง Alex แบบ Offline Base64
├── data/
│   └── p{1..6}/{subject}.json # คลังบทเรียนและข้อสอบแยกไฟล์ตามชั้น-วิชา
├── templates/
│   └── app_shell.html        # เทมเพลตกลาง (UI, PIN Lock, Pause/Resume, PWA)
├── references/               # หลักสูตร ป.1–ป.6, Source Catalog, Blueprint, Runbook
├── scripts/
│   ├── validate_bank.py      # ตรวจ Schema, SVG XML, สมดุล ก–ง, ซิงก์คิว
│   ├── build_site.py         # คอมไพล์ dist/ + PWA icons/manifest/sw.js + QA
│   ├── publish_github.py     # Push main และ Deploy dist/ ขึ้น gh-pages
│   ├── sync_drive.py         # อัปเดตไฟล์ขึ้น Google Drive (Exam_html)
│   ├── notify_telegram.py    # ส่งสรุปความคืบหน้าเข้า Telegram
│   └── auto_publish_and_notify.ps1 # รันอัตโนมัติผ่าน Windows Task Scheduler (นอก Sandbox)
└── dist/                     # ไฟล์เว็บพร้อมใช้งาน (index.html, grade1..6.html, PWA)
```

---

## ระบบอัตโนมัติแบบ 100% Unattended (ไม่ต้องกดรันเอง)
ทำงานร่วมกัน 2 ส่วนทุกวัน (`Asia/Bangkok`):
1. **`07:00` / `19:00` — Antigravity Scheduled Automation (`Alex Gifted Exam Builder`):**
   เลือกคิวจาก `exam_queue.json` → สร้างข้อสอบเพิ่ม 25 ข้อ + บทเรียน Visual Summary + Inline SVG → รัน `validate_bank.py` → `build_site.py` → `sync_drive.py` (อัปเดต Google Drive `Exam_html`)
2. **`07:15` / `19:15` — Windows Task Scheduler (`AlexGiftedAutoPublish`):**
   รัน `scripts/auto_publish_and_notify.ps1` นอก Sandbox เพื่อตรวจจับไฟล์ใหม่ใน `data/`, `dist/`, `exam_queue.json` → รัน `publish_github.py` (Push `main` + Deploy `gh-pages` อัปเดต Web App บน iPad) → รัน `notify_telegram.py` (ส่งแจ้งเตือนเข้า Telegram) พร้อมบันทึก Log ที่ `auto_publish.log`

### คำสั่งรันด้วยตนเอง (Manual Commands)
```powershell
# 1. ตรวจสอบ Schema, SVG XML, สมดุลคำตอบ ก–ง และซิงก์คิว
python scripts/validate_bank.py --all --rebalance --sync-queue

# 2. สร้างไฟล์เว็บแอป (dist/index.html, grade1..6.html + PWA assets)
python scripts/build_site.py --mode split

# 3. Push ขึ้น GitHub (main + gh-pages) เพื่ออัปเดต Web App
python scripts/publish_github.py --message "feat(exam): update exam bank"

# 4. อัปเดตไฟล์สำรองขึ้น Google Drive (Exam_html)
python scripts/sync_drive.py --folder-id 1ozxWRhPY3mZcpSrUUyPHY0xPJEzAuRmH

# 5. ส่งแจ้งเตือนสรุปความคืบหน้าเข้า Telegram
python scripts/notify_telegram.py --id P1-SCI --subject "วิทยาศาสตร์ ป.1" --before 25 --after 50
```

---

## อัปเดตล่าสุด (Recent Updates)
- **ปรับโฉม UI ธีมสีฟ้าสดใสสำหรับเด็กประถม:** ออกแบบ [templates/app_shell.html](templates/app_shell.html) ใหม่ทั้งระบบ (หน้าล็อก PIN, หน้าหลัก 9 วิชา, หน้ารายวิชา, บทเรียน, หน้าทำข้อสอบ และหน้าสถิติ Analytics) เป็นโทนสีฟ้า-เหลืองสดใส พร้อมการ์ด/ปุ่ม 3D Tactile เหมาะกับ iPad และมือถือ
- **แก้ไขบั๊กหน้า Analytics (`extendEl` → `extEl`):** แก้ไขข้อผิดพลาด `ReferenceError` ในส่วนวิเคราะห์จุดแข็ง (Extend) เพื่อให้เปิดหน้าสถิติและ Log ได้สมบูรณ์หลังทำข้อสอบ
- **ทดสอบ E2E ด้วย Playwright:** ตรวจสอบครบทุก Flow (ล็อก/ปลดล็อก PIN, หน้าหลัก, ตัวกรอง 4 ระดับ, บทเรียน, ทำข้อสอบ + เฉลยลุง Mater + หยุดพักทำต่อ, หน้าสถิติ/Log และ Responsive มือถือ 390px) ผ่านทั้งหมดโดยไม่พบ Error และ Deploy ขึ้น GitHub Pages เรียบร้อยแล้ว
