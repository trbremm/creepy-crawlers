"""School one shared slice readout; transfer identical weights to a longer frozen relay."""
import argparse
import json
from pathlib import Path

import torch
from torch import nn

from relay_pattern import recovery, trial, twoway, walks


def windows(x, neighbours):
    if neighbours:
        padded = torch.cat((x[:, :1], x, x[:, -1:]), dim=1)
        return padded.unfold(1, 3, 1)
    return x.unsqueeze(-1).expand(-1, -1, 3)


def fit(x, count, neighbours, seed):
    torch.manual_seed(seed)
    model = nn.Sequential(nn.Linear(3,8), nn.Tanh(), nn.Linear(8,1))
    features = windows(x, neighbours).reshape(-1,3)
    labels = (torch.arange(x.shape[1]) < count[:,None]).float().reshape(-1,1)
    optimizer = torch.optim.Adam(model.parameters(), lr=.015)
    for _ in range(500):
        indices = torch.randint(len(labels), (256,))
        loss = nn.functional.binary_cross_entropy_with_logits(model(features[indices]), labels[indices])
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    return model.eval()


def ramp(part, length):
    tape = twoway.Tape(part,length,1,0,1)
    def shift(up):
        return tape.step(torch.tensor([up]),torch.tensor([twoway.FULL if up else -twoway.FULL]))
    for _ in range(length+4):
        shift(False)
    states = [tape.ar[0,1:-1,0].clone()]
    counts = [0]
    for direction in (True,False):
        for _ in range(length):
            states.append(shift(direction)[0,:,0].clone())
            counts.append(counts[-1]+(1 if direction else -1))
    return torch.stack(states), torch.tensor(counts)


def score(probs, count):
    positions = torch.arange(probs.shape[1])
    near = (positions+.5-count[:,None]).abs() <= 1
    predicted = probs.sum(1)
    return dict(mae=float((predicted-count).abs().mean()),
                exact=int((predicted.round()==count).sum()), cases=len(count),
                front_correct=int(((probs>=.5)==(positions<count[:,None]))[near].sum()),
                front_total=int(near.sum()), count_range=[int(count.min()),int(count.max())])


def run(seed, examples):
    part = twoway.lib.load(f"twoway_s{seed}")
    training, labels, _ = walks(part,107)
    models = {key:fit(training,labels,key=="local",seed) for key in ("centre","local")}
    with torch.no_grad():
        metrics = []
        for length in (10,24):
            x, count, _ = walks(part,2319,length)
            for kind,(states,truth) in (("walk",(x,count)),("ramp",ramp(part,length))):
                for key, model in models.items():
                    probs = model(windows(states,key=="local")).squeeze(-1).sigmoid()
                    metrics.append(dict(length=length, test=kind, arm=key, **score(probs,truth)))
                if length==10:
                    distances = torch.cdist(states,training,compute_mode="donot_use_mm_for_euclid_dist")
                    knn = labels[distances.topk(5,largest=False).indices].mean(1)
                    metrics.append(dict(length=length,test=kind,arm="full_lookup",cases=len(truth),
                                        mae=float((knn-truth).abs().mean()),exact=int((knn.round()==truth).sum())))
        results = {}
        for key, model in models.items():
            def read(x):
                return .2*model(windows(x,key=="local")).squeeze(-1).sigmoid().sum(1)
            results[key] = trial(seed,examples,slice_readout=read)
        def lookup(x):
            distances = torch.cdist(x,training,compute_mode="donot_use_mm_for_euclid_dist")
            return .2*labels[distances.topk(5,largest=False).indices].mean(1)
        results["full_lookup"] = trial(seed,examples,slice_readout=lookup)
    weights = {key:{k:v.tolist() for k,v in model.state_dict().items()} for key,model in models.items()}
    return dict(seed=seed,metrics=metrics,weights=weights,touch=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    examples = recovery.holdout(2319)
    data = dict(histories=examples, trials=[run(seed,examples) for seed in (1,2,3)])
    with args.output.open("x",encoding="utf-8") as file:
        json.dump(data,file,allow_nan=False,separators=(",",":"))
