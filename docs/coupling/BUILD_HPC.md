# Build and HPC procedures

This handoff preserves build evidence in the project notes; it does not rebuild or verify the currently installed executable.

## Known records

- Source/build tree: `lammps/`, with build environment and waLBerla under `lammps/build/` per project instructions. The simulation scripts must be checked to establish the exact executable and linked libraries used for any future run.
- `scaling_mar2026/main/loadmodules.sh` is the documented environment setup for plotting/analysis; each scaling case also preserves a template copy. The exact compiler, MPI module names and build command are not stated in the records consulted for this handoff and must be recovered from the build scripts or shell history before rebuilding.
- `scaling_mar2026/COUPLING_PARAMETERS.md` records that the executable was rebuilt before validation of configurable driving controls. Jobs 5441796–5441799 completed EQ/US/shear/uncoupled-US control checks. This does not establish the binary path or source revision for a new run.
- Python analysis commands: from the strong-scaling result directory, `python3 analyze_strong_scaling.py` after loading Python/matplotlib modules through its template `loadmodules.sh`. Main campaign generation is `bash run_scaling.sh`; `SUBMIT=1` submits generated cases. Do not run simulations in `main/`.
- Scaling jobs reserved GPUs on `qgpu`, but this was a CPU solver run; reservations were for CPU access, not GPU computation.

## Before future source validation

1. Inspect relevant repository status and preserve unrelated changes.
2. Identify module/compiler/MPI setup, exact CMake/build invocation and LAMMPS target; use the established incremental build.
3. Record executable absolute path, build timestamp/version, linked waLBerla libraries and source revision in the run directory.
4. Ensure no active job depends on a binary/library being overwritten.
5. Verify generated case scripts select that exact executable. Never infer freshness from a successful compile alone.

No source edits, build, relink, simulation submission, or executable overwrite occurred in this documentation handoff.


## Recovered current build, 2026-11-17

Actual tree is lammps/build_mpip, not lammps/build. Existing executable: /home/it4i-tpotisk/test_coupling/lammps/build_mpip/lmp_mpi. Build recipe lammps/build_mpip.sh enables DPD-BASIC, MOLECULE, OBMD, MDLBM, MPI, shared libraries, waLBerla; Release -O3 -g -DNDEBUG, LAMMPS_MACHINE=mpi, AVX off. Existing CMake cache compiler is EESSI GCCcore 13.2.0 zen3; modules loaded by lammps/loadmodules.sh select GCC 13.2.0/OpenMPI 4.1.6 and CMake 3.27.6. Incremental command: source lammps/loadmodules.sh && cmake --build lammps/build_mpip -j 4 > /tmp/coupling-pressure-build.log 2>&1 . Slurm query on 2026-11-17 showed no active user jobs before rebuild. Build outcome must be recorded after completion.

2026-11-17: incremental build completed (exit 0), including libespresso_walberla.so, liblammps_mpi.so and lmp_mpi relink. Submitted job 5447467: pressure_feedback_eq_20261117/small, 16 MPI ranks, one qgpu node, one GPU reserved (CPU solver), 5000 steps. No prior job was present after interrupted 128-rank submission. Provenance hashes and submission details: scaling_mar2026/tests/pressure_feedback_eq_20261117/jobs.json. Physical validation pending.

## Diagnostic retry job 5447641

Three read-only agents reviewed MDLBM, bridge reconstruction, and OBMD plus control outputs. New code is opt-in instrumentation rather than an unverified physics change. Bridge forward-transform scratch storage is reused only after reconstruction. Current object-only bridge compilation succeeded via make -C lammps/build_mpip -f walberla_bridge_build/CMakeFiles/espresso_walberla.dir/build.make walberla_bridge_build/CMakeFiles/espresso_walberla.dir/src/lattice_boltzmann/lb_walberla_init.cpp.o ; log /tmp/coupling-face-compile.log. No active libraries were relinked.

Submitted job5447641 with dependency afterany:5447606. It rebuilds/relinks on an allocated node, snapshots executable and all build shared libraries into tests/reconstruction_diagnostics_20261117/artifacts and records hashes, then runs initialization and paired200-step instrumentation-on/off smoke checks. Profile neutrality, finite diagnostics, moment residual<1e-10 and nonnegative populations gate the subsequent5000-step coupled and fixed-pressure nocoup retries. All use16 ranks and matching initial geometry, original a=209.6 and double-alpha baseline. These numerical smoke criteria are not physical validation. Scripts and jobs.json written under that directory. Build and full retry outcomes pending; main unchanged.

## Requested three-size original-aij campaign, 2026-11-17

User requested scaling at original aij209.6 despite unresolved coupling physics. New campaign scaling_mar2026/scaling/strong_scaling_a2096_20261117 contains36 cases:160x32x32,240x48x48,320x64x64; coupled/nocoup;64,128,256,512,1024,2048 ranks. Up to16nodes/case; at most4 active dependency chains. Inputs match original equilibrated MD geometry, dx1, measured size-specific reference pressures and original double-alpha. Canonical main copied before documented historical input overrides.5000 warmup+5000 timed steps; no trajectory dumps; profile output retained consistently. nocoup runs MD+OBMD+LB without feedback. No physically equilibrated coupled-state claim or pure-overhead attribution.

