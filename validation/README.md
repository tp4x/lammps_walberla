# Coupled equilibrium density check

Run from the repository root with Python 3, PyYAML, Open MPI, and a LAMMPS
executable built with DPD-BASIC, MOLECULE, OBMD, MDLBM and waLBerla.

```sh
python3 validation/equilibrium.py --lammps /path/to/lmp --work-dir /tmp/coupled-equilibrium
```

The script copies the canonical input generators into a new work directory and
runs an undriven 36 × 20 × 8 lattice with the coupled `wlblmp` fix on two ranks.
It averages the cell-count-weighted LBM density separately in each reservoir
over steps 1500–2000. Both means must fall within 1.00 ± 0.05 in lattice units.
The reference density is set by the canonical MD-to-LBM pressure mapping. The
tolerance allows startup and statistical variation in this short regression run.
A local x86 run with the archived equilibrium scaling executable measured
1.000905 on the left and 1.018906 on the right, using 11 profiles per side.

GitHub Actions uses the EESSI action and the repository EasyBuild recipe to
install coupled LAMMPS on Ubuntu 24.04 x86-64 and Arm64. The build disables the
LAMMPS unit tests, and CI runs this density check after installation. The enabling commit triggers both jobs on
push. Later runs can be started with the workflow's manual dispatch.
