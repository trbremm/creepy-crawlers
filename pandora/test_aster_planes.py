"""Nested reader controls and exact recovery of the previous field."""
import json
import subprocess
import unittest
from .aster_planes import aster, mendel, FILES, ROOT



def sense(directions, parent=False, **cut):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    cmd[-1] = cmd[-1].replace("./volumes/aster.mjs","./volumes/aster_survival.mjs" if parent else "./volumes/aster_planes.mjs")
    samples = [dict(t=i/10,light=35,velocity=[.01,0],
                    ports=dict(velocity=[.01,0],applied_roll=[.02*d,0]))
               for i,d in enumerate(directions)]
    writer = mendel
    data = json.dumps(dict(board=writer.grow(writer.write()),samples=samples,cut=cut))
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))
    assert not out["attempts"]
    return out


class Planes(unittest.TestCase):
    def test_closed(self):
        gene = mendel.write()
        self.assertNotIn("ports",gene["reader"])
        gene["reader"]["axis"] = [1,0,0,0,0,0]
        with self.assertRaises(ValueError):
            mendel.grow(gene)

    def test_cuts(self):
        seq = [1,1,-1,1,-1,-1,1]*4
        a = sense(seq,muteTree=True)
        a["state"].pop("trees")
        self.assertEqual(a["state"],sense(seq,parent=True)["state"])
        self.assertTrue(all(r["speed"]==0 for r in sense(seq,motor=True)["rows"]))
        cold = sense(seq,freeze=True)
        self.assertFalse(any(any(h["slow"]) for h in cold["state"]["trees"]))

    def test_geometry(self):
        # Identical input frequencies. Only the local outcome changes.
        script = """
import {train,connections} from './volumes/aster_planes.mjs';
import assert from 'node:assert/strict';
const g=JSON.parse(process.argv[1]),links=connections(g);
for(const label of [0,1,2]){
  const h={fast:[0,0,0,0],slow:[0,0,0,0],children:null,plane:null,
    groups:[0,1].map(()=>({sum:Array(6).fill(0),count:0,mass:0}))};
  for(let i=0;i<8;i++){
    const x=[i%2?1:-1,i%4<2?1:-1,1,0,0,0];
    const event=train(h,x,x[label],g,links,'learn',107);
    if(event){
      assert.deepEqual(h.children[0].slow,h.slow);
      assert.notEqual(h.children[0].slow,h.children[1].slow);
    }
  }
  if(label===2)assert.equal(h.plane,null);
  else assert.ok(h.plane.axis[label]>.9);
}
"""
        subprocess.run(["node","--input-type=module","-e",script,json.dumps(mendel.write()["reader"])],
                       cwd=ROOT,check=True)
