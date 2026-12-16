"""Compare hypothetical encoded commands on recorded input. No motor transport."""
from pathlib import Path
import math, gzip, json
from sphero.hardware import encode
from sphero.curious_t1 import GAIN


def command(v):
    motor,heading,_=encode(dict(speed=min(12/GAIN,math.hypot(*v)),
                                heading=math.atan2(v[1],v[0])),GAIN,0,0)
    return motor,heading


if __name__=="__main__":
    for p in (Path(__file__).resolve().parents[1]/'frankenbolt-trace').glob('bolt-*.json.gz'):
        with gzip.open(p) as f:d=json.load(f)
        for start,end in ((1,4),(4,25),(25,100)):
            total=changed=speed=0
            for trial in d['trials']:
                for lag,row in enumerate(trial['trace']):
                    if not start<=lag<end:continue
                    v=d['requests'][trial['t']+lag]
                    a=command(v)
                    b=command([x+y for x,y in zip(v,row['shift'])])
                    total+=1
                    changed+=a!=b
                    speed+=a[0]!=b[0]
            print(p.name,start,end,total,changed,speed)
