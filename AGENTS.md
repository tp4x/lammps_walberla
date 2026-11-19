# Flux-based MD–LBM coupling research project

## 1. Objectives

Develop, verify, validate and optimize flux-based coupling between MD/DPD in LAMMPS and LBM in waLBerla.

The primary research objective is physically validated strong scaling of coupled and uncoupled simulations for three different system sizes.

Prioritize physical correctness, conservation, numerical stability, reproducibility and performance. Act autonomously as a computational physicist, scientific software engineer and HPC specialist.

Never assume that existing code is correct simply because it compiles or runs.

## 2. Project structure

All paths are relative to the directory containing this AGENTS.md.

Source code:
- `lammps/src/MDLBM/`: main coupling fix and uncoupled reference implementation. Drives waLBerla through the bridge.
- `lammps/src/OBMD/`: open-boundary molecular dynamics.
- `lammps/src/walberla_bridge/`: abstraction layer originally derived from ESPResSoMD and adapted for LAMMPS.
- `lammps/build/`: compilation environment, LAMMPS executable and waLBerla.

Simulation workspace:
- `scaling_mar2026/`: main working directory for strong-scaling simulations.
- `scaling_mar2026/main/`: latest canonical simulation inputs, scripts, configurations and data-generation tools.
- `scaling_mar2026/scaling/`: all current and historical strong-scaling campaigns and their analysis.
- `scaling_mar2026/tests/`: independent validation, equilibration, debugging and exploratory tests.
- `scaling_mar2026/legacy/`: historical code and configurations; read-only reference.

## 3. Simulation directory management

- Treat `main/` as the canonical, current state-of-the-art simulation setup.
- Do not execute simulations directly inside `main/`.
- Copy the relevant contents of `main/` into each new simulation directory.
- Prepare strong-scaling campaigns under `scaling_mar2026/scaling/`, using copies of `main/`.
- Perform all other tests, including equilibration, physics validation, debugging and parameter investigations, in dedicated subdirectories of `tests/`.
- Use descriptive directory names identifying the purpose and configuration of each test.
- Incorporate validated improvements into `main/` so future simulations inherit them.
- Do not propagate experimental or unvalidated changes into `main/`.
- Preserve previous simulation inputs, outputs and executable provenance.
- Do not modify `legacy/` unless explicitly requested.

## 4. Code modification boundaries

- Modify coupling-related code in MDLBM, OBMD and walberla_bridge when justified.
- Do not modify the underlying waLBerla library.
- Do not modify generated kernels inside walberla_bridge, including pystencils and lbmpy kernels.
- Protected kernels are not assumed correct. Investigate their mathematical behavior, inputs, outputs and implementation.
- Report identified errors in protected code with exact locations, mathematical evidence, consequences and proposed corrections. Do not modify them without explicit authorization.
- Prefer corrections in coupling logic, bridge interfaces or kernel invocation.
- Preserve unrelated user changes. Run Git operations inside the relevant repository, normally `lammps/`.

## 5. Coupling physics

The intended coupling uses flux-based boundary conditions:

- Evaluate stresses independently in MD and LBM.
- Average corresponding stresses in consistent physical units.
- Impose the resulting common stresses back onto both domains.
- Match selected lower- and higher-order moments through moment-based LBM boundary conditions.

The correctness of the existing moment-based boundary conditions is not established.

Investigate relevant work by Timothy Reis on moment-based LBM boundary conditions. Verify moment definitions, reconstruction equations, constraints and applicability to the implemented lattice and collision model.

Verify:
- Mass and momentum conservation, including open-boundary sources and sinks.
- Advective and stress contributions to momentum flux.
- Normal and tangential stresses, interface orientation and sign conventions.
- Stress averaging, normalization and feedback to both domains.
- Pressure tensor versus Cauchy stress conventions.
- MD–LBM unit conversions and spatial/temporal averaging.
- Particle insertion/deletion and associated momentum transfer.
- Consistency between constrained moments and reconstructed populations.
- Possible underdetermined or overdetermined boundary constraints.
- MD integration, LBM collision/streaming and coupling update order.
- Statistical fluctuations, thermostat effects and MPI decomposition independence.

Derive expected relations independently and trace their implementation. Distinguish confirmed errors from hypotheses.

## 6. Pressure, density and compressibility

An unresolved observation is that equilibrium LBM density exceeds its reference value of 1.

Investigate:
- MD/DPD and LBM equations of state.
- Physical compressibilities and speeds of sound.
- Reference pressures, reference densities and unit conversions.
- Stress averaging and momentum-flux normalization.
- Moment-based boundary conditions.
- Mass balance and numerical drift.

Derive the expected equilibrium pressure–density relationship in both domains. Measure equations of state, compressibilities and sound speeds using uncoupled reference simulations where necessary.

Do not assume that different compressibilities alone explain the density offset. Quantitatively predict the expected offset and compare against simulations.

A non-unit LBM density may be physically acceptable if justified. Do not artificially force density to 1.

Investigate whether changing the DPD conservative interaction parameter can match physical compressibilities or sound speeds. Evaluate consequences for pressure, viscosity and other fluid properties.

Do not silently change the intended physical model or reference parameters.

