"""One actor, one reusable permit. Replay with an optional pinned Cambrian checkout."""
from collections import deque
from fractions import Fraction
import sys
from pathlib import Path
import subprocess
from .build import emit, promote
from .language import network
from volumes.memory_classes import transition

PIN = "313bfed3466ee0581cadde71e8762b2979c4bb7a"


def machine(n):
    cells = dict(grant=["pick","~busy",0,"claim"])
    carry, match = "grant", 1
    for i in range(n):
        bit = f"g{i}"
        cells[bit] = ["xor","old",carry]
        cells[f"carry{i}"] = ["both","~"+bit,carry]
        carry = f"carry{i}"
        match = ["pick",["xor","~"+bit,f"r{i}"],0,match]
    cells["busy"] = ["pick","claim",1,["pick",match,0,"old"]]
    return cells


def audit(n, reference=None):
    genes = machine(n)
    ports = ["claim"]+[f"r{i}" for i in range(n)]
    p = network(genes,ports,promote()[0])
    start, move, _ = transition(p,ports)
    queue = deque([((),start,0,False)])
    checks = 0
    while queue:
        path, state, serial, busy = queue.popleft()
        for event in range(serial+1):  # zero means claim
            history = path+(event,)
            expected = True if not event else busy and event!=serial
            issued = serial+int(not event and not busy)
            if reference:
                board = reference.permit()
                for r in history:
                    out = reference.transact(board,"cancel" if r else "claim",receipt=r)
                assert out["owner"]==expected
            row = [int(event==0)]+[(event>>i)&1 for i in range(n)]
            after, output = move(state,tuple(map(Fraction,row)))
            checks += 1
            if int(output[-1])!=expected:
                assert len(history)==2*(2**n)+2
                return dict(tree=genes,checks=checks,witness=history,actual=int(output[-1]),
                            expected=int(expected),steps=len(p["steps"]))
            if len(history)<2*(2**n)+2:
                queue.append((history,after,issued,expected))
    raise AssertionError("no predicted mismatch")


if __name__=="__main__":
    ref = None
    if len(sys.argv)>1:
        root = Path(sys.argv[1]).resolve()
        source = root/"cambrian/boards.py"
        assert source.read_bytes().replace(b"\r\n",b"\n")==subprocess.check_output(
            ["git","show",PIN+":cambrian/boards.py"]).replace(b"\r\n",b"\n")
        sys.path.append(str(root))
        from cambrian import boards as ref
        assert Path(ref.__file__).resolve()==source
    result = {}
    for n in range(3):
        result[n] = audit(n,ref)
        print(n,result[n]["checks"],result[n]["witness"])
    emit("permits.json",result)
