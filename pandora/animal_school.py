"""Pandora coordinates local reference selection, practice and a sealed exam."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random

from mendel import escher
from .escher_plate import (W, H, GRID, TILES, pigments, closest, sensors, assemble,
                           replay_tiles, print_actions)
from .escher_school import dump
from .escher_vision import session

CODES = ("tiles", "spot")
SEEDS = (11, 29, 47)


def camera(name):
    from .animal_hive import NAMES
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", args=["--disable-accelerated-2d-canvas"])
        page = browser.new_page(offline=True)
        version = browser.version
        rgb = page.evaluate("""([glyph,w,h])=>{
          const canvas=document.createElement('canvas');
          canvas.width=w; canvas.height=h;
          const c=canvas.getContext('2d');
          c.fillStyle='white'; c.fillRect(0,0,w,h);
          c.fillStyle='black'; c.font='52px "Segoe UI Emoji"';
          const m=c.measureText(glyph);
          c.fillText(glyph,(w+m.actualBoundingBoxLeft-m.actualBoundingBoxRight)/2,
                           (h+m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2);
          return Array.from(c.getImageData(0,0,w,h).data).filter((_,i)=>i%4!==3)
        }""", [NAMES[name], W, H])
        browser.close()
    if len(set(rgb)) < 2:
        raise ValueError("No visible reference")
    return list(zip(rgb[::3], rgb[1::3], rgb[2::3])), dict(
        browser=version, font="Segoe UI Emoji", rgb_sha256=hashlib.sha256(bytes(rgb)).hexdigest())


def split(seed):
    rng = random.Random(seed)
    train, check, exam = [], [], []
    for tile in TILES:
        groups = rng.sample(range(16), 16)
        for j, i in enumerate(tile):
            block = (j//16)*4 + j%8//2
            (check if block in groups[:2] else exam if block in groups[2:4] else train).append(i)
    return train, check, exam


def error(actions, palette, samples):
    total = sum(sum(abs(a-b) for a,b in zip(palette[actions[i]], rgb))
                for i, rgb in samples.items())
    return round(total/(3*len(samples)), 4)


def practice(board, seed, labels, code, shuffled=False):
    rng = random.Random(seed)
    inputs = sensors(code)
    jobs = []
    for tile in TILES:
        keep = [j for j,i in enumerate(tile) if i in labels]
        order = [j for _ in range(3) for j in rng.sample(keep, len(keep))]
        perm = dict(zip(keep, rng.sample(keep, len(keep))))
        lessons = [[inputs[j], labels[tile[perm[j] if shuffled else j]]] for j in order]
        jobs.append(dict(lessons=lessons, probes=inputs))
    results = session(board, jobs)
    return [r["state"] for r in results], [r["tests"] for r in results]


def teach(seed, examples, validation):
    gene = escher.contrast(seed)
    board = escher.grow(gene)
    palette = pigments(list(examples.values()))
    labels = {i: closest(p, palette) for i,p in examples.items()}
    candidates, scores = {}, {}
    for code in CODES:
        states, rows = practice(board, seed, labels, code)
        candidates[code] = (states, rows)
        scores[code] = error(assemble(rows), palette, validation)
    code = min(scores, key=scores.get)
    states, rows = candidates[code]
    pupil = dict(gene=gene, box=palette, code=code, states=states)
    return pupil, scores, rows, labels, {k: assemble(v[1]) for k,v in candidates.items()}


def controls(pupil, labels, rows):
    board = escher.grow(pupil["gene"])
    code = pupil["code"]
    inputs = sensors(code)
    naive, = session(board, [dict(probes=inputs)])
    _, scrambled = practice(board, pupil["gene"]["seed"], labels, code, shuffled=True)
    split_rows = session(board, [dict(saved=s, probes=inputs, cut=dict(split=True))
                                 for s in pupil["states"]])
    vote = []
    for tile in TILES:
        top = Counter(labels[i] for i in tile if i in labels).most_common(1)[0][0]
        vote.append([top]*64)
    def nearest(i):
        x,y = GRID[i]
        k = min(labels, key=lambda j: (GRID[j][0]-x)**2+(GRID[j][1]-y)**2)
        return labels[k]
    return dict(newborn=assemble([naive["tests"]]*len(TILES)),
                shuffled=assemble(scrambled), shifted=assemble(rows[1:]+rows[:1]),
                cut=assemble([r["tests"] for r in split_rows]), vote=assemble(vote),
                nearest=[labels[i] if i in labels else nearest(i) for i in range(len(GRID))])


def replay(path, output):
    pupil = json.loads(path.read_bytes())
    actions = replay_tiles(pupil)
    print_actions(output, actions, pupil["box"])
    return hashlib.sha256(bytes(actions)).hexdigest()


def run(folder, name):
    pixels, source = camera(name)
    report = dict(source=source, runs=[])
    for seed in SEEDS:
        train, check, exam = split(seed)
        def sample(ids):
            return {i:pixels[i] for i in ids}
        pupil, scores, rows, labels, drawings = teach(seed, sample(train), sample(check))
        actions = assemble(rows)
        saved = json.loads(json.dumps(pupil))
        if replay_tiles(saved) != actions:
            raise ValueError("Cold replay failed")
        drawings.update(controls(saved, labels, rows), selected=actions)
        if seed == SEEDS[0]:
            (folder/"pupil.json").write_text(json.dumps(pupil, separators=(",",":"))+"\n")
            for key in ("newborn", "selected", "shuffled", "nearest"):
                print_actions(folder/(key+".png"), drawings[key], pupil["box"])
        hidden = {k:error(v, pupil["box"], sample(exam)) for k,v in drawings.items()}
        result = dict(seed=seed, validation=scores, selected=pupil["code"], hidden=hidden,
                      counts=[len(train),len(check),len(exam)], restart=True,
                      action_sha256=hashlib.sha256(bytes(actions)).hexdigest(),
                      passed=all(hidden["selected"] < hidden[k] for k in ("newborn","shuffled","shifted")))
        report["runs"].append(result)
        print(result, flush=True)
        dump(folder/"scores.json", report)
    return report


def main(opts):
    if opts.output.exists() or (opts.controls and not opts.request):
        raise ValueError("Use a fresh destination and run intake controls only on a fresh request")
    if opts.replay:
        print(replay(opts.replay, opts.output))
        return
    opts.output.mkdir(parents=True)
    from .descriptions import load, SHA, HOME
    if opts.description:
        data = dict(source=SHA, selections=[load().read(opts.description)])
    elif opts.intake:
        data = json.loads(opts.intake.read_bytes())
    else:
        from .animal_hive import intake
        first = intake(opts.request, opts.output, opts.controls)
        data = json.loads((opts.output/"intake.json").read_bytes())
        if first == "NONE":
            record = load().read(opts.request)
            if record["relation"] == "young":
                data = dict(source=SHA, selections=[record], hive=data)
    if data.get("source") == SHA:
        (opts.output/"LICENSE").write_bytes((HOME/"LICENSE").read_bytes())
    dump(opts.output/"intake.json", data)
    name = data["selections"][0]["choice"]
    if name == "NONE":
        raise ValueError("No matching visual reference. Saved the unresolved request.")
    run(opts.output, name)
