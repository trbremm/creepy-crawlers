"""Candidate #821 reader. Run python -B -m insight.reread_contract from the repo root."""
import json
import subprocess

from pandora import read_gate, reread
from pandora.recipe_hive import Supplier, compose, execute
from . import ROOT, Shelf, catalog, growth, harvest, load


def measure(rows, trials):
    totals = {}
    for row, t in zip(rows, trials, strict=True):
        want = sum(row["answers"], [])
        mute = [None] * len(want)
        first = t["first"] == want
        same = t["same"]
        complete = (same and t["prefix"] and t["intact"] and first
                    and t["silent"] == t["again"] == t["restart"] == want)
        flags = dict(prefix=t["prefix"], same=same, first=first, silent=t["silent"] == want,
                     correct_despite_drift=first and not same, intact=t["intact"],
                     restart=t["restart"] == want, complete=complete,
                     cut_silent=t["cutFirst"] == mute, cut_stable=t["cutStable"],
                     late_cut_silent=t["cut"] == mute)
        for key, value in flags.items():
            totals[key] = totals.get(key, 0) + value
    return totals


GOAL = "repeat-reply"
PORTS = {"Ouroboros":"repeat-fit", "Mendel":"repeat-board",
         "Voice tissue":"repeat-gate", "Pandora":GOAL}
ANCHORS = {"pandora/reread.py", "pandora/reread.mjs", "pandora/read_gate.py",
           "mendel/return_seams.py", "volumes/return_seams.mjs",
           "ouroboros/reread/gate.json"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fit(ctx):
    state = reread.fit(ctx["seed"], "nine")
    require(state == load(reread.LAB/f"{ctx['seed']}-nine.json"), "motor fit changed")
    return state


def validate(ctx, state):
    return state, reread.dna.grow(state["gene"])


def practice(ctx, model):
    state, board = model
    gates = {arm: read_gate.calibrate(state, arm == "reverse")
             for arm in ("forward","reverse")}
    saved = load(reread.LAB/f"{ctx['seed']}-learned.json")
    require(dict(state,protect=gates["forward"]["protect"]) == saved, "learned state drift")
    reference = load(reread.LAB/"gate.json")[str(ctx["seed"])]
    require(all(gates[k] == reference[k] for k in gates), "calibration mismatch")
    return state, board, gates


def worker(packet):
    # dd6d18e02 examiner, kept apart from the shipped worker and its hash.
    files = ["insight/reread_twin.mjs","volumes/return_seams.mjs","volumes/voice.mjs"]
    return json.loads(subprocess.check_output(
        ["node","--permission",*["--allow-fs-read="+f for f in files],files[0]],
        input=json.dumps(packet,allow_nan=False).encode(), cwd=ROOT, timeout=300))


def examine(ctx, calibrated):
    pupil, board, gates = calibrated
    rows = reread.split(ctx["seed"])[1]
    packet = dict(board=board,links=pupil["links"],streams=[r["observations"] for r in rows])
    result = {"held":len(rows)}
    for arm,gate in gates.items():
        normal, forced = zip(*worker(dict(packet,protect=gate["protect"])),strict=True)
        result[arm] = dict(gate=gate,scores=measure(rows,normal))
        if arm == "forward":
            result["erosion"] = measure(rows,forced)
            erosion = forced
        else:
            result["reverse_matches_erosion"] = sum(
                a == b for a,b in zip(normal,erosion,strict=True))
    return result


OPS = (
    Supplier("repeat-fit","pandora/reread.py","repeat-fit",(),fit),
    Supplier("repeat-board","mendel/return_seams.py","repeat-board",("repeat-fit",),validate),
    Supplier("repeat-gate","pandora/read_gate.py","repeat-gate",("repeat-board",),practice),
    Supplier("repeat-test","insight/reread_twin.mjs",GOAL,("repeat-gate",),examine),
)


def passes(row):
    n = row["held"]
    f,r,e = row["forward"], row["reverse"], row["erosion"]
    a,b = f["scores"],r["scores"]
    return (n == 64 and f["gate"]["protect"] and not r["gate"]["protect"]
            and a["complete"] == a["cut_stable"] == e["silent"] == n
            and b["silent"] == b["same"] == e["same"] == row["reverse_matches_erosion"] == 0
            and all(s["cut_silent"] == s["late_cut_silent"] == n for s in (a,b,e)))


def compare(seed, plan):
    row = execute(plan,seed=seed)[GOAL]
    require(passes(row), f"gate or twin mismatch {seed}: {row}")
    require(not passes(dict(row,forward=row["reverse"],reverse=row["forward"])), "crossed gates")
    return row


def contract():
    """Compile and reload a provisional plan. Never publish from this test."""
    parts = load(ROOT/"experiments/seam-reread.json")
    before = {}
    for path in (growth.BASE,growth.GROWN):
        rel = path.relative_to(ROOT).as_posix()
        pinned = subprocess.check_output(["git","show",f"e8d821d68:{rel}"],cwd=ROOT)
        before[path] = load(path)
        require(before[path] == json.loads(pinned), f"prior shelf changed: {rel}")
    base, derived = before.values()
    book = growth.combine(ROOT,base,derived)
    require(len(book["studies"]) == 12, "wrong prior count")
    entries = catalog(ROOT)
    old = Shelf(entries,book)
    plan, = compose(GOAL,OPS)
    names, additions = growth.compile_plan(plan,book["recipes"])
    bindings = {k:[names[v],v] for k,v in PORTS.items()}
    # Only the generated layer is sorted on disk. Keep the manual shelf order.
    layer = json.loads(json.dumps(additions,sort_keys=True))
    candidate = dict(book,recipes={**book["recipes"],**layer})
    cold = Shelf(entries,json.loads(json.dumps(candidate)))
    restored = growth.replay(cold,GOAL,names[GOAL],OPS)
    require(restored == plan, "changed on restart")
    for key, study in book["studies"].items():
        ports = study["parts"]
        route = old.plan(list(ports),ports)
        require(route["status"]=="mapped" and cold.plan(list(ports),ports)==route,key)
    require(cold.plan(parts["parts"],bindings)["status"]=="mapped","candidate route")
    rules = list(harvest.templates(derived))
    row = dict(parts=parts["parts"],sources=parts["sources"],kind="authored")
    require(harvest.bind(row,rules)["status"]=="unmapped","already bound")
    rules.append((GOAL,ANCHORS,bindings))
    require(harvest.bind(row,rules).get("goal")==GOAL,"missing anchor")
    for source in ANCHORS:
        partial = dict(row,sources=set(row["sources"])-{source})
        require(harvest.bind(partial,rules)["status"]=="unmapped",source)
    return restored, dict(manual=len(base["studies"]),generated=len(derived["studies"]),
                          bindings=bindings,recipes=additions)


def main():
    plan, proof = contract()
    output = {"candidate":proof}
    for seed in (11,29,47):
        output[str(seed)] = compare(seed,plan)
    print(json.dumps(output,indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
