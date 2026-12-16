"""Offline admission, exact restart and matched-input analysis for the shoebox."""
from pathlib import Path
import math,statistics,random,sys
from mendel import critical_stream as dna,rings
from .roam import load,rows,ROOT,reconnect,save,digest,read_state
from .resistance import stamp
from .seam_births import worker,transplant
from sphero.roam import history,encode

GOAL="Investigate and test in the robot. It's inside of a shoebox, so no safety check needed"
SOURCE=ROOT/'frankenbolt-roam'


def fingerprint(board):
    return digest([stamp(board),(ROOT/'volumes/critical_stream.mjs').read_text(encoding='utf-8-sig')])


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    gene=dna.write()
    board=dna.grow(gene)
    parent=history(SOURCE,rings.grow(rings.write()))
    save(p/'parent.json',parent)
    save(p/'request.json',dict(request=request,operation='pandora/critical_stream.py',gene=gene,
                              fingerprint=fingerprint(board),parent=parent['checksum']))
    return verify(p)


def prepare(p):
    cfg=load(p/'request.json')
    board=dna.grow(cfg['gene'])
    parent=read_state(p/'parent.json',rings.grow(rings.write()))
    assert cfg['request']==GOAL and cfg['fingerprint']==fingerprint(board) and cfg['parent']==parent['checksum']
    return board,parent


def verify(folder):
    p=Path(folder)
    b,parent=prepare(p)
    samples=[r['sample'] for r in rows(SOURCE/'session-0011/window-01.jsonl') if r['event']=='frame'][:230]
    start=reconnect(parent['state'])
    with worker('critical_stream') as run:
        result=run(b,start,samples)
        control=run(b,start,samples,follow=True)
        a=run(b,start,samples[:100])
    with worker('critical_stream') as run:
        back=run(b,a['state'],samples[100:])
    assert a['rows']+back['rows']==result['rows'] and back['state']==result['state']
    with worker('resistance') as run:
        ref=run(dna.resistance.grow(dna.resistance.write()),start,samples)
    assert ref['state']==control['state']
    for x,y in zip(control['rows'],ref['rows']):
        assert all(x[k]==v for k,v in y.items())
    assert all(0<=encode(x,0)[0]<=20 for x in result['rows'])
    return dict(restart=True,control_exact=True,samples=len(samples),active_changes=result['rows'][-1]['flips'],
                previous_changes=control['rows'][-1]['flips'])


def perturb(samples,gain):
    out=[]
    for s in samples:
        ports=dict(s['ports'])
        for key in ('speed','velocity','acceleration'):
            if key in ports:ports[key]=[x*gain for x in ports[key]]
        out.append(dict(s,velocity=[x*gain for x in s['velocity']],ports=ports))
    return out


def analyze(p,trace):
    board,parent=prepare(p)
    header,*frames=rows(trace)
    physical=trace.parent.parent.resolve()==p.resolve()
    data=[r['sample'] for r in frames if r['event']=='frame']
    if not physical:data=data[:230]
    start=reconnect(parent['state'])
    report=dict(frames=len(data),seconds=data[-1]['t'],physical=physical)
    with worker('critical_stream') as run:
        for name,off in [('adaptive',False),('previous',True)]:
            def ask(state,samples):return run(board,state,samples,follow=off)
            full=ask(start,data)
            if physical and not off:
                assert header['parent']==parent['checksum']
                assert full['rows']==[r['intent'] for r in frames]
                assert full['state']==read_state(trace.with_suffix('.json'),board)['state']
                assert all(encode(r['intent'],0)[:2]==(r['motor'],r['angle']) if r['motor'] else
                           r['mode']!='open' or encode(r['intent'],0)[0]==0 for r in frames)
                report.update(exact=True,power=header['power'],travel_m=frames[-1]['travel_m'],
                    powered=sum(bool(r['motor']) for r in frames),notifications=sum(
                        e['event']=='collision_detected' for r in frames for e in r['events']))
            def delta(a,b):
                return dict(commands=sum(encode(x,0)[:2]!=encode(y,0)[:2] for x,y in zip(a['rows'],b['rows'])),
                     signs=sum(x!=y for x,y in zip(a['state']['seams']['sign'],b['state']['seams']['sign'])))
            if off:
                report['versus_previous']=delta(active,full)
                if physical:
                    report['open_changes']=sum(encode(x,0)[:2]!=encode(y,0)[:2]
                        for x,y,r in zip(active['rows'],full['rows'],frames) if r['mode']=='open')
            else:active=full
            state=start
            windows=[]
            for j in range(0,len(data)-19,20):
                seq=data[j:j+20]
                minus,plus=[ask(state,perturb(seq,g)) for g in (.99,1.01)]
                windows.append(delta(minus,plus))
                state=ask(state,seq)['state']
            rng=random.Random(16122026)
            noise=[rng.uniform(-1e-6,1e-6) for x in start['bend']]
            twins=[ask(dict(start,bend=[x+sign*y for x,y in zip(start['bend'],noise)]),data) for sign in (-1,1)]
            report[name]=dict(flips=full['rows'][-1]['flips'],mean_near=statistics.mean(r['near'] for r in full['rows']),
                split_windows=sum(w['signs']>0 for w in windows),windows=windows,microscopic=delta(*twins))
            if physical:
                signs=full['state']['seams']['sign']
                neutral=[1]*len(signs)
                j=next(i for i,s in enumerate(data) if s['t']>=data[-1]['t']-5)
                late=ask(start,data[:j])['state']
                def tail(pattern):
                    copy=dict(late,seams=dict(late['seams'],sign=pattern))
                    rr=run(board,copy,data[j:],follow=off,freeze=True)['rows']
                    angles=[encode(x,0)[1] for x,r in zip(rr,frames[j:]) if r['mode']=='open' and encode(x,0)[0]]
                    z=sum(complex(math.cos(math.radians(a)),math.sin(math.radians(a))) for a in angles)
                    return [len(angles),math.degrees(math.atan2(z.imag,z.real))%360,abs(z)/len(angles)] if angles else []
                report[name].update(quiet_probe=transplant(run,board,signs),
                    neutral_probe=transplant(run,board,neutral),late_frozen=tail(late['seams']['sign']),
                    late_reset=tail(neutral),flips_by_7s=max(x['flips'] for x,s in zip(full['rows'],data) if s['t']<=7))
                if not off:
                    muted=ask(start,perturb(data,0))
                    report['motion_muted']=dict(flips=muted['rows'][-1]['flips'],
                        quiet_probe=transplant(run,board,muted['state']['seams']['sign']))
                    report['baseline_flips']=max(r['intent']['flips'] for r in frames if r['mode']=='baseline')
                    angles=[r['angle'] for r in frames[j:] if r['motor']]
                    report['last_five_s']=[len(angles),min(angles),max(angles)]
    save(p/('measured.json' if physical else 'offline.json'),report)
    for k in ('adaptive','previous'):
        report[k]['windows']=len(report[k]['windows'])
    print(report)


if __name__=='__main__':analyze(Path(sys.argv[1]),Path(sys.argv[2]))

