"""Compare matched-time Couette slopes, face jumps and traction at each gain."""
from pathlib import Path
import runpy
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from profiles import Profiles, diagnostics


def face_jump(x, velocity, left, right, face):
    """Right limit minus left limit from three nearest bins on each side."""
    limits = [np.polyval(np.polyfit(x[side], velocity[side], 1), face)
              for side in (left[-3:], right[:3])]
    return limits[1] - limits[0]


def summarize(run):
    q = runpy.run_path(str(run / "parameters.py"))
    profile = Profiles(run)
    steps, profiles = profile.matched(shear=True)
    segments = [np.flatnonzero(mask) for mask in profile.solvers]
    flux = np.loadtxt(run / "LBM_StreamedShearFlux.out")
    impulse = np.loadtxt(run / "OBMD_BufferImpulse.out")
    relax_path = run / "MD_LB_TangentialRelaxation.out"
    options = (run / "coupling_options.txt").read_text().splitlines()
    relaxation = np.loadtxt(relax_path) if relax_path.exists() else None
    if relaxation is None:
        assert "MULTIXSCALE_TANGENTIAL_RELAXATION=0.0" in options
    area = (q["yhi"]-q["ylo"])*(q["zhi"]-q["zlo"])
    print(run.name)
    diagnostics(run)
    print("last streamed step",int(flux[-1,0]))
    print("stop slope_L slope_MD slope_R mean_abs_gap face_jump_L face_jump_R "
          "link_L link_R relax_L relax_R max_nominal_load_error")
    for stop in sorted({12000, 19000, 24000, 32000, 40000, 43000, 48000, int(steps[-1])}):
        if stop > steps[-1] or stop < 6000:
            continue
        start = stop - 5000
        window = profiles[(steps > start) & (steps <= stop)]
        assert len(window) == 5
        mean = window.mean(axis=0)
        slopes = [np.polyfit(profile.x[s[2:-2]], mean[s[2:-2]], 1)[0] for s in segments]
        gap = (abs(slopes[0]-slopes[1]) + abs(slopes[2]-slopes[1]))/2
        jumps = [face_jump(profile.x, mean, left, right, face) for left, right, face
                 in zip(segments, segments[1:], (profile.left, profile.right))]
        traced = flux[(flux[:,0] >= start) & (flux[:,0] < stop)]
        assert len(traced) == (stop-start)//q["nmd"]
        link = traced[:,1:3].mean(axis=0)
        signed_scale = np.array([1,-1]) / (area * q["dt"] * (stop-start))
        endpoints = impulse[np.isin(impulse[:,0], (start,stop))]
        obmd_load = (endpoints[1,[14,17]] - endpoints[0,[14,17]])*signed_scale
        error = np.max(abs(link - obmd_load))
        assert error < 5e-5
        aux = np.zeros(2)
        if relaxation is not None:
            y = relaxation[(relaxation[:,0] >= start) & (relaxation[:,0] < stop) & (relaxation[:,2] == 1)]
            for side in range(2):
                impulses = y[y[:,1] == side]
                assert len(impulses) == len(traced)
                np.testing.assert_allclose(impulses[:,9], -impulses[:,8], atol=1e-8)
                aux[side] = impulses[:,9].sum() * signed_scale[side]
        print(stop, *(f"{v:+.6f}" for v in (*slopes, gap, *jumps, *link, *aux)), f"{error:.2e}")


if __name__ == "__main__":
    for directory in map(Path, sys.argv[1:]):
        summarize(directory)