Preparation5447663 rebuilds/relinks, snapshots all executable/libraries, and checks init plus200-step diagnostic-on/off neutrality/finite PDFs/moment residuals before releasing timing jobs5447665–5447700. Auto analysis5447701 runs after all timing jobs, using existing collector to produce scaling.csv,scaling.png,scaling.pdf. Manifests record IDs/dependencies; replay-safe submit_campaign.py avoids duplicates. Initial helper failed before sbatch because login Python3.6 lacks capture_output; corrected to PIPE/universal_newlines, then all36 submitted. Previous diagnostic5447641 failed at EESSI initialization due set-u; preparation disables nounset during module initialization. Build/relink5447663 completed in log; smoke outcome pending at documentation time.

Earlier36-run original-aij dataset already completed under scaling/scaling_from_dpd_eq. It precedes trace-feedback correction. New campaign/PREVIOUS_RESULTS.md summarizes best historical timings. Medium coupled2048rank Modify45.27s(84.7%) vs1024rank17.15s(53.9%) localizes high-rank cost to fixes, not individual OBMD/bridge operations. Preserve historical/current provenance separately.

Directory reorganization: campaigns now under scaling_mar2026/scaling/, physical tests under scaling_mar2026/tests/. All runs finished before moves; no active-job binaries overwritten. From a campaign, source ../../main/loadmodules.sh. Data links/manifests repaired; raw logs/legacy preserved; DIRECTORY_MIGRATION.json records original locations.

See [host optimization and enlarged tests](HOST_OPTIMIZATION_20261117.md): local-only LB profiles, fused MD sampling, unchanged kernels, regression5448154, benchmarks5448160–5448175, enlarged equilibration5448157/5448156, and gated24-case scaling5448207–5448230.

Large homogeneous equilibration5448156 also passed:12,773,376positions/velocities, last-window pressure188.57032857±0.00217124SEM and temperature1.00027815±0.00005383SEM. Both states are suitable homogeneous MD starts, not proof of coupled stationarity.

Launch repair: first enlarged smoke5448235/5448234 failed before MPI application launch due a broad job-name substitution also changing the artifact-directory string. Corrected actual executable/library paths and preserved failure logs. Replacement medium/large smoke5448260/5448259. The24 timing jobs5448207–5448230 and analysis5448231 were confirmed all still PENDING, cancelled before execution, and replaced by5448261–5448284 with analysis5448285. Original manifests and repair diagnosis retained. All new scripts verified to reference the frozen optimized bundle; new release gates include replacement smoke IDs. No physical failure was hidden by this repair.

V1 collective variant regressed512rank coupled timing; production jobs held. V2 restores original profile Allreduces while retaining local loops/fused sampling. Rebuild and regression5448358 passed; same-node comparisons5448369–5448372 and conditional enlarged tests/release5448377 now gate production. See HOST_OPTIMIZATION_V2_20261117.md for quota repair, archived versions and actual stage IDs.

## Host V3 build and frozen executable, 2026-11-17

Incremental rebuild after OBMD dead-work removal: `source lammps/loadmodules.sh && cmake --build lammps/build_mpip -j4`; exit0, `[100%] Built target lmp`. Full log and artifact hashes: `scaling_mar2026/tests/host_optimization_v3_20261117/{build.log,artifact_sha256.json}`. Runtime bundle contains `lmp_mpi`, `liblammps_mpi.so(.0)` and immutable waLBerla dependencies; verification passed. Scaling scripts resolve `tests/host_optimization_20261117/artifacts` to the selected frozen V3 bundle. Mutable build is `lammps/build_mpip`; do not use it in submitted cases. No generated kernels or waLBerla library files were modified.

Build 5463942 rebuilt the shared tangential traction implementation in the main configured tree `lammps/build_mpip`. The live `lmp_mpi`, `liblammps_mpi.so.0`, and `libespresso_walberla.so` were verified byte-for-byte against the snapshot used by successful job 5463943_1. The tested mode enables both `MULTIXSCALE_IMPOSE_SHEAR_FLUX=1` and `MULTIXSCALE_AVERAGE_LINK_SHEAR=1`, with `MULTIXSCALE_POST_STREAM=1` in shear mode.

The shear support and momentum-budget trials use frozen CPU binaries under scaling_mar2026/tests/shear_force_support_20261122 and shear_reservoir_budget_20261122. Each directory contains the build recipe, archived source hashes and an artifact manifest. Support build 5478620 passed 32-rank regression 5478621 and the working source was rebuilt in 5478637. The isolated budget build 5478692 passed 32-rank checks 5478694. Use these manifests when replaying arrays 5478622 and 5478695. The alpha-only input sweep 5478700 reuses the production streamed-traction build.

The opt-in traction budget was also integrated into the working MDLBM fix. Current-source build 5478760 and its two 32-rank smoke tests 5478761 passed. Reproduce longer Couette comparisons with the pinned compatible library used for the 48k trials.
