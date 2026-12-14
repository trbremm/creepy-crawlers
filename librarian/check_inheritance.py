"""Lifetime value of observing a rescue. One test or a continuing miss alarm."""
from collections import Counter
from fractions import Fraction as F

from .doubt import encounters, life
from .grow import HERE, save
from .probe import original, child
from .value import reward
from .value_child import MIX
from .witness import write
from .witness_child import inherited


def trial(s,choose,tag,decode,reverse,mode):
    # Enumerate one encounter while the original orientation is still trusted.
    counts = Counter()
    gain = 0
    for cue in range(4):
        for price in range(2):
            action = choose(cue,price)
            eligible = action==2
            if eligible and mode=="sacrifice":
                action = choose(cue,1)
            if eligible and mode in ("tap","backup","cut"):
                read = write(s,cue,tag)
            else:
                state = s.write(action)
            mix = MIX[3-cue if reverse else cue]
            for q,n in zip(s.roles,mix):
                if eligible and mode in ("tap","backup","cut"):
                    _,flag,hit = read(q)
                else:
                    _,wins = s.read(state,q)
                    hit = int(q in wins)
                for prize in (5,15):
                    net = reward(hit,prize,action,price)
                    miss = int(net<=0)
                    if eligible:
                        if mode=="tap":
                            miss = decode[flag,1-miss]
                        elif mode=="cut":
                            miss = decode[0,1-miss]
                        elif mode=="backup":
                            miss = flag
                    counts[int(eligible),miss] += n
                    gain += n*net
    assert sum(counts.values())==640
    return counts,gain


def once(base,test,change):
    # The midpoint is known here only. No access to whether it actually changed.
    trusted = F(base[change,False][1],640)
    flipped = F(base[change,True][1],640)
    signals,total = test[change,False]
    rate = F(signals[1,0]+signals[1,1],640)
    assert rate==F(1,4)
    waiting = F(1)
    switched = F(0)
    value = 16*F(base[False,False][1],640)
    for _ in range(16):
        value += waiting*F(total,640)+switched*flipped+(1-waiting-switched)*trusted
        switched += waiting*F(signals[1,1],640)
        waiting *= 1-rate
    return value,switched,waiting


def compact(*values):
    return [round(float(x),8) for x in values]


def evaluate(s):
    tag,decode,_ = inherited()
    choose = child()
    base = {(r,f):encounters(s,choose,r,f) for r in (False,True) for f in (False,True)}
    report = {}
    for mode in ("reward","cut","sacrifice","tap","backup"):
        panel = dict(base)
        for r in (False,True):
            panel[r,False] = trial(s,choose,tag,decode,r,mode)
        stay,false,wait = once(base,panel,False)
        changed,correct,_ = once(base,panel,True)
        d = dict(once=compact(stay,changed,(stay+changed)/2,false,correct,wait),
                 signals=[panel[r,False][0][1,1] for r in (0,1)])
        for k in range(1,5):
            stable,early,late = life(panel,k,False,False)
            shifted,_,_ = life(panel,k,False,True)
            d[str(k)] = compact(stable,shifted,(stable+shifted)/2,early+late)
        report[mode] = d
    assert report["reward"]==report["cut"]
    for k in ("once","1","2","3","4"):
        tap,active = (report[m][k] for m in ("tap","sacrifice"))
        assert tap[3:]==active[3:] and min(t-a for t,a in zip(tap[:3],active[:3]))>0
    return report


def main():
    a,b = map(evaluate,original())
    assert a==b
    for mode,scores in a.items():
        print(mode,scores)
    save(HERE/"check_inheritance.json",a)


if __name__=="__main__":
    main()
