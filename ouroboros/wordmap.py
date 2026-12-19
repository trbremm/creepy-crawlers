"""Offline context atlas. See WORDS.md for provenance, usage and limits."""
import argparse
import csv
from collections import Counter, defaultdict
import gzip
import hashlib
import itertools
from pathlib import Path
import re

DATA = Path(__file__).with_name("word_roles.tsv.gz")
SHA = {
    "train": "a049fc40822e21593ff89ccd0a4b081443f09fae71b61f813c624aa598f6c566",
    "dev": "14a82ce2c4c4648c3e7c4efc76872c85c5f4c39643fcb7f9c91a45a58157a270",
    "test": "0612e45914359e4b36d187ef2bfeaf66fc8933210925be985c5fbf6a9e311036",
}
# Human proposals for investigation only. Preserve multiple readings.
BANDS = {
    "branch": "if unless whether otherwise else or either neither nor provided assuming supposing lest except alternatively instead depending when whenever until once should might may can could perhaps possibly choose select decide switch",
    "association": "also and with together both plus including include contain connect associate link relate imply belong depend match pair join bind attach combine merge alongside among between as like similarly likewise too via through of by from to along into",
    "contrast": "yet but though although however rather instead whereas while despite except nevertheless still unlike conversely",
    "polarity": "never not n't no neither nor none nobody nothing nowhere without hardly barely scarcely seldom rarely deny refuse prevent exclude lack impossible",
    "scale": "more less most least very almost hardly barely too enough rather quite even exactly only just much many few little nearly completely partly especially particularly extremely approximately roughly mainly merely",
    "time": "before after once earlier later already yet again still now then always sometimes never often usually soon since until while during formerly previously recently eventually ago",
    "obligation": "must should shall need require allow permit forbid may can cannot ought",
    "consequence": "because since so therefore thus hence consequently cause result lead imply mean",
    "reference": "who whom whose which that this those these it they them former latter same other each every all any both either neither such",
}
PHRASES = {
    "branch": ["only if","even if","as long as","in case","provided that","or else",
               "if and only if","rather than","whether or not","on condition that"],
    "association": ["as well as","along with","in addition to","together with",
                    "a kind of","a type of","part of","belongs to","associated with"],
    "contrast": ["even though","in spite of","on the other hand","instead of"],
    "time": ["no longer","not yet","as soon as","from now on"],
    "scale": ["at least","at most","more than","less than","no more than"],
    "consequence": ["because of","as a result","so that","in order to"],
}
PAIRS = [("if","then"), ("either","or"), ("neither","nor"), ("both","and"),
         ("not only","but also"), ("whether","or"), ("the more","the more")]
MOD = set("amod advmod advcl acl aux det nummod cop discourse".split())
LINK = set("mark cc case conj appos compound nmod obl fixed parataxis".split())


def roles(lemma, relation):
    base = relation.split(":")[0]
    tags = {tag for tag, terms in BANDS.items() if lemma in terms.split()}
    if base in MOD:
        tags.add("modifier")
    if base in LINK:
        tags.add("link")
    if base in ("mark", "cc"):
        tags.add("connector")
    return sorted(tags)


def rows(path, split):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[split]:
        raise ValueError(f"Wrong {split} file")
    for sentence in data.decode().split("\n\n"):
        nodes = {}
        for line in sentence.splitlines():
            if line and line[0].isdigit():
                fields = line.split("\t")
                if fields[0].isdigit():
                    nodes[int(fields[0])] = fields
        for i, fields in nodes.items():
            form, lemma, pos = fields[1].casefold(), fields[2].casefold(), fields[3]
            if pos in {"PROPN","X","SYM","PUNCT"} or not all(
                    re.fullmatch("[a-z]+(?:['-][a-z]+)*|'[a-z]+", s) for s in (form,lemma)):
                continue
            head, rel = int(fields[6]), fields[7]
            beyond = 0
            if head and rel.split(":")[0] in ("mark","cc","case"):
                beyond = int(nodes[head][6])
            def side(j):
                return "-" if not j else ("L" if j < i else "R")
            yield (form, lemma, pos, rel, side(head), side(beyond))


