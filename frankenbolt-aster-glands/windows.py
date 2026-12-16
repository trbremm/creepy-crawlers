"""One write intervention at every eligible instant, identical incoming packets."""
import json
from pathlib import Path
import subprocess
from pandora.aster_glands import aster, mendel, ROOT, save

cmd = aster.core_command("aster")
cmd[2:2] = ["--allow-fs-read="+p for p in
            ("volumes/aster_glands.mjs","pandora/aster_twin.mjs","docs/sphero/twin.mjs")]
prefix = cmd[-1].partition("for await(const line")[0]
cmd[-1] = prefix.replace("./volumes/aster.mjs","./volumes/aster_glands.mjs")+"""
import {trial} from './pandora/aster_twin.mjs';
for await(const line of createInterface({input:process.stdin})){
  const board=JSON.parse(line), packets=[],rows=[],states=[],out=[];
  const encode=r=>[Math.min(20,Math.round(r.speed*936)),(360+Math.round(r.heading*180/Math.PI))%360];
  trial(b=>{
    const brain=grow(b);
    return {sense(p){
      states.push(brain.save());
      packets.push(structuredClone(p));
      const r=brain.sense(p);
      rows.push(r);
      return r;
    }};
  },board,301,{},180);
  for(let i=1;i<170;i++){
    const copy=grow(board,states[i]);
    let first=null;
    for(let j=i;j<=i+10;j++){
      const branch=copy.sense(packets[j],{noWriteGain:j===i});
      if(j===i&&branch.heading!==rows[j].heading)throw Error('same step');
      const a=encode(rows[j]),b=encode(branch);
      if(a[0]!==b[0]||a[1]!==b[1]){
        first={tick:j,original:a,cut:b};
        break;
      }
    }
    out.push({i,gate:rows[i].aster.gate,first});
  }
  if(attempts)throw Error('network');
  console.log(JSON.stringify(out));
}"""
board = mendel.grow(mendel.write())
rows = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=json.dumps(board).encode()))
save(Path(__file__).with_name("windows.json"),rows)
for lo,hi in ((0,.25),(.25,.75),(.75,1.01)):
    group = [r for r in rows if lo<=r["gate"]<hi]
    changed = [r for r in group if r["first"]]
    print(lo,len(changed),len(group),changed[:2])
