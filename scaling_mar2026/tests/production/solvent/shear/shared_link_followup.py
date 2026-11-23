"""Compare shared-link runs that sample MD and LBM at each coupling update."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from profiles import Profiles, diagnostics, md_rows, style
from plot_style import REGION_COLORS, mark_regions, profile_band


def compare(folder, ax):
    # The archive stores run parameters one directory above its raw outputs.
    parameters = folder/"parameters.py"
    if not parameters.is_file():
        parameters = folder.parent/"parameters.py"
    data = Profiles(folder,parameter_path=parameters)
    diagnostics(folder)
    md_steps, x, md_velocity = md_rows(folder/"velocity_profile.out")
    np.testing.assert_allclose(data.x,x)
    steps, md_index, lb_index = np.intersect1d(md_steps,data.lb_steps,return_indices=True)
    values = data.lb[lb_index,:,2]*data.velocity_factor
    values[:,data.md] = md_velocity[md_index,:,1][:,data.md]
    complete = "Total wall time:" in (folder/"output.out").read_text()
    print(f"  complete {complete}; last profile step {steps[-1]}")
    flux = np.loadtxt(folder/"LBM_StreamedShearFlux.out")
    residual = np.max(abs(flux[:,1:5]-flux[:,5:9]))
    print(f"  last traction step {flux[-1,0]:.0f}; max link residual {residual:.4g}")
    errors = (folder/"output.err").read_text().splitlines()
    for message in dict.fromkeys(line for line in errors if line.startswith("Exception:")):
        print(" ",message)

    bins = [np.flatnonzero(region)[2:-2] for region in data.solvers]
    for first,last in ((8000,10000),(10000,12000),(12000,14000),(16000,18000),(22000,24000)):
        if last > steps[-1]:
            break
        mean = values[(steps>first)&(steps<=last)].mean(axis=0)
        slopes = [np.polyfit(x[index],mean[index],1)[0] for index in bins]
        gap = np.mean(abs(np.array([slopes[0],slopes[2]])-slopes[1]))
        print(f"  steps {first+1}–{last} slopes",
              *(f"{s:+.6f}" for s in slopes),f"mean gap {gap:.6f}")

    last_block = steps[-1]//1000*1000
    recent = (steps>last_block-5000)&(steps<=last_block)
    chunk = 1000//data.step_stride
    if last_block >= 5000:
        assert recent.sum() == 5*chunk
        means = values[recent].reshape(5,chunk,len(x)).mean(axis=1)
        mark_regions(ax,data)
        profile_band(ax,data,means,REGION_COLORS)
        ax.text(.02,.04,f"Steps {last_block-4999:,}–{last_block:,} · ±1 sample SD",
                transform=ax.transAxes,color="#354052",fontsize=8)



style()
runs = [Path(path) for path in sys.argv[1:-1]]
fig, panels = plt.subplots(2,2,figsize=(10,7),layout="constrained")
titles = ("Archived reference · 12,000 steps", "Archived geometry · extended",
          "Production geometry · gain 0.20", "Production geometry · gain 0.10")
if len(runs) != len(titles):
    raise ValueError("Pass the validation archive, extension, production gain 0.20 and 0.10")
for folder, ax, title in zip(runs,panels.flat,titles):
    print(folder)
    compare(folder,ax)
    ax.set_title(title,fontsize=10,pad=20)
fig.savefig(sys.argv[-1])
