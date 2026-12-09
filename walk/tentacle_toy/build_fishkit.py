"""Build docs/tentacle/fishkit.js: everything the feeding game's prey fish need, in one classic script loaded before the page's module.
vbug.js + seebug.js + libbug.js (walk/web, with their parts), water.js (water/web, with water_parts.json), the shelf arrow adders
(docs/terrain/adders.js, for the danger eye) and tfish.js (this folder). Run from the repo root: python walk/tentacle_toy/build_fishkit.py"""
import os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
rd = lambda p: open(os.path.join(R, p), encoding='utf8').read()
parts = ['// Built by walk/tentacle_toy/build_fishkit.py: shelf runtime for the prey fish of the tentacle feeding game. Do not edit by hand.',
         rd('walk/web/vbug.js'), 'VBUG.load(' + rd('walk/web/vbug_parts.json') + ');',
         rd('walk/web/seebug.js'), 'SEEBUG.load(' + rd('walk/web/seebug_parts.json') + ');',
         rd('walk/web/libbug.js'), rd('water/web/water.js'), 'WATER.load(' + rd('water/web/water_parts.json') + ');',
         rd('docs/terrain/adders.js'), rd('walk/tentacle_toy/tfish.js')]
open(os.path.join(R, 'docs/tentacle/fishkit.js'), 'w', encoding='utf8').write('\n'.join(parts) + '\n')
print('docs/tentacle/fishkit.js', os.path.getsize(os.path.join(R, 'docs/tentacle/fishkit.js')), 'bytes')
