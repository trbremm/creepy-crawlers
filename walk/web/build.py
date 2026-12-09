import json
p = open('page.html').read()
p = p.replace('/*SIM*/', open('sim.js').read()).replace('/*RULES*/', open('rules.js').read()).replace('/*LEARN*/', open('learner.js').read())
if '/*TAPE*/' in p:
    w = json.load(open('tape_lobe.json'))['W']
    p = p.replace('/*TAPE*/', open('tape.js').read() + '\nTAPE.load(' + json.dumps({k: (v if isinstance(v, list) else v) for k, v in w.items()}) + ');\n')
if '/*RHY*/' in p:
    w = json.load(open('rhythm_lobe.json'))['W']
    p = p.replace('/*RHY*/', open('rhythm.js').read() + '\nRHY.load(' + json.dumps(w) + ');\n')
if '/*VBUG*/' in p:
    p = p.replace('/*VBUG*/', open('vbug.js').read() + '\nVBUG.load(' + open('vbug_parts.json').read() + ');\n')
if '/*SEEBUG*/' in p:
    p = p.replace('/*SEEBUG*/', open('seebug.js').read() + '\nSEEBUG.load(' + open('seebug_parts.json').read() + ');\n')
if '/*ADDERS*/' in p:
    p = p.replace('/*ADDERS*/', open('../../docs/terrain/adders.js').read())
if '/*LIBBUG*/' in p:
    p = p.replace('/*LIBBUG*/', open('libbug.js').read() + '\nLIBBUG.load(' + open('libbug_parts.json').read() + ');\n')
open('out/index.html', 'w').write(p)
