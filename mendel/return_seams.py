"""Inherited material and contact economics. No task sequences or fitted contacts."""
import json
from . import voice


def write(seed=11, switched=False):
    if type(seed) is not int or seed not in (11,29,47,101,103,107):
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


def mixed(seed=11, receptor="strain", projection="bits"):
    """Practice on both lengths. Sample count is a clock, never a response input."""
    if receptor not in ("strain","silent","switch","second","hybrid","passive","quiet","deaf","quiet_hybrid","deaf_hybrid") or projection not in ("bits","same","legacy","spread"):
        raise ValueError("unknown mixed school")
    base = write(seed,True) if receptor=="switch" else strain(seed,receptor=="strain")
    if receptor=="second":
        base=write(seed,True)
    if receptor in ("hybrid","passive"):
        base=dict(strain(seed,receptor=="hybrid"),switch=True)
    if receptor in ("quiet","deaf","quiet_hybrid","deaf_hybrid"):
        base=dict(write(seed,receptor.endswith("_hybrid")),
                  strain=dict(on=.45,off=.025,request=.03 if receptor.startswith("quiet") else .45))
    return dict(base, interval=960, mixed=dict(receptor=receptor,projection=projection))


def memory(seed=11, arm="varied"):
    """Conductance levels count the central neutral value."""
    if arm not in ("varied","uniform","ternary","grid","coarse"):
        raise ValueError("invalid contact bank")
    return dict(write(seed),steps=1,contact=dict(arm=arm,probe=1,
                resolution={"ternary":1,"coarse":15}.get(arm,127)))


def reread(seed, bank="nine"):
    """Three parallel motor triples share one non-writing probe."""
    if bank not in ("grid", "nine"):
        raise ValueError("unknown retention schedule")
    return dict(memory(seed, "grid"), parallel=bank, ports=9, interval=192)


def selective(seed):
    """Repeat one three-event contact tile, with a single three-port motor."""
    return dict(memory(seed, "grid"), strip=dict(width=3, strides=[0,1,2],
                rail=dict(axial=1, lateral=0, restore=0, damping=1, substeps=1,
                          fatigue=0, plasticity=0, coupling=1)))


def associative(seed, basis="full"):
    if basis not in ("full","linear","even"):
        raise ValueError("unknown coupling")
    return dict(selective(seed), association=dict(basis=basis, cues=["K","M","P","R"]))


def seebug(seed, mirror=True, rate=.04, bounded=False):
    """No trained cue, target or initial choice in the developmental description."""
    if type(mirror) is not bool or rate not in (.04,.16):
        raise ValueError("invalid tactile organ")
    if type(bounded) is not bool:
        raise ValueError("invalid budget")
    gene = dict(associative(seed,"even"), association=dict(basis="even",cues=["K","M"]),
                insect=dict(kind="A",segments=4,plasticity=rate,gain=.75,mirror=mirror))
    if bounded:
        gene["insect"]["budget"]=1
    return gene


def learned(seed, school=False, context=None, priced=False):
    """Two possible strengths and a local memory of outcomes. No rule weights."""
    if type(school) is not bool:
        raise ValueError("invalid school flag")
    spec = dict(school=school, span=4, horizon=24, limit=1)
    if context is not None:
        if context not in ("size", "confidence", "trend"):
            raise ValueError("unknown local context")
        spec["context"] = context
    if priced:
        if school or context not in ("trend", "confidence") or priced is not True:
            raise ValueError("invalid intervention cost")
        spec["cost"] = 1
    return dict(seebug(seed), regulation_school=spec)


def familiarity(seed, mode="use", graded=False):
    """Keep local feature probes separate from the recall output."""
    if mode not in ("collect", "pair", "use", "cut"):
        raise ValueError("unknown familiarity treatment")
    check = dict(mode=mode, capacity=12)
    if graded:
        check["graded"] = True
    return dict(learned(seed, school=mode=="pair", context="trend", priced=mode!="pair"),
                familiarity=check)


def inquiry(seed, mode="learn"):
    """Local paired challenges. No feature or desired answer in the gene."""
    if mode not in ("learn", "observe", "guard", "probe", "search", "scout", "renew", "confirm"):
        raise ValueError("invalid inquiry mode")
    return dict(familiarity(seed), inquiry=dict(mode=mode, confidence=.9, span=3, capacity=16))


def recovery(seed, mode="adaptive"):
    """Local error field and hysteresis. No cue identity, date or action table."""
    if mode not in ("adaptive","severed","yoked","latched","calibrate","pilot"):
        raise ValueError("unknown recovery treatment")
    return dict(seebug(seed), recovery=dict(mode=mode,retention=.97,margin=.04,
                                            high=2.5,low=.5,limit=1))


def grow(gene):
    import random
    clean = write(gene["seed"],gene.get("switch",False))
    if "strain" in gene:
        clean = strain(gene["seed"],gene["strain"]["request"] == .06)
    if "mixed" in gene:
        clean = mixed(gene["seed"],**gene["mixed"])
    if "contact" in gene:
        clean = memory(gene["seed"],gene["contact"]["arm"])
    if "parallel" in gene:
        clean = reread(gene["seed"],gene["parallel"])
    if "strip" in gene:
        clean = selective(gene["seed"])
    if "association" in gene:
        clean = associative(gene["seed"],gene["association"]["basis"])
    if 'insect' in gene:
        clean = seebug(gene['seed'],gene['insect']['mirror'],gene['insect']['plasticity'],'budget' in gene['insect'])
    if 'recovery' in gene:
        clean = recovery(gene['seed'],gene['recovery']['mode'])
    if 'regulation_school' in gene:
        clean = learned(gene["seed"],gene["regulation_school"]["school"],
                        gene["regulation_school"].get("context"), "cost" in gene["regulation_school"])
    if "familiarity" in gene:
        clean = familiarity(gene["seed"], gene["familiarity"]["mode"], "graded" in gene["familiarity"])
    if "inquiry" in gene:
        clean = inquiry(gene["seed"],gene["inquiry"]["mode"])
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
    spec=clean.get("mixed",{})
    if spec.get("receptor") in ("second","hybrid","passive","quiet_hybrid","deaf_hybrid"):
        brain["second"]=True
        for edge in edges:
            edge.append(int(edge[2] and not edge[3]))
    if spec.get("projection")=="spread":
        rng=random.Random(clean["seed"]+4000)
        brain["spread"]=[[i,rng.choice([-1,1])] for i in rng.sample(range(size),size)]
    if "contact" in clean:
        rng=random.Random(clean["seed"]+4000)
        brain["face"]=[[i,rng.choice([-1,1])] for i in rng.sample(range(27),27)]
        brain["rates"]=[[.5,.5] if clean["contact"]["arm"]=="uniform" else
                        [rng.uniform(.04,.94),rng.uniform(.08,.98)] for _ in range(27)]
        brain["precision"]=clean["contact"]["resolution"]
        if clean["contact"]["arm"] in ("grid","coarse"):
            rates=(.1,.5,.9)
            for j,(i,_) in enumerate(brain["face"]):
                brain["rates"][i]=[rates[j//9],rates[(j//3)%3]]
        if clean.get("parallel") == "nine" or "strip" in clean:
            for j,(i,_) in enumerate(brain["face"]):
                brain["rates"][i][0]=(j//3+1)/10
        for e in edges:
            e[3]=e[2]  # both sides of the central plane
    motor = dict(material,substeps=2,ports=[])
    return dict(gene=clean,brain=brain,motor=motor)
