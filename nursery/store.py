"""Append-only transitions. Every successful commit is a complete restart point."""
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
import json
import sqlite3
import sys
import uuid

import numpy
from . import life, body


def encode(value):
    return json.dumps(value, allow_nan=False, separators=(",",":"))


def now():
    return datetime.now(timezone.utc).isoformat()


def ident():
    return uuid.uuid4().hex


def save(db, s, kind, detail, inputs=None, row=None):
    db.execute("INSERT INTO journal VALUES (NULL,?,?,?,?,?,?)",
               (now(), kind, detail, encode(inputs), encode(s), encode(row)))


def create(home, rng=17, parent=None, seed=None):
    seed = seed or Path(__file__).with_name("seed.json")
    genome = json.loads(seed.read_text(encoding="utf-8-sig"))
    if genome != life.SEED:
        raise ValueError("Unsupported seed")
    board = life.clock()
    home.mkdir(parents=True)
    s = dict(version=1,id=ident(), parent=parent, created=now(), rng=rng, age=0, sim_ms=0,
             physical_ms=0, recorded_ms=0, generation=0, active=genome["forecast"],
             memory=life.blank(), shadow=None, previous=None, drive=-1, prior=0, light=None,
             pending=None, plant=[0.]*6, source="simulation")
    manifest = dict(seed=genome, compiled=board, runtime="nursery-v1", python=sys.version,
                    numpy=numpy.__version__, dependencies=["volumes.genome","sphero.rocking",
                    "sphero.hardware","sphero.light_compass"], initial=s)
    (home/"birth.json").write_text(json.dumps(manifest,indent=2),encoding="utf8")
    with closing(sqlite3.connect(home/"life.db")) as db, db:
        db.execute("""CREATE TABLE journal(seq INTEGER PRIMARY KEY, utc TEXT, kind TEXT,
                   detail TEXT, inputs TEXT, state TEXT, frame TEXT)""")
        db.execute("CREATE INDEX actions ON journal(kind,seq)")
        save(db,s,"create","Four-cell pulse, alternating drive and one running mean")
    return s


def latest(db):
    s = json.loads(db.execute("SELECT state FROM journal ORDER BY seq DESC LIMIT 1").fetchone()[0])
    if s["version"] != 1:
        raise ValueError("Unsupported life format. Work on a copy.")
    return s


@contextmanager
def session(home, write=False):
    uri = (home/"life.db").resolve().as_uri() + "?mode=rw"
    with closing(sqlite3.connect(uri,uri=True)) as db, db:
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        s = latest(db)
        birth = json.loads((home/"birth.json").read_text(encoding="utf8"))
        if birth["initial"]["id"] != s["id"] or birth["seed"] != life.SEED or birth["compiled"] != life.clock():
            raise ValueError("Incompatible identity or compiled board")
        yield db,s


def frames(db, limit=160):
    return [json.loads(r[0]) for r in db.execute(
        "SELECT frame FROM journal WHERE kind='tick' ORDER BY seq DESC LIMIT ?",(limit,))][::-1]


def events(db, limit=24):
    for utc,kind,detail,state in db.execute(
            "SELECT utc,kind,detail,state FROM journal WHERE kind!='tick' ORDER BY seq DESC LIMIT ?",(limit,)):
        s = json.loads(state)
        yield dict(age=s["age"],utc=utc,kind=kind,detail=detail,generation=s["generation"])


def view(home):
    with session(home) as (db,s):
        rows = frames(db)
        for row in rows:
            del row["raw"]
        last = db.execute("SELECT inputs FROM journal WHERE kind='tick' ORDER BY seq DESC LIMIT 1").fetchone()
        room = json.loads(last[0])["opt"] if last else {}
        sh = s["shadow"]
        return dict(s, history=rows,room=room,
                    experiment=sh, events=list(events(db)), bytes=(home/"life.db").stat().st_size,
                    shadow=life.score(s["shadow"]) if s["shadow"] else None)


def transition(s, cmd, inputs, history):
    if cmd == "tick":
        return "", life.tick(s,**inputs)
    if cmd == "shadow":
        return life.propose(s,inputs,history),None
    if cmd == "retire":
        if not s["shadow"]:
            raise ValueError("No candidate")
        detail = encode(life.score(s["shadow"]))
        s["shadow"] = None
        return detail,None
    if cmd in ("activate","restore"):
        return life.switch(s,cmd),None
    if cmd == "episode":
        if inputs["source"]=="physical":
            s["robot"] = inputs["summary"]["robot"]
        s.update(prior=0,source=inputs["source"],light=None,pending=None)
        s[inputs["time_key"]] += inputs["duration"]
        return encode(inputs["summary"]),None
    raise ValueError("Unknown operation")


