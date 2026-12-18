"""Pandora comparison of question load and damage to an existing Seebug cue."""
import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .retrofit import crossed_effects
from .seebug_trend import ROOT as TREND, start, dna, worker, practice, train, targets, grade, challenge, walk

ROOT = TREND.parent/"seebug-difficulty"


def collect(seed, graded=False):
    law = json.loads((TREND/"transitions/law.json").read_bytes())
    state = start(seed, law, "trend")
    state["gene"] = dna.familiarity(seed, "collect", graded)
    after = train(state, list(practice(33700+seed, 128)))[0]
    after["law"] = state["law"]
    return after


def lesion(state, kind):
    if kind == "intact":
        return state
    left, right = state["reader"]["keys"]
    if kind == "cross":
        damaged = left[:]
    elif kind == "attenuate":
        damaged = [.5*x for x in right]
    elif kind == "partial":
        damaged = [.4*x+.6*y for x,y in zip(left,right)]
    elif kind == "invert":
        damaged = [-x for x in right]
    elif kind == "mix":
        damaged = [.75*x+.25*y for x,y in zip(left,right)]
    else:
        raise ValueError(kind)
    return dict(state, reader=dict(state["reader"], keys=[left, damaged]))


def question(rng, length, lag):
    """Same number of observations. Move the last changed touch back."""
    if not 1 <= lag <= length:
        raise ValueError("invalid lag")
    state = rng.randrange(4)
    seq = [2*state]
    for j in range(length):
        side = rng.randrange(2)
        if j == length-lag or (j < length-lag and rng.randrange(2)):
            state ^= 1 << (1-side)
        seq.append(2*state+side)
    return seq


def rehearse(job):
    parent, damage = job
    state = dict(lesion(parent, damage), gene=dna.familiarity(47, "pair", "peak" in parent["checks"]))
    with worker(state) as c:
        for i in range(32):
            rng = random.Random(337000+i)
            c(rehearse=True)
            for j in range(28):
                stream = question(rng, 6, 1 if i%2==0 else 6) if j < 4 else question(rng, 4, rng.randrange(1,5))
                replies = c(pair=stream, cue="M")
                wanted = targets(stream, "M", True)[0]
                c(bits=[int(a == wanted) for a in replies])
        return c(save=True)["checks"]


def teach(graded=False):
    parent = collect(47, graded)
    treatments = ("intact","attenuate","cross") if graded else ("intact","cross")
    with ThreadPoolExecutor(max_workers=3) as pool:
        groups = list(pool.map(rehearse, [(parent, k) for k in treatments]))
    return {key: [sum(z) for z in zip(*(g[key] for g in groups), strict=True)]
            for key in ("samples","gain")}


def prepare(parent, law, damage, arm):
    checks = dict(parent["checks"], **law)
    if arm == "reverse":
        checks.update({k:v[::-1] for k,v in law.items()})
    if arm == "blind":
        checks["peak"] = [1.0,1.0]
    if arm not in ("use","cut","reverse","blind"):
        raise ValueError(arm)
    return dict(lesion(parent, damage), checks=checks,
                gene=dna.familiarity(parent["gene"]["seed"], "cut" if arm=="cut" else "use", "peak" in checks))


def panel(seed, ramp):
    rng = random.Random(337100+seed)
    return [(question(rng, 12, depth if ramp else 1), "M")
            for depth in (1, 4, 8, 12) for _ in range(24)]


def frozen(state, rows):
    # No outcome, weight update or RNG carried from one exposure to another.
    # Clone inside the worker, using a distinct common random draw per item.
    with worker(state) as c:
        return c(survey=[dict(stream=stream, cue=cue) for stream, cue in rows])


def block_counts(values):
    return [sum(values[j:j+24]) for j in range(0, 96, 24)]


