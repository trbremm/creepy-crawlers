"""T1 slope investigation. Passive by default. A fresh local frame per connection."""
from pathlib import Path
import argparse
from pandora.drift import prepare,verify,load,save,digest,math
from .box_trial import Monitor,run_window,status,select,stream,ODOMETRY,inspect_power,hw,brain
from .whole_ports import packet


def observe(p,b):
    if status()['active']:raise RuntimeError('T1 busy')
    with brain(core='drift') as call:
        call(dict(board=b,saved=None),10)
        with select() as toy:
            if status()['active']:raise RuntimeError('T1 busy')
            toy.wake()
            power=inspect_power(toy)
            print(power,flush=True)
            prev=None
            speeds=[]
            with stream(toy,ODOMETRY) as frame,(p/'passive.jsonl').open('x') as out:
                for i in range(50):
                    ts,raw,events=frame()
                    if i==0:first=ts
                    s=packet(ts-first,raw,None,prev,power,None,[],{})
                    prev=s
                    intent=call(dict(samples=[s]))['rows'][0]
                    hw.emit(out,dict(sample=s,intent=intent,events=events))
                    speeds.append(math.hypot(*s['velocity']))
            print('passive samples',len(speeds),'last 20 peak speed',max(speeds[-20:]),flush=True)


def quarter(sample):
    # Forward/left arena coordinates. Body-local gyro, tilt, IR and impacts stay local.
    def turn(v):return [-v[1],v[0]]
    ports=dict(sample['ports'])
    for k in ('velocity','acceleration','applied_roll','position'):
        if k in ports:ports[k]=turn(ports[k])
    if 'north' in ports:ports['north']=[(ports['north'][0]-90)%360]
    if 'attitude' in ports:
        pitch,roll,yaw=ports['attitude']
        ports['attitude']=[pitch,roll,(yaw+270)%360-180]
    if 'quaternion' in ports:
        # T1 stream is scalar first, with inverse yaw. Change world basis on the right.
        w,x,y,z=ports['quaternion']
        ports['quaternion']=[v/math.sqrt(2) for v in (w+z,x-y,y+x,z-w)]
    return dict(sample,ports=ports,velocity=turn(sample['velocity']),acceleration=turn(sample['acceleration']))


def trial(p,b,i,rotate=False):
    verify(p)
    mon=Monitor()
    if mon.off:raise RuntimeError('sensor cuts active')
    if i==1 and not (p/'ticket.json').exists():save(p/'ticket.json',dict(ticket=mon.ticket))
    if i>1 and load(p/f'run-{i-1}/stop.json')!=dict(reason='trial complete',quiet=5):
        raise RuntimeError('check prior stop')
    dest=p/f'run-{i}'
    if dest.exists():raise FileExistsError(dest)
    parent=dict(state=None,checksum=digest(load(p/'request.json')))
    if rotate and i!=3:raise ValueError('rotation reserved for third trial')
    run_window(dest,b,parent,'drift',load(p/'ticket.json')['ticket'],monitor=mon,rotation=quarter if rotate else None)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--arm',choices=[1,2,3],type=int)
    parser.add_argument('--rotate',action='store_true')
    args=parser.parse_args()
    b=prepare(args.folder)
    if args.arm:trial(args.folder,b,args.arm,args.rotate)
    else:observe(args.folder,b)
