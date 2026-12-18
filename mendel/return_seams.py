"""Inherited material and contact economics. No task sequences or fitted contacts."""
import json
from . import voice


def write(seed=11, switched=False):
    if type(seed) is not int or seed not in (11,29,47):
        raise ValueError("unrecognized founder")
    if type(switched) is not bool:
        raise ValueError("invalid receptor")
    gene = dict(format="return-seams-v1", founder=voice.write("spark"), seed=seed,
                shape=[3,3,3,3], steps=2, dwell=4, ridge=1e-7,
                rate=.0001, interval=96, ports=3)
    if switched:
        gene["switch"] = True
    return gene


def strain(seed=11, sensitive=True):
    if type(sensitive) is not bool:
        raise ValueError("invalid strain receptor")
    return dict(write(seed), strain=dict(on=.12, off=.045, request=.06 if sensitive else .12))


def grow(gene):
    import random
    clean = write(gene["seed"],gene.get("switch",False))
    if "strain" in gene:
        clean = strain(gene["seed"],gene["strain"]["request"] == .06)
    # JS JSON serializes Voice fatigue 6.0 as 6. Canonicalize only that field.
    if type(gene["founder"]["fatigue"]) is int:
        gene = dict(gene,founder=dict(gene["founder"],fatigue=float(gene["founder"]["fatigue"])))
    if json.dumps(clean,sort_keys=True)!=json.dumps(gene,sort_keys=True,allow_nan=False):
        raise ValueError("unvalidated return genome")
    material = voice.grow(clean["founder"])["voice"]
    size = 3**4
    edges = []
    for i in range(size):
        for axis in range(4):
            stride = 3**axis
            if (i//stride)%3<2:
                edges.append([i,i+stride,int(axis==3),int(axis==3 and i//stride==0)])
    # Voice stores a flat vector. Explicit edges give four independent axes.
    brain = dict(material,shape=[3,3,9],edges=edges,ports=[],substeps=clean["steps"],
                 inputs=random.Random(clean["seed"]).sample(range(size),8),
                 fatigue=0,plasticity=0)
    if "strain" in clean:
        brain.update(strain=clean["strain"])
    motor = dict(material,substeps=2,ports=[])
    return dict(gene=clean,brain=brain,motor=motor)
