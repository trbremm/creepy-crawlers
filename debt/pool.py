"""The verification pool (debt/pool/, see debt/pool/README.md). Model agnostic: the rules name acts, not models.

Any agent or the owner submits a result as a lead. Someone other than the submitter verifies it against the
written criteria and records a verdict. Only a verified lead lets a part be marked ready on the shelf.

   python debt/pool.py submit "Claim in one line" --by <agent>[:<session>] [--author <agent>,...] [--area A] [--parts id1,id2]
   python debt/pool.py                 leads waiting for a verifier, then verdicts so far
   python debt/pool.py check           pool items are well formed and every verdict is independent (CI)
   python debt/pool.py check --strict  also fail on new ready parts with no verified lead (the shelf gate)

Agents are labels `<agent>[:<session>]`. A verdict is independent when it is written by neither the submitter
nor an author of the result (`Author:`, default the submitter):
a different agent, or the same agent with a different, named session. A bare label without a session
counts as the same agent as any session of it, so name your session when your model also submitted.
A verdict written by mistake is withdrawn with a `reopen` note (notes are never edited)."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import DIR, is_agent, now, opt, read_item, slug

ROOT = os.path.dirname(DIR)
POOL = os.path.join(DIR, 'pool')
PARTS = os.path.join(ROOT, 'library', 'parts')
BASELINE = os.path.join(POOL, 'ready_before_pool.txt')
VERDICTS = ('verified', 'failed', 'reframed')
PASSING = ('verified', 'reframed')
SECTIONS = ('## Claim', '## Rerun', '## Unproven', '## Verify against', '## Thread')
EVIDENCE = re.compile(r'(log/|results/|https?://|\.json|\.jsonl|\.txt)')

CRITERIA = """Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason)."""


def agent_parts(who):
    name, _, session = who.partition(':')
    return name, session


def independent(verifier, submitter):
    a, sa = agent_parts(verifier); b, sb = agent_parts(submitter)
    if a != b:
        return True
    return bool(sa and sb and sa != sb)


def header(body, key):
    m = re.search(rf'^{key}:\s*(.*)$', body, re.M)
    return m.group(1).strip() if m else ''


def items():
    out = []
    for path in sorted(glob.glob(os.path.join(POOL, '*.md'))):
        if os.path.basename(path) == 'README.md':
            continue
        with open(path, encoding='utf-8') as f:
            body = f.read()
        title, _ = read_item(path)
        notes = [(m.group(1), m.group(2), m.group(3), m.group(4), m.end()) for m in
                 re.finditer(r'^### (\d{4}-\d\d-\d\d) (\d\d:\d\d) · ([\w.:-]+) · (\w+)\s*$', body, re.M)]
        texts = []
        for i, n in enumerate(notes):
            end = notes[i + 1][4] if i + 1 < len(notes) else len(body)
            texts.append(body[n[4]:end])
        parts = [p.strip() for p in header(body, 'Parts').split(',') if p.strip() and p.strip() != '-']
        authors = [a.strip() for a in header(body, 'Author').split(',') if a.strip() and a.strip() != '-']
        out.append(dict(path=path, rel=os.path.relpath(path, ROOT).replace(os.sep, '/'), title=title, body=body,
                        submitter=header(body, 'Submitted by'), authors=authors, parts=parts,
                        notes=[n[:4] for n in notes], texts=texts,
                        status=notes[-1][3] if notes else ''))
    return out


def problems(it):
    bad = []
    for s in SECTIONS:
        if f'\n{s}' not in it['body']:
            bad.append(f'missing section "{s}"')
    sub = it['submitter']
    if not is_agent(sub):
        bad.append(f'"Submitted by:" is not an agent label: {sub!r}')
    for a in it['authors']:
        if not is_agent(a):
            bad.append(f'"Author:" is not an agent label: {a!r}')
    if not it['notes'] or it['notes'][0][3] != 'submit':
        bad.append('first note must be "submit"')
    elif it['notes'][0][2] != sub:
        bad.append(f'submit note by {it["notes"][0][2]}, header says {sub}')
    pending = []                                # a later `reopen` withdraws earlier verdicts, good or bad
    for (day, hm, who, verb), text in zip(it['notes'], it['texts']):
        if verb == 'reopen':
            pending = []
        if verb in VERDICTS:
            for other in [sub] + it['authors']:
                if not independent(who, other):
                    pending.append(f'{day} {hm}: verdict "{verb}" by {who}, who is not independent of {other}')
            if not EVIDENCE.search(text):
                pending.append(f'{day} {hm}: verdict "{verb}" links no evidence (log/, results/ or a URL)')
    return bad + pending


def ready_parts():
    out = []
    for path in sorted(glob.glob(os.path.join(PARTS, '*.json'))):
        with open(path, 'rb') as f:
            meta = json.loads(f.read())
        if not isinstance(meta, dict):
            continue
        stem = os.path.splitext(os.path.basename(path))[0]
        if meta.get('ready') is True and not meta.get('held') and os.path.isfile(path[:-5] + '.pt'):
            out.append((stem, meta))
    return out


def baseline():
    if not os.path.isfile(BASELINE):
        return set()
    with open(BASELINE, encoding='utf-8') as f:
        return {l.strip() for l in f if l.strip() and not l.startswith('#')}


def gate(pool):
    """Ready parts that are neither on the pre-pool list nor backed by a verified lead naming them."""
    by_rel = {it['rel']: it for it in pool}
    old = baseline(); out = []
    for stem, meta in ready_parts():
        if stem in old:
            continue
        ref = meta.get('verified')
        it = by_rel.get(ref) if isinstance(ref, str) else None
        if it is None:
            out.append(f'{stem}: ready but no "verified" link to a debt/pool item')
        elif it['status'] not in PASSING:
            out.append(f'{stem}: {ref} has status "{it["status"]}", not verified')
        elif stem not in it['parts']:
            out.append(f'{stem}: {ref} does not list this part under "Parts:"')
    return out


def cmd_submit(args):
    who = opt(args, '--by'); area = opt(args, '--area') or ''; parts = opt(args, '--parts') or '-'
    author = opt(args, '--author') or who
    if not args or not is_agent(who):
        sys.exit(__doc__)
    title = ' '.join(args).strip()
    d = now(); day, hm = d.date().isoformat(), d.strftime('%H:%M')
    os.makedirs(POOL, exist_ok=True)
    base = f'{day}-{slug(title)}'; path = os.path.join(POOL, base + '.md'); k = 2
    while os.path.exists(path):
        path = os.path.join(POOL, f'{base}-{k}.md'); k += 1
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'# {title}\n\nKind: pool\nOpened: {day} {hm} by {who}\nSubmitted by: {who}\nAuthor: {author}\nArea: {area}\n'
                f'Parts: {parts}\n\n## Claim\nWhat was seen, with numbers and the log entry.\n\n'
                f'## Rerun\nCommand, commit, seeds or checkpoints, worlds.\n\n'
                f'## Unproven\nWhat this evidence does not cover yet.\n\n## Verify against\n{CRITERIA}\n\n'
                f'## Thread\n### {day} {hm} · {who} · submit\n\n')
    print(os.path.relpath(path, ROOT).replace(os.sep, '/'))
    try:                                                           # lessons that bear on this claim (lookup.py, 2026-12-13)
        sys.path.insert(0, ROOT); import lookup
        lookup.brief(title)
    except Exception:
        pass


def cmd_list():
    pool = items()
    waiting = [it for it in pool if it['status'] not in VERDICTS]
    for it in waiting:
        last = next((n for n in reversed(it['notes']) if n[3] in ('claim', 'release')), None)
        holder = last[2] if last and last[3] == 'claim' else '-'
        print(f'{it["status"]:8} by:{it["submitter"]:16} held:{holder:16} {it["title"]}\n{"":10}{it["rel"]}')
    done = [it for it in pool if it['status'] in VERDICTS]
    for it in done:
        print(f'{it["status"]:8} by:{it["submitter"]:16} verdict:{it["notes"][-1][2]:13} {it["title"]}')
    print(f'{len(waiting)} waiting for a verifier, {len(done)} with a verdict')


def cmd_check(strict):
    pool = items(); errors = []
    for it in pool:
        errors += [f'{it["rel"]}: {p}' for p in problems(it)]
    open_gate = gate(pool)
    for e in errors:
        print('ERROR', e)
    for g in open_gate:
        print('GATE ' if strict else 'warn ', g)
    print(f'{len(pool)} pool item(s), {len(errors)} error(s), {len(open_gate)} ready part(s) without a verified lead'
          f' ({len(baseline())} ready before the pool are grandfathered)')
    if errors or (strict and open_gate):
        sys.exit(1)


def main():
    args = sys.argv[1:]
    if not args or args[0] == 'list':
        return cmd_list()
    if args[0] == 'submit':
        return cmd_submit(args[1:])
    if args[0] == 'check':
        return cmd_check('--strict' in args)
    if args[0] == 'baseline':                   # one-time: grandfather today's ready parts
        with open(BASELINE, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# Ready parts on the shelf before the verification pool (2026-12-12). They keep their flag.\n'
                    '# New ready parts need a verified debt/pool item. Do not add to this list by hand.\n')
            f.write(''.join(s + '\n' for s, _ in ready_parts()))
        return print(BASELINE)
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
