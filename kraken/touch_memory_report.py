"""Check what an external reader can recover with and without a blank twin."""
import json
from pathlib import Path
import numpy as np

root=Path('kraken/results')
runs=[json.loads((root/f'touch-memory-{i}.json').read_bytes()) for i in range(3)]
out={}
for mode in ('live','noCredit'):
    rows=[r[mode] for r in runs]
    assert not any(v for r in rows for t in r['already'] for v in t)
    summaries=[]
    for k in (0,1):
        maps=np.array([r['maps'] for r in rows])[:,:,k,:]
        delta=maps[:,1:]-maps[:,:1]
        local=np.linalg.norm(delta.reshape(3,8,8,32),axis=-1)
        twin=np.array([[t['guess'] for t in r['tests'][k]] for r in rows])
        # Each test layout receives only a single map. No paired baseline.
        # Fit on all 8 touched-arm examples in each of the other two layouts.
        predictions=[]
        for i in range(3):
            templates=np.delete(maps[:,1:],i,axis=0).mean(axis=0)
            distance=np.linalg.norm(maps[i,1:,None]-templates[None],axis=-1)
            predictions.append([int(np.argmin(d)) if sum(d==min(d))==1 else -1 for d in distance])
        # Local identity readout learned on OTHER layouts, with tied lobe weights.
        fields=maps[:,1:].reshape(3,8,8,32)
        fields=fields-fields.mean(axis=2,keepdims=True)
        shared=[]
        for i in range(3):
            examples=np.delete(fields,i,axis=0)
            active=examples[:,np.arange(8),np.arange(8),:].mean(axis=(0,1))
            # The other seven lobes average -active/7 after centring.
            scores=fields[i]@(active+active/7)
            shared.append([int(np.argmax(r)) if sum(r==max(r))==1 else -1 for r in scores])
        count=lambda y:int(np.sum(np.array(y)==np.arange(8)))
        summaries.append(dict(twin=count(twin),single=count(predictions),guesses=predictions,
            shared=count(shared),sharedGuesses=shared,
            rotated=count(np.where(np.array(shared)<0,-1,(np.array(shared)+1)%8)),
            localMedian=float(np.median(np.diagonal(local,axis1=1,axis2=2))),
            totalMedian=float(np.median(np.linalg.norm(delta,axis=2)))))
    out[mode]=summaries
    print(mode,summaries)
(root/'touch-memory-report.json').write_text(json.dumps(out,indent=2)+'\n')
