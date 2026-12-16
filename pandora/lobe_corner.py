"""Follow-up on a shared corner in the initial three runs. No change to sensory routing."""
from .lobes import ROOT, trial, ThreadPoolExecutor, json, save

P=ROOT/"frankenbolt-lobes"
CASES=[(mode,seed,1) for seed in (83,131,197,269,353) for mode in ("one","axes")]


def run():
    board=json.loads((P/"board.json").read_bytes())
    folder=P/"followup"
    folder.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        results=dict(pool.map(lambda c:trial(folder,board,c,(folder/f"{c[0]}-{c[1]}-1.json.gz").exists()),CASES))
    for k,r in results.items():
        print(k,r["delta_mm"])
    if (folder/"results.json").exists():
        assert json.loads((folder/"results.json").read_bytes())==results
    else:
        save(folder/"results.json",results)


if __name__=="__main__":
    run()
