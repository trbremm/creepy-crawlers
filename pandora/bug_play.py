"""Run a new two-food trial with a trained Seebug and compare interventions."""
import argparse
import json
from .bug_consequence import LAB, worker, world, measure, targets
from .seam_port import edit_stream


RECOVERED={"weak":11,"stable":47,"reversal":47,"later":29,"continued":29}


LEARNED={"learned-weak":11,"learned-healthy":29,"learned-late":29,"learned-fresh":11}


CONTEXT={**{key.replace("learned-", "context-"): seed for key,seed in LEARNED.items()},
         "context-hold":29}


RELEASE={**{key.replace("context-", "release-"): seed for key,seed in CONTEXT.items()},
         "release-final":29}


SUSTAINED={**{key.replace("release-", "sustained-"): seed for key,seed in RELEASE.items()},
           "sustained-test":11}


TREND={"trend-weak":11, "trend-healthy":29, "trend-earlier":11, "trend-reserved":29}


SWITCH={**{k.replace("trend-", "switch-"):v for k,v in TREND.items()}, "switch-test":29}


PRICE={"price-weak":11, "price-healthy":29, "price-reserved":29, "price-final":11}


DIFFICULTY={"difficulty-"+k:v for k,v in (("weak",11), ("other",11), ("easy",29),
                                           ("hard",29), ("damage",29), ("both",29))}


GRADED={"graded-stable":29, "graded-partial":29, "graded-severe":29}


TRUTH={"truth-weak":11,"truth-changed":29,"truth-noise":29,"truth-silent":29}


GUARD={k.replace("truth-", "guard-"):seed for k,seed in TRUTH.items()}
SEARCH={k.replace("truth-", "search-"):seed for k,seed in TRUTH.items()}


RENEW={k.replace("truth-", "renew-"):seed for k,seed in TRUTH.items()}


def play(lesson,seed,cue,edits):
    path=LAB/f"{seed}-{lesson}.json"
    if lesson in RECOVERED:
        seed=RECOVERED[lesson]
        path=LAB.parent/"seebug-recovery"/f"{lesson}.json"
    if lesson in LEARNED:
        seed=LEARNED[lesson]
        path=LAB.parent/"seebug-learned"/(lesson.split("-")[1]+".json")
    if lesson in CONTEXT:
        seed=CONTEXT[lesson]
        path=LAB.parent/"seebug-learned/context"/(lesson.split("-")[1]+".json")
    if lesson in TREND:
        seed=TREND[lesson]
        path=LAB.parent/"seebug-trend"/(lesson.split("-")[1]+".json")
    if lesson in SWITCH:
        seed=SWITCH[lesson]
        path=LAB.parent/"seebug-trend/transitions"/(lesson.split("-")[1]+".json")
    if lesson in PRICE:
        seed=PRICE[lesson]
        path=LAB.parent/"seebug-trend/price"/(lesson.split("-")[1]+".json")
    if lesson in DIFFICULTY:
        seed=DIFFICULTY[lesson]
        path=LAB.parent/"seebug-difficulty"/(lesson.split("-")[1]+".json")
    if lesson in GRADED:
        seed=GRADED[lesson]
        path=LAB.parent/"seebug-difficulty/graded"/(lesson.split("-")[1]+".json")
    if lesson in TRUTH:
        seed=TRUTH[lesson]
        path=LAB.parent/"seebug-truth"/(lesson.split("-")[1]+".json")
    if lesson in GUARD or lesson in SEARCH:
        seed=(GUARD if lesson in GUARD else SEARCH)[lesson]
        group="guard" if lesson in GUARD else "transfer"
        path=LAB.parent/"seebug-truth"/group/(lesson.split("-")[1]+".json")
    if lesson in RENEW:
        seed=RENEW[lesson]
        path=LAB.parent/"seebug-truth/renew"/(lesson.split("-")[1]+".json")
    if lesson in SUSTAINED:
        seed=SUSTAINED[lesson]
        path=LAB.parent/"seebug-learned/context/sustained.json"
        state=json.loads(path.read_bytes())["states"][lesson.split("-")[1]]
    elif lesson in RELEASE:
        seed=RELEASE[lesson]
        path=LAB.parent/"seebug-learned/context/release.json"
        state=json.loads(path.read_bytes())["states"][lesson.split("-")[1]]
    else:
        state=json.loads(path.read_bytes())
    scene=world(seed,8)
    if edits:
        stream=edit_stream("00",edits)
        stream[0]*=2
        scene.update(stream=stream,ticks=len(stream)+100)
    reverse=lesson in GRADED or lesson in DIFFICULTY or lesson in ("reverse","budget","temporary") or lesson.split("-")[-1] in ("weak","healthy","stable")
    if lesson in TRUTH or lesson in GUARD or lesson in SEARCH or lesson in RENEW:
        reverse=not lesson.endswith("-changed") or cue=="K"
    want=targets(scene["stream"],cue,reverse)[0]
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
    p.add_argument("--lesson",choices=("ordinary","reverse","shuffled","budget","temporary",*RECOVERED,*LEARNED,*CONTEXT,*RELEASE,*SUSTAINED,*TREND,*SWITCH,*PRICE,*DIFFICULTY,*GRADED,*TRUTH,*GUARD,*SEARCH,*RENEW),default="ordinary")
    p.add_argument("--seed",type=int,choices=(11,29,47),default=11)
    p.add_argument("--cue",choices=("K","M"),default="K")
    p.add_argument("--edits",choices=("E0","W0","E1","W1"),nargs="+")
    a=p.parse_args()
    if a.lesson in ("budget","temporary") and a.seed!=11:
        p.error("the continuation belongs to founder 11")
    play(a.lesson,a.seed,a.cue,a.edits)
