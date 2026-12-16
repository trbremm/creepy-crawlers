"""The library bug at another point density, module by module (thread "Direct the pending density fixes", log 2026-12-12).

Each part has a ½x/1x/2x/3x verdict alone (library/density_status.py). This asks the creature question: which module breaks the
composed bug (library/compose.py, the critters toy's bugs A, B, C of library/export_libbug.py) away from 1x, and does a field
part (library/fieldpart.py) that holds ½x alone also hold it in the body?

Every strip of the chosen modules is a fresh cloud at density M (fieldpart.CloudStrip: old 16-point parts thinned by random keep
below 1x or copied above, field parts sampled afresh, field slices even, links averaged, jitter 0.05). Modules not listed in MODS stay
the exact trained 1x strips (port.Strip). A new cloud is drawn for every world (cloud seed = world seed + 7919 * M).
  BUG=A M=0.5 MODS=all SWAP=wave,twist WORLDS=10 python library/bug_density.py  -> library/results/bug_density/<tag>.json
MODS: comma list of clock, wave, seek, cord, legs, twist, or 'all' (default) or 'none' (exact 1x bug).
SWAP: modules whose parts become their field versions (same seed): clock (the ring only) or wave (ring and chain) wave_invert_s{k} -> wave_invert_field_s{k};
twist angle_s{k} -> angle_field_s{k}; seek seek_v3_s{k} -> seek_v3_field_s{k}; cord relay_s{k} -> frelay_L1H3_s{k}. Legs have none.
SPECS=before (default; the toy bugs before 2026-12-12) or toy (export_libbug.BUGS now: field cord + twist baked as <name>@1x).
Worlds: WBASE (default 300000, fresh: the arena used 100000+ and the toy bugs were picked there)."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, lib, compose as CP, fieldpart as FP
import bug as BG
import importlib.util as _iu
_sp = _iu.spec_from_file_location('libexport', os.path.join(HERE, 'export_libbug.py')); EX = _iu.module_from_spec(_sp); _sp.loader.exec_module(EX)
torch.set_num_threads(1)
BUG, M, NS = os.environ.get('BUG', 'A'), float(os.environ.get('M', '0.5')), int(os.environ.get('NS', '4'))
MODS = os.environ.get('MODS', 'all'); SWAP = [s for s in os.environ.get('SWAP', '').split(',') if s]
WORLDS, WBASE = int(os.environ.get('WORLDS', '10')), int(os.environ.get('WBASE', '300000')); OUT = os.environ.get('OUT', '')
ALL = ['clock', 'wave', 'seek', 'cord', 'legs', 'twist']
MODS = ALL if MODS == 'all' else ([] if MODS == 'none' else MODS.split(','))
FIELD_OF = {'wave_invert_s': 'wave_invert_field_s', 'angle_s': 'angle_field_s', 'seek_v3_s': 'seek_v3_field_s', 'relay_s': 'frelay_L1H3_s'}
LEGPART = os.environ.get('LEGPART', 'leg_field_best_s4')   # SWAP=legs: the leg part every leg gets
SPECS = os.environ.get('SPECS', 'before')   # before: the toy bugs as they were before this thread (export_libbug.BUGS_BEFORE_1212); toy: export_libbug.BUGS now
_plain, _load = PT.Strip, lib.load


CUR = {'mod': 'clock'}


_meta = lib.meta
PERLEG = int(os.environ.get('PERLEG', '0'))
SETTLE = os.environ.get('SETTLE', '')   # readout | point | link: every strip of MODS settles toward its own 1x self on inputs recorded in a 1x day (library/settle.py, log 2026-12-13)
LEGARM = os.environ.get('LEGARM', '')   # nojit: leg clouds without jitter; quad / quadnoself: arc-quadrature leg clouds (legwhy.GroupStrip, log 2026-12-13 10:35)
LEGSPLIT = os.environ.get('LEGSPLIT', '')   # field: only the legs' field (port) slices at density M, part slices at 1x; part: the reverse   # 1: every leg its own cell (own cloud) instead of one shared strip for all legs of a part


def meta(name): return _meta(name.split('#')[0])


def load(name):
    """lib.load that also returns field parts (FieldPart modules). A baked name <field part>@1x (what the toy runs) is the baked 1x
    sample when its module stays at 1x and the field part itself, resampled at density M, when its module is in MODS"""
    name = name.split('#')[0]
    if name.endswith('@1x'): return FP.load(name[:-3]) if CUR['mod'] in MODS else _load(name)
    return FP.load(name) if lib.meta(name).get('field') else _load(name)


def swap(name):
    for a, b in FIELD_OF.items():
        if name.startswith(a) and name[len(a):].isdigit(): return b + name[len(a):]
    raise KeyError(f'no field version of {name}')


def make_spec(bug, ns, sw):
    if SPECS == 'before': EX.BUGS = EX.BUGS_BEFORE_1212
    sp = EX.spec(bug, ns)
    if 'clock' in sw or 'wave' in sw: sp['clock']['part'] = swap(sp['clock']['part'])   # clock: only the ring; wave: ring and wave chain
    if 'wave' in sw: sp['wave'] = [[swap(p), n] for p, n in sp['wave']]
    if 'twist' in sw: sp['twist'] = swap(sp['twist'])
    if 'seek' in sw: sp['seek'] = swap(sp['seek'])
    if 'cord' in sw: sp['cord'] = [[swap(p), n] for p, n in sp['cord']]
    if 'legs' in sw: sp['legs'] = [LEGPART] * len(sp['legs'])
    if PERLEG: sp['legs'] = [f'{n}#{i}' for i, n in enumerate(sp['legs'])]           # every leg the same candidate leg part (LEGPART)
    return sp


class DBrain(CP.Brain):
    """compose.Brain with each module built at its own density: the strips it makes while module X is built come from route(X)"""
    def __init__(self, spec, m, mods, rng):
        def route(mod):
            CUR['mod'] = mod
            if mod in mods:
                if mod == 'legs' and LEGARM == 'nojit': return lambda slots, loop=False: FP.CloudStrip(slots, m, rng, sigma=0.0, loop=loop)
                if mod == 'legs' and LEGARM.startswith('settle'):
                    import legwhy; return lambda slots, loop=False: legwhy.Settled(slots, m, rng, loop=loop, mode=LEGARM.split('-')[1])
                if mod == 'legs' and LEGARM.startswith('quad'):
                    import legwhy; return lambda slots, loop=False: legwhy.GroupStrip(slots, m, rng, noself=LEGARM == 'quadnoself')
                if mod == 'legs' and LEGSPLIT == 'field': return lambda slots, loop=False: FP.CloudStrip(slots, 1.0, rng, loop=loop, m_field=m)
                if mod == 'legs' and LEGSPLIT == 'part': return lambda slots, loop=False: FP.CloudStrip(slots, m, rng, loop=loop, m_field=1.0)
                return lambda slots, loop=False: FP.CloudStrip(slots, m, rng, loop=loop)
            # modules kept at 1x: exact port.Strip, or for a field part its fixed 1x sample (no jitter)
            return lambda slots, loop=False: (FP.CloudStrip(slots, 1.0, rng, sigma=0.0, loop=loop) if any(isinstance(q, FP.FieldPart) for q in slots) else _plain(slots, loop=loop))
        CUR['mod'] = 'clock'; lib.load = load; lib.meta = meta; orig_cell, orig_chain, orig_ring = CP.Cell.__init__, CP.Chain.__init__, CP.Ring.__init__; nchain = [0]
        self.made = []
        def hook(f, mod):
            def mk(slots, loop=False):
                st = f(slots, loop=loop); self.made.append((mod, st, slots, loop)); return st
            return mk
        _route = route
        route = lambda mod: hook(_route(mod), mod)
        # compose.Brain builds in this order: clock ring, wave chain, seek cell, cord chain, leg cells, twist cell
        def ring(self_, *a, **k): PT.Strip = route('clock'); orig_ring(self_, *a, **k)
        def chain(self_, *a, **k): PT.Strip = route('wave' if nchain[0] == 0 else 'cord'); nchain[0] += 1; orig_chain(self_, *a, **k)
        def cell(self_, name, B=1):
            PT.Strip = route('seek' if nchain[0] == 1 and name == spec.get('seek') else ('twist' if name == spec.get('twist') else 'legs')); orig_cell(self_, name, B)
        CP.Ring.__init__, CP.Chain.__init__, CP.Cell.__init__ = ring, chain, cell
        try: super().__init__(spec)
        finally: CP.Ring.__init__, CP.Chain.__init__, CP.Cell.__init__ = orig_ring, orig_chain, orig_cell; PT.Strip = _plain; lib.load = _load; lib.meta = _meta


def remembered_day(sp):
    """the exact-1x bug lives one day on a world no test uses (900000); every strip's inputs are recorded, in build order"""
    import settle as SE
    rec = SE.Recorder(); br = DBrain(sp, 1.0, [], np.random.default_rng(1))
    for mod, st, slots, loop in br.made: rec.wrap(st)
    BG.day(br, NS, 900000); return rec


