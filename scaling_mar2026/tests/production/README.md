# Production simulation suite

Build the CPU MPI executable and use the [portable launcher instructions](PORTABLE.md)
to run any case in a fresh directory. The launcher stages the input files,
prepares the particle state and records the executable and input checksums.

| Folder | Simulation and outputs |
| --- | --- |
| `solvent/equilibrium` | Coupled baseline and instructions for strong-scaling studies on other box sizes |
| `solvent/shear` | Coupled transverse shear driven by opposing wall velocities |
| `solvent/ultrasound` | Coupled ultrasound with an extrapolation outlet, full-box density and phase-averaged axial velocity |
| `gel` | Fixed-box gel thickness series and solvent control, with volume and absorption analysis |
| `obmd` | Standalone DPD/OBMD equilibrium and instructions for diagnosing the OBMD implementation |

## Analysis notebooks

- [Coupled equilibrium](solvent/equilibrium/analysis.ipynb)
- [Coupled shear](solvent/shear/analysis.ipynb)
- [Coupled ultrasound](solvent/ultrasound/analysis.ipynb)
- [Gel volume and power](gel/gel_figures.ipynb)
- [Standalone DPD–OBMD](obmd/obmd_equilibrium.ipynb)

Open each notebook from its case directory with the corresponding simulation
outputs available.
