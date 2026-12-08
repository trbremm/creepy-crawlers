"""Rotate REVIEW.md (owner, 2026-12-07 20:26: "you should start rotating the review too"). A copy of log/rotate.py with names changed.
REVIEW.md keeps the current day; everything before goes to review/<day>.md, one file per day, in the original order.
'Day' is the day an entry was ADDED, read from the order of the file: each entry belongs to the latest date seen so far (its own date or
an earlier entry's). So a thread merged in from another branch (older dates, added later) stays whole, in the file of the day it arrived.
The header of REVIEW.md is rebuilt with an index: each archive file and the entry dates it contains.
Safe to run again: it only moves whole days that are over, and appends to an archive file that already exists.
   python review/rotate.py [YYYY-MM-DD]     (default: today's date from the clock)   --check  : report, change nothing"""
import os, re, sys, datetime, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LOG = os.path.join(ROOT, 'REVIEW.md'); DIR = os.path.join(ROOT, 'review')
TITLE = '# Review notes (from Claude on claude.ai)'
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
    os.makedirs(DIR, exist_ok=True)
    for day, ss in move.items():
        path = os.path.join(DIR, f'{day}.md'); new = not os.path.exists(path)
        body = '\n'.join('\n'.join(s) for s in ss)
        with open(path, 'a', encoding='utf-8', newline='\n') as f:
            if new: f.write(f'# Review notes, entries added on {day}\n\nRotated out of REVIEW.md by review/rotate.py. Entries are in their original order; '
                            f'a thread merged in from another branch keeps its own (earlier) dates.\n\n')
            elif not body.startswith('\n'): f.write('\n')
            f.write(body.rstrip('\n') + '\n')
    # index over every archive file
    idx = []
    for fn in sorted(f for f in os.listdir(DIR) if re.fullmatch(r'20\d\d-\d\d-\d\d\.md', f)):
        _, ss = sections(open(os.path.join(DIR, fn), encoding='utf-8').read()); own = collections.Counter()
        for s in ss:
            m = DATE.search(s[0]); own[m.group(1) if m else '?'] += 1
        dates = ', '.join(f'{d} ×{n}' if len(own) > 1 else d for d, n in sorted(own.items()))
        idx.append(f"- [{fn[:-3]}](review/{fn}): {len(ss)} entr{'y' if len(ss) == 1 else 'ies'} ({dates})")
    kept = '\n'.join('\n'.join(s) for s in secs[keep:])
    header = [TITLE, '', 'Claude in VS Code: read this before each session and act on the open items. Record what you did in `LOG.md`.', '',
              'Current day only. Earlier days are in `review/` (one file per day the entries were added; the reviewer runs `review/rotate.py` on the first entry of a new day):', ''] + idx + ['']
    with open(LOG, 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(header) + '\n' + kept.rstrip('\n') + '\n')
    # check: every moved or kept line is somewhere
    allsecs = []
    for fn in sorted(os.listdir(DIR)):
        if re.fullmatch(r'20\d\d-\d\d-\d\d\.md', fn): allsecs += sections(open(os.path.join(DIR, fn), encoding='utf-8').read())[1]
    allsecs += sections(open(LOG, encoding='utf-8').read())[1]
    norm = lambda ss: [l.rstrip() for s in ss for l in s if l.strip()]
    missing = collections.Counter(norm(secs)) - collections.Counter(norm(allsecs))
    print('check: no line lost' if not missing else f'check FAILED: {sum(missing.values())} lines missing')


if __name__ == '__main__':
    main()
