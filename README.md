# AIoT Smart Motion Detection — CN466
เว็บไซต์สอน AIoT ภาษาไทยสำหรับนักศึกษาและผู้เริ่มต้น ใช้ Cucumber RS/RIS + MPU6050 → MQTT → Random Forest บน PC → GitHub Pages Dashboard

## 1. เผยแพร่เว็บไซต์
แตก ZIP แล้วนำไฟล์และโฟลเดอร์ภายในขึ้น repository (index.html ต้องอยู่ระดับเดียวกับ README.md) ผ่าน Add file → Upload files หรือ Git จากนั้น Settings → Pages → Deploy from a branch → main / (root) → Save เปิด URL ที่ GitHub แสดงเมื่อ deploy สำเร็จ ทดสอบ Demo mode ก่อน

## 2. บอร์ดจริง
เปิด firmware ด้วย PlatformIO ใน VS Code ใช้บอร์ด ESP32-S2 แบบ Cucumber RS/RIS (กำหนด board profile esp32-s2-saola-1; หาก flash/upload ไม่ตรงให้ใช้ config จากแลบเดิม) คัดลอก firmware/include/secrets.example.h เป็น secrets.h กรอก Wi-Fi 2.4 GHz และ TOPIC_BASE ที่ไม่ซ้ำ เช่น cn466/abc-random-123/motion (เปลี่ยนเป็นของตนเอง) อย่าอัปโหลด secrets.h ขึ้น GitHub แม้ใช้ upload ผ่านเว็บ เพราะ .gitignore ไม่ช่วยกรณีนี้ เสียบ USB Debug แล้ว Upload เปิด Serial Monitor 115200 ตรวจ JSON และ MQTT connected

## 3. AI บน PC
เปิด terminal ในโฟลเดอร์ ai ใช้ Python 3.10–3.12 และติดตั้งด้วย `python -m pip install -r requirements.txt` ตั้ง topic เดียวกับบอร์ด แทน YOUR_TOPIC ทุกคำสั่ง

```sh
python collect_data.py --topic YOUR_TOPIC --label stationary --seconds 30
python collect_data.py --topic YOUR_TOPIC --label moving --seconds 30
python collect_data.py --topic YOUR_TOPIC --label shaking --seconds 30
```
ทำอย่างน้อย 5 รอบต่อสถานะ (แนะนำ 10) วางนิ่ง / ขยับปกติ / เขย่าเบาๆ อย่างปลอดภัย สลับทิศทางและความเร็ว ไม่กระแทกอุปกรณ์ ข้อมูลถูกบันทึกใน dataset/motion.csv

```sh
python train_model.py
python predict.py --topic YOUR_TOPIC
```
ผลประเมินอยู่ models/evaluation.txt และโมเดล models/motion.joblib (สร้างบน PC ไม่ต้องอัปโหลดไฟล์โมเดล) โหลดเฉพาะโมเดลที่สร้างเอง เนื่องจาก joblib อาจรันโค้ดเมื่อโหลดไฟล์จากบุคคลอื่น

## 4. Live Dashboard
กรอก topic base เดียวกันบนเว็บ กด Connect live เปิดบอร์ดและโปรแกรม predict.py ไว้ ตรวจว่าค่า XYZ และผล AI เปลี่ยนตามการเคลื่อนไหว Demo mode ไม่ใช่ผล AI จริง

## 5. ข้อจำกัด
Broker สาธารณะไม่มีการยืนยันตัวผู้ส่ง ใช้เฉพาะข้อมูลทดลองที่ไม่เป็นความลับ TCP 1883 ไม่เข้ารหัส หากใช้งานจริงควรใช้ broker ส่วนตัวพร้อม TLS/authentication ระบบนี้ไม่ใช่อุปกรณ์ตรวจความปลอดภัยทางอุตสาหกรรม ค่า accuracy ต้องมาจากการทดลองจริง ยังไม่มี dataset จริงหรือผลทดสอบฮาร์ดแวร์ในชุดไฟล์นี้

## เอกสารส่งงาน
- เว็บไซต์ GitHub Pages และ source code repository
- คลิปอธิบายการสั่ง AI และตรวจงานจริง (ดู docs/demo-checklist.md)
- บันทึกการพัฒนา docs/ai-development.md
