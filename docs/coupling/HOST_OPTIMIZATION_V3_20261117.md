# OBMD dead-work removal (V3)

## Source findings and changes

Read-only inspection of `lammps/src/OBMD/fix_obmd.cpp` (`pre_exchange()` at line526, `reg_force()` at1606 and `reg_force_perp()` at1670) found per-step work whose results were not used in either force application or an active diagnostic:

- `FixObmdMerged::pre_exchange()` computed left/right buffer group masses, but neither value was read. Removed the two scans; `MD_Mass.out` and its active diagnostics remain.
- `reg_force()` counted particles in the selected region and globally summed the count solely for a commented debug print. Removed that pass and integer reduction. Its separate `g_par_global_charged()` normalization remains.
- `reg_force()` accumulated total applied force and atom count into unused buffers. Removed those accumulations. The actual per-particle parallel force, virial tally, force normalization, and warnings remain.
- `reg_force()` scanned all local particles again to calculate force and velocity maxima, globally reduced both, and used them only in a commented print. Removed both scans and two MPI max reductions.
- `reg_force_perp()` summed a test force and normalization into unused temporaries and performed a three-value MPI sum whose output was never read. Removed those operations. The perpendicular per-particle force and virial tally remain.

With nonempty buffers, this removes up to six full local-particle scans and ten MPI collectives per MD step across the active OBMD call paths. Exact call counts depend on the active integrator/fix scheduling. It does not fuse or alter force equations, integration, or the published OBMD buffer impulse/mass outputs. No kernels were edited.

Other already-present host changes in the same source tree are documented in `HOST_OPTIMIZATION_20261117.md` and `HOST_OPTIMIZATION_V2_20261117.md`: an owned-cell local LBM profile pass, one pass for both MD stress slabs, avoiding unused higher kinetic-tensor construction, and avoiding uncoupled virial scheduling. V3 is V2 plus the OBMD removals.

## Build provenance and snapshot

Incremental build command: `source lammps/loadmodules.sh && cmake --build lammps/build_mpip -j4`. The build reached `[100%] Built target lmp`; output is saved as `tests/host_optimization_v3_20261117/build.log`. Frozen runtime bundle: `tests/host_optimization_v3_20261117/artifacts/`, SHA-256 manifest: `artifact_sha256.json`. It reuses immutable V2 dependencies by hardlink and contains a separately frozen V3 `liblammps_mpi.so`/`lmp_mpi`. Mutable build products are not linked into the snapshot.

## Numerical and timing validation

The first validation job 5448566 failed before starting because a relative module path was resolved from the workspace root; the preserved failure is `/home/it4i-tpotisk/test_coupling/validation.err`. Job 5448573 started with corrected paths, but was cancelled after six scenarios when source/object timestamps showed it had been built before the final two unused buffer-mass scans were removed. Its partial logs and cases are archived in `partial_pre_mass_validation/`; its executable is retained as `artifacts_pre_mass_removal/`. Neither attempt is accepted as final validation.

The complete source was rebuilt; the final frozen V3 bundle and SHA-256 manifest are under this directory. Job5448582 PASSED all8 baseline/V3 comparisons (EQ/US/shear, both modes,16ranks; EQ both modes,64ranks); diagnostic token outputs matched exactly (max scaled error0 under `abs 1e-8 + rel 1e-7`). The four initially concurrent timing jobs5448583–5448586 were cancelled after their first samples showed severe cross-job variance (e.g. coupled512 baseline11.74s vs V3 14.33s, while coupled2048 baseline21.77s vs V3 12.76s). Their partial outputs are retained and are not accepted for selection. Job5448649 completed all four ABCCBA groups (baseline/V3/V2/V2/V3/baseline at512 and2048 ranks,3000 measured steps after5000 warmup) sequentially on one16-node allocation to reduce network/I/O contention. Finalizer5448759 passed enlarged medium/large V3 checks and selected the bundle for the timing campaign. V2's earlier two-sample screen was inconclusive/noisy at 2048 ranks; it remains unselected.

The complete-source V3 snapshot passed the two enlarged smoke tests and was selected for the requested timing campaign. Physical stationarity and conservation remain unresolved. Do not infer a performance win from removal of dead work alone.


## Enlarged-box smoke gate status

Serialized paired jobs5448649 completed all four timing groups. All coarse regression checks passed; high rank and uncoupled V3 spread is large, so this is absence of detected regression, not a demonstrated speedup. The first finalizer5448650 failed before simulation because the new smoke case directories lacked prepared `parameters.py`/`input.py`; failure evidence is `finalize_setup_failure.err`, and no smoke started. Corrected finalizer5448759 copies the already validated case templates, links the freshly equilibrated medium/large data, then runs 200-step coupled checks at512/1024 ranks. Both smokes PASSED: medium (512 ranks, minPDF0.0276731, max moment residual1.11e-16, ROI T0.999822) and large (1024 ranks, minPDF0.0275791, residual5.55e-17, ROI T0.999904). Each ran200steps. These confirm initialization/stability only, not coupled stationarity or conservation. The24-case timing campaign was released against the frozen V3 alias after validation, all four coarse timing gates, both enlarged smokes and SHA256 checks. The finalizer exited nonzero only because its bulk `scontrol release` included already completed jobs5448261–5448264; Slurm had already released the chain. `sacct` confirmed jobs5448261–5448268 completed exit0 and job5448270 was running. The verified state is recorded in `selection.json` and campaign `selected_code.json`.
