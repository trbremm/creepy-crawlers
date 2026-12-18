"""Send a drawing through two fresh receiver processes. Use --help for interventions."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from .relay_transfer import schools
from .relation_relay import sample, examine, develop

# The child sees only frozen tissue, its own wire seed and twelve binary digits.
CHILD = """
import sys, json
import numpy as np
from mendel import chorus
from volumes.relation_relay import Field, Wire
links = np.load(sys.argv[1], allow_pickle=False)
digits = sys.stdin.read()
assert len(digits)==12 and set(digits)<=set('01')
wire = Wire(chorus.grow(chorus.write(points=600,seed=int(sys.argv[2]),arms=['fixed'])))
bits = wire.send(np.array([[c=='1' for c in digits]]), 3, cut=sys.argv[3]=='cut')[0]
field = Field(links).receive(bits)
print(json.dumps([field.read().tolist(), ''.join(map(str,field.emit().astype(int)))]))
"""
ROOT = Path(__file__).resolve().parents[1]


def tool(key, values):
    js = """
    const a=require('./docs/recursive-hive/tools.js').adapters[Number(process.argv[1])];
    console.log(JSON.stringify(JSON.parse(process.argv[2]).map(x=>a.read(a.emit(x)))));
    """
    return json.loads(subprocess.check_output(
        ["node", "-e", js, str(key), json.dumps(values)], cwd=ROOT))


def play(values, cut, flip):
    train, _ = sample(74)
    a, b, c = schools(train)
    field, probes = examine(develop(train[a]), lambda x: tool(0, [values[x]])[0])
    digits = "".join(map(str, field.emit().astype(int)))
    print("Observed", [(x, values[x]) for x in probes], "transmitted", digits)
    if flip is not None:
        digits = digits[:flip]+str(1-int(digits[flip]))+digits[flip+1:]
    del field
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"contacts.npy"
        for hop, group in enumerate((b, c), 1):
            np.save(path, develop(train[group]), allow_pickle=False)
            raw = subprocess.check_output([sys.executable, "-B", "-c", CHILD, str(path),
                                           str(74+100*(hop-1)), "cut" if hop == cut else "live"],
                                          input=digits, text=True, cwd=ROOT)
            response, digits = json.loads(raw)
            print("Receiver", hop, response, "regenerated", digits)
    for k, name in enumerate(("Drawing", "HighLife", "Silent interval")):
        readings = tool(k, response)
        print(name, sum(v == y for v,y in zip(values, readings)), "of 12 match")
    print("Feedback from 5", [5, response[5], response[response[5]]])
    return response


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cut", type=int, choices=[1,2])
    p.add_argument("--flip", type=int, choices=range(12))
    p.add_argument("--views", type=int, nargs=12, choices=range(12),
                   default=[2,1,0,11,10,9,8,7,6,5,4,3])
    args = p.parse_args()
    play(args.views, args.cut, args.flip)
