"""Sample existing parts into finite, portable contracts."""
import json
from itertools import product
from pathlib import Path
from volumes import engine
from importlib.util import find_spec
from language_shelf.clause import Scene, NAMES, parse
from language_shelf.chain import develop

HERE = Path(__file__).parent


def save(name, obj):
    (HERE / (name+'.json')).write_text(json.dumps(obj, indent=2)+'\n', encoding='utf8')


def part(types, key, args, out, note, fn):
    return dict(id=key,args=args,out=out,note=note,
                table=[fn(*row) for row in product(*(types[t] for t in args))])


def arithmetic():
    types = dict(sign=['-1','0','1'], flag=['off','on'])
    def apply(op, *xs):
        return engine.OPS[op][2](*xs)
    parts = []
    for key, op, note in [('neg','half','Reverse the sign'), ('times','mul','Multiply signs'),
                          ('choose','select','If flag on take first sign, else second'),
                          ('lit','nonzero','On for either nonzero sign')]:
        args, out, _ = engine.OPS[op]
        kind = lambda t: 'sign' if t == engine.SCALAR else 'flag'
        def run(*xs):
            v = apply(op, *(x=='on' if t=='flag' else int(x) for x,t in zip(xs,args)))
            return ('on' if v else 'off') if out=='flag' else str(v)
        parts.append(part(types,key,list(map(kind,args)),kind(out),note,run))
    # Close the previous flag port over one private tick of state.
    parts.append(dict(id='hold',args=['flag','flag'],out='flag',states=2,
                      note='Set then reset flags. Reset wins. Initially off.',
                      table=[[types['flag'][int(b)],int(b)] for a,s,r in product(range(2),repeat=3)
                             for b in [apply('latch',bool(a),bool(s),bool(r))]]))
    return dict(types=types,inputs=dict(x='sign',y='sign'),goal='sign',parts=parts)


def language():
    texts = dict(hunt='The beetle follows the light unless it is hungry.',
                 stop='The beetle no longer follows the light.',
                 seek='The moth is followed by the light.',
                 turn='The moth follows the beetle.')
    hunger = ['000','100','010','001']
    types = dict(words=list(texts), hunger=hunger, link=['quiet','B-L','L-M','M-B'], path=['no','yes'])
    def read(w,h):
        r=Scene().tick(texts[w],h)
        return '-'.join(NAMES[r[k]][0].upper() for k in ('actor','target')) if r['active'] else 'quiet'
    def join(a,b):
        return 'yes' if a!='quiet' and b!='quiet' and a[-1]==b[0] else 'no'
    parts = [part(types,'hear',['words','hunger'],'link',
                  'Active follower-target pair or quiet. Hunger bits in beetle, light, moth order. '+str(texts),read),
             part(types,'path',['link','link'],'path','Yes if first active target is second active follower',join)]
    # Independent reference, unprojected two-clause compiler.
    program=engine.Compiler(develop()).build(prune_dead=True)
    cases=[]
    for a,b,h in product(texts,texts,hunger):
        row=dict(h0=int(h[0]),h1=int(h[1]),h2=int(h[2]),p0=2,p1=7,p2=-4)
        for i,w in enumerate((a,b)):
            row.update({f'c{i}_{k}':v for k,v in dict(parse(texts[w]),askTarget=False).items()})
        runner=engine.Runner.from_program(program)
        result=runner.step((j,engine.value_as(row[k],t)) for k,(j,t) in program['inputs'].items())
        cases.append([dict(first=a,second=b,needs=h),'yes' if int(dict(zip(program['outputs'],result))['path']) else 'no'])
    save('oracle',cases)
    return dict(types=types,inputs=dict(first='words',second='words',needs='hunger'),goal='path',parts=parts)


if __name__=='__main__':
    save('sign',arithmetic())
    save('follow',language())
    if find_spec('volumes.relations') is None:
        print('Using saved rails.json from nuclear-relations-148')
    else:
        from volumes.relations import RAILS
        save('rails',dict(types=dict(bit=['0','1']),inputs=dict(pin='bit'),goal='bit',
                      parts=[dict(id=k,args=['bit'],out='bit',table=list(map(str,v)),
                                  note=f'0 goes to {v[0]}, 1 goes to {v[1]}')
                             for k,v in RAILS.items()]))
