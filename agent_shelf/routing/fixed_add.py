"""Freeze ADD for the sum. Change GAP and MAX independently."""
import argparse
import json
import sys
from contextlib import redirect_stdout
from itertools import product

import numpy as np
from collect import HOME, collect
from director import SEEDS, features
from intent import GRAMMAR, LABELS, MENU, brief, calc, operands
from score_intent import predict
from triples import EXPLICIT, ORDERS, cases as flag_cases, pack, vote

CELLS = ("base", "gap", "max", "both")
NAMES = ["".join(LABELS[i][0] for i in order) for order in ORDERS]
STORIES = [
    ("points", "Rae earned {} points and Bo earned {} points.", 46, 15, (61, 31, 46),
     "How many points did they earn in total?",
     "By how many points did the winner win?",
     "How many points did the winner earn?",
     "By how many points did the loser trail?"),
    ("shells", "Uma found {} shells and Eli found {} shells.", 33, 12, (45, 21, 33),
     "How many shells did they find together?",
     "How many more shells did the winner find than the loser?",
     "How many shells did the winner find?",
     "How many fewer shells did the loser find than the winner?"),
]


def cases(split):
    if split == "diagnostic":
        for key, question, target in flag_cases(None):
            if key.startswith("0-"):
                yield key, question, target
        return
    if split != "fresh":
        raise ValueError(split)
    for name, template, a, b, targets, *queries in STORIES:
        for side, values in enumerate(((a,b),(b,a))):
            for tag, query, target in zip((*LABELS,"trail"), queries, (*targets,targets[1]), strict=True):
                text = template.format(*values)+" "+query
                yield f"{name}-{side}-{tag}", text, target


def design(split):
    for cell in CELLS:
        definitions = (MENU[0],
                       EXPLICIT[1] if cell in ("gap","both") else MENU[1],
                       EXPLICIT[2] if cell in ("max","both") else MENU[2])
        for name, order in zip(NAMES, ORDERS):
            if split == "fresh" or name in ("GMA","GAM"):
                yield cell, name, brief([definitions[i] for i in order])


def gather(split, folder):
    systems = [s for _,_,s in design(split)]
    with redirect_stdout(sys.stderr):
        collect(folder, [split], cases, lambda _: GRAMMAR, systems)
    return pack(folder)

def expected(key):
    tag = key.rsplit("-",1)[1]
    return "GAP" if tag == "trail" else tag


