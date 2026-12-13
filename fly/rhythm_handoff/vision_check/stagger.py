"""Instrument a disposable flight packet, leaving the live sensor untouched."""
import subprocess, sys, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as work:
    packet=Path(work)/'packet'
    subprocess.run([sys.executable,'../benchmark.py','prepare',packet],check=True)
    with (packet/'arena.cjs').open('a') as f:
        f.write('\nmodule.exports = {isPulse};\n')
    path=packet/'flight.cjs'
    code=path.read_text()
    marker='cue = vector(sensor(ring, TICK)'
    assert code.count(marker)==1
    path.write_text(code.replace(marker,'fixture.observe(time,ring,background,bright);\n        '+marker))
    subprocess.run(['node','stagger.cjs',packet],check=True)
