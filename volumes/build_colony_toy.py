"""Pack the same developmental and signal functions as the Node experiment."""
import json
from pathlib import Path

here = Path(__file__).parent
site = here.parent / 'docs' / 'volume'
near = (site/'genome.html').read_text(encoding='utf-8')
header = near.split('<main>')[0].replace('Grow a pulse · DrFrankenstein', 'The dividing ear · DrFrankenstein')
src = (here/'genome_colonies.cjs').read_text(encoding='utf-8')
core = src[src.index('const {sin,'):src.index('const grammar=')] + src[src.index('const add='):src.index('const training=')]
lines = json.loads((here/'results/genome_colonies.json').read_text())['lines']
winner = next(l['best'] for l in lines if l['seed']==29 and not l['noCopy'])
template = (here/'colony_toy.html.in').read_text(encoding='utf-8')
out = header + template.replace('/* GROWTH */', core).replace('/* GENE */',json.dumps(winner))
rna = (here/'genome_transcripts.cjs').read_text(encoding='utf-8')
lines = json.loads((here/'results/genome_transcripts.json').read_text())['lines']
locus = next(l['locus'] for l in lines if l['seed']==29)
assert locus == [11,10,34,35,36], 'Check the splice labels'
out = out.replace('/* RNA */',rna[rna.index('const SUM='):rna.index('function colony(')])
out = out.replace('/* LOCUS */',json.dumps(locus))
(site/'colonies.html').write_text(out, encoding='utf-8')
