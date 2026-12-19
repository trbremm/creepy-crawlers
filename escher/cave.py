"""Generate the cave's transparent wall paintings with the Argiope artists."""
import argparse
import json
from pathlib import Path

from bodygen import davinci
from escher import illustrate, ink

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/timeline/art.js"

# Same permanent numbers as the dated stops. The final field controls the
# number of orbiting motifs, or the bearing of a single partner in degrees.
SCENES = {
    0: ("ship", "compare", "debris", "A travelling pattern breaks into scattered cells."),
    1: ("crawler", "exchange", "bug", "Two segmented walkers bend into different gaits."),
    2: ("cell", "approach", "shell", "A solitary dot finds a body on many legs."),
    3: ("bug", "approach", "gate", "A walker approaches the opening in a barrier."),
    4: ("octopus", "orient", "forecast", "A dotted line reaches ahead of the arm.", 318),
    5: ("leaf", "orbit", "cell", "A leaf surrounded by the cells it feeds.", 9),
    6: ("shell", "orient", "leaf", "A plated bug turns toward food.", 330),
    7: ("twist", "orbit", "cell", "Two strands cross inside a loop of cells.", 16),
    8: ("octopus", "compare", "curl", "A curling arm beside the octopus that grew it."),
    9: ("spider", "approach", "web", "A spider aims for a gap in its web."),
    10: ("hopper", "exchange", "waves", "A leg sends a signal and waits for a reply."),
    11: ("sphere", "compare", "echo", "Two copies of the rolling ball repeat a route."),
    12: ("octopus", "approach", "fish", "An arm reaches toward a passing fish."),
    13: ("hopper", "orbit", "cell", "A clock of ten cells surrounds a grasshopper.", 10),
    14: ("straight", "compare", "twist", "Straight threads and two crossings end on the same side."),
    15: ("sphere", "orient", "lamp", "A ball rolls out of a lamp’s shadow.", 202),
    16: ("sphere", "connect", "dent", "A spring joins the ball to a lasting bend in the tissue."),
    17: ("patch", "exchange", "swap", "Two neighbours change places around the central cell."),
    18: ("bug", "orient", "question", "A walker faces a familiar clue again.", 324),
    19: ("book", "orbit", "node", "An open notebook sits inside a chain of connected studies.", 12),
}


def patch(pattern, cols=3):
    center = (len(pattern)//cols-1)/2
    return ''.join(ink.ball((i % cols - (cols-1)/2)*17, (i//cols-center)*17, 7,
                            ink.RED if c == 'r' else ink.PALE) if c != '.' else
                   ink.dot((i % cols - (cols-1)/2)*17, (i//cols-center)*17)
                   for i, c in enumerate(pattern))


def strands(cross):
    marks = []
    for sign, color in [(1, ink.RED), (-1, ink.PALE)]:
        y = 16*sign
        curve = f'M-43 {y} C-20 {y} -22 {-y} 0 {-y} S20 {y} 43 {y}' if cross else f'M-43 {y}H43'
        marks.extend([ink.path(curve, 8), ink.path(curve, 4, stroke=color),
                      ink.ball(-43, y, 5, color), ink.ball(43, y, 5, color)])
    return ''.join(marks)


def curl():
    return (ink.path("M-43 29C-18 17-44-35 9-35S47 29 15 24Q-7 22 3 3Q13-6 19 6", 12)
            + ink.path("M-43 29C-18 17-44-35 9-35S47 29 15 24Q-7 22 3 3Q13-6 19 6",
                       8, stroke=ink.RED)
            + ''.join(ink.ball(x, y, 3, ink.PALE) for x, y in
                      [(-33,22),(-28,10),(-27,-3),(-22,-17),(-13,-28),(1,-34),(16,-35),
                       (31,-30),(40,-19),(41,-6),(38,8),(29,19),(16,24),(4,20)]))


PENS = {
    "ship": lambda: patch(".r..rr....r...rrrrr.", 5),
    "debris": lambda: patch("r..p..r....p..r...p.", 5),
    "crawler": lambda: ink.bug(bend=True),
    "gate": lambda: ink.tube("M-30-37H18V-14M18 7V38H-30", 6)+ink.ball(35,-5,6,ink.RED),
    "forecast": lambda: ''.join(ink.oval(x,y,r,fill="none") for x,y,r in
                               [(-30,20,3),(-18,10,5),(-3,0,7),(20,-7,11)])+ink.dot(20,-7,4),
    "leaf": lambda: ink.path("M-32 19Q-42-32 39-35Q35 33-32 19Z",2,ink.HIDE)
                    + ink.shade(0,0,24,16)
                    + ink.path("M-44 34L31-28M-18 12L-17-10M-4 1L16 4M10-11L10-24",2),
    "twist": lambda: strands(True),
    "straight": lambda: strands(False),
    "curl": curl,
    "echo": lambda: ink.sphere()+ink.path("M-41 38Q0 24 41 38",2,stroke=ink.RED),
    "dent": lambda: ''.join(ink.path(f"M-43 {y}q23-7 32 7t24 0q9-14 30-7", 2,
                                     stroke=ink.RED if not y else ink.INK)
                            for y in range(-30,31,10)),
    "patch": lambda: patch("r.prpr.p."),
    "swap": lambda: patch("p.rrpr.p."),
    "question": lambda: ink.path("M-21-19C-21-48 38-41 16-10Q0 0 0 13",8,stroke=ink.RED)
                        + ink.ball(0,31,6),
    "node": lambda: ink.ball(0,0,25,ink.PALE)+ink.eye(0,0,12),
}


def generate():
    data = {}
    for key, (subject, relation, partner, alt, *setting) in SCENES.items():
        initial = {}
        if setting:
            initial["cells" if relation == "orbit" else "dial"] = setting[0]
        plan = davinci.plan(dict(initial=initial, graphics=dict(
            subject=subject, relation=relation, partner=partner)))
        svg = illustrate.render(plan, alt, paper=False, pens=PENS)
        data[key] = dict(alt=alt, svg=svg)
    return ("// Generated by python -m escher.cave with DaVinci and Escher.\n"
            "const cavePlates = " + json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = generate()
    if args.check:
        if OUT.read_text(encoding="utf8") != output:
            raise SystemExit("Stale paintings. Run python -m escher.cave")
    else:
        OUT.write_text(output, encoding="utf8", newline="\n")
    print(f"{len(SCENES)} cave illustrations")
