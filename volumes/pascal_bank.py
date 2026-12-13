"""Matched Pascal and straight propagation, with vectorized independent relay lanes."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import argparse
import json
from hashlib import sha256
from pathlib import Path
import numpy as np
from .pascal_two import read

ROOT = Path(__file__).resolve().parent
WIDTH = 33


class Relay:
    def __init__(self, data):
        self.alpha = data["alpha"]
        self.identity = (data["id"], data["source_sha256"])
        path = ROOT.parent/"library"/"parts"/(data["id"]+".pt")
        if sha256(path.read_bytes()).hexdigest() != self.identity[1]:
            raise ValueError("Wrong source hash")
        w = data["weights"]
        self.n = w["n"]
        self.W = np.zeros((self.n,self.n))
        links = w["W"]
        self.W[links["i"],links["j"]] = links["w"]
        self.base = np.array(w["base"])
        self.A = np.array(w["A"])
        self.isf = np.flatnonzero(w["isf"])
        self.fa = np.array(w["fa"])[self.isf,0]
        self.rd = np.array(w["rd"])[:,0] * (np.array(w["sl"])==1)

    def apply(self, drive):
        # First dimension is time, remaining dimensions are independent lanes.
        flat = drive.reshape(len(drive),-1)
        state = np.zeros((flat.shape[1],self.n))
        out = np.empty_like(flat)
        for t, x in enumerate(flat):
            state = ((1-self.alpha)*state
                     + self.alpha*np.tanh(self.A*state+state@self.W.T+self.base))
            state[:,self.isf] = x[:,None]*self.fa
            out[t] = state@self.rd
        return out.reshape(drive.shape)


def shift(x, direction):
    y = np.roll(x,direction,axis=-1)
    y[...,0 if direction==1 else -1] = 0
    return y


def propagate(relay, lanes, factors, *, quiet_depth=12, arms=("pascal","bank")):
    quiet = np.zeros(len(lanes))
    for _ in range(quiet_depth):
        quiet = relay.apply(quiet)
    traces = np.stack([lanes]*len(arms),axis=1)
    for i, factor in enumerate(factors):
        for j,name in enumerate(arms):
            if name == "pascal":
                x = traces[:,j]
                y = (x+shift(x,1 if i%2==0 else -1))/2
                if np.max(np.abs(x.sum(axis=-1)-y.sum(axis=-1))) > 1e-10:
                    raise ValueError("Boundary truncated signal")
                traces[:,j] = y
            elif name != "bank":
                raise ValueError(name)
        traces *= factor or 1.
        flat = traces.reshape(len(lanes),-1)
        # Lane zero is the shared quiet trace for this depth.
        drive = np.concatenate([quiet[:,None],flat+quiet[:,None]],axis=1)
        result = relay.apply(drive)
        quiet = result[:,0]
        traces = (result[:,1:]-quiet[:,None]).reshape(traces.shape)
    return traces, quiet


def run(relay):
    old = read("move")
    source = read("natural384_")
    factors = read("shared")["none"]["multipliers"]
    cases = [(k, t) for k in old for t in (64,80)]
    lanes = np.zeros((425,len(cases),2,WIDTH))
    for j,(key,t) in enumerate(cases):
        inputs = source[key+"@8"]["incoming"]
        for s,name in enumerate(("positive","negative")):
            lanes[20+t:28+t,j,s,10:23] = inputs[name][80:88]
    traces, quiet = propagate(relay,lanes,factors)
    result = dict(identity=relay.identity, quiet=quiet.tolist(), cases={})
    for j,(key,t) in enumerate(cases):
        arms = {}
        for i,arm in enumerate(("pascal","bank")):
            signed = traces[40:,i,j]
            if np.max(np.abs(signed[:t])) > 1e-10:
                raise ValueError("Response before input")
            if arm=="pascal" and relay.identity[0]=="relay_avg_s3":
                for s,name in enumerate(("positive","negative")):
                    expected = old[key][str(t)]["traces"][name]
                    err = np.max(np.abs(signed[:,s]-expected))
                    print("trace check",key,t,name,err)
                    if err>1e-8:
                        raise ValueError("Reference mismatch")
            diff = (signed[:,0]-signed[:,1])/2
            mass = np.abs(diff).sum(axis=1)
            peak = int(np.argmax(mass[t:t+257]))+t
            width = mass[peak]**2 / np.sum(diff[peak]**2)
            arms[arm] = dict(signed=signed.tolist(),peak=peak,amplitude=float(mass[peak]),
                             width=float(width),global_peak=int(np.argmax(mass)),
                             tail=float(np.max(mass[-16:])/mass[peak]))
            print(key,t,arm,peak,mass[peak],width,arms[arm]["tail"],flush=True)
        result["cases"][f"{key}@{t}"] = arms
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    data = run(Relay(json.loads((ROOT/"boards/relay.weights.json").read_text())))
    if args.out:
        with open(args.out,"x",encoding="utf-8") as f:
            json.dump(data,f,allow_nan=False)
