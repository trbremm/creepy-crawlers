"""Independent checks for Prism regulation, recall and interventions."""
import json
import subprocess
import unittest
from .prism import aster, mendel, FILES, ROOT


def sense(directions, **cut):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    cmd[-1] = cmd[-1].replace("./volumes/aster.mjs","./volumes/prism.mjs")
    samples = [dict(t=i/10,light=35,velocity=[.01,0],
                    ports=dict(velocity=[.01,0],applied_roll=[.02*d,0]))
               for i,d in enumerate(directions)]
    data = json.dumps(dict(board=mendel.grow(mendel.write()),samples=samples,cut=cut))
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))
    assert not out["attempts"]
    return out


class Prism(unittest.TestCase):
    def test_closed(self):
        gene = mendel.write()
        gene["flow"]["wake_schedule"] = [5]
        with self.assertRaises(ValueError):
            mendel.grow(gene)

    def test_return(self):
        for gap in (1,9,47):
            rows = sense([1,1]+[-1]*gap+[1])["rows"]
            self.assertFalse(any(r["wakes"] for r in rows[:-1]))
            wake, = rows[-1]["wakes"]
            self.assertAlmostEqual(wake["t"]-wake["born"],(gap+1)/10)
            self.assertGreater(wake["strength"],0)
        self.assertFalse(any(r["wakes"] for r in sense([1]*40)["rows"]))

    def test_cuts(self):
        events = [1,1,1,-1,1,-1,1,-1]
        run = sense(events)
        self.assertTrue(run["state"]["prism"]["history"])
        self.assertTrue(any(run["state"]["timing"]["weights"]))
        cold = sense(events,freeze=True)
        self.assertEqual(cold["state"]["prism"]["sleep"],[])
        self.assertTrue(all(r["speed"]==0 for r in sense(events,motor=True)["rows"]))

    def test_unit(self):
        events = [1,1,-1,1,-1,1]
        run = sense(events)
        self.assertNotEqual(run["state"]["prism"]["gain"],[1]*107)
        self.assertEqual(sense(events,unit=True)["state"]["prism"]["gain"],[1]*107)
        for row in sense(events,noFlowCredit=True)["rows"]:
            for wake in row["wakes"]:
                self.assertEqual(wake["credit"],wake["regulated"])

    def test_flow_cut_preserves_body_before_first_return(self):
        events = [1]*10
        live = sense(events)
        self.assertFalse(any(row["wakes"] for row in live["rows"]))
        self.assertEqual(live, sense(events,noFlowCredit=True))

    def test_derivative(self):
        script = """
import {transmit} from './volumes/prism.mjs';
const run=d=>transmit([[0,1],[0,1,2],[1,2]],[.8,1,1.2],[.1+d,-.3+d,.6+d],6);
const h=1e-6;
console.log(JSON.stringify(run(0).response.map((v,i)=>
  v-(run(h).pulse[i]-run(-h).pulse[i])/(2*h))));
"""
        errors = json.loads(subprocess.check_output(
            ["node","--input-type=module","-e",script],cwd=ROOT))
        self.assertLess(max(map(abs,errors)),1e-8)
