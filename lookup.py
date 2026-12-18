"""Before you build: look up what the project already knows (owner, 2026-12-13: "agents frequently ignore learned lessons and reuse opportunities").

One command searches every place a lesson or a reusable thing lives, so nobody has to read a 6 MB log first:
LESSONS.md (distilled lessons), the shelf (library/parts via volumes.shelves), PARTS.md datasheets, SCHOOLS.md (worked
examples and failures that teach), the verification pool and debt items, and log entry titles.

   python lookup.py half density leg            -> best matches from every source
   python lookup.py adder input range --all     -> more hits per source
   python lookup.py --lessons                   -> every active lesson, by topic
   python lookup.py --check                     -> CI: LESSONS.md format, ids, links, length cap
   python lookup.py --harvest [--days 3]        -> recent log lines that sound like a lesson and are not in LESSONS.md yet
   python lookup.py --diff [base]               -> fire the lessons whose cue matches what this branch changes (default base origin/main)
   python lookup.py --next-id                   -> the next free lesson id, counting ids on main and on every pushed branch
                                                   (parallel PRs took the same id; LESSONS.md is union-merged, --check catches twins)
   python lookup.py --pr-report EVENT.json      -> CI (report only): warn when a PR body has no filled "Lookup and reuse" section
   python lookup.py --pr [base] > body.md       -> the PR body: the template's sections, filled with this branch's log entries,
                                                   fired lessons, LESSONS.md and site changes; finish the TODO lines, then open the PR
                                                   with it (agents open PRs through the API, which never shows the template: L99)

Lessons are reflexes (LESSONS.md): a cue ("fires on": path globs, or ~regex over added lines), a reaction (Do:) and evidence.

log/new.py and debt/pool.py submit call brief() so the lookup appears at the moment an entry or a lead is started.
Pure standard library; reads metadata only."""
import os, re, sys, glob, json, datetime, fnmatch, subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(ROOT, 'LESSONS.md')
CAP = 120         # active lessons; past this, merge or retire before adding (LESSONS.md "Keeping it short")
LINE_MAX = 420    # characters per lesson line, links included
STOP = set('a an and are as at be by can do does for from has have how in into is it its not of on or the this that to was '
           'were what when where which with why will without one two new our we you'.split())
SYN = {'½x': 'half', '½×': 'half', '½': 'half', '0.5x': 'half', 'halfx': 'half', '2x': 'double', '3x': 'triple',
       'checkpoint': 'checkpoint', 'ckpt': 'checkpoint', 'adders': 'adder', 'fsum': 'adder'}
LESSON_RE = re.compile(r'^- \*\*(L\d{2,3})\*\* (.+)$')
LINK_RE = re.compile(r'\]\(([^)\s]+)\)')
CUE_SPLIT = ' · fires on: '


def split_cue(text):
    """Lesson text and its cues: path globs, and '~regex' cues over added lines."""
    body, _, cue = text.partition(CUE_SPLIT)
    return body, re.findall(r'`([^`]+)`', cue)


def words(text):
    out = []
    for w in re.findall(r'[a-z0-9½×.]+', text.lower().replace('-', ' ').replace('_', ' ')):
        w = w.strip('.')
        w = SYN.get(w, w)
        if len(w) < 2 or w in STOP:
            continue
        for suf in ('ing', 'ed', 'es', 's'):
            if len(w) > 4 and w.endswith(suf):
                w = w[:-len(suf)]; break
        out.append(w)
    return out


def score(query, text):
    """Share of query words found in the text (prefix match both ways for words of 4+ letters)."""
    if not query:
        return 0.0
    have = set(words(text)); hit = 0
    for q in query:
        if q in have or (len(q) >= 4 and any(h.startswith(q) or (len(h) >= 4 and q.startswith(h)) for h in have)):
            hit += 1
    return hit / len(query)


def read(path):
    try:
        with open(path, encoding='utf-8') as f:
            return f.read()
    except OSError:
        return ''


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, '/')


# ---------- sources -------------------------------------------------------------------------------------------

def lessons(text=None):
    """Active lessons as dicts: id, topic, text, links. Lines under '## Retired' are skipped."""
    out, topic = [], ''
    for line in (text if text is not None else read(LESSONS)).splitlines():
        if line.startswith('## '):
            topic = line[3:].strip()
            if topic.lower().startswith('retired'):
                break
            continue
        m = LESSON_RE.match(line)
        if m:
            body, cues = split_cue(m.group(2))
            out.append(dict(id=m.group(1), topic=topic, text=body, cues=cues, links=LINK_RE.findall(body)))
    return out


