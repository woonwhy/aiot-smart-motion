# Models — Random Forest สำหรับ Smart Motion Detection

โฟลเดอร์นี้เก็บโมเดล Machine Learning ที่ฝึกจากข้อมูล MPU6050 บนบอร์ด Cucumber จริง เพื่อจำแนกการเคลื่อนไหวเป็น 3 สถานะ ได้แก่ `stationary` (อยู่นิ่ง), `moving` (เคลื่อนไหว) และ `shaking` (เขย่า)

## 1. ไฟล์ในโฟลเดอร์

| ไฟล์ | หน้าที่ |
| --- | --- |
| `motion.joblib` | โมเดลที่ฝึกแล้ว พร้อมรายการ Features และขนาด Window |
| `evaluation.txt` | ผลประเมินโมเดลจากชุดทดสอบ |
| `README.md` | เอกสารอธิบายโมเดลและวิธีใช้งาน |

สองไฟล์แรกจะถูกสร้างเมื่อรัน [`ai/train_model.py`](../ai/train_model.py) สำเร็จ

## 2. Random Forest คืออะไร

Random Forest เป็นวิธีเรียนรู้แบบมีผู้สอน (Supervised Learning) ที่ใช้ต้นไม้ตัดสินใจหลายต้นร่วมกันเรียนรู้จากตัวอย่างที่มี Label กำกับไว้ โมเดลจะรวมผลจากต้นไม้เพื่อเลือกสถานะที่มีคะแนนสูงสุด แทนการกำหนดเงื่อนไขการเคลื่อนไหวด้วยมือทั้งหมด

โปรเจกต์นี้ใช้ `RandomForestClassifier` จาก scikit-learn โดยตั้งค่าดังนี้

```python
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced"
)
```

- `n_estimators=100` ใช้ต้นไม้ 100 ต้น
- `random_state=42` กำหนด seed เพื่อช่วยให้ทำการทดลองซ้ำได้
- `class_weight="balanced"` ให้น้ำหนักคลาสตามความถี่ในชุดฝึก

## 3. การเตรียมข้อมูลและ Feature Extraction

ข้อมูลจากเซนเซอร์ประกอบด้วยค่าความเร่ง (`ax`, `ay`, `az`) และค่าความเร็วเชิงมุม (`gx`, `gy`, `gz`)

โปรแกรมแบ่งข้อมูลเป็น Window ละ 20 samples (ประมาณ 2 วินาทีที่อัตราอ่าน 10 Hz) โดยไม่ให้ Window ข้าม Session หรือช่วงที่เลข `seq` ไม่ต่อเนื่อง และไม่ใช้ Window ที่มีค่าตัวเลขไม่ถูกต้อง

ในแต่ละแกนจะคำนวณ 3 ค่า:

| Feature | ความหมาย |
| --- | --- |
| Mean | ค่าเฉลี่ยของข้อมูล |
| Standard deviation (std) | ระดับการกระจายของข้อมูล |
| Range | ค่าสูงสุดลบค่าต่ำสุด |

รวมเป็น 6 × 3 = **18 Features ต่อ Window** โค้ดจริงอยู่ใน [`ai/common.py`](../ai/common.py)

```python
def features(rows):
    a = np.asarray(rows)
    return np.stack([
        a.mean(axis=0),
        a.std(axis=0),
        np.ptp(a, axis=0)
    ], axis=1).ravel()
```

## 4. วิธีฝึกและประเมินโมเดล

โปรเจกต์แบ่งข้อมูลตาม Session ไม่ใช่สุ่มแยกแต่ละ Window เพื่อไม่ให้ข้อมูลจาก Session เดียวกันอยู่ทั้งชุดฝึกและชุดทดสอบ

- Train 60%: 9 Sessions
- Test 40%: 6 Sessions
- แบ่งแบบ stratified ตาม Label ด้วย `random_state=42`

จากโฟลเดอร์หลักของโปรเจกต์ เปิด Docker Desktop แล้วรัน:

```bash
docker compose up -d --build
docker compose exec ai python train_model.py
cat models/evaluation.txt
```

หากยังไม่มี `dataset/motion.csv` แต่มีข้อมูลดิบครบแล้ว ให้เตรียมข้อมูลก่อนด้วย `docker compose exec ai python prepare_dataset.py` ดูรายละเอียดใน [Dataset README](../dataset/README.md)

ไม่จำเป็นต้องฝึกใหม่ทุกครั้งที่เปิด Live Dashboard หากมีโมเดลที่ฝึกสำเร็จแล้วและ Feature/Window ยังตรงกับโค้ด

## 5. ผลการทดลองจริง

อ้างอิงจาก [`evaluation.txt`](evaluation.txt) ของโปรเจกต์ โมเดลได้ **Accuracy 97.44%** หรือทำนายถูก 38 จาก 39 Windows ในชุดทดสอบ

| สถานะ | Precision | Recall | F1-score | Support |
| --- | ---: | ---: | ---: | ---: |
| stationary | 1.00 | 1.00 | 1.00 | 13 |
| moving | 0.93 | 1.00 | 0.96 | 13 |
| shaking | 1.00 | 0.92 | 0.96 | 13 |
| Macro avg | 0.98 | 0.97 | 0.97 | 39 |
| Weighted avg | 0.98 | 0.97 | 0.97 | 39 |

