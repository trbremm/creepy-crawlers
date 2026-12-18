"""Offline transfer probe. Inputs represent normalized, synthetic turn rates."""
import numpy as np
from mendel import chorus
from volumes.chorus_choice import compile_cloud, school, sense, motor

DELAYS=(4,22)
PAIRS=64


def probe(net,seed,ports):
    rng=np.random.default_rng([seed,2131])
    # Matched pairs share noise, history and subsequent samples. Group 0 is
    # the original binary domain. Group 1 sees a graded two-sample turn
    # followed by quiet. Group 2 receives equal and opposite translation.
    x=np.zeros((3,PAIRS,2,len(net['inp'])))
    direction=np.array([-1.,1.])
    strength=rng.uniform(.25,1.,(PAIRS,1))
    scores=[]
    for t in range(-48,max(DELAYS)+1):
        inputs=np.zeros((3,PAIRS,2))
        inputs[0]=rng.choice([-1.,1.],(PAIRS,1))
        if t==0:
            inputs[0]=direction
        if t in (-1,0):
            inputs[1:]=strength*direction
        velocity=np.zeros_like(inputs)
        velocity[2]=-.6*inputs[2]
        noise=rng.standard_normal((PAIRS,1,x.shape[-1]))
        x=sense(net,x,inputs,velocity,noise)
        np.testing.assert_array_equal(x[2,:,0],x[2,:,1])
        if t in DELAYS:
            port=ports[:,DELAYS.index(t)]
            _,output=motor(x,port)
            assert np.isfinite(output).all()
            # Both twins must be correct, not just ordered around a bias.
            scores.append(np.all(output*direction>0,axis=-1).sum(axis=1).tolist())
    return scores


def main():
    for seed in (71,72,73):
        board=chorus.grow(chorus.write(points=600,seed=seed,arms=['fixed']))
        for arm in ('arrow','flat_thin','arrow_wide'):
            net=compile_cloud(board,arm)
            ports=school(net,seed,DELAYS)
            print(seed,arm,probe(net,seed,ports),flush=True)


if __name__=='__main__':
    main()
