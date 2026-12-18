"""Run with python -B -m pandora.genesis_sleep --out NEW_DIRECTORY."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
from mendel import genesis_sleep as dna
from .genesis import ROOT, Live, dump, sha, teach

ARMS=("dream","quiet","frozen","open","cut")


def night(jobs, length):
    allowed=["pandora/genesis_sleep.mjs","volumes/genesis.mjs","volumes/voice.mjs"]
    cmd=["node","--permission",*["--allow-fs-read="+f for f in allowed],allowed[0]]
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,
        input=dump([dict(job,length=length) for job in jobs]).encode()))


def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    base=ROOT/"genesis/results"
    summary=[]
    for seed in [11,29,47]:
        birth=json.loads(gzip.decompress((base/f"{seed}.json.gz").read_bytes()))
        card=dna.write(birth["card"])
        board=dna.grow(card)
        assert sha(board["mesh"])==birth["mesh"]
        jobs=[]
        for w in birth["worlds"].values():
            assert sha(w["learned"])==w["learned_hash"]
            saved=dict(contacts=w["learned"],rng=seed,last=[0,0])
            jobs.extend(dict(board=board,saved=saved,arm=a) for a in ARMS)
        jobs.append(dict(board=board,saved=dict(contacts=birth["birth"],rng=seed,last=[0,0]),arm="dream"))
        whole=night(jobs,128)
        first=night(jobs,64)
        last=night([dict(j,saved=f["saved"]) for j,f in zip(jobs,first)],64)
        for x,y,z in zip(whole,first,last):
            assert x["trace"]==y["trace"]+z["trace"] and x["saved"]==z["saved"]
        assert whole[-1]["trace"]==[None]*128
        # The scorer first sees the night after all sleepers have stopped.
        result=dict(card=card,seed=seed,worlds={})
        test=birth["exam"]
        long=[dict(e,direction=-e["direction"]) for e in test]
        with Live() as live:
            live("grow",board["mesh"])
            for index,(twin,w) in enumerate(birth["worlds"].items()):
                live("restore",w["learned"])
                assert live("exam",test)==w["arms"]["intact"]["exam"]
                teach(live,[(test[i],w["truth"][i]) for i in birth["schedule"]]*4)
                awake=dict(saved=dict(contacts=live("state")),trace=[])
                result["worlds"][twin]={}
                for j,arm in enumerate((*ARMS,"awake")):
                    n=index*len(ARMS)+j
                    record=whole[n] if arm!="awake" else awake
                    if arm!="awake":
                        record["mid"]=first[n]["saved"]
                    final=record["saved"]["contacts"]
                    live("restore",final)
                    def exam(events):
                        rows=live("exam",events)
                        return dict(rows=rows,correct=sum(r["pick"]==y for r,y in zip(rows,w["truth"])),
                                    tied=sum(r["pick"] is None for r in rows))
                    normal,reverse=exam(test),exam(long)
                    trace=[e for e in record["trace"] if e]
                    novel=[e for e in trace if (e["start"]==0)!=(e["direction"]==1)]
                    if arm in ("quiet","frozen","cut"):
                        assert final==w["learned"]
                    if arm in ("dream","frozen","open"):
                        for e in trace:
                            assert e["echo"]==sorted(m["cue"] for m in birth["manifest"]
                                                     if m["site"]+50==e["site"])
                    row=dict(seed=seed,twin=twin,arm=arm,events=len(trace),novel=len(novel),
                             tied=sum(e["pick"] is None for e in trace),
                             sites=len(set(e["site"] for e in trace)),
                             changed=sum(v!=z for r,s in zip(final,w["learned"]) for v,z in zip(r,s)),
                             familiar=normal["correct"],reverse=reverse["correct"],wake_ties=reverse["tied"])
                    summary.append(row)
                    record.update(normal=normal,reverse=reverse)
                    result["worlds"][twin][arm]=record
        (folder/f"{seed}.json.gz").write_bytes(gzip.compress(dump(result).encode(),mtime=0))
    (folder/"summary.json").write_bytes((json.dumps(summary,indent=2)+"\n").encode())
    for arm in (*ARMS,"awake"):
        print(arm,{k:sum(r[k] for r in summary if r["arm"]==arm) for k in summary[0] if k not in ("seed","twin","arm")})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",required=True,type=Path)
    run(p.parse_args().out)
