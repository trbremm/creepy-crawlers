"""Bidirectional continuation memory for explicitly supplied, local text."""
from collections import Counter
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata

TOKEN = re.compile(r"[\u3400-\u9fff\u3040-\u30ff]|[^\W_\u3400-\u9fff\u3040-\u30ff]+(?:['’][^\W_]+)*|[^\s]")
FORMAT = "ouro-context-1"


def tokens(text):
    return TOKEN.findall(unicodedata.normalize("NFC", text).casefold())


class Branch:
    def __init__(self):
        self.counts = Counter()
        self.next = {}
        self.total = 0
        self.best = None

    def observe(self, target):
        self.total += 1
        self.counts[target] += 1
        if self.best is None or self.counts[target] > self.counts[self.best]:
            self.best = target

    def pack(self):
        return [self.counts, self.best, {w:b.pack() for w,b in self.next.items()}]

    @classmethod
    def unpack(cls, data):
        node = cls()
        counts, node.best, children = data
        node.counts = Counter(counts)
        node.total = node.counts.total()
        node.next = {w: cls.unpack(child) for w,child in children.items()}
        return node

    def size(self):
        return 1 + sum(b.size() for b in self.next.values())


class Memory:
    """No classifier, labels, parsing or action permissions. Depth counts prior tokens."""
    def __init__(self, mode="grow", depth=6):
        if mode not in ("grow","full") or type(depth) is not int or not 1 <= depth <= 32:
            raise ValueError("invalid context settings")
        self.mode, self.depth = mode, depth
        self.roots = [Branch(),Branch()]
        self.documents = set()

    def absorb(self, sequence):
        for root, seq in zip(self.roots,(sequence, sequence[::-1])):
            for i, word in enumerate(seq):
                node = root
                node.observe(word)
                for j in range(i-1, max(-1,i-self.depth-1), -1):
                    # Only split an existing non-root context after conflicting
                    # outcomes and at least four observations. Keep the parent.
                    if self.mode == "grow" and node is not root and (
                            node.total < 4 or len(node.counts) == 1):
                        break
                    key = seq[j]
                    if key not in node.next:
                        node.next[key] = Branch()
                    node = node.next[key]
                    node.observe(word)

    def path(self, side, prefix):
        node = self.roots[side]
        yield node
        for word in reversed(prefix[-self.depth:]):
            node = node.next.get(word)
            if node is None:
                break
            yield node

    def suggest(self, text, backwards=False):
        seq = tokens(text)
        if backwards:
            seq.reverse()
        return [dict(depth=i, observations=node.total, alternatives=len(node.counts),
                     candidates=node.counts.most_common(5))
                for i,node in enumerate(self.path(int(backwards),seq))]

    def neighbours(self, word, menu=None, limit=5):
        """Compare measured left and right distributions. No sense assignment."""
        import math
        def signature(word):
            return {(side,key):math.sqrt(n) for side,root in enumerate(self.roots)
                    if word in root.next for key,n in root.next[word].counts.items()}
        a = signature(word)
        if not a:
            return []
        def norm(v):
            return math.sqrt(sum(x*x for x in v.values()))
        length = norm(a)
        hits = []
        for candidate in (self.roots[0].counts if menu is None else menu):
            if candidate==word:
                continue
            b = signature(candidate)
            if not b:
                continue
            overlap = sum(x*a.get(k,0) for k,x in b.items())
            if overlap:
                hits.append((candidate,overlap/(length*norm(b))))
        return sorted(hits,key=lambda item:(-item[1],item[0]))[:limit]

    def feed(self, raw):
        digest = hashlib.sha256(raw).hexdigest()
        if digest in self.documents:
            return False
        for line in raw.decode("utf-8-sig").splitlines():
            self.absorb(tokens(line))
        self.documents.add(digest)
        return True

    def summary(self):
        return dict(documents=len(self.documents), tokens=self.roots[0].total,
                    vocabulary=len(self.roots[0].counts), nodes=sum(r.size() for r in self.roots))

    def save(self, path):
        data = [FORMAT,self.mode,self.depth,sorted(self.documents),[r.pack() for r in self.roots]]
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as handle:
            tmp = Path(handle.name)
        try:
            with gzip.open(tmp,"wt",encoding="utf8",compresslevel=3) as out:
                json.dump(data,out,ensure_ascii=False,separators=(",",":"))
            os.replace(tmp,path)
        finally:
            tmp.unlink(missing_ok=True)

    @classmethod
    def load(cls, path):
        with gzip.open(path,"rt",encoding="utf8") as src:
            version,mode,depth,docs,roots = json.load(src)
        if version != FORMAT:
            raise ValueError("unrecognized memory format")
        obj = cls(mode,depth)
        obj.documents = set(docs)
        obj.roots = [Branch.unpack(r) for r in roots]
        return obj
