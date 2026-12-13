"""Schooled input ranges: does a board feed each part the size of signal it was schooled on?

A frozen part only knows the inputs its school showed it. The shelf adders were schooled on arrows
of length 0 to 0.5; the toddler's support law fed them 5x to 25x smaller arrows and they failed on
the cancelling ticks that mattered (PR 243). Nothing in a board's types catches that. This module
does, for every part node of a compiled board:

    python -m volumes.ranges measure          # school input sizes from the schools' own generators (torch)
    python -m volumes.ranges audit board.json --traffic rows.jsonl [--json]
    python -m volumes.ranges table            # which parts have a recorded range

`measure` writes volumes/school_ranges.json: per school family, the median, 95th percentile and
maximum of the size of one input (arrow length for arrow inputs, |x| for dip inputs), sampled from
the generator the school itself calls. `audit` runs the board on recorded traffic (one JSON object
of board inputs per line, in tick order; a blank line starts a new episode and resets the board)
and compares, per part node, the size of its largest input on each tick with the school's:

    cold   median below 1/3 of the school median: the part sees mostly noise-sized inputs
    hot    95th percentile above 1.5x the school maximum: the part saturates or extrapolates
    ok     otherwise; unknown when the part's school range is not recorded

For a cold or hot node it proposes an input scale k, the toddler rule (energy/toddler_scale.py
rule_scale): school median / traffic median, rounded to a short fraction. The compiler does not
apply it: k changes the board's meaning unless the part is linear in its inputs (adders: scale in
by k, out by 1/k), so the wiring's author writes it in as a literal.
"""
import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

from .engine import require

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TABLE = HERE/"school_ranges.json"
COLD, HOT = 1/3, 1.5
SAMPLES = dict(B=256, T=400, seed=12345)


def family(meta):
    """The school family whose input generator a part saw, or None (range not recorded)."""
    job = meta.get("job")
    school = meta.get("school") if isinstance(meta.get("school"), dict) else {}
    script = str(school.get("script", ""))
    if job == "sum" and script in ("fly/sumcell.py", "library/field_school.py"):
        return "arrows_0.5"
    if job in ("relay", "angle") and script == "library/school.py":
        return "cord_line"
    if job == "nangle" and script == "library/school.py":
        return "nangle_line_or_sine"
    if job in ("body", "invert") and script in ("library/school.py", "ribbon/fieldport.py"):
        return "unit_sine"
    return None


def _quantiles(x):
    import numpy as np
    x = np.asarray(x, float).ravel()
    return dict(median=round(float(np.median(x)), 4), p95=round(float(np.quantile(x, .95)), 4),
                max=round(float(x.max()), 4))


def measure():
    """Sample each family's generator (the function the school calls) and record input sizes."""
    import numpy as np
    sys.path[:0] = [str(ROOT/"fly"), str(ROOT/"bug"), str(ROOT/"library")]
    import sumcell
    import cord
    import school
    B, T, seed = SAMPLES["B"], SAMPLES["T"], SAMPLES["seed"]
    rng = lambda: np.random.default_rng(seed)
    a = sumcell.arrows_seq(B, T, rng()).numpy()
    b = sumcell.arrows_seq(B, T, np.random.default_rng(seed + 1)).numpy()
    line = cord.line(B, T, rng()).numpy()
    nb = school.nangle_seq(B, T, rng()).numpy()
    r = rng()
    t = np.arange(T)[None]
    period = r.uniform(12, 24, (B, 1))
    sine = np.sin(2*np.pi*t/period + r.uniform(0, 2*np.pi, (B, 1)))
    rows = {
        "arrows_0.5": dict(_quantiles(np.maximum(np.hypot(a[..., 0], a[..., 1]), np.hypot(b[..., 0], b[..., 1]))),
                           size="length of the larger input arrow",
                           generator="fly/sumcell.py arrows_seq (amax 0.5), two independent inputs; library/field_school.py "
                                     "JOB=sum uses it too, plus an oppose arm (b = -a + arrows of length <= 0.06)",
                           teacher="sum"),
        "cord_line": dict(_quantiles(np.abs(line)), size="|x|",
                          generator="bug/cord.py line (steps and ramps in [-1, 1]); library/school.py relay and angle"),
        "nangle_line_or_sine": dict(_quantiles(np.abs(nb)), size="|x|",
                                    generator="library/school.py nangle_seq (cord line or a sine of period 12-28)"),
        "unit_sine": dict(_quantiles(np.abs(sine)), size="|x|",
                          generator="library/school.py school_wave: the clock field (sin, 0), period 12-24"),
    }
    return dict(note="School input sizes per family, sampled from the generators named (python -m volumes.ranges measure).",
                samples=SAMPLES, cold=COLD, hot=HOT, families=rows)


