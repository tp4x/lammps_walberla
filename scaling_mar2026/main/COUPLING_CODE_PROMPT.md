# Fresh conversation prompt for the MD–LBM coupling code

You are working in a research repository for flux-based coupling between
LAMMPS molecular dynamics (DPD) and waLBerla lattice Boltzmann. Read the
repository `AGENTS.md` and `PROJECT_STATE.md` first, then inspect only the
relevant documents under `docs/coupling/`. Treat `scaling_mar2026/main/` as
the canonical input setup. Never run a simulation in `main/`. Put tests in
dedicated directories under `scaling_mar2026/tests/`, and scaling campaigns
under `scaling_mar2026/scaling/`. Preserve raw evidence and executable
provenance. Do not modify `legacy/`, waLBerla itself, or generated kernels.

## Code map

- `lammps/src/MDLBM/fix_wlblmp.{h,cpp}` implements the coupled LAMMPS fix
  `wlblmp`. It parses continuum/interface/stress-sampling regions and flow
  parameters, owns the waLBerla bridge object, collects MD-side density,
  momentum and stress information, schedules coupling at the configured MD
  stride, exchanges interface flux/stress data, and drives the LBM update.
  Ultrasound can be switched on in-process with `fix_modify ...
  start_ultrasound`, which changes the fix from EQ to US mode at an LB update.
- `lammps/src/MDLBM/fix_wlblmp_nocoup.{h,cpp}` is the uncoupled reference
  fix. It advances/hosts the LBM side while disabling the MD–LBM feedback
  path. Keep its geometry, timing and output comparable to coupled cases.
- `lammps/src/OBMD/fix_obmd.{h,cpp}` implements the open-boundary MD
  insertion/deletion and buffer feedback fix `obmd`. It controls particles
  in the MD reservoirs, uses pressure/stress and velocity feedback, and
  changes particle count at open boundaries. Account for transferred or
  removed mass and momentum when assessing conservation. The MDLBM input
  configures it with `fix ... obmd` and region arguments for buffers,
  sampling bins and interface slabs.
- `lammps/src/walberla_bridge/` is the LAMMPS-facing abstraction and
  implementation layer for waLBerla. The `include/walberla_bridge/`
  interfaces expose lattice operations to MDLBM. In particular,
  `lattice_boltzmann/LBWalberlaBase.hpp` defines the LB API and
  `src/lattice_boltzmann/LBWalberlaImpl.hpp` implements lattice state,
  collision/streaming integration, profile access, stress/moment extraction,
  boundary reconstruction and interface flux handling. Related momentum
  flux and stress helpers live in `src/lattice_boltzmann/`. The bridge also
  contains electrokinetics and shared lattice infrastructure. Do not modify
  generated kernels under `generated_kernels/` or the underlying waLBerla
  library without explicit authorization.

## Physics and review expectations

The intended method evaluates MD and LBM stresses independently, averages
corresponding components in consistent units, then imposes common stresses
on both domains. Verify each tensor component, interface orientation and
sign, advective contribution, pressure-versus-Cauchy-stress convention,
unit conversion, averaging window and update order. Check that constrained
LB moments and reconstructed populations are mutually consistent and that
the reconstruction is well-posed for the actual lattice and collision
model. A small moment residual does not prove positivity of every population.
Trace particle insertion/deletion and its mass/momentum transfer explicitly.

For an equilibrium density offset, derive the MD and LB equations of state
and pressure–density response. Compare measured pressures, reference
conversions, compressibilities and sound speeds. Do not force LB density to
one without physical justification or change the intended DPD model silently.
Distinguish measured findings from hypotheses and quantify uncertainty.

## Build, tests and HPC workflow

Discover the established compiler modules, MPI implementation, build tree,
libraries and executable before building or submitting. Rebuild affected
targets after source changes and record the executable path and hashes. Do
not validate source edits with a stale binary or overwrite artifacts used by
active jobs. For changes, run the smallest useful initialization and
low-rank smoke test before longer coupled stability and physics checks.
Inspect logs and Slurm accounting before retrying a failed job. Avoid
duplicate submissions. Record job IDs, inputs, executable provenance and
output paths. Compare MD temperature/pressure, LB density/pressure/velocity,
particle number, interface fluxes, conservation residuals and long-term
drift. Mean pressure and temperature alone do not establish correctness.

Use fixed physical parameters and initial conditions for each scaling
series. Separate startup and I/O from timed simulation work. Keep raw timing
data and provenance. The scaling deliverable is a log–log plot of measured
simulation time against MPI ranks for small, medium and large coupled and
uncoupled systems.

Before finishing, update `PROJECT_STATE.md` and relevant coupling documents
with changes, confirmed issues, build state, test results, job IDs and open
questions. Preserve unrelated user changes and report limitations plainly.
