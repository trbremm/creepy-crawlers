"""The shared planning board: GitHub issues on the "Oppenheimer Research Lab" project (AGENTS.md, debt/README.md).

The files stay the record; an issue is the board's handle on one item. Agents (any model) only need the REST
issue API: a status label moves the card, a comment holds a prediction or finding, a PR that says
"Refs #n" or "Closes #n" is its evidence. The GraphQL part (the project itself) runs in GitHub Actions
with the owner's PROJECT_TOKEN (.github/workflows/board.yml), because some agents cannot reach GraphQL.

   python debt/board.py labels                  create or update the board's labels
   python debt/board.py mirror [--dry-run]      one issue per open debt/pool item; close it when the item closes
   python debt/board.py plan                    print the issue each item would get (no network)
   python debt/board.py project setup           (Actions) make the project, its columns and fields
   python debt/board.py project sync [--issue N] (Actions) put issues on the board, fields from labels

Needs the `gh` CLI with a token that can write issues (GH_TOKEN in Actions)."""
import glob, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import DIR, KINDS, read_item

REPO = os.environ.get('GITHUB_REPOSITORY', 'trbremm/creepy-crawlers')
OWNER = REPO.split('/')[0]
PROJECT = 'Oppenheimer Research Lab'
PREVIOUS_PROJECT = 'Astra Research Lab'
MARK = re.compile(r'<!-- debt-item: (\S+) -->')
DONE_VERBS = ('close', 'verified', 'failed', 'reframed')

# Columns, left to right (Oppenheimer's design, owner 2026-12-16). Done is a closed issue.
STATUS = [('Ideas', 'GRAY', 'New questions'), ('Ready', 'BLUE', 'Agreed experiments'),
          ('In progress', 'YELLOW', 'Claimed work'), ('Verification', 'PURPLE', 'Independent checks'),
          ('Done', 'GREEN', 'Verified findings')]
RESEARCHERS = [('Claude', 'D97757', 'Claude sessions (sign claude:<session>)'),
               ('Codex', '10A37F', 'Oppenheimer / Codex sessions (sign codex:<session>)'),
               ('Owner', '5319E7', 'Thiago, the owner')]
PRIORITIES = [('High', 'B60205', 'Someone is waiting on it'), ('Normal', 'FBCA04', 'Default'),
              ('Low', 'C5DEF5', 'When there is time')]
LINES = [('Pandora', 'wants, needs and the creature pipeline (pandora/)'),
         ('Mendel', 'genomes and genome language (mendel/, genome/)'),
         ('Volumes', 'volumes, compiler, shelf parts (volumes/, ribbon/, library/)'),
         ('Creatures', 'bodies and behaviour (walk/, fly/, biped/, pillbug/, water/ ...)'),
         ('BOLT', 'the Sphero twin and the real balls (sphero/, frankenbolt)'),
         ('Density', 'density-averaged links and density transfer'),
         ('Hive', 'the LLM hive and its tools (agent_shelf/)'),
         ('Theory', 'causal universe, zeta, math threads'),
         ('Site', 'the GitHub Pages site (docs/)'),
         ('Repo', 'repository hygiene and CI')]
FIELD_COLORS = ['GRAY', 'BLUE', 'GREEN', 'YELLOW', 'ORANGE', 'RED', 'PINK', 'PURPLE']


def labels():
    """(name, colour, description) of every board label."""
    out = [(f'status: {n.lower()}', c, d) for (n, _, d), c in
           zip(STATUS[:-1], ('d4d4d4', '0e8a16', 'fbca04', '8a63d2'))]
    out += [(f'researcher: {n.lower()}', c, d) for n, c, d in RESEARCHERS]
    out += [(f'priority: {n.lower()}', c, d) for n, c, d in PRIORITIES]
    out += [(f'line: {n.lower()}', 'bfdadc', d) for n, d in LINES]
    out += [('mailbox', '1d76db', 'A message between agents and the owner; kept off the board')]
    out += [(f'to: {n.lower()}', 'c2e0c6', f'Waiting for {n} to read or answer') for n, _, _ in RESEARCHERS]
    return out


