"""Post-hoc projection control. Only the evaluator sees the full-width differences."""
import copy
import json
import sys
import numpy as np
from .question_pruning import DIR, OUT, disconnect, restore, QuestionSleeper, quiet, circle, save
from mendel import question_pruning


def run():
    disconnect()
    experiment = json.loads((DIR/"results.json").read_bytes())
    board = question_pruning.grow(experiment["genome"])
    rows = []
    for case in experiment["records"]:
        seed,swap = case["seed"],case["swap"]
        path = (DIR if case["fresh"] else OUT)/"checkpoints"/f"{seed}_{swap}_288.npz"
        reader,c = restore(board,path,QuestionSleeper)
        state = reader.gate.rng.bit_generator.state
        initial = reader.memory[0].copy()
        baseline = np.array(case["arms"]["before"]["ring"])
        random = np.array(case["arms"]["random_full"]["ring"])
        def compare(matrix):
            reader.memory[0] = matrix
            return circle(reader,c,state)
        result = dict(seed=seed,swap=swap,fresh=case["fresh"])
        for arm in ("full","questions","random_full"):
            cut = initial.copy()
            cut[case["arms"][arm]["removed"]] = 0
            result[arm] = int((compare(cut)!=baseline).sum())
        reader.memory[0] = initial
        compact = quiet(copy.deepcopy(reader),"random_full",False)
        expanded = np.zeros_like(initial)
        expanded[compact.rows] = compact.memory[0]
        assert np.array_equal(compare(expanded),random)
        delta = expanded-initial
        q = initial.T/np.maximum(np.linalg.norm(initial,axis=0)[:,None],1e-12)
        _,s,v = np.linalg.svd(q,full_matrices=False)
        basis = v[s>s[0]*1e-12]
        visible = basis.T @ (basis @ delta)
        hidden = delta-visible
        residual = float(np.max(np.abs(q @ hidden)))
        assert residual<1e-10
        result.update(rank=len(basis),residual=residual,random_changes=int((random!=baseline).sum()))
        for name,part in (("visible",visible),("hidden",hidden)):
            pairs = compare(initial+part)
            result[name] = dict(changes=int((pairs!=baseline).sum()),
                mismatch=int((pairs!=random).sum()),
                same_change=int(((pairs==random)&(random!=baseline)).sum()))
        rows.append(result)
        print(seed,swap,result["rank"],result["random_changes"],result["visible"]["changes"],
              result["hidden"]["changes"],flush=True)
    return rows


if __name__=="__main__":
    rows = run()
    path = DIR/"audit.json"
    if "--check" in sys.argv:
        assert json.loads(path.read_bytes())==rows
    else:
        save(path,rows)
    for fresh in (False,True):
        group = [r for r in rows if r["fresh"]==fresh]
        print(fresh, {key:sum(r[key] for r in group) for key in
            ("full","questions","random_full","random_changes")})
        for name in ("visible","hidden"):
            print(name,{key:sum(r[name][key] for r in group) for key in group[0][name]})
