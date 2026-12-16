"""Run one Prism in the shoebox twin and inspect each returned memory."""
import argparse
import json
import subprocess
from .prism import FILES, ROOT, aster, load, mendel


def play(seed, mode, steps):
    board = mendel.grow(load(ROOT/"frankenbolt-prism/genome.json"))
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or "./volumes/aster.mjs" not in prefix:
        raise RuntimeError("Unexpected ring worker")
    cmd[-1] = prefix.replace("./volumes/aster.mjs", "./volumes/prism.mjs") + """
import {trial} from './pandora/aster_twin.mjs';
for await(const line of createInterface({input:process.stdin})){
  const {board,seed,mode,steps}=JSON.parse(line);
  const brain=grow(board), rows=[];
  const result=trial(()=>({sense(packet){
    const before=brain.save();
    const r=brain.sense(packet,{[mode]:true,record:true});
    const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
    // Read-only instrument. Count opposite local answers before pooling.
    const questions=r.wakes.map(w=>{
      const h=before.prism.sleep.find(item=>item.t===w.born);
      const {face,key,target,read}=r.replay;
      const projection=dot(h.direction,key);
      const change=target.map((y,i)=>{
        const error=y-read[i]*dot(face[i],key);
        return (error+read[i]*projection*h.amplitude[i])**2-error**2;
      });
      if(Math.abs(w.omitted-w.actual-change.reduce((a,b)=>a+b,0)/change.length)>1e-10)
        throw Error('local omission mismatch');
      return {born:w.born,help:change.filter(v=>v>1e-12).length,
              hurt:change.filter(v=>v< -1e-12).length};
    });
    rows.push({questions,gain:r.flow?.gain,returns:r.wakes.length,write:r.timing?.gain,
      speed:Math.min(20,Math.round(r.speed*936)),heading:Math.round(r.heading*180/Math.PI)});
    return r;
  }}),board,seed,{},steps);
  if(attempts)throw Error('network');
  console.log(JSON.stringify({result,rows}));
}"""
    msg = json.dumps(dict(board=board, seed=seed, mode=mode, steps=steps))
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=msg.encode()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed",type=int,default=1201)
    parser.add_argument("--mode",choices=["prism","unit","equal","noFlowCredit"],default="prism")
    parser.add_argument("--steps",type=int,default=240)
    args = parser.parse_args()
    if not 2 <= args.steps <= 512:
        parser.error("Choose 2 to 512 ticks")
    data = play(args.seed,args.mode,args.steps)
    print("tick    gain   wakes   write  speed  heading")
    for tick,row in enumerate(data["rows"]):
        print(f'{tick:4} {row.get("gain",1):7.4f} {row["returns"]:7} '
              f'{row.get("write",0):7.4f} {row["speed"]:6} {row["heading"]:8}')
        for event in row["questions"]:
            print(f'     memory from {event["born"]:.1f}s helped {event["help"]} bonds'
                  f' and hurt {event["hurt"]}')
    print(json.dumps(data["result"]))
