"""Run python -B -m erasure.events.audit819. Instrument the pinned isolated exam."""
import json
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from mendel.event_contact import grow
from .school import HERE


def change(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def audit():
    schools = json.loads((HERE / "results.json").read_bytes())
    models = [dict(copy=s["copy"], board=grow(s["genome"])) for s in schools]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ("event_sheet.mjs", "ouro_temporal.mjs", "voice.mjs"):
            source = (HERE.parents[1] / "volumes" / name).read_text(encoding="utf8")
            if name == "event_sheet.mjs":
                source = change(source, "    if(mode==='change'&&symbol===previous)return\n", "")
            (folder / name).write_text(source, encoding="utf8")
        exam = (HERE / "exam.mjs").read_text(encoding="utf8")
        exam = "import {hash} from 'node:crypto'\n" + exam
        exam = change(exam, "const freeze=", """if(arm==='absent')delete tissue.motor
  if(arm==='recent')tissue.motor.fill(0,8)
  const freeze=""")
        exam = change(exam, "'silent','untrained'", "'silent','untrained','absent','recent'")
        exam = change(exam, "const forks=[]", "const forks=[], states=[], predictions=[]")
        exam = change(exam, "forks.push(reader.motor())", """states.push(hash("sha256",JSON.stringify(reader.save())))
      predictions.push(reader.guess())
      forks.push(reader.motor())""")
        exam = change(exam, "{role,cue,forks,both:", "{role,cue,forks,states,predictions,both:")
        (folder / "exam.mjs").write_text(exam, encoding="utf8")
        runs = json.loads(subprocess.check_output(
            ["node", "--permission", "--allow-fs-read=.", "exam.mjs"],
            input=json.dumps(models).encode(), cwd=folder))

    prior = json.loads((HERE / "live.json").read_bytes())
    scores = []
    for index, (model, arms, expected) in enumerate(zip(models, runs, prior, strict=True)):
        for arm, rows in arms.items():
            for row, base in zip(rows, arms["selected"], strict=True):
                assert (row["role"], row["cue"]) == (base["role"], base["cue"])
                if arm in ("absent", "silent", "recent"):
                    assert row["states"] == base["states"]
                    assert row["predictions"] == base["predictions"]
                if arm in ("absent", "silent"):
                    assert row["forks"] == [None]*5
            if arm in expected:
                assert [{k:r[k] for k in ("role","cue","forks","both")} for r in rows] == expected[arm]
            for role in ("copy", "count"):
                group = [r for r in rows if r["role"] == role]
                assert len(group) == 2
                changes = sum(s != t for r,b in zip(rows, arms["selected"]) if r["role"] == role
                              for s,t in zip(r["states"], b["states"], strict=True))
                scores.append(dict(school=index, copy=model["copy"], role=role, arm=arm,
                                   changedStates=changes, pairs=sum(r["both"] for r in group),
                                   replies=sum(v is not None for r in group for v in r["forks"]),
                                   forks=[r["forks"] for r in group]))
    for arm in runs[0]:
        for role in ("copy","count"):
            group = [s for s in scores if s["arm"] == arm and s["role"] == role]
            print(arm, role, {key:sum(s[key] for s in group) for key in ("pairs","replies","changedStates")})
    (HERE/"audit819.json").write_text(json.dumps(scores,indent=2)+"\n")


if __name__ == "__main__":
    start = perf_counter()
    audit()
    print("seconds", perf_counter()-start)
