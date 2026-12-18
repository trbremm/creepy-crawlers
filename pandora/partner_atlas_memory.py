"""Fork the two existing private histories without changing either active checkpoint."""
from .bolt_catalogue import branch
from .partner_atlas import mendel, replay
from .roam import digest, load, reconnect, save
from .yang import HOME, resolve


def read(path, name):
    doc = load(path)
    checksum = doc.pop("checksum")
    if (checksum != digest(doc) or doc["core"] != "partner_atlas"
            or doc["genome"] != mendel.write(name) or "motionAtlas" not in doc["state"]):
        raise ValueError("Invalid partner memory")
    return mendel.grow(doc["genome"]), doc["state"]


def stage(folder):
    core, board, yin, _ = branch("spark")
    yang = load(HOME/"memory.json")
    other, second = resolve(yang, yang["body"])
    folder.mkdir(exist_ok=False)
    for name, old, original, state, checksum in (
            ("spark",core,board,yin["state"],yin["checksum"]),
            ("yang",other,second,reconnect(yang["state"]),yang["checksum"])):
        if old != "voice_"+name:
            raise ValueError("Expected a voice-equipped parent")
        genome = mendel.write(name)
        child = mendel.grow(genome)
        initial = replay("partner_atlas", child, [], state)["state"]
        file = folder/("yin.json" if name == "spark" else "yang.json")
        doc = dict(core="partner_atlas", genome=genome, parent=checksum, state=initial)
        save(file, dict(doc, checksum=digest(doc)))
        restored, memory = read(file, name)
        sample = [dict(t=0, light=0, velocity=[0,0], ports=dict(velocity=[0,0], applied_roll=[0,0]))]
        result = replay("partner_atlas", restored, sample, memory)
        result["rows"][0].pop("atlas")
        result["state"].pop("motionAtlas")
        if result != replay(old, original, sample, state):
            raise ValueError(name+" failed inherited state check")
        print(file.name, "verified")


if __name__ == "__main__":
    stage(next(HOME/f"partner-atlas-{i:02}" for i in range(1,1000)
               if not (HOME/f"partner-atlas-{i:02}").exists()))
