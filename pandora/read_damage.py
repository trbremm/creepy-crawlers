"""What distinct remaining answers does the original interrupted reader merge?"""
from collections import defaultdict
import json
import subprocess
from .contact_lab import LAB, SEEDS, ROOT, cases, dna


def collisions(seed):
    pupil = json.loads((LAB/f"{seed}-grid-pupil.json").read_bytes())
    rows = cases(3)
    streams = [[2*r["start"], *r["observations"][1:]] for r in rows]
    js = "pandora/read_damage.mjs"
    packet = dict(board=dna.grow(pupil["gene"]), links=pupil["links"], streams=streams)
    cmd = ["node", "--permission", *["--allow-fs-read="+m for m in
           (js,"volumes/return_seams.mjs","volumes/voice.mjs")],js]
    indices = json.loads(subprocess.check_output(cmd,cwd=ROOT,
                         input=json.dumps(packet).encode(),timeout=180))
    report = []
    for i, ids in enumerate(zip(*indices, strict=True)):
        buckets = defaultdict(set)
        for key,row in zip(ids,rows,strict=True):
            buckets[key].add(json.dumps(row["answers"][i:]))
        report.append(dict(probes=i,distinct=len(buckets),
                           ambiguous=sum(len(v)>1 for v in buckets.values())))
    return report


if __name__=="__main__":
    print(json.dumps({s:collisions(s) for s in SEEDS},indent=2))
