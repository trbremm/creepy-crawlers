"""Local replay of Compass Cord light and directional memory probes."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
from .cord import study,ROOT


def describe(path):
    lamps=set()
    peers=[]
    rows=[]
    slots=Counter()
    for line in path.open(encoding='utf8'):
        r=json.loads(line)
        if r['event']=='sample':
            s=r['sample']
        if r['event']!='command':
            continue
        m=r['requested']['mind']
        if m['lamp']['applied']:
            lamps.add(m['lamp']['applied']['id'])
        if s['light']['peer'] is not None:
            peers.append(s['t'])
        rows.append((s['t'],m['action']))
        if m['action']=='ask':
            slots[m['chorus']['leaf']]+=1
    print('Acknowledged frames',len(lamps),'peer samples',len(peers),'of',len(rows))
    print('Recall addresses',slots)
    if peers and rows[-1][0]>peers[-1]+121:
        for start in (peers[-1]-120,peers[-1]+1):
            print('120 seconds from',start,'asks',sum(a=='ask' and start<=t<start+120 for t,a in rows))
    return s['light']['panel']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='+',type=Path)
    config=json.dumps(study()).encode()
    for path in parser.parse_args().paths:
        panel=describe(path)
        for name in (['ink','panel'] if panel else ['ink']):
            subprocess.run(['node',f'pandora/{name}_audit.mjs',str(path.resolve())],
                           cwd=ROOT,input=config,check=True)
