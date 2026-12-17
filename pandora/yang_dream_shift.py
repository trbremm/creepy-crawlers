"""Reproduce the immediate benchmark and delay the same contact packets by 600 ms."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
from statistics import mean
import subprocess

from .yang_dream import CORE, FILES, MODES, ROOT, core_command, load, starting


def check(board, state, seed, folder):
    cmd = core_command(CORE)
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep:
        raise ValueError("Unexpected worker")
    cmd[-1] = prefix + """
import {simulate} from './pandora/yang_lamp_worlds.mjs';
import {develop as dreamBrain} from './volumes/yang_dream.mjs';
import assert from 'node:assert/strict';
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line),make=(b,s)=>dreamBrain(grow,b,s);
  const scores=simulate(make,q,({first,run,offset})=>{
    const clear=[],post=[];
    run(first.state,offset,'open',p=>clear.push(p));
    run(first.state,offset,'post',p=>post.push(p));
    const result={};
    for(const mode of q.modes){
      const b=make(q.board,structuredClone(first.state));
      const ids=b.dream(mode);
      function score(delay){
        const c=make(q.board,b.save());
        for(const p of clear.slice(0,delay))c.sense(p,{eye:true});
        const errors=post.map((p,i)=>c.sense({...p,t:(offset+delay+i)/10},{eye:true}).aster.error);
        return errors.reduce((a,x)=>a+x,0)/errors.length;
      }
      result[mode]={ids,now:score(0),later:score(6)};
    }
    return result;
  });
  assert.equal(attempts,0);
  console.log(JSON.stringify(scores));
}
"""
    data = json.dumps(dict(board=board, state=state, seed=seed, modes=MODES)).encode()
    result = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=data))
    for mode, row in result.items():
        path = folder/f"{seed}-{mode}.json"
        if seed < 8:
            earlier = load(path)
            if row["ids"] != earlier["ids"] or row["now"] != earlier["fixed"]:
                raise ValueError(f"Different replay at {seed} {mode}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    board, state = starting()
    with ThreadPoolExecutor(2) as pool:
        runs = list(pool.map(lambda s: check(board, state, s, args.folder), range(12)))
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(runs, f, allow_nan=False)
    for label, group in [("original", runs[:8]), ("fresh", runs[8:])]:
        for kind in ("now", "later"):
            for mode in MODES:
                print(label, kind, mode, mean(r[mode][kind] for r in group),
                      sum(r[mode][kind] < r["none"][kind] for r in group))
