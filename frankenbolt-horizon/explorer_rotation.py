"""Post-run address check. Replay every circular displacement of the same rest map."""
import json
from pathlib import Path
import sys
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from pandora.plastic_search import read,dna,Surface,choose,EVEN

if "--twins" in sys.argv:
    from pandora.designer import physical
    assert physical(list(range(13701,13713)),3).tolist()==read("explorer-worlds.json")

folder="plastic-search/"
cards=read(folder+"genome.json")["motion"]
traces=read(folder+"motion-material.json")
worlds=np.array(read("explorer-worlds.json"))
scores=np.zeros((7,8))
fraction=np.zeros_like(scores)
for n,(card,record) in enumerate(zip(cards,traces,strict=True)):
    board=dna.grow(card)
    surface=Surface(board)
    for k in range(7):
        surface.deform(np.roll(np.array(record["shapes"]["plastic"]).reshape(6,7),k,axis=1).ravel())
        losses=[]
        relative=[]
        for i,world in enumerate(worlds):
            held=np.delete(worlds,i,axis=0)[...,:2].mean(axis=(0,3))*30
            for draw in range(16):
                p=surface.panel(world,1600000+n*10000+i*100+draw)
                losses.append(held[p[choose(EVEN,[world[c] for c in p])]])
                relative.extend(col>=4 for row,col in p[1:])
        scores[k,n]=np.mean(losses)
        fraction[k,n]=np.mean(relative)
for i,name in enumerate(("plastic","shifted")):
    np.testing.assert_array_equal(scores[i],read(folder+"results.json")["motion"][name]["lines"])
print(scores.mean(axis=1),fraction.mean(axis=1))
result=dict(lines=scores.tolist(),relative=fraction.tolist())
path=root/"frankenbolt-horizon"/folder/"rotations.json"
if "--save" in sys.argv:
    path.write_text(json.dumps(result,indent=2))
else:
    assert result==json.loads(path.read_bytes())
