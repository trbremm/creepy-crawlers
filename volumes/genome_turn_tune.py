"""Run python -m volumes.genome_turn_tune [--replay]. All rates are radians/tick."""
import json
import sys
from pathlib import Path
import numpy as np
from .genome_orient import Gene, grow

PATH = Path(__file__).parent / "results" / "genome_turn_tune.json"
MID = np.pi/2
WARM, END = 128, 320
# stem and reach, initial dial, contrast and lag drives for each actuator
LOW = np.array([1, 1, 1.15, -1.5, -1., -.2, -1.])
HIGH = np.array([5, 3, 2., 1.5, 1., .2, 1.])


def develop(genes):
    cells = [grow(Gene(round(g[0]), round(g[1]))) for g in genes]
    return np.array([c.tips for c in cells], dtype=float)


def worlds(seed, n, test=False):
    rng = np.random.default_rng(seed)
    if test:
        # Four continuations share an identical prefix including phase.
        angle, rate, phase = [np.repeat(v, 4) for v in (
            rng.uniform(.65, 1.8, n), rng.uniform(.22, .47, n),
            rng.uniform(0, 2*np.pi, n))]
        angle *= np.tile([1,1,-1,-1], n)
        rate *= np.tile([1,-1,1,-1], n)
        return np.zeros_like(angle), angle, np.full_like(rate,MID), MID+rate, phase
    return (rng.uniform(-1.6,1.6,n), rng.uniform(-2,2,n),
            rng.uniform(1.1,2.04,n), rng.uniform(1.1,2.04,n), rng.uniform(0,2*np.pi,n))


def run(genes, world, mode='live', record=False, tape=None, *, end=END, samples=None, uncouple=False):
    """Vectorize across genomes and trials. Only two samples enter the controller."""
    a,b,w,v,phase = world
    phase = phase.copy()
    tips = develop(genes)
    x,y = tips[:,None,:,0],tips[:,None,:,1]
    shape = (len(genes),len(a))
    h = np.zeros(shape)
    f = h + genes[:,2,None]
    z = np.zeros(shape+(2,),complex)
    gains = genes[:,3:].T[:,:,None]
    reward = np.zeros(shape)
    rows = []
    for t in range(end):
        after = t >= WARM
        bearing, pace = (b,v) if after else (a,w)
        if mode == 'kick':
            bearing, pace = a,w
            if t == WARM:
                h -= b
                f -= v-MID
        # The environment sees absolute angles. The ear gets samples only.
        dx = 6*np.cos(bearing-h)[...,None]-x
        dy = 6*np.sin(bearing-h)[...,None]-y
        amp = 12/(12+dx*dx+dy*dy)
        if after and mode == 'gain':
            amp *= .6
        if after and mode == 'swap':
            amp = amp[...,::-1]
        heard = amp*np.cos(phase)[:,None]
        if after and samples is not None:
            heard = samples[t,:,:,4:6]
        # Two leaky rotating components, as in the four-tick reader with a variable dial.
        predicted = z*np.exp(1j*f[...,None])
        z = .85*predicted + .15*heard
        envelope = abs(z)
        contrast = envelope[...,0]-envelope[...,1]
        # Oriented area between predicted state and the new real input.
        lag = (-predicted.imag*heard).mean(axis=-1)
        cross = 0 if after and uncouple else 1
        turn = .18*np.tanh(gains[0]*contrast+cross*gains[1]*lag)
        dial = .12*np.tanh(cross*gains[2]*contrast+gains[3]*lag)
        if after:
            if mode in ('fixed','still'):
                turn = np.zeros_like(h)
            if mode in ('fixed','deaf'):
                dial = np.zeros_like(f)
            if tape is not None:
                turn, dial = tape[t,:, :, 2], tape[t,:, :, 3]
        if record:
            rows.append(np.stack([h,f,turn,dial,*np.moveaxis(heard,-1,0),
                                  z.real.mean(-1),z.imag.mean(-1),
                                  np.cos(phase)+np.zeros(shape),bearing-h,pace-f],axis=-1))
        reward += envelope.mean(-1)
        h = h+turn
        f = np.clip(f+dial,.8,2.35)
        phase += pace
    assert np.isfinite(reward).all()
    return np.stack(rows) if record else reward.mean(-1)/end