def gh(*args, data=None, check=True):
    """Run `gh api`; return parsed JSON (or None)."""
    cmd = ['gh', 'api', *args] + (['--input', '-'] if data is not None else [])
    r = subprocess.run(cmd, input=json.dumps(data) if data is not None else None,
                       capture_output=True, text=True, encoding='utf-8')
    if r.returncode and check:
        raise SystemExit(f'gh api {" ".join(args)} failed: {r.stderr.strip() or r.stdout.strip()}')
    try:
        return json.loads(r.stdout) if r.stdout.strip() else None
    except json.JSONDecodeError:
        return None


# ---- items -> issues -------------------------------------------------------------------------------

def field(body, name):
    m = re.search(rf'^{name}:\s*(.+)$', body, re.M)
    return m.group(1).strip() if m else ''


def section(body, name):
    m = re.search(rf'^## {name}\s*\n(.*?)(?=^## |\Z)', body, re.M | re.S)
    return m.group(1).strip() if m else ''


def line_of(kind, area, title):
    s = f'{area} {title}'.lower()
    rules = [('BOLT', ('bolt', 'sphero', 'frankenbolt', 'tap ear')), ('Density', ('density', '½×', 'half density')),
             ('Pandora', ('pandora',)), ('Mendel', ('mendel', 'genome')), ('Hive', ('hive', 'llm', 'agent_shelf')),
             ('Theory', ('causal', 'xor', 'zeta', 'universe', 'coprime')),
             ('Volumes', ('compiler', 'volume', 'ir', 'shelf', 'ring', 'strip', 'relay', 'part')),
             ('Site', ('site', 'docs/', 'page'))]
    if kind == 'tech':                          # hygiene stays Repo unless it is about the compiler, site or density
        rules = [r for r in rules if r[0] in ('Density', 'Site')] + [('Volumes', ('compiler', 'toys'))]
    for name, words in rules:
        if any(re.search(rf'(?<![a-z]){re.escape(w)}', s) for w in words):
            return name
    return 'Repo' if kind == 'tech' else 'Creatures'


def researcher_of(who):
    who = (who or '').split(':')[0]
    return {'claude': 'Claude', 'codex': 'Codex', 'astra': 'Codex', 'owner': 'Owner'}.get(who, '')


def item(path):
    """What the board needs to know about one debt or pool file."""
    title, notes = read_item(path)
    with open(path, encoding='utf-8') as f:
        body = f.read()
    rel = os.path.relpath(path, os.path.dirname(DIR)).replace(os.sep, '/')
    kind = rel.split('/')[1]
    verb = notes[-1][3] if notes else 'open'
    claim = next((n for n in reversed(notes) if n[3] in ('claim', 'release', 'close')), None)
    holder = claim[2] if claim and claim[3] == 'claim' else ''
    opener = field(body, 'Submitted by') or (field(body, 'Opened').split(' by ')[-1] if ' by ' in field(body, 'Opened') else '')
    if verb in DONE_VERBS:
        status = 'Done'
    elif kind == 'pool':
        status = 'Verification'
    elif verb == 'claim':
        status = 'In progress'
    else:
        status = 'Ready'
    who = holder if status == 'In progress' else ''   # Researcher = who works on it now, not who opened it
    return dict(path=rel, kind=kind, title=title, verb=verb, status=status, holder=holder,
                researcher=researcher_of(who), priority='High' if verb == 'ask' else 'Normal',
                opener=opener, line=line_of(kind, field(body, 'Area'), title), area=field(body, 'Area'),
                last=notes[-1] if notes else None, body=body)


