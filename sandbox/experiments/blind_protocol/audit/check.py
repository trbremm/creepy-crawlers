"""Replay checkpoints directly, then test every two-wire exchange."""
from pathlib import Path
import hashlib, json
from itertools import combinations
import numpy as np
import torch

root = Path(__file__).resolve().parents[1]
torch.set_num_threads(1)
for line in (root/'audit/frozen.txt').read_text().splitlines():
    digest, name = line.split()
    assert hashlib.sha256((root/name).read_bytes()).hexdigest().upper() == digest

@torch.no_grad()
def interrogate(seed, contexts):
    saved = torch.load(root/f'lm{seed}.pt', map_location='cpu', weights_only=True)
    vocab = np.array(saved['vocab'])
    w = saved['weights']
    gru = torch.nn.GRU(24, 48, batch_first=True)
    gru.load_state_dict({k[4:]:v for k,v in w.items() if k.startswith('gru.')})
    prompts = [[s,9+x,12+y,15+q] for s,x,y in contexts for q in (0,1)]
    h = gru(w['emb.weight'][torch.tensor(vocab[prompts])])[0][:,-1]
    answers = (h @ w['head.weight'].T + w['head.bias']).argmax(1)
    return answers.numpy().reshape(-1,2), vocab

for record in json.loads((root/'first.json').read_text()):
    seed = record['seed']
    table = np.load(root/f'interface{seed}.npz')
    worlds = np.array([divmod(i,3) for i in range(9)])
    tokens,_ = interrogate(2*seed, [(i,*w) for i,w in enumerate(worlds)])
    sent = table['send'][tokens @ [25,1]].argmax(1)
    actions = table['order'][table['recv'].argmax(1)]
    replies,v = interrogate(2*seed+1, [(0,*worlds[i]) for i in actions])
    decoded = np.argsort(v)[replies] - [17,20]
    assert np.array_equal(decoded,worlds[actions])
    assert sent.tolist() == [t['symbol'] for t in record['trace']]
    base = decoded[sent]
    hits = (base == worlds).sum(0)
    assert hits.sum() == round(18*record['accuracy']['3000'])
    print('seed',seed,'correct per question',hits,'of 9')
    print('world -> symbol -> answer')
    for w,m,r in zip(worlds,sent,base):
        print(w,m,r)
    outcomes = {}
    for a,b in combinations(range(16),2):
        wire = np.arange(16)
        wire[[a,b]] = [b,a]
        received = wire[sent]
        assert np.array_equal(decoded[wire[received]],base)
        if a in sent and b in sent:
            loss = tuple((hits-(decoded[received]==worlds).sum(0)).tolist())
            outcomes.setdefault(loss,[]).append((a,b))
    print('120 swaps reversed. Active swaps by losses, count and first example')
    for loss,swaps in sorted(outcomes.items()):
        print(loss,len(swaps),swaps[0])
    print('worlds inaccessible even with free symbol choice',
          [w.tolist() for w in worlds if not (decoded==w).all(1).any()])
