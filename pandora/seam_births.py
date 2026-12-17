"""Offline matched polarity intervention. The T1 worker and its checkpoint signatures stay intact."""
from .births import (birth,measure,inputs,summarize,N,SEED,EPS,TIMES,ThreadPoolExecutor,
                     Path,sys,json,math,statistics,save,load,signature,digest,distance)
from .roam import ROOT
from mendel import seams
from contextlib import contextmanager
import subprocess

GOAL="Let's do that. Let persistent deformation change the polarity of the seams and see if experience can reshape the geometry that produces a preference. Run the thousand births again."
BASE=ROOT/'frankenbolt-births'


def stamp(board):
    return digest([signature(board),(ROOT/'volumes/seams.mjs').read_text(encoding='utf-8-sig')])


def core_command(core):
    if core == "lumen_release":
        cmd = core_command("lumen")
        cmd.insert(2, "--allow-fs-read=volumes/lumen_release.mjs")
        cmd[-1] = cmd[-1].replace("./volumes/lumen.mjs", "./volumes/lumen_release.mjs")
        return cmd
    if core == "lumen":
        cmd = core_command("spark_ii1")
        cmd.insert(2, "--allow-fs-read=volumes/lumen.mjs")
        cmd[-1] = cmd[-1].replace("./volumes/spark_ii1.mjs", "./volumes/lumen.mjs")
        return cmd
    if core in ("spark_ii1", "spark_ii1_stream"):
        cmd = core_command("spark_ii_stream" if core.endswith("_stream") else "spark_ii")
        cmd.insert(2, "--allow-fs-read=volumes/spark_ii1.mjs")
        cmd[-1] = cmd[-1].replace("./volumes/spark_ii.mjs", "./volumes/spark_ii1.mjs")
        return cmd
    if core in ("spark_ii", "spark_ii_stream"):
        cmd = core_command("spark_stream" if core.endswith("_stream") else "spark_adaptive")
        cmd[2:2] = ["--allow-fs-read=volumes/spark_episodic.mjs", "--allow-fs-read=volumes/spark_ii.mjs"]
        cmd[-1] = cmd[-1].replace("./volumes/spark_adaptive.mjs", "./volumes/spark_ii.mjs")
        return cmd
    if core == "spark_stream":
        cmd = core_command("spark_adaptive")
        cmd[-1] = cmd[-1].replace("state:brain.save()", "state:q.stream?null:brain.save()")
        return cmd
    if core == "spark_adaptive":
        cmd = core_command("spark_scale")
        cmd.insert(2, "--allow-fs-read=volumes/spark_adaptive.mjs")
        cmd[-1] = cmd[-1].replace("./volumes/spark_scale.mjs", "./volumes/spark_adaptive.mjs")
        cmd[-1] = cmd[-1].replace("    sense(sample,cut={}){", "    dream:core.dream,\n    sense(sample,cut={}){")
        cmd[-1] = cmd[-1].replace("const result=q.samples?", "const result=q.rest?{replayed:brain.dream(q.rest),state:brain.save(),attempts}:q.samples?")
        return cmd
    if core == "spark_scale":
        cmd = core_command("partner_thump")
        cmd.insert(2, "--allow-fs-read=volumes/spark_scale.mjs")
        cmd[-1] = cmd[-1].replace("./volumes/partner_thump.mjs", "./volumes/spark_scale.mjs")
        return cmd
    if core == "partner_thump":
        cmd = core_command("partner_atlas")
        files = ["volumes/partner_thump.mjs", "docs/bolt/tapear.js", "docs/bolt/tapear-weights.js"]
        cmd[2:2] = ["--allow-fs-read="+f for f in files]
        cmd[-1] = cmd[-1].replace("./volumes/partner_atlas.mjs", "./volumes/partner_thump.mjs")
        return cmd
    if core == "partner_atlas":
        from .aster_atlas import FILES
        cmd = core_command("yang")
        files = [f for f in FILES if f.startswith("volumes/")]
        files += ["volumes/voice.mjs", "volumes/aster.mjs", "volumes/partner_atlas.mjs"]
        cmd[2:2] = ["--allow-fs-read="+f for f in files]
        cmd[-1] = cmd[-1].replace("./volumes/yang.mjs", "./volumes/partner_atlas.mjs")
        return cmd
    if core in ("voice_spark", "voice_yang"):
        base = "effort" if core == "voice_spark" else "yang"
        cmd = core_command(base)
        cmd.insert(2, "--allow-fs-read=volumes/voice.mjs")
        original = f"import {{develop}} from './volumes/{base}.mjs';"
        if cmd[-1].count(original) != 1:
            raise ValueError("Unexpected ring worker")
        cmd[-1] = cmd[-1].replace(original,
            f"import {{develop as parent}} from './volumes/{base}.mjs';"
            "import {develop as wrap} from './volumes/voice.mjs';"
            "const develop=(board,saved)=>wrap(board,saved,parent);")
        return cmd
    # Reuse the shipped ring worker with the seam-enabled core as its only substitution.
    src=(ROOT/'pandora/rings.mjs').read_text(encoding='utf-8-sig')
    assert src.count('../volumes/curious.mjs')==1
    if core not in ('seams','resistance','critical_stream','effort','hypercloud','drift','aster','yang'):raise ValueError(core)
    src=src.replace('../volumes/curious.mjs',f'./volumes/{core}.mjs').replace('../docs/','./docs/')
    if core=='hypercloud':
        src=src.replace('import {develop}', 'import {develop,join}').replace(
            'brain=grow(q.board,q.saved)', 'brain=join(grow,q.board,q.saved)')
    cmd=['node','--permission',*['--allow-fs-read='+path for path in
         ('volumes/seams.mjs','volumes/resistance.mjs','volumes/critical_stream.mjs','volumes/effort.mjs','volumes/hypercloud.mjs',f'volumes/{core}.mjs','volumes/curious.mjs','docs/frankenbolt/tissue.mjs','docs/memory/engine.js')],
         '--input-type=module','-e',src]
    return cmd


