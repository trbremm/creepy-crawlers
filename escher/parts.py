"""Controlled parts language. Lexemes retain their values through Chomsky's parse."""
import re
from chomsky.grammar import Grammar
from mendel import chomsky
from pandora import chomsky_school as school

RULES = [
    ["list","item"], ["list","list","sep","item"],
    ["item","quantity","modifiers","noun","mount"],
    ["quantity","number"], ["quantity"],
    ["modifiers","modifiers","adj"], ["modifiers"],
    ["mount"], ["mount","on","segment","number"], ["mount","each","segment"],
    ["noun","part"], ["noun","segment"],
]
GRAMMAR=Grammar(RULES)
NUMBERS="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen".split()
NOUNS={"bodies":"body","heads":"head","tails":"tail","eyes":"eye","legs":"leg","antennae":"antenna",
       "wings":"wing","fins":"fin","tail":"tail","arms":"arm","segments":"segment",
       "tentacles":"arm","feelers":"antenna","spots":"spot","horns":"horn"}
NOUNS.update({n:n for n in list(NOUNS.values())})
ADJ="round long short oval small large forked sage honey rust ash paper".split()


def tokenize(text):
    source=re.sub(r"[,;]?\s*\band\b|\bwith\b|[,;]", " , ", text.lower().strip().removesuffix("."))
    source=re.sub(r"\bon each\b|\bper\b","each",source)
    words=source.split()
    if not 1<=len(words)<=128:
        raise ValueError("Use 1 to 128 words and separators")
    tokens=[]
    i=0
    while i<len(words):
        word=words[i]
        i+=1
        if word in ("a","an") or word in NUMBERS or re.fullmatch("[0-9]{1,2}",word):
            n=1 if word in ("a","an") else NUMBERS.index(word) if word in NUMBERS else int(word)
            if words[i:i+2] in (["pairs","of"],["pair","of"]):
                n*=2
                i+=2
            tokens.append(("number",n))
        elif word in NOUNS:
            n=NOUNS[word]
            tokens.append(("segment" if n=="segment" else "part",n))
        elif word in ADJ:
            tokens.append(("adj",word))
        elif word in (",","on","each"):
            tokens.append(("sep" if word=="," else word,word))
        else:
            raise ValueError(f"Unknown part or modifier {word!r}")
    return tokens


def lower(tree,tokens):
    if type(tree) is int:
        return tokens[tree][1]
    rule,*children=tree
    a=[lower(c,tokens) for c in children]
    if rule==1: return a
    if rule==2: return a[0]+[a[2]]
    if rule==3: return dict(count=a[0],traits=a[1],part=a[2],mount=a[3])
    if rule==5: return 1
    if rule==6: return a[0]+[a[1]]
    if rule==7: return []
    if rule==8: return None
    if rule==9: return a[2]
    if rule==10: return "each"
    return a[0]


def train(seed):
    board=chomsky.grow(chomsky.write(seed))
    lesson=school.lessons(seed,GRAMMAR)
    pupil,=school.worker(board,[dict(lessons=lesson)])
    return pupil["state"]


def parse(texts,state):
    tokens=[tokenize(text) for text in texts]
    exam=[[GRAMMAR.tokens.index(k) for k,v in row] for row in tokens]
    board=chomsky.grow(chomsky.write(state["seed"]))
    run,=school.worker(board,[dict(saved=state,tool=school.instrument(GRAMMAR),exam=exam)])
    plans=[]
    for row,r in zip(tokens,run["results"],strict=True):
        if not r["ok"]:
            raise ValueError(f"Unexpected token {r['at']+1}. Try 'a body, four legs and two eyes'.")
        plans.append(lower(r["tree"],row))
    return plans
