"""Compare measured piston and near-inlet velocities for two matched runs."""
import argparse
from pathlib import Path
import runpy

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("runs", nargs=2, type=Path, metavar="RUN")
args = parser.parse_args()
figure_dir = Path(__file__).resolve().parent/"figures"
figure_dir.mkdir(exist_ok=True)
plt.rcParams.update({"font.family":"serif", "font.serif":["cmr10", "STIXGeneral"],
                     "mathtext.fontset":"cm", "axes.formatter.use_mathtext":True, "axes.spines.top":True,
                     "axes.spines.right":True, "savefig.dpi":180})

piston_start, period, cycles, discard = 3840, 1280, 18, 6
fig, amplitude = plt.subplots(figsize=(6.5,3.6),layout="constrained")
for run, label, color in zip(args.runs, ("Original inlet","On-site velocity inlet"),
                            ("#B02D46","#2459A6")):
    p = runpy.run_path(str(run/"parameters.py"))
    stride = p["nmd"]
    start = piston_start + discard*period + stride
    end = piston_start + cycles*period
    records = []
    with (run/"LBM_X_Profile.out").open() as stream:
        for line in stream:
            fields = line.split()
            if len(fields) != 9 or not fields[0].isdigit():
                continue
            step, index = int(fields[0]), int(fields[1])
            if start <= step <= end and index < 12:
                records.append((step,*map(float,(fields[2],fields[5]))))
    rows = np.asarray(records).reshape(-1,12,3)
    steps = np.arange(start,end+stride,stride)
    np.testing.assert_array_equal(rows[:,0,0], steps)
    phase = 2*np.exp(-2j*np.pi*(steps-piston_start)/period)/len(steps)
    ux = phase@rows[:,:,2]*p["lbm_dx"]/p["lbm_dt_md"]
    x = rows[0,:,1]
    amplitude.plot(x,abs(ux),"o-",color=color,label=label,lw=1.8,ms=4)
    flux = np.loadtxt(run/"LBM_StreamedNormalFlux.out")
    face = np.loadtxt(run/"LBM_FaceReconstruction.out")
    if np.min(face[:,4]) <= 0:
        raise ValueError(f"Nonpositive monitored face population in {run}")
    print(f"{label}: velocity amplitudes at x=.5, 1.5, 2.5: {abs(ux[:3])}")
    print(f"  neighbor/plotted piston ratio {abs(ux[1])/abs(ux[0]):.6f}")
    print(f"  complex velocity difference |u[1]-u[0]| {abs(ux[1]-ux[0]):.6f}")
    print(f"  minimum interface PDF {face[:,4].min():.6f}; "
          f"maximum normal stress residual {abs(flux[:,3:5]-flux[:,5:7]).max():.3g}")
amplitude.set(xlabel=r"Axial position $x/\Delta x_{MD}$",ylabel=r"Axial velocity amplitude $|\hat{u}_x|$",title="Piston and first fluid cells")
amplitude.legend(frameon=False,fontsize=9)
fig.savefig(figure_dir/"solvent_inlet_ab.png")
