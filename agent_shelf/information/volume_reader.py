"""Read a named bit with a repeated radial volume and the frozen hive selector."""
import argparse
import json
import sys
import numpy as np
import branch as b

sys.path.insert(0, str(b.ROOT/'library'))
import lib

d = b.d
FRESH = [('ant','ante','anteater'), ('ink','pink','sink'), ('Bat','bat','BAT'),
         ('ab','ba','aa'), ('tile0','tile1','tile3'),
         tuple('x'*31+c for c in '013')]
WIDTH = 32
TARGETS = [int(s and a == q) for s,a,q in b.CUBE]


def load(name):
    return {k:v.numpy().astype(float) for k,v in lib.load(name).items()}


def basis():
    return b.links(np.random.default_rng(109),1)


def cell(p, links):
    w = links @ p['curves']
    def apply(s,a,q):
        x = np.stack(np.broadcast_arrays(s,a,q),axis=-1).astype(float)
        h = np.tanh((2*x.reshape(-1,3)-1) @ w + p['bias'])
        return (h.mean(0) @ p['read'] > 0).astype(int).reshape(x.shape[:-1])
    return apply


def encode(names):
    raw = [s.encode('ascii') for s in names]
    if any(not s or len(s)>WIDTH or b'\0' in s for s in raw):
        raise ValueError('Expected 1 to 32 non-null ASCII bytes')
    return np.unpackbits(np.frombuffer(b''.join(s.ljust(WIDTH,b'\0') for s in raw),
                                       dtype=np.uint8).reshape(len(raw),WIDTH),axis=1)


def reader(compare, select):
    def read(lines, values, queries):
        # Batch axis, physical row axis, then clock. No role identifiers.
        keys = encode([k for triple in lines for k in triple]).reshape(-1,3,WIDTH*8)
        q = encode(queries)
        return read_bits(compare,select,keys,values,q)
    return read


def read_bits(compare,select,keys,values,q):
    """Entry point for a producer that already writes the four bit tapes."""
    state = np.ones(keys.shape[:2],dtype=int)
    for t in range(WIDTH*8):
        state = compare(state, keys[:,:,t], q[:,t,None])
    reply = np.zeros(len(keys),dtype=int)
    for i in range(3):
        reply = select(state[:,i],reply,values[:,i])
    return reply,state


def rows_for(groups):
    return [(names,tuple(names[i] for i in order),bits,None)
            for names in groups for order in d.turn.ORDERS for bits in d.organ.CUBE]


def evaluate(rows, read, route):
    names,lines,bits,old = zip(*rows)
    values = np.array([[x[n.index(k)] for k in l] for n,l,x in zip(names,lines,bits)])
    # Only the test harness knows which role belongs on which line.
    answers, masks = [], []
    for query in zip(*names):
        y,m = read(lines,values,query)
        answers.append(y)
        masks.append(m)
    y = np.stack(answers,1)
    target = np.array(bits)
    true_masks = np.array(names)[:,:,None] == np.array(lines)[:,None,:]
    right_line = (np.stack(masks,1)==true_masks).all(-1)
    # Within each eight-row cube, count each undirected edge once per query.
    cube = y.reshape(-1,8,3)
    flips = np.array([np.sum(cube != cube[:,np.arange(8)^k],axis=(0,1))//2
                      for k in (4,2,1)])
    out = dict(scenes=len(rows), reads=y.size, correct=int((y==target).sum()),
               lines=int(right_line.sum()), flips=flips.tolist(),
               rotated_correct=int((np.roll(y,1,axis=1)==target).sum()))
    # Execute #105's fixed genome in two batches. Only ask the second
    # question after the frozen selector has produced the next codon.
    first,_ = read(lines,values,[n[0] for n in names])
    g = b.GENOME
    trees = [route(r,(g[1],g[3],g[4]),(g[2],g[5],g[6])) for r in first]
    questions = [n[t[0]-2] for n,t in zip(names,trees)]
    second,_ = read(lines,values,questions)
    actions = [route(r,t[1:2],t[2:])[0] for r,t in zip(second,trees)]
    out['on_demand'] = sum(int((i,q,j,a)==(x[0],n[1+x[0]],d.target(x),d.target(x)))
                           for n,x,i,q,j,a in zip(names,bits,first,questions,second,actions))
    for label, replies in [('volume',y), ('archive',old)]:
        if replies[0] is None:
            continue
        good = exact = 0
        for n,x,r in zip(names,bits,replies):
            # Replay on three precomputed replies, as in #105.
            ask = dict(zip(('read '+s for s in n),map(str,r))).__getitem__
            h,a = b.converse(b.GENOME,n,ask,route)
            want = d.target(x)
            good += a == d.ACTIONS[want]
            exact += (h,a) == ([('read '+n[0],str(x[0])),
                                 ('read '+n[1+x[0]],str(want))],d.ACTIONS[want])
        out[label] = dict(correct=int((np.array(replies)==target).sum()),
                          actions=good, dialogues=exact)
    return out


