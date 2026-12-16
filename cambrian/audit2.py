"""Independent finite-product check. No learned table is changed here."""
from collections import Counter, deque
from .discover import LETTERS


def audit(code, quorum, memory, now, data):
    def truth(s):
        return int(s>=quorum if code=="deliveries" else s.bit_count()>=quorum)

    def advance(s,c):
        if code=="deliveries":
            return min(quorum,s+1)
        return s | (1 << LETTERS.index(code[LETTERS.index(c)]))

    def check(start,step,answer):
        queue = deque([((0,start),"")])
        seen = {(0,start)}
        first = {}
        while queue:
            (s,b),w = queue.popleft()
            if truth(s)!=answer(b):
                first.setdefault("fn" if truth(s) else "fp", w)
            for c in LETTERS:
                dst = advance(s,c),step(b,c)
                if dst not in seen:
                    seen.add(dst)
                    queue.append((dst,w+c))
        # Propagate multiplicities, retaining existing length-seven experiment.
        layer = Counter({(0,start):1})
        for _ in range(7):
            after = Counter()
            for (s,b),n in layer.items():
                for c in LETTERS:
                    after[advance(s,c),step(b,c)] += n
            layer = after
        counts = Counter()
        for (s,b),n in layer.items():
            counts[("tn","fp","fn","tp")[2*truth(s)+answer(b)]] += n
        return dict(reachable=len(seen),shortest=first,length7=dict(counts))

    return dict(discovered=check(0,lambda b,c:memory.transitions[b][LETTERS.index(c)],
                                 memory.answers.__getitem__),
                current=check(data[""],lambda b,c:now[b,c],int),
                pair=check("",lambda b,c:(b+c)[-2:],data.__getitem__))
