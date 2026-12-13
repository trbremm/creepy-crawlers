"""Retrospective routing test: would a local (file-cued) start-of-session list
have shown each agent the debt/pool items it actually acted on, and how much
shorter would it be than the full list? Reads git history of origin/main only."""
import glob, re, subprocess, json, collections, sys, os

def git(*a):
    return subprocess.run(['git', *a], capture_output=True, text=True).stdout

PATH = re.compile(r'`?((?:[A-Za-z_][\w.-]*/)+[\w.*-]+\.(?:py|md|json|html|js))`?')

def item_paths(text):
    ps = set()
    for m in PATH.finditer(text):
        p = m.group(1)
        if p.startswith(('debt/', 'log/')):   # the channel itself and the archive are not cues
            continue
        ps.add(p)
    return ps

def cue_dirs(paths):
    return {os.path.dirname(p) for p in paths if os.path.dirname(p)}

def local(item_ps, files):
    dirs = cue_dirs(item_ps)
    for f in files:
        if f in item_ps or os.path.dirname(f) in dirs:
            return True
    return False

# merged PRs on main with time and changed files
prs = []
for l in git('log', '--first-parent', 'origin/main', '--merges', '--format=%H %cI %s').splitlines():
    if 'Merge pull request' not in l:
        continue
    h, t = l.split()[:2]
    n = int(re.search(r'#(\d+)', l).group(1))
    files = git('diff', '--name-only', h + '^1', h).split()
    # debt notes are stamped in Europe/Amsterdam (UTC+1 in December): put merge times on the same clock
    import datetime as _dt
    t = (_dt.datetime.fromisoformat(t).astimezone(_dt.timezone(_dt.timedelta(hours=1)))).isoformat()
    prs.append(dict(h=h, t=t[:16], n=n, files=files))

# items: first-note time, status-changing notes, paths in text
items = []
for f in sorted(glob.glob('debt/pool/2026-*.md') + glob.glob('debt/research/2026-*.md') + glob.glob('debt/tech/2026-*.md')):
    t = open(f, encoding='utf-8').read()
    notes = re.findall(r'^### (\d{4}-\d\d-\d\d \d\d:\d\d) · ([^·]+?) · (\w+)', t, re.M)
    if not notes:
        continue
    items.append(dict(f=f, opened=notes[0][0].replace(' ', 'T'), notes=notes, paths=item_paths(t)))

# which PR first carried each acting note (claim/verdict/answer/close by someone other than the opener)
def pr_of_note(item, note):
    stamp = f'### {note[0]} · {note[1].strip()} · {note[2]}'
    for c in git('log', '--format=%H', '--reverse', 'origin/main', '--', item['f']).split():
        if stamp in git('show', f'{c}:{item["f"]}'):
            for pr in prs:   # first merge (oldest) that contains c
                pass
            cont = [pr for pr in prs if subprocess.run(['git', 'merge-base', '--is-ancestor', c, pr['h']]).returncode == 0]
            return min(cont, key=lambda p: p['t']) if cont else None
    return None

acts = []
for it in items:
    opener = it['notes'][0][1].strip()
    for note in it['notes'][1:]:
        if note[2] in ('claim', 'verified', 'failed', 'reframed', 'answer', 'close') and note[1].strip() != opener:
            pr = pr_of_note(it, note)
            if pr is None:
                continue
            others = [x for x in pr['files'] if not x.startswith(('debt/', 'log/', 'docs/journal/'))]
            acts.append(dict(item=it['f'], verb=note[2], by=note[1].strip(), pr=pr['n'],
                             has_cue=bool(it['paths']), routed=local(it['paths'], others)))

# load: for every PR, open items at its time vs items local to its files
load = []
for pr in prs:
    if pr['t'] < '2026-12-12T19:00':
        continue
    def still_open(it):
        past = [nt for nt in it['notes'] if nt[0].replace(' ', 'T') <= pr['t']]
        return past and past[-1][2] not in ('close', 'verified', 'failed', 'reframed')
    open_items = [it for it in items if still_open(it)]
    files = [x for x in pr['files'] if not x.startswith(('debt/', 'log/', 'docs/journal/'))]
    loc = [it for it in open_items if local(it['paths'], files)]
    load.append((pr['n'], len(open_items), len(loc)))

out = dict(acts=acts, load=load)
json.dump(out, open('results/workflow/route_test.json', 'w'), indent=1)
print('acting notes by someone other than the opener:', len(acts))
print('  item names any path:', sum(a['has_cue'] for a in acts))
print('  routed by file cue to the acting PR:', sum(a['routed'] for a in acts))
for a in acts:
    print('   ', a['verb'], a['by'], 'PR', a['pr'], 'routed' if a['routed'] else '-', a['item'][10:70])
tot = sum(o for _, o, _ in load); loc = sum(l for _, _, l in load)
print(f'PRs since 12-12 19:00: {len(load)}; mean open items {tot/len(load):.1f}; mean routed {loc/len(load):.1f}; '
      f'median routed {sorted(l for *_, l in load)[len(load)//2]}; PRs with 0 routed {sum(l==0 for *_, l in load)}')
