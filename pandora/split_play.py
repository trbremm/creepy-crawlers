"""Read one later visit twice while replacing just the contact trace."""
import argparse
import numpy as np
from .split_contest import fit, recipe, sleep_split, later, disconnect, HELD


def play(seed,swap,mix,visit):
    disconnect()
    board = sleep_split.develop(sleep_split.contest(recipe()))
    models,train,ctx = fit(board,seed,swap)
    m = models["selected"]
    test,x = later(seed,swap)
    for i,a in enumerate(test[:,:5]):
        if visit is not None and visit!=i:
            continue
        j = m.winners.get(tuple(a),-1)
        if j<19 and visit is None:
            continue
        seen = (train[:,:5]==a).all(axis=1)
        other = seen & ~(ctx[:,19:]==x[i,19:]).all(axis=1)
        if not other.any():
            continue
        alt = x[i].copy()
        alt[19:] += mix*(ctx[other,19:][0]-alt[19:])
        inputs = np.stack((x[i],alt))
        address = np.stack((a,a))
        pool = m.predict(address,inputs,"pool")[0][0]
        pred,active = m.predict(address,inputs)
        print("Visit after sleep (zero-based)",i,"address",a,"sleep examples",int(seen.sum()))
        print("Channel (zero-based)",j,"active sites",int(active[0].sum()))
        if j>=0:
            print("Input seen and exchanged",inputs[:,j])
        truth = test[i,5:] @ m.reader.axis.T
        print("Realized need change",test[i,5:])
        for name,value in zip(("Pooled","Seen","Changed input"),(pool,*pred)):
            print(name,"estimated need change",np.linalg.lstsq(m.reader.axis,value,rcond=None)[0],
                  "MSE against recorded event",np.mean((value-truth)**2))
        return
    print("No matching visit with alternative contact.")


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,choices=[s for s,_ in HELD],default=1771)
    p.add_argument("--swap",type=int,choices=(0,1),default=0)
    p.add_argument("--mix",type=float,default=1.)
    p.add_argument("--visit",type=int)
    args = p.parse_args()
    if not 0<=args.mix<=1:
        p.error("Choose a fraction from zero to one")
    play(**vars(args))
