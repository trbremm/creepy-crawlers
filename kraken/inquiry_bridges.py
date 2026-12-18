"""Rank relative sensors on the same independent survey."""
from inquiry_design import margin, a, b, folder, json
from itertools import combinations
out=[]
for targets in combinations(range(8),4):
    sensors=sorted(set(range(8))-set(targets))
    for early in combinations(sensors,2):
        u,v=sorted(set(sensors)-set(early))
        for i,j in [early,early[::-1]]:
            ports=early+(u,i,v,j)
            cross,predicted=zip(*(margin(x,y,targets,ports) for x,y in ((a,b),(b,a))))
            out.append(dict(targets=targets,ports=ports,cross=cross,predicted=predicted))
out.sort(key=lambda r:-min(*r['predicted'],*r['cross']))
(folder/'bridges.json').write_text(json.dumps(out,indent=2)+'\n')
for r in out[:3]:print(r)
