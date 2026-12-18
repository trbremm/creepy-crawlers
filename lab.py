"""Local research queue shared by linked Git worktrees. See LAB.md."""
import argparse
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile


SCHEMA = """
CREATE TABLE IF NOT EXISTS item(
    id INTEGER PRIMARY KEY, key TEXT UNIQUE COLLATE NOCASE, title TEXT,
    observation TEXT, test TEXT, retirement TEXT, port TEXT, creatures TEXT,
    state TEXT DEFAULT 'open', worker TEXT, worktree TEXT, evidence TEXT,
    updated TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS dependency(
    child INTEGER REFERENCES item, parent INTEGER REFERENCES item,
    PRIMARY KEY(child, parent)
);
CREATE TABLE IF NOT EXISTS history(
    id INTEGER PRIMARY KEY, item INTEGER REFERENCES item, action TEXT,
    detail TEXT, stamp TEXT DEFAULT CURRENT_TIMESTAMP
);
"""
FIELDS = ('title', 'observation', 'test', 'retirement', 'port', 'creatures')


def nonempty(s):
    if not s.strip():
        raise argparse.ArgumentTypeError('expected a nonempty value')
    return s.strip()


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='cmd', required=True)
    for name in ('list', 'ready', 'blocked', 'claimed', 'deferred', 'resolved'):
        sub = commands.add_parser(name, help='filter by status and optionally creature')
        sub.add_argument('--creature', type=nonempty)
    for name in ('add', 'edit', 'show', 'depends-on', 'claim', 'release',
                 'resolve', 'defer', 'resume'):
        sub = commands.add_parser(name)
        sub.add_argument('key', help='stable slug or existing numeric ID')
        if name in ('add', 'edit'):
            for field in FIELDS:
                sub.add_argument('--' + field, type=nonempty,
                                 required=name == 'add' and field in FIELDS[:4])
            sub.add_argument('--needs', nargs='+', help='replace prerequisites by key or ID')
            if name == 'edit':
                sub.add_argument('--clear-needs', action='store_true')
            else:
                sub.add_argument('--deferred', action='store_true')
        if name in ('claim', 'release', 'resolve'):
            sub.add_argument('--worker', required=name == 'claim', type=nonempty)
        if name == 'claim':
            sub.add_argument('--worktree', default='.')
            sub.add_argument('--history', help='Completed Pandora history review for the queue title')
        if name == 'resolve':
            sub.add_argument('--evidence', required=True, type=nonempty)
        if name in ('release', 'defer'):
            sub.add_argument('--reason', required=True, type=nonempty)
    for name in ('init', 'export', 'backup', 'paths'):
        commands.add_parser(name)
    return p.parse_args()


def git_path(flag, directory='.'):
    return Path(subprocess.check_output(
        ['git', '-C', directory, 'rev-parse', '--path-format=absolute', flag],
        text=True).strip()).resolve()


def find(db, key):
    column = 'id' if key.isdecimal() else 'key'
    row = db.execute(f'SELECT * FROM item WHERE {column}=?', (key,)).fetchone()
    if row is None:
        raise ValueError(f'Unknown item {key}')
    return row


def dependencies(db, child):
    return db.execute('''SELECT item.* FROM dependency JOIN item ON item.id=parent
                         WHERE child=? ORDER BY parent''', (child,)).fetchall()


def status(db, row):
    if row['state'] != 'open':
        return row['state']
    return 'blocked' if any(d['state'] != 'resolved' for d in dependencies(db, row['id'])) else 'ready'


def describe(db, row, full=False):
    lines = [f"#{row['id']} [{status(db, row)}] {row['key']} — {row['title']}"]
    for field in ('creatures', 'port', 'worker', 'worktree', 'evidence'):
        if row[field]:
            lines.append(f"- {field.capitalize()}  {row[field]}")
    for d in dependencies(db, row['id']):
        lines.append(f"- Needs {d['key']} ({status(db, d)})")
    if full:
        for field in ('observation', 'test', 'retirement', 'updated'):
            lines.append(f"- {field.capitalize()}  {row[field]}")
        for event in db.execute('SELECT * FROM history WHERE item=? ORDER BY id', (row['id'],)):
            lines.append(f"- {event['stamp']} UTC  {event['action']} {event['detail']}")
    return '\n'.join(lines)


