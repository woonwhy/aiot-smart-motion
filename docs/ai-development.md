# บันทึกการใช้ AI พัฒนา CN466 — AIoT Smart Motion Detection

เอกสารนี้อธิบายกระบวนการสั่งงาน AI การตรวจสอบงาน และการปรับแก้จากการทดลองจริง เพื่อประกอบเว็บไซต์สอน AIoT สำหรับผู้เริ่มต้นและคลิปสาธิตส่งอาจารย์

- เว็บไซต์: https://woonwhy.github.io/aiot-smart-motion/
- Source code: https://github.com/woonwhy/aiot-smart-motion
- เครื่องมือ AI: ChatGPT

## 1. เป้าหมายของงาน

สร้างบทเรียนที่ผู้เริ่มต้นสามารถอ่านคำอธิบาย คัดลอกโค้ด และทดลองใช้งานบอร์ด Cucumber ร่วมกับ AI บนคอมพิวเตอร์ได้ โดยใช้ MPU6050 อ่านข้อมูลความเร่งและการหมุน แล้วจำแนกการเคลื่อนไหวเป็น 3 สถานะ ได้แก่ stationary (อยู่นิ่ง), moving (เคลื่อนไหว) และ shaking (สั่นแรง) พร้อมแสดงผลผ่านเว็บที่เผยแพร่บน GitHub Pages

AI ช่วยเสนอแนวทาง สร้างโค้ด อธิบายคำสั่ง และวิเคราะห์ข้อผิดพลาด ส่วนผู้พัฒนาเป็นผู้เลือกแนวทาง อัปโหลด firmware ทดลองกับบอร์ดจริง เก็บข้อมูล ตรวจผล และเผยแพร่เว็บไซต์

## 2. Flow การสั่งงานและตรวจงานกับ AI

```mermaid
flowchart TD
    A[ส่งโจทย์และตัวอย่างงานให้ AI] --> B[เลือกหัวข้อ Smart Motion Detection]
    B --> C[ให้ AI ออกแบบระบบและสร้างเว็บไซต์กับโค้ด]
    C --> D[ทดลองกับบอร์ดและคอมพิวเตอร์จริง]
    D --> E{ผลตรงตามที่ต้องการหรือไม่}
    E -->|ไม่ตรง| F[ส่ง Error หรือผลทดลองให้ AI วิเคราะห์]
    F --> G[แก้เฉพาะจุดและทดสอบซ้ำ]
    G --> D
    E -->|ตรง| H[ตรวจผลโมเดลและ Live Dashboard]
    H --> I[ปรับบทเรียนและเอกสารให้ตรงกับระบบจริง]
    I --> J[เผยแพร่เว็บไซต์และเตรียมคลิปสาธิต]
```

หลักการคือไม่ถือว่าโค้ดจาก AI ถูกต้องทันที แต่ตรวจจากผลการ Compile, Serial Monitor, Terminal, รายงานผลโมเดล และหน้าเว็บไซต์จริงก่อนนำไปใช้

## 3. ตัวอย่าง Prompt ที่ใช้

### 3.1 ข้อความจริงจากบันทึกเดิมในโปรเจกต์

> งานและตัวอย่างงานที่ต้องทำ ควรเอาป็นแบบไหนดี เสนอมาก่อน

AI เสนอหัวข้อ Smart Motion Detection โดยต่อยอด MPU6050 และ MQTT จากแลบเดิม

> โอเคเอาตามนี้เลย

ผู้พัฒนาเลือกหัวข้อและยืนยันแนวทาง

> เขียนเว็บมาให้เลย เอาตามที่อ.ต้องการให้ส่งเอาตามนั้นเลย

AI ช่วยสร้างเว็บไซต์ บทเรียน firmware และ Python โดยแยก Demo Mode ออกจาก Live Mode

### 3.2 ข้อความจริงจากช่วงตรวจสอบเว็บไซต์และปรับเนื้อหา

> ทำไมพอเป็น page จาก github ถึงเชื่อมไม่ได้ แต่บนlocal กับเชื่อมได้

