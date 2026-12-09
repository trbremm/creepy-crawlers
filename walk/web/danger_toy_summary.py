# python walk/web/danger_toy_summary.py walk/web/results/danger_toy/spider  (or .../nospider): totals per arm from danger_toy_eval.js
import json,sys
d0=sys.argv[1]
for a in ['two','ring','d1','d2','d3']:
    W=json.load(open(f'{d0}/{a}.json'))['worlds']
    n=len(W); f=lambda k: sum(w[k] for w in W)
    T=f('ticks')
    print(f"{a:5} worlds {n} food {f('eaten'):4} food/min {f('eaten')/(T*0.02/60):5.2f} wet {f('wet'):5} ({100*f('wet')/T:4.1f}%) inPit {f('inPit'):4} near {100*f('near')/T:4.1f}% minutes {T*0.02/60:5.1f} died {[w['died'] for w in W if w['died']]}")
