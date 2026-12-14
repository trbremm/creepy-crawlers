"""An optional offline #167 experiment. No learner code enters the individual."""
from copy import deepcopy
from .check import train
import json
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory

from . import store, life

# Fixed Git object from 607258de. Optional when running a source archive.
BLOB = "ede5b6d78bd0c7b12c7da9a426e423d09b1a7957"
DRIVER = """
import fs from 'node:fs'
function query(word){
  console.log(JSON.stringify({word}))
  const buf=Buffer.alloc(1)
  let answer=''
  while(fs.readSync(0,buf,0,1,null) && buf[0]!==10)answer+=buf.toString()
  return answer.trim()
}
const result=discover(query)
const tests=JSON.parse(process.argv[2])
console.log(JSON.stringify({table:result.table, probes:result.probes,
  answers:tests.map(w=>execute(result.genome.cells,w))}))
"""


def query(initial,word,delay):
    s = deepcopy(initial)
    # A quiet, covered interval defines a reset. The first delayed change
    # is below threshold. Only subsequent transitions can carry the last sign.
    for _ in range(2):
        life.tick(s,dict(passive=True,delay=delay))
    return "".join(str(int(life.tick(s,dict(request=2*int(bit)-1,delay=delay))["delta"]>5))
                   for bit in word)


def discover(folder,s,delay):
    code = subprocess.check_output(["git","cat-file","blob",BLOB])
    script = folder/"probe.mjs"
    script.write_bytes(code+DRIVER.encode())
    rng = random.Random(389)
    tests = ["".join(rng.choices("01",k=8)) for _ in range(32)]
    with subprocess.Popen(["node",script,json.dumps(tests)],text=True,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE) as node:
        for line in node.stdout:
            reply = json.loads(line)
            if "word" not in reply:
                break
            print(query(s,reply["word"],delay),file=node.stdin,flush=True)
        if node.wait(timeout=5):
            raise RuntimeError("Discovery failed")
    fresh = dict(s,rng=71)
    actual = [query(fresh,w,delay) for w in tests]
    result = dict(table=reply["table"],probes=len(reply["probes"]),
                  fresh_words=sum(a==b for a,b in zip(actual,reply["answers"])),
                  current_only=sum(a==b for a,b in zip(actual,tests)),
                  matched={k:query(s,k,delay) for k in ("01","11")})
    assert result["fresh_words"]==32
    return result


if __name__=="__main__":
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        s = store.create(folder/"reset")
        findings = {key:discover(folder,s,delay) for key,delay in
                    (("immediate",False),("delayed",True))}
        home = folder/"develop"
        train(home,1,17)
        for _ in range(24):
            store.step(home,opt=dict(delay=True))
        # Human adapter supplies the threshold, interpretation and candidate class.
        proposal = dict(contract=dict(life.LAG,table=findings["delayed"]["table"]),
                        origin="Ouroboros #167 via manual light adapter",memory=None)
        store.step(home,"shadow",packet=proposal)
        for _ in range(16):
            store.step(home,opt=dict(delay=True))
        findings["second_shadow"] = store.view(home)["shadow"]
        store.step(home,"activate")
        findings["next"] = [round(store.step(home,opt=dict(delay=True))["error"],4)
                            for _ in range(8)]
        assert store.replay(home)["generation"]==2
        findings["proposal"] = proposal
        print(json.dumps(findings,indent=2))
