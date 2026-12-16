import json
from pathlib import Path
from pandora.horizon_trace_trials import memory, physical

def generate():
    for task,start in [('memory',58201),('motion',58101)]:
        seeds=list(range(start,start+16))
        table,checks=memory(seeds) if task=='memory' else (physical(seeds,3),[])
        path=Path(__file__).with_name('associative-explorer')/(task+'.json')
        path.write_text(json.dumps(dict(seeds=seeds,checks=checks,table=table.tolist())))
        print(task,table.shape,flush=True)
if __name__=='__main__': generate()
