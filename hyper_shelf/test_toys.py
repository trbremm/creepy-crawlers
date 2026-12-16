"""Check the material port and the two live toy engines. Run from the repo root."""
import json
import subprocess
import unittest

import numpy as np
from .material import Material


def node(source, payload=None):
    return json.loads(subprocess.check_output(
        ["node", "-e", "const Slice=require('./docs/style/hyper-slice');\n"+source],
        input=json.dumps(payload), text=True))


class ToyTests(unittest.TestCase):
    def test_packets(self):
        rng = np.random.default_rng(42)
        for n in (4,16,48):
            xyz = rng.random((n,3))
            loads = np.repeat(rng.uniform(-1,1,(4,n)),20,axis=0)
            m = Material(xyz)
            expected = []
            for x in loads:
                m.advance(x,.02)
                expected.append([m.bend.copy(),m.rest.copy()])
            trace = node("""
                const [xyz,loads] = JSON.parse(require('fs').readFileSync(0,'utf8'));
                const m = new Slice(xyz.map(([x,y,z])=>({x,y,z})));
                console.log(JSON.stringify(loads.map(x=>{
                  m.advance(x,[]);
                  return [[...m.bend],[...m.rest]];
                })));
            """, [xyz.tolist(),loads.tolist()])
            np.testing.assert_allclose(trace,expected,rtol=0,atol=1e-12)

    def test_nap(self):
        rows = node("""
            const M=require('./docs/memory/engine'), p=require('./docs/memory/parts.json');
            M.load(p.consts);
            function run(sign,erase) {
              const b=new M.BitRing(p.parts[p.bits[0]],6);
              for(const h of [b.ha,b.hb]) b.st.attach(h,Slice);
              for(let i=0;i<100;i++) b.step(i<8 ? sign*.9 : 0);
              for(const h of [b.ha,b.hb]) {
                h.fill(0);
                for(let i=0;i<50;i++) b.st.advance(h);
                if(erase) b.st.attach(h,Slice);
              }
              return Array.from({length:100},()=>b.step(0)[3]);
            }
            console.log(JSON.stringify([run(1,false),run(-1,false),run(1,true)]));
        """)
        a,b,clear = np.asarray(rows)
        np.testing.assert_allclose(a,-b)
        self.assertGreater(a[2],.1)
        self.assertLess(abs(a[-1]),.01)
        self.assertFalse(clear.any())

    def test_density(self):
        deltas = node("""
            global.window = global;
            require('./docs/density/density_parts');
            const E=require('./docs/density/engine'), D=DENSITY_PARTS, deltas=[];
            for(const type of ['shelf','field']) for(const m of [.25,.5,.75,1,1.5,2,3]) {
              const p=D[type][1], pts=E.cloud(type,p,m,1001,D.consts.K);
              const a=new E.Strip(pts,p,D.consts), b=new E.Strip(pts,p,D.consts);
              a.attach(Slice);
              let delta=0;
              for(let i=0;i<70;i++){
                const v=[0,i<40 ? .5 : -.5];
                const x=a.step(v,v), y=b.step(v,v);
                delta=Math.max(delta,Math.hypot(x[0]-y[0],x[1]-y[1]));
              }
              deltas.push(delta);
            }
            console.log(JSON.stringify(deltas));
        """)
        self.assertTrue(all(x > 0 for x in deltas))
