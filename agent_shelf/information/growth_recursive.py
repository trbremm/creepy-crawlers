"""Let a grown port become the source of the next edit."""
import json
from .growth import (BASE, BOARD, LAYOUTS, TAPS, TIMES, compile_board, field_runner,
                     pulses, read, score, separated)


def compile_path(layout, path):
    spec = read(BOARD)
    m = spec["modules"]["wire"]
    for name,lag in zip(("direct","delayed"),layout[1:]):
        if lag > 2:
            m["nodes"][name]["inputs"] = [{"from":"head.out","delay":lag-2}]
    # Each stored port is represented by (source, ticks of external storage).
    ports = [(k,0) for k in TAPS]
    for j,(op,i) in enumerate(path):
        src,delay = ports[i]
        if op=="store":
            ports.append((src,delay+1))
        else:
            assert op=="relay"
            k = f"new{j}"
            arg = {"from":src,"delay":delay} if delay else src
            m["nodes"][k] = dict(op="shelf_relay",inputs=[arg])
            m["outputs"][k] = dict(type="dip64",source=k+".out")
            ports.append((k+".out",0))
    return field_runner(compile_board(spec))


def observe(layout,path,cases,times=TIMES):
    r = compile_path(layout,path)
    rows = []
    for x,values in cases:
        r.reset()
        history = []
        for t,v in enumerate(values+[0.]):
            out = r.step({"signal":v})
            z = [v]+[out[k] for k in BASE]
            for j,(op,i) in enumerate(path):
                if op=="relay":
                    z.append(out[f"new{j}"])
                else:
                    z.append(history[-1][i] if history else 0.)
            history.append(z)
            if t in times:
                rows.append((x,tuple(z[1:])))
    return rows


def grow(layout,ops,branch=True,condition="fresh"):
    path = []
    trace = []
    cal = list(pulses(34,4,condition))
    def count(candidate):
        return separated(observe(layout,candidate,cal)).bit_count()
    before = count(path)
    while len(path)<2 and before<28:
        choices = [(op,i) for op in ops for i in range(4+len(path)*branch)]
        counts = [count(path+[c]) for c in choices]
        trace.append(dict(before=before,candidates=choices,counts=counts))
        if max(counts)<=before:
            break
        path.append(choices[counts.index(max(counts))])
        before = max(counts)
    return path,trace


def run():
    rows = []
    for layout in LAYOUTS:
        for mode,ops,branch in (("original",["relay"],False),("recursive",["relay"],True),
                                ("storage",["store"],True),("adaptive",["store","relay"],True)):
            path,trace = grow(layout,ops,branch)
            train = observe(layout,path,pulses(34,4))
            tests = {}
            for condition,times in (("fresh",TIMES),("erase",TIMES),("later",(6,))):
                tests[condition] = [score(train,observe(layout,path,pulses(seed,8,condition),times))
                                    for seed in (38,39,40)]
            rows.append(dict(layout=layout,mode=mode,path=path,trace=trace,tests=tests))
    return rows


def clock_check(rows):
    for row in rows:
        if row["mode"]!="adaptive":
            continue
        def data(seed,n,times):
            return observe(row["layout"],row["path"],pulses(seed,n),times)
        row["tick6"] = {name:[score(data(34,4,times),data(seed,8,(6,)))
                               for seed in (41,42,43)]
                        for name,times in (("original",TIMES),("refit",(6,)))}
    return rows


if __name__=="__main__":
    print(json.dumps(clock_check(run())))
