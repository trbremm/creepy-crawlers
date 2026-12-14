"""Follow-up on a saved failure. No right answer enters the choice."""
import json
from .grow import HERE, BASE, network, compiled, scores, rows, assemble, trial
from .school import save
from .transfer import WORDS, stream, answer


def edits(t):
    if isinstance(t,list):
        for i in range(1,len(t)):
            for child in edits(t[i]):
                yield t[:i]+[child]+t[i+1:]
    elif type(t) is str:
        yield from (x for x in ("x","~t","~u") if x!=t)


def panel(genome):
    traces = set()
    for expr in edits(genome["y"]):
        p = network(dict(genome,y=expr),"x",BASE)
        traces.add(tuple(list(stream(p,"x",w))[-1] for w in WORDS))
    return sorted(traces)


def choose(path, predicted, proposals, split):
    possible = [row for row in proposals if all(row[i]==y for i,y,_ in path)]
    unused = [i for i in range(8) if i not in {x[0] for x in path}]
    scores = {i:sum(split[predicted[i],row[i]] for row in possible) for i in unused}
    return max(scores,key=scores.get), scores


def main():
    data = json.loads((HERE/"transfer.json").read_text())
    f = json.loads((HERE/"v1.json").read_text())["frozen"]
    split = compiled(f["pair"])
    columns = data["bare"]["predictions"]
    panels = list(map(panel,data["bare"]["genomes"]))
    assert all(answer(k,WORDS[path[-1][0]])==path[-1][1] for g,k,path,guess,w in data["outside"])
    logs = []
    for g,k,path,guess,w in data["outside"]:
        pred = [col[guess] for col in columns]
        i,counts = choose(path,pred,panels[guess],split)
        reverse = 7-path[-1][0]
        choices = [min(counts), reverse if reverse in counts else min(counts), i]
        hits = [int(pred[j]!=answer(k,WORDS[j])) for j in choices]
        chance = sum(pred[j]!=answer(k,WORDS[j]) for j in counts)
        logs.append([choices,counts,hits,chance])
    # Is a third comparison necessary? Affix the same wire to both ends of w.
    variants = []
    for pins in (("ab","cd","aa"),("ab","cd","ac")):
        gate,_ = scores(assemble(f["pair"],f["rule"],pins))
        wins = 0
        for g in data["groups"]:
            cols = [tuple(row[k] for k in g) for row in columns]
            for k in g:
                trace = trial(cols, lambda i:answer(k,WORDS[i]), {2:split,4:gate})
                wins += len(trace[-1][-1])==1
        variants.append(wins)
    result = dict(hits=[sum(r[2][i] for r in logs) for i in range(3)],
                  uniform_sixths=sum(r[3] for r in logs), wires=variants, panels=panels, logs=logs)
    save("challenge.json",result)
    print(result["hits"],result["uniform_sixths"],variants,logs[0])


if __name__=="__main__":
    main()
