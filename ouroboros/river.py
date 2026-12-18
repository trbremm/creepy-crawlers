"""Run python -B -m ouroboros.river with Turing's public experiment commit in Git."""
import importlib
import json
from pathlib import Path
import subprocess
import tempfile
import mendel
from .english import birth, ROOT

SOURCE = "7a18d9cd665cf6ba1e3a47a8dc24dba4576a2108"


def run(path, payload, *args):
    return json.loads(subprocess.check_output(
        ["node", str(path), *args], input=json.dumps(payload).encode(), cwd=ROOT))


def study(tmp, worker_name="river.mjs", *, sheet=None):
    # Isolate the exact companion implementation without changing either checkout.
    for file in ("mendel/return_seams.py", "mendel/turing_gate.py",
                 "volumes/return_seams.mjs", "volumes/voice.mjs"):
        (tmp / Path(file).name).write_bytes(subprocess.check_output(
            ["git", "show", SOURCE + ":" + file], cwd=ROOT))
    if worker_name in ("sync.mjs", "adaptive.mjs", "order.mjs"):
        (tmp / "sync.mjs").write_bytes((ROOT / "ouroboros/sync.mjs").read_bytes())
        # Instrument the pinned Voice copy. Only source gain varies in weak-pulse
        # tests. A narrow read port avoids cloning the entire mesh on every tick.
        path = tmp / "voice.mjs"
        text = path.read_text(encoding="utf-8")
        assert text.count("s.v[g.inputs[heard]]+=1;") == 1
        text = text.replace("s.v[g.inputs[heard]]+=1;", "s.v[g.inputs[heard]]+=(ports.gain??1);")
        text = text.replace("return {step,pulse,save:", "return {step,pulse,face:()=>s.x.slice(0,27).concat(s.v.slice(0,27)),save:")
        path.write_text(text, encoding="utf-8")
    # Constrain the measured face before fitting and during recall.
    source = (tmp / "return_seams.mjs").read_text(encoding="utf-8")
    line = "pending=x.concat(v)"
    assert source.count(line) == 1
    mask = """pending=x.concat(v).map((value,i)=>{
      if(!board.distal)return value
      if(i%81>=27)return 0
      if(board.distal==='x' && i>=81)return 0
      if(board.distal==='v' && i<81)return 0
      return value
    })"""
    (tmp / "return_seams.mjs").write_text(source.replace(line, mask), encoding="utf-8")
    mendel.__path__ = [str(tmp), *mendel.__path__]
    gate = importlib.import_module("mendel.turing_gate")
    worker = tmp / worker_name
    worker.write_bytes((ROOT / "ouroboros" / worker_name).read_bytes())
    extra = {}
    if worker_name == "order.mjs":
        from mendel.ouro_temporal import grow, write
        extra["sheet"] = grow(write()) if sheet is None else sheet
        # Keep the sheet and the Turing river on their respective Voice revisions.
        for name in ("voice.mjs", "ouro_temporal.mjs", "event_sheet.mjs"):
            (tmp / "local").mkdir(exist_ok=True)
            (tmp / "local" / name).write_bytes((ROOT / "volumes" / name).read_bytes())
    for seed in (11, 29, 47):
        packet = dict(**birth(seed), planes=4, indexed=True)
        path = ROOT / "ouroboros/english.mjs"
        packet.update(run(path, packet, "train"))
        examples = run(path, packet, "stream")
        board = gate.grow(gate.interrupted(seed))
        print(json.dumps(dict(seed=seed, results=run(worker, dict(board=board, examples=examples, **extra)))))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        study(Path(folder))
