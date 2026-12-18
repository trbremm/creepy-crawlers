"""Paired offline replay of Chronos recordings. Never opens Bluetooth."""
import argparse
import json
import math
from pathlib import Path
from .bolt_trial import controller


def control():
    asks={}
    for key in ('clean','shock','blocked'):
        asks[key]=[]
        with controller(live=True,cancel=lambda:False) as step:
            for i in range(150):
                sample=dict(t=i/10,velocity=[.2 if key!='blocked' and i in (9,10) else 0,0],
                            accelerometer=dict(x=0,y=0,z=3 if key=='shock' and i==11 else 1))
                if step(sample,i)['mind']['action']=='ask':
                    asks[key].append(i)
    assert asks['clean']==asks['shock']
    assert asks['blocked'][1]<asks['clean'][1]
    return asks


def compare(path):
    samples={}
    commands=[]
    with path.open(encoding='utf8') as stream:
        for line in stream:
            if not line.endswith('\n'):
                continue
            row=json.loads(line)
            if row['event']=='sample':
                samples[row['frame']]=row['sample']
            elif row['event']=='command':
                commands.append(row)
    mismatches=changed=0
    asks=[]
    with controller(live=True,cancel=lambda:False) as original,controller(live=True,cancel=lambda:False) as cut:
        # Late replies can advance the reader without reaching the motor.
        for frame,sample in samples.items():
            a=original(sample,frame)
            b=cut(dict(sample,accelerometer=dict(x=0,y=0,z=1)),frame)
            changed+=a!=b
            if a['mind']['action']=='ask':
                asks.append(sample['t'])
            sample['_decision']=a
    for cmd in commands:
        r=samples[cmd['frame']]['_decision']
        # The owner slider scales the motor downstream of the reader.
        mismatches+=r['mind']!=cmd['requested']['mind']
    if not commands:
        raise ValueError('No command evidence')
    peaks=[]
    for i,cmd in enumerate(commands):
        s=samples[cmd['frame']]
        magnitude=math.hypot(*s['accelerometer'].values())
        if magnitude>=1.5:
            peaks.append((round(s['t'],3),round(magnitude,2),cmd['motor']))
    return dict(samples=len(samples),commands=len(commands),recorded_mismatches=mismatches,
                changed_after_cut=changed,asks=len(asks),peaks=peaks)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('paths',nargs='*',type=Path)
    paths=parser.parse_args().paths
    if not paths:
        print(control())
    for path in paths:
        print(compare(path))
