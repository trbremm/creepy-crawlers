"""One command for the Council. The worker sees only sensor messages and ticks."""
import json
from pathlib import Path

LAB=Path(__file__).resolve().parents[1]/"ouroboros/seam-school"


def arguments(sub):
    p=sub.add_parser("seam",help="Resume or challenge an offline return-memory pupil")
    p.add_argument("--seed",type=int,choices=(11,29,47),default=11)
    p.add_argument("--state",type=Path,help="resume a saved wave and links")
    p.add_argument("--stream",type=int,nargs="+",help="new episode with initial pair then 2*pair+target")
    p.add_argument("--wait",type=int,default=0,help="silent material ticks before recall")
    p.add_argument("--returns",type=int,default=2)
    p.add_argument("--cut",action="store_true",help="silence all learned connections")
    p.add_argument("--out",type=Path,help="new checkpoint following this call")
    p.add_argument("--audit",action="store_true",help="check the saved school without running Node")


def audit(seed):
    d=json.loads((LAB/f"{seed}.json").read_bytes())
    m=d["metrics"]
    if d["seed"]!=seed or d["first_cold"]!=d["replies"][0]:
        raise ValueError("unmatched restart")
    for name,rows in d["phases"].items():
        if [row["size"] for row in rows]!=m[name]["links"]:
            raise ValueError("unmatched link counts")
    return {k:m[k] for k in ("loss-first","loss-middle","loss-again","cut","deep")}


def run(args):
    if args.audit:
        if args.state or args.stream or args.out or args.wait or args.cut or args.returns!=2:
            raise ValueError("audit is a separate recorded comparison")
        print(json.dumps(audit(args.seed),indent=2))
        return
    from .seam_school import session
    if not 0<=args.returns<=1000 or not 0<=args.wait<=1000:
        raise ValueError("invalid number of ticks")
    state=json.loads((args.state or LAB/f"state-{args.seed}.json").read_bytes())
    if args.stream and not 0<=args.stream[0]<4:
        raise ValueError("initial pair must be from 0 to 3")
    episode=dict(reset=bool(args.stream),observations=args.stream or [],
                 count=args.returns,delay=args.wait)
    result=session(state["gene"],[episode],state,cut=args.cut)
    if args.out:
        with args.out.open("x",encoding="utf8") as f:
            json.dump(result["saved"],f)
    print(json.dumps(result["results"][0]))
