"""Geometry and signal audit only. No brain execution, training or hardware."""
import hashlib
import json
import math
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from mendel.extrapolator import grow


def audit():
    config = json.loads((HERE/'design.json').read_bytes())
    assert config['deployment'] is False
    source = (ROOT/config['founder']).read_bytes()
    founder = grow(json.loads(source))
    volume = founder['volume']
    xyz = np.asarray(volume['geometry']['xyz'])
    centers = np.array([(xyz[i]+xyz[j])/2 for i,j,_ in volume['bonds']])
    distances = np.linalg.norm(centers[:,None]-centers[None,:],axis=-1)
    spectra = []
    for radius in config['spatial_support']:
        w = np.maximum(0, 1-(distances/radius)**2)**2
        lap = np.diag(w.sum(axis=1))-w
        eigenvalues, basis = np.linalg.eigh(lap)
        assert np.allclose(lap@basis, basis*eigenvalues)
        spectra.append(dict(radius=radius,components=int(sum(eigenvalues<1e-9)),
                            pairs=int(np.count_nonzero(np.triu(w,1))),
                            directed_including_self=int(np.count_nonzero(w))))
    # Inspect spatial support alone, independent of the existing neural paths.
    def groups(w):
        labels = np.arange(len(w))
        for i,j in zip(*np.where(np.triu(w,1)>0)):
            labels[labels==labels[j]]=labels[i]
        return sorted(np.unique(labels,return_counts=True)[1].tolist(),reverse=True)
    snap = json.loads((ROOT/'frankenbolt-cloud/checkpoint.json').read_bytes())['state']['cloud']
    grid = []
    for level in [0,.25,.5,.75,1,'saved']:
        s = np.array(snap['stretch']) if level=='saved' else np.full(len(centers),level)
        r = .36+.12*(s[:,None]+s[None,:])
        w = np.maximum(0,1-(distances/r)**2)**2
        grid.append(dict(stretch=level,groups=groups(w),groups_above_one_percent=groups(w*(w>.01))))
    delay = np.geomspace(*config['peak_seconds'],config['bands'][-1])
    dt = config['material_dt_s']
    history = math.ceil(max(delay)*config['max_dilation']*(1+config['width_fraction'])/dt)+1
    assert delay[0]*(1-config['width_fraction'])>dt
    levels = []
    for count in config['bands']:
        tiles = count*founder['count']+len(config['shared_tiles'])
        n = tiles*len(centers)
        levels.append(dict(bands=count,tiles=tiles,neural_sites=len(xyz)*tiles,bond_sites=n,
                           float32_history_MiB=round(n*history*4*len(config['history_channels'])/2**20,2),
                           max_local_pairs=tiles*spectra[-1]['pairs']))
    # Synthetic spatial harmonics. Sampled frequencies, including aliasing.
    modes = {}
    for size in (16,32,64,128):
        x = np.arange(size)*2*np.pi/size
        a,b = np.exp(16j*x),np.exp(17j*x)
        peak = lambda f:int(np.argmax(abs(np.fft.fft(f))))
        modes[size]=[peak(a),peak(b),peak(b*a.conj())]
    assert modes[16]==[0,1,1] and modes[64]==[16,17,1]
    # The beat loses common phase. Swapping the ordered pair conjugates it.
    def beat(a,b):
        return b*a.conj()
    phase = np.exp(.71j)
    assert np.allclose(beat(a,b),beat(phase*a,phase*b))
    assert np.allclose(beat(b,a),beat(a,b).conj())
    assert np.allclose(abs(beat(b,a)),abs(beat(a,b)))
    return dict(founder_sha256=hashlib.sha256(source).hexdigest(),
                tiles_per_lobe_per_band=founder['count']//config['lobes'],
                delays_ms=np.round(delay*1000,2).tolist(), history_bins=history,local_geometry=spectra,
                spatial_support=grid,levels=levels,fft_peak_bins=modes,common_phase_invariant=True,swap_conjugates=True)


if __name__=='__main__':
    print(json.dumps(audit(),indent=2))

