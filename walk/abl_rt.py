import os, sys, json, numpy as np
import tentskill as ts
f = sys.argv[1]; th = np.load(f)['theta']
on = ts.tests('lift', lambda n: ts.CellCtl(th, n))
ts.World.rich = lambda self, P, a: np.zeros((self.n, 6))
off = ts.tests('lift', lambda n: ts.CellCtl(th, n))
print(f, 'rich on: lift %.0f drop %.0f' % (100*on['lifted_15cm'], 100*on['dropped']), '| rich off: lift %.0f drop %.0f' % (100*off['lifted_15cm'], 100*off['dropped']), flush=True)