def table():
    require(TABLE.is_file(), "No school_ranges.json; run python -m volumes.ranges measure")
    return json.loads(TABLE.read_bytes())


def part_range(part):
    """The school range for a part selection ({"kernel", "id", ...}) or None."""
    if part.get("kernel") != "strip":
        part = dict(id="relay_avg_s3") if part.get("kernel") == "shelf_relay" else dict(id="sum_avg_s1")
    path = ROOT/"library"/"parts"/f"{part['id']}.json"
    if not path.is_file():
        return None
    fam = family(json.loads(path.read_bytes()))
    return None if fam is None else dict(table()["families"][fam], family=fam)


def size(value, kind):
    return abs(value[0]) if kind == "dip64" else math.hypot(value[0], value[1])


def nice(k):
    """A short fraction near k: one significant digit, as the wiring would write it."""
    if k <= 0 or not math.isfinite(k):
        return None
    e = math.floor(math.log10(k))
    d = round(k / 10**e)
    if d == 10:
        d, e = 1, e + 1
    return Fraction(d) * Fraction(10)**e


def read_traffic(path):
    """Episodes of board-input rows from a JSON-lines file (blank line = new episode)."""
    episodes, cur = [], []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            if cur:
                episodes.append(cur)
            cur = []
        else:
            cur.append(json.loads(line))
    if cur:
        episodes.append(cur)
    require(episodes, "No traffic rows")
    return episodes


def observe(board):
    """A runner for a compiled board that records each part node's inputs per tick.

    Returns (runner, log, parts): log[(node, op)] is a list of episodes, each a list of ticks, each
    a list of (x, y) inputs in the part's port order; call log_new_episode(log) before each episode."""
    from .artifacts import field_runner
    from .mixed_board import MixedRunner
    from .portable import kernel_ports
    log = {}

    def record(key, drives):
        log.setdefault(key, [[]])[-1].append([tuple(d) for d in drives])
    if board["format"] == "mixed-board-v1":
        runner = MixedRunner(board)
        kinds = {key: kernel_ports(unit["part"])[0] for key, unit in board["units"].items()}
        names = runner.program["names"]
        for dest, op, _ in runner.program["steps"]:
            if op in board["units"]:
                cell = runner.cells[dest]

                def hooked(drives, step=cell.step, key=(names[dest], op)):
                    record(key, [drives[f"x{i}"] if k == "arrow64" else (drives[f"x{i}"], 0.)
                                 for i, k in enumerate(kinds[key[1]])])
                    return step(drives)
                cell.step = hooked
        return runner, log, {key: unit["part"] for key, unit in board["units"].items()}
    require(board["format"] == "field-board-v1", "Range audit needs a field or mixed board")
    runner = field_runner(board)
    part = board["part"]
    names = runner.program["names"]
    original = runner._cell

    def cell(dest, *drives):
        record((names[dest], part["kernel"]), drives)
        return original(dest, *drives)
    runner._cell = cell
    return runner, log, {part["kernel"]: part}


def new_episode(log):
    for episodes in log.values():
        if episodes[-1]:
            episodes.append([])


TEACHERS = {"sum": lambda X: X.sum(2)}   # X [B, T, inputs, 2] -> the job's exact output, one tick late
SWEEP = (Fraction(1, 4), Fraction(1, 2), Fraction(1), Fraction(2), Fraction(4))
GAIN = 0.75   # propose a scale only if it cuts the replay error by a quarter or more


