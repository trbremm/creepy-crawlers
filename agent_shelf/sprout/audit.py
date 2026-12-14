"""Replay paired interventions on stored siblings without fitting."""
import json
import torch
from sprout import ROOT, examples, load, complete, VOCAB, COLORS


def mixed(role):
    rows = examples([0,1,2,3,4,6,7],role)
    new_a = (rows[:,3]-rows[:,1])%8 >= 6
    new_b = (rows[:,7]-rows[:,5])%8 >= 6
    return rows[new_a ^ new_b]


@torch.no_grad()
def audit(path,seed):
    r,(stem,a,b,gate,_) = load(path,seed)
    x = mixed('first')[:3,:11]
    for branch in [stem,a,b]:
        torch.testing.assert_close(branch(x)[:,:6],branch(x[:,:6]))
    assert torch.equal(stem.word.weight,a.word.weight)
    assert torch.equal(stem.word.weight,b.word.weight)
    counts = dict(seed=seed,parameters=sum(p.numel() for m in [a,b,gate] for p in m.parameters()),
                  shared_embedding=a.word.weight.numel())
    for name,evidence in [('original',lambda role:examples([6,7],role)),('mixed',mixed)]:
        rows = [evidence(role) for role in r['genome']['copy']]
        assert torch.equal(rows[0][:,:9],rows[1][:,:9])
        base = [complete([a,b],gate,z[:,:11]) for z in rows]
        gold = [z[:,11:13] for z in rows]
        exact = [(y==g).all(1) for y,g in zip(base,gold)]
        both = exact[0] & exact[1]
        scores = dict(n=len(both),graft=[int(m.sum()) for m in exact],both=int(both.sum()))
        for i,branch in enumerate([a,b]):
            role = r['genome']['copy'][i]
            single = complete([branch],None,rows[i][:,:11])
            single_ok = (single==gold[i]).all(1)
            switched = [complete([a,b],gate,z[:,:11],i) for z in rows]
            target = gold[i].clone()
            target[:,1] = VOCAB.index(COLORS[0])+(target[:,1]-VOCAB.index(COLORS[0])+1)%8
            follows = (switched[i]==target).all(1)
            stable = (switched[1-i]==base[1-i]).all(1)
            scores[role] = dict(alone=int(single_ok.sum()),
                broken=int((single_ok & ~exact[i]).sum()),rescued=int((~single_ok & exact[i]).sum()),
                selective=int((both & follows & stable).sum()),
                opposite_changed=int((~stable).sum()))
        counts[name] = scores
    return counts


if __name__ == '__main__':
    torch.set_num_threads(1)
    results = {name:[audit(ROOT/name,s) for s in (11,29,47)] for name in ['frozen','narrow']}
    reference = ROOT/'audit.json'
    if reference.exists():
        assert json.loads(reference.read_text()) == results
    else:
        with reference.open('x') as out:
            json.dump(results,out,indent=2)
    for name,lines in results.items():
        for line in lines:
            print(name,line)
