"""Follow-up to Cajal's repeated address. Fixed samples, different order."""
from material_report import write, peak
import numpy as np
from pathlib import Path
import sys,json

folder=Path(sys.argv[1])
rows=[]
for i in range(3):
    x=np.fromfile(folder/f'tape{i}.bin',dtype='<f8').reshape(-1,256)[-400:,153]
    for stride in [1,-1,2,5]:
        # Visit all residues before stopping, preserving the exact histogram.
        order=np.concatenate([np.arange(j,400,abs(stride)) for j in range(abs(stride))])
        if stride<0: order=order[::-1]
        y=x[order]
        np.testing.assert_array_equal(np.sort(x),np.sort(y))
        runs=y[(np.arange(400)[:,None]+np.arange(400))%400]
        rest=write(runs)
        r=dict(layout=i,stride=stride,peak=peak(y),mean=float(y.mean()),sd=float(y.std()),
               originalStart=float(rest[0]),quartiles=np.quantile(rest,[.25,.5,.75]).tolist())
        rows.append(r)
        print(i,stride,np.round(r['peak'],3),np.round(r['quartiles'],4),round(r['mean'],3))
(folder/'timing.json').write_text(json.dumps(rows,indent=2)+'\n')
