"""Did an optional check actually rescue a task before later independence?"""
import json
from .scaffold_cart import OUT, PATHS, prepare, block, exam
from volumes.motor_branch import MotorBranch


def audit(row):
    seed=row['seed']
    baseline=json.loads((OUT/f'{seed}.json').read_bytes())
    original=prepare(row).checkpoint()
    result=[]
    for i, t in enumerate(baseline['twins']):
        if t['fade']['cut']['moved']!=2 or t['fade']['cut']['first']!=2:
            continue
        net=MotorBranch.restore(original)
        assert block(net,5000+seed,i,'fade')==t['fade']
        state=net.checkpoint()
        for change in (0,1):
            brain=MotorBranch.restore(state)
            # Same original reversal schedule, including its world RNG.
            from random import Random
            from .scaffold_cart import episode
            rng=Random(6000+seed)
            draws=Random(7000+seed)
            for_help=[]
            for j in range(8):
                mode=draws.sample(['request','none']*8,16)
                for k,m in enumerate(rng.sample([1,2]*8,16)):
                    episode(brain,m,3-m if (i^change) else m,mode[k],True,rng.choice((1,2)))
                cases=[]
                for m in (1,2):
                    lamp=3-m if (i^change) else m
                    on,yes=episode(brain,m,lamp,'request',False)
                    off,no=episode(brain,m,lamp,'none',False)
                    cases.append([on,off,bool(yes and not no and on.startswith('2'))])
                for_help.append(cases)
            end=exam(brain,i^change,'none')
            result.append(dict(seed=seed,polarity=i,change=change,checks=for_help,
                rescued=any(c[2] for pair in for_help[:-1] for c in pair),
                released=end['first']==end['moved']==2 and end['calls']==0))
    return result


if __name__ == '__main__':
    import sys
    lo,hi=map(int,sys.argv[1:])
    records=[z for row in json.loads(PATHS.read_bytes()) if lo<=row['seed']<hi for z in audit(row)]
    (OUT/f'borrow-{lo}.json').write_text('[\n'+',\n'.join(map(json.dumps,records))+'\n]'+'\n',encoding='utf8')
    for change in (0,1):
        chosen=[r for r in records if r['change']==change]
        print(change,len(chosen),sum(r['rescued'] for r in chosen),sum(r['released'] for r in chosen),
              [(r['seed'],r['polarity']) for r in chosen if r['rescued'] and r['released']])
