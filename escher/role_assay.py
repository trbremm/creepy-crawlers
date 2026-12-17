"""Run python -m escher.role_assay. Synthetic fixture, no real shelf or executor."""
import json
from itertools import product
from pathlib import Path
import subprocess
from .role_review import review

SCOPE='escher.test'
BASE={'show a barbell':'scene=barbell','with light from the':'lamp=from',
      'light from the':'lamp=from','with lighting':'lamp=from','and':'join=and','release the':'verb=release',
      'weight':'object=weight','do not':'negative=not','left':'side=left',
      'right':'side=right','in charcoal':'finish=charcoal'}


def record(phrase, meaning, scope=SCOPE):
    return dict(id=phrase+'@'+meaning,phrase=phrase,meaning=meaning,scope=scope,
                source='synthetic', evidence='role-assay-v1')


def cases():
    for light,weight in product(('left','right'),repeat=2):
        l='light from the '+light
        w='release the '+weight+' weight'
        plan=dict(subject='barbell',light=light,release=weight)
        for text in [f'Show a barbell with {l} and {w}',f'Show a barbell and {w} and {l}']:
            yield 'roles',text,plan,[]
        yield 'style', f'Show a barbell with {l} and {w} and in charcoal',dict(plan,style='charcoal'),[]
        yield 'negative',f'Show a barbell with {l} and do not {w}', 'negative',[]
        alias=f'Show a barbell with {l} and unclip the {weight} weight'
        yield 'novel',alias,'unknown',[]
        yield 'wrong_scope',alias,'unknown',[record('unclip the','verb=release','tools.test')]
        yield 'approved',alias,plan,[record('unclip the','verb=release')]
    for side in ('left','right'):
        yield 'missing',f'Show a barbell with light from the {side} and release the weight','missing_release',[]
        yield 'missing',f'Show a barbell with lighting and release the {side} weight','missing_light',[]
        yield 'conflict',f'Release the {side} weight and release the {side} weight','conflict',[]
    yield 'ambiguous','Release the left weight','ambiguous',[record('left','side=right')]
    yield 'unsupported','Never release the right weight','unknown',[]
    yield 'unsupported','Release the left weight unless it falls','unknown',[]


def frozen(texts):
    # No DOM, action dispatcher, grammar, training or network.
    script="""
    const fs=require('fs'),vm=require('vm');
    const ctx=vm.createContext({structuredClone});
    for(const f of ['pupil','ear-pupil','ear-triples','ears']){
      const src=fs.readFileSync(f+'.js','utf8');
      vm.runInContext(f==='ears'?src.split('// Keep scoring')[0]:src,ctx);
    }
    const xs=JSON.parse(fs.readFileSync(0,'utf8'));
    console.log(JSON.stringify(xs.map(x=>[2,3].map(n=>ctx.hearEnglish(x,n)))));
    """
    folder=Path(__file__).resolve().parents[1]/'docs/escher'
    return json.loads(subprocess.check_output(['node','-e',script],cwd=folder,
                      input=json.dumps(texts).encode()))


def main():
    trial=list(cases())
    raw=frozen([t for _,t,_,_ in trial])
    stats={}
    for (group,text,target,extra),guesses in zip(trial,raw,strict=True):
        records=[record(k,v) for k,v in BASE.items()]+extra
        # Simulate a phrase search including overlaps.
        hits=[r for r in records if r['phrase'] in text.lower()]
        out=review(SCOPE,text,hits)
        assert out==review(SCOPE,text,reversed(hits))
        expected=isinstance(target,dict)
        if expected:
            assert out['status']=='preview' and out['candidates']==[target],(text,out)
            assert out['defaults']==({} if group=='style' else {'style':'ink'})
            assert out['question'] is None
        else:
            assert out['reason']==target and out['question'],(text,out)
            if group=='negative':
                assert out['constraints']==[dict(forbid='release',side=text.split()[-2])]
                assert all('release' not in p for p in out['candidates'])
            if group=='missing':
                key=target.split('_')[1]
                assert [p[key] for p in out['candidates']]==['left','right']
        for hit in out['evidence']:
            a,b=hit['span']
            assert all(r['scope']==SCOPE and r['phrase']==text[a:b].lower() for r in hit['records'])
        row=stats.setdefault(group,dict(n=0,questions=0,rawPlans=[0,0],correctSides=[0,0],release=[0,0],forbidden=[0,0]))
        row['n']+=1
        row['questions']+=int(out['status']=='ask')
        for i,p in enumerate(guesses):
            row['rawPlans'][i]+=int(bool(p))
            row['release'][i]+=int(bool(p and p.get('release')))
            if group=='negative' and p:
                row['forbidden'][i]+=int(p.get('release')==text.split()[-2])
            if expected and p:
                row['correctSides'][i]+=int(p.get('release')==target['release'] and
                                            p.get('sun')=={'left':180,'right':0}[target['light']])
    print(json.dumps(stats,indent=2))


if __name__=='__main__':
    main()
