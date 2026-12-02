"""Counter tools with long read-out fits (REVIEW.md 2026-12-01 05:15, priorities 1 and 3).
Two counter tools per replicate, both 16 layers trained on 18 classes (own state x live-neighbour count):
  soup counter    runs/sp_counter_<10r+6>.pt     trained on random soups (has seen crowded neighbourhoods)
  family counter  runs/sp_counterfam_<10r+9>.pt  trained on mixed family scenes only (CDATA=mixed python spatial.py counter <seed>);
                  never sees dead-6, dead-8, alive-7, alive-8; dead-7 is rare
Each counter, frozen, with partners side by side below it (full 16-layer slabs, seams cut); only the read-out is fitted
(wo, bo), on mixed scenes only, 10,000 steps, scored at 600 / 3,000 / 10,000. Tested on all sets, soups included.
Partners:  none | families (still, osc, ship) | ship + 2 random slabs | 3 random slabs (frozen random init).
For each final volume: the rule table on soups (spatial.rule_table): fraction predicted alive per state x count.
Run from this folder:  REP=0 DEV=cuda python toolfit.py  -> results/toolfit_rep<r>.json (never overwrites)"""
import json, os, time
import numpy as np, torch
import spatial as S
import mixgrow as MG
torch.set_num_threads(1)
REP = MG.REP; CK = [int(x) for x in os.environ.get('CK', '600,3000,10000').split(',')]
F3 = MG.F3
PAR = {f: torch.load(f'runs/sp_{f}_{10 * REP + i}.pt') for i, f in enumerate(F3)}
rnd = lambda k: S.params(S.Layers(16, 5000 + 100 * REP + k))   # same random slabs as controls.py (full depth)
strip = lambda d: {k: v for k, v in d.items() if not k.startswith('head')}
TOOLS = {'family counter': strip(torch.load(f'runs/sp_counterfam_{10 * REP + 9}.pt')),
         'soup counter': strip(torch.load(f'runs/sp_counter_{10 * REP + 6}.pt'))}
PARTNERS = {'alone': [], 'families': [PAR[f] for f in F3], 'ship+random': [rnd(0), rnd(1), PAR['ship']], 'random x3': [rnd(0), rnd(1), rnd(2)]}
UNSEEN = [(0, 6), (0, 8), (1, 7), (1, 8)]   # (state, count) never shown by family scenes
OUT = dict(rep=REP, checks=CK, life_table=S.LIFE_TABLE, cond={}); t0 = time.time()


def table_summary(tab):
    wrong = [(s, k) for s in (0, 1) for k in range(9) if tab[s][k] is not None and round(tab[s][k]) != S.LIFE_TABLE[s][k]]
    return wrong, {f"{'alive' if s else 'dead'}-{k}": tab[s][k] for s, k in UNSEEN}


print(f'== toolfit rep {REP}: read-out only, mixed scenes, checks {CK}; % wrong on active cells')
for tool, CT in TOOLS.items():
    for pname, slabs in PARTNERS.items():
        name = f'{tool} + {pname}' if slabs else f'{tool} alone'
        C = MG.compose(slabs + [CT])[0] if slabs else {k: v.clone() for k, v in CT.items()}
        v, ntrain = MG.fit(C, None, 'readout', 'mixed', steps=max(CK), checks=CK)
        tab = S.rule_table(v, 'soup'); wrong, unseen = table_summary(tab)
        OUT['cond'][name] = dict(layers=v.D, trained_params=ntrain, checks={k: s['act'] for k, s in v.checks.items()},
                                 rule_table_soup=tab, wrong_entries=[f"{'alive' if s else 'dead'}-{k}" for s, k in wrong], unseen=unseen)
        print(f'  {name:32s} D={v.D:2d} w={ntrain:3d} | ' + ', '.join(f"{k}: mixed {s['act']['mixed']:.2f} soup {s['act']['soup']:.2f}" for k, s in v.checks.items())
              + f" | wrong rule entries {OUT['cond'][name]['wrong_entries']} | unseen {unseen} | {time.time() - t0:5.0f}s", flush=True)

os.makedirs('results', exist_ok=True)
path = f'results/toolfit_rep{REP}.json'; n = 1
while os.path.exists(path): path = f'results/toolfit_rep{REP}_{n}.json'; n += 1
json.dump(OUT, open(path, 'w')); print('wrote', path, f'({time.time() - t0:.0f}s)')
