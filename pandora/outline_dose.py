"""Use the same number of lessons with large breaks in place of small ones."""
from .outline import rectangles, SEEDS, AUDIT, HOME, escher, sketch, run, save
from .outline_plate import load,replay


def main():
    frozen=load("piece-29")
    moves=[dict(move=m) for m in frozen["test"]["moves"]]
    pages=[replay(moves,n) for n in (13,14)]
    pair=[dict(lesson=rectangles(),wide="piece",repeat=b) for b in (True,False)]
    groups=[[],[]]
    for seed in (*SEEDS,*AUDIT):
        organ=escher.grow(escher.retina(seed))
        for g,state in zip(groups,run(organ,pair,outline=True),strict=True):
            g.append(dict(organ=organ,state=state))
    assert [g["state"] for g in groups[1][3:]]==frozen["fine"]
    votes=run(sketch.grow(frozen["gene"]),[dict(eyes=[],fine=g,wide="piece",read=pages)
                                          for g in groups],outline=True)
    print(votes)
    save(HOME/"dose.json",dict(repeated=votes[0],small=votes[1]))


if __name__=="__main__":
    main()
