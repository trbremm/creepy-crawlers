"""Fresh tasks with equal label budgets. No new training."""
from audit_live import F, g, np, torch, itertools


@torch.no_grad()
def challenge(seed):
    rng = np.random.default_rng(14000+seed)
    shelf = {}
    for key, state in torch.load(F/f'{seed}.pt',map_location='cpu',weights_only=True).items():
        model = g.Bud(g.GENOME)
        model.load_state_dict(state)
        shelf[key] = g.transition(model.eval())
    grid = np.array(list(itertools.product(range(8),range(4),range(4))))
    for trial in range(6):
        a,b = rng.choice(list(shelf),2)
        d = rng.permutation(8)
        pool,test = np.split(rng.permutation(grid),2)
        def ask(rows):
            x,u,v = rows.T
            return shelf[b][d[shelf[a][x,u]],v]
        # Score only identifiable solutions after eight answers. Later labels cannot
        # change a unique true solution. Stop before taking the ninth label.
        for active in (True,False):
            labels = []
            class Budget(Exception):
                pass
            def limited(rows):
                if len(labels)==8:
                    raise Budget
                labels.append(rows[0].tolist())
                return ask(rows)
            try:
                win,log = g.discover(shelf,pool,limited,np.random.default_rng(100*seed+trial),active)
                passed = win is not None and log[-1]['remaining']==1 and np.array_equal(
                    g.run(shelf,*win,test),ask(test))
            except Budget:
                passed = False
            yield a+b,active,passed
    win,log=g.discover(shelf,grid,lambda rows:np.zeros(len(rows),int),rng)
    assert win is None and log[-1]['remaining']==0
    print(seed,'constant rejected after',len(log))


if __name__=='__main__':
    rows=[row for s in (11,29,47) for row in challenge(s)]
    for active in [True,False]:
        results=[(pair,int(p)) for pair,flag,p in rows if flag==active]
        print('active',active,sum(p for pair,p in results),'of',len(results),results)
