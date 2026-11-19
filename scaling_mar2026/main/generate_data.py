#!/usr/bin/env python3

"""Write dpd.data for LAMMPS using parameters.py and box.yaml.

Run ``python3 generate_data.py`` before ``python3 input.py``.
Particles start uniformly distributed within the MD region, at number density
rho and with unit mass in Lennard-Jones units.
"""

from pathlib import Path
from random import Random

import parameters as p


def write_data(data_file=None, seed=12345):
    """Generate an atomic-style data file; seed allows reproducible positions."""
    path = Path(p.data_file if data_file is None else data_file)
    rng = Random(seed)
    with path.open("w", encoding="utf-8") as output:
        output.write(
            "DPD water\n\n"
            f"{p.NDPD} atoms\n"
            "1 atom types\n\n"
            f"{p.xlo:.17g} {p.xhi:.17g} xlo xhi\n"
            f"{p.ylo:.17g} {p.yhi:.17g} ylo yhi\n"
            f"{p.zlo:.17g} {p.zhi:.17g} zlo zhi\n\n"
            "Masses\n\n"
            "1 1.0\n\n"
            "Atoms # atomic\n\n"
        )
        for atom_id in range(1, p.NDPD + 1):
            x = p.xlo_md + rng.random() * (p.xhi_md - p.xlo_md)
            y = p.ylo + rng.random() * (p.yhi - p.ylo)
            z = p.zlo + rng.random() * (p.zhi - p.zlo)
            output.write(f"{atom_id} 1 {x:.17g} {y:.17g} {z:.17g}\n")
    return path


if __name__ == "__main__":
    print(f"file {write_data()} is written")
