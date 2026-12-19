// Run from the repository root with node pillbug/arousal447.mjs
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { course, createPillbug } from '../docs/pillbug/sim.mjs';
import { grownHead } from '../docs/pillbug/grown.mjs';
import { GENOME } from '../docs/pillbug/grown-genome.mjs';

// Run the real exporter in a disposable tree. Never rewrite the site.
const genomes = JSON.parse(execFileSync('python', ['-B', '-c', `
from pathlib import Path
import tempfile, json, shutil, subprocess, sys
source = json.loads(Path("pillbug/genome.json").read_bytes())
typed = "autobrain/out/pillbug.design.json"
clock = source["beat"]["grown"]
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    (root/"docs/pillbug").mkdir(parents=True)
    for name in ("pillbug/grown-export.py",source["wants"]["from"],typed,
                 clock+"/descriptor.json",clock+"/growth.json"):
        (root/name).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(name, root/name)
    result = {}
    for arm in ("stock","changed","deleted","typed"):
        g = json.loads(json.dumps(source))
        if arm == "changed":
            g["arousal"]["vigour"] = "constant"
        if arm == "deleted":
            del g["arousal"]
        if arm == "typed":
            g["wants"]["from"] = typed
        (root/"pillbug/genome.json").write_text(json.dumps(g),encoding="utf8")
        subprocess.run([sys.executable,"-B","pillbug/grown-export.py"],cwd=root,
                       stdout=subprocess.PIPE,check=True)
        js = (root/"docs/pillbug/grown-genome.mjs").read_text(encoding="utf8")
        result[arm] = json.loads(js.split("export const GENOME = ")[1].strip()[:-1])
print(json.dumps(result))
`], { encoding: 'utf8' }));
assert.deepEqual(genomes.stock, GENOME);
assert.equal(genomes.stock.arousal.vigour, 'need');
assert.equal(genomes.changed.arousal.vigour, 'constant');
assert(!('arousal' in genomes.deleted));
assert.deepEqual(genomes.typed.wants.design, GENOME.wants.typed);

function trip(kind, seed, source, watch) {
  const reads = { arousal: 0, wants: 0 };
  const raw = structuredClone(source);
  const genome = watch ? new Proxy(raw, {
    get(obj, key) {
      if (Object.hasOwn(reads, key)) reads[key]++;
      return obj[key];
    }
  }) : raw;
  const brain = grownHead({ genome });
  const commands = createHash('sha256'), path = createHash('sha256');
  let ticks = 0, mismatch = 0, min = Infinity, max = -Infinity;
  const step = brain.step;
  brain.step = (senses, body) => {
    const out = step(senses, body);
    commands.update(JSON.stringify(out));
    ticks++;
    mismatch += Number(out.seek !== body.need * (1 - senses.cover));
    min = Math.min(min, out.seek);
    max = Math.max(max, out.seek);
    return out;
  };
  const bug = createPillbug({world: course(kind, 1301), seed, density: 8,
    rollCost: 'motor', legClimb: true, brain});
  let s = bug.snapshot();
  while (s.arrivedAt === null && s.time < 90) {
    bug.step();
    s = bug.snapshot();
    path.update(JSON.stringify([s.position, s.heading, s.posture, s.energy]));
  }
  assert(ticks > 0);
  return {reads, ticks, mismatch, min, max, commands: commands.digest('hex'),
    path: path.digest('hex'), arrived: s.arrivedAt, energy: s.energy,
    memory: createHash('sha256').update(JSON.stringify(brain.memory())).digest('hex')};
}

const rows = [];
for (const kind of ['smooth', 'mixed']) for (const seed of [1,2,3]) {
  const arms = {};
  for (const [name, g] of Object.entries(genomes)) arms[name] = trip(kind, seed, g, true);
  const plain = trip(kind, seed, GENOME, false);
  assert.deepEqual({...arms.stock, reads: plain.reads}, plain);
  rows.push({kind, seed, arms});
}
const url = new URL('./arousal447.json', import.meta.url);
if (process.argv.includes('--check')) assert.deepEqual(rows, JSON.parse(readFileSync(url)));
else console.log(JSON.stringify(rows, null, 2));