@contextmanager
def worker(core='seams'):
    cmd=core_command(core)
    with subprocess.Popen(cmd,cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        def call(board,state,samples,**cut):
            print(json.dumps(dict(board=board,saved=state,samples=samples,cut=cut),allow_nan=False),file=proc.stdin,flush=True)
            result=json.loads(proc.stdout.readline())
            assert result['attempts']==0
            return result
        try:yield call
        finally:proc.stdin.close()
    assert proc.returncode==0


def velocity(i):
    a=math.radians(i%4*45)
    return [round(.05*math.cos(a),14),round(-.05*math.sin(a),14)]


def expose(call,board,state,v,**cuts):
    return call(board,state,inputs(20,40,v)+inputs(60,200),**cuts)


def transplant(call,board,sign):
    fresh=birth(board,0)
    fresh['bend']=[0.]*len(sign)
    fresh['seams']=dict(sign=sign,load=fresh['bend'],count=0)
    return measure(call(board,fresh,inputs(0,20),freeze=True,rings=True)['rows'][-1])


def trial(call,board,i):
    initial=birth(board,i)
    start=call(board,initial,inputs(0,20))
    out=dict(id=i,axis=i%4*45,initial=digest(initial['bend']),
             first=next((measure(x) for x in start['rows'] if x['speed']>0),None),
             settled=measure(start['rows'][-1]))
    v=velocity(i)
    for name,motion in [('forward',v),('reverse',[-x for x in v]),('quiet',[0,0])]:
        result=expose(call,board,start['state'],motion)
        rows=result['rows']
        s=result['state']['seams']
        out[name]=dict(during=measure(rows[39]),probe=[measure(rows[39+k]) for k in TIMES],
                       changes=s['count'],reversed=[j for j,x in enumerate(s['sign']) if x<0],
                       transplant=transplant(call,board,s['sign']),end=digest(result['state']))
    return out


def batch(args):
    board,ids=args
    with worker() as call:return [trial(call,board,i) for i in ids]


def summary(rows):
    report=summarize(rows)
    for name in ('forward','reverse','quiet'):
        report[name+'_polarity']=dict(changed=sum(bool(r[name]['changes']) for r in rows),
            mean_flips=statistics.mean(r[name]['changes'] for r in rows),
            mean_retained=statistics.mean(len(r[name]['reversed']) for r in rows))
    for axis in (None,0,45,90,135):
        selected=[r for r in rows if axis is None or r['axis']==axis]
        pairs=[(r['forward']['transplant'],r['reverse']['transplant']) for r in selected]
        gaps=[distance(x[2],y[2]) for x,y in pairs if x[0] and y[0]]
        report['transplant_'+str(axis)]=dict(moving=len(gaps),median=statistics.median(gaps) if gaps else None,
            over_10=sum(d>=10 for d in gaps),distinct_maps=len({tuple(r[k]['reversed']) for r in selected for k in ('forward','reverse')}))
    return report


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    gene=seams.write()
    board=seams.grow(gene)
    save(p/'request.json',dict(request=request,operation='pandora/seam_births.py',gene=gene,brain=stamp(board),
                                births=N,seed=SEED,epsilon=EPS))
    rows=[]
    with ThreadPoolExecutor(max_workers=5) as pool,(p/'births.jsonl').open('x') as out:
        for chunk in pool.map(batch,[(board,range(i,i+20)) for i in range(0,N,20)]):
            for row in chunk:print(json.dumps(row,allow_nan=False),file=out)
            out.flush()
            rows.extend(chunk)
            if len(rows)%100==0:print(len(rows),summary(rows)['transplant_None'],file=sys.stderr,flush=True)
    save(p/'summary.json',summary(rows))
    return verify(p)


def verify(folder):
    p=Path(folder)
    cfg=load(p/'request.json')
    board=seams.grow(cfg['gene'])
    assert cfg['brain']==stamp(board) and cfg['request']==GOAL
    rows=[json.loads(line) for line in (p/'births.jsonl').read_text().splitlines()]
    old=[json.loads(line) for line in (BASE/'births.jsonl').read_text().splitlines()]
    assert len(rows)==len(old)==len(set(r['initial'] for r in rows))==N
    assert all(r['id']==i and r['initial']==old[i]['initial']==digest(birth(board,i)['bend']) for i,r in enumerate(rows))
    ids=[0,1,2,3,499,999]
    assert batch((board,ids))==[rows[i] for i in ids]
    report=summary(rows)
    assert report==load(p/'summary.json')
    return report

