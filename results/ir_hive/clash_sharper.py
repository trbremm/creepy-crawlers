"""Follow-up (LOG 2026-12-13 12:08, 12:16 section): two sharper rows on the same mutants.
python results/ir_hive/clash_sharper.py  -> results/ir_hive/clash_sharper.json
(a) bend with a per-joint ramp clock y_i = (i-5.5)/10 (v_k = 1, s_k = 0): each bend_i in 0.4*y_i +- .01
(b) carry_steer at s = +-.4, v = .4, tick 40: decoded steer on every joint in +-[.3, .5]"""
import copy, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from volumes import clash as C
from volumes import artifacts as api
from volumes.mixed_board import MixedRunner
sys.path.insert(0, str(Path(__file__).parent))
from clash_mutants import BOARD, MUTANTS


def ramp_bend(board):
    pb = C.probe_board(board, C.fish_probes(board))
    cl = C.fish_clamps(board)
    names = {f"{k}__{i}": src for k in ("y", "s_k", "v_k") for i, src in enumerate(cl[k])}
    built = api.build(C.clamp_board(pb, names))["payload"]["board"]
    r = MixedRunner(built)
    vals = {f"y__{i}": (i - 5.5)/10 for i in range(12)}
    vals.update({f"v_k__{i}": 1. for i in range(12)}); vals.update({f"s_k__{i}": 0. for i in range(12)})
    row = r.step({"s": 0., "v": 0., **vals, **C.host(0)})
    got = [row[f"bends{i}"] for i in range(12)]
    want = [0.4*(i - 5.5)/10 for i in range(12)]
    return all(abs(g - w) <= .01 for g, w in zip(got, want)), [round(g, 3) for g in got]


def tight_steer(board):
    built = api.build(C.probe_board(board, C.fish_probes(board)))["payload"]["board"]
    out = []
    for s in (.4, -.4):
        row = C.run(built, {"s": s, "v": .4}, 41)[40]
        out.append([row[f"s_k{i}"] for i in range(12)])
    ok = all(.3 <= x <= .5 for x in out[0]) and all(-.5 <= x <= -.3 for x in out[1])
    return ok, [[round(min(v), 3), round(max(v), 3)] for v in out]


def main():
    res = {}
    for name, f in [("TRUE_board", lambda b: None)] + list(MUTANTS.items()):
        b = copy.deepcopy(BOARD); f(b)
        a, ga = ramp_bend(b); t, gt = tight_steer(b)
        res[name] = dict(ramp_bend_pass=a, ramp_bend=ga, tight_steer_pass=t, tight_steer=gt)
        print(f"{name:36} ramp_bend {'pass' if a else 'FAIL'}  tight_steer {'pass' if t else 'FAIL'} {gt}", flush=True)
    Path(__file__).with_name("clash_sharper.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
