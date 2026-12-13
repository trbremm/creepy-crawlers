"""Three spatial addresses in one diffusing scalar field. Run from repo root."""
import itertools
import json
from pathlib import Path
import numpy as np

SOURCES = [(4,0,0), (0,4,0), (0,0,4)]
TAPS = [(2,0,0), (0,2,0), (0,0,2)]


def index(p):
    return tuple(8 + v for v in p)


def simulate(sources, pulses):
    """Repeat one four-tick word per source. Return the final four snapshots."""
    drive = np.zeros((4,17,17,17))
    for p, word in zip(sources, pulses, strict=True):
        drive[(slice(None),) + index(p)] += word
    f = np.zeros_like(drive[0])
    out = []
    for t in range(100):
        neighbors = sum(np.roll(f, d, a) for a in range(3) for d in (-1,1))
        f = .92 * (.5*f + neighbors/12) + drive[t%4]
        if t >= 96:
            out.append(f)
    return np.array(out)


def trace(field, plus, minus=None):
    v = field[(slice(None),) + index(plus)]
    return v if minus is None else v - field[(slice(None),) + index(minus)]


def phase(v):
    return complex(v[0]-v[2], v[1]-v[3])


def read(field, plus, minus):
    return phase(trace(field, plus, minus))


def decode(z, reference):
    if abs(z) < 1e-12:
        return None
    return int(np.rint(np.angle(z/reference)*2/np.pi)) % 4


def flip(p):
    return tuple(-v for v in p)


if __name__ == "__main__":
    from functools import lru_cache

    @lru_cache(None)
    def solo(p, k):
        return simulate([p], [np.eye(4)[k]])

    x, y, z = SOURCES
    a = TAPS[0]
    ref = read(solo(x,0), a, flip(a))
    single = phase(trace(solo(x,0), a))
    words = list(itertools.product(range(4), repeat=3))
    rows = []
    delta = 0.
    for w in words:
        field = simulate(SOURCES, np.eye(4)[list(w)])
        answers, reversed_pair, one = [], [], []
        for p, source, k in zip(TAPS, SOURCES, w):
            v = trace(field,p,flip(p))
            delta = max(delta, float(max(abs(v-trace(solo(source,k),p,flip(p))))))
            answers.append(decode(phase(v),ref))
            reversed_pair.append(decode(read(field,flip(p),p),ref))
            one.append(decode(phase(trace(field,p)),single))
        rows.append(dict(word=w, read=answers, reverse=reversed_pair, single=one))
    def score(key, shift=0):
        return sum(r[key][i]==(k+shift)%4 for r in rows for i,k in enumerate(r["word"]))
    main = dict(correct=score("read"), reversed_plus_two=score("reverse",2),
                one_contact=score("single"), frozen_x=sum(r["read"][0]==k for r in rows for k in r["word"]),
                max_trace_error=delta, amplitude=abs(ref))
    print(main)
    tests = []
    # Superpose independent source responses for the displacement controls.
    for b,p in [(y,a), ((1,4,0),a), ((-1,4,0),a), ((1,3,0),a),
                ((2,2,0),a), ((2,2,0),(2,-2,0)), ((3,1,0),a), (x,a)]:
        def tap(s,k):
            return read(solo(s,k),p,flip(p))
        local = tap(x,0)
        values = [tap(x,i)+tap(b,j)+tap(z,k) for i,j,k in words]
        def hits(cal):
            return sum(decode(v,cal)==w[0] for v,w in zip(values,words))
        leak = tap(b,0)/local
        result = dict(y=b,probe=p,lag_deg=float(np.angle(local/ref,deg=True)),
                      leakage=[leak.real,leak.imag],ratio=abs(leak),
                      frozen=hits(ref), calibrated=hits(local))
        print(result)
        tests.append(dict(**result, phasors=[[v.real,v.imag] for v in values]))
    path = Path(__file__).parent / "results" / "rotate_recall.json"
    path.write_text(json.dumps(dict(main=main,rows=rows,controls=tests), indent=2)+"\n")

    # Keep X fixed. Increase Y and Z independently of their phase.
    loud = []
    for gain in (1,10,100,1000,10000):
        trials = []
        for w in words:
            fx, fy, fz = (solo(s,k) for s,k in zip(SOURCES,w))
            field = fx + gain*(fy+fz)
            def observe(f):
                return [decode(phase(trace(f,a)),single), decode(read(f,a,flip(a)),ref)]
            trials.append(observe(field))
        scores = [sum(t[i]==w[0] for t,w in zip(trials,words)) for i in range(2)]
        print(gain, scores)
        loud.append(dict(gain=gain, single=scores[0], paired=scores[1], trials=trials))
        if scores[0] < len(words):
            for w,t in zip(words,trials):
                drive = np.eye(4)[list(w)] * np.array([1,gain,gain])[:,None]
                assert observe(simulate(SOURCES, drive)) == t
            break
    path.with_name("rotate_loud.json").write_text(json.dumps(loud,indent=2)+"\n")
