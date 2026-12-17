"""Read-only proposal port for synthetic Shelf.match results. No drawing or lookup."""
import re

# These typed meanings are a proposal for a small adapter, not a shelf schema.
PATTERNS = {
    ('scene',): 'scene',
    ('scene','lamp','side'): 'scene_light',
    ('scene','lamp'): 'missing_light',
    ('lamp','side'): 'light',
    ('lamp',): 'missing_light',
    ('verb','side','object'): 'release',
    ('verb','object'): 'missing_release',
    ('negative','verb','side','object'): 'negative',
    ('finish',): 'style',
}
VALUES = {'scene': {'barbell'}, 'lamp': {'from'}, 'side': {'left','right'},
          'verb': {'release'}, 'object': {'weight'}, 'negative': {'not'},
          'finish': {'ink','charcoal'}, 'join': {'and'}}


def review(scope, text, records):
    """Review approved matching records. Return alternatives, never an action.

    Each record has id, phrase, meaning ('type=value'), source, scope, evidence.
    Only exact spans count. Conflicting or overlapping matches fail closed.
    """
    result = dict(candidates=[], question=None, defaults={}, evidence=[], constraints=[])
    def ask(reason, question):
        return dict(result, status='ask', reason=reason, question=question)

    if not text.strip() or len(text)>240 or not re.fullmatch(r"[a-zA-Z ]+[.?!]?",text.strip()):
        return ask('form','Could you rephrase this as one short request?')
    terms=list(re.finditer('[a-zA-Z]+',text))
    words=[t.group().lower() for t in terms]
    hits=[{} for _ in terms]
    for r in records:
        if r.get('scope')!=scope or not all(r.get(k) for k in ('id','source','evidence')):
            continue
        phrase=r['phrase'].lower().split()
        if not phrase:
            continue
        for i in range(len(words)-len(phrase)+1):
            if words[i:i+len(phrase)]==phrase:
                if r['id'] in hits[i] and hits[i][r['id']]!=r:
                    return ask('ambiguous','Can you check the conflicting record ID?')
                hits[i][r['id']]=r
    clauses=[[]]
    i=0
    while i<len(words):
        if not hits[i]:
            return ask('unknown',f'What does “{terms[i].group()}” mean here?')
        options=sorted(hits[i].values(),key=lambda r:r['id'])
        meanings={(r['meaning'],len(r['phrase'].split())) for r in options}
        if len(meanings)!=1:
            result['candidates']=[dict(meaning=r['meaning'],id=r['id']) for r in options]
            return ask('ambiguous',f'Which meaning of “{words[i]}” do you intend?')
        meaning,size=meanings.pop()
        kind,_,value=meaning.partition('=')
        # A nested suffix can repeat the very same role, e.g. with light / light.
        conflict=any(r['meaning']!=meaning or j+len(r['phrase'].split())!=i+size
                     for j in range(i+1,i+size) for r in hits[j].values())
        if value not in VALUES.get(kind,set()) or conflict:
            return ask('ambiguous','Can you clarify the overlapping or unsupported phrase?')
        result['evidence'].append(dict(span=[terms[i].start(),terms[i+size-1].end()],
                                       records=options))
        if kind=='join':
            clauses.append([])
        else:
            clauses[-1].append((kind,value))
        i+=size

    slots={}
    missing=[]
    for clause in clauses:
        role=PATTERNS.get(tuple(k for k,_ in clause))
        if not role:
            return ask('form','Can you separate the drawing, light, weight and style?')
        args=dict(clause)
        if role=='negative':
            result['constraints'].append(dict(forbid='release',side=args['side']))
            continue
        if 'scene' in args:
            if 'subject' in slots:
                return ask('conflict','Which drawing do you mean?')
            slots['subject']=args['scene']
        key={'scene_light':'light','light':'light','release':'release','style':'style',
             'missing_light':'light','missing_release':'release'}.get(role)
        if key:
            if key in slots or key in missing:
                return ask('conflict',f'Which {key} do you mean?')
            if role.startswith('missing'):
                missing.append(key)
            else:
                slots[key]=args.get('side',args.get('finish'))

    if 'style' not in slots:
        result['defaults']['style']='ink'
    if result['constraints']:
        # A prohibition cannot be turned into permission for the opposite side.
        result['candidates']=[{k:v for k,v in slots.items() if k!='release'}]
        return ask('negative','Keep both weights attached, or specify another change?')
    if missing:
        key=missing[0]
        result['candidates']=[dict(slots,**{key:s}) for s in ('left','right')]
        return ask('missing_'+key,'Which weight should be released?' if key=='release'
                   else 'Which side should the light come from?')
    result['candidates']=[slots]
    return dict(result,status='preview',reason=None)
