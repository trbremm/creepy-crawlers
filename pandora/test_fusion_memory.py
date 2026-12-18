"""State and causal checks for the live Fusion 2 worker."""
import json
import subprocess
import unittest
from mendel.fusion_memory import grow, write
from .fusion_memory import FILES, ROOT


class FusionMemory(unittest.TestCase):
    def test_validate(self):
        card = write()
        card["temporal"]["depth"] = 1
        with self.assertRaises(ValueError):
            grow(card)

    def test_local(self):
        cmd = ["node", "--permission", *["--allow-fs-read="+f for f in FILES],
               "--input-type=module", "-e", """
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {leaf,fuse,develop} from './volumes/fusion_memory.mjs';
const board=JSON.parse(readFileSync(0,'utf8'));
const left=develop(board,leaf('A')),right=develop(board,leaf('B'));
for(let i=0;i<50;i++){
  left.step(i%5?{}:{hits:[[0,0]]});
  right.step(i%5?{}:{hits:[[0,4]]});
}
const a=left.save(),b=right.save(),s=fuse(a,b);
assert.throws(()=>fuse(a,a));
assert.deepEqual(s.sheets,[a.sheets[0],b.sheets[0]]);
assert.deepEqual(s.sensor.load,a.sensor.load.concat(b.sensor.load,Array(25).fill(0)));
assert(s.sheets[0].sheet.cells.some(c=>c.active.length));
const ab=develop(board,s,{cut:1});
for(let i=0;i<13;i++){
  const u=left.step(),v=right.step(),joined=ab.step();
  assert.deepEqual(joined.history,[u.history[0],v.history[0]]);
  assert.deepEqual(joined.readings.slice(0,2),[u.readings[0],v.readings[0]]);
}
const joined=develop(board,s);
joined.step({hits:[[0,0],[1,2]]});
const saved=joined.save(), restored=develop(board,JSON.parse(JSON.stringify(saved)));
for(let i=0;i<25;i++){
  const event=i===8?{touch:[2,-1]}:{};
  assert.deepEqual(joined.step(event),restored.step(event));
}
assert.deepEqual(joined.save(),restored.save());
assert.throws(()=>joined.step({hits:[[0,3]]}));
assert.throws(()=>joined.step({touch:[2,0]}));
assert.deepEqual(a.sheets[0],s.sheets[0]);
"""]
        subprocess.run(cmd, input=json.dumps(grow(write())).encode(), check=True,
                       timeout=60, cwd=ROOT)
