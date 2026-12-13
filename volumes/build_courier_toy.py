"""Build the offline courier toy from the same frozen policy and live step."""
from pathlib import Path
import json

root = Path(__file__).parent
site = root.parent / 'docs' / 'volume'
header = (site/'genome.html').read_text(encoding='utf8').split('<main>')[0]
header = header.replace('Grow a pulse ·', 'Two couriers ·')
src = (root/'genome_couriers.cjs').read_text(encoding='utf8')
food = (root/'genome_foragers.cjs').read_text(encoding='utf8')
data = json.loads((root/'results/genome_couriers.json').read_text())
core = food[food.index('function random'):food.index('const sum=')]
core += food[food.index('function worlds'):food.index('function hatch')]
core += src[src.index('const frames='):src.index('const net=')]
core += src[src.index('function writer'):src.index('function live')]
core += src[src.index('function scenes'):src.index('function train')]
core += 'const table='+json.dumps(data['table'])+',genes='+json.dumps(data['lines'][0]['g'])+';'
toy = (root/'courier_toy.html.in').read_text(encoding='utf8')
(site/'couriers.html').write_text(header+toy.replace('/* ENGINE */',core),encoding='utf8')
