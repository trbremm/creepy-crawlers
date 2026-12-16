"""Split sentence-to-input from input-to-circuit on the same fixtures."""
import argparse
import json
from itertools import product

from wiring_choice import AB, XY, HOME, BITS, EVIDENCE, GOALS, NAMES, SYSTEM
from wiring_choice import roles, evidence, gather, read

ROLE_SYSTEM = "Which input should determine the turn direction? Return only X or Y."


def role_cases(split):
    for phrase,goal,reverse in product(BITS,repeat=3):
        q = " ".join((roles(reverse),"The signals are equally strong and opposite.",
                      GOALS[phrase][goal]))
        yield f"{phrase}-{goal}-{reverse}",q,"XY"[goal^reverse]


def choice_cases(split):
    for kind,source,flip in product(EVIDENCE,BITS,BITS):
        q = " ".join((evidence(kind,flip),"The signals are equally strong and opposite.",
                      f"Turn in the direction of {'XY'[source]}."))
        yield f"{kind}-{source}-{flip}",q,"AB"[1^source^flip]


def audit(raw,source,system,grammar,labels):
    outputs = {}
    if len(raw)!=8:
        raise ValueError("Expected eight component reads")
    for key,q,target in source(None):
        answer = read(raw[key+"-0"],system,q,grammar,labels)
        outputs[key] = dict(answer=answer,target=target,correct=answer==target)
    return outputs


def replay(role_raw,choice_raw):
    role = audit(role_raw,role_cases,ROLE_SYSTEM,XY,"XY")
    choice = audit(choice_raw,choice_cases,SYSTEM,AB,"AB")
    # Reuse every observed component output. The target only scores the join.
    rows = {}
    for kind in EVIDENCE:
        joined = {}
        for key,r in role.items():
            source = "XY".index(r["answer"])
            for flip in BITS:
                step = choice[f"{kind}-{source}-{flip}"]
                board = NAMES["AB".index(step["answer"])^flip]
                intended = NAMES[1-"XY".index(r["target"])]
                joined[key+f"-{flip}"] = dict(board=board,correct=board==intended,
                    cancelled=not r["correct"] and not step["correct"])
        rows[kind] = dict(hits=sum(r["correct"] for r in joined.values()),
                          cancelled=sum(r["cancelled"] for r in joined.values()),rows=joined)
    return dict(role=role,choice=choice,joined=rows)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix")
    parser.add_argument("--collect",action="store_true")
    args = parser.parse_args()
    role,choice = (HOME/(args.prefix+"-"+s) for s in ("role","choice"))
    if args.collect:
        a = gather(role,role_cases,ROLE_SYSTEM,XY)
        b = gather(choice,choice_cases,SYSTEM,AB)
    else:
        a,b = (json.loads(p.with_suffix(".json").read_text()) for p in (role,choice))
    print(json.dumps(replay(a,b),indent=2))