def evolve(seed):
    rng = np.random.default_rng(seed)
    pop = rng.uniform(LOW,HIGH,(32,len(LOW)))
    curve = []
    for i in range(21):
        scores = run(pop,worlds(100*seed+i,12))
        elite = pop[np.argsort(-scores)[:6]]
        if i == 0:
            founder = elite[0].copy()
        curve.append(float(scores.max()))
        children = elite[rng.integers(6,size=26)]
        steps = rng.normal(size=children.shape)*(HIGH-LOW)*.12
        children = np.clip(children+steps*(rng.random(children.shape)<.4),LOW,HIGH)
        pop = np.vstack([elite,children])
    return dict(seed=seed, founder=founder.tolist(), winner=elite[0].tolist(), curve=curve)


def metrics(rows):
    tail = rows[-32:]
    angle = abs(np.angle(np.exp(1j*tail[...,9])))
    rate = abs(tail[...,10])
    aimed = (angle<np.pi/12).all(0)
    tuned = (rate<.08).all(0)
    # Estimate the output at the source rate and the raw incident RMS separately.
    freq = tail[...,1]+tail[...,10]
    basis = np.exp(-1j*np.cumsum(freq,axis=0))
    coherent = abs(((tail[...,6]+1j*tail[...,7])*basis).mean(0))
    raw = np.sqrt((tail[...,4:6]**2).mean(axis=(0,3)))
    return [dict(aim=int(aimed[i].sum()), tune=int(tuned[i].sum()),
                 both=int((aimed[i]&tuned[i]).sum()), coherent=float(coherent[i].mean()),
                 raw=float(raw[i].mean()), angle=float(np.degrees(angle[:,i]).mean()),
                 rate=float(rate[:,i].mean())) for i in range(len(aimed))]


def test(lines):
    genes = np.array([l['winner'] for l in lines])
    founders = np.array([l['founder'] for l in lines])
    world = worlds(670067,32,True)
    a,b,w,v,phase = world
    steady = run(genes,(a,a,w,w,phase),record=True)
    live = run(genes,world,record=True)
    replay = run(genes,world,record=True,tape=steady)
    assert np.array_equal(live[:WARM],replay[:WARM])
    assert np.array_equal(live[:WARM,:,::4],live[:WARM,:,3::4])
    print("first future, live and replay",metrics(live[:,:,:1]),metrics(replay[:,:,:1]),flush=True)
    results = dict(live=metrics(live),replay=metrics(replay),
                   founder=metrics(run(founders,world,record=True)))
    for mode in ('still','deaf','fixed','swap','gain','kick'):
        results[mode] = metrics(run(genes,world,mode,True))
    # Columns for the first four futures of each seed, sampled before each action.
    trace = live[[127,128,129,135,143,159,191,223,287,319],:,:4]
    return dict(results=results,trace=trace.tolist(),tips=develop(genes).tolist(),
                trials=[v.tolist() for v in world])


if __name__ == '__main__':
    replay = '--replay' in sys.argv
    lines = json.loads(PATH.read_text())['lines'] if replay else [evolve(s) for s in (11,29,47)]
    data = dict(lines=lines,**test(lines))
    if replay:
        assert data == json.loads(PATH.read_text())
    else:
        PATH.write_text(json.dumps(data,allow_nan=False)+'\n')
    for key, rows in data['results'].items():
        print(key,[(r['aim'],r['tune'],r['both'],round(r['raw'],3),round(r['coherent'],3)) for r in rows])
