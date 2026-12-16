"""Counterfactual replays of the saved simulations. Keep all addresses fixed."""
from pathlib import Path
import gzip
import json
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from volumes.oriented import Tissue, episode


def audit(folder, seed, board):
    with gzip.open(folder/f"{seed}.json.gz") as f:
        record = json.load(f)
    frames = record["events"]
    events = [episode(board,y,x["roots"][1]) for x,y in zip(frames,frames[1:])]
    # Exchange only predictions across episodes. No change in total energy,
    # movement, history or experience. Present the exact same query to both.
    def train(shift, repeats=1, face=None):
        net = Tissue(board)
        for i,(h,m,p) in enumerate(events):
            q = events[(i+shift)%len(events)][2]
            fields = [[a[0],b[1]] for a,b in zip(q,p)]
            if face is not None:
                fields = [[v if j==face else [0.,0.] for j in range(2)] for v,_ in fields]
            for _ in range(repeats):
                net.write(h,m,fields)
        copy = Tissue(board)
        copy.rest[:] = net.rest
        return copy

    original = train(0)
    np.testing.assert_array_equal(original.rest,record["present"]["tissue"]["rest"])
    swapped = train(len(events)//2)
    single = [train(0,face=j) for j in range(2)]
    repeated = train(0,3)
    output = []
    for i,(h,m,p) in enumerate(events[:-3]):
        q = events[(i+len(events)//2)%len(events)][2]
        for j,u in enumerate(m):
            a,b = original.recall(h,u),swapped.recall(h,u)
            x,y = np.array(p[j][0]),np.array(q[j][0])
            # Compare two possible assignments without fitting a reader.
            def margin(c,d):
                return float((c-d)@(x-y))
            def wins(net, cue):
                v = net.recall(cue,u)
                return float((v[0]-v[1])@(x-p[j][1]))
            scores = [np.linalg.norm(t.recall(h,u),axis=1) for t in single]
            output.append(dict(start=frames[i]["t"], branch=j, forecast=x.tolist(),
                felt=p[j][1], recalled=a.tolist(), replacement=y.tolist(), changed=b.tolist(),
                assignment=margin(a[0],b[0]), leak=float(np.linalg.norm(a[1]-b[1])),
                first=float((a[0]-(x+y)/2)@(x-y)), second=float((b[0]-(x+y)/2)@(y-x)),
                single=[float(v[k]-v[1-k]) for k,v in enumerate(scores)],
                incomplete=wins(original,h[:-1]+[[0.,0.]]), repeated=wins(repeated,h)))
    return output


if __name__ == "__main__":
    fine = "--fine" in sys.argv
    folder = HERE/("fine" if fine else "oriented")
    report = HERE/("fine-exchange.json" if fine else "exchange.json")
    board = json.loads((folder/"board.json").read_bytes())
    rows = {k:audit(folder,k,board) for k in json.loads((folder/"results.json").read_bytes())}
    total = sum(rows.values(),[])
    for key in ("assignment","first","second","incomplete","repeated","single"):
        x = np.array([r[key] for r in total])
        print(key, (x>1e-12).sum(axis=0), "ties", (abs(x)<=1e-12).sum(axis=0))
    print("peak change in experienced recall",max(r["leak"] for r in total))
    print("both individually closer", sum(min(r["first"],r["second"])>1e-12 for r in total))
    print("example",rows["11"][4])
    if "--save" in sys.argv:
        report.write_text(json.dumps(rows,allow_nan=False,indent=2))
    else:
        assert rows == json.loads(report.read_bytes())
