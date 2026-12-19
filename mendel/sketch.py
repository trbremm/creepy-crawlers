"""Fixed anatomy for a sheet of shared pen contacts and a duration readout."""
from . import escher,cajal


def write(seed):
    return dict(format="sketch-v1",retina=escher.retina(seed),width=24,height=18,
                directions=[[1,0],[0,1],[1,1],[1,-1]],pressures=[.4,.8],
                reach=5,horizon=64,gain=.45)


def space(seed):
    # Contrast exponent and nearby ink suppression. No target locations.
    return dict(write(seed),format="sketch-space-v1",
                gains=[[1,0],[1,.2],[.4,0],[.4,.2],[.05,0],[.05,.2]])


def grow(gene):
    writer=space if gene.get("format")=="sketch-space-v1" else write
    if cajal.canonical(gene)!=cajal.canonical(writer(gene["retina"]["seed"])):
        raise ValueError("unapproved sketch genome")
    return dict(gene=gene,organ=escher.grow(gene["retina"]))
