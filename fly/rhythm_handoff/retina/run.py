"""Build the same packet as the cadence school. Expose only its stimulus for scoring."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

base = Path('../results/20261212/worker-01')
source = (base/'sensor.cjs').read_text()
def replace(old,new):
    global source
    assert source.count(old)==1
    source=source.replace(old,new)
replace('module.exports = ({makeCadence})', 'module.exports = detect => ({makeCadence})')
replace(', age = Infinity','')
replace('    age += dt;\n','')
replace('    let pulse = false;', '    const pulse = previous !== null && detect(previous, ring);')
replace('          pulse = sum > 0 && age > 0.025;\n          if (pulse) age = 0;\n','')
Path('sensor.cjs').write_text(source)
with tempfile.TemporaryDirectory() as work:
    packet = Path(work)/'packet'
    subprocess.run([sys.executable,'../benchmark.py','prepare',packet],check=True)
    with (packet/'arena.cjs').open('a') as f:
        f.write('\nmodule.exports = {isPulse};\n')
    files = [base/'sensor.cjs',base/'pilot.cjs',Path('../school/s1.cjs'),Path('fresh.json'),
             Path('sensor.cjs'),*Path('.').glob('p?.cjs'),*packet.glob('*.js'),*packet.glob('*.cjs')]
    Path('hashes.json').write_text(json.dumps({str(p) if p.parent!=packet else 'packet/'+p.name:
        hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
    subprocess.run(['node','test.cjs',packet],check=True)
