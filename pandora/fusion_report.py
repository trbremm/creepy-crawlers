"""Audit the recorded stage gate without dispatching a body or an evaluator into tissue."""
from statistics import mean
import json
from .fusion_memory import ROOT, SEEDS


def read(name):
    return json.loads((ROOT/"fusion"/(name+".json")).read_bytes())


def report(seeds):
    cases = [read(f"memory/protected{i}") for i in seeds]
    open_cases = [read(f"memory/open{i}") for i in seeds]
    reports = [x["report"] for x in cases]
    checks = {
        "prior": all(p["hits"] == p["total"] for x in cases for p in x["prior"]),
        "parents": all(r["parents"]["hits"] == 16 for r in reports),
        "new": all(x["naive"]["hits"] == 0 and x["report"]["newPort"]["hits"] == 8 for x in cases),
        "donor": all(r["opposite"]["hits"] == 24 and r["opposite"]["answers"] ==
                     [-a for a in r["intact"]["answers"]] for r in reports),
        "causal": all(not r["blank"]["hits"] and not any(c["hits"] for c in r["cuts"])
                      and not r["address"]["directed"] for r in reports),
        "retained": all(all(x["unchanged"]) for x in cases),
        "transfer": all(max(r["temporal"][0]["per"]) < 1 for r in reports),
        "jitter": all(x["hits"] == 24 for r in reports for pair in r["jitter"] for x in pair),
        "overlap": all(all(row) for r in reports for row in r["gaps"].values())
    }
    return dict(seeds=seeds, checks=checks, advance=all(checks.values()),
        oldError=mean(mean(x["before"]) for x in cases),
        protectedError=mean(r["temporal"][0]["total"] for r in reports),
        openError=mean(x["report"]["temporal"][0]["total"] for x in open_cases),
        openEmpty=sum(n==0 for x in open_cases for n in x["report"]["active"]),
        jitter=[[r["jitter"][i][0]["hits"] for r in reports] for i in (0,1)],
        gaps={k:sum(sum(r["gaps"][k]) for r in reports) for k in reports[0]["gaps"]})


def extra():
    cases=[read(f"challenge/{i}") for i in SEEDS[3:]]
    for gap in cases[0]["arrivals"]:
        print(gap,{key:sum(c["arrivals"][gap][key] for c in cases)
                   for key in ("count","paired","raw","opposing","rawOpposing")})
    for arm in cases[0]["comparison"]:
        rows=[c["comparison"][arm] for c in cases]
        print(arm,round(mean(r["error"] for r in rows),5),
              round(mean(sum(r["links"]) for r in rows),1))


if __name__ == "__main__":
    for seeds in (SEEDS[:3], SEEDS[3:]):
        print(json.dumps(report(seeds), indent=2))
    extra()
