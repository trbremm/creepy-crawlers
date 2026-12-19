"""Reviewed bindings. The payload is data, never a program supplied by a study."""
import json
from html import escape
from mendel.experiment import load, require

# Reuse the complete running instrument instead of copying its controller.
LIVE = {
    "2026-12-17-2002-ship-the-whole-site-through-argiope-without": "volume/smooth.html",
    "2026-12-17-2113-can-highlife-infer-which-sensors-can-trade": "argiope/play.2026-12-17-2110-highlife-from-nine-raw-cells-through-a-live.html",
    "2026-12-17-2232-project-erasure-highlife-without-a-handwritten": "argiope/play.2026-12-17-2110-highlife-from-nine-raw-cells-through-a-live.html",
    "2026-12-17-2258-erasure-audit-of-the-meadow-and-flight-consumers": "fly/rhythm.html",
    "2026-12-17-2258-erasure-fatigue-latch-without-hidden-reset": "decide/index.html",
    "2026-12-17-2258-erasure-fly-pursuit-through-a-trained-live": "fly/rhythm.html",
    "2026-12-17-2339-erasure-fly-steering-and-altitude-school": "fly/rhythm.html",
    "2026-12-17-2340-erasure-second-pass-live-controls-audit": "fly/rhythm.html",
    "2026-12-17-2345-when-does-the-address-disappear": "two-rings/index.html",
    "one-description": "volume/checkerboard.html",
}

TOOLS = {
    "causal-dream": "dream",
    "wing-modes": "modes",
    "escher-wings": "wings",
    "escher-mosaic": "mosaic",
    "escher-paper": "paper",
    "2026-12-17-2222-escher-wording": "verb",
    "2026-12-17-2250-pandora-storage-maintenance": "bytes",
    "2026-12-17-2339-erasure-learns-rest-levels-and-gain-from": "rest",
    "2026-12-18-0006-replaying-a-trace-before-trusting-its-label": "pose",
    "2026-12-18-0742-aurora": "trail",
    "2026-12-18-0758-hive-school": "school",
    "2026-12-18-0846-pandora-remembers-local-obstacles-and-replays": "order",
    "genesis-address": "waves", "pandora-cognition": "recall",
    "pandora-counterexamples": "repair", "reading-the-swap": "swap",
    "thiago-pilot": "recent", "thiago-retention": "return",
}

INPUTS = dict(rest="erasure/rest/readout.json", trail="frankenbolt-aurora/fresh.json",
              waves="genesis/lesson-address.json", recall="pandora/cognition-study.json",
              repair="pandora/recovery-study.json", **{"return": "thiago/retention.json"})


