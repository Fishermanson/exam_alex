# Alex Gifted Tutor — Web App ติวสอบ ป.1–ป.6 (9 วิชา)

เว็บแอปติวสอบแบบ Interactive PWA สำหรับ **ด.ช. ศุภโมก งามยิ่ง (น้อง Alex)** ห้องเรียนพิเศษวิทย์-คณิต โรงเรียนอนุบาลระยอง รองรับ **iPad Safari (Add to Home Screen)** และทำงานแบบ **Offline-First** พร้อมภาพ Inline SVG ครบทุกข้อที่ต้องใช้รูป

🌐 **เข้าใช้งาน Web App:** https://fishermanson.github.io/exam_alex/

---

## วิธีติดตั้งเป็นแอปบนหน้าจอ iPad (แนะนำ)
1. เปิดลิงก์ **https://fishermanson.github.io/exam_alex/** ด้วย **Safari** บน iPad
2. กดปุ่ม **Share (ไอคอนสี่เหลี่ยมมีลูกศรชี้ขึ้น)** ด้านบนขวา
3. เลือก **"Add to Home Screen" (เพิ่มไปยังหน้าจอโฮม)** → กด **Add**
4. จะได้ไอคอนรูปน้อง Alex อยู่บนหน้าจอ iPad กดเข้าเล่นได้เหมือนแอปจริง สลับระดับชั้น ป.1–ป.6 ได้ครบ และเมื่อระบบอัตโนมัติอัปเดตข้อสอบใหม่ แอปจะดึงข้อสอบล่าสุดมาให้อัตโนมัติ!

---

## ฟีเจอร์หลัก
- **ครบ 9 วิชา × ป.1–ป.6** (คณิตศาสตร์ & วิทยาศาสตร์ เป้า 125–150+ ข้อ/ชั้น, อีก 7 วิชา เป้า 100 ข้อ/ชั้น — รวม 5,875+ ข้อ)
- **ข้อสอบ 4 ระดับความยาก:** พื้นฐาน • ปานกลาง • ยากมาก (Gifted/วิทย์พลังสิบ) • แข่งขันระดับประเทศ (ASMO, ASMOPSS, TEDET, สสวท., สพฐ., Kangaroo Math, TMC, ICAS, Bebras)
- **ระบบหยุดพักและกลับมาทำต่อ (Pause & Resume):** กด `⏸️ หยุดพักไว้ทำต่อ` แล้วกลับมาเลือกได้ว่าจะทำต่อจากข้อที่หยุดไว้หรือเริ่มใหม่ตั้งแต่ข้อ 1
- **ทบทวนเฉพาะข้อที่ตอบผิด & สรุปจุดอ่อน:** วิเคราะห์คะแนนแยก 4 ระดับ พร้อมคำอธิบายทีละขั้นและจุดหลอกโดยลุง Mater

---

## คำสั่ง Pipeline สำหรับผู้ดูแลระบบ
```powershell
# 1. ตรวจสอบ Schema, SVG XML, สมดุลคำตอบ ก-ง และซิงก์คิว
python scripts/validate_bank.py --all --rebalance --sync-queue

# 2. สร้างไฟล์เว็บแอป (dist/index.html, grade1..6.html + PWA icons/manifest/sw.js)
python scripts/build_site.py --mode split

# 3. อัปเดตขึ้น Google Drive (Exam_html)
python scripts/sync_drive.py --folder-id 1ozxWRhPY3mZcpSrUUyPHY0xPJEzAuRmH

# 4. Push ขึ้น GitHub เพื่ออัปเดต Web App บน GitHub Pages อัตโนมัติ
python scripts/publish_github.py --message "Update exam bank"
```
