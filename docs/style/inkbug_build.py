"""Refresh docs/style/inkbug.js from the critters toy's source (walk/web/page.html): copies the bug-drawing functions unchanged
between the '---- copied' and '---- end of copy' markers. Run after changing the critters drawing:  python docs/style/inkbug_build.py"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
L = (ROOT / 'walk/web/page.html').read_text(encoding='utf-8').split('\n')
NAMES = ['path', 'stroke', 'dots', 'resample', 'spineNormals', 'softMax', 'outline', 'WH', 'burnShade', 'shadowOf', 'inkBody', 'limb',
         'grooves', 'knee3', 'drawLeg3', 'spiderLeg', 'eyesAt', 'drawMilli',
         'chaikin', 'blurR', 'nearIdx', 'creaseAt', 'segForms', 'stubLeg', 'abdomenMarks', 'speciesEyes', 'drawBug']
def grab(name):
    pat = re.compile(r'^(function %s\(|const %s = )' % (name, name))
    for i, l in enumerate(L):
        if pat.match(l):
            depth, out = 0, []
            for j in range(i, len(L)):
                out.append(L[j]); depth += L[j].count('{') - L[j].count('}')
                if depth <= 0 and '{' in ''.join(out): return '\n'.join(out)
    raise SystemExit('missing ' + name)
p = ROOT / 'docs/style/inkbug.js'; s = p.read_text(encoding='utf-8')
a = s.index('// ---- copied from walk/web/page.html ----\n') + len('// ---- copied from walk/web/page.html ----\n'); b = s.index('// ---- end of copy ----')
p.write_text(s[:a] + '\n'.join(grab(n) for n in NAMES) + '\n' + s[b:], encoding='utf-8'); print('inkbug.js refreshed,', len(NAMES), 'functions')
