"""Independent streaming check for moire_intersection. No stored trajectory."""
from moire_intersection import BANK, HORIZON, step, learn, fire


class Reader:
    def __init__(self, mode):
        self.mode = mode
        self.fields = [tuple(int(j == n//2) for j in range(n)) for n in BANK]
        self.mark = self.rule = None
        self.toggle = 1

    def forecast(self):
        self.fields = [step(x, (0,) if self.mode == 'seam' and len(x)==5 else ())
                       for x in self.fields]
        if self.mark is None:
            return False
        taps = [sum(a*b for a,b in zip(x,y)) for x,y in zip(self.fields,self.mark)]
        if self.mode == 'toggle' and taps[0]:
            self.toggle *= -1
            taps[0] *= self.toggle
        self.taps = taps
        return self.rule is not None and fire(self.rule,taps)

    def observe(self, event):
        if event and self.mark is None:
            self.mark = self.fields
        elif event and self.rule is None:
            self.rule = learn(self.taps)


def replay(period, skip):
    cue = 19
    readers = [Reader(mode) for mode in ('plain','seam','toggle')]
    counts = [[0,0,0] for _ in readers]
    start = cue+max(70,period*(1+int(skip)))
    for t in range(start+HORIZON+1):
        guesses = [r.forecast() for r in readers]
        assert guesses[1]==guesses[2]
        event = t>=cue and (t-cue)%period==0 and not (skip and t==cue+period)
        for r,g,c in zip(readers,guesses,counts):
            if t>start:
                if event:
                    c[0 if g else 1]+=1
                elif g:
                    c[2]+=1
            r.observe(event)
    print(period,skip,counts)
    return counts

if __name__=='__main__':
    print('period, omitted first repeat, plain / seam / toggle (hit miss false)')
    for p in (35,55,70,105,5005,10010):
        c=replay(p,False)
        if p==70:
            assert c[:2]==[[143,0,143],[143,0,0]]
    assert replay(35,True)[:2]==[[286,0,0],[143,143,0]]
