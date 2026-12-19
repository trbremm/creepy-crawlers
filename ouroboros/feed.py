"""One bounded, deterministic meal. Only synthetic strings enter Ouroboros."""
import argparse
from datetime import datetime, timezone
from itertools import permutations
import json
import operator
from pathlib import Path
import random

from .intake import Memory, tokens

OPS = (operator.and_, operator.or_, operator.xor)
WORDS = ("and", "or", "xor")
ORDERS = ("prefix", "infix", "postfix")
KEEP = 16


def expression(rng, depth):
    if not depth:
        return rng.randrange(2)
    a, b = depth-1, rng.randrange(depth)
    if rng.randrange(2):
        a,b = b,a
    return (rng.randrange(len(OPS)), expression(rng,a), expression(rng,b))


def evaluate(tree):
    if isinstance(tree,int):
        return tree
    op,left,right = tree
    return OPS[op](evaluate(left),evaluate(right))


def render(tree, names, order):
    if isinstance(tree,int):
        return str(tree)
    op,left,right = tree
    parts = [render(left,names,order),render(right,names,order)]
    parts.insert(ORDERS.index(order),names[op])
    return "( " + " ".join(parts) + " )"


def sample(batch, exam):
    rng = random.Random(8675309 + 2*batch + int(exam))
    per_sign = 32 if exam else 48
    rows = {}
    counts = [0,0]
    while len(rows) < 2*per_sign:
        tree = expression(rng, 4 if exam else rng.randint(1,3))
        y = evaluate(tree)
        if tree not in rows and counts[y]<per_sign:
            rows[tree] = y
            counts[y] += 1
    return rows


def dialect(batch):
    # A finite set of alternative spellings and word orders recurs over time.
    names = list(permutations(("vek","lom","paz")))[(batch//3)%6]
    return names,ORDERS[batch%3]


def lesson(batch):
    rows = sample(batch,False)
    return "".join(f"{render(tree,*style)} = {y}\n"
                   for style in ((WORDS,"infix"),dialect(batch))
                   for tree,y in rows.items()).encode()


def score(memory, rows, style):
    hit = abstain = 0
    for tree,y in rows.items():
        prefix = tokens(render(tree,*style)+" =")
        node = list(memory.path(0,prefix))[-1]
        a,b = node.counts["0"],node.counts["1"]
        abstain += a==b
        hit += a!=b and int(b>a)==y
    return dict(correct=hit,silent=abstain,total=len(rows))


def step(folder):
    folder.mkdir(parents=True,exist_ok=True)
    pointer = folder/"latest.json"
    previous = json.loads(pointer.read_bytes()) if pointer.exists() else None
    batch = previous["batch"]+1 if previous else 0
    if batch and batch%KEEP:
        memory = Memory.load(folder/f"memory-{(batch-1)%2}.ouro.gz")
        start = previous["start"]
        if memory.summary()!=previous["memory"]:
            raise ValueError("unexpected memory state")
    else:
        # Bound growth. Rebuild at each 16-batch boundary with the last eight meals.
        memory = Memory()
        start = max(0,batch-KEEP//2)
        for i in range(start,batch):
            memory.feed(lesson(i))
    raw = lesson(batch)
    fresh = Memory()
    if not memory.feed(raw) or not fresh.feed(raw):
        raise ValueError("duplicate batch")
    held = sample(batch,True)
    result = dict(batch=batch, start=start, at=datetime.now(timezone.utc).isoformat(),
                  expressions=192, dialect=dialect(batch), memory=memory.summary())
    dest = folder/f"memory-{batch%2}.ouro.gz"
    memory.save(dest)
    reopened = Memory.load(dest)
    if memory.summary()!=reopened.summary():
        raise ValueError("checkpoint failed to reopen")
    for name,style in (("stable",(WORDS,"infix")),("variable",dialect(batch))):
        result[name] = dict(prior_plus_batch=score(reopened,held,style),
                            batch_only=score(fresh,held,style))
        if result[name]["prior_plus_batch"]!=score(memory,held,style):
            raise ValueError("checkpoint predictions changed")
    history = previous.get("history",[]) if previous else []
    result["history"] = (history + [{k:v for k,v in result.items() if k!="memory"}])[-64:]
    staging = folder/"next.json"
    staging.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    staging.replace(pointer)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--steps",type=int,default=1,choices=range(1,33))
    args = parser.parse_args()
    folder = args.folder.resolve()
    if any((d/".git").exists() for d in (folder,*folder.parents)):
        parser.error("keep checkpoints outside Git")
    for _ in range(args.steps):
        receipt = step(folder)
        receipt.pop("history")
        print(json.dumps(receipt))


if __name__=="__main__":
    main()
