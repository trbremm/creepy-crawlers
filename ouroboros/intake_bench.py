"""Frozen next-word and preceding-word probes. Only raw public text reaches memory."""
from collections import Counter
import argparse
import hashlib
from pathlib import Path
import tempfile

from .intake import Memory, tokens
from .wordmap import SHA


def corpus(folder, split):
    raw = (folder/f"en_ewt-ud-{split}.conllu").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA[split]
    return [line[9:] for line in raw.decode().splitlines() if line.startswith("# text = ")]


def full(train, test, depth):
    # Rebuild a single depth at a time to keep the exhaustive control small.
    choices = [[None]*len(s) for s in test]
    size = 0
    for d in range(depth+1):
        best, counts = {}, Counter()
        for seq in train:
            for i in range(d,len(seq)):
                key = tuple(seq[i-d:i])
                word = seq[i]
                counts[key,word] += 1
                if key not in best or counts[key,word] > counts[key,best[key]]:
                    best[key] = word
        size += len(best)
        for seq,pred in zip(test, choices):
            for i in range(d,len(seq)):
                pred[i] = best.get(tuple(seq[i-d:i]),pred[i])
    return size, sum(a==b for s,t in zip(test,choices) for a,b in zip(s,t))


def rejoin(folder):
    import random
    controls = ["never","also","always","still"]
    train = list(map(tokens,corpus(folder,"train")))
    for seed in (127,131,137):
        rng = random.Random(seed)
        aliases = {w:"nonce"+str(i) for i,w in enumerate(rng.sample(controls,4))}
        brain = Memory(depth=1)
        for sentence in train:
            if rng.randrange(2):
                sentence = [aliases.get(w,w) for w in sentence]
            brain.absorb(sentence)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"alias.ouro.gz"
            brain.save(path)
            brain = Memory.load(path)
        freq = brain.roots[0].counts
        counts = Counter()
        for w,alias in aliases.items():
            closed = brain.neighbours(alias,controls)[0][0]
            opened = brain.neighbours(alias)[0][0]
            by_count = min(controls,key=lambda k:abs(freq[k]-freq[alias]))
            counts["closed"] += closed==w
            counts["open"] += opened==w
            counts["frequency"] += by_count==w
        print(seed,dict(counts))


def assess(folder):
    lines = corpus(folder,"train")
    train = list(map(tokens,lines))
    test = list(map(tokens,corpus(folder,"test")))
    seen = set(map(tuple,train))
    test = [s for s in test if tuple(s) not in seen]
    print("train and novel test sentences", len(train),len(test))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)/"public.ouro.gz"
        brain = Memory()
        brain.feed("\n".join(lines).encode())
        brain.save(path)
        print(brain.summary(),path.stat().st_size,"bytes")
        del brain
        brain = Memory.load(path)
        for side in (0,1):
            t = [s[::-1] if side else s for s in test]
            results = Counter()
            for s in t:
                for i,word in enumerate(s):
                    nodes = list(brain.path(side,s[max(0,i-brain.depth):i]))
                    for name, node in zip(("frequency","one","grown"),(nodes[0],nodes[min(1,len(nodes)-1)],nodes[-1])):
                        results[name] += node.best==word
                        if word.isalpha():
                            results["alpha_"+name] += node.best==word
                    results["total"] += 1
                    results["alpha"] += word.isalpha()
            print(side,dict(results),"grown nodes",brain.roots[side].size(),flush=True)
            print("full nodes, correct",full([s[::-1] if side else s for s in train],t,brain.depth),flush=True)


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder",type=Path)
    cli.add_argument("--aliases",action="store_true")
    args = cli.parse_args()
    (rejoin if args.aliases else assess)(args.folder)
