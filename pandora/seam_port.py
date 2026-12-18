"""One command for the Council. The worker sees only sensor messages and ticks."""
import json
from pathlib import Path

LAB=Path(__file__).resolve().parents[1]/"ouroboros/seam-school"


def edit_stream(start,edits):
    """External transducer uses only the forward observer, never its inverse."""
    table=json.loads((LAB.parent/"return-seams.json").read_bytes())["write"]
    state=int(start,2)
    stream=[state]
    for side,value in edits:
        target=int(side=="W")
        state=table[state][2*target+int(value)]
        stream.append(2*state+target)
    return stream


def arguments(sub):
    p=sub.add_parser("seam",help="Resume or challenge an offline return-memory pupil")
    p.add_argument("--seed",type=int,choices=(11,29,47,101,103,107),default=11)
    p.add_argument("--reader",choices=("strain","switch","hybrid","long-switch","long-strain","memory","varied","reread","select","reverse","meaning","opposite"),help="choose a saved pupil")
    p.add_argument("--cue",nargs="+",help="relative NOW/A/B or learned meaning K/M/P/R")
    p.add_argument("--append",nargs="+",type=int,help="additional packed observations for a saved strip")
    p.add_argument("--gaps",type=int,nargs="+",help="idle ticks before each observation and each reply")
    p.add_argument("--donor",type=Path,help="contact-only diagnostic with a saved donor")
    p.add_argument("--bank",choices=("all","facts","side"))
    p.add_argument("--hold",action="store_true",help="freeze temporary contacts during recall")
    p.add_argument("--edits",choices=("E0","E1","W0","W1"),nargs="+",help="new episode of east or west writes")
    p.add_argument("--initial",choices=("00","01","10","11"))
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
    if args.state and args.reader:
        raise ValueError("use a checkpoint or a named reader")
    if args.reader in ("select","reverse","meaning","opposite") or args.cue or args.append:
        if args.audit:
            if args.state or args.stream or args.edits or args.initial or args.cue or args.append or args.out or args.cut or args.hold or args.wait or args.gaps or args.returns!=2 or args.donor or args.bank:
                raise ValueError("audit is a separate comparison")
            if args.reader in ("meaning","opposite"):
                name=f"{args.seed}-"+("reverse" if args.reader=="opposite" else "ordinary")
                print(json.dumps(json.loads((LAB.parent/"meaning"/"scores.json").read_bytes())[name]))
                return
            name=f"{args.seed}-"+("BA" if args.reader=="reverse" else "AB")
            trials=json.loads((LAB.parent/"rail"/"scores.json").read_bytes())[name]["trials"]
            print(json.dumps({k:sum(r[k] for r in trials)
                              for k in ("depth","joint","swapped","cut","disconnected")}))
            return
        from .selective import query
        return query(args)
    if args.initial and not args.edits:
        raise ValueError("--initial needs edits")
    if args.edits:
        if args.stream:
            raise ValueError("choose edits or a raw stream")
        args.stream=edit_stream(args.initial or "00",args.edits)
    if args.seed not in (11,29,47) and not args.reader:
        raise ValueError("use a named reader with this founder")
    arms={"strain":"quiet","switch":"switch","hybrid":"quiet_hybrid"}
    family=(args.reader or "").removeprefix("long-")
    longer=bool(args.reader and args.reader.startswith("long-"))
    memory={"memory":"grid","varied":"varied"}
    if bool(args.donor)!=bool(args.bank) or (args.donor and (not args.state or args.stream)):
        raise ValueError("use --donor and --bank with a saved host and no new stream")
    if args.audit:
        if args.state or args.gaps or args.hold or args.stream or args.out or args.wait or args.cut or args.returns!=2:
            raise ValueError("audit is a separate recorded comparison")
        if args.reader=="reread":
            report=json.loads((LAB.parent/"reread"/"gate.json").read_bytes())
            print(json.dumps(report[str(args.seed)],indent=2))
        elif args.reader in memory:
            from .contact_report import audit as inspect_contacts
            print(json.dumps(inspect_contacts(memory[args.reader]),indent=2))
        elif longer:
            from .convergence_report import long_audit
            print(json.dumps(long_audit(args.seed,arms[family]),indent=2))
        elif args.reader:
            from .convergence_report import audit as inspect_readers
            print(json.dumps([r for r in inspect_readers() if r["arm"]==arms[args.reader]],indent=2))
        else:
            print(json.dumps(audit(args.seed),indent=2))
        return
    from .seam_school import session
    if not 0<=args.returns<=1000 or not 0<=args.wait<=1000:
        raise ValueError("invalid number of ticks")
    path=args.state or LAB/f"state-{args.seed}.json"
    if args.reader=="reread":
        path=LAB.parent/"reread"/f"{args.seed}-learned.json"
    elif args.reader in memory:
        path=LAB.parent/"contact-memory"/f"{args.seed}-{memory[args.reader]}-pupil.json"
    elif args.reader:
        arm=arms[family]
        path=LAB.parent/"convergence"/"paid"/f"{args.seed}-{arm}-wave.json"
        if longer:
            path=LAB.parent/"convergence"/"long"/f"{args.seed}-{arm}-pupil.json"
            if not args.stream:
                raise ValueError("start the long pupil with --edits or --stream")
    state=json.loads(path.read_bytes())
    isolated="contact" in state["gene"]
    if args.donor:
        if not isolated:
            raise ValueError("a contact-only checkpoint is required")
        from .contact_lab import transplant
        state=transplant(state,json.loads(args.donor.read_bytes()),args.bank)
    if args.hold and not (isolated or state["gene"].get("strain")):
        raise ValueError("this pupil has no strain contacts")
    if args.stream and not 0<=args.stream[0]<4:
        raise ValueError("initial pair must be from 0 to 3")
    stream=args.stream or []
    if stream and state["gene"].get("parallel") and len(stream)!=4:
        raise ValueError("this pupil expects exactly three edits")
    if stream and (isolated or state["gene"].get("mixed",{}).get("projection","legacy")!="legacy"):
        stream=[2*stream[0],*stream[1:]]
    episode=dict(reset=bool(stream),observations=stream,
                 count=args.returns,delay=args.wait,hold=args.hold)
    if args.gaps:
        if len(args.gaps)!=len(stream)+args.returns or not all(0<=g<=1000 for g in args.gaps):
            raise ValueError("one gap from 0 to 1000 per observation and reply")
        episode["gaps"]=args.gaps
    result=session(state["gene"],[episode],state,cut=args.cut)
    if args.out:
        with args.out.open("x",encoding="utf8") as f:
            json.dump(result["saved"],f)
    print(json.dumps(result["results"][0]))
