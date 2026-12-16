"""Two visits per partner, with feedback. Run python -m babel.visits."""
from itertools import permutations, product
from .returning import (policy, compile_policy, play, TABLES, WORLDS, FEE, BITS,
                        ORGANS, returns, summarize, save, replay)


def remember(first, pulse, reply, door, success, method):
    if method == "forget":
        return None
    if reply is not None:
        return reply
    if method == "latest":
        return pulse
    seed = door if success else 1-door
    return pulse if seed else None


def visits(p, boards, order, paid, method, changes=2):
    # Four public addresses. Only the simulator knows their occupants.
    events = []
    for i,j,slot in product(range(4),range(4),range(8)):
        bank = {}
        for address,old in enumerate(order):
            send = ORGANS[old]
            x = WORLDS[(i+address)%4]
            f,m = send[0],send[x]
            reply = send[1] if paid else None
            door = p[f,None][2][2*reply+m] if paid else p[f,None][1][m]
            success = door == x
            events.append((int(not success),int(paid)))
            bank[address] = remember(f,m,reply,door,success,method)
            if method == "correct":
                assert bank[address] == (old[1] if paid or x else None)
        for address in (2,0,3,1):
            old = order[address]
            new = old[0],old[1] ^ int(slot<changes)
            events.append(play(p,boards,new,WORLDS[(j+address)%4],bank[address]))
    return summarize(events)


def oracle(changes, total):
    # Enumerate every deterministic decoder separately in each information set.
    total_loss = 0
    for old in TABLES:
        cases = [(t[1],t[x],x) for t in returns(old,changes,total) for x in WORLDS]
        skip = min(sum(d[m]!=x for a,m,x in cases) for d in TABLES)
        ask = min(sum(d[2*a+m]!=x for a,m,x in cases)
                  for d in product(BITS,repeat=4))
        total_loss += min(32*skip,32*ask+FEE*len(cases))
    return total_loss


def main():
    p = policy()
    boards = compile_policy(p)
    report = {}
    for paid in (False,True):
        for method in ("forget","latest","correct"):
            result = visits(p,boards,TABLES,paid,method)
            assert all(visits(p,boards,order,paid,method)==result
                       for order in permutations(TABLES))
            report[str(paid)+" "+method] = result
    print(report)
    drift = []
    for changes in range(9):
        fixed = replay(p,boards,changes,8)["loss32"]
        forget = replay(p,boards,changes,8,"off")["loss32"]
        optimum = oracle(changes,8)
        adapted = replay(policy(changes,8),None,changes,8)["loss32"]
        assert optimum==adapted
        drift.append([changes,fixed,forget,optimum])
    print("eighths, frozen, forget, refit",drift)
    bad = []
    for swaps in range(5):
        row = summarize(play(p,boards,t,x,old[1]^int(i<swaps))
                        for old in TABLES for t in returns(old,1,4)
                        for x in WORLDS for i in range(4))
        bad.append(row["loss32"])
    print("address swaps in quarters",bad)
    save("visits",dict(two_visits=report,drift=drift,wrong=bad))


if __name__=="__main__":
    main()
