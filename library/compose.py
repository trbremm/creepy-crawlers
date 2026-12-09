"""Composer: builds a creature's brain from a spec of library parts, no training (LOG 2026-12-08 10:34).
Every join is the standard port (library/port.py): a field slice that holds what its source said one tick earlier.

Bug spec (JSON-like dict):
  segments  number of body segments (one leg pair each)
  clock     {"part": <chain invert part>, "n": odd number of slices}  ring of n slices + 1 field slice, kicked once; period 2 (n + 1)
  wave      [[part, slices], ...]   chain pieces, joined by field slices; head fed by the clock; slices add up to `segments`
  seek      part (cell)             eyes -> steer
  antenna   part (cell) or None     (steer, feelers) -> steer
  cord      [[part, slices], ...]   chain pieces carrying the steer down the body
  legs      [part] * (2 * segments) leg cells, left/right alternating (leg 2i left, 2i+1 right); right legs hear (wave, steer) through a half turn
Parts named "old:<...>" are the pre-library bug parts of bug/ (plain-number ports), for the step-by-step assembly."""
import os, sys, math, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, lib
BUG = os.path.join(HERE, '..', 'bug'); WALK = os.path.join(HERE, '..', 'walk')
for p in (BUG, WALK):
    if p not in sys.path: sys.path.insert(0, p)
import crawl as C


def chain_slots(pieces, cache):
    slots, seg = [None], []
    for i, (name, n) in enumerate(pieces):
        if i: slots.append(None)
        p = cache(name); seg += list(range(len(slots), len(slots) + n)); slots += [p] * n
    return slots, seg


class Chain:
    """open chain of pieces; field slice 0 = head input, other field slices = joins (copy the slice before, one tick late)"""
    def __init__(self, pieces, cache, B=1):
        slots, self.seg = chain_slots(pieces, cache); self.st = PT.Strip(slots); self.h = self.st.zeros(B)
        self.prev = torch.zeros(B, len(slots), 2); self.joins = [i for i in self.st.fidx if i > 0]

    def step(self, head):
        """head [B, 2] (the head input this tick) -> arrows x at the part slices [B, nseg]"""
        f = [head] + [self.prev[:, i - 1] for i in self.joins]
        self.h, self.prev = self.st.step(self.h, torch.stack(f, 1)); return self.prev[:, self.seg, 0]


class Ring:
    """n slices of a chain part closed on themselves with one field slice; kicked for L = n + 1 ticks with a half sine (invert part, n odd)"""
    def __init__(self, part, n, B=1):
        self.st = PT.Strip([None] + [part] * n, loop=True); self.n, self.L = n, n + 1; self.h = self.st.zeros(B); self.prev = torch.zeros(B, n + 1, 2); self.t = 0

    def step(self):
        B = self.h.shape[0]
        if self.t < self.L: f = torch.tensor([math.sin(math.pi * self.t / self.L), 0.0]).expand(B, 2)
        else: f = self.prev[:, self.n]
        self.t += 1; self.h, self.prev = self.st.step(self.h, f[:, None]); return self.prev[:, 0, 0]


class Cell:
    """a cell part used B times at once: layout from its metadata"""
    def __init__(self, name, B=1):
        m = lib.meta(name); p = lib.load(name); self.lay = m['port']['slots']; self.outs = m['port']['out_slices']
        self.st = PT.Strip([None if s == 'F' else p for s in self.lay]); self.h = self.st.zeros(B)

    def step(self, fields):
        """fields [B, nfield, 2] -> outputs [B, len(outs)] (arrow x of each output slice)"""
        self.h, ar = self.st.step(self.h, fields); return ar[:, self.outs, 0]