def shelf_jobs():
    """One row per shelf job: label, counts by status, ready ids. Empty if the shelf index cannot load here."""
    try:
        sys.path.insert(0, ROOT)
        from volumes.shelves import inventory
        data = inventory()
    except Exception as e:                                         # never block a lookup on the shelf index
        return [dict(text=f'(shelf index unavailable: {e.__class__.__name__}; run python -m volumes.shelves)', key='')]
    jobs = {}
    for p in data['parts']:
        j = jobs.setdefault((p['shelf'], p['job']), dict(label=p['label'], ids=[], ready=[], made=set(), bars=set()))
        j['ids'].append(p['id']); j['made'].add(p['made_of'])
        if p['status'] == 'ready':
            j['ready'].append(p['id'])
        if p.get('bar'):
            j['bars'].add(str(p['bar'])[:80])
    rows = []
    for (shelf, job), j in sorted(jobs.items()):
        ex = ', '.join(j['ready'][:4] or j['ids'][:3])
        text = (f'{shelf}/{job}: {j["label"]} · {len(j["ready"])} ready of {len(j["ids"])} · e.g. {ex}'
                f'  (python -m volumes.shelves --job "{job}")')
        rows.append(dict(text=text, key=' '.join([shelf, job, j['label'], ' '.join(j['ids']), ' '.join(j['made']), ' '.join(j['bars'])])))
    for o in data.get('outside', []):
        rows.append(dict(text=f'outside library: {o.get("id", "")} ({o.get("made_of", "")}) {o.get("label", o.get("job", ""))}',
                         key=json.dumps(o, default=str)))
    return rows


def paragraphs(path, start=r'^\*\*|^### |^\| '):
    """Datasheet paragraphs (PARTS.md) or headed sections and table rows (SCHOOLS.md)."""
    rows, here = [], ''
    for line in read(path).splitlines():
        if line.startswith('## '):
            here = line[3:].strip()
        if re.match(start, line) and not set(line) <= set('|- :'):
            first = re.sub(r'\s+', ' ', line).strip()
            rows.append(dict(text=f'{rel(path)} · {here[:40]} · {first[:200]}', key=here + ' ' + line))
    return rows


def debt_items():
    rows = []
    for kind in ('pool', 'research', 'tech'):
        for path in sorted(glob.glob(os.path.join(ROOT, 'debt', kind, '2*.md'))):
            body = read(path); title = body.splitlines()[0].lstrip('# ').strip() if body else ''
            verbs = re.findall(r'^### .*? · (\w+)\s*$', body, re.M)
            claim = re.search(r'## (?:Claim|Owed)\n(.+)', body)
            rows.append(dict(text=f'{kind:8} {verbs[-1] if verbs else "?":9} {title}  ({rel(path)})',
                             key=title + ' ' + (claim.group(1) if claim else '')))
    return rows


def log_titles():
    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'log', '2*', '*.md')), reverse=True):
        with open(path, encoding='utf-8', errors='replace') as f:
            first = f.readline().strip().lstrip('# ').strip()
        rows.append(dict(text=f'{first}  ({rel(path)})', key=first))
    for path in sorted(glob.glob(os.path.join(ROOT, 'log', '2*.md')), reverse=True):
        for line in read(path).splitlines():
            if line.startswith('## '):
                rows.append(dict(text=f'{line[3:].strip()}  ({rel(path)})', key=line))
    return rows


def best(query, rows, n, floor):
    scored = [(score(query, r['key']), i, r) for i, r in enumerate(rows)]
    scored = [s for s in scored if s[0] >= floor]
    scored.sort(key=lambda s: (-s[0], s[1]))                         # ties keep source order (log: newest first)
    return [r for _, _, r in scored[:n]]


# ---------- commands ------------------------------------------------------------------------------------------

