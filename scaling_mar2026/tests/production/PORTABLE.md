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

To block population exchange between the two physical LBM reservoirs and
the virtual LBM under the particle core, use the rebuilt CPU double-precision
solver and enable the option explicitly. For example, from this directory:

```bash
MULTIXSCALE_ISOLATE_VIRTUAL_CORE=1 bash portable-run.sh ultrasound ultrasound-isolated
```

The default is the original connected lattice. With isolation, the LBM
contribution to the normal stress is sampled on a link wholly inside each
physical reservoir. The one-cell moment reconstruction and particle stress
sampling retain their existing positions. The launcher records the flag in
`coupling_options.txt` and checks the solver activation message in
`lammps.out`. The option supports the periodic-transverse coupled equilibrium
and acoustic paths, including the solvent and gel acoustic inputs.

Inside Slurm the launcher uses SLURM_NTASKS. Run the script once so it can
launch MPI itself. RUN_STEPS overrides the main integration length. Ultrasound
and gel start the acoustic drive after a stationary stage. Shear starts the
wall ramp at MD step 12,000 and reaches full drive at 16,000. Gel width 0 runs
the solvent control.

These reproductions use regenerated seeds and a site-selected executable.
Inspect each run's logs, coupling options, inputs and checksums before
comparing with historical results.
