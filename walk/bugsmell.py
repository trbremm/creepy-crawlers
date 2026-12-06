"""Super bug, step 2: live learning inside the body (owner, 2026-12-05: "Are you using live learning? It did very well previously").
  python bugsmell.py     -> results/bugsmell.json
Nothing is trained here. Two frozen catalog units are joined: the seek brain (skills.py, steers to a target) and the mushroom-body learning
rule (59 numbers, one rule on every Kenyon-cell synapse; mbschool.py / mb3.py). The rule decides WHICH food the seek brain is shown.
World (dot body, 180 s days, radius 45 m, no predator or stones, so only learning is tested): 12 food items; each carries the smell of one
of P (4) food types (the type's odour vector + noise sd 0.15, as in the schools). Each type is good (+1 point) or poison (-1 point); the
meanings start random and every FLIP (40) s one random type flips, unannounced. The bug smells every item from afar; when it eats one,
dopamine = +1 (good) or -1 (poison) arrives for that smell: one lesson. An eaten item respawns elsewhere with a random type.
Forgetting: in the schools the rule's memory fades a little at every encounter, tasted or not. Here one 'encounter' passes every ENC (2) s
(the bug eats about every 7 s, and the schools tasted 30% of encounters); ENC=0 forgets only at tastes.
Choosing: the seek brain is shown the nearest item whose remembered value is >= 0 (never tasted = 0 = worth a try); if there is none, the
bug walks straight ahead. `hungry` variants: hunger rises 0 -> 1 in 20 s (reset by good food); at hunger 1 the bug accepts ANY item
(the nearest), which is the only way an avoided smell can ever be tasted again.
Conditions: none (always the nearest item); oracle (knows every meaning); hand rule (weight += Kenyon activity x dopamine);
the learned rule trained live (mb3_one, seeds 1-3), in episodes (mb_rule_1), in episodes with reversal practice (mb_rule_rev_1);
each rule plain and hungry. N (30) worlds, the same for every condition.
Scores: points; good and poison eaten; 'missed': of the poison -> good flips, the share whose type was never tasted again that day."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
os.environ['CPU'] = '1'
import creature as C, skills as S
from brain import CMD, YAW, SPD, TAU
from mbschool import kc_layer, DIN, NOISE
E = os.environ.get
DT, P, NF, SECS, FLIP, ENC = C.DT, int(E('P', '4')), 12, float(E('SECS', '180')), float(E('FLIP', '40')), float(E('ENC', '2'))
J = kc_layer(200).cpu().numpy(); KTOP = 20
THR = float(E('THR', '0'))   # an item is worth a try if its remembered value is >= THR; below 0 = a curiosity margin, so a faded bad memory is tried again


def kenyon(x): a = J @ x; k = np.zeros(len(a)); k[np.argsort(a)[-KTOP:]] = 1.0; return k


class Memory:
    """The frozen learning rule, one output. kind: a saved rule file name, 'hand', 'none' or 'oracle'."""
    def __init__(self, kind):
        self.kind = kind; self.w = np.zeros(J.shape[0])
        if kind not in ('hand', 'hand13', 'none', 'oracle'):
            st = torch.load(f'{HERE}/runs/{kind}.pt', map_location='cpu')['state']; g = lambda k: st[k].numpy().astype(float)
            self.W1, self.b1, self.W2, self.b2, self.gain, self.keep = g('net.0.weight'), g('net.0.bias'), g('net.2.weight')[0], float(g('net.2.bias')[0]), float(g('gain')), 1 - 1 / (1 + np.exp(-float(g('decay'))))
        else: self.gain = 1.0
        if kind == 'hand13': self.keep, self.ls = 0.869, 41.33 / 20      # control (REVIEW 2026-12-06 05:35): the hand rule with the fast rule's forgetting (13.1% per encounter) and its one-lesson size

    def value(self, k): return float(self.w @ k) * self.gain

    def tick(self):                                                                                # one encounter without a taste: the trained rule forgets a little (as in the schools)
        if hasattr(self, 'keep'): self.w = self.keep * self.w

    def learn(self, k, d):
        if self.kind == 'hand': self.w = self.w + k * d; return
        if self.kind == 'hand13': self.w = self.keep * self.w + k * d * self.ls; return
        v = self.value(k); f = np.stack([k, self.w, np.full_like(k, d), np.full_like(k, v), d * k], 1)
        self.w = self.keep * self.w + np.tanh(f @ self.W1.T + self.b1) @ self.W2 + self.b2


def run(brain, seed, kind, hungry=False):
    rng = np.random.default_rng(int(seed) + 77); b, thb = brain; mem = Memory(kind); none = np.zeros((0, 3))
    od = rng.standard_normal((P, DIN)); val = np.where(rng.random(P) < 0.5, -1.0, 1.0); pos, th, c, hunger = np.zeros(2), 0.0, 0.0, 0.0
    def item(): t = int(rng.integers(P)); return t, kenyon(od[t] + NOISE * rng.standard_normal(DIN))
    food = np.array([C.spot(rng, pos, none, 6) for _ in range(NF)]); typ, K = map(list, zip(*[item() for _ in range(NF)])); K = np.array(K)
    n = dict(points=0.0, good=0, poison=0, flips_to_good=0, missed=0, hungry_s=0.0); pending = {}      # pending: type -> True while a poison -> good flip has not been tasted
    steps = int(SECS / DT); nextflip = FLIP
    for t in range(steps):
        if t * DT >= nextflip:
            i = int(rng.integers(P)); val[i] *= -1; nextflip += FLIP
            if val[i] > 0: n['flips_to_good'] += 1; pending[i] = True
            else: pending.pop(i, None)
        if ENC > 0 and t % int(ENC / DT) == 0: mem.tick()
        hunger = min(1.0, hunger + DT / 20); n['hungry_s'] += DT * (hunger >= 1.0)
        if kind == 'none' or (hungry and hunger >= 1.0): ok = np.ones(NF, bool)
        elif kind == 'oracle': ok = val[typ] > 0
        else: ok = K @ mem.w * mem.gain >= THR
        d = np.hypot(food[:, 0] - pos[0], food[:, 1] - pos[1]); x = np.zeros(S.NI)
        if ok.any(): j = int(np.where(ok, d, np.inf).argmin()); x[0:3] = S.look(pos, th, food[j]); u = b.act(thb, x)[0]
        else: u = 0.0
        c += (u - c) * DT / TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, CMD, YAW) * DT; pos = pos + np.interp(ac, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        d = np.hypot(food[:, 0] - pos[0], food[:, 1] - pos[1]); j = int(d.argmin())
        if d[j] < 1.5 and (ok[j] or True):                                                         # walking over an item eats it, wanted or not
            v = float(val[typ[j]]); n['points'] += v; n['good' if v > 0 else 'poison'] += 1; mem.learn(K[j], v) if kind not in ('none', 'oracle') else None
            if v > 0: hunger = 0.0; pending.pop(typ[j], None)
            food[j] = C.spot(rng, pos, none, 6); typ[j], K[j] = item()
    n['missed'] = len(pending); return n


def main():
    NW = int(E('NW', '30')); brain = C.load(1)['seek']; seeds = range(500_000, 500_000 + NW); t0 = time.time(); out = {}
    conds = [('none', 'none', False), ('oracle', 'oracle', False)]
    for k in E('KINDS', 'hand,mb3_one_1,mb3_one_2,mb3_one_3,mb_rule_1,mb_rule_rev_1').split(','): conds += [(k, k, False), (k + '_hungry', k, True)]
    for name, kind, hungry in conds:
        r = [run(brain, s, kind, hungry) for s in seeds]; pts = np.array([q['points'] for q in r]); fl = sum(q['flips_to_good'] for q in r)
        out[name] = dict(points=float(pts.mean()), sem=float(pts.std() / np.sqrt(NW)), good=float(np.mean([q['good'] for q in r])), poison=float(np.mean([q['poison'] for q in r])),
                         missed_share=sum(q['missed'] for q in r) / max(fl, 1), hungry_s=float(np.mean([q['hungry_s'] for q in r])), per_world=pts.tolist(), n=NW)
        q = out[name]; print(f"{name:22s} points {q['points']:6.1f} +-{q['sem']:.1f}  good {q['good']:5.1f}  poison {q['poison']:5.1f}  missed flips to good {q['missed_share']:4.0%}  starving {q['hungry_s']:5.1f}s  {time.time() - t0:5.0f}s", flush=True)
    json.dump(dict(config=dict(P=P, secs=SECS, flip=FLIP, enc=ENC, thr=THR, worlds=NW, foods=NF), results=out), open(f'{HERE}/results/bugsmell' + E('TAG', '') + '.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
