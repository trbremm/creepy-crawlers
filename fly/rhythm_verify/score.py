import json,sys,collections
def ok_replay(rec, food, lo=8, hi=22):
    L=rec['levels'][lo:hi]
    good=sum((x>=.8) if food else (x<=.2) for x in L)
    return good/len(L)>=.9
def first_open(rec):
    for i,x in enumerate(rec['levels']):
        if x>=.8: return i+1
    return None
o=json.load(open(sys.argv[1])); conds={c['name']:c for c in json.load(open(sys.argv[2]))}
for v,cs in o.items():
    row=[]
    for c,rs in cs.items():
        food=conds[c].get('food',False)
        rp=sum(ok_replay(r,food) for r in rs)
        lv=sum(r['pass'] for r in rs) if 'pass' in rs[0] else None
        row.append(f"{c}:{rp}" + (f"/{lv}" if lv is not None else ""))
    print(v,' '.join(row))
