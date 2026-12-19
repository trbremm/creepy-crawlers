"""Bounded local homeostasis for the public research body. No scheduler on import."""
from contextlib import contextmanager
from datetime import datetime, timedelta
import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time

from . import health
from .relations import pulse
from mendel.research import validate

PORTS = {
    "library": "site-librarian",
    "insight": "2026-12-18-1207-hive-work-teaches-pandora-through-shared",
    "handoffs": "one-description",
    "site": "2026-12-17-2002-ship-the-whole-site-through-argiope-without",
    "hive": "site-recursive-hive",
    "storage": "2026-12-17-2250-pandora-storage-maintenance",
    "dream": "2026-12-18-0742-aurora",
}
PERIOD = {"library": 2, "handoffs": 4, "site": 24, "hive": 168, "insight": 24}
GIB = 1 << 30
ROOT = Path(__file__).resolve().parents[1]


def folder():
    return Path(os.environ["LOCALAPPDATA"])/"Pandora"/"ResearchBody"


def write(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")
    tmp.replace(path)


@contextmanager
def lock(home):
    # The OS releases this lock even when the machine loses power.
    with (home/"cycle.lock").open("a+b") as f:
        f.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def night_id(now):
    return (now-timedelta(hours=6)).date().isoformat()


def regulate(body, state, now, free, ac, *, cut=None, first_night="", stopped=False):
    """Pressure travels only over real contacts. A depleted resource inhibits rehearsal."""
    reached = pulse(body, "research-body", cut)
    connected = {k for k,port in PORTS.items() if port in reached}
    night = now.hour >= 22 or now.hour < 6
    day = night_id(now)
    t = now.timestamp()
    low = free < 20*GIB and "storage" in connected
    pressure = {}
    for job, hours in PERIOD.items():
        last = state.get("last",{}).get(job)
        pressure[job] = 1 if last is None else min(1,max(0,(t-last)/(hours*3600)))
    # Public snapshots change independently of the installed code.
    if state.get("changed"):
        pressure["library"] = pressure["handoffs"] = pressure["site"] = 1
    if state.get("changed") or state.get("insight_pending"):
        pressure["insight"] = 1
    pressure["storage"] = int(night or low)
    pressure["dream"] = int(night and day>=first_night and state.get("night","") < day)
    if low:
        pressure["dream"] = 0
    due = [job for job,level in pressure.items() if level>=1 and job in connected
           and t>=state.get("retry",{}).get(job,0)]
    if not ac or free < 20*GIB or stopped or len(reached)!=len(state["ids"]):
        due = [k for k in due if k!="dream"]
    if free < 20*GIB or state.get("insight_paused") or "dream" in due:
        due = [k for k in due if k!="insight"]
    if not ac:
        due = []
    return dict(reach=len(reached), disconnected=sorted(set(PORTS)-connected),
                pressure=pressure, low=low, due=due)


def storage(paths, cursor, urgent, stop):
    from pandora import maintenance as disk
    out = dict(checked=0, verified=0, saved_bytes=0, cursor=cursor, skipped=0)
    # Rotate, including sparse checkouts. Never prune a tree or edit a Git object.
    budget = 512 << 20
    deadline = time.monotonic()+240
    for _ in range(min(len(paths), 8 if urgent else 4)):
        if stop.exists() or time.monotonic()>deadline or budget<=0:
            break
        root = paths[out["cursor"] % len(paths)]
        out["cursor"] += 1
        if not (root/".git").exists() or not disk.available(root):
            out["skipped"] += 1
            continue
        out["checked"] += 1
        for path,info in disk.candidates(root):
            if stop.exists() or time.monotonic()>deadline:
                return out
            if info.st_file_attributes & stat.FILE_ATTRIBUTE_COMPRESSED or info.st_size>budget:
                continue
            if "thiago" in path.relative_to(root).as_posix().casefold() or info.st_mtime>time.time()-3600:
                continue
            if path.resolve()!=path or info != path.lstat() or path.lstat().st_nlink!=1:
                continue
            out["saved_bytes"] += disk.compress(path)
            out["verified"] += 1
            budget -= info.st_size
    return out


def dream(home, day):
    """Keep the previous state authoritative until an independent replay matches."""
    dest = home/"dream"
    dest.mkdir(exist_ok=True)
    latest = dest/"verified.json"
    old = json.loads(latest.read_bytes()) if latest.exists() else None
    if old and old["night"] >= day:
        return old["summary"]
    if sum(f.stat().st_size for f in dest.iterdir() if f.is_file()) > 128 << 20:
        raise ValueError("Dream archive budget reached")
    with tempfile.TemporaryDirectory(dir=dest, prefix="trial-") as tmp:
        work = Path(tmp)
        if old:
            write(work/"latest.json", old["checkpoint"])
        cmd = [sys.executable, "-I", "-B", "-S", str(ROOT/"librarian"/"wake.py"), "lesson", tmp]
        for flags in ([],["--verify"]):
            if (home/"STOP").exists() or (home/"STOP-DREAM").exists():
                raise InterruptedError("Paused at room boundary")
            subprocess.run(cmd+flags, check=True, cwd=ROOT, timeout=360, capture_output=True)
        data = json.loads((work/"latest.json").read_bytes())
        if data["index"] != (old["checkpoint"]["index"] if old else 0)+1:
            raise ValueError("Room did not advance")
        report = data["report"]
        if old and report["start"] != old["checkpoint"]["report"]["end"]:
            raise ValueError("Discontinuous dream")
        summary = dict(index=data["index"], seed=report["seed"], verdict=report["verdict"],
                       winner=report["winner"], replay=True)
        if (home/"STOP").exists() or (home/"STOP-DREAM").exists():
            raise InterruptedError("Stopped before promotion")
        write(dest/(day+".json"),report)
        write(latest,dict(night=day, summary=summary, checkpoint=data))
        return summary


def tick(repo, home, config, *, now=None, once=False):
    from pandora.maintenance import plugged_in
    home.mkdir(exist_ok=True, parents=True)
    file = home/"status.json"
    stop = home/"STOP"
    if stop.exists():
        return 0
    with lock(home):
        now = now or datetime.now()
        stamp = now.timestamp()
        s = json.loads(file.read_bytes()) if file.exists() else {}
        for key in ("last","retry","results","failures","errors"):
            s.setdefault(key,{})
        if s.get("active"):
            s["interrupted"] = dict(job=s["active"], at=s["at"])
        s.pop("finished",None)
        s.update(at=now.isoformat(timespec="seconds"), active="sense", runtime=config["revision"])
        write(file,s)
        rev = health.git(repo,"rev-parse","--verify","refs/remotes/origin/main^{commit}").decode().strip()
        paths, inventory = health.trees(repo,stamp)
        free = shutil.disk_usage(repo).free
        files = health.blobs(repo,rev,["docs/argiope/catalog.json","argiope/research-body.json"])
        catalog = json.loads(files["docs/argiope/catalog.json"])
        body = json.loads(files["argiope/research-body.json"])
        genes = {e["genome"]["id"]:e["genome"] for e in catalog["experiments"]}
        validate(genes,body)
        s.update(changed=rev!=s.get("snapshot"), worktrees=inventory,
                 free_bytes=free, ac=bool(plugged_in()), ids=sorted(genes))
        previous = s["results"].get("insight", {})
        s["insight_pending"] = (previous.get("snapshot") != rev or
                                previous.get("runtime") != config["revision"] or
                                not (home/"insight/latest.json").is_file())
        s["insight_paused"] = (home/"STOP-INSIGHT").exists()
        schedule = regulate(body,s,now,free,s["ac"], first_night=config["first_night"],
                            stopped=(home/"STOP-DREAM").exists())
        s["schedule"] = schedule
        # A failed pass does not reset its demand. A new snapshot can
        # also invalidate yesterday's route comparisons before they are due.
        from insight.harvest import harvest
        jobs = {
            "insight": lambda: harvest(repo,home,config["revision"],rev),
            "library": lambda: health.library(genes,body),
            "handoffs": lambda: health.handoffs(repo,rev),
            "site": lambda: health.site(repo,rev,catalog),
            "hive": lambda: health.weekly(repo,rev,s["failures"]),
            "storage": lambda: storage(paths,s.get("cursor",0),schedule["low"],stop),
            "dream": lambda: dream(home,night_id(now)),
        }
        due = schedule["due"]
        ran = []
        if once:
            if (not s["ac"] or free<20*GIB or (home/"STOP-DREAM").exists()
                    or schedule["disconnected"] or schedule["reach"]!=len(genes)):
                raise ValueError("Commissioning conditions unmet")
            due = ["dream"]
        for job in due:
            if stop.exists() or not plugged_in():
                break
            ran.append(job)
            s["active"] = job
            write(file,s)
            try:
                result = jobs[job]()
                if job=="storage":
                    s["cursor"] = result["cursor"]
                    s["free_after_storage"] = shutil.disk_usage(repo).free
                if job=="insight":
                    s["insight_pending"] = False
                if job=="dream":
                    s["night"] = night_id(now)
                s["last"][job] = stamp
                s["results"][job] = result
                s["errors"].pop(job,None)
                s["retry"].pop(job,None)
            except Exception as exc:
                # A child error must be diagnosable without saving its inputs.
                detail = type(exc).__name__
                if isinstance(exc,subprocess.CalledProcessError) and exc.stderr:
                    detail += " " + exc.stderr.decode("utf8","replace").strip().splitlines()[-1][:240]
                s["errors"][job] = detail
                s["failures"][job] = s["failures"].get(job,0)+1
                s["retry"][job] = stamp+7200
            s["active"] = None
            write(file,s)
        if s["ac"] and not stop.exists():
            s["snapshot"] = rev
        s.update(active=None, finished=datetime.now().isoformat(timespec="seconds"))
        s["attention"] = {
            "learning": s["results"].get("insight", {}).get("learning", {}),
            "insight_unmapped": s["results"].get("insight",{}).get("counts",{}).get("unmapped"),
            "site": sum(len(s["results"].get("site",{}).get(k,[])) for k in ("missing","stale","broken")),
            "handoffs": len(s["results"].get("handoffs",{}).get("review",{})),
            "stalled_indexes": len(inventory["long_index_locks"]),
            "unreachable_studies": len(genes)-schedule["reach"],
        }
        s["history"] = (s.get("history",[])+[dict(at=s["at"], free=free, jobs=ran,
                                                 errors=sorted(s["errors"]))])[-336:]
        write(file,s)
        return int(bool(s["errors"]))


def control(argv):
    parser = argparse.ArgumentParser(prog="python -m pandora homeostasis")
    if argv[:1] == ["recall"]:
        from insight.pupils import recall
        parser.prog += " recall"
        parser.add_argument("study")
        parser.add_argument("dialect")
        parser.add_argument("cue")
        parser.add_argument("stream", nargs="+", type=int)
        args = parser.parse_args(argv[1:])
        try:
            home = folder()
            data = json.loads((home/"insight/latest.json").read_bytes())
            state = json.loads((home/"status.json").read_bytes())
            if state.get("insight_pending") or state.get("snapshot") != data["snapshot"]:
                parser.error("Wait for a current Insight replay")
            print(json.dumps(recall(data, args.study, args.dialect, args.cue, args.stream)))
        except (OSError, KeyError, ValueError) as exc:
            parser.error(f"No matching active examiner or invalid history: {exc}")
        return 0
    parser.add_argument("action", choices=["status","pause","resume","pause-dream","resume-dream",
                                           "pause-insight","resume-insight","skills","families","recall"])
    parser.add_argument("study", nargs="?")
    args = parser.parse_args(argv)
    home = folder()
    if args.action=="families":
        path = home/"insight/latest.json"
        if not path.exists():
            parser.error("No completed Insight run")
        data = json.loads(path.read_bytes())
        groups = data.get("learning", {}).get("families", [])
        if args.study:
            groups = [g for g in groups if args.study in g["studies"]]
        print(json.dumps(dict(snapshot=data["snapshot"], families=groups), indent=2))
        return 0
    if args.action=="skills":
        found = False
        for name in ("latest", "backfill"):
            path = home/"insight"/(name+".json")
            if not path.exists():
                continue
            data = json.loads(path.read_bytes())
            result = dict(report=name, snapshot=data["snapshot"], runtime=data["runtime"])
            if args.study:
                if args.study not in data["studies"]:
                    continue
                study = data["studies"][args.study]
                result.update(study)
                if "examiner" in study:
                    result["learned"] = data["learning"]["readers"][study["examiner"]]
                if "goal" in study:
                    result["control"] = data["verified"]["proofs"][study["goal"]]["control"]
                    result["plan"] = [data["verified"]["recipes"].get(step, {"base":step})
                                      for step in study["steps"]]
            else:
                result.update(data["summary"])
            print(json.dumps(result, indent=2))
            found = True
        if not found:
            print("No matching completed Insight report")
            return 1
        return 0
    if args.study:
        parser.error("Use skills or families with a study ID")
    if args.action=="status":
        report = home/"status.json"
        if not report.exists():
            print("No completed local run")
            return 1
        data = json.loads(report.read_bytes())
        print(json.dumps({k:v for k,v in data.items() if k not in ("ids","results","history")} |
                         dict(paused=(home/"STOP").exists(), dream_paused=(home/"STOP-DREAM").exists(),
                              insight_paused=(home/"STOP-INSIGHT").exists(),
                              insight=data["results"].get("insight"),
                              dream=data["results"].get("dream")),indent=2))
    else:
        flag = home/("STOP-INSIGHT" if args.action.endswith("-insight") else
                     "STOP-DREAM" if args.action.endswith("-dream") else "STOP")
        if args.action.startswith("pause"):
            home.mkdir(parents=True,exist_ok=True)
            flag.touch()
        else:
            flag.unlink(missing_ok=True)
    return 0
