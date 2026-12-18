"""Supplied two-link wing motion. Run python -m escher.wing_modes."""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
N = 64
T = 2*np.pi*np.arange(N)/N
RATES = (5, 1, 2, 4.5)


def remove(signal, bin_id):
    modes = np.fft.rfft(signal, norm="ortho")
    assert np.allclose(np.fft.irfft(modes, n=N, norm="ortho"), signal, atol=1e-10, rtol=0)
    modes[bin_id] = 0
    return np.fft.irfft(modes, n=N, norm="ortho")


def measure(rate, phase):
    shoulder = 28*np.sin(T)
    intended = shoulder + 14*np.sin(2*T+.2)
    outer = intended + 9*np.sin(rate*T+phase)
    # A supplied frequency, one nearest bin, ties go up. No clean target here.
    k = int(rate+.5)
    edits = dict(raw=outer, globalMode=remove(outer,k),
                 localMode=shoulder+remove(outer-shoulder,k), lock=shoulder)
    errors = {}
    for key,angle in edits.items():
        delta = angle-intended
        # Chord distance at a point eight grid spacings beyond the hinge.
        tip = 16*np.sin(np.deg2rad(delta)/2)
        errors[key] = dict(degrees=float(np.sqrt(np.mean(delta**2))),
                           tip=float(np.sqrt(np.mean(tip**2))))
    traces = dict(shoulder=shoulder, goal=intended, **edits)
    return dict(rate=rate, phase=phase, bin=k, errors=errors,
                angles={k:v.round(8).tolist() for k,v in traces.items()})


def run():
    trials = [measure(k,p) for p in (.7,-.7) for k in RATES]
    for trial in trials:
        e=trial["errors"]
        near = lambda key: e[key]["degrees"] < 1e-9
        assert near("globalMode") == (trial["rate"]==5)
        assert near("localMode") == (trial["rate"] in (1,5))
        if trial["rate"]==2:
            assert e["localMode"]["degrees"]>e["raw"]["degrees"]
        if trial["rate"]==4.5:
            assert 0<e["localMode"]["degrees"]<e["raw"]["degrees"]
        print(trial["rate"],trial["phase"],{k:round(v["degrees"],3) for k,v in e.items()})
    return trials


if __name__=="__main__":
    (HERE/"wing_modes.json").write_text(json.dumps(run(),separators=(",",":"))+"\n",
                                        encoding="utf8",newline="\n")
