"""Collect portable plotting data from completed standalone OBMD runs."""
import argparse
from pathlib import Path

import numpy as np

TARGETS = (605, 1050, 1450)


def read_profile(path):
    steps, profiles = [], []
    with path.open() as stream:
        rows = (line.split() for line in stream if line.strip() and not line.startswith("#"))
        for step, count, _ in rows:
            data = np.asarray([next(rows) for _ in range(int(count))], float)
            steps.append(int(step))
            profiles.append(data[:, 3])
    return data[:, 1], np.asarray(steps), np.asarray(profiles)


def read_thermo(path):
    rows = {}
    active = False
    with path.open() as stream:
        for line in stream:
            fields = line.split()
            if fields[:2] == ["Step", "Time"]:
                active = True
            elif active and len(fields) == 6 and fields[0].isdigit():
                rows[int(fields[0])] = list(map(float, fields))
            else:
                active = False
    if not rows:
        raise ValueError(f"No thermo samples in {path}")
    return np.asarray(list(rows.values()))


def collect(root, job):
    result = {"targets": np.asarray(TARGETS)}
    for target in TARGETS:
        case = root / f"target-{target}-{job}"
        thermo = read_thermo(case / "output.out")
        if "Total wall time" not in (case / "output.out").read_text():
            raise ValueError(f"Incomplete run {case}")
        x, step, profile = read_profile(case / "axial_profile.out")
        ledger = np.loadtxt(case / "MD_Mass.out", ndmin=2)
        result[f"thermo_{target}"] = thermo
        result[f"profile_{target}"] = profile
        result[f"step_{target}"] = step
        result[f"ledger_{target}"] = ledger
        result["x"] = x
        thermo_idx = np.searchsorted(thermo[:, 0], ledger[:, 0])
        np.testing.assert_array_equal(thermo[thermo_idx, 0], ledger[:, 0])
        np.testing.assert_array_equal(thermo[thermo_idx, 2], ledger[:, 1])
        initial = thermo[0, 2]
        error = ledger[:, 2] - ledger[:, 5] + ledger[:, 6] - initial
        np.testing.assert_allclose(error, 0, atol=1e-10)
        late = thermo[:, 0] >= thermo[-1, 0] / 2
        late_profiles = profile[step >= thermo[-1, 0] / 2]
        core = (x >= 30) & (x < 130)
        print(f"{target}: final step {thermo[-1, 0]:.0f}, total particles "
              f"{initial:.0f} to {thermo[-1, 2]:.0f}, late core density "
              f"{late_profiles[:,core].mean():.5f}, pressure {thermo[late, 5].mean():.5f}, "
              f"temperature {thermo[late, 4].mean():.5f}, mass bookkeeping error "
              f"{np.abs(error).max():.3g}; insertions/deletions "
              f"{ledger[-1,5]:.0f}/{ledger[-1,6]:.0f} at step {ledger[-1,0]:.0f}")
    np.savez_compressed(root / "obmd_equilibrium_data.npz", **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job")
    args = parser.parse_args()
    collect(Path(__file__).resolve().parent, args.job)
