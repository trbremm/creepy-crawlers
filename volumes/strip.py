"""The generic strip kernel: any single-output DenseStrip cell or chain from library/parts.

Stage 3 of volumes/PLAN_ir.md. One exporter replaces one hand-written kernel per part type.
A shelf part is a strip of slices: field slices (F) written from outside, part slices (P) with
the trained point cloud. The export flattens that strip at one density into sparse weights,
pins the checkpoint's SHA-256 and records a reference replay produced by the school's own
runtime (library/density.py DenseStrip, float64). The compiler then runs the weights with
the standard library only and must reproduce the replay (volumes/artifacts.py).

    python -m volumes.strip list               # which shelf parts the kernel can export, and why not
    python -m volumes.strip export <id> [--density 1]
    python -m volumes.strip export --ready     # every ready part the kernel supports

Export needs torch; compiling, verifying and running the exported part do not.

Ports. Each field slice is one input, in slot order (x0, x1, ...); the out slice is the output
`out`. Chains ("[field] [part] x n") export one segment F P and read and write the dip code
(arrow x), as the shelf relay always did. Cells read whole arrows (arrow64) and write a whole
arrow unless the part declares a dip out code. Refused, with the reason: rings of columns
and tensors. A part with several out slices (gear, leg, chains) exports the readout of each. Its node gives
the first out slice (or the one named by "out": <slice>); a tap node `<part>@<slice>` wired to
that node's output reads another out slice from the same state on the same tick
(volumes/mixed_board.py).
Field parts (library/fieldpart.py) are resampled by CloudStrip at the export density, so one checkpoint gives an export per density.
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

from .engine import require

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT/"library"/"parts"
OUT = Path(__file__).resolve().parent/"boards"/"strip"
ASSEMBLIES = Path(__file__).resolve().parent/"assemblies"
STRIP_KEYS = ("A", "B", "G", "base", "r", "th", "z")
CLOUD_KEYS = ("H", "sheets", "state")   # library/fieldpart.py FieldPart: resampled afresh at any density
WIDTH = {"dip64": 1, "arrow64": 2}
REPLAY_TICKS = 32


def stem(pid, density):
    require(type(density) is int and density >= 1 or density in (0.5, 0.75),
            "Strip exports support densities 0.5, 0.75 and whole numbers")
    return f"{pid}.d{str(density).replace('.', 'p')}"


def paths(pid, density):
    s = stem(pid, density)
    return OUT/f"{s}.weights.json", OUT/f"{s}.replay.json"


def links_averaged(meta):
    from .shelves import links
    return links(meta) == "averaged"


def plan(meta):
    """Layout, loop, input types, output slice and type for a part, or raise with the reason."""
    port = meta.get("port")
    require(isinstance(port, dict), "no port recorded")
    if meta.get("kind") == "chain" and str(port.get("layout", "")).startswith("chain"):
        return dict(layout=["F", "P"], loop=False, inputs=["dip64"], out_slice=1, out_slices=[1], output="dip64")
    slots = port.get("slots")
    require(isinstance(slots, list) and slots and set(slots) <= {"F", "P"},
            f"slots {str(slots)[:40]!r} are not a strip layout")
    outs = port.get("out_slices")
    require(isinstance(outs, list) and outs and len(set(outs)) == len(outs),
            f"out slices {outs}: expected a list of distinct slices")
    require(all(type(o) is int and 0 <= o < len(slots) and slots[o] == "P" for o in outs),
            "out slice is not a part slice")
    require("F" in slots, "no field slice to drive the part")
    code = str(port.get("out_code") or port.get("code") or "")
    return dict(layout=slots, loop=bool(port.get("loop")), inputs=["arrow64"]*slots.count("F"),
                out_slice=outs[0], out_slices=outs, output="dip64" if code.startswith("dip") else "arrow64")


def checkpoint_keys(path):
    import torch
    part = torch.load(path, map_location="cpu", weights_only=True)
    return part, tuple(sorted(part)) if isinstance(part, dict) else ()


def candidates(ready_only=False):
    """(id, ready, plan or None, reason) for every shelf part; reads weights to check the format."""
    rows = []
    for path in sorted(PARTS.glob("*.json"), key=lambda p: p.name):
        meta = json.loads(path.read_bytes())
        ready = meta.get("ready") is True and not meta.get("held")
        if ready_only and not ready:
            continue
        pt = path.with_suffix(".pt")
        try:
            require(pt.is_file(), "no .pt checkpoint")
            p = plan(meta)
            _, k = checkpoint_keys(pt)
            require(k in (STRIP_KEYS, CLOUD_KEYS), f"weights {k[:4]}... are neither a DenseStrip nor a field part")
            rows.append((path.stem, ready, p, ""))
        except ValueError as exc:
            rows.append((path.stem, ready, None, str(exc)))
    return rows


def _dense(part, p, density, norm, draw=0):
    import numpy as np
    sys.path.insert(0, str(ROOT/"library"))
    import density as dn
    require(not dn.JIT1, "Unset JIT1: exports use the standard placement")
    return dn, dn.DenseStrip([None if s == "F" else part for s in p["layout"]], density, norm,
                             np.random.default_rng(draw), loop=p["loop"])


def _cloud(saved, p, density, draw=0):
    """A field part sampled at this density: even field rings, the part's field resampled, jitter SIGMA."""
    import numpy as np
    sys.path.insert(0, str(ROOT/"library"))
    import fieldpart as fpt
    import density as dn
    fp = fpt.FieldPart(0, saved["sheets"], saved["H"])
    fp.load_state_dict(saved["state"])
    fp.requires_grad_(False)
    return dn, fpt.CloudStrip([None if s == "F" else fp for s in p["layout"]], density,
                              np.random.default_rng(draw), loop=p["loop"])


