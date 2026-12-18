"""Learn which occurrence to connect. No role choices in the span enumerator."""
import argparse
from collections import Counter
import json
from pathlib import Path
import random
import re

from mendel import escher
from .escher_requests import HOME, pixels, read_packets, read
from .escher_inlets import panel, reverse_order
from .escher_vision import session, SEEDS
from .escher_school import dump


def candidates(text, grid):
    tokens = list(re.finditer('[a-z]+', text.lower()))
    for index,key in enumerate(grid):
        if len(key.split()) != 2:
            continue
        first,second = key.split()
        for i,a in enumerate(tokens):
            if a.group()!=first:
                continue
            for j,b in enumerate(tokens):
                if i==j or b.group()!=second:
                    continue
                left,right = sorted((i,j))
                yield dict(address=index,source=a.span(),target=b.span(),i=i,j=j,
                           context=[m.group() for m in tokens[max(0,j-2):j]],
                           between=[m.group() for m in tokens[left+1:right]])


def cues(edge, context=False):
    direction = '+' if edge['i'] < edge['j'] else '-'
    keys = {direction} | {direction+w for w in edge['between']}
    if context:
        keys.add(direction+'@'+' '.join(edge['context']))
    return keys


def encode(edge, keys):
    active = cues(edge,True)
    return [int(k in active) for k in keys]+[0]*(25-len(keys))


def lesson(rows,grid,seed,freeze=False,bank=None,context=False):
    rng = random.Random(seed)
    examples = []
    for row in rows:
        wanted = set(row['links'])
        edges = [e for e in candidates(row['text'],grid) if bank is None or e['address'] in bank]
        assert wanted <= {(e['i'],e['j']) for e in edges}
        for e in edges:
            examples.append((e,int((e['i'],e['j']) in wanted)))
    counts = Counter(k for e,_ in examples for k in cues(e,context))
    keys = sorted(counts,key=lambda k:(-counts[k],k))[:25]
    samples = [(encode(e,keys),v) for e,v in examples]
    lessons = [p for _ in range(24) for p in rng.sample(samples,len(samples))]
    gene = escher.contrast(seed)
    trained, = session(escher.grow(gene),[dict(lessons=lessons,freeze=freeze)])
    return dict(gene=gene,keys=keys,state=trained['state'])


def transmit(model,prompts,mode='learned'):
    grid = model['grid']
    # Preserve the old word channel. Replace candidate pair activations
    # only in the bank shared with the link school.
    bank = model['binding']['bank']
    packets = [pixels(t,grid,2) for t in prompts]
    groups = [list(candidates(t,grid)) for t in prompts]
    edges = [e for group in groups for e in group if e['address'] in bank]
    if mode in ('learned','split','muteMotor'):
        b = model['binding']
        probes = [encode(e,b['keys']) for e in edges]
        result, = session(escher.grow(b['gene']),[dict(saved=b['state'],probes=probes,
                             cut={} if mode=='learned' else {mode:True})])
        assert result['state']==b['state']
        for e,a in zip(edges,result['tests'],strict=True):
            e['motor']=a
    audit = []
    for packet,group in zip(packets,groups):
        for addr in bank:
            packet[addr]=0
        group = [e for e in group if e['address'] in bank]
        for e in group:
            if mode=='nearest':
                other = [v for v in group if v['i']==e['i']]
                take = e is min(other,key=lambda v:(abs(v['i']-v['j']),v['j']))
            elif mode=='adjacent':
                take = e['j']==e['i']+1
            else:
                take = e['motor']==1
            e['take']=take
            if take:
                packet[e['address']]=1
        audit.append(group)
    return packets,audit


def cases(subject,words,flip,variants):
    # The independent fixture writer alone knows the correct token links.
    for name,prefix,bridge,gap,post in variants:
        for swap in range(2):
            for reverse in range(2):
                roles = ['eyes','wings'][::1-2*reverse]
                marks = list(words)[::1-2*swap]
                tokens = ['draw','a',subject]+prefix.split()
                links = []
                places = {}
                for n,mark in enumerate(marks):
                    if n:
                        tokens += ['and']
                    if post:
                        tokens += ['make','the']
                    else:
                        m = len(tokens)
                        tokens += [mark]+gap.split()
                    first = len(tokens)
                    tokens.append(roles[n])
                    if bridge:
                        tokens += bridge.split()
                        second = len(tokens)
                        tokens.append(roles[1-n])
                    if post:
                        tokens += gap.split()
                        m = len(tokens)
                        tokens.append(mark)
                    j = second if flip and bridge else first
                    places[tokens[j]] = mark
                    links.append((m,j))
                yield dict(name=name,text=' '.join(tokens).capitalize()+'.',
                           links=links,places=places)


