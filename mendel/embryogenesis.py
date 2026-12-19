"""An isotropic pressure medium. No paired addresses, midline or hidden controller."""
import random
from itertools import product


def write(territory=False):
    return dict(seam=.12 if territory else 1.,format='embryogenesis-1',side=8,founders=32,births=4,period=4,
                budget=384,substeps=3,transport=.47,leak=.975,spin=.33,
                detune=.065,adapt=.025,slow=.11,drive=.17,
                inputs='ax ay az gx gy gz yaw pitch roll vx vy px py ux uy r g b R G B'.split(),
                outputs='x y red green blue rearR rearG rearB pixel contrast phase'.split())


def grow(card,seed,origin='outside'):
    if card not in (write(),write(True)) or type(seed)!=int or origin not in ('outside','inside','uniform'):
        raise ValueError('invalid development request')
    rng=random.Random(seed)
    n=card['side']
    xyz=list(product(range(n),repeat=3))
    depth=[min(min(p),n-1-max(p)) for p in xyz]
    ports=rng.sample([i for i,d in enumerate(depth) if not d],32)
    rest=[i for i in range(len(xyz)) if i not in ports]
    rng.shuffle(rest)
    if origin!='uniform':
        rest.sort(key=depth.__getitem__,reverse=origin=='inside')
    neighbors=[[i+sign*n**(2-k) for k,v in enumerate(p) for sign in (-1,1)
                if 0<=v+sign<n] for i,p in enumerate(xyz)]
    return dict(card,xyz=xyz,neighbors=neighbors,ports=ports,
                founders=rest[:card['founders']],omega=[
                    card['spin']+rng.uniform(-1,1)*card['detune'] for _ in xyz],
                angle=[rng.uniform(-3.14159,3.14159) for _ in xyz],
                tie=[rng.random() for _ in xyz])
