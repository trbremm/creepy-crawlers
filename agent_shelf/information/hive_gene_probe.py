"""An isolated language-to-genome probe. Run from the repository root with -m."""
import itertools
import json
from pathlib import Path
import sys
from pandora.hive import consult
from volumes import robot, engine, artifacts

RULES = """Write only a JSON genome with keys genes and outputs.
Input wires are @amber and @blue, both boolean pulses. Output is pending.
genes is a list of zero or one gene. A gene has id "cell", part and inputs.
Available parts:
memory: inputs named set and clear. Produces cell.reverse, a boolean initially false.
set switches it on, clear turns it off and has priority. Otherwise it keeps its state.
relation: input named bit, params {"tree":"X"}. Produces cell.answer, a copy.
Each input must be a wire string. outputs is an object mapping pending to a wire string.
No code or commentary."""
GOALS = [
    "Keep a help request pending after amber signals a problem. Blue means it is solved. A solution wins if both arrive.",
    "Keep a help request pending after blue signals a problem. Amber means it is solved. A solution wins if both arrive.",
]
BODY = {"inputs":{"amber":"flag","blue":"flag"},"outputs":{"pending":"flag"}}


def develop(raw):
    dna = json.loads(raw)
    if set(dna) != {"genes","outputs"} or not isinstance(dna["genes"],list) or len(dna["genes"])>1:
        raise ValueError("Outside grammar")
    for gene in dna["genes"]:
        part=gene["part"]
        if gene["id"]!="cell" or part not in ("memory","relation"):
            raise ValueError("Unknown gene")
        if gene.get("params",{}) != ({"tree":"X"} if part=="relation" else {}):
            raise ValueError("Unsupported parameters")
    if any(wire not in ("@amber","@blue","cell.reverse","cell.answer")
           for obj in [dna["outputs"]]+[g["inputs"] for g in dna["genes"]] for wire in obj.values()):
        raise ValueError("Unknown wire")
    spec=robot.scalar_board(dict(dna,cases=[]), BODY)
    return spec,engine.Compiler(spec).build(prune_dead=True)


def score(program,problem,histories=None):
    if histories is None:
        histories=list(itertools.product(((False,False),(False,True),(True,False),(True,True)),repeat=3))
    passed=0
    failed=None
    for history in histories:
        runner=engine.Runner.from_program(program)
        state=False
        for tick,pair in enumerate(history):
            state=(state or pair[problem]) and not pair[1-problem]
            actual=runner.step([(program["inputs"][k][0],v) for k,v in zip(BODY["inputs"],pair)])[0]
            if actual!=state:
                failed=failed or dict(history=history,tick=tick,expected=state,actual=actual)
                break
        else:
            passed+=1
    return dict(passed=passed,total=len(histories),first_failure=failed)


def rewire(raw, problem):
    dna=json.loads(raw)
    gene,=dna["genes"]
    sources=["@"+key for key in BODY["inputs"]]
    product={"memory":"cell.reverse","relation":"cell.answer"}[gene["part"]]
    examples=[(event,(False,False)) for event in [(True,False),(False,True)]]
    trials=[]
    ports=list(gene["inputs"])
    for bindings in itertools.product(sources, repeat=len(ports)):
        gene["inputs"]=dict(zip(ports,bindings))
        for output in sources+[product]:
            dna["outputs"]["pending"]=output
            candidate=json.dumps(dna)
            _,program=develop(candidate)
            result=score(program,problem,examples)
            trials.append(dict(candidate=candidate,passed=result["passed"]))
    winners=[t["candidate"] for t in trials if t["passed"]==len(examples)]
    return trials,winners


def main():
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=False,parents=True)
    for i,goal in enumerate(GOALS):
        rules=RULES.replace("a copy.","an inversion.")
        prompt=goal
        if sys.argv[2:]==["--original"]:
            rules=RULES
        elif len(sys.argv)>2:
            old=json.loads((Path(sys.argv[2])/f"trial{i}.json").read_bytes())
            assert old["goal"]==goal
            prompt+="\nPrevious genome: "+old["raw"]+"\nFailing input sequence [amber,blue] and result at first failure: "+json.dumps(old["own"]["first_failure"])+"\nReturn a corrected genome."
        if sys.argv[3:]==["--rewire"]:
            trials,winners=rewire(old["raw"],i)
            (folder/f"search{i}.json").write_text(json.dumps(trials,indent=2),encoding="utf-8")
            raw,=winners
        else:
            raw=consult(rules,prompt,180)
        row=dict(goal=goal,raw=raw)
        try:
            spec,program=develop(raw)
            row.update(own=score(program,i),swapped=score(program,1-i))
            if row["own"]["passed"]==64:
                spec["cases"]=[dict(name="request",ticks=4,inputs={
                    key:dict(default=False,at={str(0 if idx==i else 2):True})
                    for idx,key in enumerate(BODY["inputs"])},
                    checks=[dict(tick=t,port="pending",equals=t<2) for t in range(4)])]
                artifact=artifacts.build(spec)
                row["verification"]=artifacts.verify(artifact)
                artifacts.write(folder/f"circuit{i}.json",artifact)
        except (ValueError,TypeError,KeyError,AttributeError,IndexError) as exc:
            row["error"]=str(exc)
        (folder/f"trial{i}.json").write_text(json.dumps(row,indent=2),encoding="utf-8")
        print(row,flush=True)


if __name__=="__main__":
    main()