def settle_brain(br, rec):
    import settle as SE
    losses = []
    for i, (mod, st, slots, loop) in enumerate(br.made):
        if mod not in MODS: continue
        X, T = rec.inputs(i)
        losses.append(SE.settle(st, SE.ref_of(slots, loop), X, SETTLE, T=T, seed=i))
    return losses


def main():
    sp = make_spec(BUG, NS, SWAP); res = []; t0 = time.time(); rec = remembered_day(sp) if SETTLE else None
    for w in range(WORLDS):
        ws = WBASE + w; rng = np.random.default_rng(ws + int(7919 * M))
        br = DBrain(sp, M, MODS, rng)
        if SETTLE: settle_brain(br, rec)
        r = BG.day(br, NS, ws); res.append(dict(world=ws, **r))
    e = [r['eaten'] for r in res]
    tag = f'{"toy_" if SPECS == "toy" else ""}{LEGPART + "_" if "legs" in SWAP else ""}{"perleg_" if PERLEG else ""}{"split-" + LEGSPLIT + "_" if LEGSPLIT else ""}{"arm-" + LEGARM + "_" if LEGARM else ""}{"settle-" + SETTLE + "_" if SETTLE else ""}{BUG}_ns{NS}_m{M:g}_{"-".join(MODS) or "none"}{"_sw-" + "-".join(SWAP) if SWAP else ""}{OUT}'
    print(f'{SPECS} bug {BUG} ns {NS} m {M:g} mods {",".join(MODS) or "none"} swap {",".join(SWAP) or "-"}: food {np.mean(e):.2f} sd {np.std(e):.2f} '
          f'dist {np.mean([r["dist"] for r in res]):.1f} ({WORLDS} worlds) {time.time() - t0:.0f}s', flush=True)
    os.makedirs(f'{HERE}/results/bug_density', exist_ok=True)
    json.dump(dict(specs=SPECS, bug=BUG, ns=NS, m=M, mods=MODS, swap=SWAP, spec=sp, worlds=res, food=float(np.mean(e))),
              open(f'{HERE}/results/bug_density/{tag}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