ตรวจ URL ของ Broker ใน JavaScript ที่เผยแพร่ และตรวจ Browser Console แทนการแก้ทุกส่วนของระบบพร้อมกัน

> แก้หน้า index ใหม่อันไหนที่ต้องใช้ code ให้เอาcode ใส่ไปด้วย

> ปรับใหม่อะไรที่เป็นแบบนี้ไม่ต้องเอาใส่เอาแค่ ส่วนที่มันมีให้เห็นเพื่อทที่จะให้คนที่ไม่รู้เรื่องเข้ามาอ่านแล้วเข้าใจ

ปรับบทเรียนให้เน้นคำอธิบายสำหรับมือใหม่ แสดงเฉพาะโค้ดและคำสั่งที่จำเป็น พร้อมปุ่ม Copy และไม่ใช้กล่องโค้ดที่เป็นเพียงข้อความให้ไปเปิดไฟล์อื่น

### 3.3 สรุปคำขอระหว่างพัฒนา (ถอดความ ไม่ใช่คำพูดตรง)

| งานที่ขอให้ AI ช่วย | สิ่งที่ใช้ตรวจสอบ |
|---|---|
| วิเคราะห์ปัญหา Wi-Fi และ MQTT | สถานะ Wi-Fi และ MQTT connection |
| เปลี่ยนการรับข้อมูลเป็น USB Serial | JSON จาก MPU6050 ใน Serial Monitor |
| สร้าง Docker สำหรับ Python | Container และการนำเข้าไลบรารี |
| เตรียม Dataset จากข้อมูลที่บันทึก | จำนวนข้อมูลและ label ใน motion.csv |
| ฝึก Random Forest | evaluation.txt และ motion.joblib |
| สร้างโปรแกรมทำนายจาก USB และส่ง MQTT | ผล Prediction ใน Terminal และ Live Dashboard |

## 4. ปัญหาที่พบและวิธีแก้

| ปัญหาที่พบระหว่างทดลอง | วิธีแก้ที่ AI ช่วยเสนอและนำไปทดลอง | ผลที่ผู้พัฒนารายงาน |
|---|---|---|
| การเชื่อม Wi-Fi จากบอร์ดไม่เสถียรหรือไม่สำเร็จ | เปลี่ยน firmware ให้อ่าน MPU6050 และส่ง JSON ผ่าน USB Serial | อ่านข้อมูลเซนเซอร์ได้ |
| MQTT กับ Mosquitto เชื่อมต่อไม่สำเร็จ | แยกทดสอบ TCP และ MQTT แล้วทดลอง HiveMQ จาก Docker | เชื่อม HiveMQ ได้ |
| ต้องการหลีกเลี่ยงการติดตั้งชุดไลบรารี AI บน macOS | ใช้ Dockerfile และ docker-compose.yml สำหรับ Python AI; ใช้ Python ของ PlatformIO อ่าน USB บนเครื่อง | รัน Python AI ใน Docker ได้ |
| การบันทึกข้อมูลครั้งแรกได้ 0 บรรทัด | ใช้ PlatformIO Monitor บันทึก log แล้วแยก JSON | เก็บข้อมูลสำหรับฝึกโมเดลได้ |
| ส่งข้อมูลจาก PlatformIO Monitor ผ่าน pipe ไม่สำเร็จ | สร้าง ai/serial_bridge.py อ่าน Serial และส่ง JSON ทาง stdout | ส่งข้อมูลเข้าโปรแกรม AI ได้ |
| ต้องการใช้ข้อมูลจริงฝึกโมเดล | ใช้ ai/prepare_dataset.py และ ai/train_model.py | สร้างโมเดลและรายงานประเมินได้ |
| Local เชื่อม MQTT ได้ แต่ GitHub Pages แสดง DISCONNECTED | ตรวจ script.js ที่เผยแพร่ผ่าน curl และตรวจ Chrome Console | ผู้พัฒนายืนยันว่าเชื่อมต่อได้แล้ว; ไม่ได้ยืนยันสาเหตุที่แท้จริง |
| กล่องโค้ดในบทเรียนแสดงเพียงข้อความแทนโค้ด | ปรับ HTML ให้มีโค้ดจริงเฉพาะที่จำเป็นและคำอธิบายก่อนลงมือทำ | ผู้พัฒนายอมรับหน้า index ฉบับปรับปรุง |