def sweep(part, episodes, teacher, exported=False):
    """The part's error on its own recorded inputs scaled by k (output divided by k), against the
    job's teacher one tick late, for k in SWEEP: the competence envelope on this board's traffic."""
    import numpy as np
    from .strip import load
    f = part if exported else FastStrip(load(part) if "weights" not in part else part)
    out = {}
    for k in SWEEP:
        se, n = 0., 0
        for ep in episodes:
            if len(ep) < 2:
                continue
            X = np.array(ep, float)[None]
            o = f.run(X*float(k))/float(k)
            e = o[0, 1:] - TEACHERS[teacher](X)[0, :-1]
            se += float((e**2).sum()); n += e.shape[0]
        out[str(k)] = math.sqrt(se/n) if n else None
    return out


def floor_rate(part, episodes, teacher, cap, densities=(0.5, 1, 2, 3), draws=8):
    """How often a bigger input scale (within cap) cuts the error by GAIN, over placement draws of the
    part at each density (log 2026-12-13 09:44). A compiled board ships ONE draw; this says whether its
    verdict is a property of the part or of that draw. Field and strip parts only; float32 like the live body."""
    import numpy as np
    from .strip import export
    out = {}
    for m in densities:
        hits, errs = 0, []
        for d in range(draws):
            f = FastStrip(export(part["id"], m, draw=d)[0], np.float32)
            env = sweep(f, episodes, teacher, exported=True)
            safe = [k for k in env if Fraction(k) > 1 and float(Fraction(k)) <= cap]
            hits += bool(safe) and min(env[k] for k in safe) <= GAIN*env["1"]
            errs.append(env["1"])
        out[str(m)] = dict(floor=f"{hits}/{draws}", median_rmse=round(float(np.median(errs)), 6))
    return out


def audit(board, episodes, draws=0):
    """Per part node: input sizes vs the school's, status, and for parts whose job has an exact
    teacher (sum) the replay error on this traffic at input scales 1/4..4 and a proposed scale."""
    import statistics
    runner, log, parts = observe(board)
    for rows in episodes:
        runner.reset()
        new_episode(log)
        for row in rows:
            runner.step(row)
    report = []
    for (node, op), eps in sorted(log.items()):
        eps = [e for e in eps if e]
        sizes = sorted(max(math.hypot(*v) for v in tick) for e in eps for tick in e)
        med = statistics.median(sizes)
        p95 = sizes[min(len(sizes)-1, int(.95*len(sizes)))]
        school = part_range(parts[op])
        row = dict(node=node, part=op, id=parts[op].get("id", op), ticks=len(sizes),
                   median=round(med, 4), p95=round(p95, 4), max=round(sizes[-1], 4))
        if school is None:
            row.update(status="unknown", note="school range not recorded")
            report.append(row)
            continue
        row["school"] = {k: school[k] for k in ("family", "median", "p95", "max")}
        ratio = med / school["median"] if school["median"] else math.inf
        row["ratio"] = round(ratio, 3)
        row["status"] = "cold" if ratio < COLD else "hot" if p95 > HOT*school["max"] else "ok"
        teacher = school.get("teacher")
        if teacher in TEACHERS:
            env = sweep(parts[op], eps, teacher)
            row["sweep"] = {k: round(v, 6) for k, v in env.items() if v is not None}
            # cap (specialist exchange 12-13): the LARGEST recorded input times k stays within the
            # school maximum; the generator is never sampled beyond it, and recovery lives in the rare
            # large transients. A proposal is a flag for a blind live A/B, never applied by the build.
            safe = {k: v for k, v in row["sweep"].items() if sizes[-1]*float(Fraction(k)) <= school["max"]}
            safe.setdefault("1", row["sweep"]["1"])
            best = min(safe, key=safe.get)
            if row["sweep"][best] <= GAIN*row["sweep"]["1"]:
                row["propose"] = best
                row["note"] = f"error {row['sweep']['1']:.3g} -> {row['sweep'][best]:.3g} at input scale {best}"
            else:
                row["note"] = "error insensitive to input scale here; leave the wiring"
            if draws and parts[op].get("kernel") == "strip":
                cap = school["max"]/sizes[-1] if sizes[-1] else 4.
                row["draws"] = floor_rate(parts[op], eps, teacher, cap, draws=draws)
        elif row["status"] != "ok" and med > 0:
            row["hint"] = str(nice(school["median"] / med))
            row["note"] = "no exact teacher for this job: the scale hint is the median rule only"
        report.append(row)
    return report


