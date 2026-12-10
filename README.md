# AIoT Smart Motion Detection — CN466

เว็บไซต์บทเรียนภาษาไทยสำหรับนักศึกษาและผู้เริ่มต้นเรียนรู้ AIoT ผ่านการจำแนกการเคลื่อนไหวของบอร์ด Cucumber ด้วย Machine Learning บน PC และแสดงผลผ่านเว็บไซต์แบบ Real-time

- เว็บไซต์: https://woonwhy.github.io/aiot-smart-motion/
- Source code: https://github.com/woonwhy/aiot-smart-motion

## 1. ระบบทำงานอย่างไร

```text
Cucumber (ESP32-S2 + MPU6050)
          | USB Serial (JSON, 115200 baud)
          v
serial_bridge.py (Python บน PC)
          | Standard input ผ่าน pipe
          v
predict_usb.py (Python ใน Docker + Random Forest)
          | MQTT TCP :1883
          v
HiveMQ Public Broker
          | Secure WebSocket :8884
          v
GitHub Pages — Live Dashboard
```

บอร์ดอ่านค่าความเร่งและการหมุน 6 แกนทุกประมาณ 100 ms แล้วส่ง JSON ผ่าน USB ไปยัง PC โปรแกรม Python รับข้อมูล แบ่งเป็นหน้าต่างละ 20 ตัวอย่าง (ประมาณ 2 วินาที) และจำแนก 3 สถานะ:

| Label | ความหมาย |
|---|---|
| `stationary` | วางบอร์ดอยู่นิ่ง |
| `moving` | ขยับบอร์ดตามปกติ |
| `shaking` | เขย่าบอร์ดอย่างปลอดภัย |

PC ส่งทั้งข้อมูลเซนเซอร์และผล AI ผ่าน MQTT ไปยังเว็บไซต์ บอร์ดไม่ต้องเชื่อม Wi-Fi โดยตรง แต่ PC และเบราว์เซอร์ต้องมีอินเทอร์เน็ตสำหรับ Live Mode

## 2. สิ่งที่ต้องเตรียม

- บอร์ด Cucumber RS/RIS ที่ใช้ ESP32-S2 และ MPU6050 พร้อมสาย USB ที่รับส่งข้อมูลได้
- VS Code พร้อม PlatformIO IDE
- Docker Desktop (หรือ Docker Engine พร้อม Docker Compose)
- Python ที่มี `pyserial` บนเครื่องสำหรับอ่าน USB (โปรเจกต์นี้ใช้ Python ของ PlatformIO บน macOS)
- เว็บเบราว์เซอร์และอินเทอร์เน็ต

โปรเจกต์ใช้ Python 3.11 ภายใน Docker สำหรับ NumPy, pandas, scikit-learn, joblib และ paho-mqtt จึงไม่ต้องติดตั้งชุดไลบรารี AI บน macOS โดยตรง

## 3. ดาวน์โหลดโปรเจกต์และทดลองเว็บไซต์

```bash
git clone https://github.com/woonwhy/aiot-smart-motion.git
cd aiot-smart-motion
```

หากดาวน์โหลด ZIP ให้แตกไฟล์แล้วเปิด Terminal ที่โฟลเดอร์ซึ่งมี `README.md`, `index.html` และ `docker-compose.yml` อยู่ด้วยกัน

