"""Read the saved replay without loading the models."""
from itertools import combinations
import json
from pathlib import Path
import sys
import numpy as np

path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("hive_inject.json")
rows = json.loads(path.read_text())
for c in rows[:8]:
    print(c["row"],"pilots" if c["show"] else "activity",c["meals"],c["totals"],
          {m:np.round(v,4).tolist() for m,v in c["margins"].items()})
fresh = rows[8:]
n = len(fresh)
values = np.array([c["meals"] for c in fresh])/64 - [0,.05]
target = values[:,1]>values[:,0]
pairs = [(i,j) for i,j in combinations(range(n),2)
         if target[i]!=target[j] and fresh[i]["first"]==fresh[j]["first"]]
print(n,"parents",target.sum(),"favor repair",len(pairs),"matched pairs",
      len(set(i for pair in pairs for i in pair)),"distinct parents")
print("always keep / repair",values.mean(0))
for m in ("off","on","reverse","pilot"):
    action = np.array([c["repair"][m] for c in fresh])
    ok = action==target
    strong = ok if m=="pilot" else np.array([
        all((v>0)==target[i] for v in c["margins"][m]) for i,c in enumerate(fresh)])
    print(m,"repair",action.sum(),"correct",ok.sum(),"net",
          np.where(action,values[:,1],values[:,0]).mean()-.15*(m=="pilot"),
          "pairs correct/reversed/robust",sum(ok[i] and ok[j] for i,j in pairs),
          sum(not ok[i] and not ok[j] for i,j in pairs),sum(strong[i] and strong[j] for i,j in pairs))
    if m!="pilot":
        print("order agreement",sum((a>0)==(b>0) for a,b in (c["margins"][m] for c in fresh)),
              "changed vs bypass",sum(c["repair"][m]!=c["repair"]["off"] for c in fresh))

# Descriptive only. Pairs can share parents.
for m in ("off","on","reverse"):
    margin = np.array([np.mean(c["margins"][m]) for c in fresh])
    ranked = sum((margin[i]-margin[j])*(1 if target[i] else -1)>0 for i,j in pairs)
    print(m,"margin range",margin.min(),margin.max(),"correct pair ordering",ranked)
