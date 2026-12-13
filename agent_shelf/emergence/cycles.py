"""Check whether the two histories settle into opposite phases under zeros."""
import json
from math import factorial
import numpy as np
from .bridges import endpoints
from .paths import HERE, models

EPS = 1e-12
RADIUS = 1e-6


def squash(x):
    assert max(abs(x))<=16
    u = x/64
    sh = sum(u**j/factorial(j) for j in range(1,16,2))
    ch = sum(u**j/factorial(j) for j in range(0,15,2))
    y = sh/ch
    for _ in range(6):
        y = 2*y/(1+y*y)
    return y


def block(w,b,x,r):
    # Absolute state deviation d and error E around signed derivative product P.
    p = np.eye(len(x))
    err = np.zeros_like(p)
    d = np.full_like(x,r)
    residual = np.zeros_like(x)
    for _ in range(6):
        x = squash(w@x+b)
        pre = abs(w)@d+EPS
        # tanh is 1-Lipschitz. Its derivative varies by at most 2*pre.
        slope = (1-x*x)[:,None]
        variation = 2*pre[:,None]+4*EPS
        z = w@p
        err = variation*abs(z)+(abs(slope)+variation)*(abs(w)@err)+1e-9
        p = slope*z
        d = np.minimum(pre,(abs(slope[:,0])+variation[:,0])*pre)+EPS
        residual = abs(w)@residual+EPS
    q = float(np.max((abs(p)+err).sum(axis=1)))+1e-9
    return x,q,float(residual.max())+EPS


def verify(net):
    pair = endpoints(net)["00"].double().numpy()
    w = net.weights().double().numpy()
    b = (net.bias.double()-net.drive.double()).numpy()
    assert abs(w).sum(1).max()<10 and max(abs(b))<4
    centers = pair.copy()
    for _ in range(128):
        centers = np.tanh(centers@w.T+b)
    results = []
    for i,c in enumerate(centers):
        other = centers[1-i]
        end,q,residual = block(w,b,c,RADIUS)
        shift = float(max(abs(end-c)))+residual+EPS
        assert shift+q*RADIUS < RADIUS
        # Unique fixed point of the six-step return lies within this distance.
        error = shift/(1-q)+EPS
        flip = float(max(abs(squash(w@c+b)-other)))+10*error+EPS
        assert flip<RADIUS and max(abs(other-c))>2*RADIUS
        x,r = pair[i],0.
        for t in range(6,121,6):
            x,gain,rem = block(w,b,x,r)
            r = gain*r+rem+EPS
            if max(abs(x-c))+r+EPS<RADIUS:
                break
        assert max(abs(x-c))+r+EPS<RADIUS
        results.append(dict(contraction=q,shift=shift,partner_error=flip,entry=t))
    return dict(gap=float(np.linalg.norm(centers[0]-centers[1])),boxes=results)


if __name__=="__main__":
    data = {s:verify(net) for s,net in models()}
    print(data)
    (HERE/"cycles.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
