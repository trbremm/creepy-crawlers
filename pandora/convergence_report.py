"""Audit held data, paired controls and link bills without importing the learner."""
import json
from pathlib import Path

LAB=Path(__file__).resolve().parents[1]/"ouroboros/convergence/paid"


def audit(folder=LAB):
    for group,seeds in (("development",(11,29,47)),("fresh",(101,103,107))):
        for arm in ("switch","quiet","quiet_hybrid"):
            reports=[]
            for seed in seeds:
                def load(kind):
                    return json.loads((folder/f"{seed}-{arm}-{kind}.json").read_bytes())
                row=load("trial")
                wave=load("wave")
                if (wave["gene"]["seed"]!=seed or wave["gene"]["mixed"]!={"receptor":arm,"projection":"spread"}
                        or "practice" in wave or row["links"]!=list(map(len,wave["links"]))):
                    raise ValueError("unmatched wave")
                for name in ("held","later","cut","held_links","insensitive"):
                    if name in row:
                        for index,n in enumerate((16,128)):
                            trials=n if name=="later" else 2*n
                            x=row[name][index]
                            if x["trials"]!=trials or x["returns"]!=trials*(index+2):
                                raise ValueError("unmatched trial count")
                if row["four"]["trials"]!=1024:
                    raise ValueError("incomplete longer test")
                reports.append(row)

            def whole(key,i):
                return sum(r[key][i]["whole"] for r in reports)
            def combined(key):
                return sum(whole(key,i) for i in range(2))
            yield dict(group=group,arm=arm,links=[sum(r["links"]) for r in reports],
                       two=whole("held",0),three=whole("held",1),
                       states=sum(v["pairs"] for r in reports for v in r["held"]),
                       events=sum(v["events"] for r in reports for v in r["held"]),
                       noops=sum(v["unchanged_hits"] for r in reports for v in r["held"]),
                       unchanged=sum(v["unchanged"] for r in reports for v in r["held"]),
                       cut=combined("cut"),
                       frozen=combined("held_links") if arm!="switch" else None,
                       insensitive=combined("insensitive") if arm!="switch" else None,
                       late=combined("later"),four=sum(r["four"]["whole"] for r in reports))


def long_audit(seed,arm):
    path=LAB.parent/"long"/f"{seed}-{arm}-report.json"
    d=json.loads(path.read_bytes())
    for arm_data in d.values():
        if [x["trials"] for x in arm_data["scores"]]!=[32,256,1928]:
            raise ValueError("bad length trial counts")
    return d


if __name__=="__main__":
    for record in audit():
        print(json.dumps(record))