def show(report):
    lines = []
    for r in report:
        extra = f" (school median {r['school']['median']}, ratio {r['ratio']})" if "school" in r else ""
        tip = f"; propose input scale x{r['propose']}" if "propose" in r else ""
        tip += f"; {r['note']}" if "note" in r else ""
        lines.append(f"{r['status']:7} {r['node']:14} {r['id']:22} median {r['median']:.4g}, p95 {r['p95']:.4g}{extra}{tip}")
        if "draws" in r:
            lines.append(" "*24 + "other placement draws, scale helps on: " +
                         ", ".join(f"{m}x {v['floor']}" for m, v in r["draws"].items()))
    return "\n".join(lines)


def main(argv=None):
    cli = argparse.ArgumentParser(prog="python -m volumes.ranges", description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = cli.add_subparsers(dest="cmd", required=True)
    sub.add_parser("measure")
    sub.add_parser("table")
    au = sub.add_parser("audit")
    au.add_argument("board", help="A built artifact (python -m volumes build) or a board descriptor")
    au.add_argument("--traffic", required=True)
    au.add_argument("--json", action="store_true")
    au.add_argument("--draws", type=int, default=0,
                    help="also re-place each strip part N times at densities 0.5-3 and count how often a bigger scale helps")
    args = cli.parse_args(argv)
    if args.cmd == "measure":
        data = measure()
        TABLE.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        print(json.dumps(data["families"], indent=1))
        return 0
    if args.cmd == "table":
        from .strip import candidates
        fams = table()["families"]
        rows = candidates(ready_only=True)
        known = 0
        for pid, _, p, _ in rows:
            fam = family(json.loads((ROOT/"library"/"parts"/f"{pid}.json").read_bytes()))
            known += fam is not None
            print(f"{pid:28} {fam or '-':22} {fams[fam]['median'] if fam else ''}")
        print(f"{known} of {len(rows)} ready parts have a recorded school range")
        return 0
    from . import artifacts as api
    data = json.loads(Path(args.board).read_bytes())
    board = (data if "payload" in data else api.build(data))["payload"]["board"]
    report = audit(board, read_traffic(args.traffic), args.draws)
    print(json.dumps(report, indent=1) if args.json else show(report))
    return 0




class FastStrip:
    """numpy float64 runner of one exported strip part (same arithmetic order as portable.FieldRunner
    up to summation order); batches B independent copies. For audits on long traffic, not for artifacts."""

    def __init__(self, exported, dtype=None):
        import numpy as np
        self.dtype = dtype or np.float64
        from .portable import kernel_layout, kernel_ports
        w = exported["weights"]
        n = w["n"]
        self.ins, self.out = kernel_ports(exported)
        writes, readout = kernel_layout(exported)
        self.alpha = exported["alpha"]
        self.isf = np.array(w["isf"], bool)
        self.A, self.base = np.array(w["A"], float), np.array(w["base"], float)
        W = np.zeros((n, n))
        for i, j, g in zip(w["W"]["i"], w["W"]["j"], w["W"]["w"]):
            if not w["isf"][i]:
                W[i, j] += g
        self.W = W
        self.U = np.zeros((len(self.ins), n, 2))       # input i, point k: u
        for k, wr in enumerate(writes):
            for i, u in wr:
                self.U[i, k] = u
        self.R = np.array([r if r is not None else (0., 0.) for r in readout], float)
        self.n = n

    def run(self, X):
        """X [B, T, inputs, 2] (dip inputs as (x, 0)) -> out [B, T, 2] (dip outputs keep y = 0)."""
        import numpy as np
        B, T = X.shape[:2]
        d = self.dtype
        A, base, W, U, R, X = (np.asarray(v, d) for v in (self.A, self.base, self.W, self.U, self.R, X))
        h = np.zeros((B, self.n), d)
        out = np.zeros((B, T, 2), d)
        a = d(self.alpha)
        for t in range(T):
            cells = (1-a)*h + a*np.tanh(A*h + h @ W.T + base)
            fields = np.einsum("bic,ikc->bk", X[:, t], U)
            h = np.where(self.isf, fields, cells)
            out[:, t] = h @ R
        if self.out == "dip64":
            out[..., 1] = 0.
        return out


if __name__ == "__main__":
    sys.exit(main())
