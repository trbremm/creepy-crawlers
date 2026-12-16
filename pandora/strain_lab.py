"""Isolated material experiment. Only measured travel and timestamps enter the tissue."""
import copy
import json
import sys
import numpy as np
from mendel.material import grow, write
from volumes.material import Tissue
from numpy.linalg import norm

SITE = np.array([.5,.25,1.35])
PROBE = np.array([.23,.17])


def reflected(board):
    other = copy.deepcopy(board)
    for x in other["geometry"]["xyz"]:
        x[1] *= -1
    for key in ("fa","fb","rd"):
        for v in other["part"]["weights"][key]:
            v[1] *= -1
    return other


def readout(t, frozen=False, side=1):
    t.couple(frozen)
    for _ in range(8):
        out = t.step(dict(travel=[0,0], probe=(PROBE*[1,side]).tolist()))
    return out["response"]


def test_shape(board, rest, reference, side=1):
    tissue = Tissue(board)
    tissue.implant(rest)
    shift = float(norm(tissue.matrix-tissue.base))
    before = tissue.xyz.copy()
    result = readout(tissue,side=side)
    return dict(response=result, change=float(norm(np.subtract(result,reference))),
                moved=float(norm(before-tissue.origin)), coupling=shift)


def expose(board, packets, side=1, release=True):
    t = Tissue(board)
    for row in packets:
        t.sample((np.array(row["increment"])*30*[1,side]).tolist(),row["dt"],release=release)
    return t


def trial(board, packets, reference, detail=False):
    live = expose(board,packets)
    out = dict(peak_after_input=float(live.c.max()), delays={})
    for delay in (.15, 5., .5, 1.) if detail else (.15, 5.):
        t = copy.deepcopy(live)
        t.relax(delay)
        pulse = t.pulse(SITE)
        probe = test_shape(board,t.rest,reference)
        out["delays"][str(delay)] = dict(**pulse,**probe)
        if delay == .15:
            kept = t.rest.tolist()
            t.relax(6)
            out["washout_residual"] = float(t.c.max())
            t.reset()
            out["washed_response"] = readout(t)
            t.reset()
            out["frozen_response"] = readout(t,True)
            out["rest"] = kept
            out["transfer_error"] = float(norm(np.subtract(out["washed_response"],probe["response"])))
    live.relax(6)
    live.reset()
    out["no_pulse"] = float(norm(np.subtract(readout(live),reference)))
    if detail:
        # Same pulse at the opposite site. No change in sensory drive.
        other = expose(board,packets)
        other.relax(.15)
        other.pulse(SITE*[-1,-1,1])
        out["opposite"] = test_shape(board,other.rest,reference)
        silent = expose(board,packets,release=False)
        silent.relax(.15)
        silent.pulse(SITE)
        out["no_transmitter"] = test_shape(board,silent.rest,reference)
        if out["no_transmitter"]["change"] > 1e-10:
            raise ValueError("Unexpected change without local release")
        # Resume before the delayed pulse, including the still active chemistry.
        original = expose(board,packets)
        resumed = Tissue(board)
        resumed.resume(json.loads(json.dumps(original.snapshot())))
        for tissue in (original,resumed):
            tissue.relax(.15)
            tissue.pulse(SITE)
            tissue.sample([0.,0.],.1)
        if json.dumps(original.snapshot()) != json.dumps(resumed.snapshot()):
            raise ValueError("Failed material restart")
        out["resumed"] = True
    early,late = (out["delays"][key]["change"] for key in ("0.15","5.0"))
    out["passed"] = bool(early > max(1e-6,10*late,10*out["no_pulse"])
                         and out["frozen_response"] == reference and out["transfer_error"] < 1e-8)
    return out


def seams(board, packets):
    # Move the seam between the local frame and the world. The very same
    # local tissue sees the same drive on straight, odd and even joins.
    rows = []
    straight = expose(board,packets)
    straight.relax(.15)
    straight.pulse(SITE)
    local = readout(straight)
    frame = board
    for count in range(3):
        side = (-1)**count
        t = expose(frame, packets,side)
        t.relax(.15)
        t.pulse(SITE*[1,side,1])
        delta = t.xyz-t.origin
        response = readout(t,side=side)
        if (norm(delta-(straight.xyz-straight.origin)*[1,side,1]) > 1e-10
                or norm(t.rest-straight.rest) > 1e-10 or norm(t.c-straight.c) > 1e-10
                or norm(response-np.array(local)*[1,side]) > 1e-10):
            raise ValueError("Incorrect seam orientation")
        rows.append(dict(rest=t.rest.tolist(), concentration=t.c.tolist(),
                         displacement=delta.tolist(),
                         response=response))
        frame = reflected(frame)
    # Independent spatial realization. Reflect the sampled tissue and BOTH
    # port bases, site, stimulus and probe. Run all forces again.
    mirrored = reflected(board)
    # Exchange actual interior point identities as well as spatial sides.
    # Transform all tensors on their point axes, then undo the permutation
    # on observed displacements, chemistry and bond indices.
    w = mirrored["part"]["weights"]
    order = np.arange(w["n"])
    order[straight.cells] = straight.cells[::-1]
    for key in ("fa","fb","rd","base","A","sl","isf"):
        w[key] = np.asarray(w[key])[order].tolist()
    for key in ("i","j"):
        w["W"][key] = order[w["W"][key]].tolist()
    for key in ("xyz","B","G","density"):
        mirrored["geometry"][key] = np.asarray(mirrored["geometry"][key])[order].tolist()
    t = expose(mirrored, packets, -1)
    t.relax(.15)
    t.pulse(SITE*[1,-1,1])
    restored = {tuple(sorted((order[i],order[j]))):r for i,j,r in zip(t.i,t.j,t.rest,strict=True)}
    actual = dict(displacement=(t.xyz-t.origin)[order].tolist(),
                  rest=[restored[i,j] for i,j in zip(straight.i,straight.j,strict=True)],
                  concentration=t.c[order].tolist(),response=readout(t,side=-1))
    errors = {k:float(norm(np.subtract(actual[k],rows[1][k]))) for k in actual}
    if max(errors.values()) > 1e-10 or rows[0] != rows[2] or norm(t.xyz-t.origin) < 1e-8:
        raise ValueError("Mirror failure")
    return dict(error=errors, joins=[r["response"] for r in rows],
                lateral_norm=float(norm((t.xyz-t.origin)[:,1])))


def run(records):
    results = []
    for seed in (1,2,3):
        dna = write(seed)
        board = grow(dna)
        fresh = Tissue(board)
        reference = readout(fresh)
        rows = [dict(id=r["id"],**trial(board,r["packets"],reference,k==0))
                for k,r in enumerate(records)]
        results.append(dict(genome=dna,reference=reference,export_error=fresh.error,
                            seams=seams(board,records[0]["packets"]),rows=rows))
    return results


if __name__ == "__main__":
    def offline(event, args):
        if (event in ("subprocess.Popen","os.system","socket.connect","socket.getaddrinfo")
                or event == "import" and str(args[0]).startswith(
                    ("pandora.hive","agent_shelf","spherov2","bleak"))):
            raise RuntimeError("External service in the material experiment")

    sys.addaudithook(offline)
    print(json.dumps(run(json.load(sys.stdin)),allow_nan=False))