def probe_inputs(kinds, ticks=REPLAY_TICKS):
    """Deterministic drives: quiet, a pulse on the first two inputs, smooth arrows within
    |.| <= 0.5, and held steps. kinds: port name -> type, or a list (named x0, x1, ...)."""
    if isinstance(kinds, list):
        kinds = {f"x{i}": k for i, k in enumerate(kinds)}

    def value(kind, x, y):
        return round(x, 6) if kind == "dip64" else [round(x, 6), round(y, 6)]
    cases = [("quiet", lambda t, i: (0., 0.))]
    cases.append(("pulse", lambda t, i: (.5*(t == 0), -.25*(t == 0)) if i == 0 else
                  ((.4*(t == 3), .2*(t == 3)) if i == 1 else (0., 0.))))
    cases.append(("drive", lambda t, i: (.45*math.sin(.37*t+1.3*i), .3*math.cos(.23*t+.7*i))))
    cases.append(("steps", lambda t, i: ((.35 if (t//8+i) % 2 else -.2), (.1 if t >= 16 else 0.))))
    return [(name, [{key: value(k, *f(t, i)) for i, (key, k) in enumerate(kinds.items())} for t in range(ticks)])
            for name, f in cases]


def export(pid, density=1, draw=0):
    """draw: the placement seed. Shipped exports use draw 0; audits (volumes/ranges.py) sample others
    to see how much a verdict depends on the one draw a board ships."""
    import torch
    source = PARTS/f"{pid}.pt"
    meta = json.loads(source.with_suffix(".json").read_bytes())
    p = plan(meta)
    part, k = checkpoint_keys(source)
    require(k in (STRIP_KEYS, CLOUD_KEYS), f"{pid}: weights are neither a DenseStrip nor a field part")
    cloud = k == CLOUD_KEYS
    norm = cloud or links_averaged(meta)
    with __import__("torch").no_grad():
        dn, st = _cloud(part, p, density, draw) if cloud else _dense(part, p, density, norm, draw)
    fslices = [i for i, s in enumerate(p["layout"]) if s == "F"]
    n = st.N
    isf, sl = st.isf.tolist(), st.sl.tolist()
    # Each field point is written by the one input of its slice: value = u . arrow.
    fin = [fslices.index(sl[j]) if isf[j] else -1 for j in range(n)]
    fu = [st.fw[j, fin[j]].tolist() if isf[j] else [0., 0.] for j in range(n)]
    rd = [st.rd[j].tolist() if sl[j] in p["out_slices"] else [0., 0.] for j in range(n)]
    i, j = st.W.nonzero(as_tuple=True)
    weights = dict(n=n, isf=isf, sl=sl, A=st.A.tolist(), base=st.base.tolist(),
                   W=dict(i=i.tolist(), j=j.tolist(), w=st.W[i, j].tolist()),
                   fin=fin, fu=fu, rd=rd)
    spec = dict(kernel="strip", id=pid, density=density)
    exported = dict(**spec, source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                    layout=p["layout"], loop=p["loop"], links="averaged" if norm else "summed",
                    placement=("library/fieldpart.py CloudStrip (field part resampled), numpy default_rng(0)" if cloud
                               else "library/density.py DenseStrip, numpy default_rng(0)"),
                    inputs=p["inputs"], out_slice=p["out_slice"], output=p["output"],
                    **({"out_slices": p["out_slices"]} if len(p["out_slices"]) > 1 else {}),
                    pair=meta.get("pair"), alpha=dn.PT.ALPHA, weights=weights)
    if draw:
        exported["placement"] = exported["placement"].replace("default_rng(0)", f"default_rng({draw})")
    return exported, dict(part=spec, cases=reference(st, p))


def assembly_slots(spec):
    """compose.Chain's layout: a head field, then each piece's n part slices, a join field between pieces."""
    if spec.get("kind") == "ring":   # compose.Ring: one field slice, then n slices of one part, closed on itself
        require(isinstance(spec.get("part"), str) and type(spec.get("n")) is int and spec["n"] >= 1,
                "A ring is {\"kind\": \"ring\", \"part\": id, \"n\": slices}")
        return [None] + [spec["part"]]*spec["n"]
    require(spec.get("kind") == "chain" and isinstance(spec.get("pieces"), list) and spec["pieces"],
            "An assembly is {\"kind\": \"chain\", \"pieces\": [[part, n], ...]} or a ring")
    slots = [None]
    for i, (pid, n) in enumerate(spec["pieces"]):
        require(isinstance(pid, str) and type(n) is int and n >= 1, "A piece is [part id, slices]")
        if i:
            slots.append(None)
        slots += [pid]*n
    return slots


def piece_source(pid):
    """The checkpoint behind a piece (<id>@1x is a field part baked at 1x by library/lib.py)."""
    return PARTS/f"{pid[:-3] if pid.endswith('@1x') else pid}.pt"


def export_assembly(name, density=1):
    """One strip of several shelf parts in a row, as library/compose.py Chain builds it (port.Strip,
    density 1): every field slice an input, every part slice an output. Joins are wired in the board."""
    import numpy as np
    require(density == 1, "Assemblies run at density 1, as the bug's port.Strip does")
    spec = json.loads((ASSEMBLIES/f"{name}.json").read_bytes())
    slots = assembly_slots(spec)
    sys.path.insert(0, str(ROOT/"library"))
    import lib
    import density as dn
    require(not dn.JIT1, "Unset JIT1: exports use the standard placement")
    parts = {pid: lib.load(pid) for pid in {x for x in slots if x}}
    norm = all(links_averaged(lib.meta(pid)) for pid in parts)
    with __import__("torch").no_grad():
        loop = spec["kind"] == "ring"
        st = dn.DenseStrip([parts[x] if x else None for x in slots], 1, norm, np.random.default_rng(0), loop=loop)
    layout = ["F" if x is None else "P" for x in slots]
    outs = [i for i, x in enumerate(layout) if x == "P" or loop]   # a ring's clock is read on its field slice
    p = dict(layout=layout, loop=loop, inputs=["arrow64"]*layout.count("F"), out_slice=outs[0], out_slices=outs,
             output="arrow64")
    fslices = [i for i, x in enumerate(layout) if x == "F"]
    n = st.N
    isf, sl = st.isf.tolist(), st.sl.tolist()
    fin = [fslices.index(sl[j]) if isf[j] else -1 for j in range(n)]
    fu = [st.fw[j, fin[j]].tolist() if isf[j] else [0., 0.] for j in range(n)]
    rd = [st.rd[j].tolist() if sl[j] in outs else [0., 0.] for j in range(n)]
    i, j = st.W.nonzero(as_tuple=True)
    weights = dict(n=n, isf=isf, sl=sl, A=st.A.tolist(), base=st.base.tolist(),
                   W=dict(i=i.tolist(), j=j.tolist(), w=st.W[i, j].tolist()), fin=fin, fu=fu, rd=rd)
    sel = dict(kernel="strip", id=name, density=1)
    exported = dict(**sel, assembly=spec, slots=slots,
                    sources={pid: hashlib.sha256(piece_source(pid).read_bytes()).hexdigest() for pid in sorted(parts)},
                    layout=layout, loop=loop, links="averaged" if norm else "summed",
                    placement="library/density.py DenseStrip at 1x (= library/port.Strip), numpy default_rng(0); "
                              "@1x pieces baked by library/fieldpart.py bake",
                    inputs=p["inputs"], out_slice=outs[0], out_slices=outs, output="arrow64",
                    pair=None, alpha=dn.PT.ALPHA, weights=weights)
    return exported, dict(part=sel, cases=reference(st, p))


def reference(st, p):
    """Replay through the school runtime in float64: the compiler must match this."""
    import torch
    for attr in ("W", "base", "A", "fw", "rd"):
        setattr(st, attr, getattr(st, attr).double())
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    try:
        cases = []
        for name, rows in probe_inputs(p["inputs"]):
            h = st.zeros(1).double()
            ticks = []
            for row in rows:
                arrows = [[v, 0.] if k == "dip64" else v for k, v in zip(p["inputs"], row.values())]
                fields = torch.tensor([arrows], dtype=torch.float64)
                h, out = st.step(h, fields)
                def port(slice_):
                    o = out[0, slice_].tolist()
                    return o[0] if p["output"] == "dip64" else o
                outs = p["out_slices"]
                ticks.append(dict(inputs=row, outputs=dict(out=port(outs[0])) if len(outs) == 1 else
                                  {f"s{o}": port(o) for o in outs}))
            cases.append(dict(name=name, ticks=ticks))
        return cases
    finally:
        torch.set_default_dtype(old)


def load(part):
    """The exported weights for a board's part selection, checked against the shelf checkpoint."""
    from .engine import keys
    keys(part, ("kernel", "id", "density"), ("out",))
    pid, density = part["id"], part["density"]
    require(isinstance(pid, str) and "/" not in pid and "\\" not in pid and not pid.startswith("."),
            "Invalid part id")
    wpath, _ = paths(pid, density)
    require(wpath.is_file(), f"No strip export for {pid} at density {density}; "
            f"run python -m volumes.strip export {pid} --density {density}")
    exported = json.loads(wpath.read_bytes())
    require(all(exported[k] == v for k, v in part.items() if k != "out"),
            "Strip export does not match the part selection")
    outs = exported.get("out_slices", [exported["out_slice"]])
    if "out" in part:
        require(type(part["out"]) is int and part["out"] in outs and len(outs) > 1,
                f"{pid} has out slices {outs}: \"out\" names one of them, for a part with several")
        exported["out_slice"] = exported["out"] = part["out"]
    source = PARTS/f"{pid}.pt"
    if "sources" in exported:
        for piece, sha in exported["sources"].items():
            require(hashlib.sha256(piece_source(piece).read_bytes()).hexdigest() == sha,
                    f"{pid}: the shelf checkpoint of {piece} changed since this assembly's export; export it again")
    elif source.is_file():
        require(hashlib.sha256(source.read_bytes()).hexdigest() == exported["source_sha256"],
                f"{pid}: the shelf checkpoint changed since its strip export; export it again")
    w = exported["weights"]
    require(exported["output"] in WIDTH and all(k in WIDTH for k in exported["inputs"]), "Unknown port type")
    if "ribbon" in exported:   # volumes/ribbon.py: inputs drive cell points directly, no field slices
        require(sorted({i for i in w["fin"] if i >= 0}) == list(range(len(exported["inputs"]))),
                "A ribbon export's inputs must each drive some point")
        require("out_slices" not in exported, "Ribbon exports have one output")
    else:
        require(len(exported["inputs"]) == exported["layout"].count("F"), "One input per field slice")
    require(all(len(w[k]) == w["n"] for k in ("isf", "sl", "A", "base", "fin", "fu", "rd")), "Ragged strip weights")
    return exported


def unit_module(exported):
    """A one-cell module for an exported part: every field slice an input, the out slice `out`."""
    inputs = {f"x{i}": kind for i, kind in enumerate(exported["inputs"])}
    return dict(inputs=inputs, nodes={"cell": dict(op="strip", inputs=["@"+k for k in inputs])},
                outputs={"out": dict(type=exported["output"], source="cell.out")})


def unit_descriptor(pid, density=1, out=None):
    """A one-cell board for a part: every field slice an input, the out slice (or `out`) the output."""
    part = dict(kernel="strip", id=pid, density=density, **({} if out is None else {"out": out}))
    return dict(version=1, part=part, entry="unit", modules={"unit": unit_module(load(part))})


def replay(part):
    """The school replay of a part selection; for a multi-output part, its chosen output as `out`."""
    _, rpath = paths(part["id"], part["density"])
    require(rpath.is_file(), f"No strip replay for {part['id']} at density {part['density']}")
    school = json.loads(rpath.read_bytes())
    first = school["cases"][0]["ticks"][0]["outputs"]
    if "out" in part or "out" not in first:
        key = f"s{part['out']}" if "out" in part else next(iter(first))
        for case in school["cases"]:
            for tick in case["ticks"]:
                if key in tick["outputs"]:
                    tick["outputs"] = dict(out=tick["outputs"][key])
        if "out" in part:
            school["part"] = {**school["part"], "out": part["out"]}
    return school


def write(pid, density, force=False):
    from . import ribbon
    if ribbon.is_ribbon(pid):
        exported, ref = ribbon.export(pid, density)
    else:
        exported, ref = (export_assembly(pid, density) if (ASSEMBLIES/f"{pid}.json").is_file()
                         else export(pid, density))
    OUT.mkdir(parents=True, exist_ok=True)
    for path, data in zip(paths(pid, density), (exported, ref)):
        with path.open("w" if force else "x", encoding="utf-8") as file:
            json.dump(data, file, separators=(",", ":"), allow_nan=False)
            file.write("\n")
    return paths(pid, density)


def main(argv=None):
    cli = argparse.ArgumentParser(prog="python -m volumes.strip", description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = cli.add_subparsers(dest="cmd", required=True)
    ls = sub.add_parser("list")
    ls.add_argument("--all", action="store_true", help="Every part, not only ready ones")
    ex = sub.add_parser("export")
    ex.add_argument("id", nargs="?")
    ex.add_argument("--density", type=float, default=1)
    ex.add_argument("--ready", action="store_true", help="Every ready part the kernel supports")
    ex.add_argument("--force", action="store_true", help="Overwrite an existing export")
    args = cli.parse_args(argv)
    if args.cmd == "list":
        rows = candidates(ready_only=not args.all)
        ok = [r for r in rows if r[2]]
        for pid, ready, p, why in rows:
            print(f"{'yes' if p else 'no ':3}  {pid:28} {'ready' if ready else '':5}  "
                  + (f"{''.join(p['layout'])} -> slice {','.join(map(str, p['out_slices']))} {p['output']}" if p else why))
        print(f"{len(ok)} of {len(rows)} {'parts' if args.all else 'ready parts'} fit the strip kernel")
        return 0
    density = int(args.density) if args.density == int(args.density) else args.density
    ids = [r[0] for r in candidates(ready_only=True) if r[2]] if args.ready else [args.id]
    require(all(ids), "Give a part id or --ready")
    for pid in ids:
        if paths(pid, density)[0].exists() and not args.force:
            print(f"kept   {pid} (export exists)")
            continue
        print("wrote ", *(p.relative_to(ROOT) for p in write(pid, density, args.force)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
