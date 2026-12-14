"""Load frozen parts and replay messages. Optional seed, world and symbol."""
import sys
import json
import numpy as np
import torch
from run import LM,pairs

def load(seed):
    d=torch.load(f'lm{seed}.pt',map_location='cpu',weights_only=True)
    net=LM()
    net.load_state_dict(d['weights'])
    return net.eval(),np.array(d['vocab'])

@torch.no_grad()
def ask(part,i,s):
    net,v=part
    a,b=pairs[i]
    prefix=v[[[s,a+9,b+12,15],[s,a+9,b+12,16]]]
    return net(torch.tensor(prefix,dtype=torch.long))[:,-1].argmax(1).numpy()

for record in json.load(open('first.json')):
    seed=record['seed']
    if len(sys.argv)>1 and seed!=int(sys.argv[1]): continue
    sender=load(seed*2)
    receiver=load(seed*2+1)
    policy=np.load(f'interface{seed}.npz')
    for i,trace in enumerate(record['trace']):
        if len(sys.argv)>2 and i!=int(sys.argv[2]): continue
        x,y=ask(sender,i,i)
        sent=policy['send'][25*x+y].argmax()
        heard=int(sys.argv[3]) if len(sys.argv)>3 else sent
        action=policy['order'][policy['recv'][heard].argmax()]
        out=ask(receiver,action,0)
        if heard==sent:
            assert sent==trace['symbol'] and out.tolist()==trace['receiver_tokens']
        print(seed,pairs[i],'sent',sent,'heard',heard,'receiver prefix nouns',pairs[action],
              'answers',out,'expected',trace['wanted'])