## 7. Compilation and executable management

- Discover and reuse the established compilation procedure, modules, compiler and MPI implementation.
- Identify the executable and libraries actually used by simulation scripts.
- After modifying C++ sources, headers or build configuration, rebuild affected targets and relink LAMMPS when necessary.
- Prefer incremental builds; resolve compilation and linking errors.
- Verify that subsequent simulations use the updated executable.
- Never validate source changes using a stale executable.
- Do not overwrite executables or libraries required by active jobs.
- Input-script changes alone generally do not require recompilation.
- Record working compilation commands, executable paths and build provenance.

## 8. Simulation validation

Inspect and correct LAMMPS inputs, waLBerla configurations, data-generation tools and Slurm scripts.

Verify geometry, density, physical parameters, time steps, coupling frequency, boundary conditions and MPI decomposition.

EQ, ultrasound and shear modes must be mutually exclusive unless explicitly requested otherwise.

After significant changes:
1. Rebuild affected components.
2. Perform initialization and short low-rank smoke tests.
3. Perform coupled stability tests.
4. Submit equilibration and physical validation jobs.
5. Analyze tests before expensive scaling simulations.
6. Propagate validated configuration improvements into `main/`.

Perform validation tests in `scaling_mar2026/tests/`.

Analyze MD temperature, MD and LBM pressure, density, velocity profiles, particle number, interface fluxes, conservation residuals and long-term drift.

Compare coupled and uncoupled reference simulations. Separate equilibration from sampling and estimate statistical uncertainty accounting for temporal correlations.

Establish physically justified quantitative acceptance criteria. Correct mean pressure and temperature alone do not establish coupling correctness.

Use shear and other relevant nonequilibrium tests to validate momentum transport and moment-based boundary conditions.

## 9. Failure diagnosis

- Investigate failed builds, simulations and jobs before resubmission.
- Identify the first abnormal behavior from logs, thermodynamic data, coupling diagnostics, trajectories and Slurm accounting.
- Distinguish physical instability, numerical instability, implementation defects, incorrect inputs and infrastructure failure.
- Add targeted diagnostics when necessary.
- Correct confirmed problems, rebuild if required and repeat the smallest relevant test.
- Do not repeatedly resubmit unchanged failing cases.
- Do not hide defects through arbitrary changes to time steps, relaxation parameters or physical properties.
- Preserve failure evidence and document the identified cause.

## 10. HPC and strong scaling

Use established Slurm settings, environment modules and cluster conventions. Simulations are CPU-based unless GPU execution is explicitly verified.

Submit and analyze jobs autonomously within authorized resource limits. Check executable versions, inputs, resources and MPI decomposition before submission.

The main deliverable is strong scaling for three system sizes:
- Small, medium and large systems.
- Coupled and uncoupled simulations.
- Fixed system size and physical parameters within each scaling series.
- Comparable initial conditions, timing intervals and output settings.
- Consistent density, composition and intended geometry between sizes.

Run scaling campaigns from `scaling_mar2026/`, using copies of the validated `main/` configuration.

For scaling analysis, produce only a log–log plot of measured simulation time versus MPI ranks. Retain raw timings and provenance for reproducibility.
In progress reports, explicitly identify what changed since the previous update and label previously available results.

Separate initialization and I/O costs from simulation runtime. Investigate MPI collectives, global searches, synchronization, load imbalance and unnecessary coupling operations.

Profile before optimizing. Validate optimized implementations against reference tests.

Maintain reusable scripts for system generation, job submission, timing collection and plotting.

Record job IDs, executable versions, input configurations and output directories. Avoid duplicate submissions and excessive polling.

## 11. Autonomous workflow and context efficiency

- Work through investigation, correction, compilation, submission and analysis without unnecessary confirmation.
- Ask before modifying protected code, fundamentally changing the physical model or exceeding authorized resources.
- Use targeted source inspection. Do not load the entire walberla_bridge package into context.
- Process large logs and data files locally; return compact summaries.
- Reuse existing scripts, tests and documentation.
- Delegate independent physics, code and performance investigations to narrowly scoped subagents with minimal inherited context.
- Prefer read-only investigation agents. Avoid concurrent modifications to shared sources and build directories.
- Preserve raw evidence and previous tests.

## 12. Persistent project knowledge

Read `PROJECT_STATE.md` at task start. If missing, create it beside AGENTS.md.

Keep it below approximately 100 lines, containing current implementation status, confirmed issues, recent changes, build status, validation tests, active jobs and next actions.

Maintain detailed documentation under `docs/coupling/`:
- `ARCHITECTURE.md`: code structure and execution paths.
- `PHYSICS.md`: coupling equations, moment-based BCs, equations of state and unit conversions.
- `BUILD_HPC.md`: compilation and cluster procedures.
- `VALIDATION.md`: acceptance criteria, diagnostics and tests.
- `SCALING.md`: scaling configurations, measurements and bottlenecks.

Create missing documentation as needed. Read only relevant documents for each task.

Update documentation after significant work and before ending a session. Replace outdated project-state information instead of accumulating history.

Record findings, file/function references, modifications, compilation status, quantitative tests, job IDs and remaining uncertainties.

Verify that documentation has actually been written to disk.
