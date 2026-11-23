"""Compare late, time-aligned Couette gradients and shared-link traction."""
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


style()
fig, ax = plt.subplots(figsize=(7.3,4.6),layout="constrained")
complete_count = 0
reference_profiles = None
for folder in map(Path, sys.argv[1:-1]):
    print(folder.name)
    diagnostics(folder)
    complete = "Total wall time:" in (folder / "output.out").read_text()
    if not complete:
        print("Incomplete run")
        errors = (folder / "output.err").read_text().splitlines()
        for error in dict.fromkeys(line for line in errors if line.startswith("Exception:")):
            print(f"  {error}")
    flux = np.loadtxt(folder / "LBM_StreamedShearFlux.out")
    late = flux[flux[:,0] > max(flux[-1,0]-5000,0)]
    print(f"  last trace step {flux[-1,0]:.0f}; max streamed minus target "
          f"{np.max(abs(late[:,1:5]-late[:,5:9])):.4g}")
    profiles = Profiles(folder)
    steps, values = profiles.matched(shear=True)
    for first, last in ((12000,17000), (14000,19000), (19000,24000)):
        if steps[-1] < last:
            break
        window = values[(steps > first) & (steps <= last)]
        field = window.mean(axis=0)
        fits = []
        for region in profiles.solvers:
            bins = np.flatnonzero(region)[2:-2]
            fits.append(np.polyfit(profiles.x[bins], field[bins], 1))
        print(f"  {first}–{last} slopes", *(f"{fit[0]:+.6f}" for fit in fits))
    if not complete:
        continue
    if reference_profiles is None:
        reference_profiles = profiles
    else:
        np.testing.assert_array_equal(profiles.x,reference_profiles.x)
        np.testing.assert_array_equal(
            (profiles.left,profiles.right),(reference_profiles.left,reference_profiles.right))
    parameters = runpy.run_path(str(folder/"parameters.py"))
    color = CASE_COLORS[complete_count % len(CASE_COLORS)]
    complete_count += 1
    label = rf"$\gamma={parameters['gamma_dpd']:g}$, $\nu_{{LB}}={parameters['lbm_visc']:g}$"
    profile_band(ax,profiles,window,(color,)*3,label=label)
    jumps = [np.polyval(fits[i+1]-fits[i],cut)
             for i,cut in enumerate((profiles.left, profiles.right))]
    print("  fitted MD/LBM face jumps", *(f"{gap:+.6f}" for gap in jumps))
if sys.argv[-1] == "--report-only":
    sys.exit(0)
if not complete_count:
    raise RuntimeError("No completed shear runs")
mark_regions(ax,reference_profiles)
fig.suptitle("Couette flow · final 5,000 MD steps",fontsize=14)
ax.legend(title=BAND_LABEL,loc="lower left",frameon=False,fontsize=9,title_fontsize=9)
fig.savefig(sys.argv[-1])
