"""Private, separately checkpointed Atlas + thump pair. Transport only."""
from contextlib import contextmanager
from pathlib import Path
import tempfile
import json

from .partner_thump_memory import read, CORE, HOME, digest, load
from .roam import reconnect
from .yang import packet, summary, CUT
from sphero.roam import brain

PAIR = HOME / "partner-thump-01"


def source(key):
    current = PAIR / (key+"-live.json")
    return current if current.exists() else PAIR / (key+".json")


def checkpoint(key, previous, state, address):
    if state is None:
        return
    if load(source(key)) != previous:
        raise ValueError("Partner checkpoint changed")
    doc = dict(core=CORE, genome=previous["genome"], parent=previous["checksum"],
               body=address, state=state)
    with tempfile.NamedTemporaryFile(mode="w",dir=PAIR,delete=False) as out:
        json.dump(dict(doc,checksum=digest(doc)),out,allow_nan=False)
    Path(out.name).replace(PAIR/(key+"-live.json"))


@contextmanager
def volume(key,address):
    path=source(key)
    previous=load(path)
    if previous.get("body",address)!=address:
        raise ValueError("Wrong partner")
    board,state=read(path,"spark" if key=="yin" else "yang")
    latest=None
    with brain(core=CORE) as worker:
        worker(dict(board=board,saved=reconnect(state)),10)
        def call(msg):
            nonlocal latest
            result=worker(msg,.4)
            latest=result["state"]
            return result
        try:
            yield call,board,previous["checksum"]
        finally:
            checkpoint(key,previous,latest,address)


@contextmanager
def yang_session(address, *, link=None):
    with volume("yang",address) as (call,_,_):
        def sense(row):
            sample=packet(row)
            if link is not None:
                link.inputs("yang",sample)
            intent=call(dict(samples=[sample],cut=CUT))["rows"][0]
            if link is not None:
                row["perceived"]=sample
                row["link"]=link.outputs("yang",intent)
            row["voice"]=intent["voice"]
            return dict(summary(intent),thump=intent["thump"],atlas=intent["atlas"])
        yield sense