def payload(root, g):
    kind = TOOLS.get(g["id"], "match")
    data = {}
    if kind in INPUTS:
        path = INPUTS[kind]
        require(path in g["sources"], f"{g['id']} needs cited data {path}")
        src = load(root/path)
        if kind == "rest":
            data = {k: src[k] for k in ("on","off")}
        if kind == "waves":
            data = {str(r["seed"]):r["waves"] for r in src}
        if kind == "trail":
            data = [dict(seed=r["seed"], terrain=r["terrain"],
                         arms={a:[v["places"],v["stalls"]] for a,v in r["results"].items()}) for r in src]
        if kind in ("recall", "repair"):
            data = {k:src["exam"][k]["truth"] for k in
                    (("analogy","menu","phrase") if kind=="recall" else ("pair","triple","decoy","single"))}
            require(all(len(t)==32 and all(type(b) is bool for b in t) for t in data.values()), "invalid recall table")
        if kind == "return":
            data = {name:{arm:src["scores"][name][arm]["afterReturnCorrect"]
                          for arm in ("adaptive","erase","rotate","noRhythm")}
                    for name in ("return","falseReturn")}
    if kind == "paper":
        from mendel import escher
        data = load(root/"escher/paper/11-memory.json")
        pupil=load(root/"escher/sketch/space-29.json")
        from mendel import ink_eye
        focus=load(root/"escher/sketch/focus-29.json")
        rough=load(root/"escher/sketch/eye-29.json")
        parent=load(root/"escher/sketch/piece-29.json")
        data["inkEye"]=dict(board=ink_eye.grow(focus["gene"]),
                            hand=parent["school"]["state"],saved=rough["state"],focus=focus["focus"],
                            goal=load(root/"escher/sketch/references.json")[1])
        data["scale"]={}
        for variant in ("outline","join","tips","waves","late","piece"):
            record=load(root/f"escher/sketch/{variant}-29.json")
            data["scale"][variant]=dict(moves=record["test"]["moves"],
                eyes=[dict(organ=escher.grow(escher.retina(s["seed"])),state=s)
                      for s in record["fine"]])
        data["sketch"]=dict(log=pupil["test"]["exam"]["live"]["log"],
                            eyes=[dict(organ=escher.grow(escher.retina(state["seed"])),state=state)
                                  for state in pupil["audit"]])
        from mendel import artist_pair
        from mendel import cajal
        from pandora.rock_look import POINTS
        observer=load(root/"cajal/stopping/11.json")
        data["observer"]=dict(board=cajal.grow(observer["genome"]),
                              saved=observer["checkpoints"]["live"],points=POINTS)
        stone=load(root/"escher/pebble/stone.json")
        data["stone"]=dict(board=artist_pair.grow(artist_pair.write(11)),
                           **{key:stone[key] for key in ("ids","signals","frozen","birth")})
        data["board"] = escher.grow(data.pop("gene"))
    if kind == "mosaic":
        from mendel import escher
        data = load(root/"escher/mosaic/11-memory.json")
        data["board"] = escher.grow(data.pop("gene"))
        bend = load(root/"escher/mosaic/11-bend.json")
        data["corner"] = escher.grow(bend["gene"])
        data["elbow"] = bend["ink"]
        rows = load(root/"escher/mosaic/cases.json")
        data["samples"] = [rows[i]["pixels"] for i in [2,269,1,261,16,0]]
    if kind in ("wings","dream"):
        from mendel import escher
        data = load(root/"escher/wings/11-memory.json")
        old = load(root/"escher/mosaic/11-memory.json")
        require(data["gene"]==old["gene"], "incompatible bridge")
        data["board"] = escher.grow(data.pop("gene"))
        data["memory"]["bridge"] = old["ink"]
        data["pictures"] = load(root/"escher/wings/specimens.json")
        if kind == "wings":
            from mendel import artist_pair
            data["duet"]=dict(board=artist_pair.grow(artist_pair.write(11)),
                              saved=load(root/"escher/duet/11-contacts.json"),
                              art=load(root/"escher/duet/plate.json"))
            data["studies"]={}
            for study in ("relation","future"):
                folder=root/"escher/ink"/study
                trials=load(folder/"plates.json")
                data["studies"][study]=dict(
                    plates={key:{k:v[k] for k in ("w","h","snap")} for key,v in trials.items()},
                    scores=load(folder/"scores.json")["Comet"]["11"])
            for study in ("inquiry","rest"):
                folder=root/"escher/ink"/study
                trials=load(folder/"plates.json")
                metrics=load(folder/"scores.json")["Comet"]["11"]
                data["studies"][study]=dict(
                    plates={key:{k:v[k] for k in ("w","h","snap")} for key,v in trials.items()},
                    scores={key:v["frames"] for key,v in metrics.items()},
                    rests={key:sum(bool(q.get("rest")) for q in v["log"]) for key,v in trials.items()})
            territory=root/"escher/ink/calibrated"
            reed=load(territory/"Reed-47.json")
            data["reedPrints"]={k:dict(w=reed[k]["w"],h=reed[k]["h"],ink=reed[k]["snap"][-1]["ink"])
                                for k in ("area","motor","sameTime")}
            trial=reed["area"]
            data["patch"]=dict(board=artist_pair.grow(artist_pair.write(47,routing=True)),
                               brain=load(territory/"47.json")["brains"]["area"],
                               w=trial["w"],h=trial["h"],frames=[])
            for j,t in ((3,24),(4,32)):
                q=trial["log"][t]
                data["patch"]["frames"].append(dict(ink=trial["snap"][j]["ink"],
                    x=q["x"],y=q["y"],pressure=q["signals"]["pressure"]))
            data["regions"]=load(root/"escher/butterfly/regions.json")
            data["butterfly"]=load(root/"escher/butterfly/plate.json")
            data["rank"]=load(root/"escher/time/11-rank.json")
            data["branches"] = [c["frame"] for c in load(root/"escher/wings/mixed.json")]
        else:
            from mendel import causal_dream, dream_search
            twins=load(root/"escher/dream/audit-11.json")["twins"]
            data=dict(artists=data,board=causal_dream.grow(causal_dream.write(11,2)),
                      search=dream_search.grow(dream_search.write(11)),
                      prior=load(root/"escher/dream/search/primary.json")["runs"]["11"]["trained"],
                      rooms=twins["worlds"],rest=[r["base"] for r in twins["passive"]["log"]])
    if kind == "modes":
        data = dict(trials=load(root/"escher/wing_modes.json"),
                    pictures=load(root/"escher/wings/specimens.json"))
    if kind == "match":
        data = g["claims"]
    return dict(kind=kind, data=data)


