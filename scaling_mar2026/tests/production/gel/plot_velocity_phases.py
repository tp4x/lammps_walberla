"""Plot synchronized axial-velocity phase averages for gel and solvent."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("data", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["cmr10", "STIXGeneral"],
    "mathtext.fontset": "cm", "axes.formatter.use_mathtext": True,
    "axes.unicode_minus": False, "font.size": 11, "axes.linewidth": .75,
})
gel = np.load(args.data/"gel_width_24.npz")
solvent = np.load(args.data/"solvent.npz")
x = gel["profile_x"]
np.testing.assert_array_equal(x, solvent["profile_x"])
u_gel, u_solvent = gel["u_phase"], solvent["u_phase"]
assert u_gel.shape == u_solvent.shape
n = len(u_gel)
boundaries = np.r_[x[0]-.5, gel["roi_bounds"], x[-1]+.5]
position = gel["movie_positions"][:,:,0]
gel_span = np.percentile(position, (0, 100))
extent = 1.4*max(abs(u_gel).max(),abs(u_solvent).max())

fig, axes = plt.subplots(2, 2, figsize=(9, 6.1), sharex=True, sharey=True,
                         layout="constrained")
for ax, j in zip(axes.flat, (0, n//4, n//2, 3*n//4)):
    ax.axvspan(*gel_span, color="#EBE5F2", zorder=0)
    ax.axhline(0, color="#ADB6C0", lw=.6)
    for cut in boundaries[1:-1]:
        ax.axvline(cut, color="#8895A5", lw=.7, ls="--")
    for label, lo, hi in zip(("LBM", "MD", "LBM"),boundaries,boundaries[1:]):
        ax.text((lo+hi)/2, .94, label, transform=ax.get_xaxis_transform(), va="top",
                ha="center", fontsize=9,
                bbox=dict(boxstyle="round,pad=.23",fc="white",ec="#C8D1DC",lw=.6))
    for label, values, color, linestyle in (
        ("Solvent control", u_solvent, "#285A9C", "--"),
        ("Gel", u_gel, "#B02D46", "-"),
    ):
        for i, (lo, hi) in enumerate(zip(boundaries,boundaries[1:])):
            region = (x>=lo)&(x<hi)
            ax.plot(x[region],values[j,region],color=color,ls=linestyle,lw=1.65,
                    label=label if i==0 else None)
    ax.set(xlim=boundaries[[0,-1]], ylim=(-extent,extent),
           title=rf"$\phi/(2\pi)={j/n:.2f}$")
    for spine in ax.spines.values():
        spine.set_color("#536275")
handles, labels = axes.flat[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="outside lower center", ncol=2, frameon=False)
for ax in axes[-1]:
    ax.set_xlabel(r"Axial position $x/\Delta x_{MD}$")
fig.supylabel(r"Axial velocity $u_x$")
fig.suptitle(r"Axial velocity through the gel, $\phi/(2\pi)=1$ is one full cycle",
             fontsize=13)
args.output.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(args.output,dpi=220)
