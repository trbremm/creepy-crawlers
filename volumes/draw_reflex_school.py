"""Draw the actual sites and the frozen local interfaces of the two reflex schools."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


OUT = Path(__file__).resolve().parents[1] / "docs" / "memory" / "reflex-topology.png"
WOOD, INK, RUST, GREEN = "#f5ead6", "#422819", "#a5482c", "#607554"


def box(ax, x, y, label, color=INK, width=1.65):
    ax.add_patch(FancyBboxPatch((x - width / 2, y - 0.3), width, 0.6,
                               boxstyle="round,pad=0.06", edgecolor=color, facecolor=WOOD, linewidth=1.5))
    ax.text(x, y, label, ha="center", va="center", fontsize=11, color=color)


def arrow(ax, a, b, color=INK, bend=0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", color=color, mutation_scale=11,
                                 connectionstyle=f"arc3,rad={bend}", linewidth=1.25))


def main():
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 6), facecolor=WOOD)
    for ax in axes:
        ax.set(xlim=(0, 10.5), ylim=(0, 3.2))
        ax.axis("off")
    joint, schooled = axes
    joint.text(0.35, 2.85, "Joint recurrent training", color=INK, fontsize=18, fontfamily="serif")
    for x, label in ((2, "Stimulus site"), (5.25, "Motor site"), (8.5, "Relief site")):
        box(joint, x, 1.65, label, RUST)
        joint.text(x, 1.04, "24 state coordinates", ha="center", color=INK, fontsize=9)
    for a, b in ((2.93, 4.32), (6.18, 7.57)):
        arrow(joint, (a, 1.74), (b, 1.74))
        arrow(joint, (b, 1.55), (a, 1.55))
    joint.text(0.35, 0.35, "The same recurrent cell ran at all three sites. It stayed quiet in silence and often oscillated on feedback.",
               color=INK, fontsize=10)

    schooled.text(0.35, 2.92, "Separately schooled reflex", color=INK, fontsize=18, fontfamily="serif")
    names = [(1.15, "Arming"), (3.15, "Charge / sign"), (5.5, "Completion"),
             (7.7, "Retry / dispatch"), (9.6, "Motor")]
    for x, label in names:
        box(schooled, x, 1.56, label, GREEN if label == "Completion" else INK, width=1.57 if x == 9.6 else 1.7)
    for (a, _), (b, _) in zip(names[:-1], names[1:], strict=True):
        arrow(schooled, (a + 0.9, 1.56), (b - 0.9, 1.56))
    schooled.text(5.5, 2.56, "Actuator acceptance", ha="center", color=GREEN, fontsize=10)
    arrow(schooled, (5.5, 2.34), (5.5, 1.93), GREEN)
    schooled.text(1.15, 2.26, "Stimulus + relief", ha="center", color=INK, fontsize=9)
    arrow(schooled, (1.15, 2.13), (1.15, 1.93))
    schooled.text(3.15, 0.98, "Signed stimulus and relief", ha="center", color=INK, fontsize=8)
    schooled.text(7.7, 0.98, "Delayed relief", ha="center", color=INK, fontsize=8)
    schooled.text(0.35, 0.38, "Four local roles own their state. The independent acceptance socket removes repeats in the tested single requests.",
                  color=INK, fontsize=10)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.04, hspace=0.06)
    fig.savefig(OUT, dpi=150, facecolor=WOOD)
    plt.close(fig)


if __name__ == "__main__":
    main()
