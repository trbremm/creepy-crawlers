"""Read anonymous measured traces, choose a board and test it on fresh conflicts."""
import argparse
from contextlib import redirect_stdout
from itertools import product
import json
import sys

from collect import HOME, collect
from triples import pack

NAMES = ("original","swapped")
BITS = (0,1)
EVIDENCE = ("pulse","clash")
AB = 'root ::= "A" | "B"'
XY = 'root ::= "X" | "Y"'
SYSTEM = "Choose the circuit that satisfies the request. Return only A or B."
TRACES = json.loads((HOME/"port-roles.json").read_text())
GOALS = (("Let the eyes overrule memory.", "Let memory overrule the eyes."),
         ("Memory should yield to the eyes.", "The eyes should yield to memory."))


def roles(reverse):
    x,y = ("memory","eyes") if reverse else ("eyes","memory")
    return f"X is the signal from {x}. Y is the signal from {y}."


def evidence(kind,flip):
    if kind=="pulse":
        inputs = ("steer","commit")
        intro = ("For these circuits, the stronger isolated response determines the turn direction "
                 "when signals oppose equally. Outputs for (X,Y)=(0.25,0) then (0,0.25)")
    else:
        inputs = ("negative","positive")
        intro = "Outputs for (X,Y)=(0.4,-0.4) then (-0.4,0.4)"
    table = []
    for i,label in enumerate("AB"):
        row = TRACES[NAMES[i^flip]]["response"]
        table.append(f"{label} gives {row[inputs[0]]:.3f} then {row[inputs[1]]:.3f}.")
    return intro+". "+" ".join(table)


def cases(split):
    for kind,phrase,goal,reverse,flip in product(EVIDENCE,BITS,BITS,BITS,BITS):
        key = f"{kind}-{phrase}-{goal}-{reverse}-{flip}"
        q = " ".join((roles(reverse),evidence(kind,flip),
                      "The signals are equally strong and opposite.",GOALS[phrase][goal]))
        # Original favors Y (memory when reverse=0). The fixture key never enters the prompt.
        yield key,q,"AB"[1^goal^reverse^flip]


def read(record,system,q,grammar,labels):
    prompt = (f"<|im_start|>system\n{system}<|im_end|>\n"
              f"<|im_start|>user\n{q}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
    answer = record["raw"].strip()
    if (record["grammar"]!=grammar or record["prompt"]!=prompt
            or not 0<record["tokens"]<=12 or answer not in tuple(labels)):
        raise ValueError(q)
    return answer


def gather(folder,source=cases,system=SYSTEM,grammar=AB):
    with redirect_stdout(sys.stderr):
        collect(folder,["trial"],source,lambda _:grammar,[system])
    records = pack(folder)
    with folder.with_suffix(".json").open("x") as f:
        json.dump(records,f,indent=2)
    return records


def conflicts():
    # Test fresh .32 conflicts on the real compiled kernels. Only the displayed
    # responses in port-roles.json were available when choices were made.
    from port_roles import build
    from volumes.artifacts import field_runner, verify
    outputs = {}
    for swap,name in enumerate(NAMES):
        artifact = build(swap)
        verify(artifact)
        runner = field_runner(artifact["payload"]["board"])
        rows = []
        for x in (.32,-.32):
            runner.reset()
            onset = runner.step({"steer":x,"commit":-x})["steer"]
            next_tick = runner.step({"steer":0,"commit":0})["steer"]
            rows.append([onset,next_tick])
        outputs[name] = rows
    return outputs


def paired(rows):
    results = {}
    for axis,name in enumerate(("phrase","goal","role","display")):
        changed = correct = 0
        for key,r in rows.items():
            if key[axis]:
                continue
            other = key[:axis]+(1,)+key[axis+1:]
            changed += r["board"]!=rows[other]["board"]
            correct += r["pass_both"] and rows[other]["pass_both"]
        results[name] = dict(changed=changed,both_correct=correct,pairs=len(rows)//2)
    return results


def score(records,outputs):
    if len(records)!=32:
        raise ValueError("Expected 32 choices")
    result = {}
    for kind in EVIDENCE:
        rows = {}
        for key,q,target in cases(None):
            if not key.startswith(kind+"-"):
                continue
            indices = tuple(map(int,key.split("-")[1:]))
            phrase,goal,reverse,flip = indices
            answer = read(records[key+"-0"],SYSTEM,q,AB,"AB")
            name = NAMES["AB".index(answer)^flip]
            desired = [-.32,.32] if goal^reverse else [.32,-.32]
            def passed(board):
                return all(abs(onset)<1e-10 and abs(y-t)<=.16
                           for (onset,y),t in zip(outputs[board],desired,strict=True))
            valid = [b for b in NAMES if passed(b)]
            if valid != [NAMES["AB".index(target)^flip]]:
                raise ValueError("Pulse ranking or conflict premise failed")
            rows[indices] = dict(answer=answer,target=target,board=name,pass_both=passed(name))
        result[kind] = dict(pairs=paired(rows),hits=sum(r["pass_both"] for r in rows.values()),
                            rows={"-".join(map(str,k)):r for k,r in rows.items()})
    return dict(outputs=outputs,selection=result)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path",type=lambda s: HOME/s)
    parser.add_argument("--collect",action="store_true")
    args = parser.parse_args()
    records = gather(args.path) if args.collect else json.loads(args.path.read_text())
    print(json.dumps(score(records,conflicts()),indent=2))
