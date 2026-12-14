"""Exercise the three pinned public surfaces after independent development."""
from itertools import product
import json
from .neighbours import exchange, measure, DREAM, SCAV, HERE
from .study import port
from .guest import use


def main():
    data = json.loads((HERE/"second.json").read_text())
    target = json.loads((HERE/"scientist.json").read_text())["tree"]
    # Reconstruct a missing veto from a teacher. These are our hypotheses.
    candidates = ["x", ["0001","x","y"], ["0001","y","z"], ["0001",["0001","x","z"],"y"]]
    rows = list(product(range(2),repeat=3))
    columns = [[port(g)(*r) for g in candidates] for r in rows]
    subjects = {}
    for case in ("odd","normal"):
        for member in ("K","M"):
            events = [t for t in data[case]["trace"] if t["id"] == member]
            word = "".join(str(t["wire"]) for t in events)
            for key in ("reply","y"):
                subjects[case+member+key] = [
                    dict(word=word,t=i+1,x=t["wire"],y=t[key]) for i,t in enumerate(events)]
    inferred, queries = exchange(subjects,columns,target)
    assert inferred["oddKy"] == inferred["oddMy"]
    assert inferred["oddKreply"] != inferred["oddMreply"]
    remaining = queries[-1][-1]
    checked = [i for i in remaining if all(port(candidates[i])(*r)==int(all(r)) for r in rows)]
    assert checked == [3]
    installed = candidates[checked[0]]
    use_again = use(port(json.loads(json.dumps(installed))))
    assert use_again["assisted"]["correct"] == 2
    # The existing pinned host writes 10 and performs eight indexed reads.
    # Treat those reads as *recorded* proposals for a seen -> unknown bit.
    help_log = measure()
    proposals = [[seen, answer, port(target)(answer,1,1)]
                 for seen,answer,_ in help_log["target_decision_steps"]]
    assert all(result==1-seen for seen,_,result in proposals)
    result = dict(dreamwalker=[DREAM,subjects,inferred],
                  scavenger=[SCAV,candidates,columns,queries,checked,installed,use_again],
                  symbiont=[help_log,proposals])
    print(queries, inferred)
    (HERE/"contact.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__ == "__main__":
    main()
