"""Score the "tool writes the PR body" change (owner pick 2026-12-13): of the merged PRs numbered above --after,
how many carry the template's sections filled in (not only the TODO placeholders), and how many name a lesson id.
Baseline before the change: 3 of 21 PRs (283-305) had "Lookup and reuse"; 10 of 21 named any lesson id.
   python results/workflow/pr_sections.py --after 317 [--n 20]     (uses `gh api`)"""
import json, re, subprocess, sys

def arg(name, default):
    return int(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default

after, n = arg('--after', 317), arg('--n', 20)
prs = []
for page in (1, 2, 3):
    out = subprocess.run(['gh', 'api', f'repos/trbremm/creepy-crawlers/pulls?state=closed&per_page=100&page={page}'],
                         capture_output=True, text=True).stdout
    prs += [p for p in json.loads(out or '[]') if p.get('merged_at') and p['number'] > after]
prs = sorted(prs, key=lambda p: p['merged_at'])[:n]

def section(body, name):
    m = re.search(r'##\s*' + name + r'[^\n]*\n(.*?)(?=\n##\s|\Z)', body or '', re.S)
    if not m:
        return None
    return re.sub(r'<!--.*?-->', '', m.group(1), flags=re.S).strip()

rows = []
for p in prs:
    b = p['body'] or ''
    lk = section(b, 'Lookup and reuse')
    rows.append(dict(n=p['number'], branch=p['head']['ref'], has=lk is not None, filled=bool(lk) and 'TODO' not in lk,
                     todo_left='TODO' in b, cites=bool(re.search(r'\bL\d\d\b', b))))
for r in rows:
    print(r)
k = len(rows)
print(f'{k} merged PRs after #{after}: section present {sum(r["has"] for r in rows)}, filled without TODO '
      f'{sum(r["filled"] for r in rows)}, any TODO left {sum(r["todo_left"] for r in rows)}, names a lesson {sum(r["cites"] for r in rows)}'
      f'  (baseline 3/21 section, 10/21 lesson)')