def run_arm(job):
    name, state, rows, arm = job
    seed = state["gene"]["seed"]
    survey, first = None, None
    if arm == "use":
        replies = frozen(state, rows[:96])
        survey = dict(success=block_counts([p["reply"] == targets(s,c,True)[0]
                                           for p,(s,c) in zip(replies,rows[:96],strict=True)]),
                      lost=sorted(set(p["lost"] if isinstance(p["lost"],int) else p["lost"]["lost"]
                                      for p in replies)),
                      before=grade(state, challenge(33703, 17)))
        if "peak" in state["checks"]:
            survey.update(initial=replies[0]["lost"],
                          longSearch=block_counts([p["lost"]["depth"]>p["lost"]["usual"] for p in replies]))
    mask, evidence, bits, changes = [], [], [], []
    with worker(state) as c:
        for i,(stream,cue) in enumerate(rows):
            answer = c(practice=stream,cue=cue)
            bit = int(answer == targets(stream,cue,True)[0])
            event = c(bit=bit)
            if event["proposed"] and first is None:
                first = dict(index=i,cue=cue,**event)
            if event["active"] != event["before"]:
                changes.append(dict(index=i,cue=cue,**event))
            mask.append(event["active"])
            evidence.append(event["condition"])
            bits.append(bit)
        end = c(save=True)
    data = dict(success=block_counts(bits), drift=block_counts(evidence), rewards=sum(bits),
                first=first, changes=len(changes), events=changes[:3], caps=sum(mask),
                active=end["law"]["active"], recall=grade(end,challenge(33703,17)),
                fresh=grade(end,challenge(33704,25)))
    if "peak" in state["checks"]:
        data["states"] = [evidence.count(i) for i in range(3)]
        data["drift"] = block_counts([i>0 for i in evidence])
    if arm == "use":
        data["survey"] = survey
        data["walk"] = walk(end,seed,True)
        if name == "both":
            cut = mask.index(True)+1 if any(mask) else 96
            mid = train(state,rows[:cut])[0]
            if train(mid,rows[cut:])[0] != end:
                raise ValueError("cold replay changed")
            data["restart"] = cut
    return name,arm,data,end


CASES = {"easy":(29,"intact",False), "hard":(29,"intact",True),
         "damage":(29,"mix",False), "both":(29,"mix",True),
         "weak":(11,"intact",True), "other":(11,"invert",True)}


def run():
    law = teach()
    parents = {s:collect(s) for s in (11,29)}
    results = {"school":law, "comparison":{k:{} for k in CASES}}
    jobs = []
    for name,(seed,damage,ramp) in CASES.items():
        rows = panel(seed,ramp)+list(practice(337200+seed,512))
        for arm in ("use","cut","reverse"):
            jobs.append((name,prepare(parents[seed],law,damage,arm),rows,arm))
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name,arm,data,end in pool.map(run_arm,jobs):
            results["comparison"][name][arm] = data
            if arm == "use":
                results[name] = end
    return results


def summary(results):
    return {name:{arm:[sum(d["recall"]),sum(d["fresh"]),d["caps"],d["rewards"]]
                  for arm,d in arms.items()} for name,arms in results["comparison"].items()}


def grow(request,out):
    out = Path(out)
    out.mkdir(parents=True,exist_ok=False)
    results = run()
    records = dict(results,request=dict(request=request,operation="pandora/seebug_difficulty.py",
                                         body="Seebug",source="59b600d3"))
    for name,value in records.items():
        (out/f"{name}.json").write_text(json.dumps(value,indent=2,allow_nan=False)+"\n",encoding="utf8")
    return summary(results)


def verify(folder):
    results = run()
    for name,value in results.items():
        if json.loads((Path(folder)/f"{name}.json").read_bytes()) != value:
            raise ValueError(f"{name} diverged")
    return summary(results)


def sweep_case(job):
    state, stream, kind, amount = job
    k,m = state["reader"]["keys"]
    row = [(1-amount)*b+amount*a for a,b in zip(k,m)] if kind=="mix" else [amount*b for b in m]
    fork = dict(state,reader=dict(state["reader"],keys=[k,row]))
    survey = frozen(fork,stream)
    successes = block_counts([a["reply"] == targets(s,c,True)[0]
                              for a,(s,c) in zip(survey,stream,strict=True)])
    return dict(kind=kind,amount=amount,lost=survey[0]["lost"],success=successes,
                probe=grade(fork,challenge(33705,15)))


