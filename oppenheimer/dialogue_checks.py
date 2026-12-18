"""Independent tests. Truth and all interventions stay outside Listener."""
import json
from pathlib import Path
import tempfile
import numpy as np
from pandora.dialogue import cloud, practice, school, request, reply, sense, Listener
from pandora.relay_transfer import sample, schools, examine, develop


def score(listener, truth):
    answers = listener.answers()
    pending = answers.count(None)
    exact = sum(f is not None and np.array_equal(f.read(), y) for f,y in zip(answers,truth))
    return dict(exact=exact, pending=pending, wrong=len(truth)-pending-exact)


def measure(seed):
    train, truth = sample(seed)
    tissue = [develop(train[g]) for g in schools(train)]
    n = len(truth)
    packets = np.array([examine(tissue[0], row.__getitem__)[0].emit() for row in truth])
    out = dict(seed=seed, trials=n, source_words=len(np.unique(packets,axis=0)))
    row = np.arange(n)
    pos = row % 12
    damage = np.zeros((n, 12, 3), bool)
    damage[row,pos,(row//12)%2] = True
    double = damage.copy()
    double[row,pos,:2] = True
    all_three = double.copy()
    all_three[row,pos,2] = True
    forward = cloud(seed)
    back = cloud(seed+200)
    examples = practice(forward, seed)
    agent = school(tissue[1], seed, examples, rails=2)
    full = school(tissue[1], seed, examples)
    high = school(tissue[1], seed, examples, cost=1.1, rails=2)
    clean = sense(forward, packets, np.zeros_like(damage), 30)
    single = sense(forward, packets, damage, 30)
    both = sense(forward, packets, double, 30)
    sub = sense(forward, packets, all_three, 30)
    def listen(name, obj, data, rails=2):
        mask = request(obj, data[:,:,:rails])
        out[name] = dict(asks=int(mask.sum()), on_target=int(mask[row,pos].sum()), **score(obj,truth))
        return mask
    listen("clean", agent, clean)
    listen("no_practice", Listener(tissue[1],seed), single)
    listen("high_cost_clean", high, clean)
    listen("high_cost", high, single)
    high.weights = agent.weights.copy()
    listen("transplant", high, single)
    listen("coherent_pair", agent, both)
    listen("coherent_all", full, sub, 3)
    shuffled = both.copy()
    shuffled[:,:,2] = np.roll(shuffled[:,:,2],1,axis=0)
    listen("shuffled_reference", full, shuffled, 3)
    listen("reference_clean", full, clean, 3)
    extra = listen("reference", full, both, 3)
    full.hear(reply(forward,back,packets,extra,31))
    out["reference_repaired"] = score(full, truth)
    mask = listen("single", agent, single)
    out["fixed_first_rail"] = int((single[:,:,0] == packets).all(1).sum())
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"pending.npz"
        agent.save(path)
        # Intervene on the request only. Same trials, same clocks and noise.
        for mode, q, fault in [("shifted",np.roll(mask,1,axis=1),None),
                              ("severed",np.zeros_like(mask),None),
                              ("persistent",mask,damage),("answered",mask,None)]:
            obj = Listener.load(path)
            answer = reply(forward, back, packets, q, 32, fault)[:,:,:2]
            obj.hear(answer)
            out[mode] = score(obj,truth)
        agent.hear(answer)
        assert np.array_equal(agent.activity, obj.activity)
        out["restart"] = True
    # Fresh sender and a fresh receiver. Never substitute a target for missing output.
    ready = agent.answers()
    complete = np.array([f is not None for f in ready])
    out["blocked"] = int((~complete).sum())
    if complete.any():
        second = np.array([f.emit() for f in ready if f is not None])
        other = cloud(seed+100)
        learner = school(tissue[2],seed+100,practice(other,seed+100),rails=2)
        burst = np.zeros_like(damage)
        for k in range(4):
            burst[row,(pos+k)%12,0] = True
        got = sense(other, second, burst[complete], 33)
        pending = request(learner, got[:,:,:2])
        out["burst_asks"] = int(pending.sum())
        learner.hear(reply(other,back,second,pending,34)[:,:,:2])
        out["second"] = score(learner,truth[complete])
    return out


if __name__ == "__main__":
    print(json.dumps([measure(seed) for seed in range(77,80)],indent=2))

