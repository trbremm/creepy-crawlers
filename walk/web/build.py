import json
p = open('page.html').read()
p = p.replace('/*SIM*/', open('sim.js').read()).replace('/*RULES*/', open('rules.js').read()).replace('/*LEARN*/', open('learner.js').read())
if '/*TAPE*/' in p:
    w = json.load(open('tape_lobe.json'))['W']
    p = p.replace('/*TAPE*/', open('tape.js').read() + '\nTAPE.load(' + json.dumps({k: (v if isinstance(v, list) else v) for k, v in w.items()}) + ');\n')
open('out/index.html', 'w').write(p)
