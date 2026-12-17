"""Offline word-grid school. Only example pairs and a fixed output interface."""
import json
import random
import subprocess
from collections import Counter
from escher.ear_examples import demonstrations, exam, tokens, fresh
from mendel import escher
from .escher_vision import session, ROOT, SEEDS

SITE = ROOT/'docs/escher'
OUT = ROOT/'escher/ears'


def features(text, width):
    words=tokens(text)
    return {' '.join(words[i:i+n]) for n in range(1,width+1) for i in range(len(words)-n+1)}


def select(rows, labels):
    # Rank by the strongest positive correlation with any output class.
    freq=Counter(f for row in rows for f in row)
    joint=Counter((f,y) for row,y in zip(rows,labels) for f in row)
    n=len(rows)
    def score(f):
        k=freq[f]
        return max((n*joint[f,y]-k*m)/max(1,k*(n-k)*m*(n-m))**.5 for y,m in counts.items())
    counts=Counter(labels)
    return sorted(freq,key=lambda f:(-score(f),len(f.split()),f))[:25]


def train(seed, arm, examples, tests):
    board=escher.grow(escher.contrast(seed))
    rng=random.Random(seed)
    texts, plans=map(list,zip(*examples))
    if arm=='shuffle':
        rng.shuffle(plans)
    width={'bag':1,'triple':3}.get(arm,2)
    rows=[features(s,width) for s in texts]
    queries=[features(s,width) for _,s,_ in tests]
    keys=sorted({k for p in plans if p for k in p})+['reject']
    heads=[]
    jobs=[]
    probes=[]
    for key in keys:
        indices=[i for i,p in enumerate(plans) if p or key=='reject']
        values=[plans[i] is None if key=='reject' else plans[i].get(key) for i in indices]
        classes=list(dict.fromkeys(values))
        # Reserve motor zero for absence. Unassigned motors abstain.
        classes.remove(False if key=='reject' else None)
        classes.insert(0,False if key=='reject' else None)
        labels=[classes.index(y) for y in values]
        grid=select([rows[i] for i in indices],labels)
        def pixels(row):
            return [int(f in row) for f in grid]
        samples=[[pixels(rows[i]),y] for i,y in zip(indices,labels)]
        lessons=[]
        for _ in range(6):
            lessons.extend(rng.sample(samples,len(samples)))
        jobs.append(dict(lessons=lessons))
        probes.append([pixels(row) for row in queries])
        heads.append(dict(key=key,grid=grid,classes=classes))
    trained=session(board,jobs)
    for h,result in zip(heads,trained):
        h['state']=result['state']
    model=dict(board=board,heads=heads)
    calls=[dict(saved=h['state'],probes=q) for h,q in zip(heads,probes)]
    results=session(board,calls+[dict(c,cut=dict(split=True)) for c in calls])
    for i,r in enumerate(results):
        assert r['state']==heads[i%len(heads)]['state']
    def decode(batch):
        answers=[]
        for actions in zip(*(r['tests'] for r in batch)):
            plan={}
            for h,a in zip(heads,actions):
                if a>=len(h['classes']) or (a and h['key']=='reject'):
                    plan={}
                    break
                if a:
                    plan[h['key']]=h['classes'][a]
            answers.append(plan or None)
        return answers
    return model,decode(results[:len(heads)]),decode(results[len(heads):])


def grammar(tests):
    # Run the delivered parser on the same strings, without drawing or sketch fallback.
    script="""
    const fs=require('fs'),vm=require('vm');
    const read=n=>fs.readFileSync(n+'.js','utf8');
    const ctx=vm.createContext({structuredClone,subject:{value:'insect'},state:{pair:false},medium:{mode:'paper'}});
    for(const n of ['pupil','language'])vm.runInContext(read(n),ctx);
    vm.runInContext(read('requests').split('function executeRequest')[0],ctx);
    const rows=JSON.parse(fs.readFileSync(0,'utf8'));
    console.log(JSON.stringify(rows.map(([s,start])=>{
      ctx.subject.value=start;
      try{return ctx.readRequest(s)}catch(e){return null}
    })));
    """
    rows=[[s,'barbell' if s.startswith('Release') else 'insect'] for _,s,_ in tests]
    return json.loads(subprocess.check_output(['node','-e',script],cwd=SITE,input=json.dumps(rows).encode()))


def main():
    OUT.mkdir(exist_ok=True)
    examples=list(demonstrations())
    tests=list(exam())+list(fresh())
    seen={tuple(tokens(s)) for s,_ in examples}
    assert len(seen)==len(examples)
    assert not seen.intersection(tuple(tokens(s)) for _,s,_ in tests)
    assert len({tuple(tokens(s)) for _,s,_ in tests})==len(tests)
    rows=[dict(group=g,text=s,target=t) for g,s,t in tests]
    groups=Counter(g for g,_,_ in tests)
    def report(name,answers):
        assert len(answers)==len(rows)
        score=Counter()
        for row,answer in zip(rows,answers):
            row[name]=answer
            score[row['group']]+=int(answer==row['target'])
        print(name,dict(score),flush=True)
    print(len(examples),groups,flush=True)
    report('grammar',grammar(tests))
    for seed in SEEDS:
        for arm in ['triple','ordered','bag','shuffle']:
            model,answers,cut=train(seed,arm,examples,tests)
            report(arm+str(seed),answers)
            if arm in ('ordered','triple'):
                report(arm+'Cut'+str(seed),cut)
                if seed==11:
                    volume=(ROOT/'volumes/escher.mjs').read_text(encoding='utf8')
                    volume=volume.replace("import {tissue} from './voice.mjs';","").replace('export function develop','function developEar')
                    data=json.dumps(model,separators=(',',':'))
                    if arm=='ordered':
                        path=SITE/'ear-pupil.js'
                        source=volume+'\nconst earPupil='+data
                    else:
                        path=SITE/'ear-triples.js'
                        source='const tripleHeads='+json.dumps(model['heads'],separators=(',',':'))
                    path.write_text('// python -m pandora.escher_ears\n'+source+';\n',encoding='utf8',newline='\n')
    (OUT/'exam.json').write_text(json.dumps(rows,indent=1)+'\n',encoding='utf8',newline='\n')


if __name__=='__main__':
    main()
