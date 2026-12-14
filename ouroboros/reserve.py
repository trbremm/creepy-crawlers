"""Run python -m ouroboros.reserve. External score never enters the observer."""
from collections import Counter
from random import Random

from .spark import FULL, X, Y, TREE, PICK, read, rows, bit, spark, diagonal

# Use the reconstructed disagreement port for both suspicion and branch growth.
diff = {(a,b): read(TREE, dict(a=a,b=b), {'pick':PICK}) for a,b in rows(2)}


class Observer:
    def __init__(self, ask, credit, earn):
        self.base = [ask(i) for i in range(4)]
        self.known = dict(enumerate(self.base))
        self.todo = []
        self.credit = credit
        self.earn = earn
        self.visits = 0

    def remember(self, k, reply):
        self.known[k] = reply
        if diff[self.base[k % 4], reply]:
            # Depth-first. Follow only branches where the simple rule failed.
            self.todo.extend([k ^ 8, k ^ 4])

    def visit(self, k, ask, limit):
        base = self.base[k % 4]
        prediction = self.known.get(k, base)
        reply = ask(k)
        wrong = diff[prediction, reply]
        income = int(not wrong and diff[base, prediction])
        if self.earn == 'return':
            self.credit += int(self.visits > 0)
        elif self.earn in (True,'defer'):
            self.credit += income
        self.visits += 1
        if k not in self.known:
            self.remember(k, reply)
        queries = []
        if self.earn in ('defer','deferOnce') and self.visits == 1:
            return prediction, reply, income, queries
        while self.todo:
            if self.todo[-1] in self.known:
                self.todo.pop()
                continue
            if not self.credit or len(queries) >= limit:
                break
            self.credit -= 1
            q = self.todo.pop()
            answer = ask(q)
            queries.append((q, answer))
            self.remember(q, answer)
        return prediction, reply, income, queries


def fixture(seed):
    # Independent addresses into 16 frozen catalogues. Each gets four cold examples.
    return [diagonal(tuple(spark([0, FULL, X, Y], 10000+seed*16+i)[0]))
            for i in range(16)]


def schedule(seed, burst):
    rng = Random(90000+seed)
    # 256 visits either way. Site identity has no bearing on the hidden rule.
    sites = list(range(16))
    rng.shuffle(sites)
    visits = [(site,rng.randrange(4,16)) for i,site in enumerate(sites)
              for _ in range((61 if i<4 else 1) if burst else 16)]
    rng.shuffle(visits)
    return visits


def trial(worlds, visits, caps, earn=False, trace=None, budget=192):
    def sensor(site):
        return lambda k: bit(worlds[site],k)
    agents = [Observer(sensor(i),cap,earn) for i,cap in enumerate(caps)]
    spent = [0]*16
    totals = Counter()
    seen = set()
    for t,(i,k) in enumerate(visits):
        a = agents[i]
        before = a.credit
        guess, reply, income, probes = a.visit(k,sensor(i),budget-sum(spent))
        spent[i] += len(probes)
        totals['queries'] += len(probes)
        totals['correct'] += int(guess==reply)
        totals['income'] += income
        if (i,k) not in seen:
            totals['first'] += 1
            totals['first_correct'] += int(guess==reply)
        seen.add((i,k))
        if trace is not None:
            trace.append((t,i,k,guess,reply,before,income,probes,a.credit,list(a.todo)))
    totals['unknown'] = sum(16-len(a.known) for a in agents)
    totals['net'] = totals['income']-totals['queries']
    assert totals['unknown']+totals['first']+totals['queries'] >= 192
    return totals, spent


def run():
    data = [fixture(seed) for seed in range(64)]
    for burst in (True,False):
        results = {}
        for seed,worlds in enumerate(data):
            visits = schedule(seed,burst)
            trace = [] if seed==0 and burst else None
            earned, spent = trial(worlds,visits,[1]*16,True,trace)
            if trace:
                # The first time a branch wakes on a real prediction.
                wake = next((r for r in trace if r[5]==0 and r[6] and r[7]),None)
                if wake:
                    print('tick site address guess reply credit income probes left pending')
                    for r in trace[:wake[0]+1]:
                        if r[1]==wake[1]:
                            print(r)
            replay = spent.copy()
            Random(seed+4000).shuffle(replay)
            arms = {'earned':earned}
            for label,caps in [('passive',[0]*16),('one',[1]*16),('two',[2]*16),
                               ('unpruned',[12]*16),('prepaid',spent),('shuffled',replay)]:
                arms[label] = trial(worlds,visits,caps)[0]
            for name,initial,policy in [('pool',12,False),('return',1,'return')]:
                arms[name] = trial(worlds,visits,[initial]*16,policy,budget=sum(spent))[0]
                assert arms[name]['queries'] <= sum(spent)
            assert arms['prepaid']['queries'] <= earned['queries']
            for name,counts in arms.items():
                results.setdefault(name,Counter()).update(counts)
        print('burst' if burst else 'uniform', '64 batches x 256 visits')
        for label,totals in results.items():
            print(label,dict(totals))


def fresh():
    totals = {}
    for seed in range(64,128):
        worlds = fixture(seed)
        for burst in (True,False):
            visits = schedule(seed,burst)
            for name,policy in [('earned',True),('defer','defer'),
                                ('one',False),('deferOnce','deferOnce')]:
                result, spent = trial(worlds,visits,[1]*16,policy)
                if burst and name.startswith('defer'):
                    freq = Counter(i for i,k in visits)
                    assert all(not spent[i] for i in freq if freq[i]==1)
                totals.setdefault((burst,name),Counter()).update(result)
    for key, counts in totals.items():
        print('fresh',key,dict(counts))


if __name__ == '__main__':
    run()
    fresh()
