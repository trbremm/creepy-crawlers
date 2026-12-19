"""Run python -B -m ouroboros.reflex. Synthetic text, revealed outcomes, no live writes."""
import json
import random
import subprocess
from collections import defaultdict
from itertools import product
from statistics import mean

from mendel import ouro_reflex
from pandora.eat import ROOT, SEEDS

MODS = "never also still always".split()
VERBS = "contains holds carries covers".split()
WORDS = MODS + VERBS + "includes stores dax bep lun tor vim nal pel zan but rue sol kip tam".split()


def worker(board, jobs):
    paths = ["ouroboros/reflex.mjs", "volumes/ouro_reflex.mjs",
             "volumes/voice.mjs", "volumes/ouro_temporal.mjs"]
    return json.loads(subprocess.check_output(
        ["node", "--permission", *["--allow-fs-read="+p for p in paths], paths[0]],
        input=json.dumps(dict(board=board, jobs=jobs), allow_nan=False).encode(),
        cwd=ROOT, timeout=120))


def study(seed):
    board = ouro_reflex.grow(ouro_reflex.write())
    rng = random.Random(seed)
    addr = dict(zip(WORDS, rng.sample(range(board["outcome"]), len(WORDS))))

    def encode(text, level=1):
        return [[addr[w], level if w in MODS else 1] for w in text.split()]

    # Every modifier, verb, subject and object occurs equally often.
    lessons = list(product(MODS, VERBS, ["dax", "bep", "lun", "tor"],
                           ["vim", "nal", "pel", "zan"]))
    rng.shuffle(lessons)
    rows = [encode(f"{s} {m} {v} {o}") for m,v,s,o in lessons]
    truth = [-1 if m=="never" else 1 for m,*_ in lessons]
    shuffle = rng.sample(truth, len(truth))
    twin = [-1 if m=="also" else 1 for m,*_ in lessons]
    schools = {"adaptive":truth, "fixed":truth, "gain":truth, "twin":twin, "shuffle":shuffle}
    states = dict(zip(schools, worker(board, [
        dict(train=list(zip(rows, y)), mode=mode) for mode,y in schools.items()])))
    for mode in ("adaptive","twin","shuffle"):
        state = states[mode]
        print(seed, mode, "never also still always | mean verb",
              *[[round(values[addr[w]],3) for w in MODS]+
                [round(mean(values[addr[w]] for w in VERBS),3)]
                for values in (state["gain"],state["decay"])],
              "contacts",len(state["plane"]["cells"][-1]["active"]))

    exam = []
    def add(group, text, modifier, strength=1):
        exam.append((group, encode(text, strength), modifier))

    for m,v,s,o in product(MODS, ["includes","stores"], ["rue","sol"], ["kip","tam"]):
        add("novel",f"{s} {m} {v} {o}",m)
        add("moved",f"{m} {s} {v} {o}",m)
        if m not in ("also","never"):
            continue
        other = "also" if m=="never" else "never"
        add("scope",f"{s} {m} {v} {o} but nal {other} stores lun",m)
    for m,s,o in product(MODS, ["dax","tor"], ["vim","pel"]):
        for level in (.25,.5,.75,1):
            add(f"weak{level}",f"{s} {m} contains {o}",m,level)
    for m,v,s,o in product(MODS, VERBS, ["dax","bep"], ["vim","nal"]):
        add("seen",f"{s} {m} {v} {o}",m)
    modes = list(states)+["unit","flat","split"]
    jobs = [dict(saved=states.get(mode,states["adaptive"]),mode=mode,
                 exam=[x for _,x,_ in exam]) for mode in modes]
    answers = worker(board,jobs)
    assert worker(board,jobs[:1]) == answers[:1]
    assert all(value == 0 for value in answers[-1])
    for mode,winner in [("adaptive","never"),("twin","also")]:
        st = states[mode]
        assert max(WORDS,key=lambda w:st["gain"][addr[w]]) == winner
        assert st["gain"][addr[winner]] > 1.7
        assert st["gain"][addr["includes"]] == 1
        assert len(st["plane"]["cells"][-1]["active"]) == 16
    for mode, predictions in zip(modes,answers):
        counts = defaultdict(int)
        for (group,_,m), value in zip(exam,predictions):
            label = -1 if m==("also" if mode=="twin" else "never") else 1
            counts[group] += int(label*value > 0)
        if mode in ("adaptive","fixed","twin"):
            assert counts["novel"] == counts["moved"] == 32
            assert counts["weak0.5"] == 16 and counts["weak0.25"] == 12
        if mode == "unit":
            assert counts["weak0.5"] == 12
            assert all(value > 0 for (group,_,_), value in zip(exam,predictions)
                       if group == "weak0.5")
        if mode == "adaptive":
            assert counts["scope"] == 8
        print(mode,dict(counts))


if __name__ == "__main__":
    for seed in SEEDS:
        study(seed)
