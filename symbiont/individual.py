"""Local JSON lifecycle. History contains no episodic payloads."""
import argparse
import json
from pathlib import Path
from dataclasses import asdict
from .core import Gene, HOSTS, calibrate, teach, grow, bits, exchange


def save(path, data):
    tmp = path.with_suffix(".tmp")
    with tmp.open("x") as f:
        json.dump(data,f,indent=2)
    tmp.replace(path)


def act(root, action, *args):
    path = root/"identity.json"
    memory = root/"memory.json"
    if action == "new":
        root.mkdir(parents=True,exist_ok=False)
        save(path, [dict(parent=None,event="seed",host=None,gene=asdict(Gene()))])
        return
    history = json.loads(path.read_text())
    parent = len(history)-1
    current = history[parent]
    name = current["host"]
    g = Gene(**current["gene"])
    info = {}
    if action == "inspect":
        return history
    if action == "restore":
        parent = int(args[0])
        if not 0 <= parent < len(history):
            raise ValueError("unknown checkpoint")
        name = history[parent]["host"]
        g = Gene(**history[parent]["gene"])
    elif action == "connect":
        name, = args
        host = HOSTS[name]
        if g.reader == "left":
            g, info["teaching"] = teach(host)
        g, info["profile"] = calibrate(host,g)
    elif action == "disconnect":
        name = None
    elif action == "export":
        return dict(retention=g.retention,reader=g.reader)
    elif action == "forget":
        memory.unlink(missing_ok=True)
        return
    elif action == "write":
        if name is None:
            raise ValueError("disconnected")
        a,b = map(int,args)
        bits(a,b)
        save(memory,dict(generation=parent,pair=[a,b]))
        return
    elif action == "read":
        target,c = map(int,args)
        bits(target,c)
        if name is None:
            return dict(status="disconnected")
        try:
            stored = json.loads(memory.read_text())
            if stored["generation"] != parent:
                raise ValueError("stale")
            return exchange(HOSTS[name],grow(g),stored["pair"],target,c)
        except (OSError,ValueError,TypeError,KeyError):
            return dict(status="unaided",decision=HOSTS[name].decide(None,c))
    else:
        raise ValueError("unknown command")
    memory.unlink(missing_ok=True)
    history.append(dict(parent=parent,event=action,host=name,gene=asdict(g),**info))
    save(path,history)
    return history[-1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("command",choices="new connect disconnect inspect write read forget restore export".split())
    parser.add_argument("args",nargs="*")
    ns = parser.parse_args()
    print(json.dumps(act(ns.directory,ns.command,*ns.args),indent=2))
