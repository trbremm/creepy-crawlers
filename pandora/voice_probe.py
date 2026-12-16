"""Isolate the path and fork a single live message in a recorded life."""
from .voice import ROOT, core_command, FILES, develop, write, json, subprocess, load


def probe(rows=None, choice=None):
    boards=[develop(write(k)) for k in ("spark","yang")]
    cmd=core_command("yang")
    cmd[2:2]=["--allow-fs-read="+f for f in FILES+["pandora/voice_probe.mjs"]]
    prefix=cmd[-1].partition("for await(const line")[0]
    cmd[-1]=prefix.replace("function grow(board,saved){","function grow(board,saved,build){").replace(
        "develop(board,","build(board,")+"""
import {bench,single} from './pandora/voice_probe.mjs';
for await(const line of createInterface({input:process.stdin})){
  const {boards,rows,choice}=JSON.parse(line);
  const response=bench(boards[0].voice);
  const changes=rows?single(grow,boards,rows,choice):[];
  if(attempts)throw Error('network');
  console.log(JSON.stringify({response,changes}));
}"""
    msg=json.dumps(dict(boards=boards,rows=rows,choice=choice),allow_nan=False)
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=msg.encode()))


if __name__=="__main__":
    print(json.dumps(probe(load(ROOT/"frankenbolt-voice/1701.json")),indent=2))