def draw(root, g, style):
    from .render import nav, page, SCRIPTS
    spec = payload(root, g)
    body = json.dumps(spec, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
    scripts = SCRIPTS["record"]
    inline = ""
    if spec["kind"] == "modes":
        scripts = ["style/pyro.js","argiope/wing-modes.js"]
    if spec["kind"] in ("paper","mosaic","wings","dream"):
        name = spec["kind"]
        # Bundle the same three modules for file:// play. Only reviewed
        # repository paths can supply code, never experiment data.
        scripts = ["style/pyro.js"]
        def module(path):
            require(path in g["sources"], "missing paper dependency")
            return "\n".join(line.removeprefix("export ") for line in
                             (root/path).read_text(encoding="utf8").splitlines()
                             if not line.startswith("import "))
        source = ("const tissue=(()=>{\n"+module("volumes/voice.mjs")+"\nreturn tissue;})();\n"
                  +module("volumes/escher.mjs")+"\n")
        if name == "dream":
            source += ("const searchMind=(()=>{\n"+module("volumes/dream_search.mjs")
                       +"\nreturn grow;})();\nconst investigator=(()=>{\n"+module("volumes/causal_dream.mjs")
                       +"\nreturn investigator;})();\nconst world=(()=>{\n"
                       +module("pandora/causal_dream.mjs")+"\nreturn {tick,run};})();\n"
                       +"const plate=(()=>{\n"+module("pandora/escher_wings.mjs")+"\n"
                       +module("escher/dream_plate.js")+"\nreturn artist;})();\n")
        else:
            source += module(f"pandora/escher_{name}.mjs")+"\n"
        source += module(f"escher/{name}.js")
        if name=="paper":
            source += ("(()=>{\nconst retina=develop;\n"
                       +"const developEye=(()=>{\n"+module("volumes/cajal_stop.mjs")+"\nreturn develop;})();\n"
                       +module("volumes/sketch.mjs")+"\n"
                       +module("volumes/ink_eye.mjs").replace("eye=develop(","eye=developEye(")+"\n"
                       +module("pandora/sketch.mjs").split("function draw(")[0]
                       +module("pandora/outline.mjs").split("function frame(")[0]
                       +module("pandora/ink_eye.mjs")+"\n"+module("escher/ink_eye.js")+"\n})();\n")
            source += ("(()=>{\n"+module("pandora/sketch.mjs")+"\n"
                       +module("pandora/outline.mjs").split("function frame(")[0]
                       +module("escher/sketch.js")+"\n})();\n")
            source += "(()=>{\n"+module("volumes/artist_pair.mjs")+"\n"+module("escher/pebble.js")+"\n})();\n"
            source += ("(()=>{\n"+module("volumes/artist_pair.mjs")+"\n"+module("volumes/cajal_stop.mjs")
                       +"\n(()=>{\n"+module("pandora/rock_look.mjs")+"\n"+module("escher/rock_look.js")+"\n})();})();\n")
        if name=="wings":
            source += "(()=>{\n"+module("volumes/artist_pair.mjs")+"\n"+module("escher/duet.js")+"\n"+module("escher/butterfly.js")+"\n})();\n"
            source += "(()=>{\n"+module("pandora/escher_time.mjs")+"\n"+module("escher/time.js")+"\n})();\n"
            source += module("escher/ink.js")+"\n"
            source += "(()=>{\n"+module("davinci/grounds.mjs")+"\n"+module("escher/tide.mjs")+"\n"+module("escher/atlas.js")+"\n})();\n"
            source += "(()=>{\n"+module("volumes/artist_pair.mjs")+"\n"+module("escher/territory.mjs")+"\n"+module("escher/territory.js")+"\n})();\n"
        inline = "<script>(()=>{\n"+source+"\n})();</script>"
    return page(g["title"], f"""<main class="cc-wide">
<p class="cc-kicker">Argiope · Experiment bench</p>
<h1 class="cc-title">{escape(g["title"])}</h1>
<p class="cc-lede">{escape(g["question"])}</p>
<div class="cc-toy"><div class="cc-stage">
<canvas id="trial" width="900" height="510" aria-label="Comparison of the selected inputs"></canvas>
<p id="reading" class="cc-note" aria-live="polite"></p></div>
<div class="cc-side"><p class="cc-kicker" id="mode"></p><p id="instruction"></p>
<form id="settings"></form><button type="button" class="cc-btn" id="restore">Start over</button>
{nav(g, style, False)}</div></div>
<script id="trial-data" type="application/json">{body}</script></main>{inline}""",
                scripts, "trial")
