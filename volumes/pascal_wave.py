"""Compare the frozen switch over the full late response against 19 factors."""
from math import fsum

from .check_pascal_tail import verify
from .pascal_natural import run
from .pascal_tail import main, read


def compare(ref, test):
    verify(ref)
    verify(test)
    scale = max(ref["mass"])
    distances = []
    flips = []
    for i, (x, y) in enumerate(zip(ref["signed"], test["signed"], strict=True)):
        if x*y <= 0 and abs(x) > .05*scale:
            flips.append(i)
        sites = [v["traces"][s][i] for v in (ref, test) for s in ("positive", "negative")]
        distances.append(fsum(abs((a-b)-(c-d))/2 for a,b,c,d in zip(*sites, strict=True))/scale)
    peaks = {}
    for key, ticks in (("full", range(385)), ("late", range(96, 257))):
        a, b = [max(ticks, key=v["mass"].__getitem__) for v in (ref, test)]
        peaks[key] = [a, b, test["mass"][b]/ref["mass"][a]-1]
    return dict(peaks=peaks, flips=flips, distances=distances)


def experiment(window):
    if window != 384:
        raise ValueError("Use --window 384 to match the saved reference")
    reference = read("natural384_")
    result = run(window, "switch")
    for key, test in result.items():
        ref = reference[key]
        if test["incoming"] != ref["incoming"] or test["quiet"] != ref["quiet"]:
            raise ValueError("Boundary mismatch")
        stats = compare(ref, test)
        test["comparison"] = stats
        dist = stats["distances"]
        print(key, stats["peaks"], stats["flips"], max(dist), dist.index(max(dist)))
    return result


if __name__ == "__main__":
    main(experiment)
