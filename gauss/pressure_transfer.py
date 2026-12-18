"""Frozen comparison at common and unfamiliar delays."""
import json
from pandora.pressure_duet import ROOT, SEEDS, cases, task, offline, summary


def retime(rows, gap):
    return [dict(w, **{k:[w[k][0],dict(w[k][1],time=gap)] for k in ("first","second")})
            for w in rows]


def audit():
    root = ROOT/"gauss/pressure-value"
    panel = cases(364903,160)
    results = {}
    for seed in SEEDS:
        live,poor = [json.loads((root/f"{name}-{seed}.json").read_bytes())
                     for name in ("pupil","poor")]
        assert live["gene"] == poor["gene"]
        # The two learned state files carry no other decision variables at exam.
        jobs = [task(retime(panel,gap),saved=learner["state"])
                for gap in (8,7,9,11) for learner in (live,poor)]
        # Exactly identical first exposure. Exchange only the late strength
        # of the purchased return, with signs, inlets and total dose matched
        # across the panel. Keep both versions even on a failed purchase.
        twins = []
        for w in panel:
            if w["ambiguous"]:
                first,last = w["second"]
                for level in (.22,1.65):
                    late = dict(last,amplitude=level if last["amplitude"]>0 else -level)
                    twins.append(dict(w,second=[first,late]))
        jobs.extend([task(twins,saved=live["state"]),
                     task(twins,saved=live["state"],cut=dict(replay=True))])
        # A common gain preserves the relationship while moving both levels.
        for gain in (.7,1.3):
            scaled = [{k:[dict(x,amplitude=x["amplitude"]*gain) for x in w[k]]
                       for k in ("first","second")} for w in panel]
            jobs.append(task(scaled,saved=live["state"]))
        *outcomes,fresh,stale,low,high = offline(live["gene"],jobs)
        results[seed] = [dict(gap=gap,school=school,**summary(panel,r["rows"]))
                         for gap,school,r in zip((8,8,7,7,9,9,11,11),("live","poor")*4,
                                                 outcomes,strict=True)]
        for tag,r in (("fresh",fresh),("stale",stale)):
            pairs = list(zip(r["rows"][::2],r["rows"][1::2]))
            if not all(a["trace"][0]==b["trace"][0] for a,b in pairs):
                raise ValueError("First decision differs before intervention")
            results[seed].append(dict(condition=tag,pairs=len(pairs),
                                      purchases=sum(a["bought"] for a,b in pairs),
                                      flips=sum(a["report"]!=b["report"] for a,b in pairs)))
        for gain,r in ((.7,low),(1.3,high)):
            results[seed].append(dict(gain=gain,**summary(panel,r["rows"])))
    return results


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
