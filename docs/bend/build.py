"""Build docs/bend/index.html from template.html: inlines the browser engine (walk/web: sim.js, vbug.js, seebug.js, libbug.js and their
parts) and the results table (written by library/bendsteer_summary.py into results.html). python docs/bend/build.py"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(HERE, '..', '..', 'walk', 'web')
r = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
eng = r(WEB, 'sim.js') + '\n' + r(WEB, 'vbug.js') + '\nVBUG.load(' + r(WEB, 'vbug_parts.json') + ');\n' + r(WEB, 'seebug.js') + '\nSEEBUG.load(' + r(WEB, 'seebug_parts.json') + ');\n' + r(WEB, 'libbug.js') + '\nLIBBUG.load(' + r(WEB, 'libbug_parts.json') + ');\n'
res = r(HERE, 'results.html') if os.path.exists(os.path.join(HERE, 'results.html')) else '<p>Runs in progress.</p>'
p = r(HERE, 'template.html').replace('/*ENGINE*/', eng).replace('/*RESULTS*/', res)
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(p); print('wrote docs/bend/index.html', len(p), 'bytes')