def lookup(text, n=5):
    q = words(text)
    if not q:
        sys.exit(__doc__)
    floor = 1.0 if len(q) == 1 else 0.5
    print(f'Lookup: {" ".join(q)}\n')
    les = [dict(text=f'{l["id"]} [{l["topic"]}] {l["text"]}', key=l['topic'] + ' ' + l['text']) for l in lessons()]
    sections = [
        ('Lessons (LESSONS.md): check these before you design or tune', les, n),
        ('Shelf jobs (library/parts): reuse before you school', shelf_jobs(), n),
        ('Datasheets (PARTS.md)', paragraphs(os.path.join(ROOT, 'PARTS.md'), r'^\*\*'), max(3, n // 2)),
        ('Worked examples and failures (SCHOOLS.md)', paragraphs(os.path.join(ROOT, 'SCHOOLS.md'), r'^### |^\| '), max(3, n // 2)),
        ('Pool leads and debt items (debt/)', debt_items(), n),
        ('Log entries, newest first (log/)', log_titles(), n),
    ]
    for title, rows, k in sections:
        hits = best(q, rows, k, floor)
        print(f'== {title}')
        for r in hits:
            print('  ' + r['text'][:LINE_MAX])
        if not hits:
            print('  (nothing)')
        print()
    print('Say in your prediction entry or PR what this suggested: the part or lesson you reuse, or the mismatch that rules it out.')


def brief(text, out=sys.stderr, k=3):
    """A few lines for log/new.py and debt/pool.py: the top lessons and shelf jobs for a title. Never raises."""
    try:
        q = words(text)
        if not q:
            return ''
        les = [dict(text=f'{l["id"]} {l["text"]}', key=l['topic'] + ' ' + l['text']) for l in lessons()]
        hl = best(q, les, k, 0.34); hs = best(q, shelf_jobs(), k, 0.5)
        shown = {r['text'].split()[0] for r in hl}
        fired = [(l, why) for l, why in fire(*changes()) if l['id'] not in shown][:k]
        if not hl and not hs and not fired:
            return ''
        lines = ['Lookup for this title (python lookup.py <words> for more):']
        lines += ['  lesson ' + re.sub(r'\]\([^)]*\)', ']', r['text'])[:200] for r in hl]
        lines += [f'  reflex {l["id"]} (you changed {why}) ' + re.sub(r'\]\([^)]*\)', ']', l['text'])[:180] for l, why in fired]
        lines += ['  shelf  ' + r['text'].split('  (python')[0][:160] for r in hs]
        msg = '\n'.join(lines)
        if out:
            print(msg, file=out)
        return msg
    except Exception:
        return ''


def show_lessons():
    topic = None
    for l in lessons():
        if l['topic'] != topic:
            topic = l['topic']; print(f'\n== {topic}')
        plain = re.sub(r'\]\([^)]*\)', ']', l['text'])
        print(f'  {l["id"]} {plain}')


def check(text=None, root=ROOT):
    """Problems in LESSONS.md: format, unique ids, a working evidence link per active lesson, retired lines point somewhere."""
    text = text if text is not None else read(LESSONS)
    errs, seen, retired = [], {}, False
    active = 0
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith('## '):
            retired = line[3:].strip().lower().startswith('retired')
            continue
        if not line.startswith('- **L'):
            continue
        m = LESSON_RE.match(line)
        if not m:
            errs.append(f'line {n}: a lesson line is "- **Lnn** text ([evidence](path))"'); continue
        lid = m.group(1)
        if lid in seen:
            errs.append(f'line {n}: {lid} already used on line {seen[lid]} (ids are never reused)')
        seen[lid] = n
        links = [l for l in LINK_RE.findall(line) if not l.startswith('#')]
        if not links:
            errs.append(f'line {n}: {lid} has no evidence link')
        for l in links:
            if re.match(r'https?://', l):
                continue
            p = os.path.normpath(os.path.join(root, l.split('#')[0]))
            if not os.path.exists(p):
                errs.append(f'line {n}: {lid} links {l}, which does not exist')
        if retired:
            if not re.search(r'(→|->) ?L\d+|wrong:|superseded|no longer', line):
                errs.append(f'line {n}: retired {lid} must say "→ Lnn" (replaced by) or "wrong:" / "no longer" (why)')
        else:
            active += 1
            for c in split_cue(m.group(2))[1]:
                if c.startswith('~'):
                    try: re.compile(c[1:])
                    except re.error: errs.append(f'line {n}: {lid} cue {c} is not a valid regex')
            if len(line.partition(CUE_SPLIT)[0]) > LINE_MAX:
                errs.append(f'line {n}: {lid} is {len(line)} characters; keep a lesson under {LINE_MAX} (detail belongs in the evidence)')
    if active > CAP:
        errs.append(f'{active} active lessons; the cap is {CAP}: merge or retire some before adding')
    return errs, active


def changes(base=None):
    """Changed paths and added lines: base...HEAD if base is given, else the working tree against HEAD plus untracked files."""
    def git(*a):
        r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
        return r.stdout if r.returncode == 0 else ''
    rng = [base, 'HEAD'] if base else ['HEAD']
    paths = set(git('diff', '--name-only', *rng).split())
    if not base:
        paths |= set(git('ls-files', '--others', '--exclude-standard').split())
    added = [l[1:] for l in git('diff', '-U0', *rng, '--', '.', ':(exclude)*.md', ':(exclude)docs', ':(exclude)*.html').splitlines()
             if l.startswith('+') and not l.startswith('+++')]
    return sorted(paths - {'LESSONS.md'}), added


def fire(paths, added, items=None):
    """Lessons whose cue matches a changed path or an added line, each with what triggered it."""
    out = []
    for l in items if items is not None else lessons():
        why = None
        for c in l['cues']:
            if c.startswith('~'):
                rx = re.compile(c[1:])
                hit = next((a for a in added if rx.search(a)), None)
                if hit is not None:
                    why = f'added line matches {c}'; break
            else:
                hit = next((p for p in paths if fnmatch.fnmatch(p, c)), None)
                if hit:
                    why = hit; break
        if why:
            out.append((l, why))
    return out


def reflexes(base=None):
    paths, added = changes(base)
    hits = fire(paths, added)
    print(f'Reflexes for {len(paths)} changed file(s) ({"since " + base if base else "working tree"}):')
    for l, why in hits:
        plain = re.sub(r'\]\([^)]*\)', ']', l['text'])
        print(f'  {l["id"]} ({why}) {plain[:300]}')
    if not hits:
        print('  (no lesson cue matches these changes)')
    else:
        print('Say in the PR which of these you checked (the "Lookup and reuse" section).')


def next_id(fetch=True):
    """One past the highest lesson id written anywhere a parallel PR could be holding one: this tree, main and every
    pushed branch (after a fetch). Ids are never reused, so a gap is harmless and a collision is not."""
    def git(*a):
        r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
        return r.stdout if r.returncode == 0 else ''
    if fetch:
        subprocess.run(['git', 'fetch', '-q', 'origin', '+refs/heads/*:refs/remotes/origin/*'], cwd=ROOT, capture_output=True)
    texts = [read(LESSONS)]
    for ref in git('for-each-ref', '--format=%(refname)', 'refs/remotes/origin').split():
        texts.append(git('show', f'{ref}:LESSONS.md'))
    ids = [int(m) for t in texts for m in re.findall(r'^- \*\*L(\d{2,3})\*\*', t, re.M)]
    return f'L{max(ids, default=0) + 1:02d}', len(texts)


def pr_report(path):
    """Report-only check of a PR body (owner, 2026-12-13: "Add the ci report"). Reads the pull_request event JSON
    (or a Markdown file); never fails the job. Returns the list of problems."""
    text = open(path, encoding='utf-8').read()
    try:
        body = (json.loads(text).get('pull_request') or {}).get('body') or ''
    except ValueError:
        body = text
    problems = []
    m = re.search(r'^##\s*Lookup and reuse[^\n]*\n(.*?)(?=^##\s|\Z)', body, re.S | re.M)
    if not m:
        problems.append('the PR body has no "## Lookup and reuse" section')
    else:
        sec = re.sub(r'<!--.*?-->', '', m.group(1), flags=re.S).strip()
        if not sec:
            problems.append('"Lookup and reuse" is empty')
        elif all('TODO' in l for l in sec.splitlines() if l.strip()):
            problems.append('"Lookup and reuse" still holds only TODO lines')
    for p in problems:
        print(f'::warning title=PR body::{p}. Write the body with `python lookup.py --pr origin/main > body.md`, '
              'finish its TODO lines, and set it as the PR description (AGENTS.md, "Before you build").')
    if not problems:
        print('PR body: "Lookup and reuse" is filled.')
    return problems


LINK_TEXT = re.compile(r'\]\([^)]*\)')


def pr_body(base='origin/main'):
    """The PR template's sections, prefilled from what the branch changes, so the reuse rule sits at the act of opening a PR."""
    mb = subprocess.run(['git', 'merge-base', base, 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    base = mb or base                      # only what this branch adds, even when main has moved on
    paths, added = changes(base)
    hits = fire(paths, added)
    logs = [p for p in paths if re.match(r'log/\d{4}-\d\d-\d\d/\d{4}-.+\.md$', p)]
    def git(*a):
        r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
        return r.stdout if r.returncode == 0 else ''
    new_lessons = [l[3:].strip() for l in git('diff', '-U0', base, 'HEAD', '--', 'LESSONS.md').splitlines()
                   if l.startswith('+') and LESSON_RE.match(l[1:].strip()) and '→' not in l and 'wrong:' not in l]
    site = sorted({p.split('/')[1] for p in paths if p.startswith('docs/') and p.count('/') >= 2 and not p.startswith('docs/style/')})
    out = ['## What changed and what it shows', '']
    out += [f'- Log: `{p}`' for p in logs] or ['- (no log entry in this branch)']
    out += ['', 'TODO: the result with numbers and how many seeds/worlds it rests on.', '', '## Lookup and reuse', '']
    if hits:
        out += ['Lessons this branch fires (`python lookup.py --diff`). Say for each whether you checked it and how:']
        out += [f'- {l["id"]} ({why}): {LINK_TEXT.sub("]", l["text"])[:160]} TODO checked / not relevant because ...'
                for l, why in hits]
    else:
        out += ['No lesson cue matches these changes.']
    out += ['', 'TODO: shelf parts reused (`python lookup.py <operation>`), or "nothing relevant".', '',
            '## Lesson for the next worker', '']
    out += [f'- {re.sub(r" · fires on: .*$", "", l)[:200]}' for l in new_lessons] or ['TODO: a LESSONS.md line, or "none".']
    decisions = sorted(p for p in paths if p.startswith("librarian/decisions/") and p.endswith(".json"))
    out += ["", "## Librarian", ""]
    out += [f"- [{p}]({p})" for p in decisions] or ["TODO: run python -m pandora librarian record --help before opening the PR."]
    out += ['', '## Site', '']
    journal = 'docs/journal/index.html' in paths
    out += [f'Journal line: {"yes" if journal else "TODO: none (say why)"}. Pages: {", ".join(site) if site else "none"}.']
    print('\n'.join(out))


HINT = re.compile(r'\b(lesson|gotcha|was wrong|misled|the real cause|turned out|never again|do not repeat|root cause)\b', re.I)


def harvest(days=3):
    """Recent log lines that read like a lesson, from entries LESSONS.md does not cite yet."""
    cited = set(LINK_RE.findall(read(LESSONS)))
    cut = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    found = 0
    for path in sorted(glob.glob(os.path.join(ROOT, 'log', '2*', '*.md'))):
        day = os.path.basename(os.path.dirname(path))
        if day < cut or rel(path) in cited:
            continue
        for line in read(path).splitlines():
            for sent in re.split(r'(?<=[.!?])\s+', line):
                if HINT.search(sent) and len(sent) > 30:
                    print(f'{rel(path)}: {sent.strip()[:240]}'); found += 1
    print(f'\n{found} candidate line(s). Add the ones that would change someone else\'s next decision to LESSONS.md, one line each.')


def main():
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'):
        sys.exit(__doc__)
    if args[0] == '--check':
        errs, active = check()
        for e in errs:
            print('ERROR', e)
        print(f'LESSONS.md: {active} active lesson(s), cap {CAP}, {len(errs)} error(s)')
        sys.exit(1 if errs else 0)
    if args[0] == '--lessons':
        return show_lessons()
    if args[0] == '--diff':
        return reflexes(args[1] if len(args) > 1 else 'origin/main')
    if args[0] == '--pr-report':
        pr_report(args[1])
        return
    if args[0] == '--next-id':
        nid, n = next_id('--no-fetch' not in args)
        print(f'{nid}   (highest id + 1 over this tree and {n - 1} pushed branch(es))')
        return
    if args[0] == '--pr':
        return pr_body(args[1] if len(args) > 1 else 'origin/main')
    if args[0] == '--harvest':
        days = int(args[args.index('--days') + 1]) if '--days' in args else 3
        return harvest(days)
    n = 12 if '--all' in args else 5
    lookup(' '.join(a for a in args if a != '--all'), n)


if __name__ == '__main__':
    main()
