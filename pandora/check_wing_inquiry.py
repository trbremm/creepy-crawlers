"""Audit stored panel summaries independently from the search."""
import json
from statistics import mean
from .ink_duet import ROOT,unpack,spaces,play


def audit(restart=True):
    prior=None
    for study in ("inquiry","rest"):
        home=ROOT/"escher/ink"/study
        data=json.loads((home/"scores.json").read_bytes())
        plates=json.loads((home/"plates.json").read_bytes())
        if restart:
            assert play(11,"Comet",["tree"],11 if study=="rest" else 10)["tree"]==plates["tree"]
        for key,plate in plates.items():
            assert plate["snap"][:4]==plates["cut"]["snap"][:4]
            measures=data["Comet"]["11"][key]
            assert sum(bool(q.get("rest")) for q in plate["log"])==measures["rests"]
            for snap,frame in zip(plate["snap"],measures["frames"],strict=True):
                ink=unpack(snap["ink"],plate["w"],plate["h"])
                assert ink.sum()==frame["budget"]
                assert [spaces(ink,k) for k in (2,3,4)]==frame["cells"]
        for key in plates:
            rows=[r[key] for s in data.values() for r in s.values()]
            assert len(rows)==6
            assert all(r["frames"][2]["budget"]==2*r["frames"][-1]["budget"] for r in rows)
            print(study,key,*(round(mean(a),2) for a in (
                [r["frames"][-1]["cells"][1] for r in rows],
                [v for r in rows for v in r["offsets"]],
                [r["frames"][-1]["missing"] for r in rows],
                [r["rests"] for r in rows])))
        if prior:
            for shape,seeds in data.items():
                for seed,arms in seeds.items():
                    assert arms["cut"]==prior[shape][seed]["cut"]
                    assert arms["clock"]["frames"][4]["cells"]==arms["clock"]["frames"][5]["cells"]
        prior=data


if __name__=="__main__":
    audit()
