"""Synthetic diagnostic. No microphone, speakers, personal bank or saved audio."""
import base64
import json
import subprocess
import sys
from .ear import features, match, distance, unit
from .speech import bridge

WORDS = ['tools','find fly','how does Pandora work','show the first one',
         'show the second one','what can I do','left then right','right then left']
UNKNOWN = ['fine flight','do not find fly','do not show the first one','a purple umbrella']
DAVID, ZIRA = 'Microsoft David Desktop','Microsoft Zira Desktop'


def average(a,b):
    def pool(x):
        return [unit([sum(col) for col in zip(*x)])] if x else []
    return distance(pool(a),pool(b))


def trial():
    samples = [dict(voice=v,rate=r,text=t) for v,r,words in
               [(DAVID,0,WORDS),(DAVID,2,WORDS+UNKNOWN),(ZIRA,2,WORDS+UNKNOWN)]
               for t in words]
    waves = bridge('fixtures', samples=samples)
    rows = [features(base64.b64decode(w)) for w in waves]
    bank = [dict(text=t,frames=f) for t,f in zip(WORDS,rows[:len(WORDS)],strict=True)]
    assert len(samples)==len(rows)
    assert match(bank,features(bytes(32000))) is None
    assert match([],rows[0]) is None
    report = {}
    for voice in (DAVID,ZIRA):
        tests = [(s['text'],q) for s,q in zip(samples,rows) if s['rate']==2 and s['voice']==voice]
        def score(metric):
            replies = [match(bank,q,metric) for t,q in tests]
            return dict(exact=sum(t==a for (t,_),a in zip(tests,replies) if t in WORDS),
                        false_accept=sum(a is not None for a in replies[len(WORDS):]),answers=replies)
        report[voice] = dict(ordered=score(distance),pooled=score(average))
    samples = [dict(voice=v,rate=r,text=t) for r in (0,-1)
               for v in (DAVID,ZIRA) for t in WORDS+UNKNOWN]
    waves = bridge('fixtures', samples=samples)
    rows = [features(base64.b64decode(w)) for w in waves]
    n = len(WORDS+UNKNOWN)
    data = [dict(text=s['text'] if s['text'] in WORDS else '',frames=f)
            for s,f in zip(samples,rows,strict=True)]
    assert all(r['frames'] for r in data)
    arms = {}
    for voices in (1,2):
        for negatives in (False,True):
            trained = [r for r in data[:voices*n] if negatives or r['text']]
            replies = [match(trained,q['frames']) for q in data[2*n:]]
            arms[f'{voices} voices, negatives {negatives}'] = dict(
                correct=[sum(replies[i*n+j]==word for j,word in enumerate(WORDS)) for i in range(2)],
                false_accept=[sum(bool(x) for x in replies[i*n+len(WORDS):(i+1)*n]) for i in range(2)],
                answers=replies)
    # A cold reader gets only the trained bank and anonymous test spectra.
    script = """import json,sys
def block(event,args):
    if event.startswith(('socket.','subprocess.','ctypes.')):
        raise RuntimeError(event)
sys.addaudithook(block)
from pandora.ear import match
bank,tests=json.load(sys.stdin)
print(json.dumps([match(bank,q) for q in tests]))"""
    cold = subprocess.check_output([sys.executable,'-B','-S','-c',script],
            input=json.dumps([trained,[q['frames'] for q in data[2*n:]]]).encode())
    assert json.loads(cold)==replies
    novel = ['never find fly','do not show the second one','not tools','what can we do']
    samples = [dict(voice=v,rate=-1,text=t) for v in (DAVID,ZIRA) for t in novel]
    report['novel'] = [[s['text'],match(trained,features(base64.b64decode(w)))]
                       for s,w in zip(samples,bridge('fixtures', samples=samples),strict=True)]
    report['fresh'] = arms
    report['restart_matches'] = len(replies)
    return report


if __name__=='__main__':
    print(json.dumps(trial(),indent=2))
