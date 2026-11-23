"""Estimate bulk transverse momentum flux from matched late-time profiles."""
from pathlib import Path
import runpy
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from profiles import Profiles

for r in map(Path,sys.argv[1:]):
    p=Profiles(r)
    steps,us=p.matched(shear=True)
    late = steps >= steps[-1] - 4000
    # These times reproduce the samples used in each MD 1000-step averaging window.
    averaged_times = steps[late,None] - 100*np.arange(10)
    ids = np.searchsorted(p.lb_steps, averaged_times.ravel())
    np.testing.assert_array_equal(p.lb_steps[ids],averaged_times.ravel())
    lb=p.lb[ids]
    q=runpy.run_path(str(r/"parameters.py"))
    length = q["lbm_dx"]
    dt_lb = q["nmd"]*q["dt"]
    rho_factor = q["rho_md_ref"]/q["lbm_den"]
    nu=q["lbm_visc"]*length**2/dt_lb
    speed_factor=length/dt_lb
    print(r.name, f"nu_MD {nu:.8g}, dt_LB {dt_lb:.8g}, rho conversion {rho_factor:.8g}")
    for i in (0,2):
        inds=np.flatnonzero(p.solvers[i])[2:-2]
        density=np.mean(lb[:,inds,0])*rho_factor
        d=np.polyfit(p.x[inds],us[late].mean(axis=0)[inds],1)[0]
        viscous=-density*nu*d  # MD momentum flux from the fitted Newtonian gradient
        adv=np.mean(lb[:,inds,0]*lb[:,inds,1]*lb[:,inds,2])*rho_factor*speed_factor**2
        print(f"  LB side {i//2}: rho {density:.5f}, gradient {d:+.6f}, viscous {viscous:+.6f}, resolved advection {adv:+.6f}, sum {viscous+adv:+.6f}")
    flux=[]
    with (r/"md_shear_profile.out").open() as stream:
        rows=(line.split() for line in stream if line.strip() and not line.startswith("#"))
        for step,count,_ in rows:
            a=np.asarray([next(rows) for _ in range(int(count))],float)
            if int(step) in steps[late]:
                idx=np.flatnonzero(p.md)[2:-2]
                volume=((q["yhi"]-q["ylo"])*(q["zhi"]-q["zlo"])*q["profile_bin_width"])
                flux.append(-np.mean(a[idx,2]*a[idx,3])/volume)
    print(f"  MD bulk momentum flux estimated from stress-per-bead × averaged bead count / bin volume: {np.mean(flux):+.6f}")
