"""Offline WordNet meal. See genesis/LICENSE for Princeton WordNet 3.0."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess
import zipfile

from mendel import ouro_meal
from pandora.eat import ROOT, SEEDS, digest, food

UP = {"accelerator": ("04147495", "scientific_instrument"),
      "acoustic_device": ("03183080", "device"),
      "adornment": ("03169390", "decoration"),
      "airfoil": ("03183080", "device")}
ALIAS = {"induction_accelerator": "betatron", "ear_trumpet": "hearing_aid",
         "trinket": "bangle", "tailplane": "horizontal_stabilizer"}


def audit(path):
    src = json.loads((ROOT/"genesis/slice.json").read_bytes())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == src["archive_sha256"]
    with zipfile.ZipFile(path) as archive:
        raw = archive.read("wordnet/data.noun")
    assert hashlib.sha256(raw).hexdigest() == src["noun_sha256"]

    def row(offset):
        i = int(offset)
        return raw[i:raw.index(b"\n", i)].decode("ascii").split("|")[0]

    found = set()
    for f in src["families"]:
        p = f["parent"]
        offset, lemma = UP[p["lemma"]]
        assert row(p["id"]).split()[4] == p["lemma"]
        assert f" @ {offset} n 0000 " in row(p["id"])
        assert row(offset).split()[4] == lemma
        for m in f["members"]:
            line = row(m["id"])
            assert " @ "+p["id"]+" n 0000 " in line
            fields = line.split()
            assert fields[4] == m["lemma"]
            for alias, name in ALIAS.items():
                if name == m["lemma"]:
                    assert alias in fields[4:4+2*int(fields[3], 16):2]
                    found.add(alias)
    assert found == set(ALIAS)


def worker(board, jobs):
    paths = ["ouroboros/meal.mjs", "volumes/ouro_temporal.mjs", "volumes/voice.mjs"]
    return json.loads(subprocess.check_output(
        ["node", "--permission", *["--allow-fs-read="+p for p in paths], paths[0]],
        input=json.dumps(dict(board=board, jobs=jobs), allow_nan=False).encode(),
        cwd=ROOT, timeout=60))


def study(seed):
    text = food("wordnet") + "".join(f"A {p} is a kind of {v}.\n" for p, (_, v) in UP.items())
    meal = digest(text)
    assert not meal["skipped"] and not meal["conflicts"] and len(meal["nested"]) == 4
    facts = {f["child"]: f["parent"] for f in meal["facts"]}
    leaves = sorted(facts.keys() - set(facts.values()))
    names = sorted(set(facts) | set(facts.values()))
    assert len(leaves) == 24 and len(names) == 31
    board = ouro_meal.grow(ouro_meal.write())
    rng = random.Random(seed)
    ports = rng.sample(board["sites"], len(names)+2)
    addr = dict(zip(names, ports))
    noise, unknown = ports[-2:]
    order = sorted(facts)
    rng.shuffle(order)
    changed = facts.copy()
    changed["accelerator"], changed["adornment"] = facts["adornment"], facts["accelerator"]

    def stream(mode):
        events = [None]*len(order) if mode == 'front' else []
        for term in order:
            value = (changed if mode == "swap" else facts)[term]
            pair = [addr[term], addr[value]]
            if mode == "omit" and term not in leaves:
                pair = [None, None]
            if mode == "intruder":
                pair.insert(1, noise)
            events.extend(pair)
            if mode not in ("joined", "front"):
                events.append(noise if mode == "period" else None)
        return events

    modes = ["separated", "joined", "intruder", "omit", "swap", "period", "front"]
    weights = worker(board, [dict(stream=stream(m)) for m in modes])
    aliases = [s.replace("_", " ") for s in ALIAS.values()]
    # The dictionary is an external lexical aid. Test it separately.
    def normalize(s):
        return s.replace("_", " ")

    lexicon = {normalize(a): normalize(k) for a,k in ALIAS.items()}
    def ask(term, lookup):
        return addr.get(lookup.get(term, term), unknown)

    queries = [addr[k] for k in leaves]
    queries += [ask(a, lexicon) for a in lexicon] + [ask(a, {}) for a in lexicon] + [unknown]
    jobs = [dict(contacts=c, queries=queries) for c in weights]
    results = worker(board, jobs + [dict(jobs[0], disconnect=True)])
    scores = {}
    for mode, answers in zip(modes+["cut"], results):
        assert answers[-5:] == [[None, None]]*5
        truth = changed if mode == "swap" else facts
        first = [addr[facts[k]] for k in leaves]
        second = [addr[truth[facts[k]]] for k in leaves]
        direct = sum(a == t for (a,b),t in zip(answers, first))
        two = sum(b == t for (a,b),t in zip(answers, second))
        silent = sum(b is None for a,b in answers[:24])
        scores[mode] = [direct, two, silent]
    scores["changed"] = [sum(a[i]!=b[i] for a,b in zip(results[0][:24], results[4][:24]))
                         for i in (0,1)]
    scores["aliases"] = sum(b == addr[facts[facts[k]]] for k,(_,b) in zip(aliases,results[0][24:]))
    assert results[1] == results[6]
    scores["period_picks"] = sum(b == noise for _,b in results[5][:24])
    scores["joined_leaf"] = sum(b in {addr[k] for k in leaves} for _,b in results[1][:24])
    scores["contacts"] = sum(map(len, weights[0]))
    return scores


def check(seed, scores):
    assert scores["separated"] == scores["swap"] == [24, 24, 0]
    assert scores["changed"] == [0, 12] and scores["contacts"] == 28
    assert scores["omit"] == [24, 0, 24] and scores["cut"] == [0, 0, 24]
    assert scores["period"] == [24, 0, 0] and scores["period_picks"] == 24
    assert scores["intruder"] == [0, 0, 0] and scores["aliases"] == 4
    expected = {127: 0, 131: 0, 137: 6}[seed]
    assert scores["joined"] == scores["front"] == [24, expected, 0]
    assert scores["joined_leaf"] == 24 - expected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        try:
            ouro_meal.grow(dict(ouro_meal.write(), answers=[]))
        except ValueError:
            pass
        else:
            raise AssertionError("unexpected genome field accepted")
    if args.audit:
        audit(args.audit)
    for seed in SEEDS:
        scores = study(seed)
        print(seed, json.dumps(scores))
        if args.check:
            check(seed, scores)
