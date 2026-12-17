"""Keep contrast separate until the pen, versus share one motor from birth."""
import json
import random

from .escher_vision import DIR, SEEDS, bars, camera, dump, escher, session
from escher.strokes import pen, boundary, dice, mask, print_set, silhouette


def arm(seed,separate,frames,out,scramble=False):
    gene=(escher.contrast if separate else escher.retina)(seed)
    board=escher.grow(gene)
    practice=[]
    for bank in range(3):
        for p,a in bars(900+seed+(bank==0),1800,edge=bank!=0,reverse=bank==2):
            practice.append((p,a+4*bank if a and separate else a))
    random.Random(seed).shuffle(practice)
    if scramble:
        rng=random.Random(seed+8100)
        groups=[[a for _,a in practice if pen(a)==k] for k in range(5)]
        for group in groups:
            rng.shuffle(group)
        practice=[(p,groups[pen(a)].pop()) for p,a in practice]
    tests=[list(bars(2121,600,True,k!=0,k==2)) for k in range(3)]
    inputs=[p for trial in tests for p,_ in trial]
    trained,=session(board,[dict(lessons=practice,probes=inputs)])
    # Fresh process reads the frozen school. Convert motor numbers only after competition.
    checkpoint=dict(gene=gene,state=trained["state"])
    if seed==11 and not scramble:
        file=out/("separate.json" if separate else "shared.json")
        dump(file,checkpoint)
        checkpoint=json.loads(file.read_bytes())
    views=[silhouette(frames[i]) for i in [1,3]]
    live,=session(escher.grow(checkpoint["gene"]),[dict(saved=checkpoint["state"],probes=inputs,
        frames=views+(frames if seed==11 and separate and not scramble else []))])
    assert live["state"]==trained["state"] and live["tests"]==trained["tests"]
    actions=list(map(pen,live["tests"]))
    drawings=[list(map(pen,d)) for d in live["drawings"]]
    if seed==11 and separate and not scramble:
        target=out/"contrast"
        target.mkdir(exist_ok=True)
        print_set(target,[f"{s}{i}" for s in ("fish","pillbug") for i in range(3)],drawings[2:])
        from escher.strokes import svg,plate
        for name,d in zip(("fish","pillbug"),drawings[:2]):
            (target/(name+"-rim.svg")).write_text(svg(240,120,plate(d)),newline="\n")
    scores=[sum(actions[600*k+i]==a for i,(_,a) in enumerate(test)) for k,test in enumerate(tests)]
    assert [a for _,a in tests[1]]==[a for _,a in tests[2]]
    return dict(bars=scores[0],normal=scores[1],reverse=scores[2],restart=True,
                both=sum(actions[i+600]==actions[i+1200]==a!=0 for i,(_,a) in enumerate(tests[1])),
                lines=sum(a!=0 for _,a in tests[1]),
                rim=[dice(boundary(f),mask(d)) for f,d in zip(views,drawings[:2])])


def run(out):
    frames=list(map(camera,sorted((DIR/"retinas").glob("*.pgm"))))
    rows=[]
    for seed in SEEDS:
        row=dict(seed=seed,shared=arm(seed,False,frames,out),separate=arm(seed,True,frames,out))
        row["scrambled"]=arm(seed,True,frames,out,scramble=True)
        print(row,flush=True)
        rows.append(row)
    dump(out/"contrast.json",rows)
    return rows


if __name__=="__main__":
    run(DIR/"drawings")
