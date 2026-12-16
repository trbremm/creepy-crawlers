"""Compile a bounded direct-port behavior and read a single operator-selected trace."""
from fractions import Fraction
import json
import math
from pathlib import Path
import time

from volumes import artifacts, robot
from volumes.engine import keys, require
from sphero.light import reading


def compile_goal(settings):
    keys(settings, ("goal", "distance", "period", "power"))
    goal, distance, period, power = (settings[k] for k in ("goal","distance","period","power"))
    require(goal in ("patrol","reach","return"), "Unknown goal")
    require(type(distance) is int and 5 <= distance <= 50, "Choose 5 to 50 cm")
    require(type(period) is int and period in (8,12,16), "Unknown rhythm")
    require(type(power) is int and 1 <= power <= 30, "Choose 1 to 30 motor units")
    dna = artifacts.read(Path(__file__).resolve().parents[1]/"volumes/robots/bolt_direct.json")
    genes = dna["genes"]
    by_id = {g["id"]:g for g in genes}
    by_id["beat"]["params"]["period"] = period
    by_id["wheels"]["params"]["limit"] = power
    boundary = Fraction(distance,100)
    by_id["edge"]["params"] = dict(low=str(-boundary if goal=="patrol" else 0), high=str(boundary))
    if goal != "patrol":
        # A latched goal stays complete even when odometry drifts back inside.
        if goal == "return":
            # Ignore a negative starting wobble until the outward crossing.
            by_id["heading"]["inputs"]["clear"] = False
            genes.extend([
                dict(id="outward",part="relation",params={"tree":"X"},inputs={"bit":"heading.reverse"}),
                dict(id="crossed",part="memory",inputs={"set":"edge.low","clear":"outward.answer"})])
            done = "crossed.reverse"
        else:
            by_id["heading"]["inputs"]["clear"] = False
            done = "heading.reverse"
            by_id["push"]["inputs"]["reverse"] = False
        genes.append(dict(id="brake",part="inhibit",inputs={"drive":"push.drive","stop":done}))
        by_id["wheels"]["inputs"]["drive"] = "brake.drive"
    at = {1:"-1/100", 2:str(boundary+Fraction(1,100)), 3:0,
          period+1:str(-boundary-Fraction(1,100)), period+2:0}
    expected = {0:power, 1:0, period:0 if goal=="reach" else -power,
                2*period:power if goal=="patrol" else 0}
    dna["cases"] = [dict(name="cross_and_return", ticks=2*period+1,
                         inputs={"x_m":dict(default=0,at={str(k):v for k,v in at.items()})},
                         checks=[dict(tick=t,port=p,equals=v) for t,v in expected.items()
                                 for p in ("left","right")])]
    board = robot.compile_robot(dna)
    board["payload"]["robot"]["settings"] = settings
    board["sha256"] = artifacts.digest(board["payload"])
    artifacts.verify(board)
    return board


def snapshot(path, *, saved=None):
    if path is None:
        return dict(status="unbound", frames=[])
    try:
        if saved is None:
            with path.open("rb") as f:
                raw = f.read(2_000_001)
            age = time.time()-path.stat().st_mtime
        else:
            raw, age = saved, float("inf")
    except FileNotFoundError:
        return dict(status="waiting", frames=[])
    require(len(raw)<=2_000_000, "Trace too large")
    # Never parse the partially written final line or send addresses and raw packets.
    rows = [json.loads(line) for line in raw.split(b"\n")[:-1]]
    if not rows:
        return dict(status="waiting", frames=[])
    mode=rows[0].get("mode")
    require(rows[0].get("event")=="session" and mode in ("observe","pulse","controller","deploy"), "Expected a robot trace")
    body=None
    if "sensors" in rows[0]:
        from sphero.operation import dashboard
        body=dashboard(rows,raw)
    frames, samples = [], {}
    for row in rows:
        if row["event"]=="sample":
            samples[row["frame"]] = row["sample"]
        elif row["event"]=="command" and mode=="deploy" and row["requested"].get("mind") is not None:
            i = row["frame"]
            mind = row["requested"].get("mind")
            require(mind is not None, "No mind data. Use the Pandora controller.")
            require(i==len(frames) and i in samples, "Missing frame")
            frames.append(dict(frame=i, t=samples[i]["t"], x=samples[i]["position"][0],
                               mind=mind, left=row["requested"]["left"], right=row["requested"]["right"],
                               applied=row["applied"], lag=round(row["elapsed"]*1000)))
    if body and not frames:
        commands={r["frame"]:r for r in rows if r["event"]=="command"}
        light={r["frame"]:reading(r.get("raw",{})) for r in rows if r["event"]=="sample"}
        pending=(body.get("observer") or {}).get("pending",[])
        for i,sample in samples.items():
            command=commands.get(i,{})
            frames.append(dict(frame=i,t=sample["t"],x=sample["position"][0],
                light=light[i],
                mm=math.hypot(*sample["position"])*1000,
                speed=math.hypot(*sample["velocity"])*1000,
                motor=command.get("motor"), applied=command.get("applied"),
                pending=pending[i] if i<len(pending) else None))
    last=rows[-1]["event"]
    status = ("failed" if last=="failure" else "ended" if last in ("finished","stop")
              else "stale" if age>0.6 else "receiving")
    return dict(status=status,frames=frames,body=body)
