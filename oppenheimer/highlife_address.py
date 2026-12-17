"""First collision with a different healthy history. Run with Node 22 and NumPy."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

REV = '4abcd1d04ebd161763e380df8bcd74bc9053013b'
ROOT = Path(__file__).resolve().parents[1]
GLYPH = ('..###', '.#..#', '#...#', '#..#.', '###..')


def board(words):
    cells = np.zeros((48,48), dtype=np.uint8)
    for i, bit in enumerate(''.join(f'{v:04b}' for v in words)):
        if bit == '1':
            for y,row in enumerate(GLYPH):
                for x,c in enumerate(row):
                    if c == '#':
                        cells[(4*i+y)%48,(4*i+x)%48] = 1
    return cells


def step(cells):
    band = cells + np.roll(cells,1,2) + np.roll(cells,-1,2)
    n = band + np.roll(band,1,1) + np.roll(band,-1,1) - cells
    return ((n == 3) | ((cells == 1) & (n == 2)) |
            ((cells == 0) & (n == 6))).astype(np.uint8)


def bound(x):
    for k in range(1,5):
        x ^= ((x << 1) & 15) | (x >> 3)
        if not x:
            return 12*k
    raise ValueError('invalid mask')


def cases():
    for a in range(16):
        for b in range(16):
            original = [a,b,a^b]
            for i,word in enumerate(original):
                if word:
                    damaged = original.copy()
                    damaged[i] = 0
                    other = original.copy()
                    j,k = (i+1)%3,(i+2)%3
                    other[j],other[k] = other[k],other[j]
                    yield original,damaged,other,i


def live(examples):
    # Load only the pinned local colony and torus, never a branch tip.
    with TemporaryDirectory() as tmp:
        for name in ['memory.cjs','super.cjs','brain.js','reader.js','frozen.js']:
            content = subprocess.check_output(
                ['git','--no-lazy-fetch','cat-file','blob',REV+':playground/highlife/'+name],
                cwd=ROOT)
            (Path(tmp)/name).write_bytes(content)
        script = """
        const {torus}=require('./memory.cjs'), ring=torus(3);
        const {scan,difference}=require('./super.cjs');
        const encode=w=>ring.stamps([...w.map(x=>x.toString(2).padStart(4,'0')).join('')]
          .flatMap((b,i)=>b==='1'?[4*i]:[]));
        const trials=JSON.parse(process.argv[1]).map(([a,b,c])=>{
          let x=encode(a), y=encode(b), z=encode(c);
          const trace=[];
          for(let t=0;t<=96;t++){
            trace.push([difference(y,x),difference(y,z)]);
            if(t<96) [x,y,z]=[x,y,z].map(s=>ring.tick(s));
          }
          return trace;
        });
        console.log(JSON.stringify({scan:scan(),trials}));
        """
        return json.loads(subprocess.check_output(
            ['node','-e',script,json.dumps(examples)], cwd=tmp))


def measure():
    rows = list(cases())
    initial = np.stack([[board(w) for w in row[:3]] for row in rows])
    cells = initial.copy()
    distances = []
    for t in range(97):
        distances.append(np.count_nonzero(cells[:,1:2] != cells[:,[0,2]],axis=(2,3)))
        if t < 96:
            cells = step(cells.reshape(-1,48,48)).reshape(initial.shape)
    dist = np.stack(distances,1)
    if len(rows)!=720 or not np.array_equal(initial[:,[0,2]],cells[:,[0,2]]):
        raise ValueError('healthy control failed')
    if np.any(np.all(cells[:,0]==cells[:,2],axis=(1,2))):
        raise ValueError('indistinguishable healthy controls')
    if not np.all(dist[:,:,0]) or np.any(dist[:,-1,1]):
        raise ValueError('ordered recovery or final swap differs from reference')
    collision = (dist[:,:,1]==0).argmax(1)
    if not np.array_equal(dist[:,:,1]==0,np.arange(97)[None,:]>=collision[:,None]):
        raise ValueError('collision reversed')
    results = []
    for value in range(1,16):
        ids = [idx for idx,(w,_,_,i) in enumerate(rows) if w[i]==value]
        by_site = [collision[[j for j in ids if rows[j][3]==i]].tolist() for i in range(3)]
        results.append(dict(word=f'{value:04b}', bound=bound(value),
                            times=[dict(zip(*[a.tolist() for a in np.unique(v,return_counts=True)]))
                                   for v in by_site]))
    idx = [next(j for j,(w,_,_,i) in enumerate(rows) if bound(w[i])==t and 0 not in w)
           for t in (12,24,36,48)]
    examples = [rows[j] for j in idx]
    direct = live(examples)
    if direct['trials'] != dist[idx].tolist() or direct['scan']['errors']:
        raise ValueError('frozen reader disagreement')
    return dict(revision=REV,cases=len(rows), final_ordered=int((dist[:,-1,0]==0).sum()),
                final_swapped=int((dist[:,-1,1]==0).sum()),
                value_restored=sum(w[i]==z[i] for w,_,z,i in rows),
                same_multiset=sum(sorted(w)==sorted(z) for w,_,z,_ in rows),
                by_word=results, examples=examples, reader=direct)


if __name__ == '__main__':
    print(json.dumps(measure(), separators=(',',':')))