def step(home, cmd="tick", opt=None, packet=None):
    if cmd == "checkpoint":
        return checkpoint(home)
    if cmd not in ("tick","shadow","activate","restore","retire"):
        raise ValueError("Unknown operation")
    with session(home,True) as (db,s):
        if s["source"] != "simulation":
            raise ValueError("Stored stationary episodes are read-only here")
        inputs = None
        if cmd == "tick":
            inputs = dict(opt=opt or {})
        elif cmd == "shadow":
            inputs = packet if packet is not None else dict(contract=life.LAG if s["active"]=="signed" else life.PORT,memory=None,origin="manual")
        detail,row = transition(s,cmd,inputs,frames(db) if cmd=="shadow" else [])
        save(db,s,cmd,detail,inputs,row)
        return row or detail


def episode(home, path=None, address=None):
    physical = address is not None
    with session(home,True) as (db,s):
        source = "physical" if physical else "recording"
        if s["age"] and source != s["source"]:
            raise ValueError("Use a fresh home for a new world")
        if physical:
            path = home/("contact-"+ident()+".jsonl")
            summary = body.capture(address,path,expected=s.get("robot"))
        else:
            summary = body.summarize(path)
        header = body.read_header(path)
        if physical and header["source"] != "hardware":
            raise ValueError("Not a hardware session")
        rows = list(body.read_record(path))
        data = dict(source=source,summary=summary,header=header,
                    time_key="physical_ms" if physical else "recorded_ms",
                    duration=rows[-1]["ms"]-rows[0]["ms"])
        detail,_ = transition(s,"episode",data,[])
        save(db,s,"episode",detail,data)
        for sample in rows:
            inputs = dict(opt={},sample=sample)
            _,row = transition(s,"tick",inputs,[])
            save(db,s,"tick","",inputs,row)
        return summary


def checkpoint(home):
    # Publish only a closed, checked snapshot. Ignore abandoned temporary files.
    with session(home) as (db,s):
        folder = home/"checkpoints"
        folder.mkdir(exist_ok=True)
        tmp = folder/f'{s["age"]}-{ident()}.partial'
        with closing(sqlite3.connect(tmp)) as copy:
            db.backup(copy)
            if copy.execute("PRAGMA integrity_check").fetchall()!=[("ok",)] or latest(copy)!=s:
                raise ValueError("Incomplete checkpoint")
        final = tmp.with_suffix(".db")
        tmp.rename(final)
    return str(final)


def recover(home, snapshot, target):
    if snapshot.suffix != ".db" or not snapshot.is_file():
        raise ValueError("Select a published checkpoint")
    manifest = (home/"birth.json").read_bytes()
    with closing(sqlite3.connect(snapshot.resolve().as_uri()+"?mode=ro",uri=True)) as src:
        if src.execute("PRAGMA integrity_check").fetchall()!=[("ok",)] or latest(src)["id"] != json.loads(manifest)["initial"]["id"]:
            raise ValueError("Wrong or damaged checkpoint")
        target.mkdir(parents=True)
        (target/"birth.json").write_bytes(manifest)
        with closing(sqlite3.connect(target/"life.db")) as dest:
            src.backup(dest)
    return replay(target)


def replay(home):
    with session(home) as (db,last):
        s = json.loads((home/"birth.json").read_text(encoding="utf8"))["initial"]
        recent = []
        for seq,cmd,inputs,state,frame in db.execute(
                "SELECT seq,kind,inputs,state,frame FROM journal ORDER BY seq"):
            row = None
            if cmd != "create":
                _,row = transition(s,cmd,json.loads(inputs),recent)
            if row:
                recent = (recent+[row])[-160:]
            if s != json.loads(state) or row != json.loads(frame):
                raise ValueError(f"First divergence at revision {seq}")
        return dict(id=last["id"],verified=seq,age=s["age"],generation=s["generation"])


def certificate(db, seq):
    utc,inputs,state = db.execute("SELECT utc,inputs,state FROM journal WHERE seq=?",(seq,)).fetchone()
    s = json.loads(state)
    prior = json.loads(db.execute("SELECT state FROM journal WHERE seq<? ORDER BY seq DESC LIMIT 1",(seq,)).fetchone()[0])
    sh = prior["shadow"]
    return dict(id=f'{s["id"]}/{seq}',utc=utc,parent_generation=prior["generation"],
                source=sh["origin"],age=s["age"],evidence=life.score(sh),experiment=sh,
                cost="four pairs, one lookup and one incremental mean per observed pair",
                consumer="light forecast and error monitor",failure="lag, occlusion or reversed gradient",
                retire="restore if fresh error worsens",change=sh["contract"]["op"]+" index for light increments")


def registry(home):
    with session(home) as (db,s):
        return [certificate(db,i) for i, in db.execute("SELECT seq FROM journal WHERE kind='activate'")]


def compare(home, other):
    with session(home) as (a,x), session(other) as (b,y):
        def stream(db):
            for row, in db.execute("SELECT frame FROM journal WHERE kind='tick' ORDER BY seq"):
                yield json.loads(row)
        first = next((r["age"] for r,t in zip(stream(a),stream(b)) if r!=t),None)
        return dict(ids=[x["id"],y["id"]],same_seed=True,ages=[x["age"],y["age"]],
                    first_different_common_frame=first,active=[x["active"],y["active"]],
                    memories=[x["memory"],y["memory"]])
