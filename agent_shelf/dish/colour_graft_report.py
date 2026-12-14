"""Read saved four-colour logits without loading the model."""
import json
import sys
from pathlib import Path
from statistics import mean

data = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else
                       Path(__file__).with_name("colour_qa.json")).read_text())
base = data["base"]
truth = [p for o,p in data["worlds"]]


def choice(scores):
    return [row.index(max(row)) for row in scores]


good = [choice(x)==p for x,p in zip(base,truth)]
print("Baseline pairs",sum(good),"/",len(good))
print("kind depth slot | both/all | eligible: both target other total | mean shifts target other | both per order")
groups = {}
for t in data["tests"]:
    s = t["slot"]
    group = groups.setdefault((t["kind"], t["depth"],s), [])
    for i,(j,logits) in enumerate(zip(t["donor"], t["logits"])):
        old,new = truth[i][s],truth[j][s]
        correct = [a==b for a,b in zip(choice(logits),truth[j])]
        def shift(q):
            a,b = logits[q],base[i][q]
            return (a[new]-a[old])-(b[new]-b[old])
        group.append((all(correct),correct[s],correct[1-s],good[i] and good[j],
                      shift(s),shift(1-s),data["worlds"][i][0]))

for key,rows in groups.items():
    ok = [r for r in rows if r[3]]
    print(*key, "|",sum(r[0] for r in rows),len(rows),"|",
          *(sum(r[k] for r in ok) for k in range(4)), "|",
          *(round(mean(r[k] for r in ok),2) if ok else "-" for k in (4,5)), "|",
          *(sum(r[0] for r in ok if r[6]==o) for o in (0,1)))


if len(sys.argv)>2:
    i = int(sys.argv[2])
    def answers(logits):
        return " ".join(data["colours"][c] for c in choice(logits))
    print(*data["prompts"][2*i:2*i+2],sep="\n")
    print("original", answers(base[i]))
    for t in data["tests"]:
        j = t["donor"][i]
        print(t["kind"], t["depth"], t["slot"], "edit", answers(base[j]),
              "graft", answers(t["logits"][i]), "eligible", good[i] and good[j])
