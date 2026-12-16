import json
from pandora.yang import summary, ROOT, packet, yang, CUT, reconnect
from pandora.seam_births import worker
from pandora.bolt_catalogue import recipe
from pandora.aster import twins
from statistics import mean

def example():
    return [packet(r) for r in map(json.loads,(ROOT/'pandora/sprk-first.jsonl').read_bytes().splitlines()) if r['event']=='sample']


def build_replay():
    rows = [json.loads(line) for line in (ROOT/"pandora/sprk-first.jsonl").read_bytes().splitlines()]
    with worker("yang") as run:
        result = run(yang(), None, example(), **CUT)
        repeat = run(yang(), reconnect(result["state"]), example(), **CUT)
    rows[0]["analysis"] = "Yang offline replay from fresh and once-exposed memory"
    for row, first, second in zip((r for r in rows if r["event"]=="sample"), result["rows"], repeat["rows"], strict=True):
        row["brain"] = summary(first)
        row["repeat"] = summary(second)
    (ROOT/"pandora/sprk-first.jsonl").write_bytes(b"".join(
        (json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n").encode() for row in rows))


def compare():
    seq=example()
    with worker("yang") as run:
        for name,b,cut in [('parent',recipe('aster')[1],{}),('Yang',yang(),{}),('one band',yang(),{'pace':True})]:
            a=run(b,None,seq,**CUT,**cut)
            saved=reconnect(a['state'])
            repeat=run(b,saved,seq,**CUT,**cut)
            def mse(result,k='error'):
                return mean(x['aster'][k] for x in result['rows'][1:])
            print(name,mse(a),mse(repeat),mse(a,'baseline'))
    runs=twins(range(1,7),arms={'spark':{},'effort':{}})
    for name,data in runs.items():
        print(name,[(r['cells'],round(r['travel'],3)) for r in data])


if __name__=='__main__':
    compare()
