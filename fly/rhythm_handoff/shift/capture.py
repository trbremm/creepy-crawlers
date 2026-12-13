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
    path.write_text(code.replace(marker,'const local=fly.R[0].map((_,j)=>fly.R.reduce((s,row,i)=>s+row[j]*(fruit[i]-fly.p[i]),0)); fixture.observe(time,ring,Math.atan2(local[1],local[0]),bright,capture);\n        '+marker))
    subprocess.run(['node','windows.cjs',packet,*sys.argv[1:]],check=True)
