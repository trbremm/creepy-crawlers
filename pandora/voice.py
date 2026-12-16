"""Matched inputs for two Mendel descendants in the moving arena."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
from mendel.voice import write,grow as develop
from .seam_births import core_command
from .roam import ROOT,load,save,digest

GOAL='Use all of our methods to design a volumetric connection between the ears and the "voice"'
FILES=["volumes/voice.mjs","pandora/voice.mjs","pandora/partner_link.mjs","pandora/prism_arena.mjs","docs/sphero/twin.mjs"]


def run(seed):
    boards=[develop(write(k)) for k in ("spark","yang")]
    if boards[0]["memory"]["consts"]!=boards[1]["memory"]["consts"]:
        raise ValueError("Shared ring engine requires matching constants")
    cmd=core_command("yang")
    cmd[2:2]=["--allow-fs-read="+f for f in FILES]
    prefix,sep,_=cmd[-1].partition("for await(const line")
    if not sep or prefix.count("function grow(board,saved){")!=1:
        raise ValueError("Unexpected worker")
    prefix=prefix.replace("function grow(board,saved){",
        "function grow(board,saved,build){")
    cmd[-1]=prefix.replace("develop(board,", "build(board,")+"""
import {study} from './pandora/voice.mjs';
for await(const line of createInterface({input:process.stdin})){
  const {boards,seed}=JSON.parse(line);
  const live=study(grow,boards,seed);
  if(attempts)throw Error('network');
  console.log(JSON.stringify(live,(_,v)=>{
    if(typeof v==='number'&&!Number.isFinite(v))throw Error('nonfinite');
    return v;
  }));
}"""
    msg=json.dumps(dict(seed=seed,boards=boards),allow_nan=False)
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=msg.encode()))


def study(request,folder,verify=False):
    if request!=GOAL:
        raise ValueError("Different partner request")
    folder=Path(folder)
    if not verify:
        folder.mkdir(parents=True,exist_ok=False)
    def record(name,value):
        path=folder/(name+".json")
        if verify:
            if load(path)!=value:
                raise ValueError("Replay mismatch "+name)
        else:
            save(path,value)
    seeds=list(range(1701,1707))
    files=FILES+["pandora/voice.py","pandora/rings.mjs","mendel/partners.py","mendel/voice.py",
                 "docs/memory/engine.js","docs/frankenbolt/tissue.mjs"]+[
                 "volumes/"+n+".mjs" for n in ("curious","seams","resistance","critical_stream",
                                                "effort","hypercloud","yang")]
    record("request",dict(request=request,operation="pandora/voice.py",body="Frankenbolt",
           hardware=False,seeds=seeds,steps=180,brains=["spark","yang"],boards=[digest(develop(write(k))) for k in ("spark","yang")],
           source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in files])))
    record("genomes",[write(k) for k in ("spark","yang")])
    with ThreadPoolExecutor(max_workers=3) as pool:
        trials=list(pool.map(run,seeds))
    for trial in trials:
        record(str(trial["seed"]),trial.pop("rows"))
        trace=trial.pop("trace")
        if trace:
            record("tissue",trace)
    record("trials",trials)
    result={name:{metric:[sum(t["reports"][i][name][metric] for t in trials)
                         for i in range(2)] for metric in ("symbol","drive","led")}
            for name in trials[0]["reports"][0] if name!="alphabet"}
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)
