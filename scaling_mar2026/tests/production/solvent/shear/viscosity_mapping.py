"""Convert a periodic DPD viscosity and compare it at the coupled densities."""
from pathlib import Path
import json
import runpy
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from profiles import Profiles, md_rows

run, *summaries = map(Path, sys.argv[1:])
q = runpy.run_path(str(run / "parameters.py"))
calibration = sorted((json.loads(path.read_text())[0] for path in summaries),
                     key=lambda sample: sample["mu"]/sample["nu"])
reference = calibration[0]
data = Profiles(run)
steps, _ = data.matched(shear=True)
stop = int(steps[-1])
sample_steps = steps[(steps > stop-5000) & (steps <= stop)]
sample_lb = sample_steps[:, None] - 100*np.arange(10)
indices = np.searchsorted(data.lb_steps, sample_lb.ravel())
np.testing.assert_array_equal(data.lb_steps[indices], sample_lb.ravel())
lb = data.lb[indices, :, 0] * data.density_factor
left, right = (lb[:, np.flatnonzero(reg)[2:-2]].mean()
               for reg in (data.solvers[0], data.solvers[2]))
md_steps, _, md = md_rows(run / "nden_profile.out")
md_density = md[np.isin(md_steps,sample_steps)][:,np.flatnonzero(data.md)[2:-2],0].mean()
conversion = q["lbm_dx"]**2/q["lbm_dt_md"]
nu_lb = q["lbm_visc"]*conversion
print(run.name, "steps", sample_steps.tolist())
print(f"Measured reference DPD nu {reference['nu']:.7f}, LB nu {nu_lb:.7f} in MD units")
print(f"Reference matched lattice nu {reference['nu']/conversion:.8f}")
print(f"Bulk rho (LB, MD, LB) {left:.5f} {md_density:.5f} {right:.5f}")
print(f"Coupled LB dynamic viscosities {left*nu_lb:.6f} {right*nu_lb:.6f}")
rho = np.array([sample["mu"]/sample["nu"] for sample in calibration])
mu_points = np.array([sample["mu"] for sample in calibration])
near = np.argmin(abs(rho-md_density))
if abs(rho[near]-md_density) <= .001:
    mu = mu_points[near]
    print(f"Periodic MD dynamic viscosity at density {rho[near]:.5f}: "
          f"{mu:.6f} ± {calibration[near]['mu_block_se']:.6f} (block SE)")
elif rho[0] <= md_density <= rho[-1]:
    mu = np.interp(md_density,rho,mu_points)
    print(f"Interpolated periodic MD dynamic viscosity at coupled bulk density {mu:.6f}")
else:
    sys.exit("Coupled MD density lies outside the calibration points.")
mean_lb_density = .5*(left+right)
print(f"Estimated lattice viscosity for coupled dynamic match {mu/(mean_lb_density*conversion):.8f}")
print(f"Estimated LB/MD dynamic viscosity ratio {mean_lb_density*nu_lb/mu:.6f}")
