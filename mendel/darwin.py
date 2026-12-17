"""Darwin's bounded developmental card and simulated branch inheritance."""
from . import scholar, cajal, voice


def write(seed=11):
    return dict(scholar.write(seed), format="darwin-fork-v1", exploration=.24,
                probe_rate=.05, verdict_rate=.14)


def grow(card):
    gene = write(card["seed"])
    if cajal.canonical(card) != cajal.canonical(gene):
        raise ValueError("Invalid Darwin genome")
    # At most one of three sockets can hold a returned pair of binary readings.
    centres = []
    for target in range(2):
        for before in range(4):
            for slot in range(13):
                held = [0]*3
                if slot:
                    held[(slot-1)//4] = 1+(slot-1)%4
                centres.append(held+[target, before])
    receptors = [0, 4, 20, 24, 12]
    return dict(gene=gene, tissue=voice.grow(gene["lattice"])["voice"],
                receptors=receptors, sites=[100+i for i in receptors],
                motors=list(range(0, 14, 2)), probes=3, centres=centres)


def develop(recipe, mirror, flip=None):
    """Disconnected B recruits a shared feed. Either conducting end feeds both."""
    mask = scholar.fork(recipe, mirror, flip)
    return mask & 2 if mask & 2 and mask & 5 != 5 else mask


def specimen(left, right, seam, mirror):
    recipe = scholar.inherit(left, right, seam)
    masks = [develop(recipe, mirror)]
    for j in range(3):
        copy = recipe ^ (1 << j)
        masks.append(develop(recipe, mirror, j))
        if develop(copy, mirror, j) != masks[0] or develop(copy, mirror) != masks[-1]:
            raise ValueError("Copy or rollback drift")
    return masks
