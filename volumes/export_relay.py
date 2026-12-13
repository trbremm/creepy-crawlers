"""Regenerate the one-slice relay export and its independent two-branch reference."""
import hashlib
import json
from pathlib import Path
import sys
import os

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
LIB = HERE.parent/"library"
sys.path.insert(0,str(LIB))
import density as dn


def export():
    if os.environ.get("CALIB") or dn.JIT1:
        raise ValueError("Use the standard uncalibrated placement without JIT1")
    source = LIB/"parts/relay_avg_s3.pt"
    meta = json.loads(source.with_suffix(".json").read_bytes())
    if not meta["ready"] or meta.get("held") or meta["job"]!="relay" or meta["port"]["lag"]!=1:
        raise ValueError("Expected the ready one-tick relay")
    return _build_reference(source)


def _build_reference(source):
    part = torch.load(source,map_location="cpu",weights_only=True)
    st = dn.DenseStrip([None,part],1,True,np.random.default_rng(0))
    i,j = st.W.nonzero(as_tuple=True)
    weights = dict(n=st.N,isf=st.isf.tolist(),sl=st.sl.tolist(),rd=st.rd.tolist(),
                   fa=st.fw[:,0].tolist(),base=st.base.tolist(),A=st.A.tolist(),
                   W=dict(i=i.tolist(),j=j.tolist(),w=st.W[i,j].tolist()))
    spec = dict(kernel="shelf_relay",id=source.stem,density=1)
    exported = dict(**spec,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                    alpha=dn.PT.ALPHA,weights=weights)
    # Independent reference: three DenseStrip batch lanes, wired explicitly.
    for attr in ("W","base","A","fw","rd"):
        setattr(st,attr,getattr(st,attr).double())
    old = torch.get_default_dtype()
    try:
        torch.set_default_dtype(torch.float64)  # DenseStrip.arrows allocates its accumulator.
        return exported,dict(part=spec,cases=reference_cases(st))
    finally:
        torch.set_default_dtype(old)


def reference_cases(st):
    cases = []
    for name,pulse in (("quiet",0.),("pulse",.625)):
        h = st.zeros(3).double()
        previous = 0.
        ticks = []
        for tick in range(24):
            signal = pulse if tick==0 else 0.
            fields = torch.zeros(3,1,2,dtype=torch.float64)
            fields[:,0,0] = torch.tensor([signal,0.,previous],dtype=torch.float64)
            # New field values are written after the recurrent update.
            # Read lane zero to supply the same-tick branch, then advance all lanes.
            _, preview = st.step(h[:1],fields[:1])
            fields[1,0,0] = preview[0,1,0]
            h,out = st.step(h,fields)
            first,second,extra = out[:,1,0].tolist()
            previous = first
            ticks.append(dict(inputs=dict(signal=signal),outputs=dict(first=first,second=second,extra_tick=extra)))
        cases.append(dict(name=name,ticks=ticks))
    return cases


if __name__=="__main__":
    weights,reference = export()
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"boards"
    folder.mkdir(parents=True,exist_ok=True)
    for filename,data in (("relay.weights.json",weights),("relay.replay.json",reference)):
        with (folder/filename).open("x",encoding="utf-8") as file:
            json.dump(data,file,indent=1,allow_nan=False)
            file.write("\n")