class Brain:
    def __init__(self, spec):
        self.spec = spec; ns = self.ns = spec['segments']; self.t = 0; cache = {}
        get = lambda n: cache.setdefault(n, lib.load(n))
        self.clock = Ring(get(spec['clock']['part']), spec['clock']['n'])
        assert sum(n for _, n in spec['wave']) == ns; self.wave = Chain(spec['wave'], get)
        self.c_prev = torch.zeros(1, 2); self.s_prev = torch.zeros(1, 2)
        # seek
        self.old = {}; self.seer = None
        if spec.get('seer'):
            import vision as VI; sv = spec['seer']; self.seer = VI.Seer(sv['bearing'], sv['steer'], sv.get('N', 12))
        elif spec['seek'].startswith('old:'):
            import vol as V, seek as SK; self.SK = SK; nm = spec['seek'][4:]; sd = int(nm[6]); self.old['seek'] = V.Ribbon([SK.load(sd, nm[7:])], [0] * SK.NSLICE)
        else: self.seek = Cell(spec['seek'])
        self.ant = Cell(spec['antenna']) if spec.get('antenna') else None; self.a_prev = torch.zeros(1, 2)
        # cord
        if isinstance(spec['cord'], str):
            import vol as V, bug as BG; self.old['cord'] = V.Ribbon([BG.cord_part(int(spec['cord'][-1]))], [0] * ns); self.so = torch.zeros(1)
        else: assert sum(n for _, n in spec['cord']) == ns; self.cord = Chain(spec['cord'], get)
        # legs
        if isinstance(spec['legs'], str):
            import leg as LG; self.LG = LG; self.old['legs'] = LG.legs_ribbon(LG.load(int(spec['legs'][-1])), ns)
        else:
            assert len(spec['legs']) == 2 * ns; self.groups = {}
            for i, n in enumerate(spec['legs']): self.groups.setdefault(n, []).append(i)
            self.cells = {n: Cell(n, len(ix)) for n, ix in self.groups.items()}
        self.twist = None                                                   # twist join on each leg's swing, turned by an angle part's arrow
        if spec.get('twist'): self.twist = Cell(spec['twist'], 2 * ns)

    @torch.no_grad()
    def step(self, eye, a, h, side, sg, feel=None, steer=None):
        ns = self.ns; self.t += 1
        # seek: eyes -> steer
        if self.seer is not None: s0 = self.seer.step(eye)                          # eye = ring brightness (vision.ring_eyes)
        elif 'seek' in self.old:
            s0 = float(self.old['seek'].step(torch.tensor(eye, dtype=torch.float32)[None, None].expand(1, self.SK.NSLICE, 2))[0, -1, 0])
        else: s0 = float(self.seek.step(torch.tensor([[eye]], dtype=torch.float32))[0, 0])
        if self.ant is not None:
            fl = feel if feel is not None else (0.0, 0.0)
            s0 = float(self.ant.step(torch.tensor([[[s0, 0.0], list(fl)]], dtype=torch.float32))[0, 0])
        if steer is not None: s0 = float(steer)                                       # a steer from outside (turn test, library/bendsteer.py)
        # cord
        if 'cord' in self.old:
            x = torch.zeros(1, ns, 2); x[:, :, 1] = 1.0; x[:, 0, 0] = self.so; s_seg = self.old['cord'].step(x)[0, :, 0]; self.so = torch.tensor(s0)
        else: s_seg = self.cord.step(self.s_prev)[0]; self.s_prev = torch.tensor([[s0, 0.0]])
        # clock and wave
        c = self.clock.step(); y = self.wave.step(self.c_prev)[0]; self.c_prev = torch.stack([c, torch.zeros_like(c)], 1)
        yl, sl = y.numpy()[sg], s_seg.numpy()[sg] * self.spec.get('leg_steer', 1.0) * (-1.0 if self.spec.get('reverse') else 1.0)   # reverse: the steer the legs hear is mirrored too        # leg_steer 0: legs walk straight, the body bends to turn (library/bendsteer.py)
        if 'legs' in self.old:
            LG = self.LG; xt = torch.tensor(LG.leg_inputs(yl, sl, a, h), dtype=torch.float32); L, R = self.old['legs']
            ol = L.step(xt[0::2][:, None].expand(-1, LG.NSLICE, -1))[:, -1]; orr = R.step(xt[1::2][:, None].expand(-1, LG.NSLICE, -1))[:, -1]
            act = np.zeros((2 * ns, 2)); act[0::2] = ol.numpy(); act[1::2] = orr.numpy(); return act, s0
        ws = np.stack([yl, sl], 1) * side[:, None]                                   # right legs: (wave, steer) through a half turn
        rv = -1.0 if self.spec.get('reverse') else 1.0                              # reverse: each leg mirrored front to back (own swing in, swing out)
        own = np.stack([rv * a / C.AMAX, 2 * h - 1], 1); f = torch.tensor(np.stack([ws, own], 1), dtype=torch.float32)
        act = np.zeros((2 * ns, 2))
        for n, ix in self.groups.items(): act[ix] = self.cells[n].step(f[ix]).numpy()
        if self.twist is not None:
            tw = self.twist; tw.h, ar = tw.st.step(tw.h, torch.tensor(np.stack([sl * side, np.zeros_like(sl)], 1)[:, None], dtype=torch.float32))
            m = torch.tensor(np.stack([act[:, 0], np.zeros(2 * ns)], 1), dtype=torch.float32); act[:, 0] = PT.turn(m, ar[:, tw.outs[0]])[:, 0].numpy()
        if rv < 0: act[:, 0] = -act[:, 0]
        return act, s0


def random_spec(ns, rng, pools, piece=4, clock_n=11):
    """every module's part drawn at random from its pool; chains cut into pieces of `piece` slices, each piece its own draw"""
    pick = lambda pool: pool[int(rng.integers(len(pool)))] if isinstance(pool, list) else pool
    cuts = [piece] * (ns // piece) + ([ns % piece] if ns % piece else [])
    spec = dict(segments=ns, clock=dict(part=pick(pools['clock']), n=clock_n), wave=[[pick(pools['wave']), n] for n in cuts], seek=pick(pools['seek']),
                antenna=pick(pools['antenna']) if pools.get('antenna') else None)
    if pools.get('twist'): spec['twist'] = pick(pools['twist'])
    if pools.get('bearing'): spec['seer'] = dict(bearing=pick(pools['bearing']), steer=pick(pools['steer']), N=12)
    spec['cord'] = [[pick(pools['cord']), n] for n in cuts] if isinstance(pools['cord'], list) else pools['cord']
    spec['legs'] = [pick(pools['legs']) for _ in range(2 * ns)] if isinstance(pools['legs'], list) else pools['legs']
    return spec
