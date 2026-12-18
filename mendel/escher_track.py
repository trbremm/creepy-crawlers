"""Bounded geometry only. No exemplars, paths or movement labels."""
from . import cajal, escher, shared_picture


def write(seed, depth=3, lateral=True, ticks=4):
    if (depth,lateral,ticks) != (3,True,4):
        if depth not in (3,5) or type(lateral)!=bool or ticks!=6:
            raise ValueError("Unknown tracking comparison")
        return dict(write(seed),depth=depth,lateral=lateral,ticks=ticks)
    return dict(format='escher-track-v1', picture=shared_picture.developmental(seed),
                motion=escher.contrast(seed), radius=6, ticks=4, floor=.55, contrast=.12, repeats=24)


def grow(card):
    depth = card.get('depth',3)
    lateral = card.get('lateral',True)
    clean = write(card['motion']['seed'],depth,lateral,card['ticks'])
    if cajal.canonical(clean)!=cajal.canonical(card):
        raise ValueError('Unvalidated tracking genome')
    n = 2*clean['radius']+1
    picture = shared_picture.grow(clean['picture'])
    edges = []
    for i in range(depth*n*n):
        for axis,stride in enumerate((1,n,n*n)):
            if not lateral and axis!=2:
                continue
            width = depth if axis==2 else n
            if (i//stride) % width < width-1:
                edges.append([i,i+stride,int(axis==2),int(axis==2 and i<n*n)])
    sheet = dict(picture['material'],shape=[n,n,depth],substeps=clean['ticks'],edges=edges,ports=[])
    return dict(gene=clean,sheet=sheet,picture=picture,motion=escher.grow(clean['motion']))
