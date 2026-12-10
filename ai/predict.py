import argparse,json,time
from collections import deque
import joblib
from common import ROOT, WINDOW, FEATURES, features, parse, connect
p=argparse.ArgumentParser();p.add_argument('--topic',required=True);args=p.parse_args()
bundle=joblib.load(ROOT/'models'/'motion.joblib');model=bundle['model']
if bundle['features']!=FEATURES or bundle['window']!=WINDOW:raise ValueError('Model schema mismatch; retrain')
rows=deque(maxlen=WINDOW);last_seq=None;last_time=0

def receive(c,u,m):
    global last_seq,last_time
    try:seq, vals=parse(m.payload)
    except (ValueError,KeyError,TypeError):return
    now=time.monotonic()
    if last_seq is None or seq!=last_seq+1 or now-last_time>1:rows.clear()
    last_seq=seq;last_time=now;rows.append(vals)
    if len(rows)==WINDOW:
        probs=model.predict_proba([features(rows)])[0];i=int(probs.argmax());out={'label':str(model.classes_[i]),'confidence':float(probs[i])};c.publish(args.topic+'/prediction',json.dumps(out));print(out,flush=True);rows.clear()
c=connect(args.topic,receive)
try:c.loop_forever()
except KeyboardInterrupt:c.disconnect()
