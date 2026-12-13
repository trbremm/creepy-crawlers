"""Run from the root with python -m agent_shelf.routing.port_roles."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from volumes import artifacts

BOARD = ROOT/"volumes/boards/strip_libbug_scanover.json"
DRIVES = {"quiet":(0,0), "equal":(.25,.25), "steer":(.25,0), "commit":(0,.25),
          "negative":(.4,-.4), "positive":(-.4,.4)}


def build(swap):
    spec = artifacts.read(BOARD)
    if swap:
        nodes = spec["modules"][spec["entry"]]["nodes"]
        nodes["s_f"]["inputs"],nodes["c_f"]["inputs"] = (
            nodes["c_f"]["inputs"],nodes["s_f"]["inputs"])
    return artifacts.build(spec)


def trial(candidate, reference):
    payload = candidate["payload"]
    board = payload["board"]
    verification = artifacts.verify(candidate)
    try:
        artifacts.field_replay(reference["payload"],artifacts.field_runner(board))
        failure = None
    except ValueError as exc:
        failure = str(exc)
    runner = artifacts.field_runner(board)
    traces = {}
    for name,(s,c) in DRIVES.items():
        runner.reset()
        traces[name] = [runner.step(dict(steer=a,commit=b))["steer"]
                        for a,b in ((s,c),(0,0),(0,0))]
    response = {name:v[1]-traces["quiet"][1] for name,v in traces.items()}
    pulses = response["steer"]>0 and response["commit"]-response["steer"]>=.125
    clash = abs(response["negative"]+.4)<=.2 and abs(response["positive"]-.4)<=.2
    return dict(verification=verification, weights=payload["part_sha256"],
                reference_failure=failure, traces=traces, response=response,
                pulse_order=pulses, conflict=clash)


def run():
    original = build(False)
    return dict(original=trial(original,original), swapped=trial(build(True),original))


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
