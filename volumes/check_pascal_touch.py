"""Recount from the single tick streams with a causal run length counter."""
import json
from pathlib import Path

def run():
    folder = Path(__file__).with_name("results")
    data = json.loads((folder/"pascal_touch.json").read_text())
    for label, arm in data["arms"].items():
        scores = data["arms"][label[:-1]+"1"]["scores"]
        count = int(label[-1])
        alarms = []
        for i, trace in enumerate(zip(*scores)):
            run_length = 0
            alarm = 128
            for t,x in enumerate(trace):
                run_length = run_length+1 if x>arm["threshold"] else 0
                if run_length>=count:
                    alarm = t
                    break
            alarms.append(alarm)
        assert alarms == arm["calibration"]["alarms"]+arm["test"]["alarms"]
        misses = []
        for i,case in enumerate(data["test"]):
            t = alarms[24+i]
            elapsed = t-case["onset"]-20
            if (i%2==0 and t!=128) or (i%2 and not 3<=elapsed<case["duration"]):
                misses.append(i)
        assert len(misses)==48-arm["test"]["brief"]-arm["test"]["sustained"]
        print(label,48-len(misses),[data["test"][i]["amplitude"] for i in misses] if label=="raw4" else "")
    for x,y in zip(data["inputs"],data["arms"]["raw1"]["scores"][20:]):
        assert list(map(abs,x)) == y
    for seed,record in json.loads((folder/"pascal_bank_transfer.json").read_text()).items():
        for name, arms in record["cases"].items():
            start = int(name.split("@")[1])
            for arm in arms.values():
                mass = [sum(abs(a-b)/2 for a,b in zip(p,m)) for p,m in arm["signed"]]
                assert abs(max(mass)-arm["amplitude"])<1e-10
                assert mass.index(max(mass)) in range(start,start+257)
    print("All transfer peaks and alert counts verified.")


if __name__ == "__main__":
    run()
