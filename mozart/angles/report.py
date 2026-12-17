"""Report sign agreement up to an independent flip per seed and axis."""
import json
from pathlib import Path
from statistics import mean

folder = Path(__file__).parent


def report(rows, path):
    def get(row, key):
        d = row["rows"][key]
        for field in path.split("."):
            d = d[field]
        return d

    def accuracy(d, i):
        return 50+50*d["contrast"][i]/2048

    own, other, shuffled, size, wins = [], [], [], [], []
    for row in rows:
        scores = []
        for i,key in enumerate(("B","C")):
            d = get(row,key)
            own.append(accuracy(d,i))
            other.append(accuracy(d,1-i))
            shuffled.append(accuracy(get(row,"shuffle"),i))
            size.append(d["mean_abs"])
            scores.append(own[-1] > max(other[-1],shuffled[-1],accuracy(get(row,"CB"[i]),i)))
        wins.append(all(scores))
    print(path, *[round(mean(a),2) for a in (own,other,shuffled)], sum(wins),
          "%.6g"%mean(size), [round(v,1) for v in own])
    return own


if __name__ == "__main__":
    print("arm own other shuffled clouds mean_abs own_by_cloud_B_C")
    for filename, paths in [("runs", ["regional","contact","halves","fixed"]),
                            ("angles", ["volume","direct"])]:
        rows = json.loads((folder/(filename+".json")).read_text())
        assert [r["seed"] for r in rows] == list(range(251,257))
        for path in paths:
            report(rows,path)
    print("degrees", [round(r["degrees"],2) for r in rows])
    for key in ("quiet16","evoked16","quiet48","evoked48"):
        live, cut = [report(rows,k+"."+key) for k in ("return","cut")]
        print("return wins / ties",sum(a>b for a,b in zip(live,cut)),
              sum(a==b for a,b in zip(live,cut)))