เปิด [เว็บไซต์บทเรียน](https://woonwhy.github.io/aiot-smart-motion/) เลือก **05 · Live Dashboard** แล้วกด **Demo mode** เพื่อทดลองดูกราฟและสถานะทั้งสามโดยไม่ต้องต่อบอร์ด

> Demo Mode เป็นข้อมูลและผลทำนายจำลอง ไม่ได้ใช้โมเดล AI จริง

## 4. อัปโหลด Firmware และตรวจสอบบอร์ด

เปิดโฟลเดอร์ `firmware/` ใน VS Code พร้อม PlatformIO แล้วเสียบบอร์ดผ่าน USB เลือก Upload จาก PlatformIO หรือรันคำสั่งต่อไปนี้จากโฟลเดอร์หลักของโปรเจกต์ (macOS):

```bash
~/.platformio/penv/bin/pio run -d firmware -t upload
~/.platformio/penv/bin/pio device list
```

ค่าที่กำหนดใน `firmware/platformio.ini` และ `firmware/src/main.cpp`:

| รายการ | ค่า |
|---|---|
| Board profile | `esp32-s2-saola-1` |
| Framework | Arduino |
| Serial baud rate | 115200 |
| I2C SDA / SCL | GPIO 41 / 40 |
| MPU6050 address | `0x68` |
| Sampling interval | 100 ms โดยประมาณ |

หากใช้บอร์ดรุ่นอื่นให้ตรวจสอบ pin และ board profile ก่อนอัปโหลด ไม่ต้องสร้าง `secrets.h` สำหรับ Firmware แบบ USB นี้

เปิด Serial Monitor ของ PlatformIO ที่ 115200 baud จะเห็นข้อความ `MPU6050 connected`, `USB Serial mode ready` เมื่อเริ่มระบบ และข้อมูลลักษณะนี้ต่อเนื่อง (ตัวเลขด้านล่างเป็นเพียงตัวอย่าง):

```json
{"ax":0.1,"ay":0.2,"az":9.8,"gx":0.01,"gy":0.02,"gz":0.03,"seq":1}
```

`ax`, `ay`, `az` คือความเร่ง (m/s²), `gx`, `gy`, `gz` คืออัตราการหมุน (rad/s) และ `seq` คือเลขลำดับข้อมูลสำหรับตรวจสอบความต่อเนื่อง

ปิด Serial Monitor ก่อนใช้โปรแกรมอื่นอ่านพอร์ตเดียวกัน

### ตั้งค่า USB Serial สำหรับเครื่องของผู้เรียน

ตรวจสอบพอร์ตจริงด้วย `pio device list` แล้วแก้ `PORT` ใน `ai/serial_bridge.py` ตัวอย่างพอร์ตของเครื่องที่ใช้พัฒนา:

```python
PORT = "/dev/cu.usbserial-GT4I3RM4"
BAUD = 115200
```

ชื่อพอร์ตนี้ไม่ใช่ค่าที่ใช้ได้กับทุกเครื่อง ให้เปลี่ยนตามเครื่องของตนเอง ตรวจสอบว่า Python ของ PlatformIO มี pyserial:

```bash
~/.platformio/penv/bin/python -c "import serial; print(serial.__version__)"
```

หากใช้ Windows/Linux หรือ Python คนละตัว ให้ปรับพาธ Python และชื่อพอร์ตตามระบบ และเตรียม `pyserial` ใน Python ที่ใช้เป็น USB bridge

## 5. เตรียม Docker สำหรับ AI

เปิด Docker แล้วรันจากโฟลเดอร์หลัก:

```bash
docker compose up -d --build
docker compose ps
```

Service ชื่อ `ai` ใช้ container `aiot-motion-ai` โดยเชื่อมโฟลเดอร์ `ai/`, `dataset/` และ `models/` จากเครื่องเข้าสู่ container โปรแกรม AI ทำงานใน container ส่วน USB bridge ทำงานบนเครื่องจริง จึงไม่ต้องส่ง USB device เข้า Docker

## 6. เก็บข้อมูลและฝึก Random Forest

โปรเจกต์มีข้อมูลตัวอย่างที่เก็บจากบอร์ดจริงใน `dataset/raw/` จำนวน 15 sessions (5 sessions ต่อสถานะ) และ `dataset/motion.csv` จำนวน 2,394 แถวข้อมูล ไม่รวมหัวตาราง จาก ZIP ที่ใช้จัดทำคู่มือนี้

หากต้องการใช้โมเดลที่ฝึกไว้แล้ว สามารถข้ามไปข้อ 7 ได้เมื่อมี `models/motion.joblib` ที่เชื่อถือได้ หากไม่มีไฟล์โมเดล ให้ฝึกจาก dataset ตามขั้นตอนด้านล่าง

### 6.1 เก็บข้อมูลใหม่ (ทางเลือก)

ใช้ PlatformIO Serial Monitor พร้อมบันทึก log โดยตัวอย่างคำสั่งสำหรับ macOS ให้แทนค่าพอร์ตด้วยพอร์ตของเครื่อง:

```bash
~/.platformio/penv/bin/pio device monitor -d firmware \
  --port /dev/cu.usbserial-GT4I3RM4 --baud 115200 --filter log2file
```

วางนิ่ง ขยับตามปกติ หรือเขย่าเบา ๆ ทีละสถานะ บันทึกประมาณ 15–30 วินาทีต่อรอบ แล้วกด Ctrl+C เพื่อหยุด monitor ตรวจตำแหน่งไฟล์ log ที่ PlatformIO แจ้ง (อาจอยู่ใน `logs/` หรือ `firmware/logs/` ตาม working directory) และแยกเฉพาะบรรทัด JSON เช่น:

```bash
mkdir -p dataset/raw
grep '^{' path/to/device-monitor.log > dataset/raw/stationary_1.jsonl
```

แทน `path/to/device-monitor.log` ด้วยไฟล์ log จริง คำสั่งนี้จะเขียนทับไฟล์ปลายทางหากมีอยู่แล้ว ควรสำรองข้อมูลเดิมก่อนเก็บชุดใหม่

ทำซ้ำให้ครบชื่อ `stationary_1.jsonl` ถึง `stationary_5.jsonl`, `moving_1.jsonl` ถึง `moving_5.jsonl` และ `shaking_1.jsonl` ถึง `shaking_5.jsonl` โดยแต่ละไฟล์ต้องมีข้อมูลจากสถานะเดียวและมีอย่างน้อย 20 ตัวอย่างที่มี seq ต่อเนื่อง แนะนำเก็บมากกว่าขั้นต่ำเพื่อให้มีหลายหน้าต่างข้อมูลต่อรอบ

### 6.2 แปลงข้อมูลและฝึกโมเดล

```bash
docker compose exec ai python prepare_dataset.py
docker compose exec ai python train_model.py
cat models/evaluation.txt
```

`prepare_dataset.py` ตรวจสอบข้อมูลจาก 15 sessions แล้วสร้าง `dataset/motion.csv` ส่วน `train_model.py` คำนวณ mean, standard deviation และ range ของทั้ง 6 แกน รวม 18 features ต่อหน้าต่าง จากนั้นแบ่งข้อมูลตาม session เป็น Train 60% และ Test 40% แบบ stratified เพื่อไม่ให้หน้าต่างจาก session เดียวกันอยู่ทั้งสองชุด แล้วฝึก Random Forest 100 ต้นไม้

ไฟล์ผลลัพธ์:

- `models/motion.joblib` — โมเดลที่ฝึกแล้ว พร้อมข้อมูล features และ window
- `models/evaluation.txt` — ผลประเมินโมเดล

### 6.3 ผลประเมินจากการทดลองในโปรเจกต์

Accuracy = **97.44%** (ทำนายถูก 38 จาก 39 หน้าต่างข้อมูลในชุดทดสอบ)

| Label | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| stationary | 1.00 | 1.00 | 1.00 | 13 |
| moving | 0.93 | 1.00 | 0.96 | 13 |
| shaking | 1.00 | 0.92 | 0.96 | 13 |

Confusion matrix (แถว = คำตอบจริง, คอลัมน์ = ผลทำนาย ตามลำดับ stationary, moving, shaking):

```text
[[13  0  0]
 [ 0 13  0]
 [ 0  1 12]]
```

โมเดลทำนาย shaking เป็น moving ผิด 1 หน้าต่าง ผลนี้มาจาก `models/evaluation.txt` ของชุดข้อมูลที่แนบ ไม่ใช่การรับประกันความแม่นยำกับผู้ใช้หรือสภาพแวดล้อมใหม่ และไม่ใช่ค่า Confidence บนเว็บไซต์

## 7. ตั้งค่า MQTT และรัน Live Prediction

`ai/predict_usb.py` ใช้การตั้งค่าต่อไปนี้:

```python
BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC_BASE = "cn466/woonwhy/motion"
```

| Topic | ข้อมูล |
|---|---|
| `cn466/woonwhy/motion/sensor` | JSON จากเซนเซอร์ทั้ง 6 แกนและ seq |
| `cn466/woonwhy/motion/prediction` | label และ confidence (0–1) |

ตัวอย่างผล Prediction (ตัวเลขสมมติ):

```json
{"label":"stationary","confidence":0.99}
```

ผู้เรียนควรตั้ง `TOPIC_BASE` เป็นชื่อเฉพาะของตนเอง แล้วกรอกชื่อเดียวกันใน Dashboard โดยไม่เติม `/sensor` หรือ `/prediction` ในช่อง Topic Base

ปิด Serial Monitor ให้เรียบร้อย เปิด Docker และรันจากโฟลเดอร์หลัก:

```bash
docker compose up -d
~/.platformio/penv/bin/python -u ai/serial_bridge.py \
  | docker compose exec -T ai python -u predict_usb.py
```

Terminal ควรแสดงข้อความ `USB Serial connected`, `MQTT connected successfully`, `Random Forest model loaded` และผล `Prediction:` ต่อเนื่องเมื่อได้รับข้อมูลครบหน้าต่าง คำว่า `MQTT queued` หมายถึงไลบรารีรับคำสั่งส่งข้อความแล้ว ไม่ใช่หลักฐานยืนยันว่าเว็บได้รับข้อความ จึงต้องตรวจ Dashboard ด้วย

## 8. เชื่อมต่อ Live Dashboard

1. เปิด https://woonwhy.github.io/aiot-smart-motion/ และเลือก Live Dashboard
2. กรอก MQTT Topic Base ให้ตรงกับ `predict_usb.py`
3. กด **Connect live** เว็บไซต์จะเชื่อมต่อ `wss://broker.hivemq.com:8884/mqtt`
4. ตรวจสอบสถานะ `LIVE · รับข้อมูลเซนเซอร์` พร้อมค่า X, Y, Z และกราฟความเร่ง
5. วางบอร์ดนิ่ง ขยับ และเขย่าเบา ๆ ทีละสถานะ แล้วตรวจสอบผล AI และ Confidence เทียบกับ Terminal

Confidence คือค่าความมั่นใจที่โมเดลให้กับคำทำนายครั้งนั้น ไม่ใช่ Accuracy ของโมเดล และไม่ได้รับประกันว่าคำทำนายถูกต้อง

เมื่อเสร็จการทดลอง ให้กด Stop บนเว็บ กด Ctrl+C ที่ Terminal และหยุด container หากไม่ใช้งานแล้ว:

```bash
docker compose down
```

## 9. เผยแพร่หรืออัปเดตเว็บไซต์ด้วย GitHub Pages

นำไฟล์ขึ้น repository โดยให้ `index.html`, `style.css` และ `script.js` อยู่ที่ root ของ repository ไปที่ Settings → Pages → Deploy from a branch → `main` / `(root)` → Save

เมื่อแก้เอกสารหรือเว็บไซต์ ให้ตรวจ `git status` ก่อน commit ตัวอย่างอัปเดตสองไฟล์:

```bash
git status
git add index.html README.md
git commit -m "Update AIoT tutorial and setup guide"
git push origin main
```

ตรวจผลการ Deploy ใน Actions แล้วเปิด GitHub Pages ทดสอบ Demo และ Live อีกครั้ง หากใช้ repository ของตนเอง URL จะต่างจากตัวอย่างนี้

ห้ามอัปโหลด `firmware/include/secrets.h`, `.env`, ไฟล์ log หรือไฟล์ build ที่ไม่จำเป็น ตรวจ `.gitignore` และรายการ staged files ก่อน push โดยเฉพาะเมื่ออัปโหลดผ่านเว็บซึ่งไม่ได้ใช้ `.gitignore` ของเครื่อง

## 10. โครงสร้างโปรเจกต์

```text
aiot-smart-motion/
├── index.html                  # บทเรียนและ Live Dashboard
├── style.css                   # รูปแบบเว็บไซต์
├── script.js                   # Demo, MQTT, กราฟ และ Copy
├── Dockerfile                  # สภาพแวดล้อม Python 3.11
├── docker-compose.yml          # Service ai
├── firmware/
│   ├── platformio.ini          # ตั้งค่าบอร์ด
│   └── src/main.cpp            # อ่าน MPU6050 ผ่าน USB
├── ai/
│   ├── requirements.txt        # ไลบรารี AI
│   ├── common.py               # parse และ feature extraction
│   ├── serial_bridge.py        # รับ JSON จาก USB
│   ├── prepare_dataset.py      # JSONL -> CSV
│   ├── train_model.py          # ฝึกและประเมิน Random Forest
│   └── predict_usb.py          # ทำนายและส่ง MQTT
├── dataset/
│   ├── raw/                    # 15 sessions (JSONL)
│   ├── motion.csv              # ข้อมูลสำหรับฝึก
│   └── README.md
├── models/
│   ├── motion.joblib           # โมเดลที่ฝึกแล้ว
│   ├── evaluation.txt          # ผลประเมิน
│   └── README.md
└── docs/
    ├── ai-development.md       # บันทึกการใช้ AI
    └── demo-checklist.md       # ขั้นตอนสาธิตและตรวจงาน
```

`ai/collect_data.py` และ `ai/predict.py` เป็นไฟล์จากแนวทาง MQTT เดิม ซึ่งยังใช้ Mosquitto ผ่าน `common.py` จึงไม่ใช่ขั้นตอนหลักของระบบ USB + HiveMQ ปัจจุบัน

## 11. การแก้ปัญหาเบื้องต้น

| อาการ | สิ่งที่ควรตรวจสอบ |
|---|---|
| MPU6050 not found | ตรวจรุ่นบอร์ด, SDA/SCL และ I2C address |
| Serial error หรือ port busy | ตรวจชื่อพอร์ตและปิด Serial Monitor |
| Missing file / Not enough continuous samples | ตรวจชื่อ JSONL และ seq ต่อเนื่องอย่างน้อย 20 ตัวอย่าง |
| Docker container ไม่ทำงาน | เปิด Docker และตรวจ `docker compose ps` |
| Model schema mismatch / ไม่พบโมเดล | ฝึกใหม่จาก dataset ด้วย `train_model.py` |
| MQTT connection timeout | ตรวจอินเทอร์เน็ตและการเข้าถึง broker TCP 1883 |
| DISCONNECTED บนเว็บ | ตรวจ WebSocket ใน Browser Console และการเข้าถึงพอร์ต 8884 |
| LIVE แต่ไม่มีข้อมูล | ตรวจว่า Python ยังรันและ Topic Base ตรงกัน |
| กราฟขึ้นแต่ไม่มีผล AI | ตรวจข้อมูลต่อเนื่องและข้อความ Prediction ใน Terminal |

## 12. ข้อจำกัดและความปลอดภัย

- HiveMQ Public Broker เป็น broker สาธารณะ ไม่มีการยืนยันตัวผู้ส่งสำหรับระบบนี้ บุคคลอื่นอาจอ่านหรือส่งข้อความมายัง topic เดียวกันได้
- การส่ง MQTT จาก Python ผ่าน TCP 1883 ไม่เข้ารหัส แม้เว็บจะเชื่อมต่อผ่าน WSS ก็ตาม ใช้เฉพาะข้อมูลทดลองที่ไม่เป็นความลับ
- หากนำไปใช้งานจริงควรใช้ broker ส่วนตัวพร้อม authentication, TLS และสิทธิ์เข้าถึง topic ที่เหมาะสม
- โหลดไฟล์ joblib เฉพาะจากแหล่งที่เชื่อถือได้ เพราะการโหลดอาจรันโค้ดได้
- โมเดลฝึกจากข้อมูลจำนวนจำกัด ผลอาจเปลี่ยนตามผู้ใช้ ทิศทาง ความเร็ว และอุปกรณ์ ระบบนี้เป็นสื่อการเรียนรู้ ไม่ใช่ระบบตรวจความปลอดภัยทางอุตสาหกรรม

## 13. เอกสารและการสาธิตส่งอาจารย์

- [บันทึกการพัฒนาและตรวจงานกับ AI](docs/ai-development.md)
- [รายการตรวจสอบและแนวทางสาธิต](docs/demo-checklist.md)
- [คำอธิบาย Dataset](dataset/README.md)
- [คำอธิบาย Model](models/README.md)
- [ผลประเมินโมเดล](models/evaluation.txt)

คลิปควรแสดงการสั่ง AI ให้ช่วยออกแบบและสร้างโค้ด การตรวจสอบผลจริง การแก้ปัญหา Wi-Fi/MQTT และการเปลี่ยนเป็น USB + Docker + HiveMQ จากนั้นเปิดเว็บไซต์ GitHub Pages และสาธิตทั้งสามสถานะด้วยบอร์ดจริง พร้อมแยก Demo Mode ออกจาก Live Mode ให้ชัดเจน
