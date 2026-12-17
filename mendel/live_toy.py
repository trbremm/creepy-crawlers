"""Mendel adapter for the live Chorus material and its DaVinci projection."""
import json
from pathlib import Path

from . import chorus
from .toy import digest
from volumes.chorus_export import board_json

VERSION = "live-chorus-v1"
ROOT = Path(__file__).resolve().parents[1]
SOLVER = ROOT / "docs/volume/chorus.mjs"
STYLES = ("pen", "facets")
# Only research arms implemented and replayed by the browser solver.
ARMS = ("moving", "time", "space", "fixed", "homeo_slow", "moving_comm",
        "shuffled", "incoherent", "walsh")


def options(inputs):
    request = json.loads(inputs["request.json"])
    card = request["card"]
    if request.get("operation") != "pandora/chorus.py" or card.get("format") != chorus.FORMAT:
        raise ValueError("No live adapter for this research card. Expected pandora/chorus.py and chorus-v1")
    if not 16 <= card["points"] <= 4000 or not 1 <= card["neighbours"] < min(65, card["points"] - 1):
        raise ValueError("Unsupported live cloud size")
    if "ladder" in card or len(card["periods"]) != 4 or any(p <= 0 for p in card["periods"] + card["comm_periods"] + card["wavelengths"]):
        raise ValueError("Expected the four-harmonic Chorus card")
    if any(not 1 <= lag <= 8 for term in card["parities"] for lag in term):
        raise ValueError("Browser history holds eight bits")
    best = json.loads(inputs["best.json"])
    choices = {}
    for arm in ARMS:
        if arm in card["arms"] and arm in best:
            setting = best[arm]
            gain, spread = setting["centre"], setting["spread"]
            if not (0 < gain <= 4 and 0 <= spread <= 1):
                raise ValueError("Invalid measured setting")
            choices[arm] = dict(centre=gain, spread=spread)
    if not choices:
        raise ValueError("No measured arm with a browser solver")
    return card, choices


def select(inputs, ask):
    card, choices = options(inputs)
    prompt = dict(study=inputs["README.md"][:700], points=card["points"], measured=choices)
    choices_text = " | ".join(json.dumps(a) for a in choices)
    reply = ask("Design a live toy about how a tap travels through a linked cloud. "
                "Pick one measured material from the supplied arms, then one DaVinci "
                "drawing style, pen for ink or facets for coloured planes. Reply with arm and style.",
                json.dumps(prompt, ensure_ascii=False), 20,
                grammar=f'root ::= ({choices_text}) " " ("pen" | "facets")').strip()
    if reply not in {f"{arm} {style}" for arm in choices for style in STYLES}:
        raise ValueError("Hive choice outside the live toy grammar")
    arm, style = reply.split()
    return dict(version=VERSION, arm=arm, style=style, threshold=0.15, window=40,
                inputs={k: digest(v) for k, v in inputs.items()})


def express(genes, inputs):
    if set(genes) != {"version", "slug", "date", "arm", "style", "inputs", "threshold", "window"} or genes["version"] != VERSION:
        raise ValueError("Invalid live toy genome")
    if genes["inputs"] != {k: digest(v) for k, v in inputs.items()}:
        raise ValueError("Live research inputs changed. Review them and repeat --grow --live")
    card, choices = options(inputs)
    arm, style = genes["arm"], genes["style"]
    if arm not in choices or style not in STYLES:
        raise ValueError("Unsupported material or DaVinci style")
    threshold, window = genes["threshold"], genes["window"]
    if type(threshold) not in (int, float) or not .001 <= threshold <= 1:
        raise ValueError("Invalid lantern threshold")
    if type(window) is not int or not 2 <= window <= 200:
        raise ValueError("Invalid measurement window")
    setting = choices[arm]
    board = board_json(chorus.grow(dict(card, arms=[arm], spread=setting["spread"])))
    # Normalize insignificant BLAS roundoff when rebuilding on another machine.
    for key, values in board.items():
        if isinstance(values, list) and values and type(values[0]) is float:
            board[key] = [round(v, 11) for v in values]
    spec = dict(slug=genes["slug"], date=genes["date"], kind="toy", level="volume",
                title="Wake the lantern", card="volume-chorus", source="request.json", notes="README.md",
                blurb="Tap the cloud outside the ring. Can you send a ripple far enough to light the lantern?",
                journal="A tap enters a running Chorus volume. The lantern measures how far its effect travels.",
                limit="A live material experiment. The lantern, tap and scoring rule are supplied by the toy. "
                      "The cloud has no goal or trained controller.",
                method=f"Mendel grew {board['n']:,} points with {board['k']} neighbours each from seed {card['seed']}. "
                       f"The {arm.replace('_', ' ')} setting uses gain {setting['centre']} and spread {setting['spread']} "
                       "from best.json. On each tap a copy continues without the pulse, with identical bits and noise. "
                       "Beads swell where the two states diverge. The lantern lights if its absolute difference "
                       f"reaches {threshold} within {window} ticks. The copy only measures. "
                       "Each tap adds a one-tick push to points within 62 drawing units, fading to zero at the rim. "
                       "The seeded background uses the card’s noise scale and a new stream of bits.",
                controls=[dict(id="world", label="Background", values=[0, 1], captions=["Quiet", "Loud"]),
                          dict(id="power", label="Tap strength", min=1, initial=6, max=10)])
    spec["try"] = "Tap just beyond the ring. Watch the beads swell as the pulse travels. Each tap starts a new attempt and advances one tick, even on pause."
    data = dict(board=board, genome=genes, centre=setting["centre"])
    # Classic script for file://. Only bundle our checked-in solver, never code from the research folder.
    solver = SOLVER.read_text(encoding="utf8").replace("export function ", "function ").replace("export const ", "const ")
    view = Path(__file__).with_name("live_chorus.js").read_text(encoding="utf8")
    renderer = "// Generated by Pandora from docs/volume/chorus.mjs and mendel/live_chorus.js.\n"
    return spec, renderer + "(() => {\n'use strict';\n" + solver + "\n" + view + "\n})();\n", data
