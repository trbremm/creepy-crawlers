"""Equal-value pacing test on fresh isolated tissue after discovery."""
from rhythm_report import probe, write
from pathlib import Path
import numpy as np
import sys,json

folder=Path(sys.argv[1])
rows=[]
for i in range(3):
    for mode in ('live','noCredit','readOnly'):
        x=np.fromfile(folder/f'{mode}{i}.bin',dtype='<f8').reshape(-1,256)[-400:]
        cases=[np.tile(np.repeat(x,k,axis=0),(8//k,1)) for k in (1,2,4,8)]
        for y in cases[1:]:
            np.testing.assert_array_equal(np.sort(y,axis=0),np.sort(cases[0],axis=0))
        m=write(np.stack(cases,axis=1))
        row=dict(layout=i,mode=mode,writable=[probe(r) for r in m],
                 saturated=(abs(m)>=.34999).sum(1).tolist(),absolute=abs(m).mean(1).tolist())
        rows.append(row)
        print(i,mode,row['writable'],row['saturated'])
(folder/'pace.json').write_text(json.dumps(rows,indent=2)+'\n')
