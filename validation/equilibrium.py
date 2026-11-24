#!/usr/bin/env python3
"""Run a short coupled equilibrium density regression on two MPI ranks."""

import argparse
from collections import defaultdict
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

RANKS = 2
STEPS = 2000
SAMPLE_START = 1500
EXPECTED_DENSITY = 1.0
TOLERANCE = 0.05


def check_density(profile, interval):
    samples = defaultdict(dict)
    for line in profile.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        step, ix, _, count, rho, *_velocity, region = line.split()
        step, ix, count, rho = int(step), int(ix), int(count), float(rho)
        if not math.isfinite(rho) or rho <= 0.0 or count <= 0:
            raise ValueError(f"Invalid LBM profile row: {line}")
        if step < SAMPLE_START or region not in ("LBM_left", "LBM_right"):
            continue
        key = step, region
        if ix in samples[key]:
            raise ValueError(f"Duplicate LBM profile plane: {line}")
        samples[key][ix] = (count, rho)

    for region in ("LBM_left", "LBM_right"):
        means = []
        for step in range(SAMPLE_START, STEPS + 1, interval):
            planes = samples[step, region]
            if len(planes) != 11 or any(n != 160 for n, _ in planes.values()):
                raise ValueError(f"Incomplete {region} profile at step {step}")
            means.append(sum(n * rho for n, rho in planes.values())
                         / sum(n for n, _ in planes.values()))
        mean = math.fsum(means) / len(means)
        print(f"{region}: mean density {mean:.6f} over {len(means)} samples")
        if abs(mean - EXPECTED_DENSITY) > TOLERANCE:
            raise ValueError(f"{region} mean {mean:.6f} outside "
                             f"{EXPECTED_DENSITY} +/- {TOLERANCE}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lammps", default="lmp")
    parser.add_argument("--work-dir", required=True, type=Path)
    args = parser.parse_args()
    executable = shutil.which(args.lammps)
    if executable is None:
        parser.error(f"LAMMPS executable not found: {args.lammps}")

    work = args.work_dir.resolve()
    work.mkdir(parents=True, exist_ok=False)
    main_inputs = Path(__file__).resolve().parents[1] / "scaling_mar2026" / "main"
    for filename in ("parameters.py", "generate_data.py", "input.py"):
        shutil.copy2(main_inputs / filename, work)
    (work / "box.yaml").write_text(
        "simulation_box: {xlo: 0, xhi: 36, ylo: 0, yhi: 20, zlo: 0, zhi: 8}\n"
    )
    env = dict(os.environ, FLOW_MODE="EQ", COUPLING_MODE="coupled",
               SLURM_NTASKS=str(RANKS), OMP_NUM_THREADS="1")
    configure = (
        "import parameters as p, generate_data, input; "
        f"p.steps = {STEPS}; p.out_traj = {STEPS + 1}; "
        "generate_data.write_data(); input.write_in(); "
        "print(p.nmd)"
    )
    interval = int(subprocess.check_output(
        [sys.executable, "-c", configure], cwd=work, env=env, text=True
    ))
    with (work / "run.log").open("w") as log:
        result = subprocess.run(
            ["mpirun", "--oversubscribe", "-np", str(RANKS),
             str(Path(executable).resolve()), "-in", "in.simulation"],
            cwd=work, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=600,
        )
    if result.returncode:
        print((work / "run.log").read_text()[-6000:], file=sys.stderr)
        result.check_returncode()
    check_density(work / "LBM_X_Profile.out", interval)


if __name__ == "__main__":
    main()
