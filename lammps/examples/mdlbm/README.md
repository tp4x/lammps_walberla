# OBMD–LBM Coupling Example

This example demonstrates the coupled LAMMPS–waLBerla MD–LBM setup for a shear-driven case.

## Files

- input.py: generates the LAMMPS input file
- run.sh: launches the simulation
- postprocessing/plot_velocity_profile.py: plots MD–LBM velocity profile
- postprocessing/plot_density_profile.py: plots MD–LBM density profile
- postprocessing/nvelprof.py: helper script for MD velocity profile processing

## Main generated outputs

- LBM_X_Profile.out
- velocity_profile.out
- nden_profile.out
- vtk_out/velocity
- vtk_out/density

Generated outputs are not committed to the repository.
