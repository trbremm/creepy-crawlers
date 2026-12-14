"""The rival: a LoRA trained by gradient to keep the beat (the model's own weights stay frozen).

  SEED=0 python graft/lora.py   -> results/lora_seed0.json (+ lora_seed0.pt, not committed)
Trained on the calibration word pairs (WORDS=calib) or on any two of about 7,000 plain words
(WORDS=pool, the test and development words held out), periods 2-16; tested on the TEST pairs and the same
streams as beat.py, periods 2-97. Env: RANK (4), STEPS (300), BATCH (8), LR (1e-3), TRAIN_MAX (16).
"""
import json, os, random, time
import numpy as np, torch
from core import *
from gpt2 import LoRA

torch.set_num_threads(int(os.environ.get("THREADS", "4")))
HERE = os.path.dirname(os.path.abspath(__file__))
SEED = int(os.environ.get("SEED", "0"))
RANK = int(os.environ.get("RANK", "4"))
STEPS = int(os.environ.get("STEPS", "300"))
BATCH = int(os.environ.get("BATCH", "8"))
LR = float(os.environ.get("LR", "1e-3"))
TRAIN_MAX = int(os.environ.get("TRAIN_MAX", "16"))
WORDS = os.environ.get("WORDS", "calib")      # calib: the 10 calibration pairs; pool: any two of ~7,000 plain words
TAG = os.environ.get("TAG", "")
PERIODS = [2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 20, 24, 32, 40, 50, 64, 81, 97]
SEEDS = [1, 2, 3]


def evaluate(model, tok, lora, periods=PERIODS, pairs=TEST):
    pids = [ids_of(tok, p) for p in pairs]
    out = {}
    for d in periods:
        rows = []
        for seed in SEEDS:
            rng = random.Random(seed * 1000 + d)                    # the same streams as beat.py
            acc = stream(d, length_for(d, 5), rng.randrange(max(1, d - 1)))
            ids = torch.tensor([tokens(acc, p) for p in pids])
            with torch.no_grad():
                lg = model.forward(ids, lora=lora)
            s0 = start_after_second_accent(acc)
            rows += [score(lg[i], ids[i].tolist(), acc, pids[i], s0) for i in range(len(pids))]
        out[d] = {k: float(np.nanmean([r[k] for r in rows])) for k in ("acc_bits", "base_bits", "cycles")}
        out[d]["n"] = len(rows)
    return out


def main():
    tok, model = load()
    torch.manual_seed(SEED)
    rng = random.Random(100 + SEED)
    lora = LoRA(RANK, SEED)
    opt = torch.optim.Adam(lora.parameters(), lr=LR)
    cal = [ids_of(tok, p) for p in CALIB]
    held = {i for p in DEV + TEST for i in ids_of(tok, p)}
    pool = [i for w, i in tok.get_vocab().items() if w.startswith("\u0120") and w[1:].isalpha() and w[1:].islower() and i not in held]

    def pick():
        return rng.choice(cal) if WORDS == "calib" else tuple(rng.sample(pool, 2))
    t0, hist = time.time(), []
    for step in range(STEPS):
        d = rng.randint(2, TRAIN_MAX)
        acc = stream(d, min(96, max(16, 4 * d + 2)), rng.randrange(d))
        ids = torch.tensor([tokens(acc, pick()) for _ in range(BATCH)])
        lg = model.forward(ids, lora=lora)
        s0 = start_after_second_accent(acc)
        loss = torch.nn.functional.cross_entropy(lg[:, s0:-1].reshape(-1, lg.shape[-1]), ids[:, s0 + 1:].reshape(-1))
        opt.zero_grad(); loss.backward(); opt.step()
        hist.append(float(loss.detach()) / LN2)
        if step % 25 == 0:
            print("step %d bits/token %.3f  %.0fs" % (step, np.mean(hist[-25:]), time.time() - t0), flush=True)
    torch.save(lora.state_dict(), os.path.join(HERE, "results", "lora%s_seed%d.pt" % (TAG, SEED)))
    ev = evaluate(model, tok, lora)
    for d, r in ev.items():
        print("d %3d accent bits %.2f base bits %.3f cycles %.2f" % (d, r["acc_bits"], r["base_bits"], r["cycles"]))
    json.dump(dict(seed=SEED, rank=RANK, steps=STEPS, batch=BATCH, lr=LR, train_max=TRAIN_MAX, words=WORDS, numbers=lora.count(),
                   train_bits=hist, test=ev, seconds=time.time() - t0),
              open(os.path.join(HERE, "results", "lora%s_seed%d.json" % (TAG, SEED)), "w"))


if __name__ == "__main__":
    main()
