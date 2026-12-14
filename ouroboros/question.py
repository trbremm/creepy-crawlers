"""What can an experiment chooser do after every initial reply is zero?"""
import json
from itertools import product
from pathlib import Path
from collections import Counter

from basis.language import network
from cambrian.inquiry import Scientist
from volumes.memory_classes import transition


def words(n):
    return [''.join(w) for w in product('01',repeat=n)]


def investigate():
    saved = json.loads(Path(__file__).with_name('evidence.json').read_text())
    echo = saved['examples']['echo']['child']['genome']['cells']
    p = network(echo,'x',{'pick':saved['grammar']['gates']['pick']['table']})
    start, move, _ = transition(p,'x')
    y = list(p['outputs']).index('y')

    def apply(word):
        state, bits = start, ''
        for bit in word:
            state, out = move(state,(int(bit),))
            bits += out[y]
        return bits

    def predict(word):
        row = {'still':'0'*len(word)}
        for depth in range(1,7):
            word = apply(word)
            row[depth] = word
        return row

    mind = Scientist(('still',*range(1,7)))
    for word,last in saved['examples']['long']['child']['probes']:
        mind.observe({k:v[-1] for k,v in predict(word).items()},str(last))
    tests = {w:predict(w) for w in words(6)}
    costs = dict.fromkeys(tests,6)
    assert Scientist(('still',)).choose(tests,costs) is None
    choice = mind.choose(tests,costs)
    print('survivors',mind.live,'probe',choice,'row',{k:tests[choice][k] for k in mind.live})
    # Separate horizon control. Freeze first choice before buying extra time.
    tied = Scientist(mind.live)
    assert tied.observe(tests[choice],"000000")==("still",6)
    assert tied.choose(tests,costs) is None
    longer = {w:predict(w) for w in words(7)}
    extra = tied.choose(longer,dict.fromkeys(longer,7))
    assert extra == "1000000"
    print("extra tick",extra, "separates",tied.live)
    return mind.live, choice, tests


def evaluate(live,choice,tests):
    triggers = words(5)
    def reply(w,t):
        return ''.join(str(int(w[:i].endswith(t))) for i in range(1,len(w)+1))

    def hits(w):
        return sum('1' in reply(w,t) for t in triggers)

    diagnoses = Counter()
    twin = choice[0] + choice[1:].translate(str.maketrans("01","10"))
    rejected = 0
    for t in triggers:
        observed = reply(choice,t)
        # Only the test set knows which trigger supplies replies.
        row = tests[choice]
        mind = Scientist(live)
        diagnoses[mind.observe(row,observed)] += 1
        if len(mind.live)==1:
            k, = mind.live
            expected = tests[twin][k]
            rejected += int(not mind.observe({k:expected},reply(twin,t)))
    print("extra challenge", twin, "rejected singleton fits", rejected)
    assert rejected == 2 and hits(choice) == 2
    print('trigger hits',hits(choice),'of 32, uniform total',sum(map(hits,words(6))),'of 2048')
    print('compatible sets',diagnoses)
    for lag in (4,5):
        for w in (choice,twin):
            assert tests[w][lag] == ("0"*lag+w)[:6]
        print('lag',lag,'hit',int('1' in choice[:-lag]),'uniform hits',
              sum('1' in w[:-lag] for w in words(6)),'of 64')


if __name__ == '__main__':
    evaluate(*investigate())
