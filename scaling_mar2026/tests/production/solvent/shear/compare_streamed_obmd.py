"""Compare matched production Couette velocities and nominal OBMD loads."""
import runpy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from profiles import Profiles, diagnostics

for run in map(Path, sys.argv[1:]):
    print(run.name)
    options = (run / "coupling_options.txt").read_text().splitlines()
    streamed = "MULTIXSCALE_STREAMED_SHEAR_TRACTION=1" in options
    q = runpy.run_path(str(run / "parameters.py"))
    area = (q["yhi"] - q["ylo"]) * (q["zhi"] - q["zlo"])
    flux = np.loadtxt(run / "LBM_StreamedShearFlux.out")
    ledger = np.loadtxt(run / "OBMD_BufferImpulse.out")
    relax = np.loadtxt(run / "MD_LB_TangentialRelaxation.out")
    buffer_path = run / "OBMD_RelaxationForce.out"
    buffer_force = np.loadtxt(buffer_path) if buffer_path.exists() else None
    p = Profiles(run)
    time, vel = p.matched(shear=True)
    fits = [np.flatnonzero(mask)[2:-2] for mask in p.solvers]
    diagnostics(run)
    print("last streamed step",int(flux[-1,0]))
    for stop in sorted({12000, 19000, 24000, int(time[-1])}):
        if stop > min(time[-1], ledger[-1,0]):
            continue
        start = stop - 5000
        profile = vel[(time > start) & (time <= stop)].mean(axis=0)
        left, md, right = [np.polyfit(p.x[idx], profile[idx],1)[0] for idx in fits]
        gap = (abs(left-md) + abs(right-md))/2
        print(f"{start + 1}–{stop}: slopes {left:.6f} {md:.6f} {right:.6f}, gap {gap:.6f}")
        frames = flux[(flux[:,0] >= start) & (flux[:,0] < stop)]
        assert len(frames) == (stop - start)//q["nmd"]
        link, target = frames[:,1:3].mean(axis=0), frames[:,5:7].mean(axis=0)
        endpoints = ledger[np.isin(ledger[:,0], [start,stop])]
        applied = np.diff(endpoints[:,[14,17]],axis=0)[0]*[1,-1]/((stop-start)*q["dt"]*area)
        error = np.max(abs(applied - (link if streamed else target)))
        print("  L/R momentum flux: link", link, "reconstruction", target, "nominal OBMD", applied,
              f"max handoff error {error:.2e}")
        assert error < 5e-5
        tangential = relax[(relax[:,0] >= start) & (relax[:,0] < stop) & (relax[:,2] == 1)]
        sign = np.array([1, -1])
        denominator = (stop - start) * q["dt"] * area
        reaction = np.array([-r[:,8].sum() for r in (tangential[tangential[:,1] == k] for k in range(2))])
        if buffer_force is None:
            realized = [tangential[tangential[:,1] == k,9].sum() for k in range(2)]
        else:
            held = buffer_force[(buffer_force[:,0] > start) & (buffer_force[:,0] <= stop)]
            realized = [q["dt"] * held[held[:,1] == k,6].sum() for k in range(2)]
        np.testing.assert_allclose(realized, reaction, rtol=1e-8, atol=1e-8)
        print("  separate measured MD relaxation load", np.array(realized)*sign/denominator)
