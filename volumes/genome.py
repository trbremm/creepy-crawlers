"""Developmental front end for exact, unit-delay, square-lattice pulse rings."""
from collections import deque
import re

from . import artifacts as api, engine


def gene(request):
    match = re.fullmatch(r"flash every ([0-9]{1,2}) ticks[.!]?", " ".join(request.lower().split()))
    engine.require(match and 4 <= int(match[1]) <= 16,
                   "Try 'Flash every 8 ticks' (4 to 16 ticks)")
    return dict(version=1, target=int(match[1]), bud=[1, 0], turns=[1, -1],
                hinges=2, signs=[1, -1], budget=16)


def adjacent(a, b):
    return sum(abs(x-y) for x, y in zip(a, b)) == 1


def pivot(body, i, turn):
    a, b = body[i]
    return body[:i+1] + tuple((a-turn*(y-b), b+turn*(x-a)) for x,y in body[i+1:])


def fold(body, genome):
    # A lattice move is evaluated at its endpoints. No off-grid physics.
    if len(body)%2:  # Every edge changes checkerboard colour.
        return None
    queue = deque([(body, [])])
    seen = {body}
    while queue:
        shape, moves = queue.popleft()
        if adjacent(shape[0], shape[-1]):
            return shape, moves
        if len(moves) == genome["hinges"]:
            continue
        for i in range(1,len(shape)-1):
            for turn in genome["turns"]:
                bent = pivot(shape,i,turn)
                if bent not in seen and len(set(bent)) == len(shape):
                    seen.add(bent)
                    queue.append((bent, moves+[[i,turn]]))
    return None


def link(name, initial=0, delay=1):
    return {"from": name+".out", "delay": delay, "initial": initial}


def node(op,*args):
    return dict(op=op,inputs=list(args))


def descriptor(shape, sign, toggle=False):
    """Only the tip and seed carry complementary docking sites."""
    n = len(shape)
    engine.require(n>=4 and len(set(shape))==n and all(map(adjacent,shape,shape[1:])),
                   "Broken or overlapping backbone")
    zero = {"value":0}
    closed = adjacent(shape[0],shape[-1])
    nodes = {}
    # Start with a single packet at the head. An unjoined tip writes zero.
    if not closed:
        nodes["air"] = node("add",zero,zero)
    head = link("c"+str(n-1) if closed else "air",sign)
    nodes["c0"] = node("half",head) if sign<0 else node("add",head,zero)
    for i in range(1,n):
        prev = link("c"+str(i-1))
        nodes[f"c{i}"] = (node("select","@open",zero,prev)
                          if i==n-1 else node("add",prev,zero))
    out = "c0.out"
    if sign<0:
        # Positive part on {-1,0,1}. Charge all three ops.
        nodes["square"] = node("mul",out,out)
        nodes["sum"] = node("add","square.out",out)
        nodes["lamp"] = node("mul","sum.out",{"value":"1/2"})
        out = "lamp.out"
    elif toggle:
        nodes["hit"] = node("nonzero",out)
        nodes["flip"] = node("half",link("bit",1))
        nodes["bit"] = node("select","hit.out","flip.out",link("bit",1))
        nodes["mask"] = node("add","bit.out",{"value":-1})
        nodes["gate"] = node("nonzero","mask.out")
        nodes["lamp"] = node("select","gate.out",out,zero)
        out = "lamp.out"
    return spec(nodes,out)


def spec(nodes,out):
    board = dict(inputs={"open":"flag"},nodes=nodes,
                 outputs={"flash":dict(type="scalar",source=out)})
    return dict(version=1,entry="ring",modules={"ring":board},cases=[])


def measure(d, target):
    program = engine.Compiler(d).build({},prune_dead=True)
    runner = engine.Runner.from_program(program)
    slot = program["inputs"]["open"][0]
    ticks = 4*target+1
    trace = [runner.step([(slot,False)])[0] for _ in range(ticks)]
    hits = [t for t,x in enumerate(trace) if x=="1"]
    return dict(steps=len(program["steps"]), slots=len(program["names"])*program["depth"],
                flashes=hits, passed=trace==[str(int(t%target==0)) for t in range(ticks)])


def certify(d,target):
    ticks = 4*target+1
    for name,opened in [("beat",False),("cut",True)]:
        checks = [dict(tick=t,port="flash",equals=int(t==0 or (not opened and t%target==0)))
                  for t in range(ticks)]
        d["cases"].append(dict(name=name,ticks=ticks,inputs={"open":{"default":opened}},
                               checks=checks))
    return api.build(d)


def develop(g):
    body = ((0,0),)
    trials = []
    matches = []
    for n in range(2,g["budget"]+1):
        body += (tuple(a+b for a,b in zip(body[-1],g["bud"])),)
        if n<4:
            continue
        result = fold(body,g)
        if result is None:
            trials.append(dict(cells=n,closed=False))
            continue
        shape, moves = result
        for sign in g["signs"]:
            d = descriptor(shape,sign)
            row = dict(cells=n,closed=True,sign=sign,moves=moves,**measure(d,g["target"]))
            trials.append(row)
            if row["passed"]:
                matches.append((row,d))
        # One scalar step per cell is a lower bound for longer local chains.
        if matches and min(r["steps"] for r,_ in matches)<=n:
            break
    engine.require(matches,"No matching fold within this grammar and budget")
    row,d = min(matches,key=lambda item:(item[0]["steps"],item[0]["slots"]))
    return dict(genome=g,trials=trials,winner=row), d, certify(d,g["target"])


def export(request,folder):
    record,d,artifact = develop(gene(request))
    folder.mkdir(parents=True,exist_ok=False)
    for name,data in [("genome",record["genome"]),("growth",record),
                      ("descriptor",d),("circuit",artifact)]:
        api.write(folder/(name+".json"),data)
    for r in record["trials"]:
        if r.get("passed"):
            print(f"{r['cells']} cells, sign {r['sign']:+}, {r['steps']} operations per tick")
    print("Selected",record["winner"]["cells"],"cells.",api.verify(artifact))
