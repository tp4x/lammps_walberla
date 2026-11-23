"""Plot equal-duration Couette profiles and the evolution of their slope mismatch."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from profiles import Profiles, style
from plot_style import CASE_COLORS, REGION_COLORS, mark_regions, profile_band

CASES = [
    ("Nominal traction", HERE / "run-5478622-support-full"),
    ("Measured link traction", HERE / "run-5478665-link-gain-0.10"),
    ("Measured link, kick deducted",
     HERE.parents[2] / "shear_reservoir_budget_20261122/run-5478695-reservoir-0.10"),
    ("Kick and layer storage deducted",
     HERE.parents[2] / "shear_reservoir_budget_20261122/run-5478695-layer-0.10"),
]


def draw():
    style()
    fig = plt.figure(figsize=(10, 10), layout="constrained")
    grid = fig.add_gridspec(3, 2, height_ratios=[1, 1, .95])
    history = fig.add_subplot(grid[2, :])
    first = None
    for i, (label, path) in enumerate(CASES):
        data = Profiles(path)
        time, profiles = data.matched(shear=True)
        select = (time > 43000) & (time <= 48000)
        assert select.sum() == 5
        ax = fig.add_subplot(grid[i//2, i%2], sharey=first)
        if first is None:
            first = ax
        mark_regions(ax, data)
        profile_band(ax, data, profiles[select], REGION_COLORS)
        ax.set_title(label, pad=24, fontsize=13)
        if i%2:
            ax.set_ylabel("")
            ax.tick_params(labelleft=False)
        bins = [np.flatnonzero(mask)[2:-2] for mask in data.solvers]
        ends = np.arange(8000, 48001, 5000)
        gaps = []
        for end in ends:
            window = profiles[(time > end-5000) & (time <= end)]
            assert len(window) == 5
            avg = window.mean(axis=0)
            slopes = np.array([np.polyfit(data.x[b], avg[b], 1)[0] for b in bins])
            gaps.append(abs(slopes[[0, 2]]-slopes[1]).mean())
        history.plot(ends/1000, gaps, marker=("o", "s", "D", "^")[i], markersize=4,
                     color=CASE_COLORS[i], label=label)
    history.set(xlabel="End of 5,000-step averaging window (thousands of MD steps)",
                ylabel="Mean absolute slope gap", ylim=(0, None), xticks=ends/1000)
    history.grid(axis="y", color="#E4E7EC", linewidth=.65)
    history.legend(frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(.5, 1.02))
    fig.suptitle("Matched-viscosity Couette flow", fontweight="bold", fontsize=17)
    fig.supxlabel( "Profiles at steps 43,001–48,000. Shading shows ±1 sample SD across five matched profiles.",
               fontsize=10)
    fig.savefig(HERE / "shear_impulse_budget.png", bbox_inches="tight")


if __name__ == "__main__":
    draw()
