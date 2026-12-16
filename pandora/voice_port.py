"""Stage a non-driving checkpoint transition. Activation requires exclusive hardware access."""
import json
from pathlib import Path
from shutil import copyfile
from tempfile import NamedTemporaryFile
from mendel.voice import grow as develop, write
from .bolt_catalogue import branch
from .prism_ir import packet
from .roam import digest, load, read_state, reconnect, write_state
from .seam_births import worker
from .voice_memory import equipped
from .yang import HOME, CUT, identity, resolve


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def upgrade(name, core, board, old):
    require("voice" not in old, "Already equipped")
    new = develop(write(name))
    require({k:v for k,v in new.items() if k != "voice"} == board, "Different founder")
    with worker("voice_"+name) as run:
        blank = run(new, None, [])["state"]["voice"]
    require(all(not any(a) for a in blank.values()), "Nonempty organ")
    state = dict(old, voice=blank)
    new_core, new = equipped(name, state)
    cut = CUT if name == "yang" else {}
    samples = [packet(i/10, [0,0]) for i in range(24)]
    for i, sample in enumerate(samples[1:]):
        sample["ports"].update(message=[i%8], applied_ir=[(i+2)%8,1,1,0,0])
    with worker(core) as run:
        control = run(board, reconnect(old), samples[:1], **cut)
    with worker(new_core) as run:
        require(run(new, state, [])["state"] == state, "Changed at load")
        silent = run(new, reconnect(state), samples[:1], **cut)
        silent["state"].pop("voice")
        silent["rows"][0].pop("voice")
        require(silent == control, "Changed silent response")
        whole = run(new, reconnect(state), samples, **cut)
        first = run(new, reconnect(state), samples[:12], **cut)
    with worker(new_core) as run:
        end = run(new, first["state"], samples[12:], **cut)
    require(whole["state"] == end["state"] and whole["rows"] == first["rows"]+end["rows"],
            "Restart diverged")
    require(any(end["state"]["voice"]["load"]) and any(any(r["voice"]) for r in end["rows"]),
            "Inactive voice")
    return new, state


def grow(request, out, *, base=None, home=HOME):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    core, board, parent, folder = branch("spark", base)
    path = sorted(folder.parent.glob("session-*/window-01.json"))[-1]
    spark = read_state(path, board)
    require(spark["checksum"] == parent["checksum"], "Spark changed")
    new, state = upgrade("spark", core, board, spark["state"])
    after = write_state(out/"spark.json", new, state, spark["checksum"])
    require(read_state(out/"spark.json", new) == after, "Spark serialization")
    previous = load(home/"memory.json")
    core, board = resolve(previous, previous["body"])
    new, state = upgrade("yang", core, board, previous["state"])
    doc = dict(body=previous["body"], version=identity(new), parent=previous["checksum"], state=state)
    doc["checksum"] = digest(doc)
    (out/"yang.json").write_text(json.dumps(doc, allow_nan=False))
    resolve(load(out/"yang.json"), previous["body"])
    receipt = dict(request=request, operation="pandora/voice_port.py", motors=False,
                   checks=["raw state", "silent tick", "strain", "12+12 restart"],
                   spark=after["checksum"], yang=doc["checksum"], session=folder.name)
    (out/"receipt.json").write_text(json.dumps(receipt, indent=2))
    return receipt


def replace(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    Path(tmp.name).replace(path)


def activate(out, *, base=None, home=HOME):
    """Call only with the controller stopped. Preserve originals before either write."""
    out = Path(out)
    receipt = load(out/"receipt.json")
    _, board, parent, folder = branch("spark", base)
    old = read_state(sorted(folder.parent.glob("session-*/window-01.json"))[-1], board)
    path, prev = home/"memory.json", home/"previous.json"
    original = path.read_bytes()
    yang = json.loads(original)
    resolve(yang, yang["body"])
    require(folder.name == receipt["session"] and parent["checksum"] == old["checksum"],
            "Spark moved")
    for name, before in (("spark",old), ("yang",yang)):
        staged = load(out/(name+".json"))
        require(staged["checksum"] == receipt[name] and staged["parent"] == before["checksum"],
                "Stale transition")
        _, new = equipped(name, staged["state"])
        if name == "spark":
            read_state(out/"spark.json", new)
        else:
            resolve(staged, yang["body"])
        copied = staged["state"].copy()
        blank = copied.pop("voice")
        require(copied == before["state"] and all(not any(a) for a in blank.values()),
                "Changed inherited memory")
    backup = out/"originals"
    backup.mkdir()
    for source in (path, prev, *folder.parent.glob("session-*/window-01.json")):
        if source.exists():
            dest = backup/(source.parent.name+"-"+source.name)
            copyfile(source, dest)
            require(dest.read_bytes() == source.read_bytes(), "Backup failed")
    require(path.read_bytes() == original and branch("spark",base)[3] == folder, "Concurrent run")
    folder.mkdir()
    target = folder/"window-01.json"
    try:
        replace(target, (out/"spark.json").read_bytes())
        require(branch("spark",base)[2]["checksum"] == receipt["spark"], "Spark reload")
        replace(prev, original)
        replace(path, (out/"yang.json").read_bytes())
    except Exception:
        target.unlink(missing_ok=True)
        folder.rmdir()
        saved = backup/(home.name+"-"+prev.name)
        if saved.exists():
            replace(prev, saved.read_bytes())
        else:
            prev.unlink(missing_ok=True)
        raise
    resolve(load(path), yang["body"])
    return receipt


def replay(out):
    """Hold the real input sequence fixed, including self-copy, and disconnect only ears."""
    from sphero.partner_link import colors
    from sphero.prism_ir import encode
    out = Path(out)
    header, *frames = [json.loads(line) for line in (out/"bench.jsonl").read_text().splitlines()]
    result = {}
    for key, name in (("yin", "spark"), ("yang", "yang")):
        doc = load(out/(name+".json"))
        require(doc["checksum"] == header[name], "Wrong reference")
        state = reconnect(doc["state"])
        core, board = equipped(name, state)
        rows = [r for r in frames if r["key"] == key]
        samples = [r["sample"] for r in rows]
        with worker(core) as run:
            live, deaf = [run(board, state, samples, deaf=d, eye=name=="yang")["rows"]
                          for d in (False, True)]
        require(rows and [r["voice"] for r in rows] == [r["voice"] for r in live],
                "Bench replay mismatch")
        pairs = [(a["actions"], b["actions"]) for a,b in zip(live, deaf)]
        def tx(actions):
            fields = encode(actions["ir"])
            return fields if any(fields[1:]) else None
        require(all(tx(a)==r["action"]["tx"] and list(colors(key,a))==r["action"]["rgb"]
                    for (a,b),r in zip(pairs,rows)), "Bench output mismatch")
        result[name] = dict(ticks=len(rows),
                            changed_led=sum(colors(key,a)!=colors(key,b) for a,b in pairs),
                            changed_tx=sum(tx(a)!=tx(b) for a,b in pairs),
                            changed_symbol=sum((tx(a) or [None])[0]!=(tx(b) or [None])[0]
                                               for a,b in pairs))
    return result
