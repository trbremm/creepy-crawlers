"""Frozen comparisons, controls and closed-loop use probes."""
from concurrent.futures import ThreadPoolExecutor
import sys
import torch
import numpy as np
from .horizon_transfer import OUT, read, save
from .horizon_memory import (FRESH, PRIMARY, PAIR, Window, genes, pool, protect,
                             query, score, targets, write)
from .horizon_lives import simulate


def controls(board,data,net):
    swap = write(board,data,swap=True)
    np.testing.assert_array_equal(net.rest[0],swap.rest[0])
    np.testing.assert_array_equal(net.rest[1],-swap.rest[1])
    straight = write(board,data,straight=True)
    exchanged = write(board,data,shift=9)
    blank = Window(board)
    t = targets(data)
    other = targets(data[9:]+data[:9])
    def test(mask):
        y = query(net,data,mask)
        one = query(net,data,mask,sign=-1)
        two = query(swap,data,mask,sign=-1)
        np.testing.assert_array_equal(one,query(swap,data,mask))
        np.testing.assert_array_equal(y,two)
        common = query(straight,data,mask)
        np.testing.assert_array_equal(common[:,:,1],0)
        z = query(exchanged,data,mask)
        leak = float(abs(y[:,:,1]-z[:,:,1]).max())
        assert leak < 1e-12
        margin = ((y[:,:,0]-z[:,:,0])*(t[:,:,0]-other[:,:,0])).sum(axis=-1)
        return dict(normal=score(y,t), one=score(one,t), two=score(two,t),
                    straight=score(np.repeat(common[:,:,:1]/2,2,axis=2),t),
                    blank=score(query(blank,data,mask),t),
                    wrong=score(query(net,data,mask,shift=7),t),
                    exchanged_correct=int((margin>1e-12).sum()), felt_change=leak)
    return [test(m) for m in [()]+PRIMARY+PAIR]


def audit(seed,boards):
    data, fine = simulate(boards["fine"],seed)
    if boards["fine"]["seam"] == boards["staged"]["seam"]:
        live = fine
    else:
        _, live = simulate(boards["staged"],seed)
    arms = {}
    t = targets(data)
    for name,b in boards.items():
        net = write(b,data)
        def test(m):
            return score(query(net,data,m),t)
        singles = [test(m) for m in PRIMARY]
        arms[name] = dict(full=test(()), partial=pool(singles), singles=singles,
                          double=test(PAIR[0]), familiar=test((5,)))
        if name == "staged":
            checks = controls(b,data,net)
    return dict(arms=arms,controls=checks,fine=fine,staged=live,episodes=list(map(list,data)))


def run(verify):
    torch.set_num_threads(1)
    frozen = read(OUT/"freeze.json")
    assert frozen["rules"] == (OUT/"PREDICTION.md").read_text()
    assert frozen["seeds"] == list(FRESH) and frozen["primary"] == [list(m) for m in PRIMARY]
    assert frozen["challenge"] == [list(m) for m in PAIR]
    boards = {k:genes.grow(frozen[k]) for k in ("fine","broad","material","flat4","flat","staged")}
    with ThreadPoolExecutor(3) as pool_workers:
        lives = dict(zip(map(str,FRESH),pool_workers.map(lambda s:audit(s,boards),FRESH)))
    scores = {k:{m:pool([r["arms"][k][m] for r in lives.values()])
                 for m in ("full","partial","double","familiar")} for k in boards}
    for k in boards:
        scores[k]["violations"] = protect(scores["fine"],None,scores[k])
        for m in ("partial","double"):
            delta = [r["arms"]["staged"][m]["correct"]-r["arms"][k][m]["correct"]
                     for r in lives.values()]
            scores[k][m]["staged_minus_arm"] = delta
            scores[k][m]["win_tie_loss"] = [sum(x>0 for x in delta),
                                            delta.count(0),sum(x<0 for x in delta)]
    save("fresh",dict(scores=scores,lives=lives),verify)


if __name__ == "__main__":
    run("--verify" in sys.argv)
