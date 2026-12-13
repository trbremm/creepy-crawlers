"""Supervised radial transducer. Runtime receives only a byte stream and reset."""
import string
import numpy as np
import torch
import volume_reader as v
from volume_reader import b, d, lib

torch.set_num_threads(1)
STEPS = 650
# Seven ASCII bits and eight state channels are patches on successive shells.
RADII = np.arange(1,16,dtype=float)
CENTRES = np.arange(.5,16,.75)
DENSITIES = (.5,1,1.5,2,3)


def links(rng,density):
    n = round(8*density)
    fields = np.zeros((15,n,3))
    fields[np.arange(15),:,np.arange(15)%3] = RADII[:,None]
    fields += rng.normal(0,.05,fields.shape)
    cells = rng.normal(0,.05,(n,3))
    dist = np.linalg.norm(fields[None]-cells[:,None,None],axis=-1)
    return np.exp(-((dist[...,None]-CENTRES)/.68)**2).mean(2)


def lessons():
    # Teacher only. Even/odd states key/value, 6 command and 7 query.
    letters = string.ascii_letters+string.digits+'_'
    for s in range(8):
        for c in ' \t\r\n':
            yield s,ord(c),s,0
        if s in (0,2,4,6):
            yield s,ord('>'),s,0
        if s in (0,2,4,7):
            for c in letters:
                yield s,ord(c),s,1+s//2
        if s in (0,2,4):
            yield s,ord('='),s+1,0
        elif s in (1,3,5):
            for i in (0,1):
                yield s,48+i,s+1,4+s+i
        elif s==6:
            for c in 'print':
                yield s,ord(c),s,0
            yield s,ord('('),7,0
        else:
            yield s,ord(')'),7,0


def inputs(s,c):
    return np.concatenate([((c[:,None]>>np.arange(7))&1)*2-1,np.eye(8)[s]],axis=1)


def train(seed):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    s,c,t,a = np.array(list(lessons())).T
    x = torch.Tensor(inputs(s,c))
    targets = [torch.LongTensor(k) for k in (t,a)]
    p = {k:(torch.randn(*shape)*.35).requires_grad_() for k,shape in
         dict(curves=(len(CENTRES),40),bias=(40,),read=(40,19)).items()}
    opt = torch.optim.Adam(p.values(),lr=.025)
    for _ in range(STEPS):
        basis = torch.Tensor(links(rng,rng.choice([.5,1,2,3])))
        h = torch.tanh(x @ (basis @ p['curves']) + p['bias'])
        logits = h.mean(0) @ p['read']
        loss = sum(torch.nn.functional.cross_entropy(z,y)
                   for z,y in zip(logits.split([8,11],1),targets))
        opt.zero_grad()
        loss.backward()
        opt.step()
    return p


def infer(p,basis,s,c):
    h = np.tanh(inputs(s,c) @ (basis @ p['curves']) + p['bias'])
    z = h.mean(0) @ p['read']
    return z[:,:8].argmax(1), z[:,8:].argmax(1)


def compile_cell(p):
    # Evaluate all possible electrical inputs from weights alone, including
    # invalid transitions. No grammar, samples or target outputs consulted.
    s,c = np.indices((8,128)).reshape(2,-1)
    return np.stack(infer(p,links(np.random.default_rng(111),1),s,c),1).reshape(8,128,2)


def scan(cell,text):
    state = 0
    tape = np.zeros((4,v.WIDTH),np.uint8)
    head = [0]*4
    values = np.full(3,-1)
    pulses = []
    for byte in text.encode('ascii'):
        state,cmd = cell[state,byte]
        pulses.append(int(cmd))
        if 1 <= cmd <= 4:
            i = cmd-1
            if head[i] >= v.WIDTH:
                raise ValueError('Tape overflow')
            tape[i,head[i]] = byte
            head[i] += 1
        elif cmd >= 5:
            i,bit = divmod(cmd-5,2)
            values[i] = bit
    return tape,values,pulses


def consume(records):
    tape = np.unpackbits(np.stack([r[0] for r in records]),axis=-1)
    values = np.stack([r[1] for r in records])
    return v.read_bits(v.cell(v.load('hive_reader_s11'),v.basis()),
                       v.cell(v.load('hive_branch_s11'),b.deployment()),
                       tape[:,:3],values,tape[:,3])
