"""The research card: a research run grown from a short card that must say its question back (RESEARCH_CARD.md).

The procedure behind RESEARCH: for every agent since 2026-12-14 (owner's decision); it replaced RESEARCH_MANAGER.md.

   python research.py start "<the owner's words>" --history FILE [--by claude:abc123] --title "Short title"
        -> a new prediction entry (log/new.py) holding the card: the owner's words split into clauses,
           each to be given a kind (need / use / keep / stop) or listed as not taken up. Prints the path.
   python research.py close <card entry> [<result entry>]
        -> appends the "Came back" table to the result entry (default: the card entry): one row per
           clause, to be filled with the address where the result answers it, or "not taken up: why".
   python research.py packet <result entry> [more entries] > packet.md
        -> the blind reader's packet: the entries without the card, the owner's words or the table,
           followed by the brief. Give it to a reader who has seen nothing else.
   python research.py back <card entry> --text "<the reader's question>" --lost 2,5 [--reader who]
        -> records the say-back in the card entry: which clauses did not come back.
   python research.py check [--since 2026-12-14]
        -> report only: cards with no "Came back" table, tables with empty rows, cards never said back.

A card lives in its log entry between <!-- card --> marks, so no shared file is touched (L41).
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
KINDS = ('need', 'use', 'keep', 'stop')
CARD = re.compile(r'<!-- card -->\n(.*?)\n<!-- /card -->', re.S)
ROW = re.compile(r'^\| (\d+) \| (\w*) \| (.*?) \|\s*$', re.M)
BACK = re.compile(r'^\| (\d+) \| (.*?) \| (.*?) \|\s*$', re.M)
BRIEF = """---
You have read the result of one research run and nothing else. The run was started by one short
request from the project's owner (one to three sentences), which has been removed. Write the request
back in the owner's voice. Include every source to draw on, limit and side-wish you believe was
stated, but only those the text gives evidence for: an invented condition counts against you."""


def split(words):
    """Clauses of the owner's words: sentences, then 'and/but/or'-joined wishes and comma lists.
    A first cut for the writer to correct; never a judgement."""
    out = []
    for s in re.split(r'(?<=[.?!])\s+', words.strip()):
        for c in re.split(r',\s+(?:and |but |or )?|\s+(?:and|but) (?=(?:try|use|tie|keep|don|do not|stop|spawn|refine|find|evaluate|make)\b)', s):
            c = c.strip(' .')
            if c: out.append(c)
    return out


def guess(clause):
    c = clause.lower()
    if re.match(r"(stop|spend|until)\b", c): return 'stop'
    if re.search(r"\b(don't|do not|never|only|must|without|from scratch|not too|keep)\b", c): return 'keep'
    if re.search(r"\b(use|using|apply|from the project|recent|latest|findings|lessons|discover|learnings|inspired|following)\b", c): return 'use'
    return 'need'


def read(path):
    with open(path, encoding='utf-8') as f: return f.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(text)


def card_of(path):
    m = CARD.search(read(path))
    if not m: sys.exit(f'no card in {path}')
    return [(int(n), k, c) for n, k, c in ROW.findall(m.group(1))]


def opt(args, name, default=None):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default


def start(args):
    history = opt(args, '--history')
    by = opt(args, '--by', ''); title = opt(args, '--title')
    words = ' '.join(args).strip()
    if not words: sys.exit(__doc__)
    title = title or 'Research card: ' + ' '.join(words.split()[:8])
    command = [sys.executable, os.path.join(ROOT, 'log', 'new.py'), title]
    if history:
        command.extend(['--history', os.path.abspath(history)])
    result = subprocess.run(command, capture_output=True, text=True, cwd=ROOT)
    if result.returncode:
        sys.exit(result.stderr.strip())
    path = result.stdout.strip().splitlines()[-1]
    rows = '\n'.join(f'| {i} | {guess(c)} | {c} |' for i, c in enumerate(split(words), 1))
    body = f"""Owner: `RESEARCH: {words}`{(' Signed ' + by + '.') if by else ''}

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
{rows}
<!-- /card -->

Kinds: **need** (what the owner wants to know or have), **use** (a source to draw on), **keep** (a limit), **stop** (where to end). Correct the split and the kinds; do not reword. A clause this run will not serve gets `not taken up: why` here, now.

**My reading, said back in one sentence:** TODO
**The nearest other reading, and the first experiment it would change:** TODO (start on the likelier one; keep this as an address)