TRAIN = [('before','with','near the','',False),('after','','near the','',True),
         ('before1','with','near the','outlined',False),
         ('after1','','near the','look',True)]
EXAM = [('adjacent','with','','',False),
        ('gap','with','','finely outlined',False),
        ('before','with','near the','finely shaded',False),
        ('after','','near the','look quite distinctly',True),
        ('unseen','', 'beside the','appear',True)]


def score(rows,model,mode):
    packets,groups = transmit(model,[r['text'] for r in rows],mode)
    outputs = read_packets(model,packets)
    totals = {}
    trial = []
    for row,group,out in zip(rows,groups,outputs,strict=True):
        hits = {(e['i'],e['j']) for e in group if e['take']}
        exact = hits==set(row['links'])
        plan = out==row['expected']
        counts = totals.setdefault(row['name'],[0,0])
        counts[0]+=int(exact)
        counts[1]+=int(plan)
        trial.append(dict(hits=sorted(hits),output=out))
    return dict(totals=totals,trial=trial),groups


EXTRA = [('short','with','','',False),('simple','','','look',True),
         ('other','','under the','appear',True),
         ('joined','','near the','look vivid and',True)]
FINAL = [('fresh','','behind the','seem unusually',True),
         ('front','with','behind the','delicately etched',False)]


def run(out, stage):
    pilot = stage=='pilot'
    expanded = stage=='expanded'
    out.mkdir(exist_ok=True,parents=True)
    old,bird,worlds = panel()
    history = list(dict.fromkeys(q for t in [*old,*bird] for q in (t,reverse_order(t))))
    targets = dict(worlds[0][1])
    grid = json.loads((HOME/'inlets/11-0.json').read_bytes())['grid']
    training = [list(cases('robot',('ring','star'),i,TRAIN+EXTRA if expanded else TRAIN)) for i in range(2)]
    exams = [list(cases('bird',('circular','sparkling'),i,EXAM)) for i in range(2)]
    if not pilot:
        for i,rows in enumerate(exams):
            rows.extend(cases('bird',('circular','sparkling'),i,[
                ('long','','beside the','seem to be especially',True),
                ('coord','','near the','look bright and',True),
                ('plain-after','','','look very',True)]))
    if expanded:
        for i,rows in enumerate(exams):
            rows.extend(cases('bird',('circular','sparkling'),i,FINAL))
    for rows in exams:
        for r in rows:
            p = r['places']
            r['expected'] = targets[f"Draw a bird with {p['eyes']} eyes and {p['wings']} wings."]
    assert [r['text'] for r in exams[0]]==[r['text'] for r in exams[1]]
    dump(out/'fixtures.json',dict(training=training,exams=exams))
    report = []
    for seed in SEEDS:
        base = json.loads((HOME/f'inlets/{seed}-0.json').read_bytes())
        assert grid==base['grid']
        # All existing mark-part addresses. Exclude grammatical bigrams.
        bank = [i for i,k in enumerate(grid) if k.endswith((' eyes',' wings'))]
        models = [dict(base,binding=dict(lesson(training[i],grid,seed,frozen,None if pilot else bank,expanded),bank=bank))
                  for i,frozen in [(0,False),(1,False),(0,True)]]
        assert models[0]['binding']['keys']==models[1]['binding']['keys']
        previous = read(base,history)
        for i,model in enumerate(models):
            for mode in (['learned','adjacent','nearest','split','muteMotor'] if i==0 else ['learned']):
                result,groups = score(exams[i%2],model,mode)
                result.update(seed=seed,school=i,mode=mode)
                print(seed,i,mode,list(result['totals'].values()),flush=True)
                report.append(result)
                if i==0 and mode=='learned':
                    result['retained'] = sum(a==b for a,b in zip(previous,read(model,history)))
                    path = out/f'{seed}.json'
                    path.write_text(json.dumps(model,separators=(',',':')),'utf8')
                    saved = json.loads(path.read_bytes())
                    assert read(saved,[r['text'] for r in exams[0]])==[t['output'] for t in result['trial']]
                    if seed==11:
                        dump(out/'spans.json',groups)
        a,b = [m['binding'] for m in models[:2]]
        a['state']['weights'] = b['state']['weights']
        swapped,_ = score(exams[1],models[0],'learned')
        assert swapped['trial']==report[-2]['trial']
        dump(out/'report.json',report)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--stage',choices=['pilot','aligned','expanded'],default='expanded')
    args = parser.parse_args()
    run(args.out,args.stage)
