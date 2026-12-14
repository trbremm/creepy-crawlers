"""Offline cross-checks. Does not launch either model."""
import hashlib,json
from .continuity import follow
from .loop import work,episodes
from .adapt import read,items,test,HERE
from .grow import exact,reference,GENE,SHORT,cases,develop
from .audit import audit

def verify():
    for line in (HERE/'sha256.txt').read_text().splitlines():
        digest,path=line.split('  ')
        # The frozen note was read in the Windows locale before UTF-8 hashing.
        # Preserve its original manifest on every platform (including Linux).
        encoding = "cp1252" if path == "transplant/PREDICTIONS.md" else "utf-8"
        text = (HERE.parent/path).read_text(encoding=encoding)
        assert hashlib.sha256(text.encode()).hexdigest() == digest, path
    for order,g,a,b in cases('AB'):
        for gene in (GENE,SHORT):
            assert exact(g,a,b,'AB',gene)==reference(g,a,b,'AB')
        assert exact(g,a,b,'AB',[('key','select','goal',0,1),*GENE[1:]])==reference('BA'['AB'.index(g)],a,b,'AB')
    for w in ('smol','qwen'):
        for phase,source in [('dev',items('CD',['string','plain'],['tag'])),('test',test(w)),('loop',work(w)),('final',follow(w))]:
            for row,(name,case,prompt,alphabet,expected) in zip(read(phase,w),source,strict=True):
                assert row['name']==name and row['case']==list(case) and row['prompt']==prompt
                assert row['action'] in list(alphabet) and row['expected']==expected
        table={r['prompt']:r['action'] for phase in ('test','loop') for r in read(phase,w)}
        saved=json.loads((HERE/f'episodes-{w}.json').read_text())
        for e,r in zip(episodes(w),saved,strict=True):
            assert all(e[k]==r[k] for k in e)
            paid=e['action'] in 'XY'
            y=table[e['history']] if paid else e['action']
            assert r['final']==y and r['reward']==4*(y==e['goal'])-paid
            assert r['success']==(y==e['goal'] and r['action']==r['optimal'])
        assert len(saved)==64 and len({tuple(e['case']) for e in saved})==64
    audit()

if __name__=='__main__': verify()
