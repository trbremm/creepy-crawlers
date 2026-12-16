"""Run from the root with python -m frankenbolt-aster-glands.probe."""
import json
import math
import subprocess
from pathlib import Path
from pandora.aster_glands import batch, mendel, aster, ROOT, save

board = mendel.grow(mendel.write())
life, = batch(board,[dict(seed=301, steps=180, samples=[], cut={}, check=True)])
checkpoint = life["restart"]
cmd = aster.core_command("aster")
cmd.insert(2,"--allow-fs-read=volumes/aster_glands.mjs")
cmd[-1] = cmd[-1].replace("./volumes/aster.mjs","./volumes/aster_glands.mjs")
# Restart identical siblings one sample before the same feedback.
def replay(cut, length):
    packet = dict(board=board, saved=checkpoint["saved"],
                  samples=checkpoint["samples"][:length], cut=cut)
    raw = subprocess.check_output(cmd,cwd=ROOT,input=json.dumps(packet).encode())
    result = json.loads(raw)
    assert not result["attempts"]
    return result


def probe(cut):
    result = replay(cut,1)
    intent = result["rows"][0]
    state = result["state"]
    return dict(heading=intent["heading"], pressure=intent["aster"]["pressure"],
                mse=intent["aster"]["error"], even=state["aster"]["even"][0][0],
                bend=state["bend"][0], gains=intent["aster"]["first"])

rows = {key:probe({} if key=="beat" else {key:True}) for key in
        ["beat","rigid","noWriteGain","noReadGain","invert","off"]}
full = rows["beat"]
assert full["pressure"] != rows["rigid"]["pressure"]
assert full["even"] != rows["noWriteGain"]["even"]
assert full["mse"] != rows["noReadGain"]["mse"]
assert full["mse"] == rows["noWriteGain"]["mse"] == rows["rigid"]["mse"]
assert full["pressure"] == rows["noWriteGain"]["pressure"]
def resume(cut, offset):
    head = replay({},offset)
    samples = checkpoint["samples"]
    packet = dict(board=board, saved=head["state"], samples=samples[offset:offset+1], cut=cut)
    branch = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=json.dumps(packet).encode()))
    assert not branch["attempts"]
    packet = dict(board=board, saved=branch["state"], samples=samples[offset+1:])
    tail = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=json.dumps(packet).encode()))
    assert not tail["attempts"]
    return branch["rows"]+tail["rows"]


def command(r):
    return [min(20,math.floor(r["speed"]*936+.5)),math.floor(math.degrees(r["heading"])+.5)%360]


for index in [90,max(range(90,150),key=lambda j:life["history"][j][2]["gate"])]:
    pair = list(zip(resume({},index-90),resume({"noWriteGain":True},index-90),strict=True))
    report = dict(gate=life["history"][index][2]["gate"])
    for name,read in [("forecast_error",lambda r:r["aster"]["error"]),("heading",lambda r:r["heading"]),
                      ("command",command)]:
        report[name] = next(([i/10,read(a),read(b)] for i,(a,b) in enumerate(pair,index)
                             if read(a)!=read(b)),None)
    rows[str(index)] = report
    print(index,report)
save(Path(__file__).with_name("probe.json"), rows)
