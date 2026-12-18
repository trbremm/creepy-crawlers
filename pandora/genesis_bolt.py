"""Ground a small WordNet slice in the rolling twin. No hardware adapter."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import random
import subprocess

from mendel import genesis_bolt as dna
from .genesis import layout

ROOT = Path(__file__).resolve().parents[1]
GOAL = "What happens if we give the best version of genesis a body to grow into? What will all that natural language connected through a body like bolt do? (hypervolume brain only)"
PORT = "The llm's can help from outside when genesis doesn't know something. Effectively giving it a natural language communication organ"
SEEDS = (11, 29, 47)
FILES = ("pandora/genesis_bolt.mjs", "volumes/genesis_bolt.mjs", "volumes/lesson_growth.mjs",
         "volumes/genesis.mjs", "volumes/voice.mjs", "docs/sphero/twin.mjs")


def nomenclature():
    families = json.loads((ROOT/"genesis/slice.json").read_bytes())["families"]
    return {m["id"]: (m["lemma"].replace("_", " "), f["parent"]["lemma"].replace("_", " "))
            for f in families for m in f["members"]}


def exchange(card, seed, cue, answer=None):
    """Translate a volume request at a stop. A reply can restore one audited spring."""
    manifest, parent = layout(seed)
    if card["parent"] != parent or cue not in card["absent"]:
        raise ValueError("Unbound question")
    row = next(x for x in manifest if x["cue"] == cue)
    word, family = nomenclature()[row["node"]]
    if answer is None:
        return f'What kind of thing is "{word}" in this dictionary?'
    allowed = [f"{word} is a kind of {family}.", f"{word} belongs to the {family} family."]
    if type(answer) is not str or answer.strip().casefold() not in [s.casefold() for s in allowed]:
        raise ValueError("Expected one verified noun relationship")
    return dna.restore(card, cue)


def live(card, state=None, lessons=(), exam=(), **cuts):
    payload = dict(board=dna.grow(card), state=state, lessons=lessons, exam=exam, **cuts)
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in FILES], FILES[0]]
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=120,
                      input=json.dumps(payload, allow_nan=False).encode()))


def world(seed, reverse):
    manifest, parent = layout(seed)
    lessons, exam = [], []
    for i, row in enumerate(manifest):
        direction = 1 if bool((i//6)%2) != reverse else -1
        (exam if row["exam"] else lessons).append(dict(cue=row["cue"], slope=direction))
    random.Random(seed).shuffle(lessons)
    return manifest, parent, lessons, exam


def score(tests, targets):
    assert len(tests) == len(targets)
    first = arrived = silence = 0
    travel = []
    for r, t in zip(tests, targets):
        assert r["cue"] == t["cue"]
        row = r["trace"]
        first += row[0][1]*t["slope"] > 0
        silence += row[0][0] == 0
        travel.append(round(100*row[-1][2]*t["slope"], 4))
        arrived += travel[-1] > 10
    return dict(first=first, reached=arrived, silent=silence, cm=travel)


def trial(seed, reverse):
    manifest, parent, lessons, exam = world(seed, reverse)
    hidden = [t["cue"] for t in exam]
    card = dna.write(parent)
    broken = dna.write(parent, hidden)
    a = live(card, lessons=lessons, exam=exam)
    saved = a["saved"]
    mid = live(card, lessons=lessons[:8])
    resumed = live(card, mid["saved"], lessons[8:], exam)
    if saved != resumed["saved"] or a["tests"] != resumed["tests"]:
        raise ValueError("Restart drift")
    # Withhold the held-out springs from birth. They cannot influence teaching.
    missing = live(broken, lessons=lessons, exam=exam)
    if missing["saved"] != saved or missing["digest"] != a["digest"]:
        raise ValueError("Withholding changed practice")
    replies = json.loads((ROOT/"genesis/bolt/answers.json").read_bytes())
    repaired, questions = broken, []
    for record in missing["tests"]:
        cue = record["ask"]
        q = exchange(repaired, seed, cue)
        name = nomenclature()[next(x["node"] for x in manifest if x["cue"] == cue)][0]
        repaired = exchange(repaired, seed, cue, replies[name])
        questions.append(q)
    helped = live(repaired, saved, exam=exam)
    if helped["tests"] != a["tests"] or repaired != card:
        raise ValueError("Repair did not restore the trajectory")
    # Rotate held-out sites to the opposite family, preserving every degree.
    swapped = dna.write(dict(parent, contacts=parent["contacts"].copy()))
    for i, cue in enumerate(hidden):
        swapped["parent"]["contacts"][cue] = parent["contacts"][hidden[(i+2)%8]]
    dark = live(card, lessons=lessons, exam=exam, cut=True)
    fixed = live(card, lessons=lessons, exam=exam, arm="fixed")
    # Revisit one practiced member per family with the light reversed.
    odd = [dict(cue=x["cue"], slope=-x["slope"]) for x in lessons
           if x["cue"] in {m["cue"] for m in manifest[::6]}]
    changed = live(card, saved, odd*3, odd)
    def grade(result):
        return score(result["tests"], exam)
    return dict(seed=seed, reverse=reverse, firstLesson=a["first"], questions=questions,
                intact=grade(a), missing=grade(missing), restored=grade(helped),
                exchanged=grade(live(swapped, saved, exam=exam)), dark=grade(dark),
                familyOnly=grade(fixed), exception=score(changed["tests"], odd),
                extraSites=len(changed["saved"]["memory"]["contacts"]),
                tests=a["tests"], restart=True)


def study(request, out, verify=False):
    if request != GOAL:
        raise ValueError("Unexpected goal")
    folder = Path(out)
    if not verify:
        folder.mkdir(parents=True, exist_ok=False)
    def record(name, value):
        p = folder/(name+".json")
        if verify:
            if json.loads(p.read_bytes()) != value:
                raise ValueError("Replay mismatch "+name)
        else:
            with p.open("x", encoding="utf-8") as f:
                json.dump(value, f, indent=2, allow_nan=False)
                f.write("\n")
    files = (*FILES, "mendel/genesis_bolt.py", "mendel/genesis.py", "mendel/voice.py",
             "pandora/genesis.py", "pandora/genesis_bolt.py", "genesis/slice.json", "genesis/bolt/answers.json")
    record("request", dict(operation="pandora/genesis_bolt.py", request=request, followup=PORT,
           hardware=False, seeds=list(SEEDS), source={f:hashlib.sha256((ROOT/f).read_bytes().replace(
               b"\r\n", b"\n")).hexdigest() for f in files}))
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(lambda p: trial(*p), [(i,r) for i in SEEDS for r in (False,True)]))
    record("trials", results)
    summary = {k:{m:sum(r[k][m] for r in results) for m in ("first","reached","silent")}
               for k in ("intact","missing","restored","dark","exchanged","familyOnly","exception")}
    record("scores", summary)
    return summary


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Answer one question between offline trials")
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--index", type=int, choices=range(8), default=2)
    args = parser.parse_args()
    _, parent, lessons, exam = world(args.seed, args.reverse)
    prompt = [exam[args.index]]
    card = dna.write(parent, [prompt[0]["cue"]])
    before = live(card, lessons=lessons, exam=prompt)
    cue = before["tests"][0]["ask"]
    print(exchange(card,args.seed,cue), flush=True)
    restored = exchange(card,args.seed,cue,input())
    after = live(restored, before["saved"], exam=prompt)
    print("Signed travel along the lane (cm)", round(100*after["tests"][0]["trace"][-1][2],2))
