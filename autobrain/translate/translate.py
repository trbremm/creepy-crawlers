"""A small local language model translates each shelf part's free-text port into the codes the brain designer needs.

Owner (2026-12-13): "I want to plug a small llm to do that translation". The designer (autobrain/design.py) has to know
what a part reads and writes and which way its steer turns; parts say it in prose (library/parts/*.json "port").
This script asks the hive's local model (agent_shelf/dish: llama.cpp + Qwen3 1.7B Q8, Windows) for those codes,
one call per distinct port description, with the answer held to a JSON schema (fixed choices), temperature 0.
It never decides anything in the compiler: autobrain/translate/score.py checks its answers against a hand key
written before it ran, and the designer's plans are judged by the same clashes as before (hive lesson L55:
agreement is not correctness).

    python autobrain/translate/translate.py                 # starts llama-server from agent_shelf/dish/.venv
    python autobrain/translate/translate.py --url http://127.0.0.1:8080   # a server already running
    -> autobrain/out/ports.<model>.json  {template: {prompt_id: {in, out, steer_sign, raw}}}

Two system prompts (A and B say the same thing in different words) show whether an answer rests on wording.
"""
import argparse
import glob
import json
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV = ROOT/"agent_shelf/dish/.venv"
KINDS = ["dip", "arrow", "pair", "ring", "multi"]
SIGNS = ["left", "right", "unstated", "none"]
FIELDS = ("fields", "outputs", "reads", "writes", "out_code", "slots", "layout")

SYSTEM = {
 "A": ("You read the port description of a small trained neural part and classify it. Answer only with JSON.\n"
       "in = what the part reads, out = what it writes. Choose one of:\n"
       "dip: one number (the x of an arrow, or '(value, 0)').\n"
       "arrow: one 2-D arrow, or two numbers packed in one field like '(wave, steer)' when that is the only field.\n"
       "pair: a left/right pair of senses such as '(left eye, right eye)'.\n"
       "ring: one value per place around a ring (per column, per ommatidium).\n"
       "multi: two or more separate fields (several entries in the list) or several outputs.\n"
       "steer_sign: if the part outputs a steer: left when it says s > 0 means turn left, right when s > 0 means "
       "turn right, unstated when it is a steer but the sign is not written; none when it is not a steer."),
 "B": ("Classify a part's input and output from its port text. Reply in JSON with in, out and steer_sign.\n"
       "Kinds: 'dip' = a single scalar; 'arrow' = a single two-component vector (also one field holding two numbers); "
       "'pair' = matched left and right senses; 'ring' = a value for every position on a ring; 'multi' = more than one "
       "separate input field, or more than one output.\n"
       "steer_sign: 'left' if a positive steer turns left, 'right' if it turns right, 'unstated' if it outputs a steer "
       "without saying its sign, 'none' if it does not output a steer."),
}
# Few-shot examples (--shots): 8 descriptions with their hand-key answers, picked 2026-12-13 to cover every kind and
# the two steer signs; they are scored separately (the other 32 are the test).
SHOTS = {"seek_s1": dict(in_="pair", out="dip", steer_sign="left"), "relay_avg_s1": dict(in_="dip", out="dip", steer_sign="none"),
         "bearing_s2": dict(in_="ring", out="arrow", steer_sign="none"), "gate_flee_avg_s1": dict(in_="multi", out="dip", steer_sign="none"),
         "angle_field_s1": dict(in_="dip", out="arrow", steer_sign="none"), "norm_e05_avg_s2": dict(in_="arrow", out="arrow", steer_sign="none"),
         "steer_s2": dict(in_="arrow", out="dip", steer_sign="unstated"), "leg_field_half2_s2": dict(in_="multi", out="multi", steer_sign="none")}

SCHEMA = {"type": "object", "properties": {"in": {"enum": KINDS}, "out": {"enum": KINDS}, "steer_sign": {"enum": SIGNS}},
          "required": ["in", "out", "steer_sign"]}


def templates():
    """distinct port descriptions on the shelf, each named by its first part (sorted), as key.json names them"""
    seen = {}
    for f in sorted(glob.glob(str(ROOT/"library/parts/*.json"))):
        m = json.loads(Path(f).read_bytes())
        p = m.get("port")
        if not isinstance(p, dict):
            continue
        desc = {k: p[k] for k in FIELDS if p.get(k) is not None}
        if not desc:
            continue
        seen.setdefault(json.dumps(desc, sort_keys=True), []).append(m["name"])
    return {names[0]: dict(desc=json.loads(k), parts=names) for k, names in seen.items()}


