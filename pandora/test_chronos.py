import json
import subprocess
import unittest
from .chronos import ROOT, chronos, worker, practice


class Chronos(unittest.TestCase):
    def test_validate(self):
        card=chronos.write()
        card["pupil"]["periods"][0]=0
        with self.assertRaises(ValueError):
            chronos.grow(card)

    def test_reflex_and_causality(self):
        board=chronos.grow(chronos.write())
        stream=practice(13)
        frames=worker(True,board=board,worlds=[stream])[0]
        cmd=["node","--permission","--allow-fs-read=volumes/chronos.mjs",
             "--input-type=module","-e","""
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {learn,develop} from './volumes/chronos.mjs';
const {frames,g}=JSON.parse(readFileSync(0,'utf8'));
const x=frames.map(v=>v.map(a=>a*g.scale));
const m=learn(g,x);
assert.equal(m.marks,16);
const b=develop(g,m.banks.both,'both'),r=develop(g,m.banks.both,'reflex');
const rotated=develop(g,m.banks.both,'rotated'),sync=develop(g,m.banks.both,'sync');
let count=0;
for(const v of x){
  const a=b.step(v),c=r.step(v);
  for(const k of a.events)assert(c.events.includes(k));
  assert.deepEqual(sync.step(v).events,rotated.step(v).events);
  assert.deepEqual(r.save().state.reflex,v);
  count+=a.events.length;
}
assert(count>0);
const state=r.save(),reopen=develop(g,m.banks.both,'reflex',structuredClone(state));
for(const v of x.slice(0,320))assert.deepEqual(r.step(v),reopen.step(v));
assert.deepEqual(r.save(),reopen.save());
assert.throws(()=>learn(g,x.map(v=>v.map(()=>0))));
"""]
        subprocess.run(cmd,input=json.dumps(dict(g=board["pupil"],frames=frames)).encode(),
                       cwd=ROOT,timeout=60,check=True)

    def test_distal_only(self):
        board=chronos.grow(chronos.write())
        a=dict(ticks=130,hits=[[0,0,1]])
        b=dict(ticks=130,hits=[[0,0,1],[6,0,1]])
        x,y,z=worker(True,board=board,worlds=[a,b,dict(b,cut=True)])
        self.assertEqual(x[:33],y[:33])
        self.assertNotEqual(x[33:],y[33:])
        self.assertFalse(any(any(v) for v in z))

    def test_sibling_continuations(self):
        board=chronos.grow(chronos.write())
        frames=worker(True,board=board,worlds=[practice(13)])[0]
        fit=worker(g=board["pupil"],practice=frames,streams=[frames[:170]],checkpoint=True)
        resume={m:x["state"] for m,x in fit["panels"][0].items()}
        one,two=worker(g=board["pupil"],model=fit["pupil"],resume=resume,
                       streams=[frames[170:224]]*2,checkpoint=True)["panels"]
        self.assertEqual(one,two)
