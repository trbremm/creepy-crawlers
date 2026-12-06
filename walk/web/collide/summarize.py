import json,glob,statistics as st,sys
d=sys.argv[1] if len(sys.argv)>1 else '.'
for v in ['before','final','backoff','obst','obstBT0','obstThin','push','pushfeel']:
  R=[json.load(open(f)) for f in sorted(glob.glob(f'{d}/{v}_s*.json'))]
  if not R: continue
  f=lambda k: [r[k] for r in R]
  dt=lambda c: [r['deaths'][c] for r in R]
  m=lambda L:f"{st.mean(L):.3g}±{st.stdev(L)/len(L)**.5:.2g}"
  print(f"{v:9s} n={len(R)} clip%={m([100*x for x in f('clipFrac')])} depth={m(f('clipMeanDepth'))} overlap={m(f('overlapPairsPerSample'))} eaten={m(f('eaten'))} mates={m(f('mateVisits'))} spider={m(dt('spider'))} pit={m(dt('pit'))} hunger={m(dt('hunger'))} cold={m(dt('cold'))} all={m([sum(r['deaths'].values()) for r in R])} ms/step={m(f('msPerStep'))} errs={sum(len(r['errors']) for r in R)}")
