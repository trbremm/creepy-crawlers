"""Paired continuation with only newly allocated contacts plastic."""
import argparse
import json
from pathlib import Path
from mendel import escher
from .escher_inlets import HOME, SEEDS, panel, extend, practice, read, dump, reverse_order


def run(out):
    old,bird,worlds = panel()
    history = list(dict.fromkeys(q for t in [*old,*bird] for q in (t,reverse_order(t))))
    results = []
    out.mkdir(exist_ok=True,parents=True)
    for seed in SEEDS:
        base = json.loads((HOME/f'learning/reader-{seed}.json').read_bytes())
        start = len(base['grid'])
        opened = extend(base,old,[t for t,_ in worlds[0][0]])
        stop = len(opened['grid'])
        opened['gene'] = escher.extension(seed,start,stop)
        initial = read(base,history)
        for i,(lesson,exam) in enumerate(worlds):
            taught = practice(opened,lesson,mask=True)
            for a,b in zip(base['heads'],taught['heads'],strict=True):
                for x,y in zip(a['state']['weights'],b['state']['weights'],strict=True):
                    assert x[:start]+x[stop:]==y[:start]+y[stop:]
            path = out/f'window-{seed}-{i}.json'
            path.write_text(json.dumps(taught,separators=(',',':')),'utf8')
            questions = history+[t for t,_ in exam+lesson]
            answers = read(json.loads(path.read_bytes()),questions)
            assert answers==read(taught,questions)
            ok = [a==b for a,b in zip(answers,initial+[g for _,g in exam+lesson],strict=True)]
            result = dict(seed=seed,world=i,retained=sum(ok[:len(history)]),
                          exact=sum(ok[len(history):len(history)+len(exam)]),
                          learned=sum(ok[-len(lesson):]),outputs=answers[len(history):])
            print(seed,i,result['retained'],result['exact'],result['learned'],flush=True)
            results.append(result)
            dump(out/'window.json',results)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)
