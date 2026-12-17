"""School the local signed interaction on a small discrete alphabet."""
import json
import random

from .escher_elements import SITE, HOME, restore
from .escher_school import offline, dump
from mendel import escher

OUT = HOME/"material"


def train(seed):
    board = escher.grow(escher.scenes(seed))
    rng = random.Random(seed)
    alphabet = [(a,b,a+b) for a in range(7) for b in range(7)]
    lessons = [r for _ in range(32) for r in rng.sample(alphabet,len(alphabet))]
    queries = [[a,b] for a,b,_ in alphabet]
    trials = [dict(lessons=lessons,exam=queries),dict(exam=queries)]
    trained,naive = offline(board,trials)
    saved = trained["state"]
    if seed==11:
        path = OUT/"pupil.json"
        path.write_text(json.dumps(dict(gene=board["gene"],state=saved),
                                   separators=(",",":"))+"\n",encoding="utf8",newline="\n")
        board,saved = restore(path)
        script = "// python -m pandora.escher_interference\nconst wavePupil="
        script += json.dumps(dict(board=board,state=saved),separators=(",",":"))+";\n"
        (SITE/"wave.js").write_text(script,encoding="utf8",newline="\n")
    replay,invert,cut = offline(board,[dict(saved=saved,exam=queries),
        dict(saved=saved,exam=[[a,6-b] for a,b in queries]),
        dict(saved=saved,probe=dict(inputs=queries,cut=dict(muteMotor=True)))])
    assert replay["state"]==saved and replay["actions"]==trained["actions"]
    assert all(f["action"]==0 for f in cut["fields"])

    def hits(run):
        return sum(t==choice for (_,_,t),choice in zip(alphabet,run["actions"],strict=True))

    return dict(seed=seed,trials=len(lessons),cases=len(queries),replay=hits(replay),
                naive=hits(naive),inverted=hits(invert),mutedOutput=0,
                opposite=[replay["actions"][7*a+6-a]-6 for a in range(7)])


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    stats = [train(seed) for seed in (11,29,47)]
    dump(OUT/"school.json",stats)
    print(stats)
