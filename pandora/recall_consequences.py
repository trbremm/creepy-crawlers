"""Learn whether to follow a second recollection, between simulated lives."""
import gzip
import json
from random import Random
import sys
import numpy as np
from .associative_explorer import OUT, TASKS, address, menu, read, restore, search, unit

DEST = OUT / "consequences"
ARMS = ("follow","repeat","learned","rotated","role","global","immediate","shuffled")
N_SHUFFLE = 100


def proposal(world, state, seed):
    """Match the prior combined/one_step proposals without scoring either sixth edit."""
    rng = Random(seed)
    parents, edits, bits, cue = menu(world, rng)
    jitter = -np.log(-np.log([[rng.random() for _ in edits] for _ in range(2)]))
    links = state["links"]
    first = unit(links @ cue)
    second = unit(links[:,6:] @ first)
    base = np.array([state["plastic"][p] for p in edits])
    base += 2.8*np.array([state["credit"][address(bits,k)] for k in range(6)])
    fifth = int(np.argmax((base + first + jitter[0])[1:])) + 1
    free = [k for k in range(1,6) if k != fifth]
    successor = max(free,key=lambda k: second[k])
    options = [max(free,key=lambda k: (base+v+jitter[1])[k]) for v in (second,first)]
    path = parents + [edits[0],edits[fifth]]
    return path, [edits[k] for k in options], (fifth,successor)


def winner(world, path):
    return min(path,key=lambda p: sum(world[p][:2]))


def reward(world, prev, new):
    a,b = [world[p][:2].mean() for p in (prev,new)]
    return float(np.tanh(4*(a-b)/max(a,1e-12)))


def empty():
    return np.zeros((6,6,2)), np.zeros((6,6,2),dtype=int)


def mean(pair):
    return pair[0]/(pair[1]+2)


def learn(board, worlds, line, end=256, checkpoint=None):
    if checkpoint is None:
        sums, counts = empty()
        events = []
        start = 0
    else:
        sums, counts = map(np.array,checkpoint["pair"])
        events = list(checkpoint["events"])
        start = checkpoint["step"]
    for step in range(start,end):
        seed = 1200000 + line*10000 + step
        rng = Random(seed+4000000)
        i,j = rng.randrange(4),rng.randrange(4,16)
        world = worlds[i]
        path, options, key = proposal(world,board,seed)
        if options[0] == options[1]:
            continue
        values = sums[key]/(counts[key]+2)
        probability = float(1/(1+np.exp(8*(values[1]-values[0]))))
        route = int(rng.random() >= probability)
        before = winner(world,path)
        trial = options[route]
        after = winner(world,[before,trial])
        r = reward(worlds[j],before,after)
        slot = key+(route,)
        sums[slot] += r
        counts[slot] += 1
        events.append(dict(step=step,design=i,later=j,key=list(key),p=probability,
                           route=route,trial=list(trial),before=list(before),after=list(after),
                           delayed=r,immediate=reward(world,before,after)))
    return dict(step=end,pair=[sums.tolist(),counts.tolist()],events=events)


def controls(record,line):
    sums, counts = map(np.array,record["pair"])
    events = record["events"]
    slots = tuple(np.array([e["key"]+[e["route"]] for e in events]).T)
    delayed = np.array([e["delayed"] for e in events])
    def replay(values):
        total = np.zeros_like(sums)
        np.add.at(total,slots,values)
        return total/(counts+2)
    learned = replay(delayed)
    assert np.array_equal(learned,mean((sums,counts)))
    perm = np.random.default_rng(81500+line)
    noise = np.stack([replay(perm.permutation(delayed)) for _ in range(N_SHUFFLE)])
    rotated = learned.copy()
    rotated[:,1:] = np.roll(learned[:,1:],1+line%4,axis=1)
    def pooled(axes):
        return sums.sum(axis=axes,keepdims=True)/(counts.sum(axis=axes,keepdims=True)+2)
    # Pool over the fifth role to retain the recalled successor alone.
    return dict(learned=learned,rotated=rotated,role=pooled(0),global_mean=pooled((0,1)),
                immediate=replay([e["immediate"] for e in events]),noise=noise)


def decisions(c,key):
    a,b = key
    rows = np.vstack([c["learned"][key],c["rotated"][key],c["role"][0,b],
                      c["global_mean"][0,0],c["immediate"][key],c["noise"][:,a,b]])
    return np.r_[0,1,(rows[:,1]>rows[:,0]).astype(int)]


