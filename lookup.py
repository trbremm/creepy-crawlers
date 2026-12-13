"""Before you build: look up what the project already knows (owner, 2026-12-13: "agents frequently ignore learned lessons and reuse opportunities").

One command searches every place a lesson or a reusable thing lives, so nobody has to read a 6 MB log first:
LESSONS.md (distilled lessons), the shelf (library/parts via volumes.shelves), PARTS.md datasheets, SCHOOLS.md (worked
examples and failures that teach), the verification pool and debt items, and log entry titles.

   python lookup.py half density leg            -> best matches from every source
   python lookup.py adder input range --all     -> more hits per source
   python lookup.py --lessons                   -> every active lesson, by topic
   python lookup.py --check                     -> CI: LESSONS.md format, ids, links, length cap
   python lookup.py --harvest [--days 3]        -> recent log lines that sound like a lesson and are not in LESSONS.md yet

log/new.py and debt/pool.py submit call brief() so the lookup appears at the moment an entry or a lead is started.
Pure standard library; reads metadata only."""
import os, re, sys, glob, json, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(ROOT, 'LESSONS.md')
CAP = 80          # active lessons; past this, merge or retire before adding (LESSONS.md "Keeping it short")
LINE_MAX = 420    # characters per lesson line, links included
STOP = set('a an and are as at be by can do does for from has have how in into is it its not of on or the this that to was '
           'were what when where which with why will without one two new our we you'.split())
SYN = {'½x': 'half', '½×': 'half', '½': 'half', '0.5x': 'half', 'halfx': 'half', '2x': 'double', '3x': 'triple',
       'checkpoint': 'checkpoint', 'ckpt': 'checkpoint', 'adders': 'adder', 'fsum': 'adder'}
LESSON_RE = re.compile(r'^- \*\*(L\d{2,3})\*\* (.+)$')
LINK_RE = re.compile(r'\]\(([^)\s]+)\)')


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
            out.append(dict(id=m.group(1), topic=topic, text=m.group(2), links=LINK_RE.findall(m.group(2))))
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
        if not hl and not hs:
            return ''
        lines = ['Lookup for this title (python lookup.py <words> for more):']
        lines += ['  lesson ' + re.sub(r'\]\([^)]*\)', ']', r['text'])[:200] for r in hl]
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
            if len(line) > LINE_MAX:
                errs.append(f'line {n}: {lid} is {len(line)} characters; keep a lesson under {LINE_MAX} (detail belongs in the evidence)')
    if active > CAP:
        errs.append(f'{active} active lessons; the cap is {CAP}: merge or retire some before adding')
    return errs, active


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
    if args[0] == '--harvest':
        days = int(args[args.index('--days') + 1]) if '--days' in args else 3
        return harvest(days)
    n = 12 if '--all' in args else 5
    lookup(' '.join(a for a in args if a != '--all'), n)


if __name__ == '__main__':
    main()
