# Reproducing equilibrium strong scaling on ARM

Read AGENTS.md and PROJECT_STATE.md first. This guide captures the exact simulation and the adaptations required for a different architecture. Inspect the target system's modules, MPI, scheduler, CPU topology, and allocation before launching. This campaign benchmarks execution and does not establish long-term physical stationarity or momentum conservation.

## Workload

Run the same executable in coupled and nocoup modes. Both modes run LAMMPS DPD/OBMD and waLBerla. There are three fixed boxes, 160 × 32 × 32, 240 × 48 × 48 and 320 × 64 × 64, with initial particle counts 436224, 1534464 and 3710976. Each uses 32, 64, 128, 256, 512, 1024 and 2048 MPI processes, giving 42 timing jobs. Use one rank per physical core, one thread per rank, and document binding and nodes. Preserve initial data across all rank counts and both modes for each size.

The cases use EQ only, density 3, DPD temperature 1, conservative coefficient 209.6, friction 4.5, unit mass and cutoff, lattice spacing 1, 50 MD steps per LBM update, two-sided OBMD buffers, and size-dependent reference pressures and MD timesteps encoded in prepare.py and copied parameter files. Each case performs 5000 warmup and 5000 timed steps in one run. Thermo and MD/LBM profiles are included. Trajectory and VTK output are off. Use only the second LAMMPS Loop time for scaling.

## Source and build

Clone the origin repository https://github.com/tp4x/test_coupling.git at the exact uploaded commit recorded in provenance. Preserve its source snapshot and any applicable patches. The build config lammps/cmake/CMakeLists.txt pins waLBerla commit f36fa0a68bae59f0b516f6587ea8fa7c24a41141 and applies lammps/cmake/walberla.patch. Capture hashes and fetched revision. Do not use x86 binaries or the x86 absolute paths on ARM.

Load a supported native ARM C/C++ compiler, compatible MPI and Boost (including MPI), CMake, Python 3, NumPy and Matplotlib. Use the same MPI for build and launch. Record compiler and MPI versions, loaded modules, CPU model, topology, CMake cache, compile commands, executable hash, and ldd resolution. Verify the CPU generated-kernel build is supported by the compiler and architecture. The actual successful build recipe on the originating system is lammps/build_mpip.sh. A fresh starting point from the repository root is:

```bash
cmake -S lammps/cmake -B lammps/build_arm \
  -D PKG_DPD-BASIC=on -D PKG_MOLECULE=on -D PKG_OBMD=on -D PKG_MDLBM=on \
  -D BUILD_MPI=on -D BUILD_SHARED_LIBS=on -D CMAKE_BUILD_TYPE=Release \
  -D LAMMPS_BUILD_WITH_WALBERLA=on -D ESPRESSO_BUILD_WITH_WALBERLA_AVX=OFF \
  -D CMAKE_EXPORT_COMPILE_COMMANDS=on -D LAMMPS_MACHINE=mpi
cmake --build lammps/build_arm --parallel 4
```

Check the build output and executable, and package the executable and all resolved project shared libraries in an immutable ARM-specific artifact directory. Set ARM_LMP to its absolute lmp_mpi path and set the target site's LD_LIBRARY_PATH as needed. Record the artifact hashes and verify the MPI library is consistent. Generated kernels and waLBerla remain protected by AGENTS.md.

## Transfer and verify the initial states

The three initial data files are large and may not be tracked in Git. Copy them from the originating workspace into a persistent ARM seed directory under the exact names below, verify SHA-256, and preserve them unchanged during all jobs.

| ARM filename | Origin path | SHA-256 |
| --- | --- | --- |
| small.data | scaling_mar2026/tests/us_nmd20_long_20261118/equilibrated.data | 618b90276bed0aed9a31435ddf9b2ef59c82684461bae83bf1d786cead0123b6 |
| medium.data | scaling_mar2026/tests/scaling_eq_current_smoke_20261121/md/medium/equilibrated.data | c42194a4fa52ea935bef106be84258ce009336d7a066830afb56ea9cda01d297 |
| largest.data | scaling_mar2026/tests/scaling_eq_current_smoke_20261121/md/largest/equilibrated.data | 282f0d28a1e9f02541a8822644246635baa37f4615a39f4cc62f570d68ef283f |

The files are approximately 57, 201 and 487 MiB. The small reference was saved after 50,000 periodic MD steps. The medium and largest were generated with 10,000 periodic steps and a box expansion, as documented in scaling/strong_scaling_eq_current_20261121/README.md. If exact files cannot be transferred, document the limitation and use prepare.py's equilibration procedure to create and validate a separately identified campaign. The regenerated small seed will not reproduce the prior initial state.

## Prepare, run, analyze

From this campaign folder in the exact checked-out repository, run:

```bash
python3 arm_prepare.py --seeds /path/to/arm-seeds --target /path/to/new-arm-campaign
export ARM_LMP=/absolute/path/to/frozen-arm-artifacts/lmp_mpi
```

arm_prepare.py verifies the three seed checksums and creates a new campaign directory, 42 distinct case directories, six 32-rank smokes, and fresh absolute-path manifests. It copies canonical files from scaling_mar2026/main, applies the same case generation as this campaign, and links to your supplied seeds. It refuses to overwrite an existing target. Check inputs against the origin campaign and record all relevant hashes.

The original run.sh, submit.py and per-case loadmodules.sh hard-code Karolina, qgpu, eu-26-2, x86 EESSI paths and OpenMPI UCX flags. Adapt the scheduler wrapper and arm_run.sh for the target site, account, partition, node topology, MPI implementation, affinity and time limits. The provided arm_run.sh uses mpirun as a starting point. CPU-only execution is intended. Set OMP_NUM_THREADS=1. Run both modes for each size as 32-rank smoke tests before launching the timing jobs. Example inside a suitable scheduler allocation:

```bash
campaign=/path/to/new-arm-campaign
bash "$campaign/arm_run.sh" "$campaign" "$campaign/smoke/small/coupled" coupled 32
bash "$campaign/arm_run.sh" "$campaign" "$campaign/smoke/small/nocoup" nocoup 32
bash "$campaign/arm_run.sh" "$campaign" "$campaign/runs/small/coupled/ranks0032" coupled 32
```

Use unique case directories, preserve logs and generated in.simulation, and diagnose any failure before retrying. For completed runs, arm_run.sh calls analyze.py check to validate both loop lengths, rank count, initial and final state, and fix mode before writing measurement.json. After all 42 results exist, run python3 analyze.py plot from the ARM campaign directory. Retain scaling.csv and the log–log time-versus-rank plot. The analyzer writes the same scaling plot as PNG and PDF. Compare systems only with identical models, inputs, output cadence and timing windows.

## Prompt for a new Codex session

Read AGENTS.md, PROJECT_STATE.md and ARM_CODEX_HANDOFF.md in the equilibrium scaling campaign. Verify the source revision and all three initial-state checksums, build an ARM-native CPU executable and immutable library bundle, adapt scheduler and MPI binding to this machine, prepare the six smokes and 42 coupled/uncoupled cases, run and diagnose them through completion, collect raw timings and full build/runtime provenance, and provide the log–log simulation-time-versus-MPI-ranks plot. Keep the physical settings, seed states and timing window fixed and report physical stationarity separately.

The simulation source snapshot is commit daee260cb7372dabb16b7117d1208d5fec48182b. The portable handoff and subsequent workflow-only updates live in a later commit. When checking out that later commit, verify the MDLBM, OBMD and bridge source hashes against the original campaign provenance, since the workload must use identical coupling code.