def train_all():
    original = read(OUT/"frozen.json")
    data = {}
    for task in TASKS:
        old = np.array(read(OUT/(task+".json"))["table"])
        states = []
        for n,state in enumerate(original[task]):
            board = restore(state)
            halfway = json.loads(json.dumps(learn(board,old,n,128)))
            record = learn(board,old,n,checkpoint=halfway)
            assert record == learn(board,old,n)
            controls(record,n)
            states.append(dict(checkpoint=halfway,final=record))
        data[task] = states
        print(task, [len(s["final"]["events"]) for s in states])
    (DEST/"learning.json").write_text(json.dumps(data))


def assess(task, frozen, history, stream):
    d = read(DEST/(task+".json"))
    assert not set(d["seeds"]).intersection(read(OUT/(task+".json"))["seeds"])
    table = np.array(d["table"])
    exam = table[4:,:,:,:2].mean(axis=-1)*30
    rows, changed, accepted, examples = [], [], [], []
    for line,record in enumerate(history):
        c = controls(record["final"],line)
        state = restore(frozen[line])
        for i,world in enumerate(table[:4]):
            for draw in range(32):
                seed = 2300000+line*10000+i*100+draw
                path,options,key = proposal(world,state,seed)
                routes = decisions(c,key)
                choices = [winner(world,path+[opt]) for opt in options]
                # Score counterfactuals only after the learner is frozen.
                ref = search(world,state,state,seed,line)
                for k,arm in enumerate(("combined","one_step")):
                    assert path+[options[k]] == ref[arm]["path"]
                    assert choices[k] == ref[arm]["path"][ref[arm]["chosen"][-1]]
                def score(p):
                    return exam[:,p[0],p[1]]
                y = np.stack([score(p) for p in choices])
                others = [score(winner(world,ref[k]["path"])) for k in ("score","relational")]
                rows.append(np.vstack([y[routes],others,score(winner(world,path))]))
                distinct = options[0]!=options[1]
                changed.append(distinct)
                accepted.append(choices[0]!=choices[1])
                rec = dict(task=task,seed=seed,design=i,line=line,key=key,first_five=path,
                           options=options,winners=choices,route=int(routes[2]),
                           values=c["learned"][key].tolist(),loss=y.mean(axis=1).tolist())
                if distinct and routes[2] and choices[0]!=choices[1]:
                    examples.append(rec)
                print(json.dumps(rec),file=stream)
    raw = np.array(rows)
    panels = np.concatenate([raw[:,:7],raw[:,7:7+N_SHUFFLE].mean(axis=1,keepdims=True),
                             raw[:,-3:]],axis=1)
    names = ARMS+("score","relational","stop_five")
    summary = {}
    for k,name in enumerate(names):
        y = panels[:,k]
        delta = panels[:,2]-y
        summary[name] = dict(loss=float(y.mean()),exam=y.mean(axis=0).tolist(),
            histories=y.reshape(8,128,12).mean(axis=(1,2)).tolist(),
            design=y.reshape(8,4,32,12).mean(axis=(0,2,3)).tolist(),
            learned_better_worlds=int((delta.mean(axis=0)<-1e-10).sum()),
            learned_better_panels=int((delta.mean(axis=1)<-1e-10).sum()),
            learned_worse_panels=int((delta.mean(axis=1)>1e-10).sum()))
        print(task,name,round(y.mean(),5),summary[name]["learned_better_worlds"])
    noise = raw[:,7:7+N_SHUFFLE].mean(axis=(0,2))
    print("different, different winners, switched winners",sum(changed),sum(accepted),len(examples))
    return dict(arms=summary,disagreements=sum(changed),different_winners=sum(accepted),
                switched_winners=len(examples),shuffle_means=noise.tolist(),
                shuffled_better=int((noise<summary["learned"]["loss"]).sum()))


def test(verify):
    history = read(DEST/"learning.json")
    frozen = read(OUT/"frozen.json")
    file = DEST/"panels.jsonl.gz"
    target = DEST/"results.json"
    import io
    stream = io.StringIO()
    result = {t:assess(t,frozen[t],history[t],stream) for t in TASKS}
    if verify:
        assert read(target)==result
        with gzip.open(file,"rt") as f:
            assert f.read()==stream.getvalue()
        print("Cold replay identical")
    else:
        with gzip.open(file,"wt") as f:
            f.write(stream.getvalue())
        target.write_text(json.dumps(result,indent=2))


if __name__=="__main__":
    if sys.argv[1]=="train":
        train_all()
    else:
        assert sys.argv[1] in ("test","verify")
        test(sys.argv[1]=="verify")
