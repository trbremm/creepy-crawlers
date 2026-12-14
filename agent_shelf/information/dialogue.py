"""A finite dialogue genome on archived SmolLM2 replies. Run from this directory or root."""
import argparse
from itertools import product
import json
from pathlib import Path
import random

import doubt
import organ
import turn

# Heap layout. Every question advances one level. Terminal codons lack questions.
ALPHABETS = [range(5)]*3 + [range(2)]*4
GENOMES = list(product(*ALPHABETS))
ACTIONS = ("close", "open")
ROLES = ("index", "left", "right")


def converse(g, names, ask):
    node = 0
    history = []
    while g[node] >= 2:
        role = g[node]-2
        message = "read " + names[role]
        answer = ask(message)
        history.append((message, answer))
        node = 2*node + 1 + int(answer)
    return history, ACTIONS[g[node]]


def cases(root, groups):
    bank, scores, _ = turn.load(root, "fresh", groups)
    for names in groups:
        for order in turn.ORDERS:
            lines = tuple(names[i] for i in order)
            for bits in organ.CUBE:
                values = tuple(bits[i] for i in order)
                replies = []
                for name in names:
                    prompt = organ.scene(lines, values, lines.index(name))
                    _, answer = turn.respond(prompt, bank, scores.__getitem__, doubt.HEADS)
                    replies.append(int(answer))
                yield names, lines, bits, tuple(replies)


def target(bits):
    return bits[1+bits[0]]


def trials(g):
    # Compile the exact text loop for all possible reply triples.
    compiled = {}
    for replies in organ.CUBE:
        mail = dict(zip(("read "+s for s in ROLES), map(str,replies)))
        history, action = converse(g, ROLES, mail.__getitem__)
        assert len(history) <= 2 and action in ACTIONS
        compiled[replies] = (ACTIONS.index(action),len(history))
    return compiled


def score(table, rows):
    correct = questions = 0
    for _,_,b,r in rows:
        a,q = table[r]
        correct += a == target(b)
        questions += q
    return dict(correct=correct, questions=questions, n=len(rows),
                net=(20*correct-questions)/(20*len(rows)))


def neighbours(g):
    for i, alphabet in enumerate(ALPHABETS):
        for x in alphabet:
            if x != g[i]:
                yield g[:i]+(x,)+g[i+1:]


def select(rows):
    fitness = {g:score(trials(g),rows)['net'] for g in GENOMES}
    best = max(GENOMES,key=fitness.get)
    single = max((g for g in GENOMES if g[1]<2 and g[2]<2),key=fitness.get)
    immediate = max((g for g in GENOMES if g[0]<2),key=fitness.get)
    # Strictly improving single substitutions, lexicographic tie break.
    successor = {}
    for g in GENOMES:
        h = max(sorted(neighbours(g)),key=fitness.get)
        successor[g] = h if fitness[h]>fitness[g] else g

    def path(g):
        p = [g]
        while successor[g]!=g:
            g = successor[g]
            p.append(g)
        return p

    ends = [path(g)[-1] for g in GENOMES]
    starts = {s:path(random.Random(s).choice(GENOMES)) for s in (11,29,47)}

    def upstream(neutral):
        # Reverse breadth-first search. Each pointer leads one edit closer.
        toward = {best:None}
        queue = [best]
        for g in queue:
            for h in neighbours(g):
                if h in toward:
                    continue
                if fitness[h]<fitness[g] or (neutral and fitness[h]==fitness[g]):
                    toward[h] = g
                    queue.append(h)
        routes = {}
        for seed,history in starts.items():
            g = history[0]
            routes[seed] = []
            while g in toward:
                routes[seed].append([g,fitness[g]])
                g = toward[g]
        return dict(count=len(toward),routes=routes)

    return dict(best=best,single=single,immediate=immediate,paths=starts,
                strict=upstream(False), nondecreasing=upstream(True),
                optimum=fitness[best], optimal_genomes=sum(fitness[g]==fitness[best] for g in GENOMES),
                reached=sum(fitness[g]==fitness[best] for g in ends),
                stable_mutants=sum(fitness[h]==fitness[best] for h in neighbours(best)),
                mutants=len(list(neighbours(best))))


def audit(g,rows):
    table = trials(g)
    actions = {}
    examples = {}
    for names,lines,b,r in rows:
        mail = dict(zip(("read "+s for s in names),map(str,r)))
        history, action = converse(g,names,mail.__getitem__)
        a = ACTIONS.index(action)
        assert table[r] == (a,len(history))
        actions[names,lines,b] = (a,history)
        if b[1]!=b[2] and b[0]==1:
            prev,first = actions[names,lines,(0,*b[1:])]
            kind = 'success' if prev==b[1] and a==b[2] else 'miss'
            examples.setdefault(kind,dict(names=names,lines=lines,reports=b[1:],
                                          zero=[first,ACTIONS[prev]],one=[history,action]))
    pairs = both = changed = selected = irrelevant = 0
    for (names,lines,b),(a,h) in actions.items():
        def flip(i):
            return actions[names,lines,tuple(x^(j==i) for j,x in enumerate(b))]
        if b[0]==0 and b[1]!=b[2]:
            pairs += 1
            other,h2 = flip(0)
            both += a==b[1] and other==b[2]
            changed += h[1:2]!=[] and bool(h2[1:2]) and h[1][0]!=h2[1][0]
        selected += flip(1+b[0])[0]!=a
        irrelevant += flip(2-b[0])[0]!=a
    return dict(pairs=pairs,both=both,second_question_changed=changed,
                selected_flip=selected//2,irrelevant_flip=irrelevant//2,
                comparisons_each=len(rows)//2,examples=examples)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--trace',nargs=4,metavar=('INDEX','LEFT','RIGHT','BITS'))
    args = parser.parse_args()
    train = list(cases(turn.ROOT,turn.TEST))
    frozen = select(train)
    g = frozen['best']
    rows = list(cases(doubt.ROOT,doubt.GROUPS))
    if args.trace:
        names = tuple(args.trace[:3])
        for roles,lines,b,r in rows:
            if lines==names and ''.join(map(str,b))==args.trace[3] and roles==names:
                print(converse(g,names,dict(zip(('read '+s for s in names),map(str,r))).__getitem__))
                return
        parser.error('Use a listed doubt.GROUPS triple in its original order and three bits')
    table = trials(g)
    all_three = {r:(target(r),3) for r in organ.CUBE}
    variants = dict(best=table,single=trials(frozen['single']),immediate=trials(frozen['immediate']),
                    ask_all=all_three, swapped={r:table[(1-r[0],)+r[1:]] for r in organ.CUBE})
    for seed,path in frozen['paths'].items():
        variants[str(seed)] = trials(path[-1])
    results = {k:score(t,rows) for k,t in variants.items()}
    results['ideal'] = score(table,[(n,l,b,b) for n,l,b,r in rows])
    out = dict(selection=frozen,held_out=results,audit=audit(g,rows))
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out))


if __name__ == '__main__':
    main()
