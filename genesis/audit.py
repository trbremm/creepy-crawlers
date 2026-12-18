"""Verify the frozen slice against raw WordNet offsets and saved evidence, no imports from the learner."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent


def check(archive):
    src = json.loads((HERE/"slice.json").read_bytes())
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == src["archive_sha256"]
    with zipfile.ZipFile(archive) as z:
        data = z.read("wordnet/data.noun")
    assert hashlib.sha256(data).hexdigest() == src["noun_sha256"]

    def audit(s):
        start = int(s["id"])
        line = data[start:data.index(b"\n",start)].decode("ascii")
        spec, definition = line.split("|",1)
        fields = spec.split()
        assert fields[:3] == [s["id"],"06","n"]
        assert s["lemma"] == fields[4] and definition.strip() == s["definition"]
        return " "+spec+" "

    parent = {}
    for family in src["families"]:
        ancestor = family["parent"]
        row = audit(ancestor)
        for m in family["members"]:
            assert " ~ "+m["id"]+" n 0000 " in row
            assert " @ "+ancestor["id"]+" n 0000 " in audit(m)
            parent[m["id"]] = ancestor["id"]
    assert len(parent)==24
    for seed in (11,29,47):
        result = json.loads(gzip.decompress((HERE/f"results/{seed}.json.gz").read_bytes()))
        manifest = result["manifest"]
        assert sorted(m["cue"] for m in manifest)==list(range(24))
        assert {m["node"]:m["parent"] for m in manifest}==parent
        assert len({m["site"] for m in manifest})==4
        for m in manifest:
            assert m["site"]==result["card"]["contacts"][m["cue"]]
            assert all((m["site"]==d["site"])==(m["parent"]==d["parent"]) for d in manifest)
        practiced = {m["cue"] for m in manifest if not m["exam"]}
        assert {result["exam"][i]["cue"] for i in result["schedule"]}==practiced
        assert sorted(result["schedule"])==list(range(32))
        for twin,w in result["worlds"].items():
            for i,event in enumerate(result["exam"]):
                m=next(m for m in manifest if m["cue"]==event["cue"])
                moves=(parent[m["node"]] in result["moving_A"]) == (twin=="A")
                expected=(event["start"]+event["direction"]*3*moves)%12
                assert w["truth"][i]==expected==w["arms"]["intact"]["exam"][i]["pick"]
                assert w["birth"][i]["pick"] is None
                for arm in ("exchange","sham"):
                    a,b=result["swap" if arm=="exchange" else arm]
                    edited=result["card"]["contacts"].copy()
                    edited[a],edited[b]=edited[b],edited[a]
                    assert w["arms"][arm]["contacts"]==edited
                    flip=arm=="exchange" and event["cue"] in (a,b)
                    assert w["arms"][arm]["exam"][i]["pick"]==(3-expected if flip else expected)
    print("24 explicit bidirectional WordNet links, growth addresses, schedules and twin interventions checked.")


if __name__=="__main__":
    check(Path(sys.argv[1]))
