# Production test inputs

Use the [CPU build and MPI instructions](../../scaling/equilibrium_example/README.md).
The launcher needs Bash, Python 3 and PyYAML. Gel network generation also
uses NumPy and SciPy. Set LAMMPS_BIN to an absolute path and load the build's
runtime environment. Each run creates a new directory and generates its own
initial particle state.

```bash
# From scaling_mar2026/tests/production, on a compute node or in an allocation
MPI_RANKS=1 bash portable-run.sh equilibrium eq-run
MPI_RANKS=1 bash portable-run.sh shear shear-run
MPI_RANKS=1 bash portable-run.sh ultrasound ultrasound-run
MPI_RANKS=1 GEL_WIDTH=12 bash portable-run.sh gel gel-run
MPI_RANKS=1 bash portable-run.sh obmd obmd-run
```

Inside Slurm the launcher uses SLURM_NTASKS. Run the script once so it can
launch MPI itself. RUN_STEPS overrides the main integration length. Ultrasound
and gel start the acoustic drive after a stationary stage. Shear starts the
wall ramp at MD step 12,000 and reaches full drive at 16,000. Gel width 0 runs
the solvent control.

These reproductions use regenerated seeds and a site-selected executable.
Inspect each run's logs, coupling options, inputs and checksums before
comparing with historical results.
