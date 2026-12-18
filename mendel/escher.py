"""Bounded Escher genomes for paired pens, scene selection and local vision."""
from . import cajal, chomsky, voice


def write(seed=11):
    return dict(chomsky.write(seed), format="escher-v1", capacity=4, alphabet=4, actions=16)


def pigment(seed=11):
    return dict(write(seed),format="escher-pigment-v1",actions=4)


def scenes(seed=11):
    return dict(chomsky.write(seed), format="escher-scenes-v1", capacity=16, alphabet=12, actions=16)


def retina(seed=11):
    cajal.write(seed)
    return dict(format="escher-retina-v1", seed=seed, lattice=voice.write("spark"),
                clock=6, output_ticks=3, actions=5, rate=.12, initial=.01, margin=.25)


def contrast(seed=11):
    return dict(retina(seed),format="escher-contrast-v1",actions=13)


def reader(seed, change):
    """One bounded change to plasticity. No words, actions or weights."""
    allowed = {'rate': (.06, .09, .15, .18), 'margin': (.15, .2, .3, .35)}
    if type(change) is not dict or len(change) != 1:
        raise ValueError('Expected a single change')
    key, value = next(iter(change.items()))
    if type(value) is not float or value not in allowed.get(key, ()):
        raise ValueError('Invalid reader change')
    return dict(contrast(seed), format='escher-reader-v1', **change)


def extension(seed, start, stop):
    """Bound plasticity to a contiguous bank of input contacts."""
    if type(start) is not int or type(stop) is not int or not 0 <= start < stop <= 25:
        raise ValueError('Invalid contact window')
    return dict(contrast(seed),format='escher-extension-v1',window=[start,stop])


def grow(card):
    if card.get("format") == "escher-extension-v1":
        span = card.get('window')
        if type(span) is not list or len(span)!=2:
            raise ValueError('Missing contact window')
        gene = extension(card['seed'],*span)
        if cajal.canonical(card) != cajal.canonical(gene):
            raise ValueError('Invalid extension genome')
        return dict(grow(contrast(card['seed'])),gene=gene)
    if card.get("format") == "escher-reader-v1":
        base = contrast(card["seed"])
        change = {k: card.get(k) for k in ('rate','margin') if card.get(k)!=base[k]}
        gene = reader(card["seed"], change)
        if cajal.canonical(card) != cajal.canonical(gene):
            raise ValueError('Invalid reader genome')
        return dict(grow(base), gene=gene)
    if card.get("format") in ("escher-retina-v1","escher-contrast-v1"):
        writer = contrast if card["format"]=="escher-contrast-v1" else retina
        gene = writer(card["seed"])
        if cajal.canonical(card) != cajal.canonical(gene):
            raise ValueError("Invalid retinal genome")
        return dict(gene=gene, tissue=voice.grow(gene["lattice"])["voice"],
                    receptors=list(range(25)), sites=list(range(100,125)),
                    motors=list(range(gene["actions"])))
    writer = {"escher-scenes-v1": scenes, "escher-pigment-v1": pigment}.get(card.get("format"),write)
    gene = writer(card["seed"])
    if cajal.canonical(card) != cajal.canonical(gene):
        raise ValueError("Invalid Escher genome")
    board = chomsky.grow(chomsky.write(gene["seed"]))
    return dict(board, gene=gene, motors=list(range(gene["actions"])))


def say_back(board):
    if cajal.canonical(grow(board["gene"])) != cajal.canonical(board):
        raise ValueError("Escher growth drift")
    return board["gene"]
