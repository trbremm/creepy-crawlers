"""Score port translations against the hand key (autobrain/translate/key.json, written before any model ran).

    python autobrain/translate/score.py                          # the designer's text parser (stand-in) only
    python autobrain/translate/score.py autobrain/out/ports.qwen3-1.7b-q8.json

Per field (in, out, steer_sign) and per prompt (A, B): right out of 40 port descriptions, and out of the 352 parts
they cover. The stand-in is design.py's code_of: the first code word in the text (no steer sign at all)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import translate as TR   # noqa: E402

KEY = json.loads((ROOT/"autobrain/translate/key.json").read_text(encoding="utf-8"))["parts"]


def standin(desc):
    def code(text):
        words = re.findall(r"[a-z]+", str(text).lower())
        w = next((w for w in words if w in ("arrow", "ring", "eye", "dip")), None)
        return {"eye": "pair"}.get(w, w)
    ins = desc.get("fields") or [desc.get("reads", "")]
    outs = desc.get("outputs") or [desc.get("writes", desc.get("out_code", ""))]
    return {"in": code(ins[0]) if len(ins) == 1 else "multi", "out": code(outs[0]) if len(outs) == 1 else "multi",
            "steer_sign": "unknown"}


def score(answers, label, skip=()):
    T = {n: t for n, t in TR.templates().items() if not any(p in skip for p in t["parts"])}
    keyed = {n: next(k for k in KEY if k in t["parts"]) for n, t in T.items()}
    rows = {}
    for f in ("in", "out", "steer_sign"):
        right = [n for n in T if answers.get(n, {}).get(f) in KEY[keyed[n]][f]]
        rows[f] = (len(right), len(T), sum(len(T[n]["parts"]) for n in right), sum(len(t["parts"]) for t in T.values()))
    allr = [n for n in T if all(answers.get(n, {}).get(f) in KEY[keyed[n]][f] for f in ("in", "out", "steer_sign"))]
    print(f"{label:28} " + "  ".join(f"{f} {a}/{b} ({c}/{d} parts)" for f, (a, b, c, d) in rows.items())
          + f"  all three {len(allr)}/{len(T)}")
    wrong = {n: {f: answers.get(n, {}).get(f) for f in ("in", "out", "steer_sign")
                 if answers.get(n, {}).get(f) not in KEY[keyed[n]][f]} for n in T}
    return rows, {n: w for n, w in wrong.items() if w}


def main():
    T = TR.templates()
    out = {}
    out["standin"] = score({n: standin(t["desc"]) for n, t in T.items()}, "text parser (stand-in)")
    out["standin 32"] = score({n: standin(t["desc"]) for n, t in T.items()}, "  same, without the 8 examples", TR.SHOTS)
    for path in sys.argv[1:]:
        res = json.loads(Path(path).read_text(encoding="utf-8"))
        skip = res.get("shots", [])
        for pid in ("A", "B"):
            out[f"{res['model']} {pid}"] = score({n: a.get(pid, {}) for n, a in res["answers"].items()},
                                                 f"{res['model']} prompt {pid}", skip)
            if not skip:     # the same 32 descriptions a few-shot run is tested on, for a fair comparison
                out[f"{res['model']} {pid} on 32"] = score({n: a.get(pid, {}) for n, a in res["answers"].items()},
                                                          f"  same, without the 8 examples", TR.SHOTS)
        same = sum(all(a["A"].get(f) == a["B"].get(f) for f in ("in", "out", "steer_sign")) for a in res["answers"].values())
        print(f"{res['model']}: prompts A and B agree on {same}/{len(res['answers'])} descriptions; {res['seconds']} s")
    (ROOT/"autobrain/out/ports.score.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
