# Equilibrium scaling reference

Use this case as a physical reference for new strong-scaling campaigns. See the root project instructions and docs/coupling/SCALING.md. Copy decks into new case directories under scaling_mar2026/scaling/ and preserve this reference.

## Scope

- Run EQ with stationary ends and periodic y,z. Retain about 30% of x as LBM on each side, and define the 40% MD region by the two ROI cut planes. Track the MD overlap buffers separately.
- Start from a periodic DPD seed at the intended density and thermostat setting and measure its reference pressure. The subsequent coupled equilibration can shift the pressure and density. Use the same validated post-equilibration state for all rank counts if the relevant restart state is supported. Otherwise use the same seed and match the warmup state across all ranks before timing. Use matched physical initial states for paired coupled and MD-only runs.
- Choose small, medium, and large boxes. For each box keep geometry, initial particle count, fluid properties, timestep, LBM cadence, boundary conditions and timed steps fixed across ranks. Verify and record that the Cartesian MPI grid divides the lattice.
- Check reconstructed PDF positivity, pressure and density histories, MD temperature and particle count, and MD–LBM momentum and mass exchange. Use time blocks to check stationarity and quantify the difference between the sampled and seeded states. Mitigate significant drift before benchmarking. Exact composite mass conservation is not enforced by this periodic reference.
- Measure integration after warmup. Keep launch, seed equilibration, initialization, plot generation, and file staging out of timings. Use matched output cadence and report kernel time separately from end-to-end time. Disable analysis-intensive diagnostics for timing only after validating the same model with them enabled.
- Record job IDs, host/partition, rank counts and bindings, MPI version, executable and shared library hashes, and the exact inputs. Use repeated timings within resource limits. Hold the build fixed and retain every timing sample.
- Report measured wall time versus MPI rank count on log–log axes for each size and mode. Retain timing repetitions and uncertainty. Profile before proposing bottleneck changes.

## Reusable prompt

> Read the equilibrium reference and its AGENTS.md. Design and execute a three-size coupled and MD-only strong-scaling campaign for [geometry and physical parameters] under scaling_mar2026/scaling. Hold each size and its physics fixed across ranks, validate physical stationarity and interface exchange before timing, and use a pinned executable. Compare identical timed step intervals and output cadence. Deliver the log–log plot of measured wall time versus MPI ranks, raw timings, job IDs, bindings, and executable provenance.
