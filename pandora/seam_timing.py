"""Shared-clock challenge. Same pictures, two return times."""
from pathlib import Path
import json
from .seam_school import session, batch, partition, score, dna, sizes, LAB


def challenge(seed):
    train,test = partition(seed)
    held = batch(test)
    packet = [dict(e,delay=i) for i in range(3) for e in held]
    def judge(state):
        replies=session(state["gene"],packet,state)["results"]
        groups = [replies[i:i+len(test)] for i in range(0,len(packet),len(test))]
        same = sum(a[1]==b[0] for a,b in zip(*groups[:2]))
        return dict(links=sizes(state),shared_tick_equal=same,
                    exams=[score(test,g) for g in groups])
    original=json.loads((LAB/f"state-{seed}.json").read_bytes())
    report=dict(original=judge(original),
                expected_equal=sum(e["answers"][0]==e["answers"][1] for e in test))
    assert report["original"]["shared_tick_equal"]==len(test)
    # The factory already permuted the examples. Half see one extra tick.
    mixed=[dict(e,delay=i%2) for i,e in enumerate(batch(train,True))]
    for switched in (False,True):
        pupil=session(dna.write(seed,switched),mixed)["saved"]
        report["switch" if switched else "silent"]=judge(pupil)
    return report


if __name__=="__main__":
    print(json.dumps({seed:challenge(seed) for seed in (11,29,47)},indent=2))
