"""Static and animated views of the standalone OBMD equilibrium suite."""
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

PALETTE = {605: "#25638a", 1050: "#c45335", 1450: "#317c68"}
REFERENCE_PRESSURE = 90.35768100990099
REFERENCE_DENSITY = 4
DT = 0.007362930506239301


def plot_density(ax):
    for lo, hi in [(25, 30), (130, 135)]:
        ax.axvspan(lo, hi, color="#dce6ee", zorder=0)
    ax.axhline(REFERENCE_DENSITY, color=".45", lw=.8, ls=":")
    ax.set(xlim=(24, 136), xlabel="Axial position", ylabel="Number density")


def static_figure(data, output, discard_fraction=0.5):
    with mpl.rc_context({"font.family": "DejaVu Sans", "font.size": 10.5}):
        fig, axes = plt.subplots(2, 2, figsize=(10, 6.5), layout="constrained")
        density_ax, number_ax, pressure_ax, temp_ax = axes.flat
        x = data["x"]
        plot_density(density_ax)
        for target in data["targets"]:
            thermo = data[f"thermo_{target}"]
            profile = data[f"profile_{target}"]
            steps = data[f"step_{target}"]
            color = PALETTE[target]
            style = ":" if target == 1050 else "-"
            late = steps >= discard_fraction * steps[-1]
            density_ax.plot(x, profile[late].mean(axis=0), color=color, ls=style, label=f"{target:g}")
            number_ax.plot(thermo[:, 1], thermo[:, 3] / 10_000, color=color, ls=style)
            pressure_ax.plot(thermo[:, 1], thermo[:, 5], color=color, ls=style)
            temp_ax.plot(thermo[:, 1], thermo[:, 4], color=color, ls=style)
        density_ax.legend(title="Buffer occupancy target", fontsize=8.5, ncol=3)
        density_ax.set_title("Mean axial density after equilibration", loc="left")
        for ax, reference, ylabel in [
            (number_ax, REFERENCE_DENSITY, "Core number density"),
            (pressure_ax, REFERENCE_PRESSURE, "Core pressure"),
            (temp_ax, 0.1, "Core temperature"),
        ]:
            ax.axhline(reference, color=".45", lw=.8, ls=":")
            ax.set(xlabel="Simulation time", ylabel=ylabel)
        fig.suptitle("Open-boundary DPD equilibrium")
        fig.savefig(output, dpi=170)
        plt.close(fig)


def animation(data, output, target=1450):
    x = data["x"]
    profile = data[f"profile_{target}"]
    steps = data[f"step_{target}"]
    ledger = data[f"ledger_{target}"]
    fig, (density_ax, ledger_ax) = plt.subplots(2, 1, figsize=(7.5, 5), dpi=105,
                                                layout="constrained")
    colors = ["#25638a", "#c45335"]
    frames = []
    sample_indices = np.unique(np.linspace(0, len(steps)-1, 38, dtype=int))
    upper_density = max(5.1, np.quantile(profile[:,25:135], .999))
    for index in sample_indices:
        density_ax.clear()
        ledger_ax.clear()
        plot_density(density_ax)
        hi = index+1
        lo = max(0, hi-5)
        density_ax.plot(x, profile[lo:hi].mean(axis=0), lw=1.45, color=colors[0])
        density_ax.set_ylim(-.1, upper_density)
        density_ax.set_title(f"Open-boundary density · target {target:,}, step {steps[index]:,}")
        for col, label, color in zip((5, 6), ("Inserted", "Deleted"), colors):
            keep = ledger[:, 0] <= steps[index]
            ledger_ax.plot(np.r_[0, ledger[keep, 0] * DT],
                           np.r_[0, ledger[keep, col]], marker=".", ls="--" if col == 6 else "-", label=label, color=color)
        ledger_ax.axvline(steps[index]*DT, color=".55", lw=.8, ls=":")
        ledger_ax.set(xlim=(0, steps[-1]*DT), ylim=(0, 1.1*max(1, ledger[:,5:7].max())),
                      xlabel="Simulation time", ylabel="Particles exchanged")
        ledger_ax.legend(loc="upper left", fontsize=8)
        fig.canvas.draw()
        frames.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:,:,:3]).quantize(colors=96))
    frames[0].save(output,save_all=True,append_images=frames[1:],duration=125,loop=0,optimize=True)
    plt.close(fig)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    with np.load(root / "obmd_equilibrium_data.npz") as data:
        static_figure(data, root / "obmd_equilibrium.png")
        animation(data, root / "obmd_density_equilibration.gif")
