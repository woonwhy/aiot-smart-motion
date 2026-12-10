import sys
import json
import time
import threading
import uuid
from collections import deque

import joblib
import paho.mqtt.client as mqtt

from common import ROOT, WINDOW, FEATURES, features, parse

# MQTT configuration
BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC_BASE = "cn466/woonwhy/motion"

# Load trained model
bundle = joblib.load(ROOT / "models" / "motion.joblib")
model = bundle["model"]

if bundle["features"] != FEATURES or bundle["window"] != WINDOW:
    raise ValueError("Model schema mismatch; retrain")

rows = deque(maxlen=WINDOW)
last_seq = None
last_time = 0

# MQTT connection
connected = threading.Event()

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        connected.set()
        print("MQTT connected successfully", flush=True)
    else:
        print(f"MQTT connection failed: {reason_code}", flush=True)

def on_disconnect(client, userdata, flags, reason_code, properties):
    connected.clear()
    print("MQTT disconnected", flush=True)

client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="cn466-ai-" + uuid.uuid4().hex[:12]
)

client.on_connect = on_connect
client.on_disconnect = on_disconnect

client.connect(BROKER, PORT, 60)
client.loop_start()

try:
    if not connected.wait(timeout=15):
        raise RuntimeError("MQTT connection timeout")

    print("================================", flush=True)
    print("AI Motion Prediction - LIVE Mode", flush=True)
    print("Random Forest model loaded", flush=True)
    print("MQTT Topic: " + TOPIC_BASE, flush=True)
    print("Waiting for sensor data...", flush=True)
    print("================================", flush=True)

    for line in sys.stdin:
        try:
            data = json.loads(line)
            seq, vals = parse(line.strip())
        except (ValueError, KeyError, TypeError):
            continue

        # Publish real sensor data to website
        if connected.is_set():
            client.publish(
                TOPIC_BASE + "/sensor",
                json.dumps(data),
                qos=0
            )

        # Reset window if data is interrupted
        now = time.monotonic()

        if last_seq is not None and (
            seq != last_seq + 1 or now - last_time > 1
        ):
            rows.clear()

        last_seq = seq
        last_time = now
        rows.append(vals)

        # AI Prediction
        if len(rows) == WINDOW:
            probs = model.predict_proba(
                [features(rows)]
            )[0]

            index = int(probs.argmax())
            label = str(model.classes_[index])
            confidence = float(probs[index])

            result = {
                "label": label,
                "confidence": confidence
            }

            if connected.is_set():
                info = client.publish(
                    TOPIC_BASE + "/prediction",
                    json.dumps(result),
                    qos=0
                )

                status = (
                    "MQTT queued"
                    if info.rc == mqtt.MQTT_ERR_SUCCESS
                    else "MQTT publish failed"
                )
            else:
                status = "MQTT offline"

            print(
                f"Prediction: {label.upper():12s} | "
                f"Confidence: {confidence * 100:.2f}% | "
                f"{status}",
                flush=True
            )

            rows.clear()

except KeyboardInterrupt:
    print("\nStopping AI Prediction", flush=True)

finally:
    client.disconnect()
    client.loop_stop()