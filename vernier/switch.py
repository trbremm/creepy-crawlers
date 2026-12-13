"""Change the beat of a running vernier ring: does it keep its one packet?

The gene's entries (d mod p, d mod q) are replaced at an arbitrary tick.  Exhaustive
over old beat, new beat and switch tick.  Compare L141 (a folded ring loses or
doubles its packet unless the contact moves while the docking cell holds it).

    python -m vernier.switch
"""
import json
import pathlib

OUT = pathlib.Path(__file__).parent / "results"


def run(p, q, d0, d1, t_switch, ticks):
    A = [0] * p; B = [0] * q
    A[0] = B[0] = 1                       # index = ticks still to go before the head
    d = d0
    events, ok = [], True
    for t in range(ticks):
        if t == t_switch:
            d = d1
        if A[0] and B[0]:
            events.append(t)
            A[0] = B[0] = 0
            A[d % p] = 1                  # entry 0 = stay on the ring for a full lap
            B[d % q] = 1
        # advance one tick toward the head; a head packet laps
        A = [A[(i + 1) % p] for i in range(p)]
        B = [B[(i + 1) % q] for i in range(q)]
        ok &= sum(A) == 1 and sum(B) == 1
    return events, ok


if __name__ == "__main__":
    rows = []
    for p, q in [(3, 4), (4, 5), (5, 6), (5, 7)]:
        n = p * q
        cases = kept = right = 0
        for d0 in range(1, n + 1):
            for d1 in range(1, n + 1):
                for ts in range(1, 2 * d0 + 1):
                    ev, ok = run(p, q, d0, d1, ts, 2 * d0 + 3 * d1 + 2)
                    last_old = ((ts - 1) // d0 + 1) * d0     # first event at or after the switch
                    T = 2 * d0 + 3 * d1 + 2
                    want = list(range(0, last_old + 1, d0)) + list(range(last_old + d1, T, d1))
                    cases += 1; kept += ok; right += ev == want
        rows.append(dict(p=p, q=q, cases=cases, one_packet_per_ring=kept, schedule_as_predicted=right))
        print(rows[-1], flush=True)
    (OUT / "switch.json").write_text(json.dumps(rows, indent=1))
