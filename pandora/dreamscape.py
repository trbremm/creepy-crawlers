"""Dreamscape. One isolated Node process per round, no physical actuators."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import subprocess
import time

from mendel import (aster, aster_glands, aster_timing, aster_resonance,
                    partners)
from .kraken import mendel_step
from .seam_births import ROOT, core_command

FAMILY = (aster, aster_glands, aster_timing, aster_resonance)


def roster(growing=False):
    if growing:
        from mendel import dreamscape
        return {name: dreamscape.grow(dreamscape.write(name)) for name in dreamscape.READERS}
    check = mendel_step()
    if not check["regrow"]["same"] or not all(check["refused"].values()):
        raise ValueError("Kraken genome")
    return {m.__name__.split(".")[-1]: m.grow(m.write()) for m in FAMILY} | {
        "soft": aster.grow(aster.write(.4)), "firm": aster.grow(aster.write(6.4)), "yang": partners.yang(), "yin": partners.yin()}


def worker_command(boards, probe=False):
    cmd = core_command("aster")
    src, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or src.count("develop(board,") != 2:
        raise ValueError("Ring worker changed")
    src = src.replace("function grow(board,saved)", "function grow(id,board,saved)")
    src = src.replace("develop(board,", "cores[id](board,")
    for key in boards:
        name = {"yin":"effort", "soft":"aster", "firm":"aster"}.get(key, key)
        src += f"import {{develop as {key}}} from './volumes/{name}.mjs';\n"
    cmd[2:2] = ["--allow-fs-read="+p for p in (
        "volumes", "docs", "walk/web", "water/web", "kraken", "autobrain/bodies",
        "pandora/dreamscape.mjs")]
    module = "dreamscape"
    if probe:
        module = "dreamscape_sleep" if probe == "sleep" else "dreamscape_replay"
        cmd.insert(2, f"--allow-fs-read=pandora/{module}.mjs")
    cmd[-1] = src + "const cores={" + ",".join(boards) + "};" + """
import {round} from './pandora/dreamscape.mjs';
for await(const line of createInterface({input:process.stdin})){
  const result=round(grow,JSON.parse(line));
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result,(_,v)=>{
    if(typeof v==='number'&&!Number.isFinite(v))throw Error('nonfinite');
    return v;
  }));
}"""
    cmd[-1] = cmd[-1].replace("./pandora/dreamscape.mjs", f"./pandora/{module}.mjs")
    return cmd


def play(boards, states, index, seed):
    cmd = worker_command(boards)
    data = dict(boards=boards, states=states, index=index, seed=seed+index)
    result = json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=300,
                      input=json.dumps(data, allow_nan=False).encode()))

    if "aster_turtles" in boards:
        for name, row in result["stats"].items():
            memory = result["states"][name]["memory"]
            trace = memory.get("survival", memory.get("resonance"))
            row.update(pending=len(trace["sleep"]), history=len(trace["history"]))
            if row["pending"]+row["history"] != row["writes"] or trace.get("evictions"):
                raise ValueError(f"{name} lost a memory trace")
    return result


def put(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(data, encoding="utf-8")
    tmp.replace(path)


def report(folder, state, status):
    count = state["index"]
    lines = ["# Dreamscape", "", f"{status} · {time.strftime('%Y-%m-%d %H:%M:%S')} local",
             f"Completed {count} rounds. PID {os.getpid()}.",
             "", "## Rolling twins", "",
             "Creature | Latest room | Total metres | Mean forecast error | Mean baseline | Writes",
             "---|---|---:|---:|---:|---:"]
    guests = []
    records = []
    for name, row in state["stats"].items():
        totals = state["totals"][name]
        if "distance" in row:
            if "pending" in row:
                records.append(f"| {name} | {row['pending']} | {row['history']} | {row['writes']} |")
            scores = "— | — | —"
            if row["forecast"] is not None:
                scores = (f"{totals['forecast']/count:.4f} | {totals['baseline']/count:.4f} | "
                          f"{row['writes']}")
            lines.append(f"{name} | {row['room']} | {totals['distance']:.2f} | {scores}")
        elif "arrival" in row:
            guests.append(f"- {name} reached shelter on {totals['arrived']}/{count} trips.")
        else:
            guests.append(f"- {name} ate {totals['eaten']} shrimp in {count} hunts.")
    lines += ["", "Errors average round RMS values on each twin’s own path. Lower is better.",
              "Wind can move the twins. Distance alone does not measure skill.",
              ""]
    if guests:
        lines += ["## Land and water", "", *guests, ""]
    if records:
        lines += ["## Growing memory", "", "Creature | Pending | History | Total",
                  "---|---:|---:|---:", *records, "",
                  "Each write is still pending or has returned as a history entry.", ""]
    put(folder/"Dreamscape.md", "\n".join(lines))


def plugged_in():
    if os.name != "nt":
        return True
    power = (ctypes.c_ubyte * 12)()
    return ctypes.windll.kernel32.GetSystemPowerStatus(power) and power[0] == 1


def train(folder, hours, seed, limit, growing=False):
    boards = roster(growing)
    checkpoint = folder/"latest.json"
    if checkpoint.exists():
        state = json.loads(checkpoint.read_text())
        if state["seed"] != seed or not boards.keys() <= state["states"].keys():
            raise ValueError("Different seed for this run")
    else:
        state = dict(index=0, seed=seed, states={}, stats={}, totals={})
    end = time.time()+3600*hours
    start = state["index"]
    status = "Finished"
    while time.time()<end and (limit is None or state["index"]-start<limit):
        if (folder/"STOP").exists():
            status = "Stopped"
            break
        if not plugged_in():
            status = "Paused on battery"
            break
        if os.name == "nt":
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
        t = time.time()
        i = state["index"]
        if growing and (i+1)*180-1 > boards["aster_survival"]["resonance"]["capacity"]:
            status = "Storage budget reached. Checkpoint preserved"
            break
        try:
            result = play(boards, state["states"], i, seed)
        except Exception:
            report(folder, state, "Interrupted. Check the error log")
            raise
        for name, row in result["stats"].items():
            totals = state["totals"].setdefault(name, {})
            if "arrival" in row:
                row["arrived"] = int(row["arrival"] is not None)
            for key in ("forecast","baseline","distance","arrived","eaten"):
                if row.get(key) is not None:
                    totals[key] = totals.get(key, 0)+row[key]
        state.update(result, index=i+1)
        put(folder/f"round-{i+1:05}.json", json.dumps(dict(seed=seed+i, stats=result["stats"])))
        data = json.dumps(state, allow_nan=False, separators=(",",":"))
        put(checkpoint, data)
        if i==0 or (i+1)%60==0:
            put(folder/f"save-{i+1:05}.json", data)
        report(folder, state, "Running")
        print(time.ctime(), i+1, flush=True)
        if limit is None:
            time.sleep(max(0,min(end,max(t+60,time.time()+10))-time.time()))
    report(folder, state, status)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--growing", action="store_true")
    parser.add_argument("--hours", type=float, default=8)
    parser.add_argument("--seed", type=int, default=171217)
    parser.add_argument("--rounds", type=int)
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    lock = args.folder/"RUNNING"
    with lock.open("x") as f:
        f.write(str(os.getpid()))
    try:
        train(args.folder, args.hours, args.seed, args.rounds, args.growing)
    finally:
        if os.name == "nt":
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
        lock.unlink()