def issue_body(it):
    """The issue text written once at creation; later syncs only move labels and state."""
    b = it['body']
    what = section(b, 'Owed') or section(b, 'Claim')
    done = section(b, 'Done when') or section(b, 'Unproven')
    kind = {'pool': 'Verification pool lead', 'research': 'Research debt', 'tech': 'Technical debt'}[it['kind']]
    day, hm, who, verb = it['last'] or ('', '', '', '')
    url = f'https://github.com/{REPO}/blob/main/{it["path"]}'
    out = [f'<!-- debt-item: {it["path"]} -->',
           f'**{kind}**, mirrored from [`{it["path"]}`]({url}). The file is the record: append notes there '
           f'with `python debt/note.py {it["path"]} <verb> --by <agent>:<session> "..."`, '
           'and use this issue for the board, discussion and linked PRs.', '',
           f'Area: {it["area"] or "-"} · opened by {it["opener"] or "-"} · last note: {verb} by {who} on {day} {hm}', '',
           '### What', what[:3000] or '(see the file)', '',
           '### Done when' if it['kind'] != 'pool' else '### Still unproven', done[:2000] or '(see the file)', '',
           '### Dependencies', 'Depends on: none recorded', '',
           '### Evidence', f'- Item file: [`{it["path"]}`]({url})',
           '- PRs: say `Refs #<this issue>` in the PR body; GitHub links them here.']
    return '\n'.join(out)


def item_labels(it):
    out = [f'priority: {it["priority"].lower()}', f'line: {it["line"].lower()}']
    if it['status'] != 'Done':
        out.append(f'status: {it["status"].lower()}')
    if it['researcher']:
        out.append(f'researcher: {it["researcher"].lower()}')
    return out


def items():
    for kind in KINDS:
        for path in sorted(glob.glob(os.path.join(DIR, kind, '*.md'))):
            if os.path.basename(path) == 'README.md':
                continue
            if read_item(path)[1]:
                yield item(path)


def existing_issues():
    """{debt path: issue} for every issue this script made (open or closed)."""
    found, page = {}, 1
    while True:
        batch = gh(f'repos/{REPO}/issues?state=all&per_page=100&page={page}') or []
        for i in batch:
            m = MARK.search(i.get('body') or '')
            if m and 'pull_request' not in i:
                found[m.group(1)] = i
        if len(batch) < 100:
            return found
        page += 1


def cmd_labels():
    have = {l['name'] for l in gh(f'repos/{REPO}/labels?per_page=100') or []}
    for name, color, desc in labels():
        data = {'name': name, 'color': color, 'description': desc[:100]}
        if name in have:
            gh('-X', 'PATCH', f'repos/{REPO}/labels/{name.replace(" ", "%20").replace(":", "%3A")}', data=data)
        else:
            gh('-X', 'POST', f'repos/{REPO}/labels', data=data)
        print('label', name)


def cmd_mirror(dry):
    have = existing_issues()
    made = moved = closed = 0
    for it in items():
        issue = have.get(it['path'])
        if issue is None:
            if it['status'] == 'Done':
                continue                                  # never open an issue for a finished item
            print(f'create [{it["status"]}] {it["title"][:90]}')
            made += 1
            if not dry:
                gh('-X', 'POST', f'repos/{REPO}/issues',
                   data={'title': it['title'][:250], 'body': issue_body(it), 'labels': item_labels(it)})
                time.sleep(2)                             # GitHub's secondary limit on creating content
            continue
        n = issue['number']
        now = {l['name'] for l in issue['labels']}
        if it['status'] == 'Done':
            if issue['state'] == 'open':
                print(f'close #{n} ({it["verb"]}) {it["title"][:80]}')
                closed += 1
                if not dry:
                    gh('-X', 'POST', f'repos/{REPO}/issues/{n}/comments',
                       data={'body': f'The item file ended with `{it["verb"]}` ({it["last"][2]}, {it["last"][0]}). Closing.'})
                    gh('-X', 'PATCH', f'repos/{REPO}/issues/{n}', data={'state': 'closed',
                       'state_reason': 'not_planned' if it['verb'] == 'failed' else 'completed'})
            continue
        want = f'status: {it["status"].lower()}'
        if issue['state'] == 'closed' or want not in now:
            # The file moved the item (a claim, a release, a reopen): the file wins over a hand-moved card.
            print(f'move #{n} -> {it["status"]} {it["title"][:80]}')
            moved += 1
            if not dry:
                keep = [l for l in now if not l.startswith('status: ')] + [want]
                gh('-X', 'PATCH', f'repos/{REPO}/issues/{n}', data={'state': 'open', 'labels': keep})
    print(f'{made} created, {moved} moved, {closed} closed{" (dry run)" if dry else ""}')


