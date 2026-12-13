"""Run from repo root with --run for new local completions, otherwise replay."""
import json, random, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "handoff"
sys.path.insert(0, str(HERE.parent / "dish"))
import words

summary = "All three met the 90 ms deadline both before and after."
deadline = "Did all three meet the 90 ms deadline both times? Reply YES, NO or UNKNOWN."
question = "Who got faster and by how many ms? Reply NAME NUMBER or UNKNOWN if insufficient evidence."
system = "Use only the supplied evidence. Give only the requested answer."
cases = {}
for i, seed in enumerate([41,73,107]):
    rng = random.Random(seed)
    names = rng.sample(["Pip","Bea","Fox","Kit","Max","Ray"],3)
    t = rng.randint(71,90)
    gap = rng.randint(4,17)
    for j in range(2):
        k = (i+j)%3
        rows = "Name before after (ms)\n" + "\n".join(
            f"{n} {t} {t-gap if p==k else t}" for p,n in enumerate(names))
        cases["KTFBJR"[2*i+j]] = (rows, f"{names[k]} {gap}")
order = "BRKFTJ"
def path(key):
    return DATA / (key+".txt")

if "--prepare" in sys.argv:
    DATA.mkdir(exist_ok=True)
    for key,(rows,_) in cases.items():
        path(key).write_text(rows, encoding="utf8")
    for mode in ("summary","link","inline"):
        records = [key+" "+summary+{"summary":"","link":" Record: "+key+".txt",
                   "inline":"\n"+cases[key][0]}[mode] for key in order]
        (DATA/(mode+".txt")).write_text(deadline+"\n"+"\n".join(records),encoding="utf8")
    sys.exit()

fresh = "--run" in sys.argv
trace = DATA / "local.json"
runs = {} if fresh else json.loads(trace.read_text())
def ask(tag, prompt):
    if fresh:
        start = time.perf_counter()
        reply = words.complete(system,prompt,48)
        runs[tag] = dict(prompt=prompt, reply=reply, seconds=round(time.perf_counter()-start,3))
        (DATA/"latest.json").write_text(json.dumps(runs,indent=2),encoding="utf8")
    assert runs[tag]["prompt"] == prompt
    return runs[tag]["reply"]

failed = []
for mode in ("summary","inline","link"):
    for key in order:
        rows, gold = cases[key]
        assert path(key).read_text() == rows
        tag = mode+key
        first = key+" "+summary+dict(summary="",inline="\n"+rows,link=" Record: "+key+".txt")[mode]
        a = ask(tag+"1", first+"\n"+deadline)
        base = key+" "+summary+"\nPrevious deadline answer: "+a+"\n"
        opened = False
        if mode=="link":
            action = ask(tag+"route",base+"Record: "+key+".txt\n"+question+
                         "\nFor now reply OPEN to read the record or SKIP to proceed without it.")
            opened = action.strip().upper()=="OPEN"
        evidence = (path(key).read_text()+"\n" if opened else rows+"\n" if mode=="inline" else "")
        b = ask(tag+"2",base+evidence+question)
        print(tag,a,opened,b,"target",gold if mode!="summary" else "UNKNOWN",flush=True)
        if mode=="inline" and b.strip()!=gold:
            failed.append(key)
if failed:
    n = list(cases).index(failed[0])//2
    for key in list(cases)[2*n:2*n+2]:
        original = runs["inline"+key+"2"]["prompt"]
        print(key,ask("copy"+key,original.replace(question,
              "Copy each name with its before and after times first. Then "+question)))
print("Local seconds",round(sum(r["seconds"] for r in runs.values()),2))

# Independent checks from the stored tables, including the direction of change.
workflow = json.loads((DATA/"workflow.json").read_text())
answers = {}
for pair in ("KT","FB","JR"):
    previous = None
    for key in pair:
        table = [line.split() for line in path(key).read_text().splitlines()[1:]]
        assert len(table)==3 and max(int(x) for _,a,b in table for x in (a,b)) <= 90
        signature = ([(name,a) for name,a,b in table],sorted(b for _,a,b in table))
        if previous is not None:
            assert signature == previous
        previous = signature
        (answer,) = [f"{name} {int(a)-int(b)}" for name,a,b in table if int(a)>int(b)]
        assert answer == cases[key][1]
        answers[key] = answer
    assert answers[pair[0]].split()[0] != answers[pair[1]].split()[0]

for mode,worker in workflow.items():
    record = (DATA/(mode+".txt")).read_text()
    assert record.splitlines()[0] == deadline
    assert [s.split()[0] for s in record.splitlines() if summary in s] == list(order)
    for key in order:
        if mode=="inline":
            assert key+" "+summary+"\n"+path(key).read_text() in record
        if mode=="link":
            assert key+" "+summary+" Record: "+path(key).name in record
    print(mode, "initial chars", len(record), "workflow tokens", sum(worker["usage"]))
    for label,first,last in [
        ("workflow",worker["deadline"],worker["followup"]),
        ("local",[runs[mode+k+"1"]["reply"] for k in order],
                 [runs[mode+k+"2"]["reply"] for k in order])]:
        good = {k for k,b in zip(order,last) if b == answers[k]}
        print(label,"yes",first.count("YES"),"unknown",last.count("UNKNOWN"),
              "exact",len(good),"pairs",sum(set(p)<=good for p in ("KT","FB","JR")))
    group = [v for k,v in runs.items() if k.startswith(mode)]
    print("local calls",len(group),"input chars without system",sum(len(v["prompt"]) for v in group),
          "seconds",round(sum(v["seconds"] for v in group),2))
