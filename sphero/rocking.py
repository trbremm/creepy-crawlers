"""Single drive-axis BOLT research twin. SI units. No radio or robot interface."""
import numpy as np

DT = .005
MASS, RADIUS, RIM = .18, .0365, .55*.18
INERTIA = .00012
LIMIT = 30


def worlds(seed, count):
    rng = np.random.default_rng(seed)
    return dict(hz=rng.uniform(1, 3, count), grip=rng.choice([.45, .025], count),
                kick=rng.choice([-1,1], count)*rng.uniform(.8, 2.4, count),
                lag=rng.integers(0,17,(40,count)),
                noise=rng.normal(0,.002,(40,count)))


def advance(state, motor, hz, grip):
    """Pitch of a gravity-restored carriage plus a slipping shell on a flat floor."""
    x,v,rim,q,w,m = state
    m = m + (motor/255-m)*(-np.expm1(-DT/.09))
    torque = .024*m
    # Opposite drive torque on carriage. Effective gravity stiffness I*omega^2.
    omega = 2*np.pi*hz
    w = w + DT*(-omega**2*np.sin(q) - .2*omega*w - torque/INERTIA)
    q = q + DT*w
    rim = rim + DT*(torque/RADIUS - .017*rim/RADIUS)/RIM
    v = np.sign(v)*np.maximum(0,abs(v)-.012*9.81*DT)
    cap = grip*MASS*9.81*DT
    impulse = np.clip((rim-v)/(1/MASS+1/RIM),-cap,cap)
    v = v+impulse/MASS
    rim = rim-impulse/RIM
    return x+DT*v,v,rim,q,w,m


def evaluate(body, mode, weights=None, trace=False):
    # Each candidate shares identical worlds. Actuation delay always under one frame.
    shape = (1 if weights is None else len(weights),len(body['hz']))
    z = np.zeros(shape)
    state = (z,z,z,z,z+body['kick'],z)
    motor = last = older = energy = work = z
    history = []
    for k in range(400):
        frame,phase = divmod(k,20)
        if mode == 'local':
            # Fast idealized local damping, not Sphero firmware.
            motor = np.clip(np.rint(10*state[4]),-LIMIT,LIMIT)
        elif mode in ('rate_sampled','rate_delayed'):
            if phase == 0:
                pending = np.clip(np.rint(10*state[4]),-LIMIT,LIMIT)
            lag = body['lag'][frame] if mode=='rate_delayed' else 0
            motor = np.where(lag==phase,pending,motor)
        elif mode == 'remote':
            if phase == 0:
                tilt = state[3]+body['noise'][frame]
                inputs = (tilt,last,older,motor/LIMIT)
                drive = sum(a[:,None]*b for a,b in zip(weights.T,inputs))
                pending = np.rint(LIMIT*np.tanh(drive))
                older,last = last,tilt
            motor = np.where(body['lag'][frame]==phase,pending,motor)
        elif mode != 'passive':
            raise ValueError(mode)
        state = advance(state,motor,body['hz'],body['grip'])
        energy = energy + state[3]**2
        work = work + (motor/LIMIT)**2
        if trace:
            history.append([float(a[0,0]) for a in (*state,motor)])
    return np.sqrt(energy/400),work/400,history


def train(seed):
    # Cross-entropy search over a single four-input tanh motor neuron.
    rng = np.random.default_rng(seed)
    mean = np.zeros(4)
    scale = np.array([4.,4.,4.,.7])
    losses=[]
    for epoch in range(12):
        body = worlds(seed*100+epoch,32)
        candidates = rng.normal(mean,scale,(48,4))
        baseline = evaluate(body,'passive')[0]
        rms,effort,_ = evaluate(body,'remote',candidates)
        loss = np.mean(rms/baseline + .1*effort,axis=1)
        elite = candidates[loss.argsort()[:8]]
        mean,scale = elite.mean(0),elite.std(0)+.01
        losses.append(float(loss.min()))
    return dict(seed=seed,weights=mean.tolist(),training_best=losses)


def investigation(action, grip, request):
    """Prealigned across the initial axis. Signed common drive in motor units."""
    state = (0.,)*6
    path = []
    for k in range(800):
        t=k*DT
        drive = 0
        if request and action=='rock':
            drive = 25 if t<.15 else -25 if t<.30 else 0
        if request and action=='move':
            drive = 75 if t<.85 else 0
        state = advance(state,drive,2.,grip)
        if k%10==9:
            path.append([round(t+DT,3),*map(float,state),drive])
    return path


if __name__=='__main__':
    import json, sys
    from pathlib import Path
    folder=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent/'results'
    folder.mkdir(exist_ok=True, parents=True)
    model=folder/'balance-reflex-v1.json'
    if sys.argv[1]=='train':
        with model.open('x') as out:
            json.dump([train(i) for i in (11,29,47)],out,indent=2)
    elif sys.argv[1]=='exam':
        frozen=json.loads(model.read_text())
        body=worlds(908721,240)
        result={k:v.tolist() for k,v in body.items() if k in ('hz','grip','kick')}
        for mode in ('passive','local','remote'):
            w=np.array([a['weights'] for a in frozen]) if mode=='remote' else None
            rms,effort,_=evaluate(body,mode,w)
            result[mode]=dict(rms=rms.tolist(),effort=effort.tolist())
        with (folder/'balance-exam-v1.json').open('x') as out:
            json.dump(result,out)
        for mode in ('local','remote'):
            for rms in result[mode]['rms']:
                ratio=np.array(rms)/result['passive']['rms'][0]
                print(mode,'median, wins, thirds, worst',np.median(ratio),sum(ratio<1),
                      [np.median(ratio[s]) for s in np.array_split(body['hz'].argsort(),3)],ratio.max())
    elif sys.argv[1]=='timing':
        body=worlds(908722,240)
        base=evaluate(body,'passive')[0][0]
        ratios={}
        for mode in ('local','rate_sampled','rate_delayed'):
            ratio=evaluate(body,mode)[0][0]/base
            ratios[mode]=ratio.tolist()
            print(mode,np.median(ratio),int(sum(ratio<1)))
        with (folder/'balance-timing-paired-v1.json').open('x') as out:
            json.dump(ratios,out)
    elif sys.argv[1]=='paths':
        print(json.dumps({str(g):{a:investigation(a,g,True) for a in ('wait','rock','move')}
                          for g in (.45,.025)}))
    else:
        raise ValueError('expected train, exam, timing or paths')
