"""Diagnostic on saved Sprout #138 choices. No model runs."""
import json
from pathlib import Path
import numpy as np

root = Path(__file__).parent
cases = json.loads((root/'twins.json').read_text())
parents = json.loads((root/'impression.json').read_text())


def cross(body, axis, name):
    group = [c for c in cases if c['body']==body]
    m = np.vstack([c['memories'] for c in group])
    bits = np.vstack([c['sites'] for c in group])[:,axis]
    offers = np.array([c['offers'] for c in group])
    labels = np.array([c['rows'] for c in group])[...,axis]
    print(body, name, 'parent, first /16, pairs /8, all /192, isolated edit flips /16')
    for p in sorted((p for p in parents if p['body']==body),key=lambda p:p['address']):
        w = np.array(p['trials'][name]['weights'])
        # Sensor is linear. Edit only one signal, leaving incidental sign,
        # votes and join weights at their actual values.
        delta = (np.array(p['edits'][axis])-p['memory'])*(1-2*p['site'][axis])
        edit = m + (1-2*bits[:,None])*delta
        def select(mem):
            scores = (offers@w)[:,None,:,:] * (mem@w).reshape(-1,4,1,1)
            picks = scores.argmax(-1)
            return np.take_along_axis(labels[:,None],picks[...,None],-1).reshape(16,12)
        response = select(m)
        ok = response == bits[:,None]
        both = ok[:,0] & ok[np.arange(16)^(2>>axis),0]
        print(p['address'],ok[:,0].sum(),both.sum()//2,ok.sum(),
              (response[:,0]!=select(edit)[:,0]).sum())
        stuck = np.flatnonzero(response[:,0]==select(edit)[:,0])
        if len(stuck) and p["address"]==0:
            i = stuck[0]
            print("unchanged first pick", group[i//4]["seed"], group[i//4]["sites"][i%4],
                  "birth, edited, actual twin", m[i]@w, edit[i]@w, m[i^(2>>axis)]@w)
        if not ok.all():
            i,j = np.argwhere(~ok)[0]
            print('miss seed/site/offer', group[i//4]['seed'],group[i//4]['sites'][i%4],j,
                  'birth, true twin, edited, offers', m[i]@w,m[i^(2>>axis)]@w,
                  edit[i]@w, offers[i//4,j]@w)


def split():
    counts = np.zeros((2,6),int)
    for c in cases:
        trial = c['trials']['speaker']
        for site, picks, b in zip(c['sites'],trial['choices']['inherited'],trial['writes']):
            match = np.array(c['rows'])[np.arange(12),picks,1]==site[1]
            assert match.all() or not match.any()
            j = b['wanted']
            native, host = b['branch'], b['host']
            counts[int(match[0])] += [1,native['aligned'],native['exact'][j],
                                      native['exact'][1-j],host['exact'][j],host['exact'][1-j]]
    print('different then same query: cases aligned native rival host rival')
    print(counts)


if __name__ == '__main__':
    split()
    for body in (11,29,47):
        for axis,name in enumerate(('speaker','query')):
            cross(body,axis,name)
