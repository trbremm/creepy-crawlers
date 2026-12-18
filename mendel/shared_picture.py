"""One fixed developmental family. No pictures, words or training labels in the genome."""
from . import escher


def write(seed, interleaved=True, background=False):
    if type(seed) is not int or seed not in (11, 29, 47):
        raise ValueError("Unknown founder")
    card = dict(format="reciprocal-picture-v1", founder=escher.contrast(seed),
                shape=[80,80,3,3], slots=[4,3,3], contacts=16, ticks=4, passes=12)
    if interleaved:
        card["interleaved"] = True
    if background:
        card["slots"] = [5,3,3,2]
    return card


def developmental(seed, arm="adaptive"):
    """Inherited rules only. No spatial map, stimulus sequence or target size."""
    if arm not in ("adaptive","small","full","retain","displaced","unprotected"):
        raise ValueError("Invalid school arm")
    return dict(write(seed), format="developing-picture-v1", development=dict(
        span=2, interval=24, divide=.12, quiet=.04, patience=2, protect=.025,
        rate=.24, arm=arm))


def folded(seed, layout="apart", spread="fine"):
    if layout not in ("apart","together") or spread not in ("fine","original"):
        raise ValueError("Invalid picture wiring")
    return dict(write(seed),format="folded-picture-v1",layout=layout,spread=spread)


def grow(card):
    import json
    seed = card["founder"]["seed"]
    if card.get("format")=="folded-picture-v1":
        clean = folded(seed,card["layout"],card["spread"])
    elif card.get("format")=="developing-picture-v1":
        clean = developmental(seed,card["development"]["arm"])
    else:
        clean = write(seed, "interleaved" in card, card.get("slots")==[5,3,3,2])
    if json.dumps(clean,sort_keys=True) != json.dumps(card,sort_keys=True,allow_nan=False):
        raise ValueError("Unvalidated picture genome")
    mesh = escher.grow(clean["founder"])["tissue"]
    if clean.get("spread")=="fine":
        mesh = dict(mesh,lateral=mesh["lateral"]/5)
    return dict(gene=clean, material={k:mesh[k] for k in
                ("axial","lateral","restore","damping","plasticity","fatigue")})
