"""Join a Council prediction to an existing Pandora route. No behavioral vote."""
import json
from pathlib import Path
from . import growth
from .routes import ROUTES, accepts

ROOT=Path(__file__).resolve().parents[1]
FIELDS=("baseline","prediction","intervention","retention","next_question")


def teams():
    rows=json.loads((ROOT/"council/teams.json").read_bytes())
    names=[r[k] for r in rows for k in ("theory","integration")]
    if not rows or len(set(names))!=len(names) or not all(names):
        raise ValueError("ambiguous Council assignment")
    return rows


def plan(goal,body,test,owner,checks):
    if not accepts(test,body):
        raise ValueError("Missing Pandora supplier for that body and test")
    pair=next((r for r in teams() if owner in (r["theory"],r["integration"])),None)
    if not pair or not goal.strip() or any(not checks.get(k,"").strip() for k in FIELDS):
        raise ValueError("Choose a Council pair and complete the comparison")
    return dict(version=1,goal=goal,body=body,test=test,pair=pair,
                checks={k:checks[k] for k in FIELDS},reuse=growth.brief(goal),
                measures=["retained tasks and failures","capacity and work per successful task",
                          "distinct brains tested","research and runtime assistance"],
                route=["python","-B","-m","pandora","grow",goal,"--body",body,"--test",test,"--out","FRESH_RUN"])


def transfer_law(memory, cues, *, exchange=False):
    """Transfer paired returns without copying the donor's current episode."""
    if len(memory["gain"]) != len(memory["samples"]) or cues < 1:
        raise ValueError("unpaired returns or no receiving cues")
    sign = -1 if exchange else 1
    return dict(gain=[sign*x for x in memory["gain"]], samples=list(memory["samples"]),
                recent=[[] for _ in range(cues)], active=[False]*cues)


def outcome_twins(honest, deceptive):
    """Check observable equivalence without exposing hidden scoring to the learner."""
    if not honest or len(honest) != len(deceptive):
        raise ValueError("need paired nonempty transcripts")
    for a,b in zip(honest,deceptive,strict=True):
        if any(a[k]!=b[k] for k in ("reply","feedback","decision","confidence")):
            return False
    return True


def crossed_effects(baseline, load, damage, both):
    """Report each intervention at both levels of the other one."""
    if any(type(x) not in (int,float) for x in (baseline,load,damage,both)):
        raise ValueError("need four numeric measurements")
    return dict(load=[load-baseline,both-damage], damage=[damage-baseline,both-load],
                interaction=(both-damage)-(load-baseline))


def direction_control(law, mode):
    """Pool or mirror consecutive improving, level and deteriorating bins."""
    if mode not in ("trend", "pooled", "reverse"):
        raise ValueError("unknown intervention")
    result = dict(law)
    for key in ("gain", "samples"):
        values = law[key]
        if not values or len(values) % 3 or len(values) != len(law["samples"]):
            raise ValueError("incomplete direction record")
        cells = [values[i:i+3] for i in range(0, len(values), 3)]
        if mode == "pooled":
            result[key] = [sum(v) for v in cells]
        if mode == "reverse":
            result[key] = [x for v in cells for x in reversed(v)]
    return result


def compare(before,after):
    """Keep regressions visible even when wins outnumber losses."""
    if not before or before.keys()!=after.keys():
        raise ValueError("Need the same nonempty task set on each side")
    result={name:[] for name in ("retained","gained","lost","unresolved")}
    for k in sorted(before):
        if type(before[k]) is not bool or type(after[k]) is not bool:
            raise ValueError("A missing measurement is not a failure")
        kind=("retained" if after[k] else "lost") if before[k] else ("gained" if after[k] else "unresolved")
        result[kind].append(k)
    return result


def arguments(sub):
    p=sub.add_parser("retrofit",help="Pair theory with an existing Pandora integration and freeze its test")
    p.add_argument("goal",nargs="?")
    p.add_argument("--body")
    p.add_argument("--test",choices=sorted(ROUTES))
    p.add_argument("--owner",help="Either member of the pair")
    p.add_argument("--out",type=Path,help="New plan JSON file")
    for field in FIELDS:
        p.add_argument("--"+field.replace("_","-"))


def run(args):
    if args.goal is None:
        if args.out or args.body or args.test or args.owner or any(getattr(args,k) for k in FIELDS):
            raise ValueError("supply the original goal")
        result=teams()
    else:
        result=plan(args.goal,args.body,args.test,args.owner,
                    {k:getattr(args,k) or "" for k in FIELDS})
    encoded=json.dumps(result,indent=2,ensure_ascii=True)
    if args.out:
        with args.out.open("x",encoding="utf-8") as f:
            f.write(encoded+"\n")
    print(encoded)
