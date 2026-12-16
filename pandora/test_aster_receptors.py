"""Receptor controls, outcome isolation and exact recovery of the parent."""
import json
import subprocess
import unittest
from .aster_receptors import aster, mendel, FILES, ROOT



def sense(directions, parent=False, final=.01, **cut):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    cmd[-1] = cmd[-1].replace("./volumes/aster.mjs","./volumes/aster_survival.mjs" if parent else "./volumes/aster_receptors.mjs")
    samples = [dict(t=i/10,light=35,velocity=[final if i==len(directions)-1 else .01,0],
                    ports=dict(velocity=[final if i==len(directions)-1 else .01,0],applied_roll=[.02*d,0]))
               for i,d in enumerate(directions)]
    writer = mendel
    data = json.dumps(dict(board=writer.grow(writer.write()),samples=samples,cut=cut))
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))
    assert not out["attempts"]
    return out


class Receptors(unittest.TestCase):
    def test_closed(self):
        gene = mendel.write()
        gene["receptors"]["site"] = 12
        with self.assertRaises(ValueError):
            mendel.grow(gene)

    def test_cuts(self):
        seq = [1,1,-1,1,-1,-1,1]*4
        a = sense(seq,muteReceptors=True)
        a["state"].pop("receptors")
        self.assertEqual(a["state"],sense(seq,parent=True)["state"])
        self.assertTrue(all(r["speed"]==0 for r in sense(seq,motor=True)["rows"]))
        cold = sense(seq,freeze=True)
        self.assertTrue(all(h["support"]==0 and h["organ"] is None
                            for pair in cold["state"]["receptors"] for h in pair))

    def test_outcome(self):
        seq = [1,1,-1,1,-1,1]*3
        a,b = [sense(seq,final=x,record=True)["rows"][-1]["growth"] for x in [.01,-.02]]
        self.assertEqual(a["pressure"],b["pressure"])
        self.assertEqual([o["fields"] for o in a["observations"]],
                         [o["fields"] for o in b["observations"]])
        self.assertNotEqual(a["observations"][0]["y"],b["observations"][0]["y"])

    def test_internal(self):
        script = """
import {deform,senseField} from './volumes/aster_receptors.mjs';
import assert from 'node:assert/strict';
const g=JSON.parse(process.argv[1]);
const zero=n=>Array(n).fill(0);
const s={support:0,base:0,organ:null,buds:[4,2,8,12,5].map(n=>({
  fast:zero(n),slow:zero(n),gain:0,variance:0}))};
const fields=x=>[zero(4),zero(2),[x,...zero(7)],zero(12),zero(5)];
for(let i=0;i<60;i++){
  const sign=i%2?1:-1;
  deform(s,fields(sign),sign,g,[0,1,2,3,4]);
}
assert.equal(s.organ.k,2);
assert.ok(senseField(s,fields(1)).response>senseField(s,fields(-1)).response);
"""
        subprocess.run(["node","--input-type=module","-e",script,json.dumps(mendel.write()["receptors"])],
                       cwd=ROOT,check=True)
