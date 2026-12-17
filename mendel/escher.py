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


def grow(card):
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
