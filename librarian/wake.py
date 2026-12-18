"""Entry point for the installed, revision-pinned Windows task and offline lesson."""
import argparse
import json
import os
from pathlib import Path
import site
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    config = json.loads((root/"installation.json").read_bytes())
    # Launch with -I -S. Only the pinned tree and NumPy installation are needed.
    sys.path.insert(0,str(root))
    if sys.argv[1:2] in (["lesson"], ["extract"]):
        sys.path.extend([site.getusersitepackages(),*site.getsitepackages()])
    os.chdir(root)
    for k in tuple(os.environ):
        if k.startswith(("GIT_", "NODE_")):
            del os.environ[k]
    os.environ.update(PATH=os.pathsep.join(config["tools"]+[str(Path(os.environ["SystemRoot"])/"System32")]),
                      GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0",
                      GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="core.fsmonitor", GIT_CONFIG_VALUE_0="false",
                      OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PANDORA_GROWTH="0")
    if sys.argv[1:2]==["lesson"]:
        from pandora import dream_dna
        parser = argparse.ArgumentParser()
        dream_dna.arguments(parser)
        return dream_dna.run(parser.parse_args(["aurora",sys.argv[2],"--seed","7319",*sys.argv[3:]]))
    if sys.argv[1:2]==["extract"]:
        from insight.harvest import extract
        print(json.dumps(extract(json.loads(Path(sys.argv[2]).read_bytes())), allow_nan=False))
        return 0
    from librarian.homeostasis import tick, write, control
    if sys.argv[1:]==["backfill"]:
        from librarian.homeostasis import lock
        from insight.harvest import harvest
        home = root.parent.parent
        with lock(home):
            print(json.dumps(harvest(Path(config["repo"]), home, config["revision"],
                                     config["revision"], backfill=True)))
        return 0
    if sys.argv[1:] and sys.argv[1:]!=["commission"]:
        return control(sys.argv[1:])
    home = root.parent.parent
    try:
        return tick(Path(config["repo"]),home,config,once=sys.argv[1:]==["commission"])
    except Exception as exc:
        import traceback
        write(home/"fault.json",dict(error=type(exc).__name__, detail=traceback.format_exc()[-2000:]))
        raise


if __name__=="__main__":
    raise SystemExit(main())
