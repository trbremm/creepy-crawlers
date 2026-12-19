"""Continuous BOLT play and offline five-second comparisons."""
import argparse
import math
from contextlib import contextmanager
from datetime import datetime
import json
import os
from pathlib import Path
import random
import time
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from mendel import value
from sphero import hardware
from .chronos import ROOT


def experience(board,pattern="intermittent"):
    """Synthetic practice. Observe repeated short roll responses at varied gaps."""
    if 'seed' in board.get('ears',{}).get('motor',{}):
        from .compass import practice
        return practice(board)
    rng=random.Random(3109)
    histories=[]
    for _ in range(96):
        free=rng.random()<.7
        rows=[]
        for t in range(0,120,6):
            speed=peak=0
            for i in range(6):
                target=.1*free*(i<2)
                speed+=.55*(target-speed)
                peak=max(peak,abs(speed+rng.uniform(-.005,.005)))
                # Scenarios change the persistence of motion, never the reader.
                rate=.045 if pattern=='symmetric' else (.012 if free else .09)
                if pattern=='reverse':
                    rate=.09 if free else .012
                if rng.random()<rate:
                    free=not free
            rows.append([t,int(peak>=board['body']['response'])])
        histories.append(rows)
    return histories


@contextmanager
def controller(pattern="intermittent", *, live=False, cancel=None, gland=False, chorus=False, cord=False, tide=None):
    chorus=chorus or cord
    gland=gland or chorus
    if gland and not live:
        raise ValueError('The gland requires the live body interface')
    body='bolt-compass' if chorus else 'bolt-gland' if gland else 'bolt-live' if live else 'bolt'
    if cord:
        from .cord import study
        card=study()
        if tide:
            from mendel import hemispheres
            if tide not in ('yin','yang'):
                raise ValueError('Unknown Tide body')
            packet=json.loads((Path(os.environ['COMPASS_TIDE'])/(tide+'.json')).read_bytes())
            if packet['name']!=tide:
                raise ValueError('Wrong Tide body')
            card['board']=hemispheres.grow(hemispheres.persistence())
            card['transfer']=packet['field']
    else:
        board=value.grow(value.write(body))
        card=dict(board=board,experience=experience(board,pattern))
    with TemporaryDirectory() as d:
        path=Path(d)/'card.json'
        path.write_text(json.dumps(card),encoding='utf8')
        env=dict(os.environ,CHRONOS_TRIAL=str(path))
        with hardware.worker(str(ROOT/'sphero/value-trial.mjs'),'value',cancel=cancel,env=env) as step:
            yield step


def demo(gain=1.,noise=.003,seed=853,pattern='intermittent'):
    rng=random.Random(seed)
    speed=0.
    rows=[]
    with controller(pattern) as step:
        for i in range(50):
            command=step(dict(t=i/10,velocity=[speed+rng.uniform(-noise,noise),0]),i)
            motor,angle,applied=hardware.encode(command,200,0,0,cap=20)
            speed+=.45*(gain*applied['speed']-speed)
            rows.append(dict(frame=i,motor=motor,**command['mind']))
    return rows


def summary(rows):
    return dict(asks=[r['frame'] for r in rows if r['action']=='ask'],
                observed=[r['answer'] for r in rows if r['action']=='observed'],
                reuse=sum(r['action']=='reuse' for r in rows),
                wait=sum(r['action']=='wait' for r in rows))


def controls():
    return {p:{'rolling' if gain else 'still':summary(demo(gain,pattern=p)) for gain in (0,1)}
            for p in ('intermittent','reverse','symmetric')}


def host_args():
    return SimpleNamespace(mode='controller',seconds=5.,heading_zero=0.,gain=200.,roll_cap=20)


def physical(address):
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT
    toys=[b for b in scanner.find_toys(toy_types=(BOLT,)) if isinstance(b,BOLT)]
    matches=[b for b in toys if not address or b.address.casefold()==address.casefold()]
    if len(matches)!=1:
        for b in toys:
            print(b.name,b.address)
        raise SystemExit('Need one awake BOLT. If several appear use --address ADDRESS.')
    return run_selected(matches[0])


