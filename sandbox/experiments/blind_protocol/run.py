"""Run from this directory. CPU only."""
import json
from itertools import product
from pathlib import Path
import numpy as np
import torch
from torch import nn

torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)
pairs=np.array(list(product(range(3),repeat=2)))
questions=np.arange(2)
N=16

class LM(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb=nn.Embedding(25,24)
        self.gru=nn.GRU(24,48,batch_first=True)
        self.head=nn.Linear(48,25)
    def forward(self,x):
        return self.head(self.gru(self.emb(x))[0])

def school(seed):
    # Local grammar: opener, first noun, second noun, question, reply.
    # Distinct reply tokens from the input nouns. Each pupil permutes all IDs.
    rng=np.random.default_rng(seed)
    torch.manual_seed(seed)
    vocab=rng.permutation(25)
    lines=np.array([[s,a+9,b+12,q+15,17+q*3+(a,b)[q]]
                    for a,b in pairs for s in range(9) for q in questions])
    x=torch.tensor(vocab[lines],dtype=torch.long)
    held=(lines[:,0]==np.arange(len(lines))//18)
    net=LM()
    opt=torch.optim.Adam(net.parameters(),lr=.015)
    train=x[~held]
    for _ in range(180):
        logits=net(train[:,:-1])
        loss=nn.functional.cross_entropy(logits.flatten(0,1),train[:,1:].flatten())
        opt.zero_grad()
        loss.backward()
        opt.step()
    net.requires_grad_(False).eval()
    # Cache actual frozen next-token predictions on the complete grammar.
    guess=net(x[:,:-1])[:,-1].argmax(1).numpy()
    correct=guess==x[:,-1].numpy()
    torch.save(dict(weights=net.state_dict(),vocab=vocab.tolist()),f'lm{seed}.pt')
    return guess.reshape(9,9,2),vocab,dict(train=correct[~held].mean(),held=correct[held].mean())

def sample(scores,g):
    p=np.exp(scores-scores.max(1,keepdims=True))
    p/=p.sum(1,keepdims=True)
    choice=(p.cumsum(1)<g.random((len(p),1))).sum(1)
    return choice,p

def update(logits,row,choice,p,reward):
    # Local score function estimate. Fixed baseline is random success.
    grad=-p
    grad[np.arange(len(p)),choice]+=1
    np.add.at(logits,row,.045*(reward[:,None]-1/3)*grad)

def play(seed):
    a,_,aa=school(2*seed)
    b,v,bb=school(2*seed+1)
    # Index sender policy solely by the two predicted private tokens.
    key=a[:,:,0]*25+a[:,:,1]
    # Receiver actions are concrete noun pairs in private token order.
    order=np.argsort(v[9+pairs[:,0]]*25+v[12+pairs[:,1]])
    g=np.random.default_rng(1000+seed)
    send=g.normal(0,.1,(625,N))
    recv=g.normal(0,.1,(N,9))
    expected=v[17+questions*3+pairs]
    def probes():
        msg=send[key.diagonal()].argmax(1)
        # Fixed receiver opener. The same question can be asked under every symbol.
        reply=b[order[recv.argmax(1)],0]
        return msg,reply
    def score():
        m,r=probes()
        return (r[m]==expected).mean()
    progress={0:score()}
    for t in range(1,3001):
        i=g.integers(9,size=96)
        s=(i+g.integers(1,9,size=len(i)))%9
        row=key[i,s]
        m,p=sample(send[row],g)
        action,u=sample(recv[m],g)
        q=g.integers(2,size=len(i))
        reward=(b[order[action],0,q]==expected[i,q])
        update(send,row,m,p,reward)
        update(recv,m,action,u,reward)
        if t in (100,500,1500,3000):
            progress[t]=score()
    np.savez(f'interface{seed}.npz',send=send,recv=recv,order=order)
    msg,reply=probes()
    i,j,q=np.where(pairs[:,None,:]!=pairs[None,:,:])
    # All ordered changes to a different target value for the same question.
    donor=(reply[msg[j],q]==expected[j,q])
    trace=[]
    for k in range(9):
        trace.append(dict(world=pairs[k].tolist(),sender_tokens=a[k,k].tolist(),
                          symbol=int(msg[k]),receiver_tokens=reply[msg[k]].tolist(),
                          wanted=expected[k].tolist()))
    data=dict(seed=seed,sender=aa,receiver=bb,accuracy=progress,
              distinct=len(set(msg)),by_question=(reply[msg]==expected).mean(0).tolist(),
              shuffled_exact=(reply[msg][:,None,:]==expected[None,:,:]).mean(),
              donor_match=donor.mean(),changed=(reply[msg[j],q]!=reply[msg[i],q]).mean(),
              trace=trace)
    print(seed,progress,data['distinct'],flush=True)
    return data,msg,reply,expected

if __name__=='__main__':
    runs=[play(s) for s in [11,22,33]]
    for data,msg,_,_ in runs:
        data['with_receivers']={other['seed']:(reply[msg]==target).mean()
                                for other,_,reply,target in runs}
    Path('first.json').write_text(json.dumps([r[0] for r in runs],indent=2))
