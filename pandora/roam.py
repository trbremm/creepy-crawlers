"""Persistent whole-body memory. This route never arms hardware."""
from .whole import whole, ROOT, json, digest, Path, worker, save, deepcopy
import hashlib,math

GOAL="Let's give Frankenbolt more time to explore on his own with all those senses connected. Keep his memory between runs and let's see what he discovers."
OP='pandora/roam.py'
SOURCE=ROOT/'frankenbolt-whole/t1-01.jsonl'


def load(p):
    return json.loads(p.read_bytes())


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def signature(board):
    if 'memory' in board:
        return digest([board,*[hashlib.sha256((ROOT/x).read_bytes()).hexdigest() for x in
                         ['volumes/curious.mjs','docs/frankenbolt/tissue.mjs','pandora/rings.mjs','docs/memory/engine.js']]])
    return digest([board,*[hashlib.sha256((ROOT/x).read_bytes()).hexdigest() for x in
                         ['volumes/curious.mjs','docs/frankenbolt/tissue.mjs','pandora/curious.mjs']]])


def write_state(p,board,state,parent):
    doc=dict(version=1,body='SB-978B',brain=signature(board),state=state,parent=parent)
    payload=dict(doc,checksum=digest(doc))
    with p.open('x') as out:json.dump(payload,out,allow_nan=False)
    return payload


def read_state(p,board):
    doc=load(p)
    checksum=doc.pop('checksum')
    if checksum!=digest(doc) or doc['brain']!=signature(board) or doc['body']!='SB-978B' or doc['version']!=1:
        raise ValueError('incompatible memory')
    state=doc['state']
    if 'memory' in board:
        rings=state['rings']
        n=(board['memory']['gene']['slices']+1)*board['memory']['consts']['K']
        if len(rings)!=2 or any(len(pair)!=2 or any(len(h)!=n or not all(map(math.isfinite,h)) for h in pair) for pair in rings):
            raise ValueError('invalid ring state')
    for k,n in [('familiar',len(board['bonds'])),('bend',len(board['bonds'])),('activity',board['part']['weights']['n'])]:
        if len(state[k])!=n or not all(math.isfinite(x) for x in state[k]):raise ValueError(k)
    return dict(doc,checksum=checksum)


def reconnect(state):
    return dict(state,time=None,light=None)


def original(board):
    trace=rows(SOURCE)
    assert trace[0]['board']==digest(board)
    frames=[r for r in trace if r['event']=='frame']
    result=worker([dict(board=board,samples=[r['sample'] for r in frames])])[0]
    assert result['rows']==[r['requested']['intent'] for r in frames]
    return result['state'],[r['sample'] for r in frames]


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(exist_ok=False,parents=True)
    board=whole.grow(whole.write())
    state,_=original(board)
    save(p/'request.json',dict(operation=OP,request=request,source=SOURCE.name,physical=False))
    save(p/'board.json',board)
    write_state(p/'origin.json',board,state,hashlib.sha256(SOURCE.read_bytes()).hexdigest())
    return verify(p)


def verify(folder):
    p=Path(folder)
    board=whole.grow(whole.write())
    assert load(p/'board.json')==board and load(p/'request.json')['request']==GOAL
    old,samples=original(board)
    initial=read_state(p/'origin.json',board)
    assert initial['state']==old and initial['parent']==hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    start=reconnect(old)
    full,fresh=worker([dict(board=board,saved=start,samples=samples),dict(board=board,samples=samples)])
    front=worker([dict(board=board,saved=start,samples=samples[:20])])[0]
    back=worker([dict(board=board,saved=front['state'],samples=samples[20:])])[0]
    assert full['rows']==front['rows']+back['rows'] and full['state']==back['state']
    assert full['rows'][7]['heading']!=fresh['rows'][7]['heading']
    return dict(frames=len(samples),restart=True,brain=signature(board))

