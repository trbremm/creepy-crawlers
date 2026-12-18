"""Start a new log entry as its own file (owner, 2026-12-08: "improve our log workflow to minimize conflicts").
Every entry is one file, log/<day>/<HHMM>-<slug>.md, so sessions on different branches and computers never append to the same file
and merges of the log cannot conflict. The day folder lists entries in time order by file name.
   python log/new.py "Title of the entry" --history FILE        -> creates the file with its '## <day> <HH:MM> — <title>' heading and prints its path
   python log/new.py "Title" --history FILE --time 14:05         -> a stamp other than now (e.g. for an entry written after the fact; say so in it)
A matching experiments/ draft is created for the Pandora delivery.
It also writes the closest lessons and shelf parts for the title (python lookup.py) into an HTML comment at the top, and prints them.
Stamps are Europe/Amsterdam time (the owner's clock), on any machine. Write the body into the printed file; later additions to the same
entry go into the same file. Never edit another session's entry file; add a new entry that refers to it instead."""
import os, re, sys, datetime
DIR = os.path.dirname(os.path.abspath(__file__))


def now():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('Europe/Amsterdam'))
    except Exception:                                              # no tz database (Windows without the tzdata package): the local clock
        return datetime.datetime.now()


def slug(title, n=48):
    s = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
    return (s[:n].rsplit('-', 1)[0] if len(s) > n else s) or 'entry'


def main():
    args = sys.argv[1:]; t = None
    if '--time' in args:
        i = args.index('--time'); t = args[i + 1]; del args[i:i + 2]
    if not args: sys.exit(__doc__)
    history = None
    if '--history' in args:
        i = args.index('--history')
        if i+1 >= len(args):
            sys.exit('Expected --history FILE')
        history = args[i+1]
        del args[i:i+2]
    title = ' '.join(args).strip()
    sys.path.insert(0, os.path.dirname(DIR))
    from pandora import intake
    try:
        review = intake.read_review(os.path.dirname(DIR), title, history)
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
    d = now()
    day, hm = d.date().isoformat(), t or d.strftime('%H:%M')
    folder = os.path.join(DIR, day); os.makedirs(folder, exist_ok=True)
    base = f"{hm.replace(':', '')}-{slug(title) or 'entry'}"; path = os.path.join(folder, base + '.md'); k = 2
    while os.path.exists(path): path = os.path.join(folder, f'{base}-{k}.md'); k += 1
    hint = lookup_hint(title)
    intake.save(os.path.dirname(DIR), f"log/{day}/{os.path.basename(path)}", review)
    with open(path, 'x', encoding='utf-8', newline='\n') as f:
        f.write(f'## {day} {hm} — {title}\n\n')
        if hint:                                                   # invisible on the page; the writer sees it while filling the entry
            f.write('<!-- ' + hint.replace('--', '-') + '\nName the lesson or shelf part you reuse, or the mismatch that rules it out. -->\n\n')
    sys.path.insert(0, os.path.dirname(DIR))
    from pandora.ship import seed
    genome = seed(path, title)
    print("Stage", intake.receipt(f"log/{day}/{os.path.basename(path)}"), file=sys.stderr)
    print(f"Experiment draft: {genome.name}", file=sys.stderr)
    print("Fill graphics for DaVinci and Escher before shipping. See argiope/README.md.", file=sys.stderr)
    print("Librarian: find a baseline with python -m pandora librarian find WORDS. "
          "Name a comparison and a control before shipping.", file=sys.stderr)
    print(os.path.relpath(path, os.path.dirname(DIR)).replace(os.sep, '/'))
    if hint: print(hint, file=sys.stderr)


def lookup_hint(title):
    """Closest lessons and shelf jobs for this title (lookup.py, owner 2026-12-13: reuse what the project already learned)."""
    try:
        sys.path.insert(0, os.path.dirname(DIR)); import lookup
        return lookup.brief(title, out=None)
    except Exception:
        return ''


if __name__ == '__main__':
    main()
