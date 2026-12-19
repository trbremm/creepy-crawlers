"""Pair ambiguous contact streams, exchange the dry press, cut the eye."""
from .ink_eye import SEEDS, HOME, save, load, team, session, ink_eye, pictures
from .eye_plate import frames


def verify(row):
    remaining=row["scene"]["budget"]
    for e in row["events"]:
        remaining-=row["scene"]["price"] if e["kind"]=="look" else 1
        assert remaining==e["left"]>=0
    assert remaining==row["left"]
    frames(row)


def signals(row):
    return [(e["m"],e["contact"],e["glimpse"]) for e in row["events"] if "action" in e]


def main():
    cases={}
    for seed in SEEDS:
        rough=load(f"eye-{seed}")
        clear=load(f"focus-{seed}")
        target=load(f"piece-{seed}")["test"]["paper"]
        rows=rough["rows"]
        for r in rows+clear["rows"]:
            verify(r)
        assert rows[-1]["paper"]==target and rows[-1]["counts"]==[14,0,0,0]
        assert [sum(r["error"]==0 for r in rows[i:-1:7]) for i in range(7)]==[3,0,0,0,0,0,0]
        for i,row in enumerate(clear["rows"]):
            assert row["exact"]==(row["paper"]==target)==(i not in (4,5,6))
        assert signals(rows[21])==signals(clear["rows"][3])
        first=clear["rows"][0]
        scene=first["scene"]
        base=dict(goal=pictures()[1],hand=load(f"piece-{seed}")["school"]["state"],
                  saved=rough["state"],eyes=team(seed),focus=clear["focus"])
        jobs=[dict(base,scene=s) for s in (
              scene,dict(scene,dry=5,alarm=14,fault=2),
              dict(scene,mode="sham"),dict(scene,mode="cut"),
              dict(scene,fault=3))]
        live,swap,fake,cut,deceived=session(ink_eye.grow(clear["gene"]),jobs)
        for r in [live,swap,fake,cut,deceived]:
            verify(r)
        assert live["events"]==first["events"]
        assert signals(live)==signals(swap)==signals(fake)==signals(cut)
        assert live["paper"]==swap["paper"]==target
        assert fake["paper"]!=target and cut["paper"]!=target
        assert [e["m"] for e in live["events"] if e["kind"]=="look"]==[
            e["m"] for e in swap["events"] if e["kind"]=="look"]
        print(seed,[(r["left"],[e["m"]["i"] for e in r["events"] if e["kind"]=="retry"],
                    r["paper"]==target) for r in (live,swap,fake,cut,deceived)],flush=True)
        cases[seed]=[live,swap,fake,cut,deceived]
    save(HOME/"eye-pairs.json",cases)


if __name__=="__main__":
    main()
