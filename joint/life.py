"""The translated card alive: the 12-joint fish of water/water.py with the two-organ compiled board as its
brain, in the fish pond plus one pursuer. Nothing is trained and nothing is tuned.

World (declared before the runs, log 2026-12-14 03:15): the fish pond without its wall (food is redrawn round
the fish when eaten or left more than 30 m behind), 10 food, eaten within 1.5 m of the nose, 30 s. One pursuer
starts 8 to 14 m from the fish in a random direction and swims straight at the fish's nose at 4.9 m/s, 0.76 of
the fish's full-vigour speed (6.5 m/s, measured once; 0.76 is the bud world's ratio, sex_predator.cjs). The fish
dies when the pursuer is within 1.5 m of its nose. The hunter eye is the food eye's formula on the pursuer.

    python -m joint.life [worlds=16]        # -> results/life.json
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/"water"))
import water as W                      # noqa: E402
from .translate import card_from_genome   # noqa: E402
from .board import Brain, N            # noqa: E402

SEE, SECS, HUNTER_SPEED, CATCH, FAR = 15.0, 30.0, 4.9, 1.5, 30.0
ARMS = {  # name: (genome, seam override, eye gain)
    "seek food, flee hunter": ("01", None, 1.0), "seek both": ("00", None, 1.0),
    "flee food, seek hunter": ("10", None, 1.0), "flee both": ("11", None, 1.0),
    "hunter organ muted": ("01", [1, 0], 1.0), "no hunter in the pond": ("01", None, 1.0),
    "faint signals (eye x0.84)": ("01", None, 0.84), "strong signals (eye x1.16)": ("01", None, 1.16),
}


def ring_eyes(head, th, things):
    """library/vision.py ring_eyes: N directions round the head, brightness (1 - d/SEE) exp(-dphi^2 / 2 acc^2), max over things"""
    d = things - head
    dist = np.hypot(d[:, 0], d[:, 1])
    ang = np.arctan2(d[:, 1], d[:, 0]) - th
    ph = 2*np.pi*np.arange(N)/N
    acc = 0.5*2*np.pi/N
    dd = np.remainder(ph[None] - ang[:, None] + np.pi, 2*np.pi) - np.pi
    return (np.clip(1 - dist/SEE, 0, None)[:, None]*np.exp(-dd**2/(2*acc**2))).max(0)


def near(rng, at, n):
    r = W.R_ARENA*np.sqrt(rng.random(n))
    a = rng.uniform(0, 2*np.pi, n)
    return at + np.stack([r*np.cos(a), r*np.sin(a)], 1)


def day(job):
    arm, seed = job
    code, seam, gain = ARMS[arm]
    card, _ = card_from_genome(code + "1110")
    brain = Brain(card, seam=seam, eye_gain=gain)
    rng = np.random.default_rng(5000 + seed)
    b = W.fish(N)
    b.reset(th=rng.uniform(0, 2*np.pi))
    food = near(rng, np.zeros(2), W.NFOOD)
    a, d = rng.uniform(0, 2*np.pi), rng.uniform(8, 14)
    hunter = np.array([d*np.cos(a), d*np.sin(a)])
    hunted = arm != "no hunter in the pond"
    eaten, alive, t_dead, gap, closest = 0, 1, None, None, 99.0
    for t in range(int(SECS/W.DT)):
        nose = b.nose_world()
        senses = dict(eye=ring_eyes(nose, b.th, food),
                      hunter_eye=ring_eyes(nose, b.th, hunter[None]) if hunted else np.zeros(N))
        b.step([np.array(brain.step(senses))])
        nose = b.nose_world()
        if hunted:
            to = nose - hunter
            hunter = hunter + to/max(np.hypot(*to), 1e-9)*HUNTER_SPEED*W.DT
            closest = min(closest, float(np.hypot(*(nose - hunter))))
            if np.hypot(*(nose - hunter)) < CATCH:
                f = food[np.argmin(np.hypot(*(food - nose).T))]
                u, v = f - nose, hunter - nose      # P5: was the nearest food behind the hunter when it died?
                gap = float(np.degrees(np.arccos(np.clip(u@v/(np.hypot(*u)*np.hypot(*v) + 1e-12), -1, 1))))
                alive, t_dead = 0, t
                break
        dist = np.hypot(*(food - nose).T)
        hit = dist < W.EAT
        eaten += int(hit.sum())
        redraw = hit | (dist > FAR)
        if redraw.any():
            food[redraw] = near(rng, nose, int(redraw.sum()))
    return dict(arm=arm, world=seed, meals=eaten, alive=alive, died_at_s=None if t_dead is None else round(t_dead*W.DT, 2),
                food_hunter_gap_deg=gap, closest_m=round(closest, 2), swum_m=round(b.dist, 1))


def main(worlds=16):
    jobs = [(arm, w) for arm in ARMS for w in range(worlds)]
    with Pool(4) as pool:
        rows = pool.map(day, jobs, chunksize=1)
    (HERE/"results"/"life.json").write_text(json.dumps(rows, indent=1) + "\n")
    for arm in ARMS:
        r = [x for x in rows if x["arm"] == arm]
        m = np.array([x["meals"] for x in r])
        print(f"{arm:28s} alive {sum(x['alive'] for x in r):2d} of {len(r)}   meals {m.sum():4d} (per world {m.mean():.1f}, "
              f"sem {m.std(ddof=1)/np.sqrt(len(m)):.1f})   closest {np.mean([x['closest_m'] for x in r]):.1f} m")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 16)
