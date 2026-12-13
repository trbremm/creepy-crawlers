"""School the designed pillbug's want lines as field cells (thread "Redesign the pillbug through the compiler").

    python pillbug/school_designed.py            # writes docs/pillbug/designed-cells.mjs, pillbug/school-designed-results.json

Same cell as pillbug/school.py (two hidden rings written in 6 angular harmonics, a mean over the ring's points, so
it can be sampled at any density) and the same mixed-density school (8, 16, 32, 48 points per ring, jittered
0.05). The teachers are the designer's rules with the designer's numbers (autobrain/out/pillbug_motor.design.json),
not formulas a person wrote. Written in numpy with hand gradients because this container has no torch.
Seeds 1, 2, 3. Lines schooled: gait (scent, lead feeler, contact, committed gait -> roll want) and keep_off
(four whiskers -> steer away). turn (an angle), steer_sum (a sum), commit (a latch) and arrive (1 - cover) stay
exact ops; the README table says which shelf part each should become.
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SEEDS, DENSITIES, HARMONICS, STEPS = (1, 2, 3), (8, 16, 32, 48), 6, 6000
DESIGN = json.loads((ROOT/"autobrain/out/pillbug_motor.design.json").read_text(encoding="utf-8"))


def basis(theta):
    a = theta[:, None]*np.arange(1, HARMONICS + 1)
    return np.concatenate((np.ones_like(a[:, :1]), np.cos(a), np.sin(a)), axis=1)


def grid(count, rng, jitter=0.05):
    return basis(np.arange(count)*(2*math.pi/count) + rng.random()*2*math.pi + jitter*rng.standard_normal(count))


def forward(p, cue, sites):
    inc, out = sites @ p["incoming"], sites @ p["outgoing"]                  # [2, n, in+1], [2, n, o]
    state = np.tanh(np.einsum("bi,rni->rbn", cue, inc[:, :, :-1]) + inc[:, None, :, -1])
    return np.einsum("rbn,rno->bo", state, out)/(2*sites.shape[0]), (inc, out, state)


def grads(p, cue, sites, dy, cache):
    inc, out, state = cache
    k = 2*sites.shape[0]
    d_out = np.einsum("rbn,bo->rno", state, dy)/k
    d_pre = np.einsum("bo,rno->rbn", dy, out)/k*(1 - state**2)
    d_inc = np.concatenate((np.einsum("rbn,bi->rni", d_pre, cue), d_pre.sum(1)[:, :, None]), axis=2)
    return dict(incoming=np.einsum("nm,rni->rmi", sites, d_inc), outgoing=np.einsum("nm,rno->rmo", sites, d_out))


def teacher(name, cue):
    g = DESIGN["gait"]
    if name == "gait":           # the designer's G8 rule: scent, lead feeler, contact, committed
        scent, lead, contact, committed = cue.T
        left = -np.log(np.maximum(scent, 1e-6))
        ground = np.maximum(lead, contact)
        rough = g["rates"]["roll_by_cause"]["rough ground"] - g["rates"]["roll_smooth"]
        saving = (g["rates"]["walk"] - g["rates"]["roll_smooth"] - rough*ground)*left
        margin = np.where(committed > 0.5, saving, saving - g["switch_cost"])
        return np.clip(0.5 + margin/g["switch_cost"], 0, 1)[:, None]
    fl, fr, sl, sr = cue.T       # keep_off, the designer's G7 rule
    return (DESIGN["keep_off"]["gain"]*((fr + sr)/2 - (fl + sl)/2))[:, None]


def inputs(name, n, rng):
    cue = rng.random((n, 4))
    if name == "gait":
        cue[:, 0] = np.exp(-3*cue[:, 0])                                     # distances 0 to 3 m, evenly
        cue[:, 1:3] = np.where(cue[:, 1:3] < 0.5, 0, 2*cue[:, 1:3] - 1)      # half the time a quiet receptor
        cue[:, 3] = cue[:, 3] > 0.5
    else:
        cue = np.where(cue < 0.4, 0, (cue - 0.4)/0.6)                        # quiet whiskers and pressed ones
    return cue


def school(name, seed):
    rng, hold = np.random.default_rng(seed + 401), np.random.default_rng(seed + 4100)
    init = np.random.default_rng(seed)
    modes = 2*HARMONICS + 1
    p = dict(incoming=0.35*init.standard_normal((2, modes, 5)), outgoing=0.30*init.standard_normal((2, modes, 1)))
    m = {k: np.zeros_like(v) for k, v in p.items()}
    v = {k: np.zeros_like(x) for k, x in p.items()}
    lr = 0.009
    for step in range(STEPS):
        cue = inputs(name, 192, rng)
        sites = grid(DENSITIES[step % len(DENSITIES)], rng)
        y, cache = forward(p, cue, sites)
        g = grads(p, cue, sites, 2*(y - teacher(name, cue))/y.size, cache)
        if step == STEPS*3//4:
            lr *= 0.3
        for k in p:
            m[k] = 0.9*m[k] + 0.1*g[k]
            v[k] = 0.999*v[k] + 0.001*g[k]**2
            p[k] -= lr*(m[k]/(1 - 0.9**(step + 1)))/(np.sqrt(v[k]/(1 - 0.999**(step + 1))) + 1e-8)
    cue = inputs(name, 2048, hold)
    rmse = [round(float(np.sqrt(np.mean((forward(p, cue, grid(n, hold, 0))[0] - teacher(name, cue))**2))), 5) for n in DENSITIES]
    return {k: x.tolist() for k, x in p.items()}, rmse


def main():
    cells, scores = [], []
    for seed in SEEDS:
        cells.append({}), scores.append({})
        for name in ("gait", "keep_off"):
            cells[-1][name], scores[-1][name] = school(name, seed)
            print(seed, name, scores[-1][name], flush=True)
    (ROOT/"docs/pillbug/designed-cells.mjs").write_text(
        "// Generated by pillbug/school_designed.py. Seeds 1, 2 and 3. Teachers: the designer's rules.\n"
        "import { freezeCell } from './board.mjs';\n"
        "const checkpoints = " + json.dumps(cells, separators=(",", ":")) + ";\n"
        "export function designedBoard(seed = 1, density = 16) {\n"
        "  return Object.fromEntries(Object.entries(checkpoints[seed - 1]).map(([port, cell]) => [port, freezeCell(cell, density)]));\n"
        "}\n", encoding="utf-8", newline="\n")
    (ROOT/"pillbug/school-designed-results.json").write_text(json.dumps(
        dict(seeds=SEEDS, steps=STEPS, points_per_ring=DENSITIES, design="autobrain/out/pillbug_motor.design.json", rmse=scores),
        indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
