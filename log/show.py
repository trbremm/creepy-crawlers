"""Read the log in date order (owner, 2026-12-08). Nothing here is committed or rewritten; it only prints.
   python log/show.py                 -> index: every day, where its entries live, how many
   python log/show.py 2026-12-08      -> every entry of that day, in order (per-entry files, plus any legacy daily file / LOG.md entries)
   python log/show.py 2026-12-08 > day.md   to read it as one file (keep such copies out of git)
Layout: log/<day>.md (days up to 2026-12-07, one file per day), log/<day>/<HHMM>-<slug>.md (one file per entry, from 2026-12-08),
and LOG.md (legacy appends by sessions that started before the change; log/rotate.py splits them into entry files)."""
import os, re, sys
DIR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(DIR); LOG = os.path.join(ROOT, 'LOG.md')
DAY = re.compile(r'20\d\d-\d\d-\d\d$')


def legacy_sections(path):
    secs = []
    for l in open(path, encoding='utf-8').read().split('\n'):
        if l.startswith('## '): secs.append([l])
        elif secs: secs[-1].append(l)
    return ['\n'.join(s).rstrip('\n') for s in secs]


def log_days():
    """LOG.md entries with the day each was added (latest date seen so far, as log/rotate.py reads it)"""
    run, out = '', []
    if os.path.exists(LOG):
        for s in legacy_sections(LOG):
            m = re.search(r'20\d\d-\d\d-\d\d', s.split('\n')[0]); run = max(run, m.group(0) if m else run); out.append((run, s))
    return out


def entries(day):
    out = []
    daily = os.path.join(DIR, day + '.md')
    if os.path.exists(daily): out += legacy_sections(daily)
    folder = os.path.join(DIR, day)
    if os.path.isdir(folder):
        out += [open(os.path.join(folder, f), encoding='utf-8').read().rstrip('\n') for f in sorted(os.listdir(folder)) if f.endswith('.md')]
    out += [s for d, s in log_days() if d == day]
    return out


def days():
    ds = {f[:-3] for f in os.listdir(DIR) if f.endswith('.md') and DAY.match(f[:-3])}
    ds |= {f for f in os.listdir(DIR) if DAY.match(f) and os.path.isdir(os.path.join(DIR, f))}
    ds |= {d for d, _ in log_days() if d}
    return sorted(ds)


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try: sys.stdout.reconfigure(encoding='utf-8')
        except Exception: pass
    if len(sys.argv) > 1:
        print('\n\n'.join(entries(sys.argv[1]))); return
    for d in days():
        where = [w for w, ok in ((f'log/{d}.md', os.path.exists(os.path.join(DIR, d + '.md'))),
                                 (f'log/{d}/', os.path.isdir(os.path.join(DIR, d)))) if ok]
        nl = sum(1 for a, _ in log_days() if a == d)
        if nl: where.append('LOG.md')
        n = len(entries(d))
        print(f'- {d}: {n} entr{"y" if n == 1 else "ies"} ({", ".join(where)})')


if __name__ == '__main__':
    main()
