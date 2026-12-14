"""Compare RMS calibration and orthogonal mode alignment without test-time native signals."""
import json
from pathlib import Path
import sys
import time
import torch
from delta_graft import task, Ring, sweep, HERE


def axes(x):
    return torch.linalg.svd(x,full_matrices=False).Vh[:3].T


def fit(x,y):
    # Procrustes on a shared 6D subspace. Constrain determinant to +1.
    a,b = axes(x),axes(y)
    q = torch.linalg.qr(torch.cat([a,b],1)).Q
    u,_,v = torch.linalg.svd((x@q).T@(y@q))
    u[:,-1] *= torch.linalg.det(u@v).sign()
    rot = u@v
    gain = (y.norm()/x.norm()).item()
    angles = torch.rad2deg(torch.acos(torch.linalg.svdvals(a.T@b).clamp(0,1)))
    stats = dict(gain=gain,angles=angles.tolist(),source_energy=float((x@a).norm()**2/x.norm()**2),
                 target_energy=float((y@b).norm()**2/y.norm()**2))
    return q,rot,stats


@torch.inference_mode()
def calibration(dish):
    task.OBJECTS = ["cat","dog"]
    worlds = task.WORLDS
    batch = dish.tok([task.prompt(o,p,0,"qa") for o,p in worlds],return_tensors="pt")
    ids = [dish.tok.encode(" "+c,add_special_tokens=False)[0] for c in task.COLOURS]
    sites = torch.tensor([i for i,t in enumerate(batch.input_ids[0].tolist()) if t in ids])
    assert torch.equal(batch.input_ids[:,sites],torch.tensor(ids)[torch.tensor([p for o,p in worlds])])
    states = dish.net(**batch,use_cache=False,output_hidden_states=True,logits_to_keep=1).hidden_states
    i,j,s = torch.tensor([(i,j,int(p[0]==r[0])) for i,(o,p) in enumerate(worlds)
                          for j,(v,r) in enumerate(worlds) if o==v and (p[0]!=r[0])+(p[1]!=r[1])==1]).T
    assert len(i)==96
    delta = {d:(states[d][j,sites[s]]-states[d][i,sites[s]]).double() for d in (18,24,29)}
    fits = {d:fit(delta[d],delta[18]) for d in (24,29)}
    return fits,axes(delta[18])


@torch.inference_mode()
def run(path,insulate=False):
    start = time.perf_counter()
    dish = Ring(cpu=True)
    fits,basis = calibration(dish)
    result = dict(fits={d:t[2] for d,t in fits.items()},colours=task.COLOURS)
    old = json.loads((HERE/("mode_graft.json" if insulate else "delta_graft.json")).read_text())

    def probe(changes,test):
        geom = {}
        for d,(q,r,stats) in fits.items():
            raw = changes[d].double()
            aligned = raw + ((raw@q)@r-raw@q)@q.T
            torch.testing.assert_close(raw.norm(dim=1),aligned.norm(dim=1))
            if insulate:
                signal = aligned*stats["gain"]
                filtered = (signal@basis)@basis.T
                ratio = filtered.norm(dim=1,keepdim=True)/signal.norm(dim=1,keepdim=True)
                restored = filtered/ratio
                torch.testing.assert_close(restored.norm(dim=1),signal.norm(dim=1))
                for mode,z in [("open",signal),("attenuated",signal*ratio),
                               ("filtered",filtered),("restored",restored),("clamped",signal)]:
                    test(f"{d}_{mode}",z.float(),isolate=mode=="clamped")
                geom[d] = dict(retained_length=ratio.flatten().tolist())
                continue
            for mode,z in [("raw",raw),("rot",aligned)]:
                test(f"{d}_{mode}",z.float())
                test(f"{d}_{mode}_scaled",(z*stats["gain"]).float())
            # Native test vector used only to measure geometry.
            native = changes[18].double()
            geom[d] = dict(raw=torch.cosine_similarity(raw,native).tolist(),
                           rot=torch.cosine_similarity(aligned,native).tolist(),
                           length_ratio=(raw.norm(dim=1)/native.norm(dim=1)).tolist())
        return geom

    for key in ("replay","fresh"):
        prev = old[key]
        trial,_ = sweep(dish,prev["objects"],key=="fresh",probe)
        assert trial["cases"]==prev["cases"]
        for d in (24,29):
            current,reference = ("open","rot_scaled") if insulate else ("raw","unit")
            torch.testing.assert_close(torch.tensor(trial["scores"][f"{d}_{current}"]),
                                       torch.tensor(prev["scores"][f"{d}_{reference}"]),atol=.0002,rtol=0)
        result[key] = trial
        result["seconds"] = time.perf_counter()-start
        path.write_text(json.dumps(result))


if __name__=="__main__":
    path = Path(sys.argv[1])
    if path.exists():
        raise FileExistsError(path)
    run(path,insulate="--insulate" in sys.argv[2:])