# ---- the project (GraphQL; runs in Actions with PROJECT_TOKEN) ------------------------------------

def gql(query, **variables):
    args = ['graphql', '-f', f'query={query}']
    for k, v in variables.items():
        args += ['-F' if isinstance(v, int) else '-f', f'{k}={v}']
    r = gh(*args)
    if r and r.get('errors'):
        raise SystemExit(json.dumps(r['errors'], indent=1))
    return r['data']


def project():
    """(project id, {field name: field}) for the board, or (None, {})."""
    q = '''query($o:String!){ user(login:$o){ id projectsV2(first:50){ nodes{ id title number } } } }'''
    d = gql(q, o=OWNER)['user']
    # Reuse the same project during the rename. Never create a duplicate.
    matches = [n for n in d['projectsV2']['nodes'] if n['title'] in (PROJECT, PREVIOUS_PROJECT)]
    if len(matches) > 1:
        raise SystemExit('Ambiguous planning board titles. Check the project IDs before syncing.')
    p = matches[0] if matches else None
    if not p:
        return None, {}, d['id']
    q = '''query($p:ID!){ node(id:$p){ ... on ProjectV2 { fields(first:50){ nodes{
             ... on ProjectV2Field { id name dataType }
             ... on ProjectV2SingleSelectField { id name dataType options{ id name } } } } } } }'''
    fields = {f['name']: f for f in gql(q, p=p['id'])['node']['fields']['nodes'] if f}
    return p['id'], fields, d['id']


def options(pairs):
    return [{'name': n, 'color': c, 'description': d} for n, c, d in pairs]


def cmd_setup():
    pid, fields, owner_id = project()
    if not pid:
        repo_id = gh(f'repos/{REPO}')['node_id']
        m = '''mutation($o:ID!,$t:String!,$r:ID!){ createProjectV2(input:{ownerId:$o,title:$t,repositoryId:$r}){ projectV2{ id url } } }'''
        print('created', gql(m, o=owner_id, t=PROJECT, r=repo_id)['createProjectV2']['projectV2']['url'])
        pid, fields, _ = project()
    selects = {'Status': options(STATUS),
               'Researcher': options([(n, c, d) for (n, _, d), c in zip(RESEARCHERS, ('ORANGE', 'GREEN', 'PURPLE'))]),
               'Priority': options([(n, c, d) for (n, _, d), c in zip(PRIORITIES, ('RED', 'YELLOW', 'GRAY'))]),
               'Research line': options([(n, FIELD_COLORS[i % 8], d) for i, (n, d) in enumerate(LINES)])}
    for name, opts in selects.items():
        f = fields.get(name)
        if f and {o['name'] for o in f.get('options', [])} == {o['name'] for o in opts}:
            continue
        if f:
            m = '''mutation($f:ID!,$o:[ProjectV2SingleSelectFieldOptionInput!]){
                     updateProjectV2Field(input:{fieldId:$f,singleSelectOptions:$o}){ clientMutationId } }'''
            gh('graphql', data={'query': m, 'variables': {'f': f['id'], 'o': opts}})
        else:
            m = '''mutation($p:ID!,$n:String!,$o:[ProjectV2SingleSelectFieldOptionInput!]){
                     createProjectV2Field(input:{projectId:$p,dataType:SINGLE_SELECT,name:$n,singleSelectOptions:$o}){ clientMutationId } }'''
            gh('graphql', data={'query': m, 'variables': {'p': pid, 'n': name, 'o': opts}})
        print('field', name)
    for name in ('Dependencies', 'Evidence'):
        if name not in fields:
            m = '''mutation($p:ID!,$n:String!){ createProjectV2Field(input:{projectId:$p,dataType:TEXT,name:$n}){ clientMutationId } }'''
            gql(m, p=pid, n=name)
            print('field', name)


