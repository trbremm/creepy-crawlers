"""Replay every merge of main into a work branch from git history and list the files that conflicted.
A conflict is resolved by the time it is committed, so git keeps no record of it; `git merge-tree` re-runs the
three-way merge of the two parents and reports which paths would have conflicted.
   python results/workflow/conflict_replay.py [--since 2026-12-12] [--attrs FILE]
--attrs: a .gitattributes to apply during the replay (to test merge=union etc.)."""
import subprocess, re, sys, collections, json, os

def git(*a, ok=(0,)):
    r = subprocess.run(['git', *a], capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, r.stdout

since = sys.argv[sys.argv.index('--since') + 1] if '--since' in sys.argv else '2026-12-12'
attrs = sys.argv[sys.argv.index('--attrs') + 1] if '--attrs' in sys.argv else None
_, out = git('log', '--all', '--merges', f'--since={since}', '--format=%H|%P|%s')
rows = []
for l in out.splitlines():
    h, parents, subj = l.split('|', 2)
    ps = parents.split()
    if len(ps) != 2 or 'Merge pull request' in subj:
        continue
    if not re.search(r"\b(origin/)?main\b", subj):
        continue
    extra = ['--attr-source', attrs] if False else []
    env_cfg = []
    if attrs:
        env_cfg = ['-c', f'core.attributesFile={os.path.abspath(attrs)}']
    code, mt = git(*env_cfg, 'merge-tree', '--write-tree', '--name-only', '--no-messages', ps[0], ps[1])
    files = mt.splitlines()[1:] if code == 1 else []
    rows.append(dict(h=h[:8], subj=subj[:70], conflicts=[f for f in files if f]))
n = len(rows); c = [r for r in rows if r['conflicts']]
by = collections.Counter(f for r in rows for f in set(r['conflicts']))
print(f'main-into-branch merges since {since}: {n}; with a conflict: {len(c)} ({100*len(c)/max(n,1):.0f}%)')
for f, k in by.most_common(15):
    print(f'  {k:3}  {f}')
json.dump(dict(since=since, attrs=attrs, merges=rows), open(f'results/workflow/conflict_replay{"_" + os.path.basename(attrs) if attrs else ""}.json', 'w'), indent=1)
