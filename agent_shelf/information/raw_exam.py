"""School, frozen replay and export for the hive byte scanner."""
import argparse
import json
import numpy as np
import raw_volume as r
from raw_volume import v, b, d, lib

NEW = [('print','printa','printb'),('print','print0','print1'),
       ('0','01','10'), ('x'*31+'0','x'*31+'1','x'*31+'_')]
GAPS = [(' ',' ',' ','',''),('','', '', '', ''),('  ',' ','   ',' ', ' '),
        ('\t', ' '*17, '\t  ', ' '*9, '\t')]


def display(names,order,bits,q,layout):
    # Oracle annotations are made during rendering. Only text reaches scan.
    text,expected = [],[]
    def add(chunk,cmd=0):
        text.append(chunk)
        expected.extend([cmd]*len(chunk))
    for j,k in enumerate(order):
        pre,before,after,_,_ = GAPS[layout]
        if layout==2 and j!=1:
            pre,before,after = ' ',' ',' '
        add('>>>'+pre)
        add(names[k],1+j)
        add(before+'='+after)
        add(str(bits[k]),5+2*j+bits[k])
        add('\r\n' if layout==3 else '\n')
    add('>>> print('+GAPS[layout][3])
    add(names[q],4)
    add(GAPS[layout][4]+')\n')
    return ''.join(text),expected


def exam(cell,groups,layouts):
    cases = [(n,o,x,k) for n in groups for o in d.turn.ORDERS
             for x in d.organ.CUBE for k in layouts]
    records,targets,rows = [],[],[]
    exact = pulses = wrong = 0
    miss = None
    def ask(case,q):
        nonlocal exact,pulses,wrong,miss
        n,o,x,k = case
        text,expected = display(n,o,x,q,k)
        record = r.scan(cell,text)
        tape,values,actual = record
        wanted = [n[i] for i in o]+[n[q]]
        ok = (all(bytes(row)==s.encode().ljust(v.WIDTH,b'\0') for row,s in zip(tape,wanted))
              and values.tolist()==[x[i] for i in o])
        exact += int(ok and actual==expected)
        pulses += len(actual)
        wrong += sum(a!=e for a,e in zip(actual,expected))
        if (not ok or actual!=expected) and miss is None:
            miss = dict(text=text,expected=expected,actual=actual)
        return record
    for case in cases:
        for q in range(3):
            records.append(ask(case,q))
            targets.append(case[2][q])
            rows.append(case[1].index(q))
    y,m = r.consume(records)
    route = b.volume(v.load('hive_branch_s11'),b.deployment())
    g = b.GENOME
    trees = [route(i,(g[1],g[3],g[4]),(g[2],g[5],g[6])) for i in y[::3]]
    # Render a new raw prompt only after the selected codon is known.
    second = [ask(case,t[0]-2) for case,t in zip(cases,trees)]
    answers,m2 = r.consume(second)
    dialogues = 0
    for (n,o,x,k),i,t,j,mask in zip(cases,y[::3],trees,answers,m2):
        a = route(j,t[1:2],t[2:])[0]
        dialogues += int((i,t[0],j,a)==(x[0],3+x[0],d.target(x),d.target(x))
                         and np.array_equal(mask,np.eye(3)[o.index(1+x[0])]))
    return dict(scenes=len(cases),reads=len(records),correct=int((y==targets).sum()),
                masks=int((m==np.eye(3)[rows]).all(1).sum()),dialogues=dialogues,
                prompts=len(records)+len(second),exact=exact,bytes=pulses,
                wrong_pulses=wrong,first_miss=miss)


def check(p):
    s,c,t,a = np.array(list(r.lessons())).T
    rng = np.random.default_rng(11199)
    errors = {}
    first = None
    for density in r.DENSITIES:
        errors[str(density)] = 0
        for draw in range(20):
            phase,cmd = r.infer(p,r.links(rng,density),s,c)
            bad = np.flatnonzero((phase!=t)|(cmd!=a))
            errors[str(density)] += len(bad)
            if len(bad) and first is None:
                i = bad[0]
                first = [density,draw,*map(int,(s[i],c[i],t[i],a[i],phase[i],cmd[i]))]
    cell = r.compile_cell(p)
    return dict(local_per_density=20*len(s),errors=errors,first=first,
                deployment_errors=int(((cell[s,c]!=np.stack([t,a],1)).any(1)).sum()),
                archive=exam(cell,d.doubt.GROUPS,[0]),fresh=exam(cell,NEW,range(4)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--train',action='store_true')
    parser.add_argument('--export',action='store_true')
    parser.add_argument('--trace',action='store_true',help='Read a raw prompt from stdin')
    args = parser.parse_args()
    if args.trace:
        import sys
        record = r.scan(r.compile_cell(v.load('hive_raw_s11')),sys.stdin.read())
        print([bytes(row).rstrip(b'\0').decode() for row in record[0]],record[1].tolist())
        y,m = r.consume([record])
        print('matches',m[0].tolist(),'reply',int(y[0]))
        return
    for seed in b.SEEDS:
        name = f'hive_raw_s{seed}'
        if args.train:
            lib.save(name,r.train(seed),dict(kind='radial',job='raw',seed=seed,ready=False,
                     port='ASCII byte and prior phase to next phase and tape pulse',
                     school=dict(script='agent_shelf/information/raw_exam.py --train',
                                 steps=r.STEPS,jitter=.05,density=[.5,1,2,3])))
        p = v.load(name)
        scores = check(p)
        print(seed,json.dumps(scores),flush=True)
        passed = not any(scores['errors'].values()) and scores['deployment_errors']==0
        for s in (scores['archive'],scores['fresh']):
            passed &= (s['prompts']==s['exact'] and s['reads']==s['masks']==s['correct']
                       and s['dialogues']==s['scenes'])
        meta = lib.meta(name)
        if args.train or 'scores' not in meta:
            meta.pop('name')
            lib.save(name,lib.load(name),dict(meta,school_passed=passed,scores=scores))
        else:
            assert scores==meta['scores'] and passed==meta['school_passed']
        if args.export and passed and seed==11:
            model = dict(weights=(r.links(np.random.default_rng(111),1) @ p['curves']).tolist(),
                         bias=p['bias'].tolist(),read=p['read'].tolist())
            (b.ROOT/'docs/volume/raw.js').write_text('const rawModel = '+json.dumps(model)+';\n')


if __name__ == '__main__':
    main()
