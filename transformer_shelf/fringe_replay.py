"""Frozen growth and cost checks. python -m transformer_shelf.fringe_replay"""
from collections import Counter
from itertools import combinations
import json
import torch

from .fringe_growth import (GENOME, ROOT, SEEDS, COSTS, exam, ring, distinguish, packet,
                            trial, load, select, proposals, conflicts)
from .dialect import ROOT as LANG, freeze


def parents(votes):
    stats = {cost:Counter() for cost in COSTS}
    changes = Counter()
    examples = {}
    for n in range(10,14):
        for genes in combinations(range(1,9),2):
            outcomes = {}
            for needs in [(0,), (n//2,), (0,1), tuple(range(0,n,2)),tuple(range(n))]:
                results = []
                for cost in COSTS:
                    opts,h,before,y = trial(n,genes,needs,8,cost)
                    i = select(h,votes)
                    want = bool(y.max()>0)
                    results.append((want,opts[i],before))
                    counts = stats[cost]
                    counts["cases"] += 1
                    counts["stop_due"] += int(not want)
                    counts["false_growth"] += int(not want and i!=0)
                    counts["missed"] += int(want and i==0)
                    counts["best"] += int(y[i]==y.max())
                    counts["remaining"] += int(before-round(y[i]+cost*(i>0)))
                    counts["nonempty_stop"] += int(not want and h[1,:162].sum()>0)
                outcomes[needs] = results
                low,high = results
                if low[0] and not high[0]:
                    changes["price_pairs"] += 1
                    changes["price_correct"] += int(low[1]!=0 and high[1]==0)
                    examples.setdefault("price",[n,genes,needs,results])
            for needs,rs in list(outcomes.items())[:-1]:
                full = outcomes[tuple(range(n))]
                if not rs[0][0] and full[0][0]:
                    changes["need_pairs"] += 1
                    changes["need_correct"] += int(rs[0][1]==0 and full[0][1]!=0)
                    examples.setdefault("need",[n,genes,needs,rs[0],full[0]])
    return dict(costs=stats,switches=changes,examples=examples)


def answers(n, genes, team):
    # A geometric dictionary supplies the first matching pair, even on collisions.
    # Only the packet crosses. The frozen #139 hive compares two membership flags.
    lexicon = {}
    for pair,key in zip(ring(n),packet(n,genes)):
        lexicon.setdefault(key,pair)
    errors = 0
    for p,key in zip(ring(n),packet(n,genes)):
        i,j = lexicon[key]
        for q in range(n):
            word = team["w"][4*int(i==q)+2*int(j==q)]
            errors += int(team["r"][word][0] != int(q in p))
    return errors


def develop(n,cost,votes,team):
    genome = dict(GENOME, beats=[])
    needs = tuple(range(n))
    history = []
    while True:
        genes = tuple(genome["beats"])
        options,h,left = proposals(n,genes,needs,8)
        h[1:,162+COSTS.index(cost)] = 1
        chosen = options[select(h,votes)]
        witness = None
        if left:
            pairs,required = conflicts(n,genes,needs)
            a,b = (ring(n)[j] for j in pairs[required.index(1)])
            witness = [a,b,distinguish(exam(n,needs)[0],a,b)]
        wrong = answers(n,genes,team)
        assert bool(wrong)==bool(left)
        history.append(dict(conflicts=left,errors=wrong,witness=witness,add=chosen))
        if not chosen:
            break
        genome["beats"].append(chosen)
    return dict(genome=genome,history=history)


if __name__ == "__main__":
    torch.set_num_threads(1)
    team = freeze(LANG/"stage29.pt")
    results = {}
    for seed in SEEDS:
        votes = load(seed)
        result = parents(votes)
        print(seed,result,flush=True)
        result["laps"] = {}
        for n in range(10,14):
            for cost in COSTS:
                run = develop(n,cost,votes,team)
                print(n,cost,run["genome"]["beats"],[(r["conflicts"],r["errors"]) for r in run["history"]])
                result["laps"][f"{n}-{cost}"] = run
        results[seed] = result
    (ROOT/"growth.json").write_text(json.dumps(results,indent=2)+"\n")
