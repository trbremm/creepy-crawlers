"""Draw the actual jittered point clouds and the two comparison connections."""

import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Line3DCollection

from comparison_school import CLOUDS, HERE, PARTS, create_cloud, field


OUT = HERE.parent / "docs" / "volume"
WOOD, INK, EARTH = "#f5ead6", "#422819", "#af5832"
COLORS = ("#93642c", "#a5482c", "#607554")


def point_clouds():
    fig, axes = plt.subplots(2, 3, figsize=(12.2, 6.0), subplot_kw={"projection": "3d"}, facecolor=WOOD)
    models = [field.load(f"fsum_L1H3_s{seed}") for seed in PARTS]
    for i, density in enumerate((1, 0.5)):
        for ax, seed, part in zip(axes[i], PARTS, models, strict=True):
            cloud = create_cloud(part, density, CLOUDS[0])
            xyz = cloud.xyz[:, (2, 0, 1)].detach().numpy()
            weights = cloud.W.detach().numpy()
            groups = cloud.sl.numpy()
            ax.set_facecolor(WOOD)
            links = []
            for target in np.flatnonzero(groups == 1):
                candidates = np.flatnonzero((groups != 1) & (weights[target] != 0))
                strongest = candidates[np.argsort(-np.abs(weights[target, candidates]))[:2]]
                links.extend([xyz[[source, target]] for source in strongest])
            ax.add_collection3d(Line3DCollection(links, colors=INK, linewidths=0.4, alpha=0.22))
            for group, color in enumerate(COLORS):
                selected = xyz[groups == group]
                ax.scatter(*selected.T, s=22, color=color, edgecolor=INK, linewidth=0.35, depthshade=False)
            ax.view_init(elev=25, azim=-67)
            ax.set_xlim(0, 3)
            ax.set_ylim(-0.9, 0.9)
            ax.set_zlim(-0.9, 0.9)
            ax.set_box_aspect((3, 1.8, 1.8))
            ax.set_axis_off()
            ax.set_title(f"Seed {seed} · {density:g}× · {len(xyz)} points", color=INK, y=0.92, fontfamily="serif")
    fig.text(0.06, 0.94, "The comparison volume's sampled clouds", color=INK, fontsize=22, fontfamily="serif")
    fig.text(0.06, 0.891, "Two input field rings and the learned field adder between them", color=INK, fontsize=11)
    for x, color, label in zip((0.06, 0.318, 0.577), COLORS,
                               ("Left input field", "Frozen adder", "Right input field"), strict=True):
        fig.text(x, 0.051, "●", color=color, fontsize=12)
        fig.text(x + 0.025, 0.052, label, color=INK, fontsize=10)
    fig.text(0.788, 0.052, "Lines show strongest incoming links", color=INK, fontsize=8)
    fig.subplots_adjust(left=0.04, bottom=0.13, right=0.96, top=0.83, wspace=0.12, hspace=0.05)
    fig.savefig(OUT / "comparison-clouds.png", dpi=150, facecolor=WOOD)
    plt.close(fig)


def connection_diagram():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.3), facecolor=WOOD)
    for ax, title, paired in zip(axes, ("Split inputs", "Paired inputs"), (False, True), strict=True):
        ax.set(xlim=(0, 10), ylim=(0, 5))
        ax.axis("off")
        items = ((1.2, 4.1, "a"), (8.8, 4.1, "−b"))
        for x, y, label in items:
            ax.text(x, y, label, ha="center", color=INK, fontsize=16, fontfamily="serif")
        fields = ((2.5, 2.45), (7.5, 2.45))
        for (x, y), color in zip(fields, (COLORS[0], COLORS[2]), strict=True):
            ax.add_patch(plt.Circle((x, y), 0.32, fill=False, edgecolor=color, linewidth=2))
        if paired:
            for x, y, _ in items:
                ax.annotate("", (5, 3.45), (x, y - 0.24), arrowprops={"arrowstyle": "->", "color": INK})
            ax.text(5, 3.40, "a − b", ha="center", va="center", color=INK, fontsize=12,
                    bbox={"facecolor": WOOD, "edgecolor": EARTH, "boxstyle": "round,pad=0.14"})
            for x, y in fields:
                ax.annotate("", (x, y + 0.36), (5, 3.14), arrowprops={"arrowstyle": "->", "color": INK})
        else:
            for (x, y, _), (fx, fy) in zip(items, fields, strict=True):
                ax.annotate("", (fx, fy + 0.36), (x, y - 0.24), arrowprops={"arrowstyle": "->", "color": INK})
        ax.text(5, 1.02, "Frozen adder", ha="center", va="center", color=INK, fontsize=13,
                bbox={"facecolor": WOOD, "edgecolor": EARTH, "boxstyle": "round,pad=0.22"})
        for x, y in fields:
            ax.annotate("", (5, 1.34), (x, y - 0.35), arrowprops={"arrowstyle": "->", "color": INK})
        ax.text(5, 0.21, title, ha="center", color=INK, fontsize=16, fontfamily="serif")
    fig.subplots_adjust(left=0.04, bottom=0.09, right=0.96, top=0.95, wspace=0.16)
    fig.savefig(OUT / "comparison-sockets.png", dpi=150, facecolor=WOOD)
    plt.close(fig)


if __name__ == "__main__":
    point_clouds()
    connection_diagram()
