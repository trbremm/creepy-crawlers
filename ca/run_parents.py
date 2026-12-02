"""Train the parent volumes for the spatial-arithmetic experiment in parallel (one process each, 1 thread each).
Run from this folder:  python run_parents.py
  REPS=3            replicates; replicate r uses seeds 10*r + (0..4) for still, osc, ship, mixed, soup
  DEVS=cpu,cpu,cuda one worker slot per entry (default: 4 x cpu)
Writes runs/sp_<fam>_<seed>.pt and logs to runs/logs/; skips parents whose .pt already exists."""
import subprocess, sys, os, time
os.makedirs('runs/logs', exist_ok=True)
FAMS = ['still', 'osc', 'ship', 'mixed', 'soup']
REPS = int(os.environ.get('REPS', '1'))
DEVS = os.environ.get('DEVS', 'cpu,cpu,cpu,cpu').split(',')
jobs = [(f, 10 * r + i) for r in range(REPS) for i, f in enumerate(FAMS) if not os.path.exists(f'runs/sp_{f}_{10 * r + i}.pt')]
slots = {i: None for i in range(len(DEVS))}; t0 = time.time()
while jobs or any(slots.values()):
    for i, p in slots.items():
        if p is not None and p[0].poll() is not None:
            p[1].close(); print(f'{time.time() - t0:6.0f}s done', p[2], open(p[3]).read().strip().splitlines()[-1], flush=True)
            slots[i] = None
        if slots[i] is None and jobs:
            fam, seed = jobs.pop(0); log = f'runs/logs/parent_{fam}_{seed}.log'; fh = open(log, 'w')
            env = dict(os.environ, DEV=DEVS[i])
            slots[i] = (subprocess.Popen([sys.executable, 'spatial.py', fam, str(seed)], stdout=fh, stderr=subprocess.STDOUT, env=env), fh, f'{fam}_{seed}@{DEVS[i]}', log)
            print(f'{time.time() - t0:6.0f}s start {fam}_{seed} on {DEVS[i]}', flush=True)
    time.sleep(2)
