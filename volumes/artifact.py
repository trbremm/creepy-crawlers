"""The public versioned artifact for exact scalar circuits."""

from .engine import TYPES, compile_cases, keys, name, replay_case, require


FORMAT = "volumes-artifact"
VERSION = 1
KIND = "exact-scalar"


def build_artifact(descriptor):
    cases = list(compile_cases(descriptor))
    for case in cases:
        program = case["program"]
        for direction in ("inputs", "outputs"):
            program[direction] = [[port, slot, type_] for port, (slot, type_) in program[direction].items()]
    return dict(format=FORMAT, version=VERSION, kind=KIND, cases=cases)


def load_program(program):
    keys(program, ("version", "names", "depth", "steps", "inputs", "outputs"))
    require(type(program["version"]) is int and program["version"] == 1,
            f"Unsupported execution schedule version {program['version']!r}. Expected version 1.")
    loaded = dict(program)
    for direction in ("inputs", "outputs"):
        rows = program[direction]
        require(isinstance(rows, list), f"Expected an ordered array of {direction}")
        ports = {}
        for port, slot, type_ in rows:
            require(name(port) not in ports, f"Duplicate {direction} port {port}")
            require(type(slot) is int and 0 <= slot < len(program["names"]),
                    f"{direction} port {port}: invalid slot {slot!r}")
            require(type_ in TYPES, f"{direction} port {port}: unknown type {type_!r}")
            ports[port] = [slot, type_]
        loaded[direction] = ports
    return loaded


def verify_artifact(artifact):
    require(isinstance(artifact, dict) and artifact.get("format") == FORMAT,
            f"Expected artifact format {FORMAT!r}")
    version = artifact.get("version")
    require(type(version) is int and version == VERSION,
            f"Unsupported artifact version {version!r}. Expected version {VERSION}.")
    keys(artifact, ("format", "version", "kind", "cases"))
    require(artifact["kind"] == KIND, f"Unsupported artifact kind {artifact['kind']!r}. Expected {KIND!r}.")
    cases = artifact["cases"]
    require(isinstance(cases, list) and cases, "An artifact needs at least one case")
    names = set()
    for case in cases:
        keys(case, ("name", "program", "timeline", "checks"))
        key = name(case["name"])
        require(key not in names, f"Duplicate case {key}")
        names.add(key)
        try:
            program = load_program(case["program"])
            require(isinstance(case["timeline"], list) and case["timeline"], "Expected a nonempty timeline")
            require(isinstance(case["checks"], list), "Expected an array of checks")
        except (ValueError, TypeError) as exc:
            raise ValueError(f"case {key}: {exc}") from exc
        replay_case(dict(case, program=program))
