"""Frozen #139 joins. Run python -B -m transformer_shelf.socket_probe."""
from itertools import permutations, product
from pathlib import Path
import json
import numpy as np

P = np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])
def frame(keys, sign=1):
    x,y = P[list(keys)]
    return np.column_stack((x,y,sign*np.cross(x,y)))

def join(left,right,sign=1):
    rotation = frame(right,sign) @ np.linalg.inv(frame(left))
    assert np.allclose(rotation.T @ rotation,np.eye(3))
    scores = (P @ rotation.T) @ P.T
    assert np.allclose(scores.max(1),3)
    return tuple(map(int,scores.argmax(1)))

def check(a,b,mapping):
    all_hits = unseen = total = 0
    for x,f,g in product(range(4,8),range(3),range(3)):
        s = a['u'][a['w'][x]][f]
        answer = b['r'][b['u'][mapping[s]][g]]
        z = x ^ (4>>f) ^ (4>>g)
        bits = [z>>i & 1 for i in (2,1,0)]
        hits = sum(v == bits[i]^bits[j] for v,(i,j) in zip(answer,[(0,1),(0,2),(1,2)]))
        all_hits += hits
        if s not in a['w'][:2]:
            unseen += hits
            total += 3
    return [all_hits,unseen,total]

if __name__ == '__main__':
    d = Path(__file__).parent/'dialect139'
    teams = json.loads((d/'report.json').read_text())['teams']
    straight = tuple(range(4))
    square = [tuple((i+k*j)%4 for j in straight) for i in straight for k in (1,-1)]
    out = {}
    for i,j in [(29,47),(47,29)]:
        a,b = [teams[f'stage{k}'] for k in (i,j)]
        l,r = a['w'][:2],b['w'][:2]
        aligned = join(l,r)
        back = join(r,l)
        twice = tuple(back[t] for t in aligned)
        assert twice == straight
        even = [p for p in permutations(straight) if [p[k] for k in l]==r
                and sum(x>y for k,x in enumerate(p) for y in p[k+1:])%2==0]
        assert even == [aligned]
        out[i] = dict(anchors=[l,r],mapping=aligned,straight=check(a,b,straight),
                      one=check(a,b,aligned),opposite=check(a,b,join(l,r,-1)),
                      roundtrip=check(a,a,twice),square_best=max(check(a,b,p)[0] for p in square),
                      arbitrary_renamings=sum(join(l,[p[k] for k in l])==p for p in permutations(straight)))
    print(out)
    (d/'sockets.json').write_text(json.dumps(out,indent=2))
