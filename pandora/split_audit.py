"""Audit timing and channel selection on untouched learners."""
import json
import numpy as np
import numpy.testing
from .split_contest import fit, recipe, sleep_split, later, disconnect, HELD, ROOT
from volumes.sleep_split import ChannelContest
from .reinforcers import TOUCH,schedule
from .split_train import Exam


def audit():
    disconnect()
    board = sleep_split.develop(sleep_split.contest(recipe()))
    saved = json.loads((ROOT/"contest.json").read_bytes())
    totals = []
    for row in saved["rows"]:
        seed,swap = row["seed"],row["swap"]
        models,train,ctx = fit(board,seed,swap)
        m = models["selected"]
        test,x = later(seed,swap)
        # Reconstruct the address independently with only pressure packets.
        # No delivery or recovery has occurred at this point.
        g = m.reader.gate
        g.boredom,g.reach = 0.,1.  # downstream motor inputs, after encoding
        codes = []
        for cue in [0,1]:
            first = (1.,0.) if cue==0 else (0.,1.)
            for p in ((.5,.5),first,first[::-1],(.5,.5)):
                g.pressure(p,np.array([.9,.2]))
            g.pressure((0.,0.),np.array([.9,.2]))
            codes.append(g.address.ravel().copy())
        for data,inputs,plan in ((train,ctx,list(schedule(seed))),(test,x,Exam.extra(seed))):
            for event,context,(booth,_,signal,_) in zip(data,inputs,plan):
                j = 1-booth if swap and booth<2 else booth
                assert tuple(event[:2])==TOUCH[j]
                assert np.array_equal(codes[signal if event[4] else 0],context[19:])
            np.testing.assert_array_equal(inputs[4:,17:19],data[:-4,5:])
            np.testing.assert_array_equal(inputs[1:,:5],data[:-1,:5])
            np.testing.assert_array_equal(inputs[1:,5:17],inputs[:-1,19:])
        # Reversing all channels tests order even though port scales differ.
        flipped = ChannelContest(m.reader,m.law,"selected")
        flipped.sleep(train,ctx[:,::-1])
        a = test[:,:5]
        predicted = m.predict(a,x)[0]
        reversed_result = flipped.predict(a,x[:,::-1])[0]
        np.testing.assert_allclose(predicted,reversed_result,rtol=0,atol=1e-12)
        # Freeze the actual selected maps and reload them without fitting.
        blank = ChannelContest(m.reader,m.law,"selected")
        raw = json.dumps([[list(a),{k:v.tolist() for k,v in model.items()}] for a,model in m.maps.items()])
        blank.maps = {tuple(addr):{k:np.asarray(v) for k,v in model.items()} for addr,model in json.loads(raw)}
        np.testing.assert_array_equal(predicted,blank.predict(a,x)[0])
        score = ((predicted-test[:,5:] @ m.reader.axis.T)**2).mean(axis=1)
        np.testing.assert_allclose(score,row["error"]["selected"],rtol=0,atol=1e-14)
        totals.append((seed,swap,sum(j>=19 for j in m.winners.values()),
                       sum(0<=j<12 for j in flipped.winners.values())))
    print("Original and reversed pressure winners",totals)


if __name__=="__main__":
    audit()