## 5. Architecture ที่ใช้จริง

```text
Cucumber + MPU6050
        |
        | USB Serial (115200 baud)
        v
macOS: ai/serial_bridge.py
        |
        | JSON ผ่าน stdin
        v
Docker: ai/predict_usb.py + Random Forest
        |
        | MQTT (TCP port 1883)
        v
broker.hivemq.com
        |
        | Secure WebSocket (port 8884)
        v
GitHub Pages: Live Dashboard
```

Python เป็นผู้ส่ง MQTT ไม่ใช่บอร์ดโดยตรง ส่วนเว็บไซต์ทำหน้าที่รับข้อมูลและแสดงผล ไม่ได้ฝึกหรือรัน Random Forest ใน Browser

Topic ที่ใช้ในการทดลองคือ `cn466/woonwhy/motion` โดยมี `/sensor` สำหรับข้อมูลเซนเซอร์ และ `/prediction` สำหรับ label กับ confidence

คำสั่งเปิดระบบจริงจากโฟลเดอร์หลักของโปรเจกต์:

```bash
docker compose up -d
~/.platformio/penv/bin/python -u ai/serial_bridge.py \
  | docker compose exec -T ai python -u predict_usb.py
```

ชื่อ USB Port ใน `serial_bridge.py` ต้องตรงกับเครื่องที่ใช้ และต้องปิด Serial Monitor ก่อนเปิดโปรแกรมนี้

## 6. การตรวจสอบ AI Model

ตรวจจาก `ai/train_model.py` และ `models/evaluation.txt` ในโปรเจกต์:

- ใช้ Random Forest จำนวน 100 ต้นไม้ และ `class_weight='balanced'`
- แบ่งข้อมูล Train/Test ตาม session ในสัดส่วน 60:40 โดย stratify ตาม label เพื่อลดการรั่วไหลของข้อมูลจาก session เดียวกัน
- ไม่สร้าง window ข้ามช่วงที่ sequence ขาดหรือเริ่มใหม่
- Accuracy ของชุดทดสอบเท่ากับ 0.9744 หรือ 97.44% (38 จาก 39 windows)

| สถานะ | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| stationary | 1.00 | 1.00 | 1.00 | 13 |
| moving | 0.93 | 1.00 | 0.96 | 13 |
| shaking | 1.00 | 0.92 | 0.96 | 13 |

Confusion matrix (แถวคือค่าจริง คอลัมน์คือค่าที่ทำนาย):

| Actual / Predicted | stationary | moving | shaking |
|---|---:|---:|---:|
| stationary | 13 | 0 | 0 |
| moving | 0 | 13 | 0 |
| shaking | 0 | 1 | 12 |

โมเดลทำนาย shaking เป็น moving ผิด 1 window จึงยังไม่สมบูรณ์แบบ ผลนี้ใช้กับชุดทดสอบที่เก็บในโปรเจกต์ ไม่ได้ยืนยันความแม่นยำสำหรับทุกคนหรือทุกสภาพแวดล้อม และค่า Confidence ในหน้าเว็บไม่ใช่ Accuracy

ตรวจรายงานซ้ำได้ด้วย:

```bash
cat models/evaluation.txt
```

## 7. ผลตรวจงานก่อนส่ง

