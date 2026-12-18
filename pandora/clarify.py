"""Live conversation. python -B -m pandora.clarify --help"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np
from .dialogue import cloud, practice, school, sense, reply
from .relay_transfer import sample, schools, examine, develop


def play(folder, mode, slot, views):
    train, _ = sample(80)
    source, receiver, _ = schools(train)
    field, _ = examine(develop(train[source]), views.__getitem__)
    packet = field.emit()[None, :]
    del views, field
    wire = cloud(80)
    learner = school(develop(train[receiver]), 80, practice(wire, 80))
    learner.begin(1)
    path = folder / "listener.npz"
    learner.save(path)
    del learner, train
    fault = np.zeros((1,12,3), bool)
    count = {"clean":0,"pair":2,"all":3}.get(mode, 1)
    fault[0,slot,:count] = True
    inbox = sense(wire, packet, fault, 50)
    reverse = None
    for tick in range(4):
        # A fresh interpreter each turn. No answer key or receipt reaches the receiver.
        data = subprocess.check_output(
            [sys.executable, "-B", "-m", "volumes.listen_once", str(path.resolve())],
            cwd=Path(__file__).resolve().parents[1], text=True, input=json.dumps(inbox.tolist()))
        result = json.loads(data)
        print(data.strip(), flush=True)
        if "ask" not in result:
            return result
        if mode == "cut" or tick == 3:
            print("Waiting. No answer transmitted.")
            return result
        if reverse is None:
            reverse = cloud(280)
        request = np.zeros((1,12), bool)
        request[0,result["ask"]] = True
        inbox = reply(wire, reverse, packet, request, 51+tick,
                      fault if mode == "persistent" else None)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=["clean","single","pair","all","cut","persistent"], default="single")
    p.add_argument("--slot", type=int, choices=range(12), default=3)
    p.add_argument("--views", type=int, choices=range(12), nargs=12,
                   default=[2,1,0,11,10,9,8,7,6,5,4,3])
    p.add_argument("--out", type=Path, help="Fresh directory to keep the final local receiver checkpoint")
    args = p.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        play(args.out, args.mode, args.slot, args.views)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            play(Path(tmp), args.mode, args.slot, args.views)

