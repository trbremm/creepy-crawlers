"""Pool results/arena/*.jsonl: moving averages over WIN generations.  python arena_summary.py [WIN]"""
import json, glob, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); WIN = int(sys.argv[1]) if len(sys.argv) > 1 else 25
for f in sorted([f for f in glob.glob(f'{HERE}/results/arena/' + (sys.argv[2] if len(sys.argv) > 2 else 'arena_*') + '.jsonl') if 'v1nobody' not in f]):
    R = {}
    for l in open(f):
        q = json.loads(l)
        if 'migration' not in q: R[q['gen']] = q
    R = [R[g] for g in sorted(R)]; print(os.path.basename(f), len(R), 'gens')
    for a in range(0, len(R), WIN):
        r = R[a:a + WIN]; m = lambda k: np.mean([q[k] for q in r])
        g = {k: np.mean([q['gate_top3'][k] for q in r]) for k in r[0]['gate']}
        print(f"  g{a:4d}-{a + len(r) - 1:4d} top3 {m('top3'):6.1f} mean {m('mean'):6.1f} alive {m('alive_s'):5.1f}s surv {m('survivors'):4.1f} starve {m('starved'):4.1f} "
              f"pit {m('pit'):4.1f} eaten {m('eaten'):4.1f} food {m('food'):5.1f} bite_s {m('bite_s'):5.1f} eta {m('eta'):.3f} sig {m('sig'):.2f} dW2 {m('dW2'):.2f} | top3 gate " +
              ' '.join(f'{k[:4]} {v:.2f}' for k, v in g.items()) + ' | top3 body ' + ' '.join(f"{k} {np.mean([np.mean(q['body_top3'][k]) for q in r]):.2f}" for k in ('size', 'blen', 'wid', 'legl')) + ' front/rear legs ' + f"{np.mean([q['body_top3']['legl'][0] for q in r]):.2f}/{np.mean([q['body_top3']['legl'][7] for q in r]):.2f}")
