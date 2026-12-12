"""Change only the decoy word in the benchmark. Use all three seeds on the same scenes."""
from flight import HERE, ROOT, benchmark, worker, cadence, prefix, seeds
import json
import tempfile
import subprocess
from pathlib import Path

scores = {}
with tempfile.TemporaryDirectory() as tmp:
    packet = Path(tmp) / 'packet'
    benchmark.prepare(packet)
    for name in ['pilot', 'sensor']:
        (packet / f'{name}.cjs').write_bytes((worker / f'{name}.cjs').read_bytes())
    arena = (packet/'arena.cjs').read_text()
    source = arena[:arena.index('function replay')]
    source += """
    const pilot=require('./pilot.cjs'),sensor=require('./sensor.cjs');
    const scenes=JSON.parse(fs.readFileSync(process.argv[2]));
    const out={};
    for (const word of ['SSLSLL','SSSLLL']) {
      const probe = (time,scene)=>isPulse(time,scene,true,word);
      out[word]=scenes.map(scene=>run(pilot,sensor,scene,'visual',false,{
        sensorPorts:{makeCadence:require('./cadence.cjs')}, reject:true,
        brightness:time=>probe(time,scene)?1:.25}));
    }
    console.log(JSON.stringify(out));
    """
    source = source.replace('onset}, reject)', 'onset}, reject, word)').replace(
        '[short, short, long, long]', "Array.from(word,c=>c==='S'?short:long)")
    assert 'Array.from(word' in source and 'reject, word)' in source
    (packet/'probe.cjs').write_text(source)
    for seed in seeds:
        (packet/'cadence.cjs').write_text(cadence(seed))
        r = json.loads(subprocess.check_output(['node',packet/'probe.cjs',HERE/'worlds.json']))
        scores[seed] = r
        for word, runs in r.items():
            print(seed,word,sum(x['pass'] for x in runs),sum(x['capture'] is not None for x in runs),flush=True)
(HERE/(prefix+'scramble.json')).write_text(json.dumps(scores,indent=1))