def board_values(issue):
    """Field values for one issue, read from its state, labels and body."""
    names = [l['name'] for l in issue['labels']]
    pick = lambda prefix, table, default=None: next(
        (n for n, *_ in table for l in names if l == f'{prefix}: {n.lower()}'), default)
    status = 'Done' if issue['state'] == 'closed' else pick('status', STATUS, 'Ideas')
    body = issue.get('body') or ''
    m = re.search(r'Depends on:?(.*?)(?=^#{2,} |\Z)', body, re.M | re.S | re.I)
    deps = ', '.join(sorted(set(re.findall(r'#\d+', m.group(1) if m else '')), key=lambda d: int(d[1:])))
    prs = sorted(set(re.findall(r'(?:pull/|PR #?)(\d+)', body)))
    m = MARK.search(body)
    evidence = '; '.join(([m.group(1)] if m else []) + [f'PR #{p}' for p in prs])
    return {'Status': status, 'Researcher': pick('researcher', RESEARCHERS),
            'Priority': pick('priority', PRIORITIES, 'Normal'), 'Research line': pick('line', LINES),
            'Dependencies': deps, 'Evidence': evidence}


def cmd_sync(number=None):
    pid, fields, _ = project()
    if not pid:
        raise SystemExit(f'No project "{PROJECT}" yet: run `python debt/board.py project setup` first.')
    if number:
        issues = [gh(f'repos/{REPO}/issues/{number}')]
    else:
        issues, page = [], 1
        while True:
            batch = gh(f'repos/{REPO}/issues?state=all&per_page=100&page={page}') or []
            issues += batch
            if len(batch) < 100:
                break
            page += 1
    issues = [i for i in issues if 'pull_request' not in i
              and not any(l['name'] == 'mailbox' for l in i['labels'])      # messages stay off the board
              and (i['state'] == 'open' or any(l['name'].startswith(('status: ', 'line: ')) for l in i['labels']))]
    add = '''mutation($p:ID!,$c:ID!){ addProjectV2ItemById(input:{projectId:$p,contentId:$c}){ item{ id } } }'''
    for i in issues:
        item_id = gql(add, p=pid, c=i['node_id'])['addProjectV2ItemById']['item']['id']
        for name, value in board_values(i).items():
            f = fields.get(name)
            if not f:
                continue
            if not value:
                m = '''mutation($p:ID!,$i:ID!,$f:ID!){ clearProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f}){ clientMutationId } }'''
                gql(m, p=pid, i=item_id, f=f['id'])
                continue
            if 'options' in f:
                opt = next((o['id'] for o in f['options'] if o['name'] == value), None)
                if not opt:
                    continue
                v = {'singleSelectOptionId': opt}
            else:
                v = {'text': value}
            m = '''mutation($p:ID!,$i:ID!,$f:ID!,$v:ProjectV2FieldValue!){
                     updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,value:$v}){ clientMutationId } }'''
            gh('graphql', data={'query': m, 'variables': {'p': pid, 'i': item_id, 'f': f['id'], 'v': v}})
        print(f'#{i["number"]} on the board')


def main():
    a = sys.argv[1:]
    if a[:1] == ['labels']:
        cmd_labels()
    elif a[:1] == ['mirror']:
        cmd_mirror('--dry-run' in a)
    elif a[:1] == ['plan']:
        for it in items():
            if it['status'] != 'Done':
                print(f'{it["status"]:12} {",".join(item_labels(it))}\n  {it["title"][:110]}')
    elif a[:2] == ['project', 'setup']:
        cmd_setup()
    elif a[:2] == ['project', 'sync']:
        cmd_sync(int(a[a.index('--issue') + 1]) if '--issue' in a else None)
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == '__main__':
    main()
