"""Frozen relay map transfer of sensed local joint velocity, paired yaw states."""
import json
from pathlib import Path
import numpy as np
from body_map import BodyMap
from head_spine_probe import state


def trial(seed,density,placement,rate):
    outputs=[]
    for source in ('root','spine'):
        sensor,angles,velocities=state('yaw',rate,source)
        mapping=BodyMap(seed,density,placement,include_joint_velocity=True)
        for _ in range(20): result=mapping.step(angles,sensor,velocities)
        outputs.append(result['spine_upper_yaw_rate'])
    target=rate/4.
    return dict(seed=seed,density=density,placement=placement,rate=rate,root=outputs[0],spine=outputs[1],
                signed_correct=bool((outputs[1]-outputs[0])*rate>0),
                max_error=max(abs(outputs[0]),abs(outputs[1]-target)))


def main():
    rows=[]
    # Fail closed when callers enable channels without providing the rate sense.
    m=BodyMap(include_joint_velocity=True)
    sensor,angles,_=state('yaw',.3,'spine')
    try: m.step(angles,sensor)
    except ValueError: pass
    else: raise AssertionError('missing joint-rate sense was silently accepted')
    for seed in (1,2,3):
        for density in (.5,1.,2.,3.):
            for placement in (11,29,47):
                for rate in (-1.1,-.7,-.3,.3,.7,1.1): rows.append(trial(seed,density,placement,rate))
                print(seed,density,placement,flush=True)
    for density in (.5,1.,2.,3.):
        q=[r for r in rows if r['density']==density]
        print('density',density,'correct sign',sum(r['signed_correct'] for r in q),'/',len(q),
              'max error',max(r['max_error'] for r in q),flush=True)
    out=Path(__file__).parent/'results/proprio_map_20261211.json'
    with out.open('x',encoding='utf-8') as f: json.dump(dict(rows=rows),f,indent=2)

if __name__=='__main__': main()
