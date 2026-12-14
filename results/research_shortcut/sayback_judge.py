"""Say-back scoring. `pack` writes the blind judge's sheet (true and shifted pairs,
shuffled, unlabeled); `score` reads the judge's marks and prints the table.

    python results/research_shortcut/sayback_judge.py pack  SHEET.json KEY.json
    python results/research_shortcut/sayback_judge.py score MARKS.json KEY.json
"""
import json, random, sys
from collections import defaultdict
from pathlib import Path
H = Path(__file__).parent
qs = json.loads((H / "questions.json").read_text())
SHIFT = 7
if sys.argv[1] == "pack":
    rng = random.Random(20261214)
    items, key = [], {}
    for r in "AB":
        sb = json.loads((H / f"sayback_reader{r}.json").read_text())
        for i, q in enumerate(qs):
            for arm in ("true", "shifted"):
                src = q if arm == "true" else qs[(i + SHIFT) % len(qs)]
                items.append((q, r, arm, sb[src["id"]]))
    rng.shuffle(items)
    sheet = []
    for n, (q, r, arm, text) in enumerate(items):
        iid = f"i{n:03d}"
        key[iid] = dict(q=q["id"], reader=r, arm=arm, kinds=[k for k, _ in q["clauses"]])
        sheet.append(dict(item=iid, text=text, statements=[c for _, c in q["clauses"]]))
    Path(sys.argv[2]).write_text(json.dumps(sheet, indent=1))
    Path(sys.argv[3]).write_text(json.dumps(key, indent=1))
    print(len(sheet), "items,", sum(len(s["statements"]) for s in sheet), "marks")
else:
    marks = json.loads(Path(sys.argv[2]).read_text()); key = json.loads(Path(sys.argv[3]).read_text())
    tot = defaultdict(lambda: [0, 0]); per = {}
    for iid, k in key.items():
        m = marks[iid]; assert len(m) == len(k["kinds"]), iid
        for j, (kind, v) in enumerate(zip(k["kinds"], m)):
            for name in (kind, "all"):
                t = tot[(k["arm"], k["reader"], name)]; t[0] += int(bool(v)); t[1] += 1
            per[(k["arm"], k["reader"], k["q"], j)] = int(bool(v))
    for arm in ("true", "shifted"):
        print(arm)
        for name in ("topic", "aim", "source", "bound", "all"):
            a, b = tot[(arm, "A", name)], tot[(arm, "B", name)]
            print(f"  {name:7s} reader A {a[0]:2d}/{a[1]:2d}   reader B {b[0]:2d}/{b[1]:2d}   both {a[0]+b[0]:3d}/{a[1]+b[1]:3d} = {100*(a[0]+b[0])/(a[1]+b[1]):.0f}%")
    same = sum(per[("true", "A", q, j)] == per[("true", "B", q, j)] for (arm, r, q, j) in per if arm == "true" and r == "A")
    n = sum(1 for (arm, r, q, j) in per if arm == "true" and r == "A")
    print(f"readers agree on {same}/{n} clauses")
    print("lost by both readers:")
    for q in qs:
        for j, (kind, c) in enumerate(q["clauses"]):
            if not per[("true", "A", q["id"], j)] and not per[("true", "B", q["id"], j)]:
                print(f"  {q['id']} [{kind}] {c}")
    whole = sum(all(per[("true", r, q["id"], j)] for j in range(len(q["clauses"]))) for q in qs for r in "AB")
    print(f"questions that came back whole: {whole}/{2*len(qs)} readings")
