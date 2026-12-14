"""Returning strangers. Run python -m babel.returning in the Babel worktree."""
from itertools import product
from fractions import Fraction
import json
from .question import school, STOP, ASK
from .study import HOME, ORGANS, BITS, TABLES
from basis.language import compile_bit, rows, run

WORLDS = (0, 1, 1, 1)
FEE = 3  # units of 1/32 miss


def returns(old, changes, total):
    for i in range(total):
        yield old[0], old[1] ^ int(i < changes)


def policy(changes=1, total=4):
    result = {}
    for previous in (None, 0, 1):
        pool = [new for old in TABLES if previous in (None,old[1])
                for new in returns(old,changes,total)]
        doors, gains, _ = school(pool, WORLDS)
        for first in BITS:
            saved, n = gains[first]
            # One map per decision. Unreachable observations default to door zero.
            result[first,previous] = (32*saved > FEE*n,
                [doors.get((STOP,first,None,m),0) for m in BITS],
                [doors.get((ASK,first,a,m),0) for a,m in rows(2)],
                Fraction(saved,n))
    return result


def compile_policy(p):
    def board(n, values):
        names = list("abc"[:n])
        table = "".join(str(int(v)) for v in values)
        program = compile_bit(["gate",*names],names,{"gate":table})
        return dict(zip(rows(n),run(program,rows(n))))
    buy = board(2,(p[f,h][0] for f,h in rows(2)))
    skip = board(3,(p[f,h][1][m] for f,h,m in rows(3)))
    # With a paid answer, old history is redundant. Verify instead of assuming.
    read = board(3,(p[f,0][2][2*a+m] for f,a,m in rows(3)))
    assert all(p[f,0][2]==p[f,1][2] for f in BITS)
    return buy,skip,read


def play(p, boards, new, x, history, mode="select"):
    send = ORGANS[new]
    f, m = send[0], send[x]
    buy, skip, read, _ = p[f,history]
    if boards and history is not None:
        buy = boards[0][f,history]
    if mode != "select":
        buy = int(mode=="all")
    if buy:
        a = send[1]
        door = boards[2][f,a,m] if boards and history is not None else read[2*a+m]
    else:
        door = boards[1][f,history,m] if boards and history is not None else skip[m]
    return int(door!=x),int(buy)


def summarize(events):
    n = misses = buys = 0
    for miss,buy in events:
        n += 1
        misses += miss
        buys += buy
    return dict(n=n, misses=misses, buys=buys, loss32=32*misses+FEE*buys)


def replay(p, boards, changes, total, index="right", mode="select"):
    return summarize(play(p,boards,new,x,{"right":old[1],"off":None,
                                          "wrong":1-old[1]}[index],mode)
                     for old in reversed(TABLES) for new in returns(old,changes,total)
                     for x in reversed(WORLDS))


def save(name, report):
    path = HOME/(name+".json")
    data = json.dumps(report,indent=2)+"\n"
    if path.exists():
        assert path.read_text()==data
    else:
        path.write_bytes(data.encode())


def main():
    p = policy()
    boards = compile_policy(p)
    result = {"gains":{str(k):str(v[3]) for k,v in p.items()}}
    for index,mode in [("off","select"),("right","none"),("right","all"),
                       ("right","select"),("wrong","select")]:
        result[index+" "+mode] = replay(p,boards,1,4,index,mode)
        assert replay(p,None,1,4,index,mode)==result[index+" "+mode]
    print(result)
    save("returning",result)


if __name__=="__main__":
    main()
