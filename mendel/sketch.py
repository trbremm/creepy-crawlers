"""Fixed anatomy for a sheet of shared pen contacts and a duration readout."""
from . import escher,cajal


def write(seed):
    return dict(format="sketch-v1",retina=escher.retina(seed),width=24,height=18,
                directions=[[1,0],[0,1],[1,1],[1,-1]],pressures=[.4,.8],
                reach=5,horizon=64,gain=.45)


def grow(gene):
    if cajal.canonical(gene)!=cajal.canonical(write(gene["retina"]["seed"])):
        raise ValueError("unapproved sketch genome")
    return dict(gene=gene,organ=escher.grow(gene["retina"]))
