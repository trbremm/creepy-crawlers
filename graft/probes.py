"""Four probes of the index graft (rings 9 and 11, look-back in blocks 8-11, strength 10).

  python graft/probes.py substitute|switch|window|speak|heads   -> results/probe_<name>.json
Set LORA=1 to add the trained LoRAs (results/lora_seed*.pt) to switch and speak.
"""
import glob, json, os, random, sys
import numpy as np, torch
from core import *
from gpt2 import LoRA

torch.set_num_threads(int(os.environ.get("THREADS", "4")))
HERE = os.path.dirname(os.path.abspath(__file__))
WHAT = sys.argv[1]
LAYERS, BETA, P, Q = range(8, 12), 10.0, 9, 11
tok, model = load()
PIDS = [ids_of(tok, p) for p in TEST]


def loras():
    out = []
    if os.environ.get("LORA"):
        for f in sorted(glob.glob(os.path.join(HERE, "results", "lora_seed*.pt"))):
            sd = torch.load(f)
            l = LoRA(sd["A"].shape[-1]); l.load_state_dict(sd); out.append(l)
    return out


def graft(events, all_matches=False):
    """look dict from the ring organ hearing a 0/1 event list."""
    _, lags = run_organ(Rings(P, Q), events)
    T = len(events)
    m = torch.zeros(T, T)
    for t, lag in enumerate(lags):
        if lag and t + 1 - lag >= 0:
            if all_matches:
                for s in range(t + 1 - lag, -1, -lag):
                    m[t, s] = BETA
            else:
                m[t, t + 1 - lag] = BETA
    return {l: m[None] for l in LAYERS}


def save(obj):
    json.dump(obj, open(os.path.join(HERE, "results", "probe_%s.json" % WHAT), "w"), indent=1)


if WHAT == "substitute":
    # The word one period back is replaced by a third word. Does the model say the third word
    # (it copies what it finds where it was told to look) or the usual accent (it only learned 'now')?
    rows = []
    for d in [4, 8, 16, 40]:
        for seed in [1, 2, 3]:
            rng = random.Random(seed * 31 + d)
            acc = stream(d, 5 * d + 1, 0)             # the last position is one token before the 6th accent... 
            hits = [t for t, a in enumerate(acc) if a]
            acc = acc[:hits[-1]]                      # ends one token before an accent
            for i, pid in enumerate(PIDS):
                third = PIDS[(i + 3) % len(PIDS)][1]
                ids = tokens(acc, pid)
                ids[hits[-2]] = third                 # the previous accent becomes a third word
                for name, look in [("bare", None), ("graft", graft(acc))]:
                    with torch.no_grad():
                        pr = torch.softmax(model.forward(torch.tensor([ids]), look=look)[0, -1].double(), -1)
                    rows.append(dict(arm=name, d=d, seed=seed, pair="/".join(TEST[i]), p_third=float(pr[third]),
                                     p_accent=float(pr[pid[1]]), p_base=float(pr[pid[0]]),
                                     top=("third" if pr.argmax() == third else "accent" if pr.argmax() == pid[1]
                                          else "base" if pr.argmax() == pid[0] else "other")))
    for name in ["bare", "graft"]:
        rs = [r for r in rows if r["arm"] == name]
        print(name, {k: sum(r["top"] == k for r in rs) for k in ["third", "accent", "base", "other"]}, "of", len(rs),
              "mean p third %.3f accent %.3f base %.3f" % tuple(np.mean([r[k] for r in rs]) for k in ["p_third", "p_accent", "p_base"]))
    save(rows)

if WHAT == "switch":
    # The period changes mid-stream. Cycle k after the switch: is the whole cycle right?
    rows = []
    arms = [("bare", lambda acc: dict()), ("graft newest match", lambda acc: dict(look=graft(acc))),
            ("graft all matches", lambda acc: dict(look=graft(acc, True)))]
    arms += [("lora %d" % i, lambda acc, l=l: dict(lora=l)) for i, l in enumerate(loras())]
    for d1, d2 in [(4, 7), (7, 4), (6, 16), (16, 6), (12, 40), (40, 12), (5, 8), (8, 5)]:
        for seed in [1, 2, 3]:
            acc = stream(d1, 4 * d1, 0) + stream(d2, 6 * d2, 0)
            cut = 4 * d1
            for name, kw in arms:
                ids = torch.tensor([tokens(acc, p) for p in PIDS])
                with torch.no_grad():
                    lg = model.forward(ids, **kw(acc))
                top = lg.argmax(-1)[:, :-1] == ids[:, 1:]            # (B, T-1) prediction of token t+1 right
                for k in range(6):
                    a, b = cut + k * d2 - 1, cut + (k + 1) * d2 - 1  # predictions for tokens cut+k*d2 .. cut+(k+1)*d2-1
                    ok = top[:, a:b].all(1).float()
                    rows.append(dict(arm=name, d1=d1, d2=d2, seed=seed, cycle=k + 1, exact=float(ok.mean())))
    for name, _ in arms:
        print("%-20s" % name, " ".join("cycle%d %.2f" % (k, np.mean([r["exact"] for r in rows if r["arm"] == name and r["cycle"] == k])) for k in range(1, 7)))
    save(rows)

