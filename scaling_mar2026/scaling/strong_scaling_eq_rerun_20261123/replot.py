"""Render the combined strong-scaling figure from the archived timing CSVs."""
import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent
SYSTEMS = ("small", "medium", "largest")
PLATFORMS = (
    ("EuroHPC Karolina (x86)", "scaling.csv", "#205598"),
    ("EuroHPC Deucalion (arm)", "scaling_arm.csv", "#AB431C"),
)
MODES = (("coupled", "-", "o", "Coupled"), ("nocoup", "--", "s", "Uncoupled"))


def read_timings(filename):
    timings = {}
    boxes = {}
    with (ROOT / filename).open(newline="") as stream:
        for row in csv.DictReader(stream):
            size, mode = row["size"], row["mode"]
            box = tuple(json.loads(row["box"]))
            rank, seconds = int(row["ranks"]), float(row["seconds"])
            if (int(row["timed"]) != 5000 or rank <= 0 or seconds <= 0
                    or not math.isfinite(seconds) or boxes.setdefault(size, box) != box):
                raise ValueError(f"Inconsistent timing data in {filename}: {row}")
            series = timings.setdefault((size, mode), {})
            if rank in series:
                raise ValueError(f"Duplicate timing in {filename}: {size}, {mode}, {rank}")
            series[rank] = seconds
    return timings, boxes


def main():
    datasets = [read_timings(filename) for _, filename, _ in PLATFORMS]
    boxes = datasets[0][1]
    if any(dimensions != boxes for _, dimensions in datasets):
        raise ValueError("Box dimensions disagree across platforms")
    ranks = sorted({rank for timings, _ in datasets for series in timings.values()
                    for rank in series})

    karolina, deucalion = (timings for timings, _ in datasets)
    ratios = [
        seconds / karolina[case][rank]
        for case, series in deucalion.items()
        for rank, seconds in series.items()
        if rank in karolina.get(case, {})
    ]
    # Fit log(T_arm) = log(T_x86) + log(factor), weighting matched cases equally.
    factor = math.exp(sum(map(math.log, ratios)) / len(ratios))
    print(f"Karolina speedup: {factor:.3f}x over {len(ratios)} matched cases "
          f"(range {min(ratios):.3f}x to {max(ratios):.3f}x)")

    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["cmr10"],
        "mathtext.fontset": "cm",
        "axes.formatter.use_mathtext": True,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "axes.edgecolor": "#9BA9B5",
        "text.color": "#203141",
        "axes.labelcolor": "#203141",
        "xtick.color": "#203141",
        "ytick.color": "#203141",
        "font.size": 12,
        "pdf.fonttype": 42,
    })
    fig, axes = plt.subplots(1, 3, figsize=(12.4, 4.6), sharex=True, sharey=True)
    for ax, size in zip(axes, SYSTEMS):
        dimensions = r" \times ".join(rf"{length}\,u_l" for length in boxes[size])
        ax.set_title(rf"${dimensions}$", pad=10)
        for (_, _, color), (timings, _) in zip(PLATFORMS, datasets):
            for mode, line, marker, _ in MODES:
                points = sorted(timings[size, mode].items())
                ax.loglog(*zip(*points), linestyle=line, marker=marker, color=color,
                          linewidth=1.6, markersize=4.5,
                          markerfacecolor=color if mode == "coupled" else "white")
        ax.set_xticks(ranks, labels=[str(rank) for rank in ranks])
        ax.tick_params(axis="x", which="minor", bottom=False)
        ax.set_xlabel("MPI ranks")
    axes[0].set_ylabel("Runtime for 5,000 MD steps (s)")

    handles = [Line2D([], [], color=color, linewidth=2.2, label=label)
               for label, _, color in PLATFORMS]
    handles.extend(Line2D([], [], color="#203141", linestyle=line, marker=marker,
                          markerfacecolor="#203141" if mode == "coupled" else "white",
                          label=label)
                   for mode, line, marker, label in MODES)
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.07),
               ncol=4, frameon=False)
    fig.text(0.5, 0.035, rf"Karolina speedup: ${factor:.2f}\times$",
             ha="center", fontsize=11)
    fig.tight_layout(rect=(0, 0.16, 1, 1), w_pad=1.1)
    for extension in ("pdf", "png"):
        fig.savefig(ROOT / f"scaling.{extension}", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
