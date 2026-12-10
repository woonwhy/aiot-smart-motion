import argparse, csv, time, uuid
from common import ROOT, AXES, LABELS, parse, connect
p=argparse.ArgumentParser();p.add_argument('--topic',required=True);p.add_argument('--label',choices=LABELS,required=True);p.add_argument('--seconds',type=int,default=30);args=p.parse_args()
if args.seconds<3: p.error('minimum 3 seconds')
rows=[]; session=uuid.uuid4().hex

def receive(c,u,m):
    try:
        seq, vals=parse(m.payload);rows.append([session,args.label,seq,*vals])
    except (ValueError,KeyError,TypeError): pass
c=connect(args.topic,receive);c.loop_start()
try:
    print('Perform:',args.label);time.sleep(args.seconds)
finally:
    c.disconnect();c.loop_stop()
if not rows: raise SystemExit('No data received; check board and topic')
path=ROOT/'dataset'/'motion.csv';path.parent.mkdir(exist_ok=True);new=not path.exists() or path.stat().st_size==0
with path.open('a',newline='') as f:
    w=csv.writer(f)
    if new:w.writerow(['session','label','seq',*AXES])
    w.writerows(rows)
print(f'Saved {len(rows)} samples to {path}')
