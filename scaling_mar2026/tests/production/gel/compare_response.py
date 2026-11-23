"""Compare 24-unit gel volume and bond-virial response in common units."""
import csv
import sys
from pathlib import Path

import numpy as np
from render import COLORS, POSITION_LABEL, ROOT, VOLUME_LABEL, binned_stress, plt


output = Path(sys.argv[1])
output.mkdir(exist_ok=True,parents=True)
fig, (fractional, absolute) = plt.subplots(2,1,figsize=(8,5),sharex=True,layout="constrained")
fig_stress, stress_ax = plt.subplots(figsize=(7,3.5),layout="constrained")
cases = (
    (ROOT/"data", "Original, viscosity 300"),
    (ROOT/"data"/"damping150", "Original network, viscosity 150"),
    (ROOT/"data"/"denser_damping150", "Denser network, viscosity 150"),
)
for (directory, label), color in zip(cases,COLORS):
    with (directory/"gel_summary.csv").open() as stream:
        result = next(row for row in csv.DictReader(stream) if int(row["width"]) == 24)
    volume = np.genfromtxt(directory/"volume_width_24.csv",delimiter=",",names=True)
    cycle = volume["drive_cycles"]
    keep = cycle >= 7
    fractional.plot(cycle[keep],volume["volume_deviation_pct"][keep],label=label,color=color)
    absolute.plot(cycle[keep],volume["volume"][keep],color=color)
    with np.load(directory/"gel_width_24.npz") as sample:
        edges, harmonic = binned_stress(sample)
    x = (edges[:-1]+edges[1:])/2
    stress_ax.plot(x,abs(harmonic),marker=".",label=label,color=color)
    common_core = (x >= 114) & (x <= 127)
    assert np.isfinite(harmonic[common_core]).all()
    print(label)
    for name in ("volume_mean", "volume_amplitude_pct", "coherent_power", "coherent_se"):
        print(f"  {name} {float(result[name]):.6g}")
    print(f"  core axial bond virial harmonic RMS {np.sqrt(np.mean(abs(harmonic[common_core])**2)):.6g}")
fractional.legend(fontsize=8)
fractional.set(ylabel="Volume change (%)")
absolute.set(xlabel="Elapsed drive cycles",ylabel=VOLUME_LABEL,xlim=(7,16))
stress_ax.set(xlabel=POSITION_LABEL,ylabel="Bond virial harmonic per bead")
stress_ax.legend(fontsize=8)
fig.savefig(output/"gel_volume_comparison.png",dpi=180)
fig_stress.savefig(output/"gel_stress_amplitude_comparison.png",dpi=180)
