import json
from pathlib import Path
import numpy as np
import paho.mqtt.client as mqtt
ROOT = Path(__file__).resolve().parents[1]
AXES = ['ax','ay','az','gx','gy','gz']
LABELS = ['stationary','moving','shaking']
WINDOW = 20
FEATURES = [f'{axis}_{stat}' for axis in AXES for stat in ['mean','std','range']]
def parse(payload):
    d=json.loads(payload)
    vals=np.array([float(d[k]) for k in AXES])
    if not np.isfinite(vals).all(): raise ValueError('Invalid sensor')
    return int(d['seq']), vals

def features(rows):
    a=np.asarray(rows)
    return np.stack([a.mean(axis=0),a.std(axis=0),np.ptp(a,axis=0)],axis=1).ravel()

def connect(topic, on_message):
    if 'your-unique-id' in topic or not topic or '+' in topic or '#' in topic:
        raise ValueError('Use a unique topic base')
    c=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            client.subscribe(topic+'/sensor'); print('MQTT connected', flush=True)
        else: print('MQTT connection failed:',reason_code,flush=True)
    c.on_connect=on_connect;c.on_message=on_message
    c.connect('test.mosquitto.org',1883,60)
    return c
