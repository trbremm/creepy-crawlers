"""Analyze one stationary release or isolated pulse per hardware.py JSONL trace."""
import argparse
import json
from pathlib import Path
import numpy as np


def milliseconds(values):
    if not len(values):
        return None
    ms = np.array(values)*1000
    return dict(n=len(ms), median=float(np.median(ms)), p95=float(np.percentile(ms,95)),
                max=float(ms.max()), std=float(ms.std()))


def ringdown(t, y):
    """Fit offset plus exp(-decay*t) times a sine/cosine pair on irregular timestamps."""
    if len(t)<12 or np.ptp(y)<1 or np.ptp(t)<1:
        return None
    t=t-t[0]
    upper=min(8., .45/np.median(np.diff(t)))
    best=None
    for hz in np.arange(max(.5,2/t[-1]),upper,.025):
        angle=2*np.pi*hz*t
        for decay in np.arange(0.,6.1,.2):
            amp=np.exp(-decay*t)
            design=np.column_stack([np.ones_like(t),amp*np.sin(angle),amp*np.cos(angle)])
            coef=np.linalg.lstsq(design,y,rcond=None)[0]
            r2=1-np.sum((y-design@coef)**2)/np.sum((y-y.mean())**2)
            if best is None or r2>best['r2']:
                best=dict(hz=float(hz), decay_per_s=float(decay), r2=float(r2))
    return best if best and best['r2']>=.65 else None


def analyze(events, release=None, axis='pitch'):
    samples=[e for e in events if e['event']=='sample']
    times=np.array([s['host_t'] for s in samples],dtype=float)
    if len(times)<2 or not np.all(np.isfinite(times)) or np.any(np.diff(times)<=0):
        raise ValueError('Need at least two increasing host timestamps')
    t=times-times[0]
    y=np.degrees(np.unwrap(np.radians([s['raw']['attitude'][axis] for s in samples])))
    if not np.all(np.isfinite(y)):
        raise ValueError('Non-finite orientation')
    sent=[c for c in events if c['event']=='command' and c.get('sent')]
    timed=[c for c in sent if c.get('send_t') is not None and c.get('return_t') is not None]
    summary=dict(samples=len(t), axis=axis, intervals_ms=milliseconds(np.diff(t)),
                 receipt_to_sdk_return_ms=milliseconds([c['elapsed'] for c in sent]),
                 sdk_call_ms=milliseconds([c['return_t']-c['send_t'] for c in timed]),
                 release_fit=None, first_motion_bracket_ms=None)
    if release is not None:
        use=t>=release
        summary['release_fit']=ringdown(t[use],y[use])
        if use.any():
            summary['release_rms_deg']=float(np.sqrt(np.mean((y[use]-y[-1])**2)))
    def powered(c):
        a=c['applied']
        return any(a.get(k,0) for k in ('speed','left','right'))
    start=next((c for c in timed if powered(c)),None)
    if start:
        offset=times-start['send_t']
        quiet=y[offset<=0]
        if len(quiet)>=3:
            threshold=max(1.,4*quiet.std())
            candidates=np.flatnonzero((offset>0)&(abs(y-np.median(quiet))>=threshold))
            if candidates.size:
                i=candidates[0]
                summary['first_motion_bracket_ms']=[max(0.,float(offset[i-1]*1000)),float(offset[i]*1000)]
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trace',type=Path)
    parser.add_argument('--release',type=float,help='seconds from first receipt to free release')
    parser.add_argument('--axis',choices=['pitch','roll'],default='pitch')
    args=parser.parse_args()
    rows=[json.loads(line) for line in args.trace.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    print(json.dumps(analyze(rows,args.release,args.axis),indent=2,allow_nan=False))
