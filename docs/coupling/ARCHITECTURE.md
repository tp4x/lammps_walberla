# Coupling architecture and execution path

This summary is based on project instructions and source references recorded in `scaling_mar2026/tests/coupled_eq_from_dpd_50000_test/DIAGNOSIS.md` and `scaling_mar2026/COUPLING_PARAMETERS.md`. It is not a fresh line-by-line source audit.

## Main components

- `lammps/src/MDLBM/`: LAMMPS fixes for coupled WLBLMP and an uncoupled LBM reference. `fix_wlblmp.cpp` owns coupling-side setup, stress handling, boundary driving and bridge calls. A prior diagnosis cites its stress transfer near line 993; the exact location may move.
- `lammps/src/OBMD/`: open-boundary MD particle insertion/deletion and buffer forcing. `fix_obmd.cpp` applies buffer forces (prior note near line 684) and computes buffer occupancy (near line 627).
- `lammps/src/walberla_bridge/`: C++ bridge to waLBerla, including `src/lattice_boltzmann/LBWalberlaImpl.hpp`. This host code supplies density and momentum targets to reconstruction (prior note near line 1813).
- `lammps/src/walberla_bridge/src/lattice_boltzmann/generated_kernels/PdfReconstructionSweepDoublePrecision.cpp`: generated reconstruction kernel. Protected generated code; do not edit absent explicit authorization.
- `scaling_mar2026/main/parameters.py`, `input.py`, `box.yaml`, `generate_data.py`: Python-driven physical parameters, LAMMPS input, geometry and initial data. Generated case folders contain snapshots, so editing `main/` does not update existing cases.

## Data flow (high level)

1. LAMMPS advances DPD/MD and OBMD maintains open-boundary buffers by insertion/deletion and boundary forcing.
2. MD-side stress is sampled in slabs. The coupling converts stress/units and combines it with LBM-side stress at the hybrid interfaces.
3. The bridge advances waLBerla LBM and applies interface populations/velocity controls. In the intended flux scheme, common stresses should be evaluated independently, averaged in consistent units, then imposed on both domains; selected LBM moments are constrained/reconstructed at the face.
4. LBM stress is passed back to OBMD as buffer forces. Update ordering, signs, normalization and conservation across this loop require explicit verification.

## Important unresolved implementation points

- Ordinary face reconstruction was reported to solve five incoming populations using moment rows 4, 7, 8, 16, 17. Host density/momentum targets are passed but rows 0–3 are not part of that solve. This is a code-path observation from the cited earlier diagnosis, not proof that every boundary path has the same defect. Mathematical consequence and correction are documented in [PHYSICS](PHYSICS.md).
- Current interface treatment reportedly replaces MD isotropic stress with measured LB isotropic stress before blending; the 50/50 blend and higher-moment closure are modelling/algorithm choices. Confirm exact active path before changing.
- `parameters.py` reportedly incorporates alpha in target `nbuf`; OBMD applies alpha again. Verify current parameter generation and C++ path before treating this as cause.
- Needed trace: define the time index at which MD stress, LB stress, populations and insertion/deletion impulses are sampled and applied; test conservation across each operation and across MPI decompositions.


See [2026-11-17 source audit](SOURCE_AUDIT_20261117.md) for exact initialization mismatch, corrected alpha interpretation, moment closure and stress-time hypotheses, sound-speed derivation, and jobs 5447601/5447604/5447603. These supersede prior speculation that occupancy feedback directly deletes over-target particles.

See [host optimization and enlarged tests](HOST_OPTIMIZATION_20261117.md): local-only LB profiles, fused MD sampling, unchanged kernels, regression5448154, benchmarks5448160–5448175, enlarged equilibration5448157/5448156, and gated24-case scaling5448207–5448230.

## Host loop optimizations

The active profile functions are `FixWLBLMP::output_lbm_x_profile()` (`fix_wlblmp.cpp:1000`) and `FixWlblmpNoCoup::output_lbm_x_profile()` (`fix_wlblmp_nocoup.cpp:1008`); both call bridge `LBWalberlaImpl::get_local_x_profile()` (`LBWalberlaImpl.hpp:1065`) to visit owned cells once. Coupled MD stress and both slab samples are fused into one particle pass/reduction. `FixObmdMerged::pre_exchange()`, `reg_force()` and `reg_force_perp()` no longer perform unused diagnostic mass/count/max-force/test-force reductions. Details and test results: `HOST_OPTIMIZATION_20261117.md`, `HOST_OPTIMIZATION_V2_20261117.md`, `HOST_OPTIMIZATION_V3_20261117.md`. Generated D3Q19 moment kernel remains unchanged; it already accumulates its19 moments per cell in one sweep.

The optional OBMD keyword `shear_regions yes` distributes nominal tangential forces over region3/region4. The default distributes those forces over the full region1/region2 buffers. The total requested load is weighted by eligible particle mass. Empty support is counted as a skipped load in the validation. The normal force and separate relaxation routing retain their existing regions. See scaling_mar2026/tests/shear_force_support_20261122.

In shear, `MULTIXSCALE_STREAMED_SHEAR_TRACTION=1` forwards the measured LB link impulse. The additional opt-in `MULTIXSCALE_STREAMED_SHEAR_BUDGET=reservoir` accounts for the direct particle kick before the next OBMD force application. The alternative `layer` includes the reconstructed plane's momentum in the LB inventory. Both require direct tangential relaxation and periodic transverse faces. The trace ShearBudget.out gives each component and signed impulse in MD units.

For the opt-in pressure-ended Couette test, `FixWLBLMP::integrate_lb` converts a staged MD tangential stress into lattice units. The CPU bridge captures the five outgoing populations at each outer x end after collision and reconstructs the five missing incoming populations after streaming. The requested EOS pressure fixes the density, while the incoming-minus-outgoing tangential impulse fixes the exterior xy momentum flux. The internal MD–LBM reconstruction and stock OBMD controller are retained. See scaling_mar2026/tests/shear_pressure_traction_20261123.
