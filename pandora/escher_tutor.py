"""Pandora sends a copy of the development trace to the local hive between runs."""
import argparse
import hashlib
import json
from pathlib import Path
from .escher_requests import HOME, study, reverse_order, read
from .escher_school import dump
from . import hive
from .vocabulary import locate

ROLE = """You investigate an offline drawing pupil's failures. Propose a single
bounded change to its developmental genome. Predict the effect in a few words.
Each proposal starts from rate 0.12 and margin 0.25. A motor learns by a
normalized update of size rate whenever its advantage over a rival is below
margin. A separate volume emits each word or silence. The training examples
and rendering cannot change. Do not prescribe actions or drawing instructions.
Use the measurements to try a different intervention each time."""
GRAMMAR = r'''
root ::= "{" change ",\"prediction\":\"" [a-zA-Z ,.-]+ "\"}"
change ::= "\"rate\":" ("0.06" | "0.09" | "0.15" | "0.18") | "\"margin\":" ("0.15" | "0.2" | "0.3" | "0.35")
'''.strip()


def rows(*files):
    return [s.split('|') for f in files for s in (HOME/(f+'.txt')).read_text().splitlines()]


def trial(seed, change, out, index, check=False):
    base = rows('lessons','contrast')
    train = base + [(reverse_order(t),p) for t,p in base if 'robot with' in t]
    tests = rows('exam','fresh','reserve') if check else rows('exam','fresh')
    tests += [(reverse_order(t),p) for t,p in tests[1:]]
    model = study(train,seed,2,mask=True,stable='reorder',change=change)
    inputs, targets = zip(*(train+tests))
    outputs = read(model,inputs)
    if not check:
        path = out/f'pilot-{index}.json'
        path.write_text(json.dumps(model,separators=(',',':')),encoding='utf8')
        assert read(json.loads(path.read_bytes()),inputs)==outputs
    errors = [dict(request=t,actual=p,expected=g) for t,p,g in zip(inputs,outputs,targets) if p!=g]
    score = [o==g for o,g in zip(outputs,targets,strict=True)]
    return dict(seed=seed,change=change,practice=sum(score[:len(train)]),
                exact=sum(score[len(train):]),total=len(tests),errors=errors)


def run(out, replay):
    out.mkdir(exist_ok=True,parents=True)
    if replay:
        transcript = json.loads(replay.read_bytes())
    else:
        with locate().open('rb') as f:
            transcript = dict(model=hive.MODEL,sha256=hashlib.file_digest(f,'sha256').hexdigest(),
                              role=ROLE,grammar=GRAMMAR,turns=[])
    pilots = []
    changes = [None]
    for i in range(3):
        result = trial(29,changes[i],out,i)
        pilots.append(result)
        print(i,result['exact'],result['practice'],flush=True)
        if i==2:
            break
        prompt = 'Improve whole instructions and retain practice. Trials so far\n'+json.dumps(pilots)
        if replay:
            entry = transcript['turns'][i]
            assert entry['prompt']==prompt
            response = entry['response']
        else:
            response = hive.consult(ROLE,prompt,110,grammar=GRAMMAR)
            transcript['turns'].append(dict(prompt=prompt,response=response))
            dump(out/'conversation.json',transcript)
        print(response,flush=True)
        change = json.loads(response)
        change.pop('prediction')
        changes.append(change)
    dump(out/'pilot.json',pilots)
    # No consultation after these founders are opened. Include every proposal.
    checks = []
    for seed in (83,107,131):
        for index,change in enumerate(changes):
            result = trial(seed,change,out,index,True)
            checks.append(result)
            print(seed,index,result['exact'],result['practice'],flush=True)
            dump(out/'confirmation.json',checks)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--replay',type=Path)
    args = parser.parse_args()
    run(args.out,args.replay)