def live(names, bits, read, route):
    def ask(message):
        reply,mask = read([names],np.array([bits]),[message.removeprefix('read ')])
        print(message, mask[0].tolist(), '->',reply[0])
        return str(reply[0])
    print(b.converse(b.GENOME,names,ask,route))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--train',action='store_true')
    parser.add_argument('--export',action='store_true')
    parser.add_argument('--trace',nargs=4)
    args = parser.parse_args()
    selector = load('hive_branch_s11')
    select = cell(selector,b.deployment())
    route = b.volume(selector,b.deployment())
    if args.trace:
        names = tuple(args.trace[:3])
        if len(set(names))!=3 or args.trace[3] not in [''.join(map(str,x)) for x in d.organ.CUBE]:
            parser.error('Supply three distinct names and three bits')
        read = reader(cell(load('hive_reader_s11'),basis()),select)
        live(names,tuple(map(int,args.trace[3])),read,route)
        return
    for seed in b.SEEDS:
        if args.train:
            lib.save(f'hive_reader_s{seed}',b.train(seed,TARGETS),
                     dict(kind='radial',job='reader',seed=seed,ready=False,
                          port='prior agreement, row bit, query bit -> sign. Reset to one per request',
                          school=dict(script='agent_shelf/information/volume_reader.py --train',
                                      steps=500,jitter=.05,density=[.5,1,2,3])))
    archive = list(d.cases(d.doubt.ROOT,d.doubt.GROUPS))
    fresh = rows_for(FRESH)
    assert len(archive)==768 and len(fresh)==288
    for seed in b.SEEDS:
        name = f'hive_reader_s{seed}'
        p = load(name)
        rng = np.random.default_rng(10999)
        errors = {}
        for density in (.5,1,1.5,2,3):
            errors[str(density)] = sum(int(np.sum(cell(p,b.links(rng,density))(*b.CUBE.T)!=TARGETS))
                                       for _ in range(100))
        read = reader(cell(p,basis()),select)
        scores = dict(errors_per_800=errors,archive=evaluate(archive,read,route),
                      fresh=evaluate(fresh,read,route))
        print(seed,json.dumps(scores),flush=True)
        passed = not any(errors.values())
        for s in (scores['archive'],scores['fresh']):
            passed &= (s['on_demand']==s['scenes'] and s['correct']==s['reads']==s['lines'] and
                       s['volume']['dialogues']==s['scenes'] and
                       s['flips']==(np.eye(3,dtype=int)*(s['scenes']//2)).tolist()
                       and s['rotated_correct']*2==s['reads'])
        meta = lib.meta(name)
        if args.train:
            meta.pop('name')
            lib.save(name,lib.load(name),dict(meta,school_passed=passed,scores=scores))
        else:
            assert passed and scores==meta['scores']
        if args.export and passed and seed==11:
            model = dict(weights=(basis() @ p['curves']).tolist(),
                         read=p['read'].tolist(),bias=p['bias'].tolist(),width=WIDTH)
            (b.ROOT/'docs/volume/reader.js').write_text('const reader = '+json.dumps(model)+';\n')


if __name__ == '__main__':
    main()