def build(folder):
    all_rows = Counter()
    training = defaultdict(Counter)
    correct = total = missed = ties = 0
    for split in SHA:
        for row in rows(folder/f"en_ewt-ud-{split}.conllu", split):
            all_rows[row] += 1
            form, _, _, rel, direction, _ = row
            if rel.split(":")[0] not in MOD | LINK or direction == "-":
                continue
            if split == "train":
                training[form][direction] += 1
            if split == "test":
                total += 1
                votes = training.get(form)
                if not votes:
                    missed += 1
                elif votes["L"] == votes["R"]:
                    ties += 1
                else:
                    correct += votes[direction] > votes["L" if direction=="R" else "R"]
    print("test correct, total, unseen, tied",correct,total,missed,ties)
    text = "form\tlemma\tpos\trelation\thead\touter\tcount\n"
    text += "".join("\t".join((*key,str(count)))+"\n" for key,count in sorted(all_rows.items()))
    DATA.write_bytes(gzip.compress(text.encode(), mtime=0))


def load():
    index = defaultdict(Counter)
    with gzip.open(DATA, "rt", encoding="utf8") as file:
        next(file)
        for line in file:
            form, lemma, pos, rel, head, outer, count = line.split()
            index[form][lemma,pos,rel,head,outer] += int(count)
    return index


def describe(index, word):
    seen = index.get(word, {})
    sides, outer, tags = Counter(), Counter(), set()
    modifier, bridge = Counter(), Counter()
    lemmas = Counter()
    for (lemma, _, rel, h, o), n in seen.items():
        sides[h] += n
        outer[o] += n
        lemmas[lemma] += n
        if rel.split(":")[0] in MOD:
            modifier[h] += n
        if o != "-" and h != o:
            bridge[h] += n
        tags.update(roles("",rel))
    # One corrected typo in the corpus must not define the lexical family.
    for term in {word, *(k for k in lemmas if lemmas[k] == max(lemmas.values()))}:
        tags.update(roles(term,""))
    return dict(word=word, previous=sides["L"], following=sides["R"], root=sides["-"],
                outer_previous=outer["L"], outer_following=outer["R"],
                modifier_previous=modifier["L"], modifier_following=modifier["R"],
                bridges=bridge.total(), candidates=sorted(tags) or ["unresolved"])


def spans(text):
    tokens = re.findall(r"[a-z]+(?:['-][a-z]+)*|[.,;!?]", text.casefold())
    def find(phrase):
        pieces = phrase.split()
        return [(i,i+len(pieces)) for i in range(len(tokens)) if tokens[i:i+len(pieces)]==pieces]
    for tag, patterns in PHRASES.items():
        for pattern in patterns:
            for loc in find(pattern):
                yield tag,pattern,loc
    for left,right in PAIRS:
        for a,b in itertools.product(find(left),find(right)):
            if a[1] <= b[0] and not set(tokens[a[1]:b[0]]).intersection(".!?;"):
                yield "paired",left+" ... "+right,a,b


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build",type=Path)
    cli.add_argument("--phrase")
    cli.add_argument("--export",type=Path)
    cli.add_argument("--details", action="store_true")
    cli.add_argument("words",nargs="*")
    args = cli.parse_args()
    if args.build:
        build(args.build)
    index = load()
    if args.export:
        with args.export.open("w",encoding="utf8",newline="") as out:
            writer = csv.DictWriter(out, fieldnames=list(describe(index,"or")), lineterminator="\n")
            writer.writeheader()
            for word in sorted(index):
                row = describe(index,word)
                row["candidates"] = " ".join(row["candidates"])
                writer.writerow(row)
    if args.phrase:
        print(*spans(args.phrase),sep="\n")
    for word in map(str.casefold,args.words):
        print(describe(index,word))
        if args.details and word in index:
            print(*index[word].most_common(),sep="\n")
    if not args.words:
        report = [describe(index,w) for w in index]
        print(len(index),"forms",sum(c.total() for c in index.values()),"tokens",
              sum(bool(d["previous"] and d["following"]) for d in report),"both directions")
        print(Counter(t for d in report for t in d["candidates"]))
