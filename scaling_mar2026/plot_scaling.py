#!/usr/bin/env python3
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, LogFormatter

def load_matom(path="matom_steps.txt"):
    data = np.loadtxt(path, comments="#")
    if data.ndim == 1:
        data = data[None, :]
    nodes = data[:, 0].astype(int)
    gpus  = data[:, 1].astype(int)
    matom = data[:, 2].astype(float)
    return nodes, gpus, matom

def load_wall(path="wall_time.txt"):
    data = np.genfromtxt(path, comments="#", dtype=None, encoding=None)
    if data.ndim == 0:
        data = np.array([data], dtype=data.dtype)

    nodes = data["f0"].astype(int)
    gpus  = data["f1"].astype(int)
    wall_hms = data["f2"]
    wall_s = data["f3"].astype(float)
    return nodes, gpus, wall_hms, wall_s

def sort_by_gpus(gpus, *arrays):
    idx = np.argsort(gpus)
    return (gpus[idx],) + tuple(a[idx] for a in arrays)

def setup_log_axis(ax):
    """Nice log ticks + grid on both axes."""
    ax.xaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 5)))
    ax.xaxis.set_major_formatter(LogFormatter(base=10, labelOnlyBase=False))
    ax.xaxis.set_minor_locator(LogLocator(base=10, subs=np.arange(1, 10) * 0.1))

    ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 5)))
    ax.yaxis.set_major_formatter(LogFormatter(base=10, labelOnlyBase=False))
    ax.yaxis.set_minor_locator(LogLocator(base=10, subs=np.arange(1, 10) * 0.1))

    ax.grid(True, which="major")
    ax.grid(True, which="minor", alpha=0.35)

def save_linear_and_loglog(filename, xdata, ydata):
    """Save current figure as linear and log-log (both axes log)."""
    # --- Linear ---
    plt.tight_layout()
    plt.savefig(filename, dpi=200)

    # --- Log-log ---
    xdata = np.asarray(xdata, dtype=float)
    ydata = np.asarray(ydata, dtype=float)

    if np.any(~np.isfinite(xdata)) or np.any(~np.isfinite(ydata)):
        print(f"Warning: non-finite values in {filename}; skipping log-log.")
        return
    if np.any(xdata <= 0) or np.any(ydata <= 0):
        print(f"Warning: non-positive values in {filename}; skipping log-log.")
        return

    ax = plt.gca()
    ax.set_xscale("log")
    ax.set_yscale("log")

    xmin, xmax = xdata.min(), xdata.max()
    ymin, ymax = ydata.min(), ydata.max()

    ax.set_xlim(10**np.floor(np.log10(xmin)),
                10**np.ceil(np.log10(xmax)))
    ax.set_ylim(10**np.floor(np.log10(ymin)),
                10**np.ceil(np.log10(ymax)))

    setup_log_axis(ax)

    plt.tight_layout()
    plt.savefig(filename.replace(".png", "_loglog.png"), dpi=200)

    # reset (in case)
    ax.set_xscale("linear")
    ax.set_yscale("linear")

def main():
    nodes_m, gpus_m, matom = load_matom("matom_steps.txt")
    nodes_w, gpus_w, wall_hms, wall_s = load_wall("wall_time.txt")

    # Sort by GPU count
    gpus_m, nodes_m, matom = sort_by_gpus(gpus_m, nodes_m, matom)
    gpus_w, nodes_w, wall_hms, wall_s = sort_by_gpus(gpus_w, nodes_w, wall_hms, wall_s)

    # ---------------------------
    # Throughput vs GPUs
    # ---------------------------
    plt.figure()
    plt.plot(gpus_m, matom, marker="o")
    plt.xlabel("Total GPUs")
    plt.ylabel("Matom-step/s")
    plt.grid(True)
    save_linear_and_loglog("matom_vs_gpus.png", gpus_m, matom)

    # ---------------------------
    # Wall time vs GPUs
    # ---------------------------
    plt.figure()
    plt.plot(gpus_w, wall_s, marker="o")
    plt.xlabel("Total GPUs")
    plt.ylabel("Total wall time (s)")
    plt.grid(True)
    save_linear_and_loglog("walltime_vs_gpus.png", gpus_w, wall_s)

    print("Generated:")
    print("  matom_vs_gpus.png / matom_vs_gpus_loglog.png")
    print("  walltime_vs_gpus.png / walltime_vs_gpus_loglog.png")

if __name__ == "__main__":
    main()
