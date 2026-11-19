# Host optimization and enlarged-system tests — 2026-11-17

## Evidence before changes

The completed original-aij campaign localized high-rank runtime to LAMMPS Modify (coupled2048rank fractions91.36%,81.12%,75.51% for small/medium/large). Read-only agent audits found:

- Both MDLBM fixes' profile routines scanned every global LB node on every MPI rank every50MDsteps, then searched blocks for ownership, density and velocity separately. The old large grid has1,310,720 cells but only640 cells/rank at2048ranks:262million global ownership probes/rank over200LBupdates. This term does not shrink with strong scaling.
- Coupled interface sampling performed ten coupling-owned nlocal scans and ten reductions per event: stress/count twice per face, third/fourth kinetic tensors and density/momentum separately for each face. LAMMPS stress/atom itself has additional internal work, not counted in that10-to1 claim.
- Bridge only size-checked supplied third/fourth MD arrays; their values did not enter active closures.
- Uncoupled setup/end_of_step scheduled all time-dependent computes despite never sampling MD moments. This forced unused per-atom virial tally on LB updates.

## Changes (no generated/kernel edits)

1. LBWalberlaBase.hpp declares get_local_x_profile; LBWalberlaImpl.hpp implements one owned-block interior traversal, reusing PDF/velocity field pointers. Same density/velocity accessors and finite-density skip as old getters. No PDF or velocity mutation.
2. Both MDLBM output routines call this API, pack4floating profile sums into one MPI_Reduce and reduce integer counts separately. Only rank0 writes. Previous5Allreduces become2root reductions. Output cadence, format and arithmetic mean velocity are preserved.
3. Coupled interface_flux_planes computes both faces'6stress sums,mass,3momentum sums,count in one particle traversal and one22-double Allreduce. Group filtering, half-open slab bounds, independent overlap membership and rmass semantics preserved. Signs and physical conversion unchanged. Counts in double are exact below2^53.
4. Avoid unused MD third/fourth kinetic tensor evaluation; correctly sized zero placeholders preserve current bridge API because these values are ignored. Legacy private helper definitions remain for reference; active path no longer calls them. Active LB higher closures are unchanged.
5. Nocoup setup/end_of_step no longer schedules unused per-atom stress work. Other fixes/outputs retain their own scheduling.

## Moment calculation pipeline

MD virial+kinetic stress remains LAMMPS stress/atom. The coupling-owned pass collects required slab stress,mass and momentum together; MD third/fourth kinetic tensors are not part of the active algorithm. Generated MomentComputeSweep already computes all19raw LB moments in one sweep per sampled cell. Host then reduces measured stress components, builds blended targets and higher closures, and invokes unchanged population reconstruction. The LB sweep and MD particle pass are distinct because the two fluids independently measure stresses. No justification exists to merge their physics or modify protected generated kernels. Extra diagnostic forward transforms occur only when LB_COUPLING_DIAGNOSTICS is enabled.

## Build and equivalence validation

Source changes: lammps/src/MDLBM/fix_wlblmp.cpp,fix_wlblmp_nocoup.cpp; bridge Base.hpp and Impl.hpp only. Build command: source lammps/loadmodules.sh && cmake --build lammps/build_mpip -j4. Build/relink completed exit0; log tests/host_optimization_20261117/build.log. Frozen baseline is scaling/strong_scaling_a2096_20261117/artifacts; optimized snapshot tests/host_optimization_20261117/artifacts, hashes artifact_sha256.json. Source_before contains prior MDLBM implementations.

Job5448154 runs old/new200step EQ/US/shear in both modes at16ranks and EQ at64ranks. Compares LB/MD profiles,velocity,OBMD stress/impulse and optional face diagnostics with abs1e-8+rel1e-7 tolerance. No bitwise long-time stochastic equivalence claim. Outcome pending at this note's creation.

Matched performance cases5448160–5448175: small unchanged geometry,512/2048ranks,both modes,2replicates/build,5000warmup+5000timed. Order shuffled; <=4active chains; all depend on regression success. Analysis5448176 produces raw CSV, mean/SD comparisons and PNG/PDF. Actual speedup is unmeasured until these finish. Enlarged performance jobs wait for these checks/analysis.

## Enlarged sizes and equilibration

Chosen medium352x72x72 and largest480x96x96:3.30x/3.375x lattice volume,5,194,368/12,773,376 initial particles (3.385x/3.442x previous). dx1,originalaij209.6,rho3,Nx_cont9. Particle MD bounds9..343 and9..471 exactly match generation and periodic equilibration.

Fresh random data require homogeneous periodic pure-DPD equilibration before reuse. Jobs5448157(medium512ranks) and5448156(large1024ranks) generate and equilibrate50000steps under tests/enlarged_equilibration_20261117 using frozen baseline physics. Checker streams saved atoms/velocities, verifies full geometry,N,constant particle count,finite data,temperature/pressure/energy drift in disjoint windows, and reports autocorrelation-aware descriptive uncertainty. Mean pressure is measured from the homogeneous region, not the hybrid empty-volume global pressure.

Only passed datasets feed subsequent tests, preserving saved velocities. Coupled5000step warmup does NOT prove coupled equilibration. Previous density/pressure-wave behavior and conservation remain unresolved; production physical sampling requires separate stationarity/conservation acceptance. Enlarged runs here are performance benchmarks, explicitly not physically validated production statistics.

## Larger-box campaign

scaling/strong_scaling_hostopt_enlarged_20261117 holds24cases: unchanged small plus enlarged medium/large,coupled/nocoup,256/512/1024/2048ranks.256baseline avoids estimated>40min large64/128rank warmup+timing. Size-specific measured references imported after passed checks. Jobs5448207–5448230 gate on code equivalence,benchmark analysis and corresponding MD equilibration. Analysis5448231 generates full plots/tables; speedup/efficiency use256rank reference. <=4active chains. New measured physical properties are not silently promoted to main.

Regression5448154 passed all8 old/new scenario comparisons: EQ/US/shear coupled/nocoup16ranks and EQ coupled/nocoup64ranks; profile/stress/impulse/face diagnostics agree within declared tolerances. Matched performance benchmark gate released.

Enlarged coupled200-step smoke jobs submitted after MD equilibration: medium5448235,large5448234. Pending enlarged timing jobs also gated on these checks; user-requested benchmarking still distinguished from long-time physical production stationarity.

Medium homogeneous equilibration5448157 passed: saved5,194,368 positions/velocities; last40–50k temperature1.00018246±0.00010909SEM and pressure188.5718119±0.0036305SEM (autocorrelation-aware estimates at500-step sampling;21samples only). Larger-box source checks and current benchmark timings still pending; no measured optimization speedup claimed.

Large homogeneous equilibration5448156 also passed:12,773,376positions/velocities, last-window pressure188.57032857±0.00217124SEM and temperature1.00027815±0.00005383SEM. Both states are suitable homogeneous MD starts, not proof of coupled stationarity.

Launch repair: first enlarged smoke5448235/5448234 failed before MPI application launch due a broad job-name substitution also changing the artifact-directory string. Corrected actual executable/library paths and preserved failure logs. Replacement medium/large smoke5448260/5448259. The24 timing jobs5448207–5448230 and analysis5448231 were confirmed all still PENDING, cancelled before execution, and replaced by5448261–5448284 with analysis5448285. Original manifests and repair diagnosis retained. All new scripts verified to reference the frozen optimized bundle; new release gates include replacement smoke IDs. No physical failure was hidden by this repair.
