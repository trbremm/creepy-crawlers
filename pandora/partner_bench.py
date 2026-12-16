"""Stationary paired LEDs and relay. Read private checkpoints without writing them."""
from contextlib import ExitStack
from pathlib import Path
import sys
from .bolt_catalogue import branch
from .prism_ir import packet, velocities
from .yang import HOME, BODY, CUT, load, digest, reconnect, yang, identity, compatible
from sphero.partner_link import Link
from sphero.hardware import emit
from sphero.roam import brain
from sphero.curious_t1 import ADDRESS


def bench(path, steps=20):
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT
    from spherov2.toy.sprk2 import Sprk2
    core,board,parent,_=branch("spark")
    other=yang()
    previous=load(HOME/"memory.json")
    checksum=previous.pop("checksum")
    version=identity(other)
    if digest(previous)!=checksum or (previous["version"]!=version and
                                     not compatible(previous["version"],version)):
        raise ValueError("Incompatible Yang memory")
    devices=scanner.find_toys(toy_types=(BOLT,Sprk2))
    names={"yin":(BOLT,"SB-978B",ADDRESS),"yang":(Sprk2,BODY,previous["body"])}
    with ExitStack() as stack:
        calls={k:stack.enter_context(brain(core=c)) for k,c in (("yin",core),("yang","yang"))}
        calls["yin"](dict(board=board,saved=parent["state"]),10)
        calls["yang"](dict(board=other,saved=reconnect(previous["state"])),10)
        toys={}
        for key,(cls,name,address) in names.items():
            toy,=[d for d in devices if isinstance(d,cls) and d.name==name and d.address==address]
            stack.enter_context(toy)
            toy.wake()
            toys[key]=toy
        out=stack.enter_context(path.open("x",encoding="utf-8"))
        emit(out,dict(motors=False,spark=parent["checksum"],yang=checksum))
        link=Link(toys)
        stack.callback(link.close)
        streams={k:stack.enter_context(velocities(t)) for k,t in toys.items()}
        for n in range(steps):
            for key,call in calls.items():
                sample=link.inputs(key,packet(n/10,streams[key]()))
                result=call(dict(samples=[sample],cut=CUT if key=="yang" else {}),2)
                intent=result["rows"][0]
                action=link.outputs(key,intent)
                emit(out,dict(tick=n,key=key,sample=sample,action=action))
    print("Both LED outputs cleared",path)


if __name__=="__main__":
    bench(Path(sys.argv[1]))
