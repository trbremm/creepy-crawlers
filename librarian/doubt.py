"""One irreversible cue reversal, driven by observed net returns. Exact finite replay."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json

from .addresses import pick
from .grow import BASE, HERE, save
from .value import Shelf, compile_policy, reward, sg, territory, transition
from .value_child import DIGEST, MIX


def alarm(k, pause):
    # Unary streak. Once the final cell sets, it stays on.
    cells = {}
    for j in range(k):
        previous = 1 if j==0 else f"~s{j-1}"
        update = pick("miss",previous,0)
        if pause:
            update = pick("both","old",update)
        cells[f"s{j}"] = pick("old",1,update) if j==k-1 else update
    program = sg.network(cells,["both","miss"],BASE)
    start,step,_ = transition(program,["both","miss"])
    return start,step,dict(cells=cells,steps=len(program["steps"]))


def encounters(shelf,choose,reverse,flipped):
    # (both bought, net nonpositive) -> frequency and total realized utility.
    count,total = Counter(),0
    for cue in range(4):
        for price in range(2):
            action = choose(cue ^ (3 if flipped else 0),price)
            state = shelf.write(action)
            mix = MIX[3-cue if reverse else cue]
            for q,n in zip(shelf.roles,mix):
                _,wins = shelf.read(state,q)
                for prize in (5,15):
                    net = reward(q in wins,prize,action,price)
                    count[int(action==2),int(net<=0)] += n
                    total += n*net
    assert sum(count.values())==640
    return count,total


def life(panel,k,pause,change):
    start,step,_ = alarm(k,pause)
    # Masses are integer numerators over 640**tick. Only unswitched histories
    # require individual delay queues. All switched histories share one policy.
    waiting = Counter({(start,0):1})
    switched = points = 0
    for tick in range(32):
        world = change and tick>=16
        count,gain = panel[world,False]
        points = 640*points + sum(waiting.values())*gain + switched*panel[world,True][1]
        switched *= 640
        after = Counter()
        for (state,streak),mass in waiting.items():
            for (both,miss),n in count.items():
                new,out = step(state,(both,miss))
                check = streak if both and pause else (streak+1 if miss else 0)
                assert int(out[-1])==int(check==k)
                if int(out[-1]):
                    switched += mass*n
                else:
                    after[new,check] += mass*n
        waiting = after
        assert sum(waiting.values())+switched==640**(tick+1)
        if tick==15:
            early = Fraction(switched,640**16)
    late = Fraction(switched,640**32)-early
    return Fraction(points,640**32),early,late


def audit(shelf,choose):
    panel = {(r,f):encounters(shelf,choose,r,f) for r in (False,True) for f in (False,True)}
    # Negative control before any alarm run.
    assert [panel[r,False][0][1,1] for r in (False,True)]==[12,12]
    assert [panel[r,False][0][1,0] for r in (False,True)]==[148,148]
    assert [panel[r,f][1] for r,f in panel]==[4760,3760,3760,4760]
    def compact(*values):
        return [round(float(x),6) for x in values]
    result = {"never":compact(32*Fraction(4760,640),16*Fraction(8520,640),
                               Fraction(451,2),0,0,0)}
    for pause in (False,True):
        for k in range(1,5):
            stable,early,false = life(panel,k,pause,False)
            changed,same,late = life(panel,k,pause,True)
            assert early==same
            result[("commit" if pause else "all")+str(k)] = compact(
                stable,changed,(stable+changed)/2,early,early+false,late)
    return dict(columns=["stable","changed","mean","early","false_by_end","post_change_alarm"],
                misses=[[panel[r,False][0][b,1] for b in (0,1)] for r in (0,1)],scores=result)


def main():
    raw = (HERE/"value_genes.json").read_bytes().replace(b"\r\n",b"\n")
    assert sha256(raw).hexdigest()==DIGEST
    genes = json.loads(raw)
    assert genes["11"]==genes["29"]==genes["47"]
    choose,_ = compile_policy(genes["11"])
    cases = json.loads((HERE/"value_transfer.json").read_text())["tests"]
    reports = [audit(Shelf(territory(*case["world"])),choose) for case in cases]
    assert len(reports)==2 and reports[0]==reports[1]
    result = reports[0]
    print(result)
    save(HERE/"doubt.json",result)


if __name__=="__main__":
    main()