def run_selected(toy,stop=None,observe=None,level=lambda:255,*,gland=False,chorus=False,cord=False,relink=None,peer=None):
    chorus=chorus or cord
    from sphero.compass_light import Lamps
    cancelled=stop.is_set if stop else lambda:False
    out=Path(os.environ['LOCALAPPDATA'])/'CreepyCrawlers'/'chronos-trials'
    out.mkdir(parents=True,exist_ok=True)
    from uuid import uuid4
    path=out/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-'+uuid4().hex[:10]+'.jsonl')
    print('Local recording',path,flush=True)
    tide=None
    if cord and os.environ.get('COMPASS_TIDE'):
        from spherov2.toy.bolt import BOLT
        from spherov2.toy.sprk2 import Sprk2
        tide={BOLT:'yin',Sprk2:'yang'}[type(toy)]
    with controller(live=True,cancel=cancelled,gland=gland,chorus=chorus,cord=cord,tide=tide) as step,path.open('x',encoding='utf8') as trace:
        protocol='compass-persistence-1' if tide else 'compass-cord-1-reverse' if cord else 'chorus-ink' if chorus else 'gland-1' if gland else 'value-live'
        hardware.emit(trace,dict(event='session',protocol=protocol,seconds=None,budget=None))
        print('Starting BOLT. Ctrl+C to stop.',flush=True)
        try:
            args=SimpleNamespace(mode='controller',seconds=math.inf,heading_zero=0.,gain=200.,roll_cap=255,gyro=chorus)
            args.relink=relink is not None
            epoch=None
            lamps=None
            number=0
            @contextmanager
            def link(device):
                nonlocal lamps
                with hardware.connected(device) as active:
                    lamps=Lamps(active) if chorus and hasattr(active,'_execute') else None
                    try:
                        yield active
                    finally:
                        if lamps:
                            lamps.close(cancelled())
            def senses(row):
                nonlocal epoch
                if epoch is None:
                    epoch=row['host_t']
                row['sample']['t']=row['host_t']-epoch
                if number and row['frame']==0:
                    row['sample']['reconnected']=True
                raw=row['raw']
                row['sample'].update(accelerometer=raw['accelerometer'],attitude=raw['attitude'])
                if lamps:
                    row['sample']['light']=dict(panel=hasattr(lamps.toy,'draw_compressed_frame_player_line'),
                        displayed=(lamps.applied or {}).get('line'),
                        ack=(lamps.applied or {}).get('id'),own=(lamps.applied or {}).get('rgb'),
                        peer=peer() if peer else None)
                if chorus:
                    gyro=raw.get('gyroscope')
                    if isinstance(gyro,dict) and all(type(gyro.get(k)) in (int,float)
                            and math.isfinite(gyro[k]) for k in 'xyz'):
                        row['sample']['gyroscope']=gyro
                    elif 'gyroscope' in raw:
                        row['raw']=dict(raw,gyroscope=None)
            def port(sample,frame):
                command=step(sample,frame)
                command['speed']*=hardware.roll_limit(level)/255
                if lamps and not cancelled():
                    command['mind']['lamp']=lamps.update(command['mind']['ink'],command['speed']>0)
                if observe:
                    observe(dict(frame=frame,t=sample['t'],position=sample['position'],
                                 heading=command['heading'],reconnected=bool(sample.get('reconnected')),
                                 acceleration=sample['accelerometer'],attitude=sample['attitude'],
                                 gyroscope=sample.get('gyroscope'),
                                 velocity=math.hypot(*sample['velocity']),
                                 motor=round(command['speed']*200),**command['mind']))
                if stop and stop.is_set():
                    return hardware.STOP
                return command
            if stop and stop.is_set():
                return None
            while not cancelled():
                try:
                    if number:
                        toy=relink(toy)
                        if cancelled():
                            break
                    hardware.run_body(link(toy),args,trace,port,
                                      observe_sample=senses,continuous=lambda:not cancelled())
                    break
                except Exception as exc:
                    if not relink or not (isinstance(exc,(TimeoutError,ConnectionError))
                                          or (getattr(exc,'winerror',0) or 0)&0xffff in (21,31,1167,121,995,1223)
                                          or type(exc).__module__.startswith('bleak')):
                        raise
                    hardware.emit(trace,dict(event='relink',reason=type(exc).__name__,
                                             detail=str(exc)[:120],attempt=number+1))
                    if cancelled():
                        raise
                    number+=1
                    if stop.wait(1):
                        break
        except BaseException as exc:
            hardware.emit(trace,dict(event='failure',error=type(exc).__name__))
            raise
        hardware.emit(trace,dict(event='finished'))
    return dict(stopped=True,finished=True,recording=path.name)


def review(path,centers=None):
    events=[json.loads(line) for line in path.read_text(encoding='utf8').splitlines()]
    rows=[dict(frame=e['frame'],**e['requested']['mind']) for e in events if e['event']=='command']
    result=dict(**summary(rows),stopped=any(e['event']=='stop' for e in events),
                finished=bool(events and events[-1]['event']=='finished'),
                interpretation='Onboard velocity only. Confirm displacement with independent video.')
    if centers:
        # Fixed overhead video. One pair of pixel coordinates per frame.
        points=json.loads(centers.read_text(encoding='utf8'))
        baseline,after=points['idle'],points['response']
        if len(baseline)<5 or len(after)<3 or not all(
                len(p)==2 and all(math.isfinite(x) for x in p) for p in baseline+after):
            raise ValueError('Need five idle and three response centers or more')
        jitter=max(math.dist(a,b) for a in baseline for b in baseline)
        excursion=max(math.dist(a,baseline[-1]) for a in after)
        result['video']=dict(jitter=jitter,excursion=excursion,
                             moved=excursion>max(2,3*jitter))
        result['interpretation']='Compare the first video response with observed[0] and the next decision.'
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--arm',action='store_true',help='Run BOLT until Ctrl+C')
    modes.add_argument('--review',type=Path)
    modes.add_argument('--controls',type=Path,help='Save offline synthetic response controls')
    parser.add_argument('--centers',type=Path)
    parser.add_argument('--address')
    args=parser.parse_args()
    if args.centers and not args.review:
        parser.error('--centers requires --review')
    if args.controls:
        with args.controls.open('x',encoding='utf8') as f:
            json.dump(controls(),f,indent=2)
            f.write('\n')
    elif args.review:
        print(review(args.review,args.centers))
    elif args.arm:
        print(physical(args.address))
    else:
        moving,still=summary(demo()),summary(demo(0))
        if not moving['observed'] or not all(moving['observed']) or not still['observed'] or any(still['observed']):
            raise RuntimeError('Offline response controls failed')
        print('Offline moving and stationary controls',moving,still)
        print('Offline only. No robot connection.')
