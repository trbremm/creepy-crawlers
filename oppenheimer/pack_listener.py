"""Build the stand-alone learner. python -B -m oppenheimer.pack_listener FILE.pyz"""
from pathlib import Path
import sys
import zipfile
import numpy as np
from pandora.dialogue import equal_schools
from pandora.relay_transfer import sample, develop

MAIN = '''"""Restartable local receiver, Python and NumPy only."""
import argparse
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
from volumes.listen_once import step
from volumes.dialogue import Listener

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("state", type=Path, nargs="?")
parser.add_argument("--demo", action="store_true", help="Practice locally and try three signal conditions.")
parser.add_argument("--slot", type=int, choices=range(12), default=3)
parser.add_argument("--practice", action="store_true", help="School a fresh local receiver.")
parser.add_argument("--reset", action="store_true", help="Forget the last packet, keep learning.")
args = parser.parse_args()
if args.demo or args.state is None:
    import subprocess
    import tempfile
    from pandora.dialogue import cloud, sense, reply
    with tempfile.TemporaryDirectory() as tmp:
        checkpoint = Path(tmp)/"ear.npz"
        cmd = [sys.executable, "-B", str(Path(sys.argv[0]).resolve()), str(checkpoint)]
        print("Practising with random pulses...", flush=True)
        subprocess.run(cmd+["--practice"], cwd=tmp, check=True)
        forward, back = cloud(80), cloud(280)
        packet = np.random.default_rng(279).integers(2, size=(1,12)).astype(bool)
        for label, amount in [("Clean",0),("One changed sign",1),("Three matching changes",3)]:
            subprocess.run(cmd+["--reset"], cwd=tmp, check=True)
            fault = np.zeros((1,12,3), bool)
            fault[0,args.slot,:amount] = True
            inbox = sense(forward, packet, fault, 50)
            print(label, flush=True)
            for i in range(3):
                result = json.loads(subprocess.check_output(cmd,cwd=tmp,text=True,
                    input=json.dumps(inbox.tolist())))
                if "ask" not in result:
                    print("  Reconstructed positions",result["answer"])
                    break
                print("  Asked again at",result["ask"])
                mask = np.zeros_like(packet)
                mask[0,result["ask"]] = True
                inbox = reply(forward,back,packet,mask,51+i)
            else:
                print("  Still waiting")
        print("Compare the last row with the clean one. Agreement can hide a substitution.")
elif args.practice:
    from pandora.dialogue import cloud, practice, school
    with zipfile.ZipFile(sys.argv[0]) as z:
        tissue = np.unpackbits(np.frombuffer(z.read("contacts.bin"),dtype=np.uint8))
    obj = school(tissue.reshape((12,)*4).astype(bool),80,practice(cloud(80),80,cloud(280)))
    obj.begin(1)
    with args.state.open("xb") as f:
        obj.save(f)
elif args.reset:
    obj = Listener.load(args.state)
    obj.begin(1)
    with args.state.open("wb") as f:
        obj.save(f)
else:
    print(json.dumps(step(args.state, np.asarray(json.load(sys.stdin)))))
'''


def build(path):
    root = Path(__file__).resolve().parents[1]
    pool, _ = sample(80)
    groups, _ = equal_schools(pool)
    tissue = develop(pool[groups[1]])
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED) as z:
        def add(name, data):
            z.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)
        for folder in ("volumes", "mendel", "pandora"):
            add(folder+"/__init__.py", "")
        for name in ("volumes/dialogue.py", "volumes/relation_relay.py",
                     "volumes/chorus_arrow.py", "volumes/listen_once.py",
                     "mendel/chorus.py", "pandora/dialogue.py"):
            code = (root/name).read_text(encoding="utf-8-sig").rstrip()+"\n"
            if name == "pandora/dialogue.py":
                # Leave the curriculum builder, generator and evaluation outside.
                code = code[:code.index("def equal_schools")] + code[code.index("def cloud"):]
            add(name, code)
        add("contacts.bin", np.packbits(tissue).tobytes())
        add("__main__.py", MAIN)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
