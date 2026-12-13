"""Use the requested input as an executable test instead of asking for a label."""
import json
from itertools import product
from wiring_choice import HOME, NAMES, TRACES, conflicts
from wiring_split import role_cases, audit, ROLE_SYSTEM, XY
from port_roles import build
from volumes.artifacts import field_runner


def follows(source, trials):
    for x,y,onset,output in trials:
        drive = (x,y)[source]
        expected = x+y+drive
        if abs(onset)>1e-10 or drive*output<=0 or abs(output-expected)>.20:
            return False
    return True


def select(source, candidates):
    passes = [name for name,rows in candidates.items() if rows and follows(source,rows)]
    return passes[0] if len(passes)==1 else None


def measure():
    rows = {}
    for swap,name in enumerate(NAMES):
        runner = field_runner(build(swap)["payload"]["board"])
        rows[name] = []
        for (u,v),sign in product(((.30,.36),(.36,.30)),(-1,1)):
            x,y = sign*u,-sign*v
            runner.reset()
            onset = runner.step({"steer":x,"commit":y})["steer"]
            output = runner.step({"steer":0,"commit":0})["steer"]
            rows[name].append([x,y,onset,output])
    return rows


def replay():
    known = conflicts()
    asymmetric = measure()
    probes = {name:[[x,-x,*TRACES[name]["traces"][k][:2]]
                      for k,x in (("negative",.4),("positive",-.4))] for name in NAMES}
    raw = json.loads((HOME/"split-wire-role.json").read_text())
    roles = audit(raw,role_cases,ROLE_SYSTEM,XY,"XY")
    choices = {}
    for key,r in roles.items():
        stated = "XY".index(r["answer"])
        board = select(stated,probes)
        intended = "XY".index(r["target"])
        nearby = [[x,-x,*trace] for x,trace in zip((.32,-.32),known[board])] if board else []
        choices[key] = dict(board=board,requested=r["target"],read=r["answer"],
                            nearby=bool(board and follows(intended,nearby)),
                            stated=bool(board and follows(stated,asymmetric[board])),
                            intended=bool(board and follows(intended,asymmetric[board])))
    return dict(asymmetric=asymmetric,choices=choices)


if __name__=="__main__":
    print(json.dumps(replay(),indent=2))
