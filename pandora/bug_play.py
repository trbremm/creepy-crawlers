"""Run a new two-food trial with a trained Seebug and compare interventions."""
import argparse
import json
from .bug_consequence import LAB, worker, world, measure, targets
from .seam_port import edit_stream


RECOVERED={"weak":11,"stable":47,"reversal":47,"later":29,"continued":29}


def play(lesson,seed,cue,edits):
    path=LAB/f"{seed}-{lesson}.json"
    if lesson in RECOVERED:
        seed=RECOVERED[lesson]
        path=LAB.parent/"seebug-recovery"/f"{lesson}.json"
    state=json.loads(path.read_bytes())
    scene=world(seed,8)
    if edits:
        stream=edit_stream("00",edits)
        stream[0]*=2
        scene.update(stream=stream,ticks=len(stream)+100)
    want=targets(scene["stream"],cue,lesson in ("reverse","budget","temporary","weak","stable"))[0]
    with worker(state) as c:
        base=c(arena=dict(scene,arm="original",cue=None))["trace"]
        print("Previous eyes and side requested",want)
        for arm in ("original","live","memoryCut","cross"):
            trace=base if arm=="original" else c(arena=dict(scene,arm=arm,cue=cue))["trace"]
            score=measure(trace,base,scene,want)
            print(arm,"recalled",score["recall"],"source reached",score["source"],
                  "at tick",score["arrival"],"first changed eye tick",score["changed"]["eye"])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--lesson",choices=("ordinary","reverse","shuffled","budget","temporary",*RECOVERED),default="ordinary")
    p.add_argument("--seed",type=int,choices=(11,29,47),default=11)
    p.add_argument("--cue",choices=("K","M"),default="K")
    p.add_argument("--edits",choices=("E0","W0","E1","W1"),nargs="+")
    a=p.parse_args()
    if a.lesson in ("budget","temporary") and a.seed!=11:
        p.error("the continuation belongs to founder 11")
    play(a.lesson,a.seed,a.cue,a.edits)
