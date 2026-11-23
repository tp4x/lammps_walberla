# Reuse this equilibrium example on another HPC system

- Read the repository AGENTS.md and PROJECT_STATE.md. Identify site modules,
  scheduler, launcher and permitted resources. Build and relink the current
  source, check its runtime libraries on a compute node, and pin it across
  timing runs. Record the compiler, MPI version, library hashes and bindings.
- Run a one-rank smoke example and then a low-rank comparison with diagnostics.
  Check pressure, density, temperature, particle inventory, reconstructed
  population positivity and interface mass and momentum budgets. Measure
  stationarity and uncertainty with time blocks. The periodic example has
  unresolved long-time pressure and mass balance.
- Prepare small, medium and large systems under scaling_mar2026/scaling,
  using copies of the run decks. Preserve physical region proportions and
  fluid parameters across sizes. Check lattice divisibility and local MD/LB
  domains for each rank count. Generate one seed per size. Reuse it across
  ranks and controls. Set warmup from measured transients, then hold timing
  length, physics and output cadence fixed within each size.
- Label COUPLING_MODE=nocoup as the no-feedback MD+OBMD+LB control. Prepare a
  separate baseline if the study calls for true MD-only or LB-only timing.
- Submit within authorized limits after physical validation. Retain
  replicate timings, exact inputs, job IDs, bindings and executable
  provenance. Plot measured integration wall time against MPI ranks on
  log–log axes. Investigate failures before resubmitting.

## Reusable prompt

> Port the equilibrium example to this HPC system using this AGENTS.md.
> Build the CPU solver, smoke-test it on a compute node and assess equilibrium
> stationarity and interface conservation. After validation, run three-size
> strong scaling with paired coupled and no-feedback controls, same-size
> starting states and a pinned build. Keep the timing and job provenance and
> produce the log–log runtime plot.
