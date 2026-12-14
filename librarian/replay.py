"""Run from a checkout containing the pinned Scavenger Git object."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PIN = "2d5da7dab093dd3eb901e3c7cce830cdeaccff14"
UPSTREAM = "school shelf transfer challenge audit".split()


def replay():
    if not __debug__:
        raise RuntimeError("replay requires assertions")
    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        for pattern in ("basis/language.py","basis/extended.json","volumes/*.py",
                        "cambrian/inquiry.py","agent_shelf/information/report.json"):
            for p in ROOT.glob(pattern):
                dest = tmp/p.relative_to(ROOT)
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(p,dest)
        for file in ("grow.py","v1.json","actions.json","experience.json",
                     *(x+ext for x in UPSTREAM for ext in (".py",".json") if x not in ("school","shelf") or ext==".py")):
            dest = tmp/"scavenger"/file
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(subprocess.check_output(
                ["git","show",f"{PIN}:scavenger/{file}"],cwd=ROOT,timeout=15))
        for folder in ("scavenger","librarian"):
            (tmp/folder).mkdir(exist_ok=True)
            (tmp/folder/"__init__.py").touch()
        tests = ("probe","witness_child","check_inheritance","flag_bound")
        for p in (ROOT/"librarian").glob("*.py"):
            if p.name in ("value_child.py","doubt.py") or p.stem in tests[1:]:
                continue
            shutil.copyfile(p,tmp/"librarian"/p.name)
        modules = ["scavenger."+m for m in UPSTREAM]+[
            "librarian.grow","librarian.test","librarian.addresses","librarian.inherit", "librarian.late", "librarian.value_school", "librarian.value_child", "librarian.doubt",
            "librarian.probe","librarian.witness_school","librarian.witness_child",
            "librarian.check_inheritance","librarian.flag_bound"]
        for mod in modules:
            if mod=="librarian.value_child":
                # Keep the new evaluation code out of school, and the school out of the child.
                for suffix in ("py","json"):
                    f = tmp/"librarian"/("value_school."+suffix)
                    if suffix=="json" and f.read_text()!=(ROOT/"librarian"/f.name).read_text():
                        raise ValueError("development trace changed")
                    f.unlink()
                shutil.copyfile(ROOT/"librarian/value_child.py",tmp/"librarian/value_child.py")
            if mod=="librarian.doubt":
                shutil.copyfile(ROOT/"librarian/doubt.py",tmp/"librarian/doubt.py")
            if mod=="librarian.witness_child":
                folder = tmp/"librarian"
                for name in ("witness_school.py","witness_school.json","probe.json"):
                    if name.endswith(".json") and (folder/name).read_text()!=(ROOT/"librarian"/name).read_text():
                        raise ValueError(f"replay differs at {name}")
                    (folder/name).unlink()
                for test in tests[1:]:
                    shutil.copyfile(ROOT/"librarian"/(test+".py"),folder/(test+".py"))
            print("Replaying",mod,flush=True)
            subprocess.run([sys.executable,"-I","-S","-B","-c",
                            "import sys,runpy;sys.path.insert(0,'.');runpy.run_module(sys.argv[1],run_name='__main__')",
                            mod],cwd=tmp,timeout=90,check=True)
        for src in [*(ROOT/"librarian").glob("*.json"),ROOT/"docs/librarian/genome.js"]:
            if src.name in ("value_school.json","witness_school.json","probe.json"):
                continue  # verified before child deployment
            if (tmp/src.relative_to(ROOT)).read_text()!=src.read_text():
                raise ValueError(f"replay differs at {src}")
        print("Reconstructed every Librarian artifact and verified the upstream replay.")


if __name__=="__main__":
    replay()
