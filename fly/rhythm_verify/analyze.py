import json,sys,collections,glob
conds={c['name']:c for c in json.load(open(__import__('pathlib').Path(__file__).resolve().parent/'c_full.json'))}
def ok_replay(rec, food, lo=8, hi=22):
    L=rec['levels'][lo:hi]; return sum((x>=.8) if food else (x<=.2) for x in L)/len(L)>=.9
def settle(rec, food):
    # gaps after the switch until the gate state is right and stays right to the end
    L=rec['levels']; s=rec['switchAt']
    if s is None: return None
    bad=[i for i in range(s-1,len(L)) if ((L[i]>=.8) if food else (L[i]<=.2))==False]
    if food:
        # food: needs open; stays open after first sustained open
        k=next((i for i in range(s-1,len(L)) if all(x>=.8 for x in L[i:i+4])),None)
        return None if k is None else k-(s-1)+1
    return (max(bad)-(s-1)+2) if bad else 1
res={}
for f in sorted(glob.glob(sys.argv[1])):
    o=json.load(open(f))
    for v,cs in o.items():
        res[v]={}
        for c,rs in cs.items():
            food=conds[c].get('food',False)
            r=dict(n=len(rs),replay=sum(ok_replay(x,food) for x in rs))
            if 'pass' in rs[0]: r['live']=sum(x['pass'] for x in rs); r['safe']=sum(x['safe'] for x in rs)
            if conds[c].get('then'):
                d=[settle(x,food) for x in rs]; r['settle']=sorted(collections.Counter(map(str,d)).items())
            res[v][c]=r
json.dump(res,open(sys.argv[2],'w'),indent=1)
