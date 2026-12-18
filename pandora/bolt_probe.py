"""Reproduce the two competing predictions for #306 without changing the learner."""
import json
import subprocess
from .genesis_bolt import FILES, ROOT, SEEDS, dna, live, world


def run(seed, reverse):
    manifest, parent, lessons, _ = world(seed, reverse)
    card = dna.write(parent)
    saved = live(card, lessons=lessons)["saved"]
    assert not saved["memory"]["contacts"]
    pairs = []
    for i in range(0, 24, 6):
        cues = [m["cue"] for m in manifest[i:i+6]]
        a = next(x for x in lessons if x["cue"] == cues[0])
        b = next(x for x in lessons if x["cue"] in cues[1:])
        pairs.append([dict(a, slope=-a["slope"]), b])
    probe = "pandora/bolt_probe.mjs"
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in (*FILES, probe)], probe]
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=180, input=json.dumps(
        dict(board=dna.grow(card), saved=saved, pairs=pairs)).encode()))


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(lambda p: run(*p), [(i,r) for i in SEEDS for r in (False,True)]))
    for n in (1, 3, 6):
        for flat in (True, False):
            batch = [x for group in rows for x in group if x["dose"] == n and x["flat"] == flat]
            assert len(batch) == 24
            print(n, "flat" if flat else "uphill", sum(bool(x["contacts"]) for x in batch),
                  {key:sum(x[key] > 0 for x in batch)
                   for key in ("immediate","cut","other","frozen","practiced","otherAfter","reset")},
                  "over10cm", sum(x["travel"] > 10 for x in batch),
                  "cm", [round(f(x["travel"] for x in batch),3) for f in (min,max)])
    print(json.dumps(rows[0][1]))
