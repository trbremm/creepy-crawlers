"""Only the sensory springs of the direction organ vary."""
from random import Random
from . import cajal, escher

KINDS = ('columns','grid','rewired','crossbar','turned')


def write(seed, kind):
    if kind not in KINDS:
        raise ValueError('Unknown connectivity')
    return dict(format='registration-v1', kind=kind, founder=escher.retina(seed))


def grow(card):
    gene = write(card['founder']['seed'],card['kind'])
    if cajal.canonical(gene)!=cajal.canonical(card):
        raise ValueError('Invalid registration genome')
    board = escher.grow(gene['founder'])
    mesh = board['tissue']
    edges = [e for e in mesh['edges'] if e[2]]
    kind = gene['kind']
    if kind=='grid':
        edges = mesh['edges']
    elif kind=='turned':
        edges = [[a,124-b%25 if middle else b,axis,middle]
                 for a,b,axis,middle in mesh['edges']]
    elif kind=='rewired':
        # Permute only sites of equal lateral degree. Same map on every slice.
        rng = Random(197)
        perm = {}
        for degree in (2,3,4):
            group = [i for i in range(25) if 4-(i%5 in (0,4))-(i//5 in (0,4))==degree]
            perm.update(zip(group,rng.sample(group,len(group))))
        def target(i):
            return 25*(i//25)+perm[i%25]
        edges += [[target(a),target(b),0,0] for a,b,axis,_ in mesh['edges'] if not axis]
    elif kind=='crossbar':
        edges += [[25*z+i,25*z+j,0,0] for z in range(7) for i in range(25)
                  for j in range(i+1,25) if i%5==j%5 or i//5==j//5]
    return dict(board,sensory=dict(mesh,edges=edges))
