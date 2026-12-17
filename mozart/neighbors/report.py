"""One-to-one scores. Neither the assignment nor polarity is sent back."""
import json
from statistics import mean
from pathlib import Path


def report(rows):
    for mode in ("mixed","exchange","random"):
        samples = [r["results"][mode] for r in rows]
        print(mode, "arm | mean weaker | abs corr | degrees | passing | by seed")
        for arm in samples[0]:
            data = [s[arm] for s in samples]
            weak = [v["weaker"] for v in data]
            print(arm, *[round(mean(d[k] for d in data),3)
                         for k in ("weaker","correlation","degrees")],
                  sum(w>65 for w in weak),[round(w,1) for w in weak])
        print("live beats both and clears 65",sum(s["live"]["weaker"] >
                max(65,s["cut"]["weaker"],s["shuffle"]["weaker"]) for s in samples))
        print("live follows persistence",sum(
            min(s["live"]["matrix"][i][i ^ int(mode=="exchange")] for i in range(2))>65
            for s in samples))


if __name__ == "__main__":
    report(json.loads(Path(__file__).with_name("neighbors.json").read_text()))
