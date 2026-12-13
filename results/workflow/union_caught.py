"""Of the union merges that differ from the agent's own resolution, how many does a check catch?
Journal: a day with two headings, or two lines opening with the same link (site.py check). LESSONS.md: an id twice (lookup.py --check).
   python results/workflow/union_caught.py results/workflow/union.attrs
Run conflict_replay.py (no --attrs) first from a tree whose .gitattributes lacks the union lines: the work tree's
.gitattributes outranks core.attributesFile, so on main after this change the baseline replay already merges by union."""
import subprocess, sys, json, collections, re, os
attrs = os.path.abspath(sys.argv[1])
def git(*a):
    return subprocess.run(['git', *a], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
base = json.load(open('results/workflow/conflict_replay.json'))
out = collections.Counter()
for m in base['merges']:
    for f in ('docs/journal/index.html', 'LESSONS.md'):
        if f not in m['conflicts']:
            continue
        p1, p2 = git('rev-list', '--parents', '-n1', m['h']).split()[1:3]
        tree = git('-c', f'core.attributesFile={attrs}', 'merge-tree', '--write-tree', '--no-messages', p1, p2).splitlines()[0]
        uni, real = git('show', f'{tree}:{f}'), git('show', f'{m["h"]}:{f}')
        same = collections.Counter(uni.splitlines()) == collections.Counter(real.splitlines())
        if f == 'LESSONS.md':
            ids = re.findall(r'^- \*\*(L\d+)\*\*', uni, re.M); caught = len(ids) != len(set(ids))
        else:
            caught = False
            for body in re.findall(r'<article class="day" id="d[\d-]+">(.*?)</article>', uni, flags=re.S):
                links = re.findall(r'^<p>.{0,12}?<a href="([^"]+)">([^<]{0,60})', body, flags=re.M)
                if body.count('<h2') > 1 or any(n > 1 for n in collections.Counter(links).values()):
                    caught = True
        out[(f, 'same as agent' if same else ('differs, caught by check' if caught else 'differs, NOT caught'))] += 1
for k, v in sorted(out.items()):
    print(k, v)
