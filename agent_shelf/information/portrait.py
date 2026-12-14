"""Six sentences to a digital crawler. Run with the dish environment."""
import argparse
import json
import re
from pathlib import Path
import numpy as np
from apprentice import HOME, FIELDS, PHRASES, ACTIONS, scribe, simulate

ROLES = scribe.SENSE + FIELDS
ROOT = HOME / "portrait129"


def pair(context, phrase):
    return tuple(scribe.prompt(context + [p]) for p in (phrase, "Wait"))


def encode(pairs):
    texts = sorted({t for p in pairs for t in p})
    states, device = scribe.encode(texts)
    print(len(texts), "prompts on", device)
    bank = dict(zip(texts, states.astype(float)))
    def delta(p):
        x = bank[p[0]] - bank[p[1]]
        return x / max(np.linalg.norm(x), 1e-12)
    return delta


def school():
    groups = [[a.format(s) for a in ACTIONS] for s in scribe.SENSE] + PHRASES[0]
    return [(pair([], phrase), j) for j, phrases in enumerate(groups) for phrase in phrases]


def train(delta):
    x = np.array([delta(p) for p, j in school()])
    y = np.eye(6)[[j for p, j in school()]]
    return x.T @ np.linalg.solve(x @ x.T + .001*np.eye(len(x)), y)


def route(parts, delta, w):
    roles = [int((delta(pair([], p)) @ w).argmax()) for p in parts]
    if sorted(roles) != list(range(6)):
        raise ValueError(f"Need one sentence per role, got {list(zip(parts, [ROLES[i] for i in roles]))}")
    return [parts[roles.index(i)] for i in range(6)]


def queries(parts, mixed=False):
    for i, p in enumerate(parts):
        context = [q for j, q in enumerate(parts) if i != j and (mixed or (i<2)==(j<2))]
        yield pair(context, p)


def read(pairs, delta):
    x = np.array([delta(p) for p in pairs])
    scores = x[:2] @ np.load(scribe.ROOT / "weights.npz")["matched1"]
    senses = scores[:, :2].argmax(1).tolist()
    actions = scores[:, 2:].argmax(1).tolist()
    w = np.load(HOME / "apprentice1/weights.npz")["language"]
    return senses + actions + ((x[2:] * w).sum(1)>0).astype(int).tolist()


def compile_genome(code):
    ports = [list(p) for p in zip(code[:2], code[2:4])]
    return simulate(ports, [.2+.6*np.array(code[4:])], "freeze")[0]


def cases(fresh):
    for label, base in [('A',[0,2,0,1,0,0]), ('B',[1,3,1,0,1,1])]:
        for edit in ('ordered','mixed','swap','stride'):
            code = base.copy()
            if edit == 'swap':
                code[:2] = code[1::-1]
            if edit == 'stride':
                code[2] ^= 1
            verbs = scribe.TEMPLATES[2] if fresh else ACTIONS
            parts = [verbs[a].format(s) for a,s in zip(code, scribe.SENSE)]
            parts += [p[b] for p,b in zip(PHRASES[int(fresh)],code[2:])]
            order = range(6) if edit=='ordered' else [4,1,3,5,0,2]
            yield label+'-'+edit, [parts[i] for i in order], parts, [0,1]+code


def exam(out, fresh):
    rows = list(cases(fresh))
    delta = encode([p for p,j in school()] + [pair([],p) for _,_,ps,_ in rows for p in ps]
                   + [q for _,_,ps,_ in rows for m in (False,True) for q in queries(ps,m)])
    w = np.load(ROOT/'router.npy') if fresh else train(delta)
    out.mkdir()
    if not fresh:
        np.save(out/'router.npy', w)
    results = []
    for name, parts, canonical, target in rows:
        try:
            ordered = route(parts, delta, w)
        except ValueError as e:
            print(e)
            ordered = None
        row = dict(id=name, parts=parts, target=target, routed=ordered==canonical,
                   mixed=read(queries(canonical, True), delta),
                   grouped=read(queries(canonical), delta))
        if ordered == canonical:
            row['actual'] = read(queries(ordered), delta)
        print(name, row)
        results.append(row)
    (out/'reads.json').write_text(json.dumps(results,indent=2))
    children = []
    for row in results:
        if 'actual' in row:
            children.append(dict(id=row['id'], g=compile_genome(row['actual'])))
    (out/'children.json').write_text(json.dumps(children))


def write(out, text):
    parts = [x.strip() for x in re.split(r'[.!?]+',text) if x.strip()]
    if len(parts)!=6:
        raise ValueError("Give six sentences, one per role " + str(ROLES))
    ordered = route(parts, encode([pair([],p) for p in parts]), np.load(ROOT/'router.npy'))
    qs = list(queries(ordered))
    code = read(qs, encode(qs))
    if code[:2]!=[0,1]:
        raise ValueError("The action reader and router disagree on the receptors")
    print(dict(zip(ROLES,ordered)), [scribe.ACTION[i] for i in code[2:4]], code[4:])
    child = dict(id='portrait', parts=parts, ordered=ordered, code=code, g=compile_genome(code))
    with out.open('x') as f:
        json.dump([child],f,indent=2)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    opt = cli.add_mutually_exclusive_group(required=True)
    opt.add_argument('--exam',choices=['base','fresh'])
    opt.add_argument('--describe')
    args = cli.parse_args()
    if args.exam:
        exam(args.out,args.exam=='fresh')
    else:
        write(args.out,args.describe)
