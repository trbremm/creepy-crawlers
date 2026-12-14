"""Explore one action per encounter. Fit only net returns grouped by visible inputs."""
from random import Random
from .grow import HERE, save
from .value import Shelf, compile_policy, reward, sg, territory

DEMAND = ((12,2,5,1),(6,5,8,1),(2,12,5,1),(5,6,8,1))


def explore(seed,shelf):
    rng = Random(seed)
    events = []
    for cue,mix in enumerate(DEMAND):
        for price in range(2):
            for action in range(3):
                deck = [q for q,n in zip(shelf.roles,mix) for _ in range(n*10)]
                rng.shuffle(deck)
                for _ in range(200):
                    state = shelf.write(action)
                    q = deck.pop()
                    _,winners = shelf.read(state,q)
                    prize = rng.choice((5,15))
                    paid = reward(q in winners,prize,action,price)
                    events.append((cue,price,action,q,prize,paid))
    return events


def learn(feedback):
    totals = [[0]*3 for _ in range(8)]
    for cue,price,action,paid in feedback:
        totals[2*cue+price][action]+=paid
    best = [max(range(3),key=row.__getitem__) for row in totals]
    genes = {}
    for key,action in (("retain",2),("side",1)):
        mask = "".join(str(int(x==action)) for x in best)
        genes[key] = sg.extract(mask,"uvp",4)["tree"]
    choose,steps = compile_policy(genes)
    assert [choose(i//2,i%2) for i in range(8)]==best
    return genes,dict(totals=totals,actions=best,steps=steps)


def main():
    shelf = Shelf(territory(0,(0,3,4,8),range(4),(2,3,4,5,6,7,0,1)))
    history,checkpoint = {},{}
    for seed in (11,29,47):
        events = explore(seed,shelf)
        genes,report = learn((u,p,a,r) for u,p,a,_,_,r in events)
        history[str(seed)] = dict(events=events,**report)
        checkpoint[str(seed)] = genes
        print(seed,report)
    save(HERE/"value_school.json",history)
    save(HERE/"value_genes.json",checkpoint)


if __name__=="__main__":
    main()
