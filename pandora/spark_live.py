"""Opt-in live transport for Yin. The physical parent stays available for rollback."""
import json
import tempfile
from pathlib import Path
from contextlib import contextmanager
from .partner_live import PAIR, source, read, load, digest, reconnect, brain
from mendel import spark_adaptive as gene

HOME=PAIR.parent/"spark-adaptive-01"


def initial(address):
    path=HOME/"yin-live.json"
    card=gene.write()
    board=gene.grow(card)
    if path.exists():
        doc=load(path)
        checksum=doc.pop("checksum")
        if (digest(doc)!=checksum or doc["core"]!="spark_adaptive" or
                doc["genome"]!=card or "adaptive" not in doc["state"]):
            raise ValueError("Invalid adaptive memory")
        state=doc["state"]
    else:
        path=source("yin")
        doc=load(path)
        _,state=read(path,"spark")
        checksum=doc["checksum"]
    if doc.get("body")!=address:
        raise ValueError("Yin identity mismatch")
    state=reconnect(state)
    if "adaptive" in state:
        # Keep learned weights, without inventing a time step across sessions.
        sheet=state["adaptive"]["sheet"]
        sheet.update(prev=None,last=None,trail=[])
        state["adaptive"]["strain"]=[0.]*len(board["bonds"])
    return board,state,checksum


@contextmanager
def volume(address,folder):
    with session(address, folder, HOME, initial, gene, "spark_adaptive", "spark_stream") as active:
        yield active


@contextmanager
def session(address, folder, home, prepare, genome, name, stream):
    board,state,parent=prepare(address)
    path=home/"yin-live.json"
    original=path.read_bytes() if path.exists() else None
    with brain(core=stream) as worker:
        worker(dict(board=board,saved=state),10)
        def call(msg):
            return worker(dict(msg,stream=True),.4)
        try:
            yield call,board,parent
        finally:
            # The stop command has already been sent before this context exits.
            if folder.exists():
                result=worker(dict(samples=[]),10)
                last=result["state"]
                if last["time"] is not None:
                    doc=dict(core=name,body=address,genome=genome.write(),parent=parent,state=last)
                    data=json.dumps(dict(doc,checksum=digest(doc)),allow_nan=False).encode()
                    with (folder/"checkpoint.json").open("xb") as out:
                        out.write(data)
                    if (path.read_bytes() if path.exists() else None)!=original:
                        raise ValueError("Concurrent Yin memory change")
                    with tempfile.NamedTemporaryFile(dir=home,delete=False) as out:
                        out.write(data)
                    Path(out.name).replace(path)
