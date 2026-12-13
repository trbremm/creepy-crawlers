"""Try different events, goals and gate budgets. No models or data downloads."""
import argparse
from itertools import combinations
from .breadth import CUTS, FAMILY, WORLDS, bit, distinctions, encoder, formulas, name, up

EVENTS = {
    "now": lambda x,e:x,
    "flip": lambda x,e:x^e,
    "clear":lambda x,e:x&~e,
    "set":lambda x,e:x|e,
}


def search(goals,event,budget,first=None):
    costs,expr = formulas()
    action = EVENTS[event]
    changes = [0] if event=="now" else [0,4,2,1]
    requirements = {k:distinctions([tuple(bit(f,action(x,e)) for e in changes)
                                    for x in WORLDS]) for k,f in goals.items()}
    options = {}
    for a,b in combinations(CUTS,2):
        price = costs[a]+costs[b]
        if price>budget:
            continue
        hits = up(distinctions(encoder(a,b)),requirements)
        for h,g in ((a,b),(b,a)):
            options.setdefault(h,[]).append((price,g,hits))
    if first is not None and first not in options:
        raise ValueError("First leaf is over budget")
    def reach(h):
        return {k for _,_,hits in options[h] for k in hits}
    scores = {h:len(reach(h)) for h in options}
    top = max(scores.values())
    winners = sorted((h for h in options if scores[h]==top),key=lambda h:(costs[h],h))
    h = first if first is not None else winners[0]
    routes = {}
    for price,g,hits in sorted(options[h]):
        for k in hits:
            routes.setdefault(k,expr[g])
    price,g,hits = min(options[h],key=lambda t:(-len(t[2]),t[0],t[1]))
    return dict(first=expr[h],winners=[expr[x] for x in winners],top=top,
                routes=routes,fixed=(expr[g],price,hits))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event",choices=EVENTS,default="flip")
    parser.add_argument("--budget",type=int,choices=range(9),default=8)
    parser.add_argument("--goals",nargs="+",default=list(FAMILY),
                        help="see remember pause both, an eight-bit truth table in order 000..111, or all")
    parser.add_argument("--first",help="Pin L, M, B, a named cut or an eight-bit table")
    args = parser.parse_args()
    def parse(s):
        for f in CUTS:
            if s==name(f):
                return f
        if len(s)==8 and set(s)<=set("01") and len(set(s))==2:
            f = int(s[::-1],2)
            return f^255 if f&1 else f
        parser.error("Use a nonconstant table or named cut")
    if args.goals==["all"]:
        goals = {name(f):f for f in CUTS}
    else:
        goals = {s:FAMILY[s] if s in FAMILY else parse(s) for s in args.goals}
        if len(set(goals.values()))!=len(goals):
            parser.error("Duplicate goal up to complement")
    try:
        r = search(goals,args.event,args.budget,parse(args.first) if args.first else None)
    except ValueError as exc:
        parser.error(str(exc))
    print("Best first leaves cover",r["top"],"of",len(goals), "with a later choice of partner.")
    print(", ".join(r["winners"][:10]),"..." if len(r["winners"])>10 else "")
    print("Try",r["first"],"first.")
    for k in (goals if len(goals)<=12 else r["routes"]):
        print(" ",k,"->",r["routes"].get(k,"no partner within budget"))
    partner,price,hits = r["fixed"]
    print("One best fixed partner",partner,"costs",price,"total encoder gates and keeps",hits)


if __name__=="__main__":
    main()
