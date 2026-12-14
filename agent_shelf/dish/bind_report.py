"""Audit saved bindings independently of the training process."""
import json
from pathlib import Path
from collections import Counter

root = Path(__file__).parent
def read(name):
    return json.loads((root/name).read_text())

for seed in (11,29,47):
    for folder,prefix in [("bind107",""),("bind107mix","original"),("bind107mix","mixed")]:
        rows = read(f"{folder}/{prefix}{seed}.json")
        print(seed,folder,prefix,len(rows),
              "all values",sum(r["read"]==r["values"] for r in rows),
              "all addresses",sum(r["found"]==r["addresses"] for r in rows),
              "all four fixed/shuffled/swapped",*[sum(r[key]==r["values"] for r in rows)
                                                  for key in ("fixed","shuffled","swapped")],
              "judge agrees with supplied slots",sum(a*b>0 for r in rows for a,b in zip(r["votes"],r["ideal"])))
        assert all(len(set(r["addresses"]))==4 for r in rows)
        if prefix=="mixed":
            baseline = read(f"{folder}/original{seed}.json")
            assert all(a["text"]==b["text"] and a["values"]==b["values"] for a,b in zip(rows,baseline))
            assert all(r["read"]==r["values"] and r["found"]==r["addresses"] for r in rows)
        elif not prefix:
            assert all(r["read"]==r["values"] and r["found"]==r["addresses"] for r in rows if r["group"]!="transpose")
            for base,edit in zip(rows[::7],rows[5::7]):
                assert [i for i in range(4) if base["read"][i]!=edit["read"][i]]==[0]
                assert base["votes"][1]*edit["votes"][1]>0
            print("food flips",sum(a["votes"][0]*b["votes"][0]<0 for a,b in zip(rows[::7],rows[5::7])))

rows = read("bind107/live.json")
assert all(r["address_ok"] and r["live"]==r["values"] for r in rows)
for key in ("decision","margin","top"):
    print(key,sum((r[key][i]==(" keep" if y>0 else " repair") if key=="top" else r[key][i]*y>0)
                  for r in rows for i,y in enumerate(r["ideal"])), "of 10")
