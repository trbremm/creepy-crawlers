import json,sys,math
from pathlib import Path
import numpy as np
def corr(x):
 x=x-x.mean(0)
 return np.array([np.sum(x[:-k]*x[k:])/max(1e-14,np.linalg.norm(x[:-k])*np.linalg.norm(x[k:])) for k in range(1,31)])
def inspect(path):
 a=[json.loads(line) for line in path.open() if line.endswith('\n')]
 r=[x for x in a if x['event']=='command']
 print(path.name,a[-1]['event'],a[-1].get('error'),len(r))
 if not r:return
 print('seconds',round(r[-1]['ts']-r[0]['ts'],1),'notifications',sum(len(t.get('events',[])) for t in a if t['event']=='sample'))
 u=np.array([[q['encoded']['speed']*f(q['encoded']['heading']) for f in (math.cos,math.sin)] for q in r])
 v=np.array([q['velocity'] for q in r])

 hits=[]
 for start in range(0,len(r)-99,100):
  q=slice(start,start+100)
  score=np.minimum(corr(u[q]),corr(v[q]))
  hits.append(score)
  if start>=len(r)-500:
   print(start+1,'lag',score.argmax()+1,'joint',round(float(score.max()),3),'mean speed mm/s',round(float(np.linalg.norm(v[q],axis=1).mean()*1000),1),'mean velocity',np.round(v[q].mean(0)*1000,1))
 if len(hits)>=4:
  windows=[np.min(hits[i:i+3],axis=0) for i in range(1,len(hits)-2)]
  print('best 3 windows',np.max(windows),'lag',np.argmax(windows)%30+1)
if __name__=='__main__':
 for suffix in sys.argv[1:]:
  inspect(Path(__file__).resolve().parents[1]/f'results/2026-12-16/octet-shoebox-{suffix}.jsonl')
