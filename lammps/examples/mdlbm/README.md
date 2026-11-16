# OBMD–LBM Coupling Example

This example demonstrates the coupled LAMMPS–waLBerla MD–LBM setup for a shear-driven case.

## Files

- input.py: generates the LAMMPS input file
- run.sh: launches the simulation
- postprocessing/: optional case-specific analysis scripts, when present

## Main generated outputs

- LBM_X_Profile.out
- velocity_profile.out
- nden_profile.out
- vtk_out/velocity
- vtk_out/density

Generated outputs are not committed to the repository.

## MPI profiling

Run `./run.sh <run_name> <shear|US|EQ>` to profile the simulation with mpiP.
The MPI callsite report is written to `runs/<run_name>/mpip-results/`, and
the combined console output is in `runs/<run_name>/debug.out`. The script uses
the prebuilt mpiP library at `~/test_vtune/.mpip-build/libmpiP.so`; set
`MPIP_LIB=/path/to/libmpiP.so` to use another mpiP build.

For coupled runs, `fix wlblmp` accepts the optional `vtk yes|no` keyword.
It defaults to `yes`. To omit VTK files during profiling, run
`VTK_OUTPUT=no ./run.sh <run_name> <shear|US|EQ>`; `input.py` adds `vtk no`
to the generated fix command.
