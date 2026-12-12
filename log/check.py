"""Check the lab notebook's conventions (CLAUDE.md "Working agreement: lab notebook"); exits nonzero on a problem.
   python log/check.py
- every file in a day folder log/<day>/ is an entry named <HHMM>-<slug>.md (made by `python log/new.py "Title"`);
  raw results belong under results/ next to their script, not in log/;
- every tracked text file in the repository decodes as UTF-8 (a stray Windows-1252 byte once broke log/show.py)."""
import os, re, subprocess, sys
DIR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(DIR)
DAY = re.compile(r'20\d\d-\d\d-\d\d$'); ENTRY = re.compile(r'([01]\d|2[0-3])[0-5]\d-[a-z0-9][a-z0-9-]*\.md$')
TEXT = ('.md', '.py', '.js', '.mjs', '.cjs', '.html', '.css', '.json', '.yml', '.yaml', '.txt', '.gd', '.lean', '.svg')


def names():
    bad = []
    for day in sorted(os.listdir(DIR)):
        folder = os.path.join(DIR, day)
        if DAY.match(day) and os.path.isdir(folder):
            bad += [f'log/{day}/{f}' for f in sorted(os.listdir(folder)) if not ENTRY.match(f)]
    return bad


def encodings():
    files = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, capture_output=True, check=True).stdout.decode().split('\0')
    bad = []
    for f in files:
        if f.lower().endswith(TEXT) and os.path.isfile(os.path.join(ROOT, f)):
            try: open(os.path.join(ROOT, f), 'rb').read().decode('utf-8')
            except UnicodeDecodeError as e: bad.append(f'{f} (byte {e.start})')
    return bad


def main():
    problems = [('not named <HHMM>-<slug>.md (use log/new.py; results go under results/)', names()),
                ('not UTF-8', encodings())]
    for what, files in problems:
        for f in files: print(f'{f}: {what}')
    n = sum(len(f) for _, f in problems)
    print(f'{n} problem(s)' if n else 'log names and encodings OK')
    sys.exit(1 if n else 0)


if __name__ == '__main__':
    main()
