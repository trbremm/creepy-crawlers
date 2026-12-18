"""Audit the join across the prior nested exam, not just the two pictures."""
from pathlib import Path
import re
import argparse
import json
from .escher_field import ROOT, FIELD, compose, session
from .escher_field_school import dna, assess, panel


def audit(folder):
    train,exam = panel()
    rows = json.loads((ROOT/'escher/bird/clauses/cases.json').read_bytes())[0]
    texts = [row['text'] for row in rows]
    report = []
    for seed in (11,29,47):
        pupil = json.loads((folder/f'{seed}.json').read_bytes())
        gene,saved = pupil['gene'],pupil['saved']
        images,trace = compose(texts,seed,folder)
        independent = [r['rgb'] for r in exam]
        # Shift the camera two pixels horizontally, keeping the pixel multiset.
        shifted = [[v for y in range(80) for v in (rgb[y*240+234:y*240+240]+rgb[y*240:y*240+234])]
                   for rgb in independent]
        probes = images[::-1]+shifted+[[255]*19200]
        replies = [x['ports'] for x in session(gene,'describe',probes,saved)]
        assert replies[-1]==[None]*3
        assert all(t['links']==r['links'] for t,r in zip(trace,rows,strict=True))
        expected = []
        for r in rows:
            tokens = re.findall('[a-z]+',r['text'].lower())
            marks = {tokens[n]:int(tokens[m]=='sparkling') for n,m,visible in r['links'] if visible}
            expected.append([marks['wings'],marks['eyes'],0])
        assert expected==[t['ports'] for t in trace]
        assert expected==replies[:len(texts)][::-1]
        # One-interval live baseline matches both the direct and wrong arms.
        fixed = dna.write(seed)
        state = session(fixed,'school',train)
        score,_ = assess(fixed,state,exam)
        swapped = session(gene,'draw',[r['ports'] for r in exam],saved,exchange=True)
        other = session(gene,'draw',[[1-i if i<2 else i,j,k] for i,j,k in
                                    (r['ports'] for r in exam)],saved)
        difference = max(abs(a-b) for x,y in zip(swapped,other) for a,b in zip(x,y))
        shifted_hits = sum(p==r['ports'] for p,r in zip(replies[len(texts):-1],exam,strict=True))
        item = dict(seed=seed,nested=len(expected),held=sum(c==(a+b+2)%3 for a,b,c in expected),
                    fixed=score,shift_hits=shifted_hits,shifted=replies[len(texts):-1],
                    blank=replies[-1],exchange_max_error=difference)
        print(seed,len(expected),shifted_hits,score['mean'],difference,flush=True)
        report.append(item)
    (folder/'audit.json').write_text(json.dumps(report,indent=2)+'\n','utf8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=FIELD)
    audit(parser.parse_args().folder)