def change(db, a, common):
    detail = ''
    if a.cmd == 'add':
        if not re.fullmatch('[a-z][a-z0-9-]*', a.key):
            raise ValueError('Use a lowercase slug starting with a letter')
        db.execute("INSERT INTO item(key,state) VALUES (?,?)",
                   (a.key, 'deferred' if a.deferred else 'open'))
    row = find(db, a.key)
    item = row['id']
    state = status(db, row)
    allowed = {
        'add': ('ready', 'deferred'), 'edit': ('ready', 'blocked', 'deferred', 'claimed'),
        'claim': ('ready',), 'release': ('claimed',), 'resolve': ('claimed',),
        'defer': ('ready', 'blocked'), 'resume': ('deferred',)
    }
    if state not in allowed[a.cmd]:
        raise ValueError(f"Cannot {a.cmd} {row['key']} while {state}.\n{describe(db, row)}")
    if a.cmd in ('add', 'edit'):
        changes = []
        for field in FIELDS:
            value = getattr(a, field)
            if value is not None:
                db.execute(f'UPDATE item SET {field}=? WHERE id=?', (value, item))
                changes.append(f'{field}={value}')
        if a.needs or getattr(a, 'clear_needs', False):
            if state == 'claimed' or (a.needs and getattr(a, 'clear_needs', False)):
                raise ValueError('Release before changing dependencies. Choose --needs or --clear-needs.')
            db.execute('DELETE FROM dependency WHERE child=?', (item,))
            for key in a.needs or []:
                db.execute('INSERT INTO dependency VALUES (?,?)', (item, find(db, key)['id']))
            if db.execute('''WITH RECURSIVE ancestors(id) AS (
                    SELECT parent FROM dependency WHERE child=?
                    UNION SELECT parent FROM dependency JOIN ancestors ON child=ancestors.id)
                    SELECT 1 FROM ancestors WHERE id=?''', (item, item)).fetchone():
                raise ValueError('Dependency cycle')
            changes.append('needs=' + ','.join(a.needs or []))
        if not changes:
            raise ValueError('Specify fields to edit')
        detail = ' '.join(changes)
    elif a.cmd == 'claim':
        tree = git_path('--show-toplevel', a.worktree)
        if git_path('--git-common-dir', tree) != common:
            raise ValueError('Worktree belongs to a different repository')
        from pandora.intake import read_review, digest
        review = read_review(tree, row['title'], a.history)
        db.execute("UPDATE item SET state='claimed', worker=?, worktree=? WHERE id=?",
                   (a.worker, str(tree), item))
        detail = f'{a.worker} in {tree} history {digest(review)}'
    elif a.cmd in ('resolve', 'release'):
        if a.worker:
            if a.worker != row['worker']:
                raise ValueError('Worker does not match current claim')
        elif git_path('--show-toplevel') != Path(row['worktree']):
            raise ValueError('Run in the assigned worktree or specify its --worker')
        if a.cmd == 'resolve':
            file = (Path(row['worktree']) / a.evidence).resolve()
            if not file.is_file() or not file.is_relative_to(row['worktree']):
                raise ValueError('Evidence must be an existing file in the assigned worktree')
            detail = file.relative_to(row['worktree']).as_posix()
            db.execute("UPDATE item SET state='resolved', evidence=? WHERE id=?", (detail, item))
        else:
            detail = a.reason
            db.execute("UPDATE item SET state='open', worker=NULL, worktree=NULL WHERE id=?", (item,))
    else:
        detail = getattr(a, 'reason', '')
        db.execute('UPDATE item SET state=? WHERE id=?',
                   ('deferred' if a.cmd == 'defer' else 'open', item))
    db.execute('UPDATE item SET updated=CURRENT_TIMESTAMP WHERE id=?', (item,))
    db.execute('INSERT INTO history(item,action,detail) VALUES (?,?,?)', (item, a.cmd, detail))
    return describe(db, find(db, a.key))


def publish(path, content):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(content.encode('utf-8'))
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def snapshot(db, folder):
    # Serialize exports with writers so a slower process cannot publish stale state.
    db.execute('BEGIN IMMEDIATE')
    rows = db.execute("SELECT * FROM item ORDER BY state='resolved', id").fetchall()
    sections = ['# Local research queue', 'Generated by lab.py. Edit through the CLI.']
    sections.extend('## ' + describe(db, row, True) for row in rows)
    publish(folder / 'BACKLOG.md', '\n\n'.join(sections) + '\n')
    publish(folder / 'queue.sql', '\n'.join(db.iterdump()) + '\n')
    db.commit()


def main():
    a = arguments()
    common = git_path('--git-common-dir')
    folder = common / 'lab'
    folder.mkdir(exist_ok=True)
    path = folder / 'queue.sqlite3'
    if a.cmd == 'paths':
        print(path, folder / 'BACKLOG.md', folder / 'queue.sql', sep='\n')
        return
    db = sqlite3.connect(path, timeout=15, isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript(SCHEMA)
        if a.cmd in ('add', 'edit', 'claim', 'release', 'defer', 'resume', 'resolve'):
            db.execute('BEGIN IMMEDIATE')
            previous = '\n'.join(db.iterdump()) + '\n'
            result = change(db, a, common)
            publish(folder / 'previous.sql', previous)
            db.commit()
            print(result)
            try:
                snapshot(db, folder)
            except (OSError, sqlite3.Error) as error:
                print(f'Change committed. Retry lab.py export ({error})', file=sys.stderr)
        elif a.cmd in ('init', 'export'):
            snapshot(db, folder)
            print(folder / 'BACKLOG.md')
        elif a.cmd == 'backup':
            with tempfile.NamedTemporaryFile(dir=folder, prefix='backup-', suffix='.sqlite3',
                                             delete=False) as f:
                dest = f.name
            copy = sqlite3.connect(dest)
            try:
                db.backup(copy)
                if copy.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                    raise ValueError('Backup failed integrity check')
            finally:
                copy.close()
            print(dest)
        else:
            db.execute('BEGIN')
            if a.cmd == 'show':
                print(describe(db, find(db, a.key), True))
                return
            if a.cmd == 'depends-on':
                rows = db.execute('SELECT item.* FROM item JOIN dependency ON child=item.id WHERE parent=?',
                                  (find(db, a.key)['id'],))
            else:
                rows = db.execute('SELECT * FROM item ORDER BY id')
            results = []
            for row in rows:
                if a.cmd not in ('list', 'depends-on') and status(db, row) != a.cmd:
                    continue
                if getattr(a, 'creature', None) and a.creature.casefold() not in [
                        c.strip().casefold() for c in (row['creatures'] or '').split(',')]:
                    continue
                results.append(describe(db, row))
            print('\n'.join(results) or 'No matching items.')
    finally:
        db.close()


if __name__ == '__main__':
    try:
        main()
    except (OSError, sqlite3.Error, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f'lab: {error}')
