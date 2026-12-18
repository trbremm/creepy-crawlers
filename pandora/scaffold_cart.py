"""Paired scaffold withdrawal on the existing two-latch repair cart."""
import json
from random import Random
from pathlib import Path
from volumes.motor_branch import MotorBranch
from .executive_repair import Cart, LIMIT, PATHS, develop, describe

OUT = Path(__file__).parent / 'results' / 'scaffold'
ARMS = ('none','permanent','fade','request','sham','naive')


def episode(net, mask, lamp, aid, learn, fake=1):
    cart = Cart(mask, lamp, 'cut' if aid=='none' else 'intact')
    for t in range(LIMIT):
        if aid in ('before','after'):
            cart.arm = 'intact' if bool(cart.lamp)==(aid=='before') else 'cut'
        if aid in ('auto','sham'):
            sensed = cart.mask if aid=='auto' else fake
            cart.touch = tuple(1 if sensed & k else -1 for k in (1,2))
        motor = net.act(cart.sense(),plastic=learn)
        pulse, done = cart.step(motor)
        if not done and t==LIMIT-1:
            pulse, done = -1., True
        if learn:
            if aid in ('auto','sham'):
                sensed = cart.mask if aid=='auto' else fake
                cart.touch = tuple(1 if sensed & k else -1 for k in (1,2))
            net.consequence(pulse, None if done else cart.sense())
        if done:
            break
    return describe(cart), int(cart.moved)


def exam(net, reverse, aid):
    trials = [episode(net,m,3-m if reverse else m,aid,False) for m in (1,2)]
    paths = [s for s,_ in trials]
    return dict(paths=paths, moved=sum(v for _,v in trials),
                first=sum(s[0]==str(i) for i,s in enumerate(paths)),
                asks=sum(s.startswith('2') for s in paths),
                calls=sum(s.count('2') for s in paths))


def prepare(row):
    net = develop(row,0)
    rng = Random(4000+row['seed'])
    for _ in range(100):
        for mask in rng.sample(range(4),4):
            episode(net,mask,0,'request',True)
    return net


def block(net, seed, reverse, arm, n=256):
    rng = Random(seed)
    trace = []
    for t in range(0,n,16):
        aid = ('auto' if arm=='permanent' or (arm=='fade' and t<n//2) else
               'sham' if arm=='sham' and t<n//2 else
               'request' if arm in ('request','intermittent') else 'none')
        hits = 0
        schedule = Random(seed+80000+t).sample(['request','none']*8,16)
        for i,m in enumerate(rng.sample([1,2]*8,16)):
            access = schedule[i] if arm=='intermittent' else aid
            path, moved = episode(net,m,3-m if reverse else m,access,True,rng.choice((1,2)))
            hits += moved
        trace.append([hits,exam(net,reverse,'none')['first'],exam(net,reverse,'none')['moved'],
                      exam(net,reverse,'request')['asks']])
    return dict(trace=trace,cut=exam(net,reverse,'none'),live=exam(net,reverse,aid))


def assay(row):
    seed = row['seed']
    net = prepare(row)
    start = net.checkpoint()
    base = [episode(net,m,0,'request',False) for m in range(4)]
    results = []
    for polarity in (False,True):
        arms = {}
        for arm in ARMS:
            copy = develop(row,0) if arm=='naive' else MotorBranch.restore(start)
            if arm=='naive':
                copy.rng.setstate(net.rng.getstate())
            arms[arm] = block(copy,5000+seed,polarity,arm)
            if arm=='request':
                saved = copy.checkpoint()
        for name, flip, mode in [('reversed',True,'request'),('stable',False,'request'),
                                 ('denied',True,'none')]:
            arms[name] = block(MotorBranch.restore(saved),6000+seed,polarity^flip,mode,128)
        results.append(arms)
    return dict(seed=seed,base=base,twins=results)


def report(rows):
    print('pretrained moves', sum(v for r in rows for _,v in r['base']))
    for arm in (*ARMS,'reversed','stable','denied'):
        a = [t[arm] for r in rows for t in r['twins']]
        print(arm, 'first/moved/live/both',sum(x['cut']['first'] for x in a),
              sum(x['cut']['moved'] for x in a),sum(x['live']['moved'] for x in a),
              sum(x['cut']['first']==x['cut']['moved']==2 for x in a),
              'asked',[sum(x['trace'][i][3] for x in a) for i in (0,-1)])


if __name__ == '__main__':
    import sys
    lo, hi = map(int,sys.argv[1:])
    OUT.mkdir(exist_ok=True,parents=True)
    records = []
    for row in json.loads(PATHS.read_bytes()):
        if lo<=row['seed']<hi:
            r = assay(row)
            records.append(r)
            (OUT/f"{r['seed']}.json").write_text(json.dumps(r)+'\n',encoding='utf8')
            print(r['seed'],flush=True)
    report(records)
