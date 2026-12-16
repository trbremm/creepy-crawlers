"""Replay matched section movements, rectangular steps and signed ear votes."""
import json
from pathlib import Path

import numpy as np
from change_pair import ChangePair
from doppler_roll import observations

ROOT = Path(__file__).resolve().parents[1] / "walk" / "results"
# Fixed reference units in rad, rad, rad/s, N m, dimensionless shear, N.
UNITS = dict(command=.2, angle=.2, speed=4, torque=1, shear=.1, force=5)


def load():
    runs = []
    for kind, suffix in (("default", ""), ("soft", "_soft")):
        data = json.loads((ROOT / f"tentacle_self_sense{suffix}.json").read_text())
        assert data["dt"] == .02
        for row in data["trials"]:
            runs.append(dict(kind=kind, **row))
    return runs


def peak(y, start):
    k = start + int(np.argmax(abs(y[start:start+12])))
    return [k, float(y[k])]


def evaluate(part, runs, inputs, ear):
    observer = ChangePair(inputs.shape[1], part)
    output = np.stack([observer.step(x) for x in inputs])
    assert np.isfinite(output).all()
    short, long, diff = output[:, -3:, :].transpose(2, 0, 1)
    straight = short + long
    np.testing.assert_array_equal(diff, short + (-long))
    np.testing.assert_array_equal(short - (-long), straight)
    np.testing.assert_array_equal(long - short, -diff)
    print("zero input max", np.max(abs(diff[:, 2])))
    assert np.max(abs(diff[:, 2])) < .01  # regression bound, exact cancellation failed
    print(part, "step", peak(diff[:, 0],16), peak(diff[:, 0],52),
          "late sum/diff", straight[51,0], diff[51,0],
          "mirror residual", abs(diff[:,0]+diff[:,1]).max())
    fields = output[:, :-3, :].reshape(80, len(runs), len(UNITS), 3)
    results = []
    for trace, row in zip(fields.transpose(1,0,2,3), runs):
        scores = {}
        for key, signal in zip(UNITS, trace.transpose(1,0,2)):
            y = signal[:, 2]
            scores[key] = dict(load=peak(y,16), release=peak(y,52),
                               late=float(max(abs(y[47:52]))), held=float(signal[47:52,1].mean()))
        results.append(dict(scores=scores, **{k:v for k,v in row.items() if k!='trace'}))
    # Use the original batch, with no steps or resets injected into the reader.
    reader = ChangePair(ear.shape[1], part)
    arrows = np.stack([reader.step(x)[:,2] for x in ear])
    direction = np.tile(np.repeat([-1,1],128),3)
    signed = arrows * direction
    print("ear aligned means at steady and after reversal", signed[28:35].mean(), signed[38].mean())
    return dict(scores=results, step=output[:, -3:, :].tolist(),
                ear_mean=signed.mean(axis=1).tolist(),
                ear_positive=(signed>0).mean(axis=1).tolist(),
                examples={str(i):fields[:, i].tolist() for i in (22,28,34)})


def main():
    runs = load()
    raw = np.array([[[f[key] for key in UNITS] for f in r["trace"]] for r in runs])
    normalized = np.tanh(raw / np.array(list(UNITS.values())))
    steps = np.zeros((80,3))
    steps[16:52,:2] = [1,-1]
    inputs = np.column_stack([normalized.transpose(1,0,2).reshape(80,-1), steps])
    ear = observations()
    report = {s:evaluate(s,runs,inputs,ear) for s in ("twoway_s2","twoway_s1","twoway_s3")}
    dest = ROOT / "tentacle_change_pair.json"
    dest.write_text(json.dumps(dict(units=UNITS, parts=report))+"\n")


if __name__ == "__main__":
    main()


