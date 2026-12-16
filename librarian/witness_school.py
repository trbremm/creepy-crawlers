"""A teacher runs both actions. A pupil sees two post-action bits."""
from .grow import HERE, binary, save
from .probe import child
from .value import Shelf, territory
from .witness import write


def main():
    s = Shelf(territory(0,(0,3,4,8),range(4),(2,3,4,5,6,7,0,1)))
    choose = child()
    bank,_ = binary()
    attempts,solutions = [],[]
    for swap in (0,1,"u","invert"):
        lessons = []
        for cue in (1,3):
            read = write(s,cue,swap if swap!="invert" else 1-(cue>>1))
            committed = s.write(choose(cue,1))
            for q in range(4):
                _,fired,hit = read(q)
                _,winners = s.read(committed,q)
                lessons.append((cue,q,fired,hit,int(q not in winners)))
        scores = []
        for tree,table in bank:
            errors = sum(table[flag,hit]!=miss for _,_,flag,hit,miss in lessons)
            scores.append(errors)
            if not errors:
                solutions.append(dict(orientation=swap,decoder=tree,
                                      table="".join(map(str,table.values()))))
        attempts.append(dict(swap=swap,lessons=lessons,errors=scores))
    print([(a["swap"],min(a["errors"])) for a in attempts],solutions)
    save(HERE/"witness_school.json",dict(attempts=attempts,solutions=solutions))
    # Enumeration keeps a least-cost implementation of each function, cost layers first.
    save(HERE/"witness_genes.json",solutions[0])


if __name__=="__main__":
    main()
