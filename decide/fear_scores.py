"""Report paired effects of changing baseline and response with rest held plain."""
import json
from pathlib import Path
import sys
import numpy as np
from transplant_scores import summarize

LABELS = {"flee":"baseline","rest":"response","flee_minus_rest":"baseline_minus_response"}


def analyze(folder):
    data = json.loads((folder/"scores.json").read_text())
    assert data["roles"]==["baseline","response"] and data["rest"]=="plain"
    summary = summarize(data)
    for result in summary.values():
        result["effects"] = {LABELS.get(k,k):v for k,v in result["effects"].items()}
    counts = np.stack([np.load(folder/f"limits{b}.npz")["counts"] for b in (1,2)])
    ticks,low,high,above = counts.sum(axis=(0,3))
    summary["limits"] = dict(ticks=ticks.tolist(),low=low.tolist(),high=high.tolist(),
                             saturated=((low+high)/ticks).tolist(),above_half=(above/ticks).tolist())
    return summary


if __name__=="__main__":
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/"results/attention_gates/fear_cross"
    summary = analyze(folder)
    (folder/"summary.json").write_text(json.dumps(summary,indent=1))
    for k,s in summary.items():
        if k=="limits":
            print(s)
            continue
        print(k,np.round(s["means"],3),s["totals"])
        for name,e in s["effects"].items():
            if k in ("eaten","caught","starved","points") or name in ("baseline","response"):
                print(name,np.round([e["mean"],*e["interval"],*e["by_body"]],3))