**Generate wide.** At least three rivals (readings, explanations or designs), each with where it came from: the newest matching log entry, read outward from now; the shelf; a reader who has not seen the project. Untested rivals stay here as seeds.
1. TODO

**Test narrow.** One thing flipped alone, the rest frozen:
- flip: TODO
- prediction that can fail: TODO
- control that should fail, run first: TODO
- what would change my mind: TODO

**Clock.** Started {path.split('/')[-1][:4]}. Stop: TODO (the owner's stop, or the first result that answers the need).
"""
    with open(os.path.join(ROOT, path), 'a', encoding='utf-8', newline='\n') as f: f.write(body)
    print(path)


def close(args):
    card = args[0]; result = args[1] if len(args) > 1 else card
    rows = card_of(os.path.join(ROOT, card))
    t = read(os.path.join(ROOT, result))
    if '<!-- came back -->' in t: sys.exit('this entry already has a Came back table')
    table = '\n'.join(f'| {n} | {c} | TODO |' for n, k, c in rows)
    t += f"""
<!-- came back -->
**Came back.** Each clause of the card ([card]({os.path.relpath(os.path.join(ROOT, card), os.path.dirname(os.path.join(ROOT, result))).replace(os.sep, '/')})) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
{table}
<!-- /came back -->
"""
    write(os.path.join(ROOT, result), t); print(result)


def packet(args):
    for p in args:
        t = read(os.path.join(ROOT, p))
        t = CARD.sub('', t); t = re.sub(r'<!-- came back -->.*?<!-- /came back -->', '', t, flags=re.S)
        t = re.sub(r'<!-- said back -->.*?<!-- /said back -->', '', t, flags=re.S)
        keep = [para for para in re.split(r'\n\s*\n', t)
                if not re.search(r'RESEARCH:|^\s*Owner\b|\*\*My reading', para) and not para.lstrip().startswith('<!--')]
        print('\n\n'.join(keep))
    print(BRIEF)


def back(args):
    text = opt(args, '--text'); lost = opt(args, '--lost', ''); reader = opt(args, '--reader', 'a blind reader')
    card = args[0]; rows = card_of(os.path.join(ROOT, card))
    gone = {int(x) for x in lost.split(',') if x.strip()}
    lines = '\n'.join(f'- {"lost" if n in gone else "back"}: {c}' for n, k, c in rows)
    with open(os.path.join(ROOT, card), 'a', encoding='utf-8', newline='\n') as f:
        f.write(f"""
<!-- said back -->
**Said back** by {reader}, from the result alone: "{text}"

{len(rows) - len(gone)} of {len(rows)} clauses came back.
{lines}
<!-- /said back -->
""")
    print(f'{len(rows) - len(gone)} of {len(rows)} clauses came back')


def check(args):
    since = opt(args, '--since', '2026-12-14'); cards = tables = empty = said = 0; notes = []
    logdir = os.path.join(ROOT, 'log')
    for day in sorted(os.listdir(logdir)):
        d = os.path.join(logdir, day)
        if not os.path.isdir(d) or day < since: continue
        texts = {f: read(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith('.md')}
        for f, t in texts.items():
            if not CARD.search(t): continue
            cards += 1; rel = f'log/{day}/{f}'
            if 'TODO' in CARD.search(t).string.split('<!-- /card -->')[1].split('<!-- came back -->')[0]: notes.append(f'{rel}: card has TODO lines')
            holder = [u for u in texts.values() if '<!-- came back -->' in u and (u is t or f in u)]
            if not holder: notes.append(f'{rel}: no Came back table yet'); continue
            tables += 1
            n = sum(c.strip() == 'TODO' for _, _, c in BACK.findall(holder[0].split('<!-- came back -->')[1]))
            if n: empty += 1; notes.append(f'{rel}: {n} clauses without an address')
            if '<!-- said back -->' in t: said += 1
            else: notes.append(f'{rel}: never said back by a reader')
    print(f'research cards since {since}: {cards}; with a Came back table: {tables}; tables with empty rows: {empty}; said back: {said}')
    for n in notes: print('  ' + n)


if __name__ == '__main__':
    a = sys.argv[1:]
    cmds = dict(start=start, close=close, packet=packet, back=back, check=check)
    if not a or a[0] not in cmds: sys.exit(__doc__)
    cmds[a[0]](a[1:])