| รายการ | หลักฐานหรือผลที่มี | สถานะ |
|---|---|---|
| Firmware | Compile/upload และ Serial JSON จากการทดลองที่ผู้พัฒนารายงาน | ผ่านตามผลที่รายงาน |
| USB bridge และ Docker | ผลการอ่านข้อมูลและทำนายใน Terminal | ผ่านตามผลที่รายงาน |
| Dataset และ AI | motion.csv, motion.joblib, evaluation.txt | มีไฟล์ผลการทดลอง |
| MQTT | การเชื่อม HiveMQ และการรับข้อมูลบนเว็บที่ผู้พัฒนารายงาน | ผ่านตามผลที่รายงาน |
| GitHub Pages | URL เว็บไซต์และการตรวจ JavaScript ที่เผยแพร่ | ผู้พัฒนายืนยันเชื่อมต่อได้ |
| Live Dashboard | ผู้พัฒนายืนยันว่าตรวจสอบแล้ว | ตรวจสอบแล้วตามรายงาน |
| บทเรียนฉบับแก้ไข | ปรับเนื้อหาให้ตรงกับ USB, Docker และ HiveMQ | ตรวจซ้ำหลัง Push |
| มือถือและลิงก์เอกสารทั้งหมด | ยังไม่มีผลทดสอบเฉพาะรายการ | ควรตรวจเพิ่มก่อนส่ง |

## 8. แนวทางอัดคลิปประกอบ

1. เปิดโจทย์และประวัติ ChatGPT ช่วงเลือกหัวข้อและสร้างเว็บไซต์
2. แสดงตัวอย่าง Prompt จริง และอธิบายว่าตรวจโค้ดจากผลรันอย่างไร
3. เล่าปัญหา Wi-Fi, MQTT, การเก็บ Dataset และการเปลี่ยนมาใช้ USB กับ Docker
4. เปิด GitHub Pages แนะนำบทเรียนและปุ่ม Copy พร้อมอธิบายว่า Demo Mode เป็นข้อมูลจำลอง
5. แสดงบอร์ดจริง เปิด Docker และรันคำสั่ง Live Prediction จาก Terminal
6. กด Connect live แล้วสาธิตวางนิ่ง ขยับ และเขย่าบอร์ด พร้อมเปรียบเทียบผลบน Terminal กับหน้าเว็บ
7. เปิด evaluation.txt อธิบาย Accuracy และตัวอย่างที่ทำนายผิด จากนั้นสรุปบทบาทของ AI และสิ่งที่ผู้พัฒนาได้ตรวจสอบเอง

หากผลระหว่างอัดคลิปไม่ตรงตามคาด ให้แสดงและอธิบายตามจริง ไม่ใช้ Demo แทน Live โดยไม่บอกผู้ชม

## 9. ข้อจำกัดและความปลอดภัย

- HiveMQ เป็น public broker; ไม่ส่งรหัสผ่านหรือข้อมูลส่วนบุคคล และควรใช้ topic เฉพาะของแต่ละผู้ทดลอง
- MQTT จาก Python ใช้ port 1883 ซึ่งไม่ได้เข้ารหัส ส่วน Browser ใช้ WSS; การใช้ WSS ไม่ได้ทำให้ public topic เป็นส่วนตัว
- Live Mode ต้องมีบอร์ด คอมพิวเตอร์ Docker และอินเทอร์เน็ตทำงานอยู่
- ไม่แสดง Wi-Fi password, secrets.h, token หรือข้อมูลบัญชีในคลิปและ repository
- AI อาจให้โค้ดหรือคำอธิบายผิด จึงต้องตรวจสอบก่อนนำไปใช้เสมอ

## 10. แหล่งอ้างอิงและหลักฐาน

- โจทย์และตัวอย่างจากอาจารย์: https://vsupacha.github.io/aiot-for-beginners/ และ https://www.youtube.com/watch?v=xpljYsIEYEk (ลิงก์จากบันทึกเดิม ไม่ได้ตรวจเนื้อหาใหม่ในรอบนี้)
- [คู่มือโปรเจกต์](../README.md)
- [Firmware](../firmware/src/main.cpp)
- [USB Serial bridge](../ai/serial_bridge.py)
- [โปรแกรมฝึกโมเดล](../ai/train_model.py)
- [โปรแกรม Live Prediction](../ai/predict_usb.py)
- [รายงานประเมินโมเดล](../models/evaluation.txt)
- [รายการตรวจสอบการสาธิต](demo-checklist.md)
- เอกสาร Random Forest: https://scikit-learn.org/stable/modules/ensemble.html#forest
- HiveMQ Public Broker: https://www.hivemq.com/mqtt/public-mqtt-broker/
