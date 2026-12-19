"""Learn a pressure response and duration on three readers, test three others."""
from .sketch import HOME, SEEDS, pictures, sketch, reader, run, save
from .sketch_plate import replay

AUDIT=(71,83,97)


def main():
    practice=list(map(reader,SEEDS))
    audit=list(map(reader,AUDIT))
    for seed in SEEDS:
        gene=sketch.space(seed)
        board=sketch.grow(gene)
        school=run(board,[dict(goals=pictures(),eyes=practice,practice=True)])[0]
        job=dict(goals=pictures(),eyes=audit,saved=school["state"])
        test,reverse=run(board,[job,dict(job,goals=pictures(.8))])
        assert run(sketch.grow(gene),[job])==[test]
        n=test["limit"]
        live=test["exam"]["live"]
        assert replay(school["trials"][test["k"]]["log"],n)==live["paper"]
        assert len(live["log"])==n+1
        assert all(not any(test["exam"][cut]["paper"]) for cut in ("blind","muteMotor","split"))
        dry=test["exam"]["dry"]
        assert all(m["move"]==dry["log"][0]["move"] for m in dry["log"][:-1])
        print("dry",dry["log"][-1]["vote"],"audit",test["votes"],flush=True)
        for case in (test,reverse):
            votes=[run_vote["log"][-1] for run_vote in case["all"]]
            print(seed,n,test["k"],[(t["first"],t["robust"]) for t in school["trials"]],
                  [(v["vote"],v["other"]) for v in votes],
                  sum(x==1 for row in case["drops"] for x in row),flush=True)
        save(HOME/f"space-{seed}.json",dict(gene=gene,school=school,test=test,reverse=reverse,
             audit=[eye["state"] for eye in audit]))


if __name__=="__main__":
    main()
