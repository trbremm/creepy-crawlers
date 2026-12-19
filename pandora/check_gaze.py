"""Verify physical traces. Same eye action with crossed views must lose its use."""
from .gaze import SEEDS, load


def main():
    for seed in SEEDS:
        *_,pilot=load(f"gaze-{seed}")["runs"]
        rows=load(f"roving-{seed}")["rows"]
        assert all(r["events"][0]["index"]==i for i,r in enumerate(pilot["trials"][:-1:8]))
        for ix in range(0,len(rows),5):
            direct,paired,swap,short,tip=rows[ix:ix+5]
            assert [r["exact"] for r in rows[ix:ix+5]]==[True,True,False,False,False]
            def where(row,kind):
                return [e["index"] for e in row["events"] if e["kind"]==kind]
            scene=paired["scene"]
            both=sorted([scene["dry"],scene["alarm"]])
            assert where(direct,"look")==[scene["dry"]]
            assert where(paired,"look")==where(swap,"look")==both
            assert where(paired,"retry")==[scene["dry"]]
            assert where(swap,"retry")==[scene["alarm"]]
            assert where(tip,"look")==[]
            assert direct["left"]==1 and paired["left"]==0
            for row in rows[ix:ix+5]:
                before=[0]*432
                for e in row["events"]:
                    if e["kind"]=="look":
                        assert e["paper"]==before
                    before=e["paper"]
                assert (before==pilot["reference"])==row["exact"]
            assert paired["moves"]==pilot["moves"]
        print(seed,"six timely fixations, six two-look repairs, all paired controls diverge")


if __name__=="__main__":
    main()