def read(record, system, question, target, key):
    prompt = (f"<|im_start|>system\n{system}<|im_end|>\n"
              f"<|im_start|>user\n{question}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
    op = record["raw"].strip()
    if (record["prompt"] != prompt or record["grammar"] != GRAMMAR
            or not 0 < record["tokens"] <= 12 or op not in LABELS):
        raise ValueError(f"Bad record for {key}")
    matches = [label for label in LABELS if calc(label,*operands(question)) == target]
    if matches != [expected(key)]:
        raise ValueError(f"Ambiguous arithmetic key for {key}")
    return op


def summarize(rows, orders):
    # All question IDs are retained so stable losses and position flips stay distinct.
    errors = {o:[k for k,v in rows.items() if v[o]!=expected(k)] for o in orders}
    groups = sorted({k.rsplit("-",1)[0] for k in rows})

    def complete(names, include_trail):
        failed = {k.rsplit("-",1)[0] for o in names for k in errors[o]
                  if include_trail or not k.endswith("-trail")}
        return [g for g in groups if g not in failed]

    return dict(hits=len(rows)*len(orders)-sum(map(len,errors.values())),
                total=len(rows)*len(orders), errors=errors,
                triples={o:complete([o],False) for o in orders},
                robust_triples=complete(orders,False), robust_all=complete(orders,True),
                stable_wrong=[k for k,v in rows.items() if len({v[o] for o in orders})==1
                              and v[orders[0]]!=expected(k)], rows=rows)


def compare(left,right,orders):
    changes = {"gained":[], "lost":[], "changed_wrong":[]}
    for key in left:
        for order in orders:
            a,b = left[key][order],right[key][order]
            if a!=b:
                kind = "lost" if a==expected(key) else "gained" if b==expected(key) else "changed_wrong"
                changes[kind].append([key,order,a,b])
    return changes


def transfer(rows):
    """Keep story and wording paired when counting the effect of each edit."""
    groups = sorted({key.rsplit("-",1)[0] for key in rows})
    wording = {"winner_only":[], "loser_only":[], "both":[], "neither":[]}
    by_story = {}
    for group in groups:
        story = group.rsplit("-",1)[0]
        hits = by_story.setdefault(story,dict.fromkeys((*LABELS,"trail"),0))
        for order in NAMES:
            for tag in hits:
                k = f"{group}-{tag}"
                hits[tag] += rows[k][order]==expected(k)
            winner = rows[group+"-GAP"][order]=="GAP"
            loser = rows[group+"-trail"][order]=="GAP"
            outcome = ("both" if loser else "winner_only") if winner else (
                "loser_only" if loser else "neither")
            wording[outcome].append([group,order])
    # Merely giving distinct labels is insufficient if their meanings are exchanged.
    contrast = {"right":[], "permuted":[], "collapsed":[]}
    agreement = {"right":[], "same_error":[], "different":[]}
    for group,order in product(groups,NAMES):
        choices = tuple(rows[group+"-"+tag][order] for tag in LABELS)
        kind = "right" if choices==LABELS else "permuted" if len(set(choices))==3 else "collapsed"
        contrast[kind].append([group,order])
        other = rows[group+"-trail"][order]
        match = "different" if choices[1]!=other else "right" if other=="GAP" else "same_error"
        agreement[match].append([group,order])
    return dict(story_hits=by_story,margin_pairs=wording,contrast=contrast,agreement=agreement)


def score(split, records):
    prompts = list(design(split))
    orders = [o for c,o,_ in prompts if c=="base"]
    queries = list(cases(split))
    if len(records)!=len(prompts)*len(queries):
        raise ValueError("Unexpected record count")
    rows = {c:{} for c in CELLS}
    controls = {}
    with np.load(HOME/"intent2"/"dispatch.npz") as net:
        for key,q,target in queries:
            for j,(cell,order,system) in enumerate(prompts):
                r = records[f"{key}-{j}"]
                rows[cell].setdefault(key,{})[order] = read(r,system,q,target,key)
            x = features([q],net["vocab"].tolist())
            controls[key] = {f"text_{s}":predict(net,f"text_{s}",x) for s in SEEDS}
            controls[key]["fixed_GMA"] = rows["base"][key]["GMA"]
            if split=="fresh":
                for cell in CELLS:
                    controls[key]["vote_"+cell] = vote([rows[cell][key][o] for o in NAMES])

    comparisons = {f"{a}_to_{b}":compare(rows[a],rows[b],orders)
                   for a,b in (("base","gap"),("max","both"),("base","max"),("gap","both"))}
    cells = {c:summarize(rows[c],orders) for c in CELLS}
    result = dict(cells=cells, comparisons=comparisons, controls=controls,
                  control_hits={name:sum(v[name]==expected(k) for k,v in controls.items())
                                for name in next(iter(controls.values()))})
    if split=="diagnostic":
        from triples import SYSTEMS
        archive = json.loads((HOME/"triples1.json").read_text())
        old = {}
        for key,q,target in queries:
            old[key] = {}
            for o in orders:
                i = NAMES.index(o)
                baseline = read(archive[f"{key}-{i}"],SYSTEMS[i],q,target,key)
                if baseline!=rows["base"][key][o]:
                    raise ValueError(f"Baseline drift on {key} {o}")
                old[key][o] = read(archive[f"{key}-{i+6}"],SYSTEMS[i+6],q,target,key)
        result["archived_long_ADD"] = old
        result["restore_short_ADD"] = compare(old,rows["both"],orders)
    else:
        result["transfer"] = {c:transfer(rows[c]) for c in CELLS}
        result["passing"] = [c for c,r in cells.items() if r["hits"]==r["total"]]
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split",choices=("diagnostic","fresh"))
    parser.add_argument("path",type=lambda s: HOME/s,help="Raw JSON for replay or run directory to collect")
    parser.add_argument("--collect",action="store_true")
    args = parser.parse_args()
    if args.collect:
        records = gather(args.split,args.path)
        with args.path.with_suffix(".json").open("x") as f:
            json.dump(records,f,indent=2)
    else:
        records = json.loads(args.path.read_text())
    print(json.dumps(score(args.split,records),indent=2))
