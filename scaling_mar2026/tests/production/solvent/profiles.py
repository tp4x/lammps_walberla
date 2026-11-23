"""Read coupled profile and thermo outputs and select physical solver domains."""
from pathlib import Path
import os
import runpy

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

COLORS = ("#27647b", "#b95f31", "#716298")
TEXT = "#263740"


def style():
    mpl.rcParams.update({
        "font.family": "serif", "font.serif": ["STIXGeneral"],
        "mathtext.fontset": "stix", "font.size": 11, "axes.spines.top": False,
        "axes.spines.right": False, "axes.labelcolor": TEXT,
        "xtick.color": TEXT, "ytick.color": TEXT, "text.color": TEXT,
        "axes.prop_cycle": mpl.cycler(color=COLORS), "savefig.dpi": 200,
    })


def simulation_path():
    override = os.environ.get("RESULTS_RUN")
    if override:
        return Path(override).resolve()
    folders = sorted(Path(".").glob("run-*"), reverse=True)
    for folder in folders:
        log = folder/"output.out"
        if log.is_file() and "Total wall time:" in log.read_text():
            return folder
    raise FileNotFoundError("No completed run. Set RESULTS_RUN to its directory.")


def md_rows(path):
    data, times = [], []
    with path.open() as stream:
        rows = (line.split() for line in stream if line.strip() and not line.startswith("#"))
        for step, count, _ in rows:
            block = [next(rows) for _ in range(int(count))]
            times.append(int(step))
            data.append(np.asarray(block, dtype=float))
    data = np.asarray(data)
    return np.asarray(times), data[0,:,1], data[:,:,3:]


class Profiles:
    def __init__(self, path, parameter_path=None):
        self.path = path
        p = runpy.run_path(str(parameter_path or path/"parameters.py"))
        self.dt = p["dt"]
        self.step_stride = p["nmd"]
        self.left = p["roi_xlo"]
        self.right = p["roi_xhi"]
        self.density_factor = p["rho_md_ref"]/p["lbm_den"]
        self.velocity_factor = p["lbm_dx"]/p["lbm_dt_md"]
        rows = np.loadtxt(path/"LBM_X_Profile.out", usecols=(0,2,3,4,5,6,7))
        lb_steps, nrows = np.unique(rows[:,0], return_counts=True)
        if not np.all(nrows == nrows[0]):
            raise ValueError("Incomplete LBM profile")
        self.lb_steps = lb_steps.astype(int)
        lb = rows.reshape(len(lb_steps), nrows[0], rows.shape[1])
        self.x = lb[0,:,1]
        self.lb = lb[:,:,3:]
        self.md = (self.left <= self.x) & (self.x < self.right)
        self.solvers = (self.x<self.left, self.md, self.x>=self.right)

    def matched(self, density=False, shear=False):
        filename = "nden_profile.out" if density else "velocity_profile.out"
        steps, md_x, md_field = md_rows(self.path/filename)
        np.testing.assert_allclose(self.x, md_x)
        times = np.intersect1d(steps, self.lb_steps)
        if not len(times):
            raise ValueError("MD and LBM output have no aligned samples")
        i = np.searchsorted(steps,times)
        j = np.searchsorted(self.lb_steps,times)
        lb_col, md_col = (0,0) if density else ((2,1) if shear else (1,0))
        scale = self.density_factor if density else self.velocity_factor
        if shear:
            # The Couette MD deck averages every 100 steps for ten samples.
            average_steps = times[:,None] - 100*np.arange(10)
            keep = average_steps[:, -1] >= self.lb_steps[0]
            times, i = times[keep], i[keep]
            average_steps = average_steps[keep]
            idx = np.searchsorted(self.lb_steps,average_steps)
            np.testing.assert_array_equal(self.lb_steps[idx],average_steps)
            result = self.lb[idx,:,lb_col].mean(axis=1)*scale
        else:
            result = self.lb[j,:,lb_col]*scale
        result[:,self.md] = md_field[i,:,md_col][:,self.md]
        if not np.isfinite(result).all():
            raise ValueError("Nonfinite physical sample")
        return times, result

    def plot(self, ax, field, label=None, **kwargs):
        kw = dict(kwargs)
        kw.setdefault("color","C0")
        for i, segment in enumerate(self.solvers):
            ax.plot(self.x[segment], field[segment], label=label if i==0 else None, **kw)

    def mark_interfaces(self, ax):
        for bound in (self.left,self.right):
            ax.axvline(bound, color=".54", ls="--", lw=.8, zorder=0)


def thermo(path):
    rows = {}
    for line in (path/"output.out").read_text().splitlines():
        a = line.split()
        if len(a) == 10 and a[0].isdigit():
            rows[int(a[0])] = [float(z) for z in a]
    return np.array(list(rows.values()))


def diagnostics(path):
    a = np.loadtxt(path/"LBM_FaceReconstruction.out")
    if not np.isfinite(a).all():
        raise ValueError("Nonfinite interface diagnostic")
    therm = thermo(path)
    print(f"steps {therm[-1,0]:.0f}; MD atoms {therm[0,1]:.0f} → {therm[-1,1]:.0f}; "
          f"minimum monitor PDF {a[:,4].min():.6f}")
    print(f"final MD ROI kBT {therm[-1,8]:.5f}; pressure {therm[-1,9]:.5f}")
