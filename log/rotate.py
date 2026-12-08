"""Rotate LOG.md (owner, 2026-12-07: "I think we need to start rotating the log").
LOG.md keeps the current day; everything before goes to log/<day>.md, one file per day, in the original order.
'Day' is the day an entry was ADDED, read from the order of the file: each entry belongs to the latest date seen so far (its own date or
an earlier entry's). So a thread merged in from another branch (older dates, added later) stays whole, in the file of the day it arrived.
The header of LOG.md is rebuilt with an index: each archive file and the entry dates it contains.
Safe to run again: it only moves whole days that are over, and appends to an archive file that already exists.
   python log/rotate.py [YYYY-MM-DD]     (default: today's date from the clock)   --check  : report, change nothing

Changed 2026-12-08 (one file per entry, to stop merge conflicts): new entries are written as log/<day>/<HHMM>-<slug>.md (log/new.py),
not appended to LOG.md. This script now only clears legacy appends out of LOG.md: each entry of a finished day becomes its own file
in log/<day added>/, named from its heading the same way log/new.py names files. The output is deterministic and the LOG.md header is
fixed text (no index to rebuild), so two sessions that rotate on different branches make identical changes and merge cleanly.
Days up to 2026-12-07 stay in their daily files log/<day>.md; nothing already archived is touched. Index: python log/show.py"""
import os, re, sys, datetime, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new import slug
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LOG = os.path.join(ROOT, 'LOG.md'); DIR = os.path.join(ROOT, 'log')
HEADER = """# Lab log (Claude in VS Code)

**New entries do not go here any more (owner, 2026-12-08).** Each entry is its own file, `log/<day>/<HHMM>-<slug>.md`:
start one with `python log/new.py "Title"`. See the lab-notebook rules in `CLAUDE.md`.

- Read the log in order: `python log/show.py` (index of every day) and `python log/show.py <day>` (one day, in time order).
- Days up to 2026-12-07: `log/<day>.md`, one file per day. From 2026-12-08: the folder `log/<day>/`, one file per entry.
- Anything below was appended here by a session that started before the change; `python log/rotate.py` moves it into `log/<day>/` once its day is over.

"""
DATE = re.compile(r'(20\d\d-\d\d-\d\d)')


def sections(text):
    """header lines (before the first '## '), then a list of sections, each a list of lines starting with its '## ' heading"""
    lines = text.split('\n'); head, secs = [], []
    for l in lines:
        if l.startswith('## '): secs.append([l])
        elif secs: secs[-1].append(l)
        else: head.append(l)
    return head, secs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; check = '--check' in sys.argv
    today = args[0] if args else datetime.date.today().isoformat()
    text = open(LOG, encoding='utf-8').read(); head, secs = sections(text)
    run, days = '', []
    for s in secs:
        m = DATE.search(s[0]); d = m.group(1) if m else run
        run = max(run, d); days.append((run, d))                        # (day added, entry's own date)
    keep = next((i for i, (a, _) in enumerate(days) if a >= today), len(secs))
    move = collections.OrderedDict()
    for s, (a, _) in zip(secs[:keep], days[:keep]): move.setdefault(a, []).append(s)
    print(f'{len(secs)} entries; moving {keep} (days {", ".join(move) or "none"}); keeping {len(secs) - keep} from {today}')
    if check: return
    written = []
    for day, ss in move.items():
        folder = os.path.join(DIR, day); os.makedirs(folder, exist_ok=True)
        for sec in ss:
            h = sec[0]; m = re.search(r'\b(\d\d):(\d\d)\b', h)
            title = re.sub(r'^##\s*(20\d\d-\d\d-\d\d)?\s*(\d\d:\d\d)?\s*(UTC)?\s*[—–-]*\s*', '', h)
            base = f"{(m.group(1) + m.group(2)) if m else '0000'}-{slug(title)}"; path = os.path.join(folder, base + '.md'); k = 2
            while os.path.exists(path) or path in written: path = os.path.join(folder, f'{base}-{k}.md'); k += 1
            written.append(path)
            with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(sec).strip('\n') + '\n')
    kept = '\n'.join('\n'.join(s) for s in secs[keep:])
    with open(LOG, 'w', encoding='utf-8', newline='\n') as f: f.write(HEADER + ('\n' + kept.strip('\n') + '\n' if kept.strip() else ''))
    # check: every moved or kept line is somewhere
    allsecs = []
    for fn in sorted(os.listdir(DIR)):
        if re.fullmatch(r'20\d\d-\d\d-\d\d\.md', fn): allsecs += sections(open(os.path.join(DIR, fn), encoding='utf-8').read())[1]
        p = os.path.join(DIR, fn)
        if re.fullmatch(r'20\d\d-\d\d-\d\d', fn) and os.path.isdir(p):
            for e in sorted(os.listdir(p)): allsecs += sections(open(os.path.join(p, e), encoding='utf-8').read())[1]
    allsecs += sections(open(LOG, encoding='utf-8').read())[1]
    norm = lambda ss: [l.rstrip() for s in ss for l in s if l.strip()]
    missing = collections.Counter(norm(secs)) - collections.Counter(norm(allsecs))
    print('check: no line lost' if not missing else f'check FAILED: {sum(missing.values())} lines missing')


if __name__ == '__main__':
    main()
