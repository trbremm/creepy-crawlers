"""Follow-up on the 37 changed commands. No world or genome edits."""
import json
import subprocess
from pathlib import Path
from pandora.prism_arena import aster, mendel, FILES, ROOT, load

folder=Path(__file__).parent
board=mendel.grow(load(folder/"genome.json"))
cmd=aster.core_command("aster")
cmd[2:2]=["--allow-fs-read="+f for f in FILES]
prefix=cmd[-1].partition("for await(const line")[0]
cmd[-1]=prefix.replace("./volumes/aster.mjs","./volumes/prism.mjs")+"""
import {run} from './pandora/prism_arena.mjs';
const command=o=>[Math.min(20,Math.round(o.speed*936)),Math.round(o.heading*180/Math.PI)];
const same=(a,b)=>a.every((x,i)=>x===b[i]);
for await(const line of createInterface({input:process.stdin})){
  const {board,seed}=JSON.parse(line);
  const changes=[];
  let side=0;
  function fork(board){
    const i=side++,real=grow(board),fixed=grow(board);
    return {save:real.save,sense(p){
      const other=structuredClone(p);
      if(other.ports.message)other.ports.message=[3];
      const a=real.save(),b=fixed.save();
      const result=real.sense(p),live=command(result),constant=command(fixed.sense(other));
      if(!same(live,constant)){
        const currentOnly=command(grow(board,a).sense(other));
        const historyOnly=command(grow(board,b).sense(p));
        changes.push({seed,i,t:p.t,rx:p.ports.message?.[0]??null,live,constant,currentOnly,historyOnly});
      }
      return result;
    }};
  }
  const {stats}=run(fork,board,{seed,mode:'live'});
  if(attempts)throw Error('network');
  console.log(JSON.stringify({changes,trace:stats.trace}));
}"""
trials=load(folder/"trials.json")["live"]
queries="".join(json.dumps(dict(seed=t["seed"],board=board))+"\n" for t in trials)
lines=subprocess.check_output(cmd,cwd=ROOT,input=queries.encode()).splitlines()
changes=[]
for t,line in zip(trials,lines,strict=True):
    result=json.loads(line)
    assert result["trace"]==t["trace"] and len(result["changes"])==t["constant"]["changed"]
    changes.extend(result["changes"])
print(json.dumps(changes,indent=2))
