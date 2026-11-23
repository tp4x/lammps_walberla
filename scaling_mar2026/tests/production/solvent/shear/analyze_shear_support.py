"""Compare traction support at fixed viscosity, wall drive and seed."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from profiles import Profiles, diagnostics, md_rows, style
from plot_style import REGION_COLORS, mark_regions, profile_band


def analyze(run, ax):
    print(run.name)
    p = Profiles(run)
    steps, vel = p.matched(shear=True)
    diagnostics(run)
    flux = np.loadtxt(run/"LBM_StreamedShearFlux.out")
    cut_bins = [np.flatnonzero(r)[2:-2] for r in p.solvers]
    density_time, _, density = md_rows(run/"nden_profile.out")
    tstress, x, stress = md_rows(run/"md_total_xy.out")
    np.testing.assert_allclose(x,p.x)
    force = np.loadtxt(run/"OBMD_TangentialForce.out")
    print("  max applied minus requested OBMD force",np.max(abs(force[:,2:4]-force[:,4:6])))
    print("  last trace step",int(flux[-1,0]))
    print("  completion", "Total wall time:" in (run/"output.out").read_text())
    warnings = (run/"output.out").read_text().splitlines()
    for side in ("leftshear","rightshear"):
        print(f"  empty support skips {side}",sum("perpendicular force skipped" in line and line.endswith(side) for line in warnings))
    for message in dict.fromkeys((run/"output.err").read_text().splitlines()):
        if message.startswith("Exception:"):
            print(" ",message)
    for end in (12000,19000,24000,38000,43000,48000):
        if end > steps[-1]:
            break
        begin = end-5000
        win = vel[(steps>begin)&(steps<=end)]
        slopes = np.array([np.polyfit(p.x[idx],win.mean(axis=0)[idx],1)[0] for idx in cut_bins])
        # OBMD holds the preceding LB update over the next ten MD steps.
        history = flux[(flux[:,0]>=begin)&(flux[:,0]<end)]
        md_flux = -stress[(tstress>begin)&(tstress<=end)][:,cut_bins[1],0].mean()/400
        held = force[(force[:,0]>begin)&(force[:,0]<=end)]
        applied_xy = [sign*held[held[:,1]==side,4].sum()/((end-begin)*400)
                      for side,sign in enumerate((1,-1))]
        rho = density[(density_time>begin)&(density_time<=end)][:,cut_bins[1],0].mean()
        values = [*slopes,max(abs(slopes[[0,2]]-slopes[1])),md_flux,
                  *history[:,1:3].mean(axis=0),*history[:,5:7].mean(axis=0),*applied_xy,rho]
        print(f"  {begin+1}–{end}"," ".join(f"{v:+.5f}" for v in values))
    # Use the final five matched profiles in each panel.
    end = steps[-1]
    win = vel[(steps>end-5000)&(steps<=end)]
    mark_regions(ax,p)
    if len(win)>=2:
        profile_band(ax,p,win,REGION_COLORS)
    ax.set_title(f"{run.name.split('-support-')[-1]} · steps {end-4999:,}–{end:,}",pad=22)


style()
runs = list(map(Path,sys.argv[2:]))
fig, axes = plt.subplots((len(runs)+1)//2,2,figsize=(10,3.3*((len(runs)+1)//2)),layout="constrained",squeeze=False)
print("Window columns: left, MD and right slopes; maximum absolute slope gap; MD bulk xy flux; streamed LB left/right; nominal target left/right; realized OBMD load left/right; MD core density")
for run,ax in zip(runs,axes.flat):
    analyze(run,ax)
for ax in list(axes.flat)[len(runs):]:
    ax.set_visible(False)
fig.savefig(sys.argv[1])
