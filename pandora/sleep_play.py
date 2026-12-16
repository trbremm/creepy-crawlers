"""Start each intervention from an identical stored adult. Inspect before waking."""
import json
from .sleep import ROOT,SEEDS,FORKS,BLOCK,world,life,checkpoint,tick,probe
from statistics import mean


def branch(seed,arm,duration):
    root = ROOT/"frankenbolt-sleep/result"
    b = life(json.loads((root/"board.json").read_bytes()),seed,"adaptive")
    env = world(seed)
    body = checkpoint(root/f"adult-{seed}.npz",b)
    for i in range(2*BLOCK,2*BLOCK+duration):
        body,_ = tick(b,env,body,i,None if arm=="wake" else arm)
    frozen = probe(b,env)
    errors = [mean(e["error"] for e in frozen["records"] if e["zone"]==z) for z in range(3)]
    after = []
    for i in range(2*BLOCK+duration,2*BLOCK+duration+32):
        body,e = tick(b,env,body,i)
        after.append(e["strain"])
    return [frozen["contacts"],frozen["expense"],*errors,mean(after)]


if __name__=="__main__":
    print("Seed 4101 to 4132, condition, ticks 0 to 32. Each line restores the same checkpoint.")
    print("Try 4101 all 32 or 4101 replay 8. q exits.")
    while True:
        try:
            cmd = input("> ").strip()
            if cmd=="q":
                break
            seed,arm,duration = cmd.split()
            seed,duration = int(seed),int(duration)
            if seed not in SEEDS or arm not in (*FORKS,"all") or not 0<=duration<=32:
                raise ValueError()
        except EOFError:
            break
        except ValueError:
            print("Try wake, rest, replay, prune, both or all.")
            continue
        print("Condition   Contacts  Upkeep    Old     Recent   Novel    Later strain")
        for a in FORKS if arm=="all" else (arm,):
            n,*stats = branch(seed,a,duration)
            print(f"{a:11} {n:6}  "+" ".join(f"{x:8.5f}" for x in stats))
