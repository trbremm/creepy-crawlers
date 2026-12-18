"""Live conversation. python -B -m pandora.clarify --help"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np
from .dialogue import equal_schools, cloud, practice, school, sense, reply
from .relay_transfer import sample, examine, develop


def play(folder, mode, slot, views, bundle=None):
    train, _ = sample(80)
    (source, receiver, _), _ = equal_schools(train)
    field, _ = examine(develop(train[source]), views.__getitem__)
    packet = field.emit()[None, :]
    del views, field
    wire = cloud(80)
    path = (folder / "listener.npz").resolve()
    if bundle:
        command = [sys.executable, "-B", "-E", "-P", str(bundle.resolve()), str(path)]
        cwd = folder
        subprocess.run(command+["--practice"], cwd=cwd, check=True)
    else:
        learner = school(develop(train[receiver]), 80, practice(wire, 80, cloud(280)))
        learner.begin(1)
        learner.save(path)
        del learner
        command = [sys.executable, "-B", "-m", "volumes.listen_once", str(path)]
        cwd = Path(__file__).resolve().parents[1]
    del train
    fault = np.zeros((1,12,3), bool)
    count = {"clean":0,"pair":2,"all":3}.get(mode, 1)
    fault[0,slot,:count] = True
    if mode == "column":
        fault[0,slot,:2] = True
        fault[0,(slot-1)%12,2] = True
    inbox = sense(wire, packet, fault, 50)
    reverse = None
    for tick in range(4):
        # A fresh interpreter each turn. No answer key or receipt reaches the receiver.
        data = subprocess.check_output(
            command, cwd=cwd, text=True, input=json.dumps(inbox.tolist()))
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
    p.add_argument("--mode", choices=["clean","single","pair","column","all","cut","persistent"], default="single")
    p.add_argument("--slot", type=int, choices=range(12), default=3)
    p.add_argument("--views", type=int, choices=range(12), nargs=12,
                   default=[2,1,0,11,10,9,8,7,6,5,4,3])
    p.add_argument("--out", type=Path, help="Fresh directory to keep the final local receiver checkpoint")
    p.add_argument("--bundle", type=Path, help="Local receiver .pyz from oppenheimer.pack_listener")
    args = p.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        play(args.out, args.mode, args.slot, args.views, args.bundle)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            play(Path(tmp), args.mode, args.slot, args.views, args.bundle)
