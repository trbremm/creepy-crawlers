"""Reproduce the two-witness investigation from the risk worktree."""
import argparse
import json
import subprocess
from .votes import HERE, study, OBS
from colony.study import report
from .reader import qualify


def js(name, packet=None):
    return json.loads(subprocess.check_output(
        ["node", str(HERE/name)], input=json.dumps(packet),text=True,timeout=30))


def run():
    assert js("witnesses.cjs")==OBS
    votes=study()
    probe=js("intervene.cjs")
    active=probe["result"]["open"]
    # Regrow the readout from the distinguishing transcripts.
    answers={k:int(k in active["chosen"]["shared"])
             for k in active["chosen"]["shared"]+active["chosen"]["separate"]}
    assert len(answers)==4
    tree=["".join(str(answers[k]) for k in sorted(answers)),"x","y"]
    compiled=report(tree,lambda x,y:x!=y,"xy")
    assert compiled["vector"]=="0110"
    costs={}
    for trial in active["actual"]:
        kind=trial["kind"]
        coupled=int(compiled["vector"][int(trial["transcript"],2)])
        assert coupled==trial["coupled"]
        for regime in ("same","turn"):
            key=kind+"-"+regime
            scores=votes["scores"][key.replace("linked","shared")]
            passive=scores["agree-split"]["loss"]
            selected="agree-one" if coupled else "agree-two"
            active_loss=scores[selected]["loss"]
            row=dict(passive=passive,afterPulse=active_loss,rule=selected,
                     withTest=round(active_loss+trial["cost"],8))
            assert costs.setdefault(key,row)==row
    redraw=js("refresh.cjs",active["chosen"])
    rates={}
    for t in redraw:
        key=f'{t["kind"]}-{int(t["pulse"])}-{int(t["redraw"])}'
        rates[key]=rates.get(key,0)+t["weight"]*int(t["changed"])
    for kind in ("shared","independent"):
        assert rates[kind+"-0-0"]==0
        assert rates[kind+"-1-0"]==64*(kind=="shared")
        assert rates[kind+"-0-1"]==rates[kind+"-1-1"]==14
    print(costs,rates)
    isolation=js("isolate.cjs")
    assert report(isolation["gate"],lambda x,y:x and not y,"xy")["correct"]==4
    assert report(isolation["valid"],lambda x,y:x and y,"xy")["correct"]==4
    return {"isolation.json":isolation, "reader.json":qualify(votes,OBS["hist"]), "votes.json":votes,"intervention.json":dict(
        probe=probe,tree=tree,compiled=compiled,costs=costs,redraw=redraw,rates=rates)}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--save",action="store_true")
    args=parser.parse_args()
    for name,result in run().items():
        target=HERE/name
        if args.save:
            target.write_text(json.dumps(result,indent=2)+"\n")
        else:
            assert json.loads(target.read_text())==json.loads(json.dumps(result)), name
