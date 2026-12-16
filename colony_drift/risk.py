"""python -m colony_drift.risk [--save]. All costs exclude common setup."""
import argparse
import json
import subprocess
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
from colony.study import report
from .replay import experiment

HERE = Path(__file__).parent
PAIRS = [(1,4), (4,7), (1,7), (4,4)]
ACTIONS = ("wait", "flip", "probe")


def node(**packet):
    return json.loads(subprocess.check_output(
        ["node", str(HERE/"risk.cjs")], input=json.dumps(packet), text=True, timeout=30))


def choose(k, jobs, available, n=8):
    # Empirical loss in n encounters. Ties keep the old prediction.
    costs = [4*jobs*k, 4*jobs*(n-k)]
    if available:
        costs.append(3*n)
    return ACTIONS[costs.index(min(costs))]


def grow(counts):
    gates = {}
    for name in ("flip", "probe"):
        def bit(age, delay, open_menu):
            return int(choose(counts[age], delay+1, open_menu) == name)
        tree = ["".join(str(bit(*r)) for r in product(range(2),repeat=3)), "x","y","z"]
        board = report(tree, bit)
        assert board["correct"] == 8
        gates["buy" if name == "probe" else name] = [board["vector"],"x","y","z"]
    return gates


def weight(k, switches):
    return F(comb(8,k)*switches**k*(8-switches)**(8-k),8**8)


def check(trace):
    # Separate analytic consumer check. Job feedback repairs the second
    # prediction only on the short clock. Both true bits equal 1-switch.
    action, jobs = trace["action"], trace["exposed"]
    for s, trial in enumerate(trace["twins"]):
        paid = action == "probe"
        guess = 1-s if paid else int(action == "wait")
        assert trial["forecasts"] == str(guess)+str(guess if jobs==2 else 1-s)
        assert trial["outcomes"] == str(1-s)*2
        assert trial["charge"] == 3*paid
        assert trial["loss"] == 3*paid + 4*jobs*(guess != 1-s)
        assert trial["probe"] == ("000" if paid else None)
        assert not paid or trace["access"]=="open"


def compare(train, test, access, trials):
    # Equal weight for each age and feedback clock. Within each cell,
    # average over all possible 8-example training counts and fresh twins.
    sums = dict.fromkeys(("wait","flip","exposure","blind","frozen","noisy","neverBuy","pooled","oracle"),F())
    calls = F()
    for a, jobs in product(range(2),(1,2)):
        open_menu = access=="open"
        def loss(action):
            return F((8-test[a])*losses[action][0] + test[a]*losses[action][1],8)
        losses = {action: trials[action,(1,4)[a],jobs,access] for action in (*ACTIONS,str(train))}
        def add(key, action, prob=1):
            sums[key] += prob*loss(action)/4
        add("wait","wait")
        add("flip","flip")
        add("exposure","probe" if open_menu and jobs==2 else "wait")
        add("blind",choose(sum(test),jobs,open_menu,16))
        add("oracle",choose(test[a],jobs,open_menu))
        for k in range(9):
            action = choose(k,jobs,open_menu)
            p = weight(k, train[a])
            add("noisy",action,p)
            add("neverBuy",choose(k,jobs,False),p)
            calls += p*(action=="probe")/4
            for other in range(9):
                add("pooled",choose(k+other,jobs,open_menu,16),p*weight(other,train[1-a]))
        sums["frozen"] += loss(str(train))/4
    return dict(train=train,test=test,menu=access,mean={k:round(float(v),6) for k,v in sums.items()},
                noisyCalls=round(float(calls),6))


def run():
    old = experiment()  # failing stale control first
    practice = node(train=PAIRS)
    learned, training = {}, {}
    for pair, episodes in zip(PAIRS,practice,strict=True):
        counts = [sum(x!=y for x,y,_ in group) for group in episodes]
        assert tuple(counts)==pair
        learned[str(pair)] = grow(counts)
        training[str(pair)] = sum(t[2] for g in episodes for t in g)
    # Force each action for accounting. Hidden trials veto even a forced buy.
    for name in ACTIONS:
        learned[name] = dict(buy=["01010101" if name=="probe" else "00000000","x","y","z"],
                             flip=["11111111" if name=="flip" else "00000000","x","y","z"])
    traces = node(frozen=learned)
    trials = {}
    for t in traces:
        check(t)
        trials[t["label"],t["age"],t["exposed"],t["access"]] = [v["loss"] for v in t["twins"]]
    results = [compare(pair,test,access,trials) for pair in PAIRS
               for test in dict.fromkeys([pair,pair[::-1]]) for access in ("open","hidden")]
    return dict(firstFailure=old["traces"][0],practice=practice,trainingLoss=training,
                genomes=learned,traces=traces,results=results)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    data = run()
    path = HERE/"risk.json"
    text = json.dumps(data,indent=2)+"\n"
    if args.save:
        path.write_text(text)
    else:
        assert path.read_text()==text
    for row in data["results"]:
        print(row["train"],row["test"],row["menu"],row["mean"],row["noisyCalls"])
