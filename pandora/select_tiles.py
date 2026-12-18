"""External finite local check. Receive no answer labels during recall."""
import json
from .seam_cases import cases
from .selective import LAB, SEEDS, worker


def check(arm):
    state = json.loads((LAB/f"{arm}.json").read_bytes())
    one = arm.split("-")[1][0]
    tests, wanted = [], []
    for n in (1,2,3):
        for row in cases(n):
            for side in (0,1):
                tests.append(dict(stream=[2*row["start"]+side,*row["observations"][1:]],
                                  cues=[one*i for i in range(n)]))
                wanted.append(row["answers"])
    actual = worker(state["gene"],saved=state,tiles=tests)
    misses = [dict(trial=t,expected=w,got=a) for t,w,a in zip(tests,wanted,actual,strict=True) if a!=w]
    return dict(cases=len(tests),queries=sum(map(len,wanted)),missed=len(misses),first=misses[:1])


if __name__=="__main__":
    print(json.dumps({arm:check(arm) for s in SEEDS for arm in (f"{s}-AB",f"{s}-BA")},indent=2))
