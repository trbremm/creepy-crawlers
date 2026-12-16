"""Audit guild parentage and shared panels. Optional full regeneration of fresh twins."""
from pathlib import Path
import sys
import json

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from mendel.guilds import validate
home=root/"frankenbolt-horizon"
folder=home/"guilds"


def load(name):
    return json.loads((folder/(name+".json")).read_bytes())


if "--twins" in sys.argv:
    from pandora.designer import physical
    data=physical(list(range(12401,12413)),3)
    assert data.tolist()==json.loads((home/"guild-worlds.json").read_bytes())

for i in range(8):
    for arm,records in load("line-"+str(i)).items():
        for t,g in enumerate(records):
            assert all(len(set(map(tuple,path)))==6 for path in g["common"]+g["sets"])
            for role,genomes in g["genomes"].items():
                s=g["selection"][role]
                assert sorted(s["credited"])==list(range(16))
                assert s["rank"]==sorted(range(16),key=lambda j:s["loss"][s["credited"][j]])
                for j,genome in enumerate(genomes):
                    validate(role,genome)
                    if not t:
                        continue
                    prev=records[t-1]
                    parents=g["parents"][role][j]
                    rank=prev["selection"][role]["rank"]
                    pool=prev["genomes"][role]
                    if j<2:
                        assert parents==[rank[j]] and genome==pool[rank[j]]
                    else:
                        a,b,k=parents
                        assert a!=b and a in rank[:6] and b in rank[:6]
                        assert all(x==k or v in (pool[a][x],pool[b][x]) for x,v in genome.items())
        assert load("frozen")[arm][i]==[records[-1]["genomes"][r][records[-1]["selection"][r]["rank"][0]]
                                         for r in ("explorer","judge")]

for task,results in load("results").items():
    print(task)
    for name,r in results.items():
        print(name,*[round(r[k]*1000,4) for k in ("loss","best","gap")],r["wins"],r["ties"])

# Post-test cross of proposal and ranking rules. Never used for selection.
from mendel.guilds import propose, choose, FLAT, EVEN
import numpy as np
groups=load("frozen")
fresh=np.array(json.loads((home/"guild-worlds.json").read_bytes()))
matrix=np.zeros((8,3,3))
for line in range(8):
    a,b=groups["independent"][line]
    c,d=groups["together"][line]
    for i,world in enumerate(fresh):
        exam=np.delete(fresh,i,axis=0)[...,:2].mean(axis=(0,3))
        for draw in range(16):
            for r,e in enumerate((FLAT,a,c)):
                path=propose(e,world,910000+line*10000+i*100+draw)
                for col,j in enumerate((EVEN,b,d)):
                    best=choose(j,[world[p] for p in path])
                    matrix[line,r,col]+=exam[path[best]]*30/(16*len(fresh))
print("Rows uniform, independent, together. Columns even, independent, together.")
print(matrix.mean(axis=0))
for i,k in enumerate(("uniform","independent","together")):
    np.testing.assert_allclose(matrix[:,i,i],np.array(load("results")["fresh"][k]["lines"])*1000)
print("independent beats uniform in",sum(matrix[:,1,1]<matrix[:,0,0]),"lines")
