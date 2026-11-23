"""Compare a viscosity scan with the reference at matched times."""
import argparse
import runpy
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from profiles import Profiles, diagnostics, style
from plot_style import BAND_LABEL, CASE_COLORS, mark_regions, profile_band


def slopes(data, window):
    profile = window.mean(axis=0)
    indices = [np.flatnonzero(region)[2:-2] for region in data.solvers]
    return [np.polyfit(data.x[region],profile[region],1)[0] for region in indices]


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("figure",type=Path)
parser.add_argument("runs",type=Path,nargs="+")
parser.add_argument("--title",default="Low-viscosity shear")
args = parser.parse_args()
if len(args.runs) > len(CASE_COLORS):
    parser.error(f"Select at most {len(CASE_COLORS)} cases for the comparison plot")
cases = []
for directory in args.runs:
    print(directory)
    deck = runpy.run_path(str(directory/"parameters.py"))
    nu = deck["lbm_visc"]
    print(f"  lattice viscosity {nu:g}; relaxation time {deck['lbm_tau']:.3f}")
    diagnostics(directory)
    flux = np.loadtxt(directory/"LBM_StreamedShearFlux.out",ndmin=2)
    complete = "Total wall time:" in (directory/"output.out").read_text()
    print(f"  complete {complete}; last traced update {flux[-1,0]:.0f}")
    messages = (directory/"output.err").read_text().splitlines()
    for message in dict.fromkeys(line for line in messages if line.startswith(("Exception:","ERROR"))):
        print(f"  {message}")
    data = Profiles(directory)
    steps, values = data.matched(shear=True)
    cases.append((nu,data,steps,values))
    for last in (5000,10000,15000,20000,24000):
        if steps[-1] >= last:
            window = values[(steps>last-5000)&(steps<=last)]
            print(f"  steps {last-4999}–{last} slopes",
                  *(f"{s:+.6f}" for s in slopes(data,window)))

last = min(steps[-1] for _,_,steps,_ in cases)
first = max(0,last-5000)
print(f"Common window: steps {first+1}–{last}")
style()
fig, ax = plt.subplots(figsize=(7.4,4.6),layout="constrained")
for (nu,data,steps,values),color in zip(cases,CASE_COLORS):
    window = values[(steps>first)&(steps<=last)]
    left, md, right = slopes(data,window)
    gap = (abs(left-md)+abs(right-md))/2
    print(f"  viscosity {nu:g}, {len(window)} profiles; slopes "
          f"{left:+.6f} {md:+.6f} {right:+.6f}; mean gap {gap:.6f}")
    if len(window) >= 2:
        profile_band(ax,data,window,(color,)*3,label=rf"$\nu_{{LB}}={nu:g}$")
if last >= 2000:
    mark_regions(ax,cases[0][1])
    fig.suptitle(f"{args.title} · steps {first+1:,}–{last:,}",fontsize=14)
    ax.legend(title=BAND_LABEL,loc="lower left",frameon=False,fontsize=9,title_fontsize=9)
    fig.savefig(args.figure)
