"""Isolated transport assay. No meanings or decisions go to a motor."""
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from mendel import chomsky
from .lexicon import Shelf

WORKER = """
import {tissue} from './volumes/voice.mjs';
let body='';
for await(const chunk of process.stdin)body+=chunk;
const {board,channels}=JSON.parse(body);
const mesh=board.tissue;
const organ=tissue({...mesh,substeps:board.gene.clock});
const sites=mesh.inputs.map(i=>i+100);
function run(channel,cut){
  return organ.pulse(mesh.inputs,mesh.inputs.map((_,i)=>Number(i===channel)),sites,cut);
}
console.log(JSON.stringify(channels.map(i=>[run(i,{}),run(i,{split:true})])));
"""


def probe(rows):
    board = chomsky.grow(chomsky.write())
    chomsky.say_back(board)
    ids = sorted({row["id"] for row in rows if row["approved"]})
    if len(ids)>len(board["tissue"]["inputs"]):
        raise ValueError("Too many senses for one trial")
    channels = list(range(len(ids)))
    values = json.loads(subprocess.check_output(
        ["node","--permission","--allow-fs-read=volumes/voice.mjs","--input-type=module","-e",WORKER],
        cwd=Path(__file__).resolve().parents[1],
        input=json.dumps(dict(board=board, channels=channels)).encode()))
    return [dict(id=i, channel=j, displacement=x, split=y)
            for i,j,(x,y) in zip(ids,channels,values,strict=True)]


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"senses.sqlite3"
        s = Shelf(path)
        a = s.record("sketch","arm","Draw a tentacle.","fixture",approved=True)
        b = s.record("sketch","arm","Draw a tube.","fixture",approved=True)
        s.record("sketch","arm","Draw a square.","agent fixture")
        s.record("robot","arm","manipulator","fixture",approved=True)
        rows = Shelf(path).match("sketch","Draw an ARM.")
        assert {r["id"] for r in rows} == {a,b} and not s.match("sketch","charm")
        result = probe(rows)
        assert result == probe(rows[::-1])
        for r in result:
            assert max(r["displacement"])>0
            assert r["displacement"].index(max(r["displacement"]))==r["channel"]
            assert not any(r["split"])
        s.forget("sketch",a)
        assert [r["id"] for r in s.match("sketch","arm")]==[b]
        print(json.dumps(result))
