"""Read-only checks. Run with python -I -B verify.py from the collection."""
import hashlib, json, os, re, runpy, sys, unittest
from pathlib import Path
if not sys.flags.isolated or not sys.dont_write_bytecode or not __debug__:
    raise SystemExit('Use python -I -B verify.py without optimization')
root = Path(__file__).resolve().parent
src = root/'source'
assert Path.cwd() == root
def offline(event,args):
    if (event.startswith(('socket.','subprocess.')) and event != 'socket.gethostname') or event=='os.system':
        raise RuntimeError(event)

def read(p):
    return json.loads(p.read_bytes())
records=read(root/'manifest.json')['files']
names={r['path'] for r in records}
assert len(names)==len(records)
assert names=={p.relative_to(src).as_posix() for p in src.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
for r in records:
    p=src/r['path']
    assert p.resolve().is_relative_to(src)
    b=p.read_bytes()
    assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],p
    if r['edition']=='exact':
        assert r['sha256']==r['source_sha256']
    if p.suffix=='.json': read(p)
    if p.suffix=='.py': compile(b,str(p),'exec')
count=0
for p in root.rglob('*.md'):
    s=re.sub(r'(?ms)^~~~.*?^~~~[ \t]*$', '',p.read_text(encoding='utf8'))
    for dest in re.findall(r'\]\(([^)]+)\)',s):
        if dest.startswith('https://'): continue
        target=(p.parent/dest).resolve()
        assert target.is_relative_to(root) and target.exists(),(p,dest)
        count+=1
print(len(records),'source entries,',count,'local links')
import numpy as np
import numpy.testing
sys.addaudithook(offline)
# Strip site directories after loading the only external dependency.
sys.path[:]=[str(src)]+[p for p in sys.path if Path(p).is_relative_to(sys.base_prefix)
                         and 'site-packages' not in p and Path(p).resolve()!=root.parent]
assert all(Path(p).resolve()!=root.parent for p in sys.path)
from pandora.insulation import setup
from pandora.transport_lab import loop
from pandora.tuning import labels,info,relay
from volumes.plastic_port import PlasticPort
relay()
for seed in (1,2,3):
    t,m,h=setup(seed)
    if seed==1:
        port=PlasticPort(t,m)
        frames=loop(seed,0)
        for x in frames: port.visit(x)
        port.rest()
        peak=abs(port.contact('turn')).max()
        for x in frames[::-1]: port.visit(x)
        port.rest()
        residual=abs(port.contact('turn')).max()
        assert peak>1e-8 and residual<1e-12
        print(f'Cloud 1, peak {peak:.6g}, retraced {residual:.3g}')
results=src/'volumes/results'
def rows(stem):
    return [read(results/'seams_02'/f'{stem}-{i}.json') for i in (1,2,3)]
bits=[]
for i in (1,2,3):
    exam=read(results/f'tuning_20261214/seed-{i}.json')['exam']['both']
    z=np.array(exam['decisions'])[:,2]
    bits.append(info(labels(len(z))[:,2],z))
    np.testing.assert_allclose(bits[-1],exam['bits'][2])
assert round(np.mean(bits),3)==.616
exams=[read(results/f'receiver_01/exam-{i}.json') for i in (1,2,3)]
for d in exams:
    assert d['learned']['mean']==d['single']['mean']==1
    assert all(d[k]['mean']==.5 for k in ('clamp','disconnect','no_query'))
transfer=read(results/'receiver_01/transfer.json')
np.testing.assert_equal(np.round(100*np.mean([d['rotated'] for d in transfer],axis=0),1),[93.4,71.0])
seams=[read(results/f'seams_01/seam-{i}.json')['rows']['clean'] for i in (1,2,3)]
assert [round(100*np.mean([d[k]['accuracy'] for d in seams]),1)
        for k in ('local','uniform','closed')]==[98.3,90.5,100]
precision=read(results/'seams_02/precision-61183.json')
assert [sum(d[k][i]['correct'] for d in precision) for k,i in
        [('single',0),('opposed',0),('before',3),('opposed',3)]]==[132,192,89,65]
old=rows('coarse')
assert [sum(d['hundredths'][arm]['correct'] for d in old) for arm in ('original','exam')]==[79,185]
assert sum(d['coarse']['exam']['correct'] for d in old)==172
for records in (old,rows('coarse-90953')):
    for d,expected in zip(records,[64,0,0]):
        sign=d['sign']['original']
        scores=np.array(sign['output'])
        y=np.tile([1,-1],32)
        assert info(y,scores)==sign['bits']==1
        assert np.sum((scores>0)==(y>0))==sign['correct']==expected
assert [d['sign']['orientation'] for d in records]==[1,-1,-1]
assert sum(d['sign']['aligned']['correct'] for d in records)==192
assert sum(d['sign']['aligned_replay']['correct'] for d in records)==12
assert sum(d['0.001']['replay']['None']['correct'] for d in rows('opposed'))==10
third=rows('third')
assert sum(d['original']['final']['correct'][0] for d in third)==47
for event,expected in zip(('original','rotated','quiet'),([24,48,48],[24,24,33],[24,24,32])):
    assert [sum(d[event][k]['correct'][1] for d in third) for k in ('final','turn','opposed')]==expected
print('Checked binary information, precision, orientation, replay counts and ending dependence')
sys.path.insert(0,str(src/'volumes'))
runpy.run_path(str(src/'volumes/check_moire_detector.py'),run_name='__main__')
sys.path.pop(0)
suite=unittest.defaultTestLoader.loadTestsFromNames(['pandora.test_'+n for n in ('tuning','receiver','plastic_port')])
result=unittest.TextTestRunner().run(suite)
assert result.wasSuccessful() and result.testsRun==11
for name,module in tuple(sys.modules.items()):
    if name.split('.')[0] in ('pandora','mendel','volumes') and getattr(module,'__file__',None):
        assert Path(module.__file__).resolve().is_relative_to(src),name
print('Offline checks passed')


