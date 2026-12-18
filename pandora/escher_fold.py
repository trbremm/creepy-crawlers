"""Grow a separated contact layout and challenge its saved physical addresses."""
import argparse
from base64 import b64decode, b64encode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from .escher_field import FIELD, png, session, compose
from .escher_field_school import panel, dna, assess


def erase(saved,rows):
    data = bytearray(b64decode(saved,validate=True))
    stride = 80*3*16*4
    if len(data)!=80*stride:
        raise ValueError('Expected fixed picture field')
    for y in rows:
        if not 0<=y<80:
            raise ValueError('Outside picture')
        data[y*stride:(y+1)*stride] = bytes(stride)
    return b64encode(data).decode()


def trial(seed,out):
    train,exam = panel()
    ports = [r['ports'] for r in exam]
    def snapshots(key,images):
        if seed==11:
            for pair in ([0,1,0],[1,0,0]):
                (out/f"{key}-{''.join(map(str,pair))}.png").write_bytes(png(images[ports.index(pair)]))
    def digest(images):
        return [sha256(bytes(i)).hexdigest() for i in images]
    def score(images):
        return sum(abs(a-b) for x,row in zip(images,exam,strict=True)
                   for a,b in zip(x,row['rgb'],strict=True))/(19200*len(exam))
    prior = json.loads((FIELD/f'{seed}.json').read_bytes())
    old = session(prior['gene'],'draw',ports,prior['saved'])
    snapshots('prior',old)
    report = dict(ports=ports,prior=score(old))
    for label,gene in [('fixed',dna.write(seed)),('original',dna.folded(seed,spread='original')),
                       ('together',dna.folded(seed,'together')),('apart',dna.folded(seed))]:
        saved = session(gene,'school',train)
        if label=='apart':
            path = out/f'{seed}.json'
            path.write_text(json.dumps(dict(gene=gene,saved=saved),separators=(',',':'))+'\n','utf8')
            saved = json.loads(path.read_bytes())['saved']
        metrics,images = assess(gene,saved,exam)
        snapshots(label,images)
        arm = dict(metrics=metrics,hashes=digest(images),bytes=len(b64decode(saved)))
        for key,rows in [('strip',range(14,26)),('both',[*range(14,26),*range(54,66)])]:
            if key=='both' and label!='apart':
                continue
            broken = erase(saved,rows)
            damaged = session(gene,'draw',ports,broken)
            snapshots(label+'-'+key,damaged)
            arm[key] = dict(mean=score(damaged),same=sum(x==y for x,y in zip(images,damaged)),
                            hashes=digest(damaged))
            if label=='apart' and key=='strip':
                seen = session(gene,'describe',[r['rgb'] for r in exam],broken)
                arm[key]['read'] = sum(a['ports']==b for a,b in zip(seen,ports))
        if label in ('apart','together'):
            gaps = [list(range(14,26)),list(range(54,66)),list(range(40)),
                    [*range(14,26),*range(54,66)],[]]
            jobs = [dict(rows=rows,ports=p) for rows in gaps for p in ports]
            live = session(gene,'interrupt',jobs,saved)
            arm['live'] = [sum(x==y for x,y in zip(images,live[i:i+len(exam)]))
                           for i in range(0,len(live),len(exam))]
        if label=='apart':
            arm['split'] = assess(gene,saved,exam,split=True)[0]
            arm['exchange'] = assess(gene,saved,exam,exchange=True)[0]
        report[label] = arm
        print(seed,label,metrics['mean'],metrics['teacher'],arm['strip']['same'],flush=True)
    (out/f'report-{seed}.json').write_text(json.dumps(report,indent=2)+'\n','utf8')


def run(out):
    out.mkdir(parents=True)
    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(lambda s:trial(s,out),(11,29,47)))
    from escher.field_proof import PROMPTS
    pictures,traces = compose(PROMPTS,folder=out)
    for pic,trace,expected in zip(pictures,traces,('010','100'),strict=True):
        assert png(pic)==(out/f'apart-{expected}.png').read_bytes()
    (out/'requests.json').write_text(json.dumps(traces,indent=2)+'\n','utf8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)
