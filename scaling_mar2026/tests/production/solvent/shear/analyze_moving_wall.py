"""Check the scheduled boundary speed and plot staged Couette flow."""
import os
from pathlib import Path
import runpy
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from compare_alpha import load_case, window
from plot_style import REGION_COLORS, mark_regions, profile_band
from profiles import style, thermo

run = Path(sys.argv[1])
options = dict(line.split("=",1) for line in (run/"coupling_options.txt").read_text().splitlines())
os.environ.update(FLOW_MODE="shear", SHEAR_RATE_MD=options["SHEAR_RATE_MD"])
q = runpy.run_path(str(run/"parameters.py"))
start = int(options["MULTIXSCALE_SHEAR_START_MD"])
ramp = int(options["MULTIXSCALE_SHEAR_RAMP_MD"])
wall = np.loadtxt(run/"LBM_X_Profile.out", usecols=(0,1,6))
n = round((q["xhi"]-q["xlo"])/q["lbm_dx"])
left = wall[wall[:,1] == 0]
right = wall[wall[:,1] == n-1]
np.testing.assert_array_equal(left[:,0], right[:,0])
progress = np.clip((left[:,0]-start)/ramp, 0, 1) if ramp else left[:,0] >= start
target = q["shear_velocity_md"]*progress
conversion = q["lbm_dx"]/q["lbm_dt_md"]
error = max(abs(left[:,2]*conversion+target).max(), abs(right[:,2]*conversion-target).max())
assert error < 1e-5, error
print(f"{run.name}, measured wall speed error {error:.3e} MD units through step {int(left[-1,0])}")
t = thermo(run)
print("Last step, MD particles, central T, central pressure", t[-1,[0,1,8,9]])
print("Completed:", "Total wall time:" in (run/"output.out").read_text())
if t[-1,0] < 5000:
    sys.exit()
case = load_case(run.resolve())
last = int(case["steps"][-1])
print("Minimum monitored inner population", case["flux"][:,4].min())
for end in sorted(set((min(max(start,5000),last), min(start+ramp+5000,last),last))):
    _, row = window(case,end)
    print(end, "slopes LBM / MD / LBM", *row[:3], "mean gap",row[3],
          "jumps",*row[4:6],"pressure",row[9],"central T",row[11],
          "particle insertions/deletions per step", *row[-2:])
style()
fig, axes = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
for ax, end in zip(axes[0],(min(max(start,5000),last),last)):
    profiles, _ = window(case,end)
    mark_regions(ax,case["p"])
    profile_band(ax,case["p"],profiles,REGION_COLORS)
    ax.set_title(f"Steps {end-4999:,}–{end:,}, mean ± sample SD",pad=22)
axes[1,0].plot(t[:,0]/1000,t[:,9],color="#2457A7",label="Central MD")
axes[1,0].axhline(q["pressure_md_ref"],color=".4",ls="--",label="Periodic DPD reference")
axes[1,0].legend(frameon=False)
axes[1,0].set_ylabel("Pressure")
axes[1,1].plot(t[:,0]/1000,t[:,1],color="#B32638")
axes[1,1].set_ylabel("Total MD particles")
for ax in axes[1]:
    for boundary in (start,start+ramp):
        if boundary < last:
            ax.axvline(boundary/1000,color=".5",ls=":")
    ax.grid(axis="y",color="#E4E7EC")
    ax.set_xlabel("MD steps (thousands)")
fig.savefig(Path(sys.argv[2]))