- Accuracy: สัดส่วนตัวอย่างที่ทำนายถูกทั้งหมด
- Precision: ในกลุ่มที่โมเดลทำนายว่าเป็นคลาสนั้น มีสัดส่วนที่ถูกต้องเท่าใด
- Recall: ในกลุ่มที่เป็นคลาสนั้นจริง โมเดลตรวจพบถูกต้องเท่าใด
- F1-score: ค่าเฉลี่ยฮาร์มอนิกของ Precision และ Recall
- Support: จำนวนตัวอย่างจริงของแต่ละคลาสในชุดทดสอบ (นับเป็น Window ไม่ใช่ sample ดิบ)

### Confusion Matrix

แถวคือสถานะจริง คอลัมน์คือสถานะที่โมเดลทำนาย

| สถานะจริง / ทำนาย | stationary | moving | shaking |
| --- | ---: | ---: | ---: |
| stationary | 13 | 0 | 0 |
| moving | 0 | 13 | 0 |
| shaking | 0 | 1 | 12 |

โมเดลทำนาย stationary และ moving ถูกทั้งหมดในชุดทดสอบนี้ ส่วน shaking ถูก 12 จาก 13 Windows โดยผิดเป็น moving 1 Window

```text
Accuracy = (13 + 13 + 12) / 39 = 97.44% (ปัดเศษ)
```

ผลนี้เป็นผลของชุดทดสอบที่เก็บไว้ ไม่ได้หมายความว่าโมเดลจะถูกต้อง 97.44% ในทุกสภาพการใช้งานจริง

## 6. ใช้โมเดลกับระบบ Live

[`ai/predict_usb.py`](../ai/predict_usb.py) โหลดโมเดลจาก `motion.joblib` ตรวจสอบ Feature และ Window ให้ตรงกับโค้ด รับข้อมูลจาก USB Serial ผ่าน `serial_bridge.py` แล้วคำนวณ Feature และทำนายเมื่อครบ 20 samples โดยล้าง Window หลังทำนายหรือเมื่อข้อมูลขาดช่วง

บน macOS ให้ปิด Serial Monitor ก่อน แล้วรันจากโฟลเดอร์หลัก:

```bash
docker compose up -d
~/.platformio/penv/bin/python -u ai/serial_bridge.py \
  | docker compose exec -T ai python -u predict_usb.py
```

ตรวจสอบ USB Port ใน `serial_bridge.py` ให้ตรงกับเครื่องที่ใช้งาน โปรแกรมส่งข้อมูลเซนเซอร์และผลทำนายผ่าน HiveMQ (`broker.hivemq.com:1883`) ไปยัง Topic `cn466/woonwhy/motion/sensor` และ `cn466/woonwhy/motion/prediction` ตามลำดับ เว็บไซต์รับผ่าน Secure WebSocket ให้ใช้ Topic Base เดียวกันเมื่อกด Connect live

[เปิด Live Dashboard](https://woonwhy.github.io/aiot-smart-motion/#dashboard)

### Accuracy ต่างจาก Confidence อย่างไร

Accuracy 97.44% คือผลประเมินจากชุดทดสอบที่ทราบคำตอบจริง ส่วน Confidence บน Dashboard คือคะแนนความน่าจะเป็นสูงสุดจาก `model.predict_proba()` สำหรับ Window ปัจจุบัน (ส่งเป็นเลข 0–1 และแสดงเป็นเปอร์เซ็นต์) ไม่ใช่หลักฐานว่าคำตอบนั้นถูกจริงหรือเป็นความน่าจะเป็นที่ผ่านการปรับเทียบแล้ว

## 7. ข้อจำกัดและแนวทางปรับปรุง

- ข้อมูลมีเพียง 3 สถานะและจำนวน Session จำกัด ควรทดสอบกับผู้ใช้ ท่าทาง และตำแหน่งบอร์ดที่หลากหลายขึ้น
- การขยับและเขย่าบางรูปแบบอาจมีลักษณะคล้ายกัน ทำให้ทำนายสลับคลาสได้
- การแบ่งตาม Session ช่วยลดการรั่วไหลของข้อมูล แต่ยังไม่ใช่การยืนยันผลกับอุปกรณ์หรือผู้ใช้ใหม่ทั้งหมด
- หากเปลี่ยน Feature หรือ Window ต้องฝึกโมเดลใหม่และตรวจผลประเมินอีกครั้ง
- โหลดไฟล์ joblib จากแหล่งที่เชื่อถือได้เท่านั้น และใช้ MQTT Broker สาธารณะกับข้อมูลทดลองที่ไม่เป็นความลับ

## 8. ประเด็นสำหรับอธิบายในคลิปส่งอาจารย์

แสดง `evaluation.txt` และอธิบายว่าใช้ Random Forest 100 ต้น เรียนรู้จากข้อมูลจริง 6 แกน โดยสรุปเป็น 18 Features ต่อ Window และแบ่งชุดฝึก/ทดสอบตาม Session จากนั้นสาธิตการวางนิ่ง ขยับ และเขย่าบอร์ด พร้อมเปรียบเทียบผลใน Terminal กับ Live Dashboard โดยไม่สับสนระหว่าง Accuracy ของชุดทดสอบกับ Confidence ของการทำนายแต่ละครั้ง

ดูเพิ่มเติม: [คู่มือหลัก](../README.md) · [บันทึกการพัฒนาด้วย AI](../docs/ai-development.md) · [รายการเตรียมสาธิต](../docs/demo-checklist.md)
