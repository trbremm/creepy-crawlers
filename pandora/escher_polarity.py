"""Check the two sides of the very same edge with the saved seed 11 eye."""
import json
from .escher_vision import DIR, bars, dump, escher, session


def run(folder=DIR/"drawings"):
    a,b=[list(bars(802,600,True,True,rev)) for rev in (False,True)]
    assert [t for _,t in a]==[t for _,t in b]
    probes=[p for p,t in a+b]
    report={}
    for name in ("11","mixed"):
        saved=json.loads((folder/(name+".json")).read_bytes())
        result,=session(escher.grow(saved["gene"]),[dict(saved=saved["state"],probes=probes)])
        assert saved["state"]==result["state"]
        pairs=list(zip(result["tests"][:600],result["tests"][600:],[t for _,t in a],strict=True))
        report[name]=dict(normal=sum(x==t for x,y,t in pairs),reversed=sum(y==t for x,y,t in pairs),
                          lines=sum(t!=0 for x,y,t in pairs),
                          both_lines=sum(x==y==t!=0 for x,y,t in pairs),
                          flips=sum(x!=y for x,y,t in pairs))
    return report


if __name__=="__main__":
    result=run()
    print(result)
    dump(DIR/"drawings"/"polarity.json",result)
