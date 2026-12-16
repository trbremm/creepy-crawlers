"""Matched-input interventions on session 8. No hardware."""
from .roam import ROOT,load,read_state,rows,reconnect,worker,save
from .senses import GROUPS,mask
from sphero.roam import encode
import math


def compare():
    folder=ROOT/'frankenbolt-roam'
    board=load(folder/'board.json')
    parent=read_state(folder/'session-0007/window-01.json',board)
    start,*frames=rows(folder/'session-0008/window-01.jsonl')
    assert parent['checksum']==start['parent']
    def replay(off,fresh=False):
        samples=[mask(r['sample'],off) for r in frames]
        result=worker([dict(board=board,saved=None if fresh else reconnect(parent['state']),samples=samples)])[0]
        if not off:assert result['rows']==[r['intent'] for r in frames]
        return [encode(x,0)[:2] for r,x in zip(frames,result['rows']) if r['mode']=='open']
    base=replay([])
    summary={}
    for name in ['intact',*(k for k in GROUPS if k!='rings'),'all','fresh_all']:
        a=base if name=='intact' else replay(GROUPS if name.endswith('all') else [name],name=='fresh_all')
        angles=[h for speed,h in a if speed]
        x=sum(math.cos(math.radians(h)) for h in angles)
        y=sum(math.sin(math.radians(h)) for h in angles)
        summary[name]=dict(moving=len(angles),sector=sum(300<=h<345 for h in angles),
            changed=sum(v!=w for v,w in zip(a,base)),mean_deg=round(math.degrees(math.atan2(y,x))%360,1),
            concentration=round(math.hypot(x,y)/max(1,len(angles)),3))
        print(name,summary[name],flush=True)
    save(folder/'session-0008/senses.json',summary)

if __name__=='__main__':compare()

