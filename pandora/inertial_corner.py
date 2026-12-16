"""Repeat the previous held-out corner comparisons using acceleration alone."""
from .inertial_lobes import trial, ROOT, json, ThreadPoolExecutor, save
from .lobe_corner import CASES


def run():
    base=ROOT/"frankenbolt-inertial"
    board=json.loads((base/"board.json").read_bytes())
    folder=base/"followup"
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
