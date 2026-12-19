"""Offline supplier for one staged Kraken study. No controller lives here."""
import argparse
import gzip
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
from .kraken import body, ROOT

KINDS=('rich','quiet','chaotic','fixed')

def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--jobs',type=int,default=2)
    parser.add_argument('--film',action='store_true')
    parser.add_argument('--verify',action='store_true')
    a=parser.parse_args()
    out=a.out.resolve()
    plan=body()['grown']
    assert (plan['arms'],plan['pieces'],plan['problems'])==(8,8,[])
    if not a.verify:
        out.mkdir(parents=True,exist_ok=False)
        (out/'plan.json').write_text(json.dumps(dict(body=plan,drive='arms',
            wants=['continuous childhood','nested growth','olfaction','compare forks after acquisition'],
            suppliers=['mendel/kraken_childhood.cjs','docs/kraken/free.js','kraken/garden.mjs','cajal/childhood.mjs'],
            limits=['designed schedules and growth thresholds','no action labels','simulated only']),indent=2))
    def run(job,variant,folder):
        def one(kind):
            subprocess.run(['node','kraken/childhood.mjs',folder,kind,job,variant],cwd=ROOT,check=True)
        with ThreadPoolExecutor(max_workers=a.jobs) as pool:
            list(pool.map(one,KINDS))
    for variant,folder in [('dry',out/'dry'),('scent',out)]:
        if not a.verify:
            run('life',variant,folder)
        books=[read(folder/(k+'-book.gz')) for k in KINDS]
        assert len({b['genome'] for b in books})==1
        assert all(len(b['chapters'])==10 for b in books)
        assert not sum(books[-1]['chapters'][-1]['births'])
        run('restart',variant,folder)
    if not a.verify:
        run('forks','scent',out)
        def study(params):
            kind,job,*rest=params
            subprocess.run(['node','kraken/childhood.mjs',out,kind,job,'scent',*rest],cwd=ROOT,check=True)
        with ThreadPoolExecutor(max_workers=a.jobs) as pool:
            list(pool.map(study,[('rich','background',t) for t in ('250','1250')]+
                [('rich','paths',mode) for mode in ('central','local','neither')]+
                [(k,'matched') for k in KINDS[:-1]]+
                [('rich','arm',str(i)) for i in range(8)]))
        study(('rich','join'))
    subprocess.run([sys.executable,'cajal/childhood.py',out],check=True,cwd=ROOT)
    if a.film:
        subprocess.run([sys.executable,'kraken/childhood_film.py',out],check=True,cwd=ROOT)
        import imageio_ffmpeg
        frames=imageio_ffmpeg.read_frames(str(out/'childhood.mp4'))
        meta=next(frames)
        assert meta['size']==(720,1280) and meta['fps']==25 and sum(1 for _ in frames)==1030

if __name__=='__main__':
    main()