def shots_text(T):
    """chat turns showing the 8 examples (their descriptions from the shelf, answers from the hand key)"""
    out = ""
    for name, ans in SHOTS.items():
        desc = next(t["desc"] for t in T.values() if name in t["parts"])
        a = json.dumps({"in": ans["in_"], "out": ans["out"], "steer_sign": ans["steer_sign"]})
        out += f"<|im_start|>user\nPort: {json.dumps(desc)}<|im_end|>\n<|im_start|>assistant\n{a}<|im_end|>\n"
    return out


def ask(url, system, desc, shots=""):
    prompt = (f"<|im_start|>system\n{system}<|im_end|>\n{shots}<|im_start|>user\nPort: {json.dumps(desc)}<|im_end|>\n"
              "<|im_start|>assistant\n<think>\n\n</think>\n\n")
    body = json.dumps(dict(prompt=prompt, n_predict=60, temperature=0, json_schema=SCHEMA, cache_prompt=True)).encode()
    req = urllib.request.Request(url + "/completion", body, {"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=300) as r:
        text = json.loads(r.read())["content"]
    out = json.loads(text)
    return dict(out, raw=text)


def serve():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    exe = ENV/"llama"/("llama-server.exe" if sys.platform == "win32" else "llama-server")
    model = ENV/"models/qwen.gguf"
    if not exe.exists() or not model.exists():
        sys.exit(f"no local model: run python agent_shelf/dish/setup_dish.py first ({exe}, {model})")
    log = open(ROOT/"autobrain/out/llama-server.log", "a")
    kw = dict(creationflags=subprocess.CREATE_NO_WINDOW) if sys.platform == "win32" else {}
    proc = subprocess.Popen([str(exe), "-m", str(model), "--host", "127.0.0.1", "--port", str(port), "-t", "4",
                             "-c", "4096", "-np", "1"], stdout=log, stderr=log, **kw)
    url = f"http://127.0.0.1:{port}"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(240):
        if proc.poll() is not None:
            sys.exit("llama-server stopped; see autobrain/out/llama-server.log")
        try:
            with opener.open(url + "/health", timeout=1) as r:
                if r.status == 200:
                    return url, proc
        except OSError:
            time.sleep(0.5)
    proc.kill()
    sys.exit("llama-server did not start")


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--url")
    cli.add_argument("--model-name", default="qwen3-1.7b-q8")
    cli.add_argument("--shots", action="store_true", help="show the 8 SHOTS examples first (file gets a .shots suffix)")
    a = cli.parse_args()
    (ROOT/"autobrain/out").mkdir(exist_ok=True)
    proc = None
    url = a.url or None
    if not url:
        url, proc = serve()
    try:
        out, T = {}, templates()
        shots = shots_text(T) if a.shots else ""
        t0 = time.time()
        for i, (name, t) in enumerate(sorted(T.items())):
            out[name] = dict(parts=len(t["parts"]))
            for pid, system in SYSTEM.items():
                try:
                    out[name][pid] = ask(url, system, t["desc"], shots)
                except Exception as err:      # an unparsable answer is a wrong answer, kept as such
                    out[name][pid] = dict(error=str(err)[:200])
            print(f"{i + 1:2}/{len(T)} {name:24} A {out[name]['A'].get('in')}/{out[name]['A'].get('out')}/"
                  f"{out[name]['A'].get('steer_sign')}  B {out[name]['B'].get('in')}/{out[name]['B'].get('out')}/"
                  f"{out[name]['B'].get('steer_sign')}", flush=True)
        res = dict(model=a.model_name + (" shots" if a.shots else ""), shots=sorted(SHOTS) if a.shots else [], seconds=round(time.time() - t0, 1), schema=SCHEMA, system=SYSTEM, answers=out)
        path = ROOT/f"autobrain/out/ports.{a.model_name}{'.shots' if a.shots else ''}.json"
        path.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
        print("wrote", path)
    finally:
        if proc:
            proc.kill()


if __name__ == "__main__":
    main()
