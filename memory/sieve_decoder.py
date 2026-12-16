"""Binary stream. First byte selects a fixed predictor or 255 for adaptive."""
from math import comb

N = 128
# Each tuple specifies positions to XOR. Empty predicts zero.
BANK = [(), (1,), (8,), (9,), (13,), (8,13,21)]
WIDTH = [(comb(N,k)-1).bit_length() for k in range(N+1)]

def predict(x,i,arm):
    y=0
    for lag in BANK[arm]:
        if i>=lag:
            y ^= x[i-lag]
    return y

def choose(x,i,mode):
    if mode!=255:
        return mode
    def loss(a):
        return sum(x[j]^predict(x,j,a) for j in range(max(0,i-N),i))
    return min(range(len(BANK)),key=loss)

def decode(bits):
    pos=0
    def take(n):
        nonlocal pos
        pos+=n
        return int(bits[pos-n:pos] or '0',2)
    mode=take(8)
    x=[]
    while pos<len(bits):
        arm=choose(x,len(x),mode)
        if take(1):
            x.extend(take(1) for _ in range(N))
            continue
        k=take(8)
        rank=take(WIDTH[k])
        errors=[0]*N
        for j in reversed(range(N)):
            if k and comb(j,k)<=rank:
                errors[j]=1
                rank-=comb(j,k)
                k-=1
        for e in errors:
            x.append(e^predict(x,len(x),arm))
    return x
