"""Compile typed drawing clauses with Chomsky's existing offline school."""
import json
from chomsky.grammar import Grammar
from mendel import chomsky
from . import chomsky_school as school
from .escher_interference import OUT, SITE, dump

RULES = """request clause
request request and clause
clause scene
clause scene lamp direction
clause lamp direction
clause move wings at qty
clause release weight
clause cancel effect
clause draw effect
clause draw qty effect
scene draw subject
scene draw qty subject
scene scene under effect
scene draw effect over subject
scene draw qty effect over subject
scene scene under qty effect"""
LANG = Grammar([r.split() for r in RULES.splitlines()])
CASES = ["draw subject under effect lamp direction",
         "draw qty effect over subject and cancel effect",
         "move wings at qty", "release weight", "draw qty subject",
         "draw subject and move wings at qty and lamp direction",
         "draw subject under qty effect","draw under subject", "release subject", "move wings qty", "draw subject and"]


def train(seed):
    board = chomsky.grow(chomsky.write(seed))
    tool = school.instrument(LANG)
    exam = [[LANG.tokens.index(t) for t in s.split()] for s in CASES]
    trained,blank = school.worker(board,[dict(lessons=school.lessons(seed,LANG)),
                                          dict(tool=tool,exam=exam)])
    saved = trained["state"]
    replay, = school.worker(board,[dict(saved=saved,tool=tool,exam=exam)])
    again,muted = school.worker(board,[dict(saved=saved,tool=tool,exam=exam),
        dict(saved=saved,tool=tool,exam=exam,cut=dict(muteMotor=True))])
    assert replay["results"]==again["results"] and not any(r["ok"] for r in muted["results"])
    assert [r["ok"] for r in replay["results"]]==[True]*7+[False]*4
    if seed==11:
        text = "// python -m pandora.escher_language\nconst languagePupil="
        data = dict(board=board,state=saved,tool=tool,tokens=LANG.tokens)
        (SITE/"language.js").write_text(text+json.dumps(data,separators=(",",":"))+";\n",
                                       encoding="utf8",newline="\n")
    def flags(r):
        return [v["ok"] for v in r["results"]]
    return dict(seed=seed,trained=flags(replay),naive=flags(blank),restarted=True)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    stats = [train(seed) for seed in (11,29,47)]
    print(stats)
    dump(OUT/"language.json",dict(rules=RULES.splitlines(),cases=CASES,runs=stats))
