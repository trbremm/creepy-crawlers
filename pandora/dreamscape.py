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


def roster(growing=False, include_lumen=False, telemetry=False, together=False, include_aurora=False):
    if include_aurora:
        if growing or together or telemetry:
            raise ValueError("Aurora supports independent level and terrain rooms")
        from mendel import aurora, lumen
        boards = {"aurora": aurora.grow(aurora.write())}
        if include_lumen:
            boards["lumen"] = lumen.grow(lumen.write())
        return boards
    if together:
        if growing:
            raise ValueError("Shared room requires Lumen")
        from mendel import lumen
        return {key: lumen.grow(lumen.write()) for key in ("lumen", "lumen_peer", "lumen_third")}
    include_lumen |= telemetry
    if growing and include_lumen:
        raise ValueError("Choose either growing readers or the regular roster with Lumen")
    if growing:
        from mendel import dreamscape
        return {name: dreamscape.grow(dreamscape.write(name)) for name in dreamscape.READERS}
    check = mendel_step()
    if not check["regrow"]["same"] or not all(check["refused"].values()):
        raise ValueError("Kraken genome")
    from mendel import dreamscape
    boards = {m.__name__.split(".")[-1]: m.grow(m.write()) for m in FAMILY} | {
        "soft": aster.grow(aster.write(.4)), "firm": aster.grow(aster.write(6.4)),
        "yang": dreamscape.grow_yang(dreamscape.yang_card()), "yin": partners.yin()}

    if include_lumen:
        from mendel import lumen
        boards["lumen"] = lumen.grow(lumen.write())
    if telemetry:
        boards["lumen_peer"] = lumen.grow(lumen.write())
    return boards


def worker_command(boards, probe=False):
    cmd = core_command("aster")
    src, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or src.count("develop(board,") != 2:
        raise ValueError("Ring worker changed")
    src = src.replace("function grow(board,saved)", "function grow(id,board,saved)")
    src = src.replace("develop(board,", "cores[id](board,")
    src = src.replace("    sense(sample,cut={}){", "    dream:core.dream,\n    sense(sample,cut={}){")
    for key in boards:
        name = {"lumen_third":"lumen", "lumen_peer":"lumen", "yin":"effort", "soft":"aster", "firm":"aster"}.get(key, key)
        if key == "yang" and "sleep" in boards[key]:
            name = "dreamscape_yang"
        src += f"import {{develop as {key}}} from './volumes/{name}.mjs';\n"
    cmd[2:2] = ["--allow-fs-read="+p for p in (
        "volumes", "docs", "walk/web", "water/web", "kraken", "autobrain/bodies",
        "pandora/dreamscape_school.mjs", "pandora/dreamscape_together.mjs", "pandora/prism_arena.mjs",
        "pandora/dreamscape.mjs", "pandora/dreamscape_health.mjs", "pandora/dreamscape_telemetry.mjs", "pandora/dreamscape_terrain.mjs")]
    module = "dreamscape"
    if probe:
        module = {
            "dna": "dream_dna",
            "school": "dreamscape_school",
            "yang_fixed": "dreamscape_yang_fixed",
            "aurora_fresh": "aurora_fresh", "aurora": "aurora", "link": "dreamscape_link",
            "dusk": "dreamscape_dusk", "sleep": "dreamscape_sleep", "reads": "dreamscape_reads"
        }.get(probe, "dreamscape_replay")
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


def play(boards, states, index, seed, legacy=False, terrain=False):
    if legacy and "yang" in boards:
        boards = dict(boards, yang=partners.yang())
    cmd = worker_command(boards)
    if terrain and legacy:
        raise ValueError("Archived profile cannot use terrain")
    if legacy and ("lumen" in boards or "aurora" in boards):
        raise ValueError("Lumen and Aurora require audited sensors")
    data = dict(boards=boards, states=states, index=index, seed=seed+index, legacy=legacy, terrain=terrain, telemetry="lumen_peer" in boards)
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


