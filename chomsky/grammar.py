"""SLR(1) construction. Rules are data, never Python expressions."""
from collections import defaultdict, deque

EOF = "$"
START = "@start"


class Grammar:
    def __init__(self, rules):
        if not isinstance(rules, list) or not 1 <= len(rules) <= 128:
            raise ValueError("Supply 1 to 128 rules as lists")
        for rule in rules:
            if (not isinstance(rule, list) or not 1 <= len(rule) <= 33 or
                    any(not isinstance(s, str) or not s or s in (EOF, START) for s in rule)):
                raise ValueError("Use [lhs, ...rhs] with nonempty symbols. $ and @start are reserved")
        self.start = rules[0][0]
        self.rules = [(START, (self.start,))]+[(r[0], tuple(r[1:])) for r in rules]
        heads = defaultdict(list)
        for i, (lhs, _) in enumerate(self.rules):
            heads[lhs].append(i)
        self.nonterm = sorted(set(heads)-{START})
        self.tokens = sorted({s for _, rhs in self.rules for s in rhs}-set(heads))+[EOF]
        self.nullable = set()
        self.first = {s: {s} for s in self.tokens}
        self.first.update({s: set() for s in heads})
        self.follow = {s: set() for s in heads}
        self.follow[START].add(EOF)
        while True:
            size = len(self.nullable)+sum(map(len, self.first.values()))+sum(map(len, self.follow.values()))
            for lhs, rhs in self.rules:
                for s in rhs:
                    self.first[lhs].update(self.first[s])
                    if s not in self.nullable:
                        break
                else:
                    self.nullable.add(lhs)
                trailer = self.follow[lhs].copy()
                for s in reversed(rhs):
                    if s in heads:
                        self.follow[s].update(trailer)
                    trailer = trailer | self.first[s] if s in self.nullable else self.first[s].copy()
            if size == len(self.nullable)+sum(map(len, self.first.values()))+sum(map(len, self.follow.values())):
                break

        def closure(items):
            result = set(items)
            todo = deque(result)
            while todo:
                i, pos = todo.popleft()
                rhs = self.rules[i][1]
                if pos < len(rhs):
                    for j in heads.get(rhs[pos], ()):
                        if (j, 0) not in result:
                            result.add((j, 0))
                            todo.append((j, 0))
            return frozenset(result)

        self.states = [closure([(0, 0)])]
        self.paths = [[]]
        ids = {self.states[0]: 0}
        self.edges, self.actions, self.conflicts = [], [], []
        for state, items in enumerate(self.states):
            next_items, choices = defaultdict(set), defaultdict(set)
            for i, pos in items:
                lhs, rhs = self.rules[i]
                if pos < len(rhs):
                    sym = rhs[pos]
                    next_items[sym].add((i, pos+1))
                    if sym in self.tokens:
                        choices[sym].add(1)
                elif i == 0:
                    choices[EOF].add(2)
                else:
                    for sym in self.follow[lhs]:
                        choices[sym].add(i+2)
            edges = {}
            for sym in sorted(next_items):
                child = closure(next_items[sym])
                if child not in ids:
                    if len(ids) >= 1024:
                        raise ValueError("Grammar exceeds the 1024-state limit")
                    ids[child] = len(ids)
                    self.states.append(child)
                    self.paths.append(self.paths[state]+[sym])
                edges[sym] = ids[child]
            self.edges.append(edges)
            row = {}
            for token in self.tokens:
                acts = sorted(choices[token])
                if len(acts) > 1:
                    self.conflicts.append(dict(state=state, prefix=self.paths[state], token=token,
                                               choices=[self.describe(a) for a in acts]))
                elif acts:
                    row[token] = acts[0]
            self.actions.append(row)

    def describe(self, action):
        if action < 3:
            return ("reject", "shift", "accept")[action]
        lhs, rhs = self.rules[action-2]
        return "reduce "+lhs+" -> "+" ".join(rhs)

    def report(self):
        return dict(start=self.start, tokens=self.tokens, nullable=sorted(self.nullable-{START}),
                    first={k: sorted(self.first[k]) for k in self.nonterm},
                    follow={k: sorted(self.follow[k]) for k in self.nonterm},
                    states=len(self.states), conflicts=self.conflicts)

    def parse(self, tokens):
        if self.conflicts:
            raise ValueError("Unresolved SLR conflict")
        if EOF in tokens or len(tokens) > 512:
            raise ValueError("Reserved end marker or excessive input")
        states, nodes, steps, pos = [0], [], [], 0
        for _ in range(256*(len(tokens)+1)):
            token = tokens[pos] if pos < len(tokens) else EOF
            state = states[-1]
            action = self.actions[state].get(token, 0)
            steps.append([state, token, action])
            if not action:
                return dict(ok=False, at=pos, expected=sorted(self.actions[state]), steps=steps)
            if action == 1:
                states.append(self.edges[state][token])
                nodes.append(pos)
                pos += 1
            elif action == 2:
                return dict(ok=True, tree=nodes[0], steps=steps)
            else:
                index = action-2
                lhs, rhs = self.rules[index]
                children = nodes[-len(rhs):] if rhs else []
                if rhs:
                    del nodes[-len(rhs):]
                    del states[-len(rhs):]
                nodes.append([index, *children])
                states.append(self.edges[states[-1]][lhs])
        raise ValueError("Reduction limit exceeded")