def sweep(folder=ROOT):
    folder = Path(folder)
    law = json.loads((folder/"school.json").read_bytes())
    state = prepare(collect(29),law,"intact","use")
    stream = panel(129,True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        result = list(pool.map(sweep_case,[(state,stream,"mix",v) for v in (0,.25,.4,.5,.6,.75)]
                               +[(state,stream,"scale",v) for v in (.5,.25)]))
    path = folder/"sweep.json"
    if path.exists():
        if json.loads(path.read_bytes()) != result:
            raise ValueError("sweep diverged")
    else:
        with path.open("x", encoding="utf8") as f:
            json.dump(result,f,indent=2,allow_nan=False)
            f.write("\n")
    comparison = json.loads((folder/"comparison.json").read_bytes())
    for arm in ("use","cut","reverse"):
        rows = [comparison[k][arm] for k in ("easy","hard","damage","both")]
        print(arm, "cap effects", crossed_effects(*(a["caps"] for a in rows)))
    for item in result:
        print(item)


def graded_run():
    law = teach(True)
    parent = collect(29, True)
    tasks = {"stable":"intact", "partial":"partial", "severe":"mix"}
    rows = [(question(random.Random(337300+i),14,(1,5,9,14)[i//24]),"M")
            for i in range(96)]+list(practice(337400,512))
    jobs = [(name,prepare(parent,law,damage,arm),rows,arm)
            for name,damage in tasks.items() for arm in ("use","cut","blind","reverse")]
    result = {"school":law, "comparison":{k:{} for k in tasks}}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name, arm, data, end in pool.map(run_arm,jobs):
            result["comparison"][name][arm] = data
            if arm=="use":
                result[name]=end
    return result


def graded(folder=ROOT):
    destination = Path(folder)/"graded"
    destination.mkdir(exist_ok=True)
    results = graded_run()
    for name,value in results.items():
        path = destination/f"{name}.json"
        if path.exists():
            if json.loads(path.read_bytes()) != value:
                raise ValueError(f"{name} diverged")
        else:
            with path.open("x", encoding="utf8") as f:
                json.dump(value,f,indent=2,allow_nan=False)
                f.write("\n")
    print(results["school"], summary(results))


def isolate(folder=ROOT):
    """Same reader and same reply. Exchange only the learned value of disagreement."""
    folder = Path(folder)
    law = json.loads((folder/"school.json").read_bytes())
    state = prepare(collect(29),law,"mix","use")
    rows = panel(29, True)
    record = []
    for count in (3,4):
        before = train(state, rows[:count])[0]
        reversed_checks = dict(before["checks"], **{k:v[::-1] for k,v in law.items()})
        def step(saved):
            stream,cue = rows[count]
            with worker(saved) as c:
                reply = c(practice=stream,cue=cue)
                bit = int(reply==targets(stream,cue,True)[0])
                return dict(reply=reply,event=c(bit=bit))
        a = step(before)
        b = step(dict(before,checks=reversed_checks))
        if a["reply"] != b["reply"] or a["event"]["size"]!=b["event"]["size"]:
            raise ValueError("unmatched decision")
        record.append(dict(index=count,normal=a,exchange=b))
    path = folder/"intervention.json"
    if path.exists():
        if json.loads(path.read_bytes()) != record:
            raise ValueError("intervention diverged")
    else:
        with path.open("x", encoding="utf8") as f:
            json.dump(record,f,indent=2,allow_nan=False)
            f.write("\n")
    for item in record:
        print(item["index"],[item[k]["event"]["active"] for k in ("normal","exchange")])


def recovery(folder=ROOT):
    destination = Path(folder)/"graded"
    law = json.loads((destination/"school.json").read_bytes())
    parent = collect(29, True)
    stream = [(question(random.Random(337600+i),14,(1,5,9,14)[i//24]),"M")
              for i in range(96)]
    report = {}
    for name,kind in (("stable","intact"),("partial","partial"),("severe","mix")):
        initial = prepare(parent, law, kind, "use")
        end = json.loads((destination/f"{name}.json").read_bytes())
        pair = {}
        for label,state in (("before",initial),("after",end)):
            responses = frozen(dict(state,randomState=initial["randomState"]),stream)
            bits = [a["reply"]==targets(s,c,True)[0] for a,(s,c) in zip(responses,stream,strict=True)]
            pair[label] = dict(success=block_counts(bits),correct=[i for i,b in enumerate(bits) if b],
                               risk=responses[0]["lost"]["risk"],lost=responses[0]["lost"]["lost"])
        report[name] = pair
        print(name, [(r["success"],r["risk"],r["lost"]) for r in pair.values()])
    path = destination/"recovery.json"
    if path.exists():
        if json.loads(path.read_bytes()) != report:
            raise ValueError("recovery differed")
    else:
        with path.open("x", encoding="utf8") as f:
            json.dump(report, f, indent=2, allow_nan=False)
            f.write("\n")


def extended_arm(job):
    name,arm,state,*seed = job
    initial = dict(state,gene=dna.familiarity(29,arm,True))
    end,events,caps,bits = train(initial,list(practice(seed[0] if seed else 337700,2048)))
    rows = [(question(random.Random(337600+i),14,(1,5,9,14)[i//24]),"M") for i in range(96)]
    draws = frozen(dict(end,randomState=collect(29, True)["randomState"]),rows)
    answers = block_counts([a["reply"]==targets(s,c,True)[0] for a,(s,c) in zip(draws,rows,strict=True)])
    return name,arm,dict(state=end,caps=sum(caps),changes=len(events),rewards=sum(bits),
                         sample=answers,initial=draws[0]["lost"],recall=grade(end,challenge(33704,25)),
                         walk=walk(end,29,True))


def extend(folder=ROOT):
    destination = Path(folder)/"graded"
    jobs = [(name,arm,json.loads((destination/f"{name}.json").read_bytes()))
            for name in ("partial","severe") for arm in ("use","cut")]
    result = {"partial":{},"severe":{}}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name,arm,record in pool.map(extended_arm,jobs):
            print(name,arm,record["caps"],record["sample"],record["initial"],record["recall"],
                  sum(t["hit"] for t in record["walk"]))
            result[name][arm]=record
    target = destination/"extended.json"
    if target.exists():
        if json.loads(target.read_bytes()) != result:
            raise ValueError("continuation changed")
    else:
        with target.open("x", encoding="utf8") as f:
            json.dump(result,f,indent=2,allow_nan=False)
            f.write("\n")


def repeat(folder=ROOT):
    destination = Path(folder)/"graded"
    state = json.loads((destination/"severe.json").read_bytes())
    jobs = [(str(seed),arm,state,seed) for seed in (337701,337702) for arm in ("use","cut")]
    result = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name,arm,record in pool.map(extended_arm,jobs):
            print(name,arm,record["caps"],record["sample"],record["recall"],
                  sum(t["hit"] for t in record["walk"]))
            result.setdefault(name,{})[arm]=record
    target = destination/"orders.json"
    if target.exists():
        if json.loads(target.read_bytes()) != result:
            raise ValueError("practice order replay changed")
    else:
        with target.open("x", encoding="utf8") as f:
            json.dump(result,f,indent=2,allow_nan=False)
            f.write("\n")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--orders"]:
        repeat()
    elif sys.argv[1:] == ["--extend"]:
        extend()
    elif sys.argv[1:] == ["--recovery"]:
        recovery()
    elif sys.argv[1:] == ["--intervention"]:
        isolate()
    elif sys.argv[1:] == ["--graded"]:
        graded()
    else:
        sweep(*sys.argv[1:])
