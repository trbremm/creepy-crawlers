"""Replay frozen gate pairs and exchange only the selector on the living meadow board."""
import json
import time
import numpy as np
import torch
from attention_gates import (OUT, SEEDS, KINDS, S, CH, WD, make, field_matrix,
                             strips, record, teacher)

DENSITIES = (.5,1,2,3)
WORLDS = list(range(48100,48132))


class Gate:
    def __init__(self, kind, net, width, m=1, placement=0):
        self.kind, self.net = kind,net
        self.calls = 0
        if kind in ("volume","shelf"):
            self.cells = strips(net,m,placement)
            self.state = [st.zeros(width) for st in self.cells]
        else:
            self.matrix = field_matrix(m,placement)
            self.previous = torch.zeros(width,4)

    def step(self, fields):
        self.calls += 1
        x = torch.as_tensor(fields,dtype=torch.float32)
        if self.kind in ("volume","shelf"):
            answer = []
            for j,st in enumerate(self.cells):
                self.state[j], ar = st.step(self.state[j],x)
                answer.append(ar[:,1,0])
            return torch.stack(answer,1).numpy().astype(float)
        # Match the strip: activity reads fields written in the preceding tick.
        y = self.net(self.previous)
        self.previous = x.reshape(len(x),4) @ self.matrix
        return y.numpy().astype(float)


def models():
    bank = {}
    for i,seed in enumerate(SEEDS):
        state = torch.load(OUT/f"seed{seed}.pt",map_location="cpu",weights_only=True)
        for k in KINDS:
            net = make(k,seed)
            net.load_state_dict(state[k])
            net.eval()
            bank[k,seed] = [cell.part(True) for cell in net] if k=="volume" else net
        bank["shelf",i+1] = [CH.lib.load(f"gate_{job}_es_v2_s{i+1}") for job in ("flee","rest")]
    return bank


def replay(k,net,x,m,placement):
    gate = Gate(k,net,len(x),m,placement)
    return np.stack([gate.step(f.reshape(len(x),2,2)) for f in x.transpose(1,0,2)],1)


def metrics(pred,target):
    y = target[:,4:-1]
    out = pred[:,5:]
    mask = abs(y-.5)>.1
    same = (out>.5)==(y>.5)
    return dict(rmse=np.sqrt(((out-y)**2).mean((0,1))).tolist(),
                agree=((mask & same).sum((0,1))/mask.sum((0,1))).tolist(),
                count=mask.sum((0,1)).tolist())


def timing(k,net):
    x = np.random.default_rng(42).random((32,2,2))
    gate = Gate(k,net,len(x))
    for _ in range(25):
        gate.step(x)
    costs = []
    for _ in range(7):
        start = time.perf_counter()
        for _ in range(100):
            gate.step(x)
        costs.append((time.perf_counter()-start)*10000)
    return float(np.median(costs))


def bench(bank):
    rng = np.random.default_rng(43200)
    rec = record(46000,48,"hand")
    x = np.concatenate([S.windows(rec,64,128,rng), S.synth(64,128,rng)])
    target = teacher(x).numpy()
    raw = []
    for (k,seed),net in bank.items():
        row = dict(kind=k,seed=seed,us=timing(k,net),tests=[])
        for m in DENSITIES:
            for placement in [1801,1802,1803] if m!=1 else [1801]:
                pred = replay(k,net,x,m,placement)
                assert np.isfinite(pred).all()
                row["tests"].append(dict(m=m,placement=placement,
                    meadow=metrics(pred[:64],target[:64]),synthetic=metrics(pred[64:],target[64:])))
                if m==1:
                    lesion = x.copy()
                    lesion[:,:,2] = 0
                    cut = replay(k,net,lesion,m,placement)
                    row["cut"] = metrics(cut,target)
                    row["clean"] = metrics(pred,target)
                    row["cut_effect"] = np.abs(pred[:,5:]-cut[:,5:]).mean((0,1)).tolist()
        row["passes"] = all(max(t[src]["rmse"])<=.08 and min(t[src]["agree"])>=.95
                            for t in row["tests"] if t["m"]>=1 for src in ("meadow","synthetic"))
        raw.append(row)
        print(k,seed,np.round(row["clean"]["rmse"],4),row["passes"],flush=True)
    return raw


class Bank:
    def __init__(self,bank):
        self.gates = [Gate(k,net,len(WORLDS)) for (k,_),net in bank.items()]

    def step(self,f):
        return np.concatenate([g.step(chunk) for g,chunk in zip(self.gates,np.split(f,len(self.gates)))])


class Board(CH.Brain):
    def __init__(self,bank,body):
        super().__init__("gate_trial",body)
        self.bank = bank

    def reset(self,W):
        super().reset(W)
        self.sel = [Bank(self.bank)]
        self.first = []

    def step(self,o):
        old = self.g.copy()
        result = super().step(o)
        used = np.stack([self.last["gf"],self.last["gr"]],1)
        assert np.array_equal(old,used)
        if len(self.first)<4:
            self.first.append(used[::len(WORLDS)].tolist())
        return result


def live(bank,body):
    brain = Board(bank,body)
    scores = WD.run(brain,WORLDS*len(bank))
    result = []
    for i,((k,seed),gate) in enumerate(zip(bank,brain.sel[0].gates)):
        assert gate.calls == round(WD.SECS/WD.DT)
        values = {key:a.reshape(len(bank),-1)[i].tolist() for key,a in scores.items()}
        result.append(dict(kind=k,seed=seed,body=body,values=values,
                           calls=gate.calls,first=[step[i] for step in brain.first]))
    print("live",body,np.round([np.mean(r["values"]["points"]) for r in result],2),flush=True)
    return result


@torch.inference_mode()
def main():
    bank = models()
    results = dict(bench=bench(bank),worlds=WORLDS,live=[])
    dest = OUT/"evaluation.json"
    dest.write_text(json.dumps(results,indent=1))
    for body in (1,2):
        results["live"].extend(live(bank,body))
        dest.write_text(json.dumps(results,indent=1))


if __name__ == "__main__":
    main()
