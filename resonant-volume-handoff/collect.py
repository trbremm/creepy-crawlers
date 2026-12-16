"""One-time local extraction. Never run as part of verification."""
import hashlib, json, re, subprocess
from pathlib import Path
here = Path(__file__).resolve().parent
root = here.parent
dst = here/'source'
dst.mkdir(exist_ok=False)
def git(*a):
    return subprocess.check_output(['git','-C',str(root),*a])
head = git('rev-parse','HEAD').decode().strip()
def sha(b):
    return hashlib.sha256(b).hexdigest()
files = """LICENSE docs/style/STYLE.md docs/style/pyro.js docs/style/pyro.css docs/style/vivarium.js
docs/fly/adder.js docs/fly/fly_field.js docs/fly/fly_parts.js library/parts/relay_avg_s3.pt library/parts/relay_avg_s3.json
volumes/t1_geometry.json volumes/boards/relay.weights.json volumes/PLASTIC.md
pandora/PIPELINE.md pandora/CREATURES.md pandora/T1_BODY.md pandora/PHYSIOLOGY.md
volumes/results/tuning_20261214/*.json volumes/results/receiver_01/*.json volumes/results/seams_02/*.json
volumes/results/seams_01/seam-*.json volumes/results/seams_01/phase-*.json
log/2026-12-08/0739-* log/2026-12-08/1036-* log/2026-12-11/0958-* log/2026-12-11/1051-*
log/2026-12-14/first-body.md log/2026-12-14/first-want.md log/2026-12-14/0147-* log/2026-12-14/1129-*
log/2026-12-14/1145-* log/2026-12-14/1140-mendel-* log/2026-12-14/0232-* log/2026-12-14/1400-*
log/2026-12-14/t1-strain.md log/2026-12-14/volume-tuning.md log/2026-12-14/receiver-school.md
log/2026-12-15/plastic-seams.md""".split()
for folder,ext,names in [
 ('volumes','py','engine genome artifacts morph memory_classes field_board portable material deformation insulation transport plastic_port receiver moire_union moire_detector check_moire_detector'),
 ('pandora','py','__init__ strain_lab tuning tuning_audit test_tuning receiver_cases receiver_school receiver_exam receiver_transfer test_receiver insulation seam_trials shape_lab transport_lab opposed precision coarse continuous_port port_transfer test_plastic_port'),
 ('mendel','py','material receiver'), ('energy','js','probe leakage prune prune_demo')]:
    files.extend(f'{folder}/{k}.{ext}' for k in names.split())
paths = set()
for pattern in files:
    matches=list(root.glob(pattern))
    assert matches, pattern
    for p in matches:
        assert p.is_file() and p.resolve().is_relative_to(root) and not p.resolve().is_relative_to(here)
        paths.add(p.relative_to(root).as_posix())
records=[]
for name in sorted(paths):
    b=(root/name).read_bytes()
    out=b
    edit='exact'
    if name=='pandora/transport_lab.py':
        s=b.decode().replace('\r\n','\n')
        i=s.index('from .strain import inputs')
        j=s.index('def loop(')
        out=(s[:i]+'# Offline handoff, 2026-12-15. Private input adapter omitted.\n\n'
             'def recordings():\n    raise RuntimeError("Private T1 replay excluded")\n\n\n'+s[j:]).encode()
        edit='offline replay guard'
    if name.endswith('.md'):
        def cite(m):
            label,target=m.groups()
            if target.startswith('https://'): return m[0]
            p=(root/name).parent/target.split('#')[0]
            rel=p.resolve().relative_to(root).as_posix()
            if '#' not in target and (rel in paths or any(k.startswith(rel+'/') for k in paths)):
                return m[0]
            return label+' (original reference '+chr(96)+target+chr(96)+')'
        s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',cite,b.decode())
        if name.startswith('log/2026-12-14/0232-'):
            s=s.split(' About seven minutes')[0]+'\n'
        if s.encode()!=b:
            out=('> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.\n\n'+s).encode()
            edit='local citations or excerpt'
    p=dst/name
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f: f.write(out)
    ref=git('ls-tree',head,'--',name).decode().split()
    blob=ref[2] if ref else None
    status='untracked' if not blob else ('HEAD' if b==git('cat-file','blob',blob) else 'local bytes')
    records.append(dict(path=name,origin=status,head_blob=blob,source_sha256=sha(b),edition=edit,bytes=len(out),sha256=sha(out)))
with (here/'manifest.json').open('x') as f:
    json.dump(dict(date='2026-12-15',base=head,license='See source/LICENSE and PROVENANCE.md',dependencies='PROVENANCE.md',exclusions='PROVENANCE.md',files=records),f,indent=2)
print(len(records),sum(r['bytes'] for r in records))
