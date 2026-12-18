"""Sparse long-distance check. No fitting."""
import json
import random
from .selective import LAB, history, worker


def stretch():
    stream,answers = history(random.Random(3191024),1024,True)
    distances = [1023, 0, 511, 2, 1024, 1022, 3, 101, 510, 1, 1023]
    results = {}
    for arm in ("AB","BA"):
        state = json.loads((LAB/f"11-{arm}.json").read_bytes())
        cues = [arm[1]*(d//2)+arm[0]*(d%2) for d in distances]
        out = worker(state["gene"],saved=state,episode=dict(stream=stream,cues=cues))
        expected = [answers[d] if d<len(answers) else [None]*3 for d in distances]
        results[arm] = dict(back=distances,expected=expected,actual=out["answers"],
                            tiles=len(out["saved"]["tiles"]),reader_same=out["saved"]["reader"]==state["reader"])
    return results


if __name__=="__main__":
    print(json.dumps(stretch(),indent=2))
