"""Build self-contained DrFrankenstein volume artifacts and replay their references."""
import hashlib
import json
from pathlib import Path

from . import engine
from .engine import require
from .field_board import compile_board
from .portable import FieldRunner, vector

FORMAT = "drfrankenstein-volume"
TOLERANCE = 1e-10
FLY_REFERENCE = Path(__file__).with_name("boards") / "fly.replay.json"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def encode(value):
    # Preserve insertion order: input and output order define the native ABI.
    return json.dumps(value, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def write(path, data):
    text = encode(data)
    with Path(path).open("x", encoding="utf-8") as file:
        file.write(text+"\n")


def build(spec, reference=None):
    require(type(spec.get("version")) is int and spec["version"]==1, "Expected descriptor version 1")
    if "parts" in spec:
        from .mixed_board import compile_mixed
        board = compile_mixed(spec)
        strips = {k: school_replay(u["part"]) for k, u in board["units"].items() if u["part"]["kernel"] == "strip"}
        if reference is None and strips:
            cases = probe_cases(board)
        else:
            ref = read(FLY_REFERENCE.with_name("mixed.replay.json")) if reference is None else reference
            require(ref["parts"] == spec["parts"], "Mixed replay parts mismatch")
            cases = ref["cases"]
        payload = dict(kind="mixed", board=board, cases=cases,
                       part_sha256={k: digest(v["part"]) for k, v in board["units"].items()})
        if strips:
            payload["part_replay"] = strips
    elif "part" in spec:
        board = compile_board(spec)
        if spec["part"]["kernel"]=="strip":
            payload = strip_payload(board, reference)
        else:
            path = FLY_REFERENCE.with_name("relay.replay.json") if spec["part"]["kernel"]=="shelf_relay" else FLY_REFERENCE
            ref = read(path) if reference is None else reference
            require(ref["part"]==spec["part"], "Replay part mismatch. Supply matching --reference data")
            payload = dict(kind="field",board=board,part_sha256=digest(board["part"]),cases=ref["cases"])
    else:
        require(reference is None, "Scalar descriptors carry their own checks")
        payload = dict(kind="scalar",cases=engine.execute(spec,prune_dead=True)["runs"])
    artifact = dict(format=FORMAT,version=1,payload=payload,sha256=digest(payload))
    verify(artifact)
    return artifact


def strip_unit(part):
    """The one-cell board on which a strip part's school replay is checked."""
    from .field_board import strip_compiler
    from .strip import unit_module
    graph = strip_compiler(part)(dict(version=1, entry="unit", modules={"unit": unit_module(part)},
                                      cases=[])).build(prune_dead=True)
    return dict(format="field-board-v1", program=graph, part=part)


def school_replay(part):
    """A strip part's replay through the school runtime that trained it (exported with the weights)."""
    from .strip import replay
    selection = dict(kernel=part["kernel"], id=part["id"], density=part["density"],
                     **({"out": part["out"]} if "out" in part else {}))
    school = replay(selection)
    require(school["part"] == selection, "School replay part mismatch")
    return school["cases"]


def probe_cases(board):
    """The whole board on deterministic probe drives, recorded from the portable runner.

    These pin the board for other backends (native, toys); they do not test the parts again:
    each strip part is tested against its school runtime (part_replay)."""
    from .strip import probe_inputs
    program = board["program"]
    runner = field_runner(board)
    cases = []
    for name, rows in probe_inputs({k: kind for k, (_, kind) in program["inputs"].items()}):
        runner.reset()
        cases.append(dict(name=name, ticks=[dict(inputs=row, outputs=runner.step(row)) for row in rows]))
    return cases


def strip_payload(board, reference):
    """A board on one strip part: its school replay (part_replay) plus board cases."""
    part = board["part"]
    school = school_replay(part)
    if reference is not None:
        require(reference["part"] == dict(kernel=part["kernel"], id=part["id"], density=part["density"]),
                "Replay part mismatch. Supply matching --reference data")
        cases = reference["cases"]
    else:
        cases = probe_cases(board)
    return dict(kind="field", board=board, part_sha256=digest(part), cases=cases, part_replay=school)


def field_replay(payload, runner):
    program = payload["board"]["program"]
    worst = 0.
    for index,case in enumerate(payload["cases"]):
        name = engine.name(case["name"])
        require(case["ticks"], f"{name}: empty reference")
        # First use fresh state, then exercise reset after a nonempty run.
        for phase in ("startup","reset"):
            if phase == "reset" or index:
                runner.reset()
            for tick,row in enumerate(case["ticks"]):
                label = f"{name} {phase} tick {tick}"
                require(list(row["inputs"])==list(program["inputs"]),f"{label}: input order mismatch")
                require(list(row["outputs"])==list(program["outputs"]),f"{label}: output order mismatch")
                actual = runner.step(row["inputs"])
                for port,target in row["outputs"].items():
                    kind = program["outputs"][port][1]
                    expected = vector(target,kind,port)
                    observed = vector(actual[port],kind,port)
                    error = max(abs(a-b) for a,b in zip(expected,observed))
                    require(error<=TOLERANCE,
                            f"{label} port {port}: expected {expected}, observed {observed}")
                    worst = max(worst,error)
    return worst


def scalar_replay(case):
    program = case["program"]
    require(program["version"]==1 and case["timeline"],"Invalid scalar schedule")
    trace = engine.run(program,case["timeline"])
    engine.check_trace(program,trace,case["checks"])
    ports = list(program["outputs"])
    for tick,(actual,expected) in enumerate(zip(trace,case["trace"],strict=True)):
        for port,a,b in zip(ports,actual,expected,strict=True):
            require(type(a) is type(b) and a==b, f"tick {tick} port {port}: expected {b!r}, observed {a!r}")


def field_runner(board):
    if board["format"] == "mixed-board-v1":
        from .mixed_board import MixedRunner
        return MixedRunner(board)
    return FieldRunner(board)


def verify(artifact):
    require(artifact.get("format")==FORMAT and type(artifact.get("version")) is int
            and artifact["version"]==1,"Expected DrFrankenstein volume artifact version 1")
    p = artifact["payload"]
    if p["kind"] == "robot_live":
        from .robot_live import verify_live
        require(digest(p) == artifact["sha256"], "Artifact checksum mismatch")
        return verify_live(p)
    if p["kind"] == "morph":
        from .morph import verify_plan
        require(digest(p)==artifact["sha256"],"Artifact checksum mismatch")
        return verify_plan(p)
    require(p["cases"],"Missing verification cases")
    names = [engine.name(c["name"]) for c in p["cases"]]
    require(len(names)==len(set(names)), "Duplicate verification case")
    if p["kind"]=="scalar":
        for case in p["cases"]:
            try:
                scalar_replay(case)
            except ValueError as exc:
                raise ValueError(f"{case['name']}: {exc}") from exc
        ticks = sum(len(c["timeline"]) for c in p["cases"])
        checks = sum(len(c["checks"]) for c in p["cases"])
        message = f"scalar | {len(names)} cases, {ticks} ticks, {checks} explicit checks, exact replay"
    else:
        require(p["kind"] in ("field", "mixed"), "Unsupported volume artifact kind")
        board = p["board"]
        expected = ({k: digest(v["part"]) for k, v in board["units"].items()}
                    if p["kind"] == "mixed" else digest(board["part"]))
        require(expected == p["part_sha256"], "Field weight identity mismatch")
        worst = field_replay(p,field_runner(board))
        if "part_replay" in p:
            replays = p["part_replay"] if p["kind"] == "mixed" else {None: p["part_replay"]}
            for key, cases in replays.items():
                unit = strip_unit(board["units"][key]["part"] if key else board["part"])
                worst = max(worst, field_replay(dict(board=unit, cases=cases), FieldRunner(unit)))
        ticks = sum(len(c["ticks"]) for c in p["cases"])
        replays = (p.get("part_replay") or {}) if p["kind"] == "mixed" else (
            {board["part"]["id"]: p["part_replay"]} if "part_replay" in p else {})
        school = (f", {len(replays)} part{'s' if len(replays) > 1 else ''} replayed against "
                  f"{'their' if len(replays) > 1 else 'its'} school runtime "
                  f"({sum(len(c['ticks']) for cs in replays.values() for c in cs)} ticks)") if replays else ""
        message = (f"{p['kind']} | {len(board['program']['steps'])} operations, {len(names)} cases{school}, "
                   f"{ticks} ticks x 2 with reset, max error {worst:.3g}, tolerance {TOLERANCE:g}")
    require(digest(p)==artifact["sha256"],"Artifact checksum mismatch")
    return message


def stream(payload,rows,case_name=None):
    if payload["kind"] == "robot_live":
        from .robot_live import stream_live
        require(case_name is None, "A live robot uses a single board")
        yield from stream_live(payload, rows)
        return
    if payload["kind"] == "morph":
        from .morph import stream as morph_stream
        require(case_name is None, "A morph plan already fixes both cases")
        yield from morph_stream(payload, rows)
        return
    field = payload["kind"] in ("field", "mixed")
    if field:
        require(case_name is None,"Field streaming uses one board")
        program = payload["board"]["program"]
        runner = field_runner(payload["board"])
    else:
        case = next((c for c in payload["cases"] if case_name is None or c["name"]==case_name),None)
        require(case is not None, f"Unknown case {case_name}")
        program = case["program"]
        runner = engine.Runner.from_program(program)
    for i,row in enumerate(rows):
        if row is None:
            if field:
                runner.reset()
            else:
                runner = engine.Runner.from_program(program)
            continue
        require(isinstance(row,dict) and row.keys()==program["inputs"].keys(),
                f"Row {i}: expected inputs {list(program['inputs'])}")
        if field:
            yield runner.step(row)
        else:
            values = [(slot,engine.value_as(row[key],t)) for key,(slot,t) in program["inputs"].items()]
            yield dict(zip(program["outputs"],runner.step(values),strict=True))
