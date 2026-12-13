"""Paired test of aligned-only versus mixed training."""
from transfer import matched
from replay import *
from report import report

def final_panel():
    mixed=[json.loads(Path(f'mixed{i}.json').read_text()) for i in (1,2,3)]
    data=[]
    for k,kind in enumerate(('random','smooth','independent')):
        for i in range(12):
            seed=153201+12*k+i
            w,p=source(seed,kind,i)
            for jitter in ([False,True] if k<2 else [False]):
                raw=irregular(w,seed+900000,40) if jitter else frame_inputs(w)
                target=raw.reshape(N,T,2).mean(axis=1)
                arms=[(name,n,ev) for name,n,ev in matched(raw) if name in ('instant','four','learned')]
                arms.extend(('mixed' if name=='learned' else name,n,ev)
                    for name,n,ev in matched(raw,mixed) if n)
                data.append((kind+('-jitter' if jitter else '-aligned'),i,target,p,raw,arms))
    return data

def compare():
    scores={}
    for case in ['aligned','jitter','independent']:
        scores[case]=report('final.json',lambda k: k.startswith(case) if case=='independent'
                    else k.endswith(case) and not k.startswith('independent'))
        print(case)
        for name,r in scores[case].items():
            print(name,round(r['rms'],3),round(r['choice'],3),r['swaps'],np.round(r['interval'],2))
    Path('final-summary.json').write_text(json.dumps(scores,indent=1))

if __name__=='__main__':
    evaluate(final_panel(),'final.json')
    compare()
