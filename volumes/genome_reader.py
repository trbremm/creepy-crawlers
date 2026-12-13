"""Develop a two-address active receiver from isolated calibration flashes."""
from dataclasses import asdict, dataclass
from itertools import product
import json
from math import isfinite

from . import genome_orient as fork, genome_recall as clock, rotate_recall as field


@dataclass(frozen=True)
class Mount:
    radius: int
    slope: int
    polarity: int

    def home(self):
        return fork.grow(fork.Gene(self.radius, self.radius, self.polarity))

    def site(self, tip):
        # Map the two diagonals of the resting fork onto the two ring diameters.
        u, v = tip
        return ((u+v)//2, (u-v)//2, self.slope*u)

    def contacts(self, cue):
        home = self.home()
        samples = [field.trace(cue, self.site(p)) for p in home.tips]
        levels = [float(s.mean()) for s in samples]
        if abs(levels[0]-levels[1]) <= 1e-12:
            return samples, None
        _, moved = home.tick(dict(zip(home.tips, levels)))
        # One branch enters fresh territory. Extend its axis through the soma.
        tip, = set(moved.tips) - set(home.tips)
        far = self.site(tip)
        return samples, (field.flip(far), far)


def develop(solos):
    """Only labelled phase-zero x, y and nuisance solos enter selection."""
    if len(solos) != 3:
        raise ValueError("Supply the x, y and nuisance calibration windows")
    _, build = clock.receiver()
    limit = max(abs(v) for p in build["sites"] for v in p)
    trials = []
    for r, slope, sign in product(range(1, limit+1), (-1, 0, 1), (-1, 1)):
        mount = Mount(r, slope, sign)
        pairs = [mount.contacts(s)[1] for s in solos[:2]]
        if None in pairs:
            trials.append(dict(gene=asdict(mount), rejected="no turn"))
            continue
        response = [[field.read(s, *pair) for s in solos] for pair in pairs]
        ref = response[0][0]
        leak = max(abs(row[j]) for i, row in enumerate(response)
                   for j in range(3) if j != i)
        useful = min(abs(response[i][i]) for i in range(2))
        trials.append(dict(gene=asdict(mount), useful=useful, leakage=leak,
                           reference=[ref.real, ref.imag], pairs=pairs))
    viable = [t for t in trials if t.get("useful", 0) > 1e-12]
    if not viable:
        raise ValueError("No mount responds to both calibration sources")
    # Treat roundoff-scale residuals as ties. Prefer a larger useful signal.
    best = min(viable, key=lambda t: (round(t["leakage"]/t["useful"], 10), -t["useful"]))
    return dict(version=1, ring=build, trials=trials, winner=best)


class Reader:
    """Two four-frame windows per request. No labels or expected answers."""
    def __init__(self, record, cut=False):
        program, build = clock.receiver()
        if record["version"] != 1 or json.dumps(build, sort_keys=True) != json.dumps(
                record["ring"], sort_keys=True):
            raise ValueError("Incompatible clock growth record")
        winner = record["winner"]
        self.mount = Mount(**winner["gene"])
        self.ref = complex(*winner["reference"])
        if (winner not in record["trials"] or self.mount.radius not in (1, 2)
                or self.mount.slope not in (-1, 0, 1) or self.mount.polarity not in (-1, 1)
                or not isfinite(abs(self.ref)) or abs(self.ref) <= 1e-12):
            raise ValueError("Invalid mount or calibration")
        self.lap = clock.start_ring(program, cut)

    def ask(self, cue, data, *, intervention=None):
        samples, chosen = self.mount.contacts(cue)
        self.lap(*samples)
        pair = intervention(chosen) if intervention else chosen
        if pair is None:
            self.lap([0]*4, [0]*4)
            return chosen, 0j, None
        a, b = pair
        z = self.lap(field.trace(data, a), field.trace(data, b) if b else [0]*4)
        return chosen, z, field.decode(z, self.ref)