def health_lines(stats):
    terrain = any("terrain" in row.get("audit", {}) for row in stats.values())
    instruments = ("Terrain uses gravity, wall impulses and limited grip. Shell rotation is independent of travel."
                   if terrain else "Level uses 1 g vertically and no-slip shell rotation with zero yaw.")
    lines = ["", "## Input and memory check", "",
             instruments, "",
             ("Simulated shell orientation, compass, impact notifications, power and delayed peer IR. "
              "No position, hardware, gyro saturation, wheels or display feedback."
              if "lumen_peer" in stats else
             "Light comes from the room and roll feedback from the previous delivered command. "
             "No peer, position, attitude, compass, hardware collision event, battery, wheel or display telemetry. "
             "IR receivers are dark."), "",
             "A change is evidence of activity. It need not improve a decision. "
             "A quiet store can be waiting for contact, a new light level or a gait change.", ""]
    for name, row in stats.items():
        a = row.get("audit")
        if not a:
            lines.append(f"- {name} has no sensor audit in this archived record.")
            continue
        changed = a.get("changed", {})
        notes = [f"{a['samples']} checked packets"]
        if changed:
            notes.append(f"{sum(changed.values())}/{len(changed)} tracked stores changed")
            quiet = [k for k, v in changed.items() if not v]
            if quiet:
                notes.append("unchanged " + ", ".join(quiet))
        for key in ("effortWrites", "returns", "expired", "touches", "lessons", "grew",
                    "held", "contacts", "calibration", "placeSamples", "motionWrites"):
            if key in a:
                notes.append(f"{key} {a[key]}")
        if "telemetry" in a:
            p = a["telemetry"]
            if "peerTicks" in a["terrain"]:
                notes.extend([f"peer impact ticks {a['terrain']['peerTicks']}", f"ambiguous {p.get('ambiguous', 0)}"])
            notes.extend([f"received {p['messages']}", f"impact packets {p['impacts']}", f"{p['volts']:.5f} V"])
        if "terrain" in a:
            m = a["terrain"]
            notes.extend([f"slip {m['slipping']}/{m['steps']} substeps",
                          f"wall impacts {m['contacts']}", f"peak vertical change {m['peakVerticalG']:.6g} g"])
        if "cycle" in a:
            c = a["cycle"]
            notes.extend([f"sleep cycle {c['rests']}", f"deep {len(c['deep'])} routine",
                          f"REM-like {len(c['rem'])} surprising",
                          f"prediction weights changed {c['changed']}"])
        if "rest" in a:
            rest = a["rest"]
            notes.extend([f"{len(rest['replayed'])} replayed",
                          f"forecast loss changed {rest['lossChanged']}",
                          f"map values changed {rest['mapChanged']}"])
        lines.append(f"- **{name}** " + " | ".join(notes))
    return lines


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
    if state.get("profile") in ("senses-v1", "terrain-v1", "telemetry-v1", "together-v1"):
        lines.extend(health_lines(state["stats"]))
    else:
        lines.extend(["", "Archived planar sensor profile. Memory coverage unverified."])
    put(folder/"Dreamscape.md", "\n".join(lines))


def plugged_in():
    if os.name != "nt":
        return True
    power = (ctypes.c_ubyte * 12)()
    return ctypes.windll.kernel32.GetSystemPowerStatus(power) and power[0] == 1


def train(folder, hours, seed, limit, growing=False, include_lumen=False, terrain=False, telemetry=False, together=False, include_aurora=False):
    telemetry |= together
    terrain |= telemetry
    boards = roster(growing, include_lumen, telemetry, together, include_aurora)
    profile = "together-v1" if together else "telemetry-v1" if telemetry else "terrain-v1" if terrain else "senses-v1"
    checkpoint = folder/"latest.json"
    if checkpoint.exists():
        state = json.loads(checkpoint.read_text())
        expected = set(boards)
        if "aster" in boards:
            expected.update(("pillbug8", "pillbug32", "kraken-plain", "kraken-mirrored"))
        if state["seed"] != seed or expected != set(state["states"]):
            raise ValueError("Different seed or roster for this run")
        if state.get("profile", "senses-v1") != profile:
            raise ValueError("Different Dreamscape sensor profile. Use the original terrain setting")
        if "profile" not in state:
            print("Continuing archived planar profile. Start a fresh folder for sensor checks.")
    else:
        state = dict(profile=profile, index=0, seed=seed, states={}, stats={}, totals={})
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
            result = play(boards, state["states"], i, seed, legacy="profile" not in state, terrain=terrain)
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
    parser.add_argument("--aurora", action="store_true", help="Aurora alone or beside --lumen in separate boxes")
    parser.add_argument("--together", action="store_true", help="Three Lumens sharing one terrain room")
    parser.add_argument("--telemetry", action="store_true", help="Terrain, virtual instruments and two linked Lumens")
    parser.add_argument("--terrain", action="store_true", help="Use relief and finite grip for rolling guests")
    parser.add_argument("--lumen", action="store_true", help="Add original Lumen to the regular roster")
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
        train(args.folder, args.hours, args.seed, args.rounds, args.growing, args.lumen, args.terrain, args.telemetry, args.together, args.aurora)
    finally:
        if os.name == "nt":
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
        lock.unlink()
