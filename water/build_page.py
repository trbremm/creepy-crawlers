"""Build docs/water/index.html from water/web/page.html: inlines the critters runtime (walk/web: sim.js, vbug.js, seebug.js, libbug.js and their
parts), water/web/water.js with water/web/water_parts.json, and the results summary water/results/summary.json (water/summary.py).
  python water/build_page.py"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(HERE, '..', 'walk', 'web'); OUT = os.path.join(HERE, '..', 'docs', 'water')
rd = lambda p: open(p, encoding='utf-8').read()
p = rd(f'{HERE}/web/page.html')
p = p.replace('/*SIM*/', rd(f'{WEB}/sim.js')).replace('/*VBUG*/', rd(f'{WEB}/vbug.js') + '\nVBUG.load(' + rd(f'{WEB}/vbug_parts.json') + ');\n')
p = p.replace('/*SEEBUG*/', rd(f'{WEB}/seebug.js') + '\nSEEBUG.load(' + rd(f'{WEB}/seebug_parts.json') + ');\n').replace('/*LIBBUG*/', rd(f'{WEB}/libbug.js'))
p = p.replace('/*WATER*/', rd(f'{HERE}/web/water.js') + '\nWATER.load(' + rd(f'{HERE}/web/water_parts.json') + ');\n')
summ = f'{HERE}/results/summary.json'; p = p.replace('/*RESULTS*/', rd(summ) if os.path.exists(summ) else '{}')
os.makedirs(OUT, exist_ok=True); open(f'{OUT}/index.html', 'w', encoding='utf-8').write(p); print('wrote', f'{OUT}/index.html', len(p), 'bytes')