if WHAT == "window":
    # The model sees only the last W = d + 1 tokens (about one period); the organ has heard everything.
    rows = []
    for d in [8, 16, 40]:
        acc = stream(d, 6 * d, 0)
        _, lags = run_organ(Rings(P, Q), acc)
        W = d + 1
        for name in ["bare", "graft"]:
            right = []
            for t in range(4 * d, 5 * d):            # predict token t+1 from tokens t-W+1..t
                win = acc[t - W + 1:t + 1]
                ids = torch.tensor([tokens(win, p) for p in PIDS])
                look = None
                if name == "graft":
                    m = torch.zeros(W, W)
                    m[W - 1, W - lags[t]] = BETA      # one period before the token about to come
                    look = {l: m[None] for l in LAYERS}
                with torch.no_grad():
                    lg = model.forward(ids, look=look)[:, -1]
                want = torch.tensor([p[acc[t + 1]] for p in PIDS])
                right.append((lg.argmax(-1) == want).float())
            right = torch.stack(right)                # (d, pairs)
            rows.append(dict(arm=name, d=d, window=W, tokens_right=float(right.mean()), cycles=float(right.all(0).float().mean()),
                             accent_right=float(right[[i for i, t in enumerate(range(4 * d, 5 * d)) if acc[t + 1]]].mean())))
            print(rows[-1], flush=True)
    save(rows)

if WHAT == "speak":
    # Round trip (L140): the model writes the stream itself and the organ hears the model's own words.
    rows = []
    arms = [("bare", None, False), ("graft", None, True)] + [("lora %d" % i, l, False) for i, l in enumerate(loras())]
    for d in [4, 8, 16, 40]:
        prompt = stream(d, 3 * d, 0)
        for name, lora, use in arms:
            ids = torch.tensor([tokens(prompt, p) for p in PIDS])
            events = [list(prompt) for _ in PIDS]
            for step in range(4 * d):
                nxt = []
                for i in range(len(PIDS)):           # each stream has its own organ state
                    look = graft(events[i]) if use else None
                    with torch.no_grad():
                        lg = model.forward(ids[i:i + 1], look=look, lora=lora)[0, -1]
                    nxt.append(int(lg.argmax()))
                ids = torch.cat([ids, torch.tensor(nxt)[:, None]], 1)
                for i, n in enumerate(nxt):
                    events[i].append(int(n != PIDS[i][0]))
            want = stream(d, 7 * d, 0)
            gen = ids[:, 3 * d:]
            exact = [float(all(int(gen[i, k * d + j]) == PIDS[i][want[3 * d + k * d + j]] for j in range(d))) for i in range(len(PIDS)) for k in range(4)]
            other = float(np.mean([[int(x) not in PIDS[i] for x in gen[i]] for i in range(len(PIDS))]))
            rows.append(dict(arm=name, d=d, cycles_exact=float(np.mean(exact)), n_cycles=len(exact), foreign_tokens=other,
                             sample=tok.decode(ids[0, 3 * d:3 * d + min(2 * d, 24)])))
            print(rows[-1], flush=True)
    save(rows)

if WHAT == "heads":
    # Which heads turn 'look there' into the word? The look-back is given to one head at a time.
    pids = [ids_of(tok, p) for p in DEV]
    rows = []
    for d in [8, 40]:
        acc = stream(d, 5 * d + 2, 3)
        ids = torch.tensor([tokens(acc, p) for p in pids])
        s0 = start_after_second_accent(acc)
        _, lags = run_organ(Rings(P, Q), acc)
        m = look_back(lags, len(acc), BETA)[None]
        def bits(look):
            with torch.no_grad():
                lg = model.forward(ids, look=look)
            return float(np.mean([score(lg[i], ids[i].tolist(), acc, pids[i], s0)["acc_bits"] for i in range(len(pids))]))
        bare = bits(None)
        full = bits({l: m for l in LAYERS})
        for l in range(12):
            for h in range(12):
                alone = bits({(l, h): m})
                rows.append(dict(d=d, layer=l, head=h, bare=bare, all=full, alone=alone))
        print("d", d, "bare %.2f all %.2f" % (bare, full), "best alone:",
              [(r["layer"], r["head"], round(r["alone"], 2)) for r in sorted([r for r in rows if r["d"] == d], key=lambda r: r["alone"])[:8]], flush=True)
    save(rows)
