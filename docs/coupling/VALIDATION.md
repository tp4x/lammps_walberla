# Validation status and diagnostics

Evidence summarized from `scaling_mar2026/COUPLING_PARAMETERS.md`, `tests/coupled_eq_from_dpd_50000_test/ANALYSIS_CURRENT.md`, and `DIAGNOSIS.md`. Values/job IDs are historical records; current scheduler state is unknown.

## Completed control checks

- Rebuilt executable reportedly completed 1,500 steps in coupled US, coupled shear and uncoupled US (jobs 5441797, 5441798, 5441799). Sinusoidal boundary profile max output-rounding error `4.94e-9` lattice velocity units over 30 LB updates; shear wall velocity error `1.21e-8` over 60 samples. These establish control plumbing, not acoustic transmission or transport-property accuracy.
- Automatic EOS-pressure EQ control run completed 5,000 steps (job 5441796), with zero dangerous neighbor builds. Records retain outputs under `scaling_mar2026/tests/validation_controls_eq/`, `validation_controls_us/`, `validation_controls_shear/`, and `validation_controls_nocoup/` (actual paths should be confirmed; shorthand in source note).
- Mode parser regression covers coupled/uncoupled modes, valid EQ/US/shear, mixed options and duplicate mode keywords.

## Coupled EQ failures

Three cases started from 50,000-step DPD-equilibrated states and used measured DPD pressure, avoiding the earlier initial-state thermal transient and 2.6% pressure-reference mismatch.

- Small, job 5445997: reached step 50,000 but failed stability gate. Global MD temperature ended at 5.23 versus ROI 1.078. Mean LB density rose 1.000 (step 50) to 1.111 (50,000); left reservoir reached 1.673. Left/right interface stress 408/194 versus measured DPD equilibrium pressure 188.57. Final 10,000-step global-temperature mean 1.923 versus 0.962 in preceding window. Do not use `small/coupled_eq_final.data` as equilibrated.
- Medium, job 5445998: right interface stress fell to about -154,820 at step 43,400. At step 43,450 LB x-bin density ranged approximately -989,417 to +284,661, physically/numerically invalid. Cancelled after 15:36 elapsed; partial thermo to step 43,000; `medium/coupled_eq_check.json` records failure.
- Largest, job 5445999: running when `ANALYSIS_CURRENT.md` was written. Summarizer job 5446003 was expected to write `summary.json` and plots. Final result not present in that record; query files/scheduler before concluding outcome.

These demonstrate instability/drift, but do not isolate the initiating defect. The report's explanations are hypotheses: face reconstruction may not enforce density/momentum targets; OBMD alpha may be applied twice. Earlier small run recorded density 1.000 to 1.161 and reservoir 1.894 by step 50,000, plus ~40,579 net particle deletions by step 5,600 with none inserted. These are evidence of failure, not proof of causal ordering.

## Required discriminating measurements

- At each face cell immediately before/after reconstruction: `Σf`, momentum `Σc_i f_i`, all constrained moments, minimum population, residual of each target.
- Global LB mass and its change per collision/stream/boundary/coupling operation; account for mass added/removed by MD insertion/deletion.
- OBMD buffer target and actual occupancy, alpha application, insertion/deletion counts, particle momentum transfer, and interface impulse.
- Separate fixed measured-pressure OBMD feedback from face-boundary reconstruction to identify which subsystem initiates drift.
- Compare normal/tangential stress, advective and stress momentum flux on both interface orientations; test sign convention and MPI decomposition invariance.
- Record complete update ordering and time averaging. Separate equilibration and sampling; estimate autocorrelation-aware uncertainties.

No physically justified quantitative acceptance thresholds for conservation or long-term drift are established in the cited reports. Set them from precision, sampling uncertainty and physically required tolerances before claiming validation. Mean pressure/temperature alone is insufficient.


## Final previous outcomes and new isolated test, 2026-11-17

The existing coupled_eq_from_dpd_50000_test/summary.json resolves the stale largest-running note: small FAILED, medium CANCELLED, largest FAILED (validation status). Largest reached 50,000, temperature 0.97944, but interface stresses 215.16/220.02 versus 188.57369 reference (maximum relative mismatch 16.68%). All three physical checks failed. These scheduler-state labels come from the saved summary; solver completion and physical acceptance are distinct.

New tests/pressure_feedback_eq_20261117/small copies main, then uses previous small-case geometry, measured pressure 188.571412857, equilibrated particle data and velocity-preserving input.py. Pressure-feedback source correction is the sole intended change from that baseline. Initial 5000-step run is a smoke/stability screen; its exit status is solver completion, not long-time physical acceptance. Original 50,000-step checker is retained for future full tests and is not used to judge this short run.

2026-11-17: incremental build completed (exit 0), including libespresso_walberla.so, liblammps_mpi.so and lmp_mpi relink. Submitted job 5447467: pressure_feedback_eq_20261117/small, 16 MPI ranks, one qgpu node, one GPU reserved (CPU solver), 5000 steps. No prior job was present after interrupted 128-rank submission. Provenance hashes and submission details: scaling_mar2026/tests/pressure_feedback_eq_20261117/jobs.json. Physical validation pending.

Job 5447467 completed 5000 steps. Final active LB density 1.063195, MD ROI density 3.099005, buffers 2.027710/2.022704; global/ROI temperature 0.908326/1.004091. Physical consistency remains unresolved. Setup audit: this test Ny=20/dx=1.6 differs from previous baseline Ny=32/dx=1.0, so source-effect attribution is confounded (earlier sole-change claim superseded). Details: scaling_mar2026/tests/pressure_feedback_eq_20261117/ANALYSIS.md and screen_summary.json. Next: matched baseline and occupancy/flux diagnostics; scaling gated.

Finer-grid comparison submitted: job 5447552, tests/pressure_feedback_dx08_eq_20261117/small, 16 ranks, dx=0.8, grid 200x40x40, 10000 steps matching prior physical duration. MD bounds, buffer widths, stress slab/profile widths and physical LB viscosity preserved; lattice viscosity 0.332. One-cell interface width and coupling interval halve. Joint spatial/temporal refinement; main unchanged. See case README for all overrides.

Job 5447552 completed: dx=0.8 final active LB density 1.078280, MD ROI 3.118144, buffers 1.961732/1.969054, global/ROI temperatures 0.918156/1.000261. Smaller dx did not eliminate density excess. Correction: automatic rounding changed buffer width 19.2 -> 20.0 (earlier preservation claim incorrect), confounding strict convergence. Details in tests/pressure_feedback_dx08_eq_20261117/ANALYSIS.md; no additional jobs submitted.

See [2026-11-17 source audit](SOURCE_AUDIT_20261117.md) for exact initialization mismatch, corrected alpha interpretation, moment closure and stress-time hypotheses, sound-speed derivation, and jobs 5447601/5447604/5447603. These supersede prior speculation that occupancy feedback directly deletes over-target particles.

Sound candidate first attempt 5447603 failed before trajectory generation: Pair Coeffs in data requires pair_style before read_data. Corrected ordering; logs preserved in sound_candidate/failed_5447603/. Replacement job 5447606 submitted; baseline5447601 and single_alpha5447604 were running.

## Independent agent review and matched control outcomes

Baseline5447601 and single_alpha5447604 completed5000 steps. Baseline final global/ROI T1.030711/1.010854, ROI density3.109199, left/right LB means1.084778/1.076619. Single-alpha T1.275618/1.013414, ROI3.223457, LB1.171730/1.168373. Removing duplicate alpha increases compression/heating; not validated for promotion. Raw summary: tests/source_audit_sound_20261117/matched_control_summary.json.

Three independent read-only reviews verified MD stress volume/sign/unit conversion, virial scheduling, correct boundary propagation directions and force normalization for unit-mass/all particles. No new confirmed EQ-causal source fix found. LB raw nonequilibrium moments versus physical stress getter correction needs derivation/shear validation; half-step MD stress timing and instantaneous temporal sampling need diagnostics. West/East reconstruct incoming populations toward reservoirs; interior MD_middle streaming alone is not a shielding error.

New opt-in diagnostics in nonprotected LBWalberlaImpl.hpp wrap reconstruction and forward-transform achieved moments: count,mass before/after,minimum PDF,max residual for rows4/7/8/16/17,MD density,target normal stress. MDLBM logs whole-grid and reservoir lattice mass. They do not clip PDFs, constrain density, or change targets; forward transform reuses scratch moments after reconstruction. Enabled by LB_COUPLING_DIAGNOSTICS. New cases under tests/reconstruction_diagnostics_20261117: init,200-step on/off instrumentation controls,5000-step coupled and fixed-pressure nocoup. Rebuild/relink and checks pending. Source edits do not overwrite active executable; compile-only object target used while sound candidate remains active.

## Diagnostic retry job 5447641

Three read-only agents reviewed MDLBM, bridge reconstruction, and OBMD plus control outputs. New code is opt-in instrumentation rather than an unverified physics change. Bridge forward-transform scratch storage is reused only after reconstruction. Current object-only bridge compilation succeeded via make -C lammps/build_mpip -f walberla_bridge_build/CMakeFiles/espresso_walberla.dir/build.make walberla_bridge_build/CMakeFiles/espresso_walberla.dir/src/lattice_boltzmann/lb_walberla_init.cpp.o ; log /tmp/coupling-face-compile.log. No active libraries were relinked.

Submitted job5447641 with dependency afterany:5447606. It rebuilds/relinks on an allocated node, snapshots executable and all build shared libraries into tests/reconstruction_diagnostics_20261117/artifacts and records hashes, then runs initialization and paired200-step instrumentation-on/off smoke checks. Profile neutrality, finite diagnostics, moment residual<1e-10 and nonnegative populations gate the subsequent5000-step coupled and fixed-pressure nocoup retries. All use16 ranks and matching initial geometry, original a=209.6 and double-alpha baseline. These numerical smoke criteria are not physical validation. Scripts and jobs.json written under that directory. Build and full retry outcomes pending; main unchanged.

Sound candidate5447606: periodic50000-step MD stage completed13:22, but coupled step1000 global/ROI temperatures725.72079/6.3846904. Cancellation requested at~26min elapsed due numerical instability/slowdown. Logs preserved, FAILURE_ANALYSIS.md written in source_audit_sound_20261117/sound_candidate. Dependent diagnostic5447641 may proceed with original a209.6.

See [host optimization and enlarged tests](HOST_OPTIMIZATION_20261117.md): local-only LB profiles, fused MD sampling, unchanged kernels, regression5448154, benchmarks5448160–5448175, enlarged equilibration5448157/5448156, and gated24-case scaling5448207–5448230.

Enlarged coupled200-step smoke jobs submitted after MD equilibration: medium5448235,large5448234. Pending enlarged timing jobs also gated on these checks; user-requested benchmarking still distinguished from long-time physical production stationarity.

Large homogeneous equilibration5448156 also passed:12,773,376positions/velocities, last-window pressure188.57032857±0.00217124SEM and temperature1.00027815±0.00005383SEM. Both states are suitable homogeneous MD starts, not proof of coupled stationarity.

Launch repair: first enlarged smoke5448235/5448234 failed before MPI application launch due a broad job-name substitution also changing the artifact-directory string. Corrected actual executable/library paths and preserved failure logs. Replacement medium/large smoke5448260/5448259. The24 timing jobs5448207–5448230 and analysis5448231 were confirmed all still PENDING, cancelled before execution, and replaced by5448261–5448284 with analysis5448285. Original manifests and repair diagnosis retained. All new scripts verified to reference the frozen optimized bundle; new release gates include replacement smoke IDs. No physical failure was hidden by this repair.

V1 collective variant regressed512rank coupled timing; production jobs held. V2 restores original profile Allreduces while retaining local loops/fused sampling. Rebuild and regression5448358 passed; same-node comparisons5448369–5448372 and conditional enlarged tests/release5448377 now gate production. See HOST_OPTIMIZATION_V2_20261117.md for quota repair, archived versions and actual stage IDs.

## Host-code regression and enlarged smoke, V3

Complete-source V3 build job5448582 passed8/8 diagnostic file comparisons against the prior baseline (EQ/US/shear, coupled and uncoupled,16 ranks; EQ at64 ranks). Compared profile, face reconstruction, mass and buffer-impulse outputs matched exactly (0 scaled numeric error at tolerance abs1e-8+rel1e-7). These short comparisons test code neutrality, not long-time physical correctness.

The 50,000-step homogeneous MD datasets are size-matched prerequisites for coupled runs: medium352x72x72,N=5,194,368,p=188.5718119,T=1.00018246; large480x96x96,N=12,773,376,p=188.5703286,T=1.00027815. Coupled200-step V3 smokes passed at medium512 ranks and large1024 ranks: finite thermodynamics/faces, nonnegative populations, moment constraints at ~1e-16, ROI T≈1, minimum PDFs0.027673/0.027579. They validate initialization and short stability only. Full acoustic crossings need about30,484/41,569 MD steps, so 5000 timing warmup is not physical equilibration.

Live medium coupled scaling outputs at ~10,000 steps: ROI T≈1.004, MD ROI density≈3.122, active LB density≈1.11. Approximate DPD EOS predicts p≈209.47 at that MD state; relative to measured homogeneous p_ref188.57 this predicts LB density≈1.1108. This is promising physical consistency, but needs direct local MD kinetic+virial stress, flux/mass balance and stationary multi-crossing measurements. Elevated LB density is not shown to be a kernel error, and is not yet established as stationary equilibrium.

## Prepared US wave demonstrations (not yet submitted)

`scaling_mar2026/tests/us_wave_examples_20261117/` contains three coupled small-box cases at64 ranks, amplitudes0.1 MD velocity, frequencies0.025/0.050/0.100 cycles per MD time, each with5,000 initial and60,000 driven MD steps. Frequency choices sample the approximate box acoustic fundamental and higher harmonics; resonance is not assumed. Preflight and generated LAMMPS input checks passed against the equilibrated small DPD dataset and frozen V3 executable. Jobs remain unsubmitted until the strong-scaling extension and analysis5449506 complete.

MD velocity/density and LBM velocity/density profiles are emitted at50-step intervals. For overlaying x velocities, the LBM profile velocity must be converted from lattice units using `u_MD = u_LB * dx/(nmd*dt)`; this is the same conversion used to set the sinusoidal wall velocity in `fix_wlblmp`. Analysis selects four phases after the first driven cycle and plots MD/LBM velocities plus fractional density variations; it also writes an LBM velocity space-time plot. This is a velocity/density-wave demonstration, not a direct MD pressure measurement or proof of correct acoustic transmission. No US simulation result is yet available.

US wave examples were queued only after the scaling analysis completes: jobs5449790–5449792 (f025/f050/f100, 64 ranks, coupled), dependency `afterok:5449506`; phase-profile analyzer5449793 depends on all three US jobs. Inputs are isolated under `scaling_mar2026/tests/us_wave_examples_20261117/`; no source change or new build was made. Preflight passed, but simulation and wave interpretation results are pending. The comparison overlays MD and converted LBM x velocity plus within-domain fractional density variation, not pressure.

Ultrasound examples and phase-profile analyzer5449790–5449793 completed exit0 on2026-11-18. Each frequency (0.025,0.05,0.1 cycles/MD-time) yielded1300 synchronized MD/LBM profile frames and four phase-aligned snapshots after the first period. Figures are under `scaling_mar2026/tests/us_wave_examples_20261117/{f025,f050,f100}/analysis/`. The MD atom count in f100 fell from about403,509 to390,029 over60,000 driven steps (~3.3%); f025/f050 ended near403,210/402,798. This is an observed difference needing interpretation against buffer insertion/deletion and mass accounting, not yet attributed to an error. These runs demonstrate recorded profiles, not validated acoustic transmission or conservation.

## Smallest-box equilibration and repeated ultrasound cycles (2026-11-18)

An independent review compared the matched 160 × 32 × 32 homogeneous MD start and 64-rank V3 coupled EQ logs. In the last two 10,000-step MD-only windows, pressure was 188.5664 and 188.5714 and temperature was 0.99970 and 1.00028. Number density was 3 by geometry and the count stayed at 436,224. The matched coupled run still showed ringing across its last two 2,500-step windows. Active LB density went from 1.00361 to 1.06967, MD ROI density from 3.09124 to 3.09910, atom count from 403,492 to 403,384 and ROI temperature from 1.00642 to 1.00255. OBMD normal stress targets on the left and right changed from 212.11 and 211.74 to 198.02 and 197.85. Those targets are interface feedback quantities. The hybrid-volume global MD pressure changed from 166.935 at initialization to 149.105 at 10,000 steps and should not be used as the bulk MD EOS pressure. The historical coupled checkpoint 5445997 was rejected after 50,000 steps with global/ROI temperatures 5.23/1.078 and left LB density 1.673.

The previous f100 example at step 64,400 had 390,388 particles and 45,836 documented OBMD deletions, with zero insertions. That closes the count balance relative to the MD seed, while the physical cause of the higher deletion rate remains unresolved. The previous f050 example differed much less between the last two 10,000-step count windows.

The follow-up under `scaling_mar2026/tests/us_cycle_average_small_20261118/` uses the homogeneous MD seed and requires a same-process coupled relaxation screen after 100,000 steps, with one extension to 200,000 steps if needed. Both fluids stay in memory. New coupled fix command `fix_modify 3 start_ultrasound A f` changes the flow mode after EQ and preserves the existing fixes and LBM fields. Run continuation uses `pre no` to preserve the coupling clock. The smoke case checks the first four US wall-profile values against the prescribed phase sequence. Production uses 256 LB updates per cycle, 6 discarded cycles, 24 averaged cycles, and 16 sampled phases. The drive is withheld if the second stationarity screen also fails. Build job 5450683 and dependent simulation job 5450706 were submitted. Numerical and physical outcomes are pending.

Build 5450683 completed. Job 5450706 ran 200 EQ and 200 US smoke steps, then stopped in the Python checker because box.yaml was absent from the smoke directory. Wall velocities in the archived smoke output agree within 1e-6 MD velocity units. Added the configuration link to both run stages and submitted retry 5450774 with the same executable. The original output is retained under smoke-job-5450706/.

Before the first check of job 5450774, the particle count threshold was removed at the user's direction. The check still reports the count time series and block means. ROI temperature and stress trace, MD ROI density and both LB reservoir densities still gate the EQ to US switch.

The ultrasound demonstration uses relaxed limits on the relative range across the last four block means: 2% for ROI temperature and MD ROI density, 5% for the ROI stress trace and each LB reservoir density. Mean ROI temperature must remain within 0.02 of 1. The change was made with job 5450774 still in EQ at about 87,000 steps, before the first 100,000-step check.

Job 5450774 passed the relaxed drift check and switched to US at 100,000 steps with A=0.1 and f=0.0536411. By step 309,500, 16 full cycles were available. Mean ROI stress trace increased from 195.15 in cycle 1 to 261.83 in cycle 16, and mean MD count increased from 396,755 to 442,093. Mean ROI temperature was about 1.001 in both cycles. At step 310,800, 61,818 insertions and 50,596 deletions account for the measured count of 447,446 relative to the original 436,224. The phase average samples a drifting driven state. Empty MD buffer bins are excluded across all phases of each analyzed subset.

New US wave diagnostic: current_waves.png in the A=0.1 case root is refreshed every three minutes when another full retained cycle is available. The maps remove each cycle’s local mean. The piston matches the prescribed velocity to 6.9e-8 MD units. An independent harmonic fit included a linear drift in each cycle over cycles 7–18. Pressure amplitudes in the LB right reservoir at x=131.5,141.5,151.5,159.5 were 1.40,2.76,3.63,3.86 MD units. Velocity decreases to zero at the right wall, consistent with reflection. The bridge overwrites the left plane populations with equilibrium at prescribed velocity after the stationary-wall operation. Its boundary accuracy remains open. Job 5450974 tests amplitude 0.05 on the smallest box with direct spatial MD stress-trace pressure output and its own live figure.

Short-wave jobs 5451718 and 5451719 in tests/us_short_waves_20261118 use 32 and 24 LB updates per period, predicting 6.99 and 9.31 wavelengths across the LB/MD/LB composite using nominal wave speeds. Each case writes a velocity-only plot with the layered inviscid reference. Completed low-frequency half-amplitude data give spatial and temporal RMS velocity error 0.02211 MD units against that reference. Adjacent LB and MD harmonic amplitudes near x=30 are 0.04808 and 0.00217. At x=130 the MD and LB amplitudes are 0.00406 and 0.03975. See REIS_INTERFACE_REVIEW.md for the independent moment constraints, pre-collision application, wall reconstruction and sampling offsets.

## Measured DPD shear viscosity by Müller–Plathe (2026-11-18)

Job 5454211 completed with exit code 0 at 16 MPI ranks. The test uses a
12 × 12 × 24 periodic box of 10,368 beads at mass density 3, T=1,
aij=209.6, rc=1, and the same MD timestep as the small ultrasound
runs. For each gamma, it equilibrates for 24,000 steps before applying
momentum swaps. Fits exclude the swap slabs. The imposed flux is
the change in swapped momentum divided by elapsed time and twice the
cross-sectional area.
Dynamic viscosity is this flux divided by the mean absolute slope
of the two linear profile halves.

| Gamma | Steps per swap | Dynamic viscosity | Kinematic viscosity |
| ---: | ---: | ---: | ---: |
| 2.0 | 20 | 5.406 ± 0.028 | 1.8021 ± 0.0095 |
| 4.5 | 20 | 5.429 ± 0.045 | 1.8096 ± 0.0149 |
| 4.5 | 40 | 5.485 ± 0.134 | 1.8285 ± 0.0446 |
| 9.0 | 20 | 5.601 ± 0.018 | 1.8671 ± 0.0061 |

Uncertainties are sampling standard errors over four 20,000-step
blocks after discarding the first 40,000 driven steps. They do not
include finite-size effects or systematic error. Both gamma 4.5
estimates agree within the block errors and lie about 20% below
the mapped LBM shear viscosity, 2.279. The ideal DPD estimate of
0.319 underpredicts the measurement by a factor of about 5.7.
The viscosity range over these gammas is small in this setup.
The measurement constrains shear viscosity at the bulk reference
state. Longitudinal sound attenuation still requires a sound-mode
measurement or an independent bulk viscosity estimate.

The run directory is
[dpd_muller_plathe_20261118](../../scaling_mar2026/tests/dpd_muller_plathe_20261118/).
It contains the input, isolated DPD-BASIC and EXTRA-FIX build, binary
hash, Slurm log, raw profiles, block fits, summary.csv and
velocity_profiles.png. See [LAMMPS fix viscosity](https://docs.lammps.org/fix_viscosity.html)
for the periodic factor of two.

## Small-box ultrasound sweep over MD substeps

Jobs 5454521, 5454522 and 5454523 compare nmd=25,32,50 with the
frozen characteristic-interface executable. Each uses 64 ranks
and the same equilibrated DPD starting state. Pressure matching
fixes dt_LB≈0.0728219 at dx=1. The MD timesteps are 0.00291288,
0.00227568 and 0.00145644. Thus this experiment varies the MD
integrator and the number of MD stages per held traction, at
fixed physical exchange cadence. The physical OBMD feedback
time, lattice viscosity, piston amplitude and frequency are
also held fixed. The unforced stage spans 2,000 LB updates
in every case. The piston then runs for 76 cycles at A=0.1
and f≈0.429129, with the first 12 discarded. Each case plots
live averages of the complete retained cycles and archives
density, mass, pressure, and face reconstruction diagnostics.
See [run settings](../../scaling_mar2026/tests/us_nmd_sweep_20261118/README.md).

Final outcomes: nmd=25 (job 5454521) failed at step 102750 because the
experimental acoustic interface produced a nonpositive face population.
nmd=32 and nmd=50 (5454522/5454523) completed all 64 retained cycles;
nmd=50 showed particle-count loss, so completion does not establish
stationarity. The nmd=20 probe (5454692) also failed with nonpositive face
populations. These tests vary dtMD and stochastic-force amplitude while
keeping the physical LB interval fixed; they do not isolate exchange
cadence. The phase-average plots autoscale y independently per phase panel.

### Post-stream ultrasound follow-ups, 2026-11-19

- `tests/small_40x10x10_20261118`, job 5457813, completed. The run
  switched at step 4000 and reached 11680. The minimum face population
  was 0.01215 and the largest recorded moment residual was 1.11e-16.
  LB reservoir mass decreased from 1314.99 to 1000.53 during drive.
  Over eight retained cycles, the fundamental amplitude of the difference
  between adjacent LB and MD bins was 0.0631 at the left face and 0.0587
  at the right in MD velocity units. The two four-cycle blocks gave
  left values of 0.0831 and 0.0431 and right values of 0.0628 and 0.0964.
  These are differences across bin centers one MD length unit apart.
  They include spatial gradients and sampling variation. The measured
  phase plot is `velocity_wave.png` at the case root.
- `tests/us_nmd20_long_20261118`, job 5457814, completed at step 127040
  with 128 matched retained cycles. The post-stream phase comparison is
  documented above.
- `tests/us_nmd1_smoke_20261119`, job 5457818, was cancelled after
  unforced instability. At fixed LB cadence its MD timestep increased
  from 0.0036411 to 0.0728219. ROI temperature reached about 386 by
  step 20 and was still about 386 at step 50. Particle count fell from
  436224 initially to 337050 by step 50. Face diagnostics recorded
  negative populations before the planned ultrasound switch.

### MD and LBM profile time alignment

The ultrasound sweep, reduced smoke case, and nmd20 follow-up all use
`fix ave/chunk nmd 1 nmd` for velocity. This takes one MD sample after
the final Verlet velocity kick on each output step. Its setup also
writes an initial frame at step zero. MDLBM writes the LBM profile in
`post_force`, after the LB update and any post-stream reconstruction,
on the same multiples of nmd, starting at step nmd. During a running job
the two files can be flushed at different times.

Scanning the saved profiles found exactly one extra MD frame at step 0
in each of the four original sweep cases and the completed 40×10×10 case.
All remaining step labels matched. The live nmd20 follow-up had a short
LB-only tail when sampled separately. The previous plot code already
ignored step zero and paired by step rather than file order. It used
thermo output to estimate how many cycles to read, which can lag the
profiles. The plotter now accepts only complete paired cycles from
the profiles, rejects holes before a later complete cycle, and prints
the exact MD step range and times since the ultrasound switch.

At fixed timestep the physical time is step times dtMD. The interval
between paired frames is nmd times dtMD = 0.07282191116 MD time units
in these runs. For the nmd20 follow-up, drive starts after step 40000.
Step 40020 is the first driven LB update and has prescribed piston phase
zero. Step 45140 is the first retained frame, after discarding eight
cycles, and both profiles label it 18.71523 MD time units after the
switch. Do not shift either velocity profile by an LB interval. The
MD stress used inside post_force is sampled before the MD final kick,
which is a separate timing issue for the coupling algorithm.

### DPD temperature and ultrasound stress, 2026-11-19

Matched tests in `tests/dpd_temperature_us_20261119` use frozen build
5457869, the 40×10×10 geometry, nmd=20, the same conservative and
dissipative DPD coefficients, and 0.20 continuum relaxation. Jobs
5457917 and 5457918 retry the warm and cold conditions after jobs
5457915 and 5457916 failed on the seed's Pair Coeffs section.
LB thermal noise is disabled in both measurements. The build includes
an LB thermalized collision option, which is separate from the DPD bath.

Homogeneous periodic DPD reference temperatures were 1.00205 and
0.100127 and mean pressures were 188.53145 and 188.50534. At each
temperature the measured pressure sets the MD–LB conversion. Drive
frequencies are 0.429084 and 0.429054 cycles per MD time unit.
Homogeneous MD slab normal-stress RMS values (left/right) are
2.290/2.363 at kBT=1 and 1.178/1.211 at kBT=0.10.

Preliminary comparison over the same first 32 retained cycles.
Stress quantities are in MD units.

| Stress stream | Warm coherent amplitude L/R | Cold coherent amplitude L/R | Warm residual RMS L/R | Cold residual RMS L/R |
| --- | --- | --- | --- | --- |
| MD source | 0.569/0.343 | 0.215/0.491 | 1.598/1.783 | 0.989/0.906 |
| LB source | 0.814/0.031 | 1.159/0.142 | 0.502/0.619 | 0.375/0.361 |
| Shared target | 0.527/0.175 | 0.623/0.314 | 0.783/0.909 | 0.540/0.491 |

The homogeneous slab measurement captures thermal-equilibrium variability.
The driven residual is RMS after fitting a constant, trend and drive
harmonic per cycle and can include more than thermal noise. Coherent
amplitudes average complex per-cycle coefficients. Cooling improves the
coherent-to-residual ratio of the shared stress at both faces in this
window, while the coherent MD component falls on the left. This does not
establish better velocity transmission. Jobs target 128 retained cycles.

### Velocity and traction conversion audit

The warm and cold temperature jobs (5457917 and 5457918) completed with
128 matched cycles. The measured piston velocity, converted back into MD
units, matches the prescribed 0.10-amplitude signal to 6.1e−8 in both.
The production factors dx/dtLB are 13.730675 (warm) and 13.729725
(cold). The MD-to-LB stress factors are 0.001768052 and 0.001768297.
The MD shared target times that factor agrees with the raw LB Πxx target
to 5.55e−17.

For both jobs, compare the 961 OBMD log rows with the most recent face
update before the MD step. The values agree within 5e−4 MD stress units,
consistent with OBMD's output precision. At a coincident step OBMD reads
the old target, since pre_exchange precedes the MDLBM post_force update.
The new target is held starting the next MD step. Integrating signed AΠxx
over these held targets matches the logged OBMD requested stress impulse
increments within 0.08% in relative L2 norm, with no skipped-force
warnings. This confirms the traction feedback and requested force, but
not a closed momentum ledger across both domains and all sources.

In the original warm million-step trials, compare the first 500 common
retained cycles. The left extrapolated velocity gaps at piston phases
0.25 and 0.75 were −0.0272/+0.0256 at relaxation 0.20 and
−0.00168/+0.00331 at 0.50. The right gaps were −0.0197/+0.00641
and −0.0218/+0.00857. Median MD fundamental amplitude increased from
0.01149 to 0.01587. Reservoir mass drift was −66.74% versus −36.66%.
Job 5457909 (0.20) subsequently failed at step 381120 with a negative
right-face population after traction reconstruction. Job 5457910
(0.50) also failed with an invalid LBM face state before reaching one
million driven steps. Both completed hundreds of matched cycles first.

The cold tests 5457925 and 5457926 change nmd (20 to 40) or relaxation
(0.20 to 0.50), one at a time, under tests/dpd_interface_sensitivity_20261119.
The nmd comparison holds dtLB fixed and halves dtMD. Thermal DPD
random-force amplitude depends on dtMD because the code scales it by
1/sqrt(dtMD), so changing nmd can still change the noise of the
instantaneous MD stress sampled by the bridge.

The follow-up `nmd10_relax050_amp020` (job 5457933) completed 128 retained
cycles with relaxation 0.50 and amplitude 0.20. Its MD fundamental velocity
amplitude was 0.03036. Extrapolated same-face left velocity gaps were
−0.01153/+0.00810 at phases 0.25/0.75; right gaps were −0.01803/+0.01999.
The warmer high-amplitude test therefore improved the left comparison while
the right interface still differs. Its traction signal also has a large
coherent LB component (left/right 2.313/0.224 versus MD 1.025/1.272), so the
velocity result alone does not demonstrate physically balanced momentum
transfer.

Job 5457951 failed before LAMMPS initialization because its initial-data
symlink pointed to the wrong relative directory. Job 5457952 completed the
new DPD equilibration but stopped at a test-script assertion: the copied
parameters still specified nmd=10 while the new run settings specified 5.
Both setup errors were corrected; the first failed logs are preserved.
Job 5457953 completed all 128 retained cycles in
`tests/dpd_interface_sensitivity_20261119/nmd05_kbt001_relax050_amp020`.
The fresh periodic DPD reference passed its calibration screen at
kBT=0.010027 and pressure 188.19193 (pressure sample SD 0.02513). Production
used nmd=5, alpha=0.50 and amplitude 0.20; dtMD=0.014579 and dtLB=0.072895.
It remained stable with minimum reconstructed face population 0.01487.
The MD fundamental velocity amplitude was 0.02536. Extrapolated same-face
left gaps were −0.01188/+0.00960 at phases 0.25/0.75; right gaps were
−0.01275/+0.01141. Relative to the preceding kBT=0.10, nmd=10, amplitude
0.20 run, the right gap decreased while the left gap was effectively
unchanged. Both runs lost about 10% of total lattice mass during drive
(−9.71% versus −10.38%), so the lower settings did not remove the reservoir
mass drift. The homogeneous MD slab stress RMS fell to 0.525/0.625 from
1.178/1.211 in the earlier kBT=0.10 reference, while the coherent shared
traction remained well above that noise. Since temperature and nmd changed
together, this is not an isolated nmd comparison. The case-root
`velocity_wave.png`, legacy comparison and GIF were generated.

### nmd=1 at fixed small MD timestep

The earlier nmd=1 smoke (job 5457818) used the pressure-derived rule
`dtMD = dx/(nmd*sqrt(3*pMD/rhoMD))`; at nmd=1 this made dtMD=0.07282.
The coupled DPD temperature reached about 341 after 10 steps and particles
were lost, so that setup was numerically unstable. In response to the request
to keep dt small, job 5458080 used dtMD=0.003641, nmd=1, 640 LB updates per
acoustic cycle, kBT=0.01, amplitude 0.20 and alpha=0.50. LB viscosity was
scaled to preserve the prior physical shear-viscosity estimate. Its first
submission, job 5458068, stopped before simulation because the copied
equilibration input needed for the provenance hash was missing; this file
was added before retrying. Job 5458080 then failed in its unforced stage
within 10 MD steps. The initial LB traction inferred in MD units was
75,428.6 versus measured MD normal stress near 188; the shared target was
37,807.9 and the minimum reconstructed face population was −0.05535.
By step 10 the ROI temperature was 803.7 and atoms were being lost.
This confirms the pressure/sound-speed scaling incompatibility predicted
for the smaller LB timestep; the run does not test the benefit of nmd=1.

This diagnostic changes LB physical scaling at the existing grid spacing:
dtLB falls from 0.072895 to 0.003641, making cLB rise from 7.92 to 158.56
MD velocity units while the DPD EOS estimate remains 11.27. The pressure
conversion factor also falls from 0.001771 to 4.42e-6. The run can test
numerical coupling cadence at a stable MD step, but its velocity wavelength
and pressure state cannot be compared as a like-for-like physical case.
For a matched sound speed at nmd=1, dx would also need to shrink by about
20x, requiring about 8,000x more lattice cells in three dimensions.

The sensitivity and million-step GIF generators previously chose the latest
two complete cycles in each run. They now choose the first two complete
cycles after the ultrasound switch. Cycles longer than 32 LBM updates are
temporally sampled to roughly 32 frames per cycle to keep GIFs compact.
Existing sensitivity, warm/cold and million-step comparison GIFs were
regenerated from the start of drive.

### DPD friction and interface mass target

The nmd=10 high-amplitude gamma=4.5 case (5457933) is the baseline here:
kBT=0.10, A=0.20, continuum-side velocity relaxation 0.50, second-order
face moments and 128 retained cycles. Matched job 5458150 changes only the
DPD dissipative coefficient to gamma=9 and re-equilibrates at that gamma.
The reference measured T=0.100219 and pressure 188.345 (versus 0.100127
and 188.505 at gamma=4.5).

At gamma=9, the MD velocity amplitude was 0.02793 versus 0.03036 at gamma
4.5. The extrapolated two-bin gaps at phases 0.25/0.75 were left
−0.01474/+0.01607 and right −0.01643/+0.01540; at gamma=4.5 they were
left −0.01430/+0.00956 and right −0.02289/+0.02446. Thus gamma=9 improved
both right gaps, but increased the left phase-0.75 gap and slightly reduced
the driven MD amplitude. Comparing drive-only mass (LBM step 2000 through
48080, excluding the shared unforced transient), total/reservoir drift
changed from −14.47%/−15.13% at gamma=4.5 to +1.70%/+2.60% at gamma=9.
Gamma=9 reduced cumulative particle deletions (1,519 vs 1,777) with similar
insertions (297 vs 301). This is a mass-stability gain with mixed velocity
results, not a uniform coupling improvement.

Three matched follow-ups use the gamma=9 equilibrium seed: job 5458153
tests full continuum-side velocity relaxation (fraction 1.0); job 5458151
tests the alternate fourth-moment closure for 8 cycles; job 5458152 changes
the OBMD buffer target from alpha applied twice (0.49 of homogeneous
occupancy) to once (0.70). The latter is an existing particle-count
controller change, not a new LBM density constraint. The five incoming
LBM populations already satisfy five independent constraints, so a sixth
exact density constraint cannot be appended without replacing a moment
closure. The alternate moment smoke completed its trajectory; compared over
the same first eight driven cycles, the fourth-moment closure had larger left
velocity gaps and lower MD amplitude than the second-order face closure.
Both retained roundoff-level reconstruction residuals. Its initial batch
failed only because the shared homogeneous stress file was not linked for
post-analysis; the analysis was recovered.

Full continuum-side velocity relaxation (job 5458153, fraction 1.0) reduced
the two-bin same-face gaps to −0.00041/+0.00471 (left) and
+0.00253/+0.00299 (right) at phases 0.25/0.75. The MD amplitude was 0.03233.
Drive-only total/reservoir LB mass drift was +0.34%/+1.48%. This option
changes only the LB state after the shared traction solve, so the extra
relaxation impulse is not paired by an equal MD reaction; it is not a closed
momentum exchange even though its velocity match is best so far.

OBMD mass-control sensitivities did not give a joint improvement. Increasing
the OBMD relaxation time by 10 (job 5458172) changed drive-only
total/reservoir LB mass drift to −0.92%/+0.37%, but gave velocity gaps
−0.01297/+0.01316 (left) and −0.01854/+0.01889 (right), similar to the
gamma=9 half-strength baseline. Changing the buffer target from alpha applied
twice (0.49 homogeneous occupancy) to alpha once (0.70; job 5458152) caused
57,704 insertions and 58,983 deletions and worsened LB mass drift to
−12.84%/−14.58%; retain the original target. No independent LBM density
relaxation is available. Appending density would over-constrain the five
incoming face PDFs unless a moment closure were replaced and a mass ledger
were defined.

Paired full-strength velocity relaxation (job 5458430) completed 128 cycles.
The per-update MD and LB impulse sums cancel to at most 2.9e−13 MD momentum
units; requested and applied LB impulses differ by at most 1.1e−13. Minimum
axial face population was 0.04425. Despite the closed relaxation ledger,
same-face phase gaps were left −0.01616/+0.01379 and right
+0.02365/−0.01937, so this does not match velocity as well as continuum-only
relaxation. Drive-only total/reservoir LB mass drift was +2.74%/+3.47%, also
worse than the OBMD tau×10 case. MD wave amplitude was 0.03425. Coherent
source traction amplitudes were 0.503 (MD) versus 2.396 (LB) on the left and
2.086 (MD) versus 0.177 (LB) on the right. This strong side-to-side reversal
means velocity relaxation does not repair stress transfer. Initial submission
5458184 stopped before LAMMPS because a root-level equilibration input link
was missing; resubmission 5458430 fixed that setup issue.

### Paired normal velocity at the physical face

`MULTIXSCALE_PAIRED_FACE_RELAXATION=1` enables the experimental ultrasound
correction with post-stream coupling. Both sides use instantaneous mass-weighted
velocities extrapolated from two adjacent planes or bins to the same face.
The LB impulse is the extrapolated MD-minus-LB velocity gap divided by
`1.5/M_LB + 1/M_MD` in consistent units, times the relaxation fraction.
MD receives the opposite of the actual LB impulse, spread uniformly in
velocity across the two-bin slab. The axial PDF exchange preserves density
and raw second moments at the time of correction. The reconstruction,
streaming and OBMD traction and particle exchange still contribute separately
to the full momentum balance.

The tests use `MULTIXSCALE_SECOND_ORDER_FACE=1`. For five incoming D3Q19
populations with the same normal direction, three traction components leave
two closure degrees of freedom. The transverse diagonal stresses specify
those two degrees. For an x face, the matching fourth-order target is
`S_xxyy = Πyy_target - sum(cx=0, f*cy²)`, with the analogous relation for
`S_xxzz`. These identities apply on either face. With the other populations
fixed, changing the transverse closure at fixed Πxx leaves density and
normal momentum fixed. The moment basis follows [Krastins et al., Table
2](https://gala.gre.ac.uk/id/eprint/28153/). The earlier matched short test
favored this closure over the Gaussian fourth-order targets overall.

Build and trials are under `tests/paired_face_relaxation_20261119`. The
cases use the gamma=9, nmd=10, kBT=0.10 reference seed and amplitude 0.20.

Build 5458627 and the 8-cycle smoke 5458628 completed with exit code 0.
Matched job 5458629 completed 128 retained cycles with the same inputs as
the previous gamma=9 comparisons. Across 9,216 face updates, the maximum
absolute sum of the paired impulses was 2.46e−13 in MD momentum units.
The maximum face gap inferred from the applied impulses was 9.2e−16 in MD
velocity units. The two-bin phase profiles, using the same estimator as the
controller, gave quarter-cycle gaps below 5e−6 at printed precision. The
three-bin left gaps were −0.00193/+0.00165 and the right gaps were
−0.00978/+0.00594. The previous slab-center paired mode reached 0.01948
on that three-bin metric and the LBM-only mode reached 0.00665.
The MD median fundamental amplitude was 0.03950. Drive-only LBM total and
reservoir mass changes were +1.09% and +2.13%.

The minimum reconstructed population was 0.01946. Maximum reconstruction
moment residual was 1.11e−16 in lattice units. At all 960 available side
samples, the OBMD logged normal stress agreed with the previous bridge
target to 0.0005 in MD units, consistent with log rounding. The coherent
MD and LBM normal traction amplitudes were 0.584/2.334 (left) and
2.211/0.242 (right). The common traction and paired correction are both
active. Full conservation remains open and requires signed streaming flux
and all actual OBMD sources at each interface.

The full-cycle comparison uses all 32 phases of the same 128 retained
cycles, with the per-cycle mean removed before the phase average. For
the two-bin fit, the paired face mode's peak gap is 5.83e−8 on the left
and 4.88e−8 on the right in the stored profiles. The three-bin fit gives
the following RMS and peak absolute gaps in MD velocity units.

| Job and correction | Left RMS | Right RMS | Left peak | Right peak |
| --- | ---: | ---: | ---: | ---: |
| 5458430, paired slab and cell means | 0.01391 | 0.01154 | 0.02045 | 0.01734 |
| 5458153, LBM-only face correction | 0.00588 | 0.00465 | 0.00987 | 0.00863 |
| 5458629, paired face correction | 0.00571 | 0.00506 | 0.01182 | 0.00978 |

The two-bin fit uses the same spatial stencil as the controller. The
three-bin fit includes one additional sample on each side and is
sensitive to curvature as well as a possible remaining velocity jump.

### Higher DPD density at matched reference pressure

Job 5458720 completed 128 retained cycles in
`tests/paired_face_relaxation_20261119/rho4_pressure_matched` using frozen
build 5458627 and the paired face correction. The DPD density increased from
3 to 4 (10,800 to 14,400 particles initially). The EOS estimate gave
`aij=116.30258` and measured pressure 186.27651. The second periodic
calibration used `aij=117.59682` and measured pressure 188.38433, 0.021%
above the density-3 pressure 188.34498. The physical drive frequency was
0.424517 versus 0.428871 with 28 versus 32 LB updates per cycle.

| Phase-averaged profile metric | Density 3 | Density 4 |
| --- | ---: | ---: |
| Three-bin RMS gap, left | 0.005709 | 0.005227 |
| Three-bin RMS gap, right | 0.005059 | 0.003587 |
| Three-bin peak gap, left | 0.011821 | 0.009074 |
| Three-bin peak gap, right | 0.009778 | 0.006679 |
| MD median fundamental amplitude | 0.03950 | 0.03899 |
| Drive-only total LBM mass change | +1.09% | −0.05% |
| Drive-only LBM reservoir mass change | +2.13% | −2.39% |
| Mean MD ROI pressure in the final 10,000 steps | 177.82 | 216.37 |

The controller's two-bin gap remained near profile output precision in both
cases. At density 4 the paired impulse residual was at most 6.97e−13 in MD
units, and the maximum LBM face reconstruction residual was 1.67e−16 in
lattice units. The three-bin fit measures apparent continuity and is also
sensitive to profile curvature. Matching the periodic reference pressure
did not match the coupled interior pressure or the measured coherent
tractions. The density-4 MD/LB traction amplitudes were 0.441/3.412 on the
left and 2.749/0.696 on the right, versus 0.584/2.334 and 2.211/0.242 at
density 3. This single comparison improves the sampled profile metric
with nearly the same MD wave amplitude. It does not establish improved
physical flux exchange.

### Wider transverse cross section at density 4

Job 5458779 repeated the density-4 paired face case at 40×20×20 on 32 MPI
ranks (4×2×4), with 57,600 initial particles and 128 retained cycles. The
same aij=117.59682 gave periodic reference pressure 188.34178 versus
188.38433 in the 40×10×10 box. The pressure sample SD fell from 0.12261 to
0.05013. Axial spacing, buffer width, drive amplitude, 28-update drive
period and coupling modes matched the narrow case.

The MD interior velocity RMS residual about the phase average fell from
0.03312 to 0.02285 across all retained cycles, phases and interior bins
after removing each cycle mean. The median fundamental amplitude rose from
0.03899 to 0.05157. The three-bin RMS interface gaps were 0.00473 left and
0.00606 right versus 0.00523 and 0.00359 in the narrow box. The wider box
therefore gives smoother MD profiles, with mixed continuity results. The
paired impulse residual was at most 1.34e−12 in MD units, with no resolved
clipping. Drive-only total/reservoir LB mass changes were +1.40%/+0.38%.
The case contains a buffer-free GIF of the first eight driven cycles and
phase profiles at tenths of a cycle.

### Fine LBM grid at fixed physical box size

Job 5458789 tested dx=0.5 versus dx=1 in the wide density-4 case using
the same periodic DPD seed. The lattice grew from 16,000 to 128,000
cells. Halving dtLB and nmd preserved the physical MD timestep,
sound speed, stress conversion and drive period. Lattice viscosity
increased from 0.166 to 0.332 to preserve physical LBM viscosity.
Both interface positions, OBMD buffers and feedback time were fixed.
The traction and velocity sampling slabs narrowed from 2 to 1 physical
units, and the interface updated twice as often. This comparison
includes those changes to the discrete coupling.

Already at the ultrasound switch after 2,000 MD steps, the fine case
had 44,571 particles and ROI pressure 127.22 versus 52,561 and 196.74
on the coarse grid. The initial measured LB traction on both grids
agreed with the same reference pressure. At step 42,320 the fine run
had 40,304 particles and ROI pressure 108.07. Its total LB mass fell
22.33% during drive compared with a gain of 1.40% on the coarse grid.
Its reservoir mass fell 14.59%.

Over all 128 retained cycles, with pairs of fine samples averaged to
the common unit-width bins and the same 28 drive phases, the median MD
fundamental velocity amplitude fell from 0.05157 to 0.02173. The RMS
three-bin interface gaps rose from 0.00473 to 0.03201 on the left and
from 0.00606 to 0.01031 on the right. The fine run's minimum
reconstructed population was 0.00716 with maximum moment residual
1.11e−16. The run completed but changed the base pressure and mass
substantially and worsened continuity at matched sampling distances.

### Right extrapolation outlet on the original lattice

Build 5458836 ports lbmpy's `ExtrapolationOutflow` recurrence to the
host bridge for `MULTIXSCALE_RIGHT_EXTRAPOLATION_OUTFLOW=1` in US mode.
Build 5458833 failed on an ambiguous field index overload. The corrected
build uses waLBerla's index type. Existing generated sweeps are used for
collision and streaming. The outlet takes effect at the ultrasound switch
and preserves the wall during the unforced preparation.

Pure LBM probe job 5458838 uses dx=1 and a 40×20×20 box at 28 LB updates
per drive cycle. With drive amplitude 0.02 MD units, interior-plane
reflection amplitudes over x=33.5–37.5 were 0.055–0.059 for the outlet
versus 0.540–0.949 for the stationary wall. The 32-rank and one-rank outlet
pressure-density and velocity profiles matched at their stored precision.

Coupled trial 5458860 reused the original density-4 wide case, its DPD
seed, dx=1, and the paired face mode. Over the first 24 retained cycles,
the reflected/incident amplitude ratio at x=34.5–37.5 was 0.057–0.058
versus 0.66–0.99 with the wall. The x=33.5 sample is the coupling plane
and includes the coupling correction. Relative to the wall over the
same window, the three-bin RMS velocity gaps changed from 0.00500 to
0.00661 on the left and 0.00628 to 0.00556 on the right. Drive-only
lattice mass changed −0.78% with the outlet versus +0.61% with the wall.
The outlet reduces right-wall reflection. Outlet mass flux and coupling
sources must both enter the full conservation budget.

All three jobs 5458836, 5458838 and 5458860 completed with exit code 0.
The stronger pure LBM drive at amplitude 0.20 gave a reflected-to-incident
amplitude ratio of 0.055–0.059. The zero-drive case held rho=1 to file
precision with maximum absolute axial velocity 1.11e−16 in lattice units.

### Linear CBC/LODI versus extrapolation on dx=1

Build 5459633 and jobs 5459634 and 5459635 tested a planar linear
CBC/LODI outlet about rest at the original frequency. The bridge retains
the five relative incoming populations from extrapolation and rescales
their sum to enforce the incoming acoustic invariant at the boundary.
At zero drive the outlet held rho=1 to file precision and maximum
absolute axial velocity was 1.67e−16 in lattice units.

At interior pure-LBM probes the local ideal-impedance ratio was
0.070–0.096 for CBC versus 0.055–0.059 for extrapolation. The ratio
includes the difference between the ideal acoustic impedance and the
viscous, discrete lattice impedance. To independently estimate the
reflected mode, the pure LBM density and velocity harmonics were fitted
to damped forward and backward spatial modes with the complex
wavenumber estimated from the density data. At x=37.5 the fit gave
0.31–0.36% reflected amplitude for extrapolation, 4.65–4.83% for
linear CBC and about 85% for the wall. Two fitting windows and both
drive amplitudes gave the same ordering. The fit is documented in
tests/right_characteristic_outflow_20261119/spatial_reflection.txt.
This supersedes the earlier interpretation of the ideal-impedance
ratio as a direct estimate of the reflected mode in pure LBM.

In the coupled 24-cycle comparison, the same local ratio at right
reservoir probes was 7.1–9.6% for CBC versus 5.7–5.8% for extrapolation.
Drive-only total/reservoir lattice mass changes were −4.08%/−5.13%
versus −0.78%/−1.89%. The options were tested at the original forcing
frequency and with the same seed and interface corrections. The
extrapolation outlet remains preferred for these conditions. The
prototype is a linear planar projection and does not test generalized
or dispersion-matched CBC.

### Five-cell right sponge on dx=1

Build 5459644 and probe job 5459645 completed with exit code 0. The
opt-in `MULTIXSCALE_RIGHT_SPONGE_STRENGTH` applies a raised-cosine
blend of post-collision populations toward the reference-density rest
equilibrium over x=35–40 during ultrasound. The blend is applied before
halo exchange and streaming. It explicitly damps density and momentum.
The right termination is selected independently. See
[Xu and Sagaut](https://arxiv.org/abs/1203.6350) for LBM absorbing layers.

At the original drive amplitude 0.20, the spatial fit upstream of the
layer gave reflected amplitude 0.26% with extrapolation alone, 3.64%,
4.08%, and 5.03% with extrapolation plus sponge strengths 0.15, 0.35, and
0.60, and 5.15% with the wall plus sponge at strength 0.60. The
earlier weak-drive wall control gives 66.4% at the same x=34.5 reference.
The velocity harmonic at x=38.5 relative to x=34.5 fell from 0.844
with extrapolation alone to 0.334 with extrapolation and strength 0.60.
At strength 0.60 with no drive, the field held density 1 to file precision
and axial speed below 1.4e−16 lattice units. The five-cell sponge absorbs
the wave locally but increases the net reflected mode relative to the
extrapolation outlet alone. The tests use pure LBM and do not establish
the performance of longer absorbing layers or the coupled mass balance.

### Half-strength paired relaxation with the Sommerfeld-type outlet

Job 5459776 repeats the dx=1 density-4 coupled extrapolation run 5458860
with the same frozen build 5458836, DPD seed and drive. It uses
`MULTIXSCALE_PAIRED_FACE_RELAXATION=0.50` instead of 1.00.
All 2,240 face updates met the requested half-gap correction to
3.89e−16 velocity units with impulse cancellation within 6.97e−13 MD
momentum units. The peak inferred instantaneous post-correction gap was
0.09502, half the pre-correction peak.

| Quantity over matched runs | Relaxation 1.0 | Relaxation 0.5 |
| --- | ---: | ---: |
| Phase-averaged three-bin RMS left gap | 0.00661 | 0.04025 |
| Phase-averaged three-bin RMS right gap | 0.00556 | 0.02479 |
| Median MD fundamental amplitude | 0.05036 | 0.04730 |
| Driven total LBM mass change | −0.78% | −0.92% |
| Driven reservoir LBM mass change | −1.89% | −2.25% |
| Right probe ideal-impedance amplitude ratio | 5.66–5.83% | 5.71–5.94% |

Both velocity and probe comparisons use the same 24 retained cycles.
The right probe ratio uses ideal impedance and is not a direct
separation of incident and reflected lattice modes. Weaker relaxation
substantially worsens the interface velocity gaps in this case.

### Density and acoustic impedance of the extrapolation coupled case

The full-strength gain-1.0 case uses unit-mass DPD beads and maps LBM
reference density 1 to MD mass density 4. Over the same 24 retained
cycles, the MD density in the two-bin sampling slabs was 4.05548 left
and 4.04271 right. The two LBM planes beyond each reconstructed face
cell averaged 4.14436 and 4.13734 after conversion to MD units. These MD
slabs are 2.1–2.3% lighter. Gain 0.5 gives essentially the same density
comparison. The mean full-strength MD interior density was 4.05538.

The reference sound speeds are 6.86188 for LBM from the lattice mapping
and 9.75286 for MD from the approximate DPD EOS, in common MD units.
Together with the local density comparison they imply an MD/LBM
acoustic impedance ratio near 1.39. The DPD sound speed in this estimate
is not a measurement of propagation or phase lag in the coupled run.

### Paired face over-relaxation at gain 1.25

Build 5460074 adds support for gain in [0,2) in the paired face mode.
Other relaxation modes keep their previous upper bound of 1. The
unclipped over-relaxation update reverses the gap and leaves 25% of
its original magnitude. Job 5460075 used the same seed, Sommerfeld-type
extrapolation outlet, dx=1 and 24-cycle analysis window as job 5458860.
The diagnostic found a maximum error of 8.60e−16 from the prescribed
gap update and a paired momentum residual of at most 1.48e−12.

Three-bin phase-averaged RMS gaps were 0.00875 left and 0.01038 right
at gain 1.25, versus 0.00661 and 0.00556 at gain 1.0. The total LBM
mass change was −0.82% versus −0.78%. The right-reservoir local
ideal-impedance amplitude ratio remained near 6%. Around the interfaces
the MD-to-LBM density ratios were 0.978 left and 0.975 right after unit
conversion. Gain 1.0 gives the smallest gaps of the three gains tested.

### Three-plane tapered velocity correction

Build 5461386 and matched job 5461394 completed with exit code 0.
The test uses gain 1.0, the dx=1 Sommerfeld-type outlet and the same
24 retained cycles as the single-plane run 5458860. With the new taper,
the phase-averaged RMS second difference on the first three LBM planes
fell from 0.02279 to 0.00964 on the left and from 0.01682 to 0.00876
on the right. Of the next two three-point stencils, the largest RMS
after the change was 0.01116 on the left and 0.00647 on the right.
The cusp did not reappear at its former magnitude farther out.
The left phase-0.7 curvature remains −0.01237.

Across all 2,240 face updates, the inferred post-correction two-bin face
gap was at most 5.90e−16 in MD velocity units, and paired impulse residual
was at most 1.25e−12 in MD momentum units. The three-bin RMS velocity
gaps change from 0.00661/0.00556 to 0.00554/0.00650 left/right.
The median MD fundamental amplitude fell from 0.05036 to 0.04607.
Driven total LBM mass changed −0.47% versus −0.78%. Right reservoir
probes at x=34.5 and 35.5 are inside the tapered correction and cannot
be used to isolate outlet reflection. The local ideal-impedance ratio
on untouched planes x=36.5 and 37.5 stays near 5.7–5.8%.


## Coupled shear-rate sweep (2026-11-19)

Three 32-rank density-4 cases at `du_y/dx=0.002, 0.005, 0.010` were submitted using the taper-capable bundle and matched equilibrated start (jobs 5461895, 5461911, 5461913). Each targeted 300,000 MD steps. They were cancelled early after severe nonstationary drift: at the final recorded outputs, atom counts were 25,862/33,282/28,862, ROI pressures 26.15/72.06/42.49 versus initial 188.29, and ROI temperatures 0.637/0.217/0.426 versus initial 0.100. No steady viscosity fit is valid. Partial profiles, GIF, logs and exact conditions are in `tests/shear_rate_sweep_20261119/`.

The corrected stitched plot uses left LBM through its interface plane, MD only in the ROI, and right LBM from its interface plane. MD chunk velocities are ten-sample averages across the 1,000-step output window; LBM profiles are averaged at the same physical sample times before comparison. At step 20,000 the transient left/right `MD uy − LBM uy` gaps were 0.0383/0.0288, −0.0283/−0.0419, and −0.0301/−0.0267 for the three rates. The code has no tangential velocity constraint: the optional paired/tapered correction samples `atom->v[][0]` and modifies axial LBM PDFs, so it relaxes normal `ux`, not shear `uy`. OBMD separately computes tangential traction from `pxy` and distributes it to the buffers. The current unstable runs do not isolate whether tangential traction transfer itself has a sign/normalization defect. A paired tangential impulse correction should be evaluated only after the mass/pressure drift is controlled, and must retain the shared `Pxy` flux exchange.

The shear launcher explicitly unset the Sommerfeld-type extrapolation outlet. The bridge also gates open outflow on US mode. At shear step 20,000, the recorded LBM wall values at x=0.5 and 39.5 were respectively (−0.039, +0.039), (−0.0975, +0.0975), and (−0.195, +0.195) in MD velocity units, with zero normal velocity on both wall planes. Thus the positive input rates drove the left wall toward −y and the right toward +y. Left toward +y and right toward −y requires a negative signed shear rate.

### Paired tangential velocity relaxation

Build 5462347 rebuilt and froze LAMMPS and the bridge. The 200-step
solver runs in job 5462353 completed at gains 0 and 0.2. Its checker
stopped on a blank line in the profile. The corrected checker passed
on the saved output. Job 5462354 completed the 4,000-step comparison
with exit code 0. Both runs used 32 ranks at nominal rate −0.005
(left wall +0.0975, right wall −0.0975), with the shared traction
reconstruction followed by the optional paired tangential impulse.

Across 1,600 paired updates at gain 0.2, the maximum MD plus LB
impulse residual was 6.75e−14 in MD units and the minimum corrected
axial population was 0.04259. The maximum reconstruction residual
was 1.11e−16 at either gain. RMS velocity gaps extrapolated to the
same face fell from 0.02819 to 0.01156 for y and from 0.03079 to
0.01030 for z. Both cases started with 57,600 particles. At step
4,000 the control had 52,104 particles and ROI pressure 198.43.
The relaxation case had 47,814 particles and ROI pressure 149.30.
The startup improvement in velocity continuity coincides with worse
mass and pressure drift. These runs provide no steady viscosity fit.
Raw profiles, diagnostics and checker reports are in
`scaling_mar2026/tests/tangential_relaxation_20261119/`.

The single 50k shear run 5462386 and summary job 5462387 completed.
The signed wall rate was −0.020 and tangential gain 0.2. The core
gradient weakened after step 8,000, then recovered intermittently.
Mean gradient over steps 40,000–50,000 was −0.002385, with −0.004469
in the final 2,000-step window. At step 50,000, 34,700 particles
remained from 57,600 and ROI pressure fell from 188.29 to 80.44.
The changing base state precludes a stationary transport estimate.
See tests/tangential_relaxation_20261119/job-5462386/md_core_gradient.csv.

The separate 50k traction-only shear run 5462404 completed at −0.020
with all three velocity corrections disabled. Over the final 10k steps
the mean core slope was +0.0000363 versus −0.002385 at tangential gain
0.2. At step 50k the control retained 48,410 particles and ROI pressure
164.737, versus 34,700 and 80.44 with relaxation. See the core-gradient
CSV in tests/tangential_relaxation_20261119/job-5462404.

Warm stronger shear job 5462434 completed. Periodic equilibration at
kBT=1 measured T=1.00121 and p=189.16742 with rho=4, gamma=9 and
aij=117.59682. The 12k-step coupled run used rate −0.030 with all
velocity relaxation off. The central slope progressed from −0.00166
in the first 2k steps to −0.01888 in the final 2k, versus +0.000465
in the cold −0.020 control at the same step window. At 12k, warm
N=39,366 and ROI pressure=105.23 versus cold N=49,719 and p=180.51.
Temperature and wall drive changed together. The stronger response
coincides with stronger mass and pressure drift. Data in
tests/warm_strong_shear_20261119/job-5462434.

Warm shear with all velocity corrections used build 5462449 and
completed job 5462454 (200-step smoke and 12k-step comparison).
The new opt-in MULTIXSCALE_SHEAR_NORMAL_RELAXATION requires a positive
paired-face gain in shear. Paired x gain and tangential y/z gain were
both 0.2, with no taper. The matched warm seed and rate −0.030 came
from job 5462434. Across 7,200 paired face updates, maximum impulse
residual was 3.07e−12. The final 2k profile RMS gaps x/y/z fell
0.114/0.312/0.0700 to 0.0481/0.0287/0.0266. Core slope changed
−0.01888 to −0.03734. At 12k, N=49,373 and ROI pressure=170.86,
compared with 39,366 and 105.23 without relaxation. Both started
at N=57,600 and ROI pressure=188.95. No steady viscosity estimate.
Profiles and GIFs are in tests/warm_shear_all_relax_20261119/job-5462454.

Job 5462494 measured periodic warm DPD viscosity by momentum swaps:
mu=3.4438±0.0527, nu=0.86094±0.01316 in MD units (four block standard
errors). At equal reference density, matched lattice nu=0.0722803,
down from 0.166. The matched 12k run at rate −0.030 and gains 0.2
gave late left LB/MD/right LB slopes −0.01727/−0.03358/−0.01480
versus −0.00665/−0.03734/−0.00744 before matching. Final ROI pressure
179.90 and atoms 49,969 versus 170.86 and 49,373. The slope difference
shrank but the fluids still drift. See tests/warm_shear_viscosity_match_20261119.

Warm shear job 5462523 completed at lattice viscosity 0.065, about
10% below 0.0722803. Final 2k left LB/MD/right LB slopes were
−0.01687/−0.03231/−0.01713. Compared with the matched-viscosity case
the right slope moved closer to MD and the left changed little.
At step 12k, atoms=49,841 and ROI pressure=175.79. All component
pair checks passed. See tests/warm_shear_lower_viscosity_20261119.

Synchronized 5k-block averaging for job 5462531 was checked on the
completed 12k run 5462523. At steps 5,010–10,000 the three mean slopes
(left LB, MD, right LB) were −0.02601/−0.02515/−0.02660. During
10,010–12,000 they were −0.01687/−0.03231/−0.01713. The twofold
slope ratio is time dependent. See INTERFACE_MOMENTUM_AUDIT.md for
the raw versus viscous LBM stress convention.

The 100k warm shear job 5462531 completed with 10,000 synchronized
frames in twenty 5k blocks. Final-block left LB/MD/right LB slopes
were −0.01423/−0.03804/−0.01450. Final particle count was 39,794 and
ROI pressure was 109.76. See tests/warm_shear_100k_averaged_20261119.

Warm periodic gamma sweep 5462612 and analyzer 5462631 used the same
state and timestep as the gamma-9 calibration. At gamma 9, 18, 36
and 54 the measured kinematic viscosities were 0.8609±0.0132,
0.9993±0.0297, 1.2657±0.0257 and 1.6036±0.0536 in MD units
(four block standard errors). A descriptive fit over this range is
nu=0.7036+0.01637*gamma. The largest residual is 0.0272. The four
rates of shear were roughly 0.020–0.037 across the sweep. These
measurements do not justify extrapolating the fit far beyond gamma
54 or treating gamma as a correction for interface flux. At reference
density, matching gamma 54 would require lattice viscosity 0.1346.
See tests/warm_dpd_gamma_sweep_20261119.

Coupled gamma array 5462667 completed 12k for gamma 18/36/54 at
LBnu=0.065, kBT=1, shear rate −0.030 and paired gains 0.2. Late
left LB/MD/right LB slopes were −0.01802/−0.03406/−0.01980,
−0.02100/−0.03290/−0.01997 and −0.02491/−0.03228/−0.02384.
Gamma 54 had 50,102 particles and ROI pressure 185.89 at 12k.
Separate job 5462669 completed at gamma 9 and gains 0.1. Slopes
−0.01836/−0.03286/−0.01572 versus −0.01687/−0.03231/−0.01713 at
gains 0.2. RMS tangential gaps rose from 0.0271/0.0257 to
0.0330/0.0312 (y/z). Final N and ROI pressure fell from 49,841
and 175.79 to 47,181 and 160.52. Both campaigns saved figures and GIFs.

At gamma 9, build 5462688 and job 5462689 tested delivering all three
paired corrections as held OBMD buffer forces. The 200-step smoke
and 12k comparison completed. Every force increment sum matched the
opposite LB impulse divided by dtLB within 5.23e−11 MD force units.
The nominal traction load stayed separate. Final-window slopes
left LB/MD/right LB were −0.01462/−0.03269/−0.01770 vs direct-kick
−0.01687/−0.03231/−0.01713. Velocity gap RMS x/y/z increased
0.05148/0.02705/0.02567 to 0.05876/0.02952/0.02937. Final
N=50,006 and pressure=180.05 versus 49,841 and 175.79. A single
short realization does not establish a systematic pressure benefit.
See tests/warm_shear_obmd_relax_20261119 for source provenance and plots.

### Gamma-9 shear, routed relaxation controls (Nov 19)

Jobs 5462771 and 5462774 reused the seed, dt, forcing and executable of 5462689. Each completed a 200-step smoke and 12,000-step coupled run. Over the final 200 synchronized profile frames the reference (lattice viscosity .065, all gains .2) had left/core/right slopes −.01462/−.03269/−.01770 and RMS extrapolated y gap .02952. At .050 with the same gains, slopes were −.02100/−.03008/−.02186 and gap .02918. At .065 with only the normal gain .2, slopes were −.01460/−.02520/−.01167 and gap .14950. Thus tangential relaxation affects the speed of shear development and face continuity. The gradient mismatch survives its removal. These are transient, single-seed comparisons.

Over steps 10001–12000, differences of OBMD cumulative traction impulse and the integrated applied relaxation force give left/right signed y impulse pairs (traction, relaxation) of (1032.04, −94.90)/(−1027.01, −108.69) in the reference, (1124.99, 8.99)/(−1270.12, 88.35) at .050 and (785.15, 0)/(−748.86, 0) with tangential gain zero. These buffer loads exclude particle exchange and do not measure flux into the ROI. Force checks for both new runs closed within 5.6e−11. The physical lattice-link flux and independent MD control-volume balance remain open. The .050 setting corresponds to kinematic viscosity .596 in MD units, further from the independent .861 at reference density. It remains experimental. Test directories are warm_shear_obmd_nu005_20261119 and warm_shear_obmd_normal_only_20261119 under scaling_mar2026/tests.

For job 5462771, fitting the final synchronized frame at step 12000 separately over all visible bin centers gives slopes −0.019612 (left LBM, x=0.5–6.5), −0.032842 (MD ROI, 7.5–32.5), and −0.018733 (right LBM, 33.5–39.5). The previously reported ratio 1.40 used interior fits averaged over 200 frames and pooled the two LBM slopes. Using those same interior windows at step 12000 gives −0.020850, −0.031580 and −0.019524 respectively.

### Matched shear viscosity and flux check (Nov 20)

Job 5463888 in `scaling_mar2026/tests/warm_shear_matched_flux_20261120` completed 12k after a 200-step smoke, using the previous routed relaxation executable and seed, gamma 9 and lattice viscosity 0.0722803. This matches periodic DPD kinematic viscosity 0.86094 at reference density 4. Final interior slopes were −0.01627/−0.03478/−0.01314 (LB/MD/LB). Last 200 frame slopes were −0.01651/−0.03441/−0.01554. Over steps 10001–12000, bulk LB advection plus Newtonian shear estimates were 0.05321/0.05819 in MD stress units. Oriented OBMD shear loads per area were 0.13089/0.14844 and relaxation added +0.02056/−0.01585. These loads exclude particle exchange. The two 1000-step MD core stress estimates were 0.17445 and 0.08006. ROI net accumulation per area and time was −0.03389. Approximate whole-MD impulse balance gave observed 127.40 versus −117.90 nominal plus 244.52 relaxation, with residual +0.78 before integration endpoint corrections. Actual force handoff matched within 8.19e−12. Bulk estimates and reconstructed face moments do not resolve the actual per-face link exchange or separate MD ROI face fluxes. The mismatch in the bulk versus imposed loads is consistent with the known raw-moment convention concern and cannot isolate its contribution from buffer storage or transients.

### Population-based tangential load (Nov 20)

Build 5463909 and Slurm array 5463911 completed successfully on 32 ranks per test. Both passed 200-step smoke runs and completed 12k MD steps at gamma 9 and lattice viscosity 0.0722803. In the common late window (OBMD steps 10001–12000, source updates 10000–11990), the original mode (array task 0, directory job-5463916) streamed mean xy flux 0.050269/0.049544 across the left/right LBM reservoir cuts while applying nominal OBMD traction 0.130890/0.148444. The population-driven mode (task 1, directory job-5463911) streamed 0.099356/0.101476 and applied 0.099355/0.101476, agreeing within 2.7e-7 at the precision of the cumulative OBMD logs. Its separate relaxation contributed 0.04389/0.04345 in the same flux orientation. Time-averaged interior slopes changed from −0.01651/−0.03441/−0.01554 to −0.02995/−0.02741/−0.03078 in LB/MD/LB order. The new mode is opt-in. It pairs the nominal OBMD loads to LBM link momentum with a one-interval handoff. This measurement does not close the larger budget across the intervening reconstructed layer and MD buffer or establish steady-state agreement.

### Shared target imposed on LBM reservoir arrivals (Nov 20)

At gamma 9 and lattice viscosity 0.0722803, build 5463930 tested the raw-moment shared target in array task 5463931_1. The post-stream population edit imposed it to within 5.0e-15 MD stress units. The final 2k nominal xy loads were 0.46093/0.54952, and the separate relaxation contributed −0.49883/−0.66921. Late interior slopes were −0.14105/+0.00450/−0.15514 (left LB/MD/right LB). This version is unsuitable for the shear benchmark.

Build 5463942 and task 5463943_1 used the mean of the pre-edit streamed shear and MD sample as the common target. The 200-step smoke and 12k run reached a maximum shared-traction residual of 4.0e-15. The late mean LB xy transfers were 0.09496759/0.09796896 and OBMD nominal loads were 0.09496762/0.09796923, including cumulative log rounding. The separate relaxation contributed +0.04440/+0.03488. Late interior slopes were −0.02844/−0.02806/−0.02853 and RMS uy face gap was 0.03070. Results and component PNGs/GIFs are under `scaling_mar2026/tests/shared_link_target_20261120/job-5463943`. Both switches are opt-in. The combined overlap momentum budget and steady-state convergence remain unverified.

### Shared normal flux in ultrasound (Nov 20)

Build 5463994 and jobs 5463996/5463997 compare the latest tapered ultrasound setup at gamma 9, kBT 0.10, nmd 10, dx 1, drive amplitude 0.20, and the same right extrapolation outlet. Both start from the same equilibrated DPD sample, equilibrate coupled for 2k steps and drive for 40 cycles with 24 retained. Use `MULTIXSCALE_IMPOSE_NORMAL_FLUX=1` with post-stream mode. The target averages the pre-edit streamed Pxx and MD slab flux. The bridge edits the five reservoir arrivals equally and takes the matching mass from rest to implement a normal boundary impulse without a cell-mass source. It checks positivity. The existing inner reconstruction and velocity relaxation still act independently.

Control maximum effective link to target residual was 14.512 MD stress units. Right-side coherent amplitudes were 1.768 (streamed) and 2.423 (target), with phase shift 27.6 degrees. The revised run reaches 5.68e-14 maximum effective link residual, and the OBMD nominal cumulative force ledger agrees within 2.55e-4. Mean target stresses moved from 195.31/195.72 to 189.78/189.99. At phases .25 and .75, absolute nearest-bin jumps improved from 0.0130–0.0156 to 0.0033–0.0059 while the MD median fundamental amplitude dropped from .04607 to .02845. The three-bin extrapolated gap worsened at the left .75 phase (.00251 to .00637). Driven total LB mass drift changed from −0.47% to −1.13%, and reservoir drift from −1.55% to −1.35%. Thus the nominal exchange matches, while acoustic transmission and the full overlap/MD balance remain open. Results are under `scaling_mar2026/tests/normal_link_flux_20261120`.

Damped fits for 5463996/5463997 use synchronized velocity harmonics, one frame per LB update, omitting MD buffers. The main window drops 24 of 40 driven cycles and averages the final 16. Fits with 16 or 28 discarded cycles confirm the MD phase speed is stable. In the MD core (x 9.5–30.5), a forward and backward wave with common attenuation give original/revised c=11.6175/11.6392 and alpha=.006756/.006321 per MD length. Relative residuals .0050/.0078 versus .352/.214 for a single wave. Fitted backward-to-forward amplitude ratios at x=9.5 are .364/.206. Phase speeds estimated separately on the five-bin LBM sides are sensitive to the wave model and the boundary layers. The fitted MD damping accounts for about 12–13% decay of the forward mode over the fitted 21 MD length units, with similar damping in both runs. This coupled fit does not measure the intrinsic DPD sound speed or separate interface losses from inlet and outlet effects. Data, script and figure are in normal_link_flux_20261120.

### Ultrasound with sound-speed candidate aij=56.4 (Nov 20)

The exact uncoupled EOS sweep (Slurm 5464566, 16 ranks) used kBT=0.1, gamma 9, densities 3.7–4.3, and aij 56.4. A quadratic fit to pressure versus density around rho=4 gives dp/drho=47.0753 and isothermal DPD sound speed c=6.8611. EOS pressure at rho=4 is 91.7819. The candidate matches the old pressure-based LBM speed near 6.86 only if the old pressure reference remains in use.

The fresh-seed coupled ultrasound run used a 40x20x20 box, nmd=10, gamma=9, kBT=0.1, drive amplitude 0.20, 16 discarded cycles, and 24 retained cycles. Equilibration at aij=56.4 gave T=0.100082 and p_ref=90.3577. The current time conversion derives dt=dx/[nmd*sqrt(3*p_ref/rho_MD)], so this pressure change also lowers the mapped LBM speed to 4.7528. DPD EOS speed is then 44.36% above mapped LBM speed, even though aij=56.4 matches the previous LBM speed at p_ref near 188.4. The pressure and time mappings are coupled in this setup. Changing aij alone does not preserve both pressure consistency and the intended acoustic speed.

The coupled MD central-ROI phase fit over x=10.5–29.5 gives c=7.8581 with relative harmonic fit residual 0.0386. It is 14.53% above the uncoupled EOS speed and 65.34% above the mapped LBM speed. This is the speed fitted from a finite, coupled, reflecting run, not an intrinsic DPD EOS measurement. Phase PNGs show propagating waves in both domains. Same-position oscillatory face gaps at phases 0.25/0.75 are within 0.0096 in the three-bin comparisons. Paired interface impulse residual is at most 2.05e-12, and shared normal-flux target residual is 4.27e-14. These conservation checks do not remove the sound-speed mismatch.

Artifacts are in `scaling_mar2026/tests/us_aij564_20261120/`: EOS fit `dpd_sound_speed_20261120_a564/sound_speed_fit.json`; phase PNG, time-profile PNG, and first-eight-cycle GIF under `shared/`. Ultrasound production completed through step 13200. Slurm job 5464578 ended nonzero only in postprocessing because the analysis expected `thermal_pxx.out` at the equilibration directory root. The file was copied from the completed equilibration subdirectory, and the phase plot, GIF, stress analysis, and speed comparison were regenerated successfully. The submission script now stages the file before postprocessing and uses the case-specific sound-speed comparison.

### Independent pressure and acoustic mapping at aij=56.4

Build 5465823 and coupled job 5465824 completed with exit 0. The opt-in
offset was -97.943672 in MD units. The configured LBM sound speed and the
periodic isothermal DPD EOS fit agree at 6.861147. The unforced final
500-step mean face tractions were 93.950/92.874 versus seed reference
90.358. The shared normal link residual was at most 5.68e-14 and the
driven OBMD cumulative ledger agreed within 2.17e-4 in stress units.
The central MD driven spatial fit gave speed 7.967 and relative residual
0.069. The configured LBM speed was not independently measured by a
pulse. The drive period stayed at 280 MD steps, so the change in timestep
also changed the physical frequency from 0.294 to 0.424 cycles per MD
time. This comparison does not isolate the effect of the pressure shift.
The phase PNG, startup GIF and diagnostics are in
`scaling_mar2026/tests/us_pressure_offset_20261120/shared`.

Pressure-offset gain comparison 5465854 changed the paired relaxation
gain from 1 to 0.8 with the same initial seed, timestep, drive, and code.
Over 24 retained cycles, the left near-face slope difference RMS dropped
from 0.02402 to 0.02187 while the three-bin extrapolated velocity jump RMS
rose from 0.00800 to 0.01823. The MD median drive harmonic fell from
0.03556 to 0.02925. Keep gain 1 for the baseline. Both the slope and jump
metrics should be tracked in any subsequent change to the stencil.

Six-plane left taper job 5465864 reused the pressure-offset setup at gain 1.
Across the 24 retained cycles, the three-to-six-plane change reduced the
left near-face slope difference RMS from .02402 to .01541, LBM curvature
RMS from .02346 to .01580, and three-bin jump RMS from .00800 to .00735.
The MD median harmonic increased from .03556 to .03800. The maximum
paired impulse residual was 2.08e-12 and the normal flux residual was
5.69e-14. Outputs and comparison script are in
`scaling_mar2026/tests/us_pressure_offset_wide_left_20261120`.

### Acoustic calibration and OBMD buffer relaxation

Jobs 5465933 and 5465939 measured homogeneous longitudinal waves with the
frozen six-plane build. The driven 80x20x20 LBM at 0.4244 cycles per MD
time gave c=7.0399 at the original mapping and c=7.9571–7.9577 after
retuning. Periodic 96x12x12 DPD at rho=4.12059, T=0.1, aij=56.4, and
gamma=9 gave c=7.9780–7.9784 for mode five (frequency about 0.416), using
fit windows ending at times 4, 6, and 8. Mode six gave c=7.986–8.008.
These ranges are fit-window sensitivity, not confidence intervals.

Coupled job 5465937 kept physical drive frequency, physical LBM shear
viscosity and the OBMD relaxation time fixed. The new timestep and the
pressure offset changed together. The central MD phase fit gave c=7.889.
Left slope difference RMS fell .01541 to .01288, while the three-bin
jump increased .00735 to .00806. Core mean MD density fell 4.121 to 3.949
and the final MD particle count was 51407 vs 52668. The driven net
OBMD load agreed with the shared normal target within 8.7e-5.
The acoustic calibration is promising, while the density shift and the
remaining jump need further work before adopting the new setup.

Job 5465932 increased only the OBMD replenishment time tenfold. Its
velocity, LB profiles and MD mass ledger were byte-identical to the
six-plane baseline. Zero insertions occurred in both. Eq. 19 of
Delgado-Buscalioni and De Fabritiis (2007) is a different correction.
During the original retained window, with no particle events, net MD
crossing was inferred per side from buffer count differences. The
drive harmonic magnitudes were 4.278/1.913 beads per LB update
compared with 7.162/3.162 from an extrapolated continuum rho*u forecast.
This forecast uses plane means and is not the actual streamed lattice
mass. Retuned buffers had deletion events, so the same count-only
estimator cannot isolate their per-face crossings. A controlled Eq. 19
trial needs signed MD crossing and actual signed lattice mass
diagnostics to avoid adding the flux twice.

### Taper on the MD side of the left interface

Build 5465960 and run 5465977 used the retuned pressure-offset case
with a six-plane left LB taper. Opt-in MULTIXSCALE_TAPER_LEFT_MD_RELAXATION
applies the opposite impulse over four left ROI bins with weights
1, 1, 2/3, 1/3. The two-bin face estimate retains unit response to
the kick; the impulse uses the total weighted mass. Across 24 retained
cycles, the first two MD curvature RMS values decreased .02498/.01338
to .01109/.00708 and the left three-bin face jump decreased .00806
to .00545. The near-face slope mismatch changed .01288 to .01313.
Paired impulse residual was 2.08e-12 and shared normal flux residual
5.69e-14. See tests/us_pressure_offset_md_taper_20261120.

Bare retuned control 5466015 disabled interface velocity feedback and
suppressed OBMD replenishment with tau=1e12. Open buffer deletion,
shared Pxx, pressure offset and outlet remained active. In 24 retained
cycles the left MD curvature fell .01109 to .00458, and the first-bin
drive harmonic residual relative to the MD core fit fell .04162 to
.00230. Meanwhile the three-bin face jump rose .00545 to .19857 and
the MD median fundamental amplitude fell .05489 to .02246. This
controlled comparison isolates a strong effect of the feedback on the
near-face bump and the velocity jump. See tests/us_pressure_offset_bare_20261120.

Six-bin MD cosine taper (build 5469671, US 5469672) retained the
retuned four-bin case's seed, mapping, forcing and two-bin face
estimate. Across 24 cycles, left MD curvature RMS fell from .01109
to .00898 and the near-face slope mismatch from .01313 to .01199.
The three-bin face jump rose from .00545 to .00582. The core-fit
first-bin harmonic residual rose from .04151 to .04546; the
correction smoothed local curvature while extending the deviation.
Subtracting the recorded mass-normalized kick shows that the
first-bin deviation was already present before the kick in both
runs (.04280 and .04690). Paired impulse and shared normal flux
residuals were 3.47e-12 and 5.68e-14. Results are in
`scaling_mar2026/tests/us_pressure_offset_md_cosine_20261120`.
Keep the four-bin taper as the reference for face continuity.

Matched gain 0.95 run 5469700 completed 24 retained cycles with the
four-bin MD taper. Compared with gain 1.00, left MD curvature RMS
changed .01109 to .01070, slope mismatch .01313 to .01311, and
three-bin face jump .00545 to .00646. The first-bin residual from
the interior wave fit did not decrease. The 2007 paper's section
III.C uses an averaging window equal to the coupling interval
and references the continuum-only relaxation in the 2005 paper.
Its effective coefficient alpha*r_w differs from our direct
fraction of the face velocity gap.

### Left normal velocity-gradient trial, 2026-11-20

Compared the four-bin MD taper (5465977) with left gradient gain 0.05
(5469810) at the same physical parameters and initial state. Synchronized
fundamentals from cycles 17–40 show common-face quadratic derivative mismatch
amplitude 0.04436 vs 0.04399. The difference is smaller than the four-cycle
block standard error of about 0.001 in each run (six blocks, one seed). First
MD bin deviation from the fitted damped core wave increased 0.04162 to
0.04448. At x=20.5 amplitude changed 0.06425 to 0.06639 and phase -70.95
to -69.13 degrees. The shared normal flux target was imposed to 5.69e-14
in both runs. Left imposed stress harmonic amplitude changed 1.2722 to
1.2159. Gradient-only maximum net impulse 5.66e-14; maximum change in the
two-bin face velocity 1.68e-17. Do not adopt this option as the reference.
Under tests/us_gradient_diagnostics_20261120, measure.py and compare.py
produce the synchronized gradients, density-continuity comparison, fitted
wave residuals, block summaries and figures. The short left LBM segment has
no independent uncorrected interior window.

### Matched ultrasound frequency sweep, 2026-11-20

Jobs 5469818 and 5469817 changed the reference driven frequency from 0.4244
to 0.1061 and 0.8488 cycles per MD time unit. Both used the verified four-bin
taper binary and the same piston amplitude 0.20, seed, timestep and grid.
Cycles 17–40 gave first-MD-bin harmonic deviations 0.01068, 0.04162 and
0.09334 in increasing frequency order. Using only cycles 33–40 gave 0.00996,
0.04035 and 0.09550. The representative core velocity amplitudes were
0.07760, 0.06425 and 0.02370 and left normal stress amplitudes were 2.3826,
1.2725 and 0.5723. Reconstructed mean left velocity-kick powers were
-2.16, +35.97 and +26.66 in MD energy/time units. Kick work excludes OBMD
traction, particle turnover and DPD work. The high-frequency loss in core
amplitude coexists with positive kick work and larger fitted acoustic attenuation.
See tests/us_frequency_sweep_20261120 for analysis and plots.

At f=0.1061, job 5471008 used a 120×10×10 box, 46,400-particle periodic
seed equilibrated for 20,000 steps, and kept dx=1 and five-cell buffers.
After 16 discarded cycles, the 24-cycle fit over x=12.5–107.5 gave c=7.921
and wavelength 74.65. Core number density was 4.1747 versus 3.9464 in the
40×20×20 reference. At x=20.5, wall-relative phase was −91.84° versus
−88.00°. The first-bin residual was .00851 versus .01068 with freely
fitted speeds, .01054 versus .01058 with fixed c=7.98. Both length and
cross-section changed. See us_frequency_sweep_20261120/long.

The matched long-box zero-offset control (5471010) reused the exact seed
and executable of 5471008. At lattice density one the raw mapped pressure
increased from 90.36 to 245.94. The step-10 normal flux matched targets
168.2846 and 168.2678. The next streamed momentum constraint detected a
nonpositive population during unforced startup, before ultrasound began.
This establishes sensitivity to the reference pressure at the chosen
initial density, timestep and coupling settings.

At the same low frequency job 5471016 moved interfaces to x=30 and 90
in the 120×10×10 box. The periodic 28,000-bead seed equilibrated for
20,000 steps. In cycles 17–40, MD sound speed was 7.89 and MD core density
4.0780. Relative to the original interfaces, first-bin deviation rose
from 0.00871 to 0.01193 with matched core fitting windows, while final
eight cycles gave 0.01052 and 0.00993. Phase drops across the adjacent
bin pairs at the new interfaces were 4.54 and 3.90 degrees. See
us_frequency_sweep_20261120/long_lbm for plots and numerical results.

OBMD sensitivity in the 30/60/30 acoustic geometry used the same seed
and binary. Reference/alpha .55/alpha .85/tau×10 first-bin deviations
were .01193/.00679/.01161/.01659 (last eight .00993/.00522/.01264/.01707).
Core densities were 4.0780/4.0765/4.1970/4.0773. At alpha .85, the
28,000-particle system had 90,618 insertions and 90,623 deletions over
steps 22400–53200. Shared flux residual remained 2.84e-14 in all cases.
The input alpha sets nbuf and multiplies it again inside OBMD.

At alpha .55, jobs 5471029 and 5471030 tested tau 0.00420739 and
0.00210369 with the same seed and geometry. Relative to nominal tau
0.00841478, first-bin deviations increased from .00679 to .00768 and
.00883, with the same ordering in the final eight cycles. Core densities
stayed within 4.076–4.082 and flux residuals were 2.84e-14. These are
single-trajectory results at f=0.1061.

### Solvated bonded gel proof of concept

A 2925-bead, 3500-bond gel network was equilibrated in a periodic pure
DPD bath and inserted into the 30/60/30 configuration with solvent-only
gaps. Corrected jobs 5471071, 5471070 and 5471072 ran at f=0.05305,
0.10611 and 0.21221. After eight discarded cycles, 12 retained cycles
gave fractional thickness amplitudes 1.179%, 0.830% and 0.263%.
Upstream probe-normalized amplitudes were 0.00408, 0.00308 and 0.00185
per MD pressure unit. This is the response of this geometry to the
total local probe pressure, including reflections. Network bead IDs
remained intact and outside the buffers. Gel chemistry and poroelastic
relaxation are uncalibrated. See tests/us_frequency_sweep_20261120/hydrogel.

Job 5471131 replaced the regular gel with a connected random geometric
network spanning both transverse periodic directions. Its fluid-derived
positions and 3810 short bonds retained a slab after equilibration,
with x bounds 48.06–72.15. Squared axial bond direction means were
0.3183, 0.3414 and 0.3403. At the nominal frequency, mean marker
thickness was 22.493 and amplitude 0.19283 (0.857%). The original
3500-bond gel gave 0.830%. Topology and bond count both changed.

Job 5471873 increased only polymer–solvent DPD gamma from 9 to 36 in
the disordered gel, reusing the exact seed. In common cycles 9–20,
fluid/gel/high-drag forward power proxies were .520/.691/.546 and
reflection .0215/.0080/.0344 using lattice density and velocity in the
reservoirs. Downstream pressure amplitudes were 2.318/2.438/2.098.
Gel/high-drag mean MD ROI pressures were 91.95/84.16, so the result
combines changes in propagation and operating state; missing forward
power is not a direct material dissipation measurement. Gel midpoint
amplitudes were .0736/.0669 with free motion. See gel_drag_results.txt.

Gel mechanics controls at solvent–polymer gamma 36 increased
polymer–polymer gamma from 9 to 36 (5471918), or halved harmonic
bond K from 15 to 7.5 (5471917). Neither reduced transmission:
reference/PP/soft power proxies .546/.743/.569 and reflection
.0344/.0137/.0404. The PP case also raised mean MD ROI pressure
from 84.16 to 93.84. Solvent mass fractions inside moving gel
markers were .6914/.6912/.6917 for equal-mass beads. No change in
conservative repulsion was made.

### Independent hydration and axial bond-drag tests

Cross repulsion 56.4/61.4/66.4 gave gel solvent mass fractions
.69147/.68862/.68734 and power transmission .691/.536/.524. Reflection
was .008/.045/.034. Two independently equilibrated variants were
5472286 and 5472287. Bond damping used verified build 5472289.
Periodic 1% box strain test 5472290 gave work per unit volume
.002513/.002188/.002448 for gamma 0/4/12. The remap omits affine
velocity in the dashpot, so explicit moving gel grips were tested in
5472302. Their work per nominal gripped volume was
.005184/.003815/.005959, with gamma12 gain dropping from 15% to 3%
using only the final six cycles. Coupled transmission at gamma12
fell by 5.8 and 15.3 percentage points for the thick and thin
slabs, respectively, against their own paired controls. Changed mean
pressures and independent thickness realizations prevent inferring a
material absorption coefficient. See GEL_ABSORPTION_TESTS.md.

### Gel-localized longitudinal damping demonstration

A phenomenological loss operator applies tapered internal axial
impulses to mixture velocities in a 24-unit moving gel window. Build
5472334 and audit 5472340 verify the exact kinetic-energy ledger, net
momentum, rank agreement and zero-coefficient control. Same-seed
driven cases 5472336/5472335/5472337 at f=.106106 and coefficients
0/300/900 gave reservoir power transmission .691/.241/.222 and
reflection .008/.085/.149. At 300 the drive-frequency share of
local removal was 5.973 MD energy/time or 34.6% of estimated
incident. Quiet-background subtraction gave 4.525, or 26.2%,
and 4.162 over the final six cycles. Quiet subtraction is unreliable
at 900, where mean pressure and background removal differ between
runs. This is a loss demonstration without a tissue or temperature
calibration. See GEL_LONGITUDINAL_DAMPING.md.

Wider gel run in a 160×10×10 box used 30-unit LBM sections and the same
f=0.106106 and artificial viscosity 300. Matched wide off/on cases
5472427/5472425 transmitted 49.36%/7.27% and reflected 3.50%/3.23%.
The narrow damped control 5472428 transmitted 27.52%. Local coherent
sink fractions narrow/wide were 31.84%/49.82%. The wide piston-off
run 5472426 had differing mean pressure and background loss, yielding
14.66% by subtraction. The wide/narrow cases use independently
generated networks and physically different taper lengths.

The initial DPD glycocalyx pilot compared identical slit wall models
with 0, 4 and 8 beads per chain at period 9.6. At matched solvent
acceleration the direct lower wall load decreased with chain length,
while anchor load increased. Solvent count differs due to bead
replacement. Slip length and wave propagation remain unvalidated.
See tests/glycocalyx_dpd_20261121/README.md.

### Production periodic ultrasound inlet comparison

Array 5478145 compares two inlet closures on the same equilibrium seed, 160×10×10 lattice, 30/40/30 partition, and Sommerfeld-type right extrapolation. Both complete 18 periods at piston amplitude 0.20. Over cycles 7–18, the first three axial velocity harmonics are 0.20000, 0.10312, 0.10554 with the old wall plus equilibrium-PDF velocity overwrite, and 0.20000, 0.20443, 0.20859 with the on-site reconstruction. The latter uses the existing interior PDFs, infers inlet density, and reconstructs only missing arrivals. The minimum monitored interface PDF was 0.023603 and the maximum normal traction residual 5.68e-14 in both cases. Production ultrasound on CPU, double-precision periodic transverse geometry selects the new archived build 5478144. The old boundary remains available for comparison and slit runs retain their separate wall options.

### Production shear, hydrogel and uncoupled OBMD cases

The new production suite is under `scaling_mar2026/tests/production/`. The pure-solvent equilibrium uses the 160×10×10 periodic-transverse box (faces 48 and 112), run 5478044. In steps 12k–16k, mean MD ROI density, temperature and pressure are 3.78442, 0.10087 and 79.55, distinct from the initial reference density 4 and pressure 90.34. The late mean values are comparable between halves of that window, which does not establish exact combined mass conservation. Use the accompanying scaling guidance before choosing a fixed timed state. Dedicated standalone OBMD array 5478037 used no LBM fix. Across all three 20k-step trials its insertion/deletion ledger reconciles to independent particle counts, with actual insertion in the 1450-target branch.

The periodic shear cell is 40×20×20 with faces 12 and 28. At the same drive and weak velocity feedback, 24k-step results at lattice viscosities 0.065 (5478061) and 0.045 (5478173, array 5478171) give late left-LBM, MD and right-LBM gradients −0.01929/−0.04493/−0.01841 and −0.02495/−0.03714/−0.02437. The selected 0.045 run has minimum face PDF 0.01739. Lower-viscosity trials approach PDF positivity limits, with 0.0275 eventually nonpositive. The improved slopes leave a traction mismatch and are not a measured common viscosity.

Production gel array 5478175 reran thicknesses 0, 12, 24 and 48 from the matching original seeds using the verified acoustic inlet. Its fixed box is 240×10×10, with interfaces 72 and 168. The monitored minimum face PDF across all four is 0.02443 and normal handoff residual is 5.7e−14. The drive-coherent modeled damping power over cycles 9–16 is 10.36, 17.94 and 19.08 MD energy/time at thicknesses 12, 24 and 48, with two-cycle block standard errors 0.10, 0.34 and 0.25. These correspond to 19.8%, 33.4% and 47.1% of estimated inlet power. The LaTeX plots, pressure and bond-virial GIF and notebooks are linked in the production README.

### Production shear and gel response follow-up

Shear array 5478217 reduced the nominal drive to −0.0075. Shared streamed
traction at lattice viscosity 0.065 or 0.0722803 tracked the imposed target
within 4.3e−15 before aborting on a negative face population after update
17,340 or 20,620. The equal-viscosity control at 0.065 completed with a much
steeper MD profile. A separate production-rate scan at lattice viscosity
0.045 completed with DPD gamma 36 and 54 (array 5478395). Against gamma 9,
the late mean absolute slope gap dropped 25% and 28%, respectively. The
last five thousand steps still show a mismatch and the simulation retains
an MD particle deficit. Transport calibration and full interface momentum
balance are open. See the production shear README and diagnostic tables.

Gel arrays 5478214 and 5478215 use the production 24-unit gel and drive. With
the bond spring constant held fixed, reducing the modeled longitudinal
viscosity from 300 to 150 increases fractional volume amplitude from 1.065%
to 1.128%. Increasing polymer count from 2,925 to 3,218 at viscosity 150
increases it further to 1.213%, while core drive-harmonic bond virial RMS per
bead decreases from the reference 0.05085 to 0.04368. Both runs reach
24,320 steps with positive monitored face populations and shared normal
traction residual 5.68e−14. New true-scale location strips, binned stress
phase maps and cycle-eight-onward volume plots are linked from the
production gel README. The comparison uses one realization per case.

### Production Couette geometry and late-profile bands

The archived production Couette faces are 11 and 29, confirmed independently
from the generated MD ROI deck and the LBM region labels. Array 5478474
reduced lattice viscosity to 0.041 and 0.043 at DPD gamma 36 and the same
wall drive. Both cases completed but widened the late slope gap compared
with 0.045. In array 5478476 the intended 12 and 28 faces yielded
nonpositive face populations at gamma 9 and 36. The plotting updates mark
the actual MD span and show sample SD from the five matched profiles in
the final 5,000 MD steps. See the production shear README for results.

### Shared-link shear through 24,000 steps

Array 5478487 reproduced the archived 7–33 MD geometry of job 5463943
byte for byte through 12,000 in the MD velocity, LBM profile and
streamed traction files. It finished with positive monitored populations
(minimum 0.01983), but mean regional slopes over steps 22,001–24,000
were −0.02108/−0.03411/−0.02258 compared to
−0.02850/−0.02806/−0.02854 over steps 10,001–12,000. Two full-drive
11–29 production cases at the same lattice viscosity 0.0722803 failed
on nonpositive face populations after traced updates 7,480 and 20,080
with paired/tangential gains of 0.20 and 0.10. The comparison does not
isolate geometry from seed effects between the two setups. See the
production shear README and shared-link follow-up plots.

### Drastic LBM viscosity reduction in production shear

At unchanged DPD gamma 9, drive −0.030 and faces 11/29, array 5478512
lowered the 0.045 lattice viscosity to 0.020, 0.012 and 0.006 without
shared-link forcing. All three reached negative face populations, with
last traced updates 16,860, 14,950 and 13,730, respectively. In the shared
steps 8,001–13,000 window the mean LBM–MD slope gaps were 0.03652,
0.04843 and 0.05211 against 0.00831 at 0.045. See the production shear
README and matched-time plot. The 0.045 setup remains selected.

### Higher LBM viscosity in production shear

Array 5478568 completed at lattice viscosities 0.0722803, 0.090 and 0.120
with the reference seed, drive and coupling options. The late mean
absolute LBM–MD slope gaps were 0.02636, 0.03083 and 0.03679 against
0.01248 at 0.045. Populations stayed positive and their monitored minima
increased from 0.01739 to 0.02282, 0.02163 and 0.02257. The independent
DPD viscosity at reference density is close to the 0.0722803 mapping,
but this case still shows MD particle loss and a late pressure of
224.13. The reference viscosity stays at 0.045. See the production
shear README and bulk flux estimates.

## Historical campaign notes through 21 November 2026

- Literature review qualification: the 2007 scheme explicitly accounts for signed mass crossing, unlike our OBMD occupancy control. This is a formulation difference and conservation diagnostic target, not evidence that explicit mass injection is required for the original stress-driven code, which transmitted waves. Preserve original wave transmission as the functional baseline. See docs/coupling/FLUX_LITERATURE_REVIEW.md.
- Characteristic US sweep (tests/us_nmd_sweep_20261118): nmd25 job5454521 and nmd20 job5454692 failed on nonpositive face populations. nmd32 and nmd50 supplied all 64 retained cycles. Measured-only velocity plots are in the case roots.
- Post-stream follow-ups: 40×10×10 job5457813 completed with 8 sampled cycles. Face populations stayed positive (minimum 0.01215), but LB reservoir mass fell 23.9% during drive and adjacent-bin fundamental velocity differences were 0.0631/0.0587 left/right. This is a smoke test, with no stationarity claim.
- Post-stream nmd20 job5457814 reached step 127040 with 128 matched retained cycles. Legacy/current plot comparison found left oscillatory gaps about −0.036/+0.038 at phases 0.25/0.75 after extrapolation to the same face. See REIS_INTERFACE_REVIEW.md. nmd1 job5457818 was cancelled after unforced instability (dt 0.07282, ROI T ~386 at step 50 and negative face populations). See VALIDATION.md.
- Experimental acoustic characteristic interface in the bridge: opt-in during US, shared Pxx and a separate LB normal momentum correction. Build 5454250 and 64-rank smoke 5454251 completed exit 0 under tests/us_acoustic_interface_20261118. Four-cycle median MD harmonic rose 0.00682→0.01538 versus the matched post-stream reference. Velocity gap persists and the switch transient is unresolved. Paired MD–LB exchange remains outstanding. See REIS_INTERFACE_REVIEW.md.
- Müller–Plathe job 5454211 completed exit 0. DPD kinematic shear viscosity at gamma=2/4.5/9 is 1.802/1.810/1.867 in MD units, with a weaker drive at gamma=4.5 giving 1.828. Mapped LB shear viscosity is 2.279. DPD bulk attenuation remains unmeasured. Raw runs and summary under tests/dpd_muller_plathe_20261118, see VALIDATION.md.
- US audit: after cycle mean subtraction, left LB–MD velocity jump at quarter/three-quarter phases is −0.029/+0.028 (legacy) and −0.033/+0.035 (post-stream). OBMD receives the previous shared Pxx to log precision. The five-PDF face solve is exact but leaves velocity unmatched and rewrites mass without a paired MD transfer. See REIS_INTERFACE_REVIEW.md.
- Coupling recheck: fused MD sampler preserves the old sums. Post-stream reconstruction and face velocity cache correction are opt-in and marked *** multixscale. Build 5453546 and f32 A=0.10 control 5453556 and post-stream 5453553 completed exit 0 in tests/us_post_stream_20261118. MD ROI median drive amplitude 0.00397/0.00525, driven LB reservoir 0.05575/0.05182. No clear restoration of acoustic transmission. See REIS_INTERFACE_REVIEW.md.
- Short-wave small-box tests f32/f24 (periods in LB updates), jobs 5451718/5451719, under tests/us_short_waves_20261118. Nominal phase budgets 6.99/9.31 wavelengths. Velocity-only live comparison against layered analytical solution. See docs/coupling/REIS_INTERFACE_REVIEW.md. Prior A=0.05 case finished with 24 sampled cycles and a marked LB–MD velocity amplitude difference at both faces.
- US wave results: A=0.1 live plot current_waves.png at the test root. Cycles 7–18 show a right-wall pressure antinode consistent with reflection. Small-box amplitude 0.05 comparison job 5450974 adds direct MD pressure bins in tests/us_cycle_average_small_a005_20261118.
- Smallest-box US follow-up in `scaling_mar2026/tests/us_cycle_average_small_20261118/`. Build 5450683 completed. First run 5450706 stopped in the smoke checker because box.yaml was missing. Measured smoke piston velocities match the prescribed phase. Added the link and submitted retry 5450774. Same-process EQ to US switch preserves both fluids. Stationarity screen after 100k or 200k unforced steps before driving. Particle count is reported without gating the drive, per user guidance. Passed the relaxed screen at 100k and switched to US in place, A=0.1 and f=0.0536411. At 309.5k steps 16 driven cycles were complete. Cycle averages of particle count and ROI stress trace rose from 396755 and 195.15 (cycle 1) to 442093 and 261.83 (cycle 16). ROI T stayed near 1. Final plan is 6 discarded cycles and 24 retained cycles at 16 phases.
- Small MD-only seed equilibrated at rho=3, N=436224, final-window p=188.5714 and T=1.00028. Earlier small coupled V3 EQ at 64 ranks is not stationary at 10k. Last two 2500-step means: LB rho 1.00361→1.06967, MD ROI rho 3.09124→3.09910, N 403492→403384, T_ROI 1.00642→1.00255. See VALIDATION for normal stresses and pressure conventions.
- Prior US examples 5449790–5449793 completed. Single-cycle profiles are noisy. In prior f100, OBMD deletions account for the count decline. Review new unforced screen and phase figures before drawing acoustic conclusions.
- Velocity profile timing audit: MD has an extra setup frame at step 0. The sweep and reduced smoke output strides match after setup. Plotters use complete paired cycles directly and log shared step and physical-time ranges. See VALIDATION.md.
- Combined cold US job5457933 completed: nmd10, amplitude0.20, relaxation0.50, dtMD0.00728347 at fixed dtLB and 128 retained cycles. MD velocity amplitude0.03036; same-face left gaps −0.01153/+0.00810 and right −0.01803/+0.01999 at phases0.25/0.75. Case tests/dpd_interface_sensitivity_20261119/nmd10_relax050_amp020; plot, comparison and GIF available.
- Combined low-setting US job5457953 completed128 retained cycles: kBT0.01/nmd5/amplitude0.20/relaxation0.50; dtMD0.014579, dtLB0.072895. Min reconstructed PDF0.01487; MD velocity amplitude0.02536. Same-face left gaps −0.01188/+0.00960 and right −0.01275/+0.01141 at phases0.25/0.75. Homogeneous slab stress RMS0.525/0.625; total LB mass drift−9.71%. Similar ~10% mass loss in nmd10/kBT0.1 predecessor. Plots/GIF at tests/dpd_interface_sensitivity_20261119/nmd05_kbt001_relax050_amp020. Startup failures5457951 (bad data symlink) and5457952 (nmd settings assertion after successful EQ) preserved; causes corrected before successful run.
- GIF generator now starts at the first complete ultrasound cycles and samples long cycles to about32 frames/cycle. Regenerated sensitivity plus warm/cold GIFs; files begin at the drive switch, not the final cycles.
- Gamma9 nmd10 job5458150 completed128 cycles against gamma4.5 job5457933: velocity amplitude0.02793 vs0.03036 and mixed gaps; drive-only total/reservoir LB mass drift improved−14.47%/−15.13%→+1.70%/+2.60%. Fresh gamma9 EQ T0.100219,p188.345. Full continuum-side relaxation job5458153 has best velocity match (amplitude0.03233, left gaps−0.00041/+0.00471, right+0.00253/+0.00299) and drive-only mass+0.34%/+1.48%, but its LB impulse has no equal MD reaction. OBMD tau×10 job5458172 reduced mass drift to−0.92%/+0.37%, with no velocity improvement. Single-alpha buffer target job5458152 had severe churn (57,704 insertions/58,983 deletions) and mass drift−12.84%/−14.58%; retain alpha-twice target. Fourth-moment closure smoke job5458151 was worse than second-order in matched first8 cycles. Paired full-strength job5458430 completed128 cycles with MD/LB impulse cancellation≤2.9e−13, but larger same-face gaps and mass drift(+2.74%/+3.47%) than alternatives; not selected. No independent LBM density relaxation: five incoming PDFs already have five constraints.
- nmd1 fixed-small-step diagnostic job5458080 failed in its unforced stage by step10: with dtMD=dtLB0.003641, cLB158.56 vs DPD EOS11.27, initial LB traction inferred as75428.6 MD units vs MD stress~188, shared target37807.9, min PDF−0.05535, and ROI T803.7. First attempt5458068 lacked an equilibration file for provenance and was corrected before retry. Case tests/dpd_interface_sensitivity_20261119/nmd01_kbt001_relax050_amp020_dt0003641. Prior nmd1 job5457818 was unstable at dt0.07282. Neither is a physically matched comparison; matched nmd1 needs grid refinement or timestep-decoupled coupling. See VALIDATION.md.
- GIF generators now animate the first two complete driven cycles, sampled to ~32 frames per cycle; sensitivity, warm/cold, and million-step GIFs regenerated from ultrasound onset.
- Warm/cold traction audit: conversions and OBMD Pxx handoff verified to file precision. Jobs5457925/5457926 completed cold nmd40 or relaxation0.50 tests. Both million-step jobs5457909/5457910 later failed on invalid face states after hundreds of cycles. GIFs now show drive onset. See VALIDATION.md.
- Temperature comparison jobs5457917/5457918 completed at kBT1 and0.10 after initial seed coefficient failures (5457915/5457916 preserved). Periodic references calibrated pressure before US. Homogeneous MD slab RMS fell2.29–2.36→1.18–1.21; cooling improved shared-stress coherent/residual ratios but did not cure velocity mismatch. See VALIDATION.md.
- Million-step 40×10×10 attempts5457909/5457910 used nmd20 with α0.20/0.50. Both failed on invalid LBM face reconstruction before 1M driven steps. The stored GIFs were regenerated to start at the first driven cycles.

- Longer matched 40×10×10 US comparison completed exit0: control5457881 and α=0.20 job5457882 under tests/buscalioni_velocity_relaxation_long_20261119. Both plots include all 128 retained cycles. Left oscillatory gaps at phases 0.25/0.75 changed from −0.063/+0.044 to −0.011/+0.011 (three-bin extrapolation); MD median drive amplitude 0.0127→0.0170. Frozen build5457869.
- Continuum-side normal relaxation following Delgado-Buscalioni and De Fabritiis (2007), §III.C: optional, extrapolated velocity feedback only on LB after the shared traction solve. Build5457869 passed. Matched 40×10×10 jobs5457877–5457879 reached 11680; auxiliary plot import repaired and results recovered. Fraction 0.20 narrowed the left gap but reduced the MD amplitude and increased the right 0.75 gap. Case tests/buscalioni_velocity_relaxation_20261119. Earlier paired jobs5457866–5457868 invalid due to stale callback stride. See REIS_INTERFACE_REVIEW.md.
- Reis face closure option: MULTIXSCALE_SECOND_ORDER_FACE uses averaged transverse Πyy/Πzz alongside shared traction. Host translates to equivalent kernel targets, with generated code untouched. Build5457852 and smoke5457853 completed exit0. Max moment residual 1.11e−16, min PDF 0.01881, reservoir mass drift −12.70% versus −23.91% control. Velocity mismatch persists. Case tests/reis_second_order_face_20261119. See REIS_INTERFACE_REVIEW.md.
- Nov 19 interface audit: internal post-stream face edits add mass and impulse without a paired OBMD update. The US left outer wall resets all PDFs at stationary-wall density, while the right reflects. See docs/coupling/INTERFACE_MOMENTUM_AUDIT.md for the per-face ledger and job5457814 evidence. The case watch_wave.sh refreshes velocity_wave.png every 120 s while data arrive.

- Paired face velocity mode `MULTIXSCALE_PAIRED_FACE_RELAXATION` uses instantaneous two-bin extrapolation on both sides and exchanges equal and opposite applied impulses without changing LB density or raw second moments during the correction. Second-order transverse stresses supply compatible fourth-moment targets. Build5458627, smoke5458628 and matched128-cycle job5458629 completed exit0 under tests/paired_face_relaxation_20261119. Added impulse residual ≤2.46e−13, two-bin full-cycle peak 5.83e−8 in stored profiles, three-bin full-cycle peak 0.01182 (quarter-cycle peak 0.00978), drive LB mass +1.09%/+2.13% total/reservoir, and shared traction reconstruction residual 1.11e−16. Full link/OBMD flux conservation remains open.

- Density-4 test5458720 completed128 cycles (nmd10, gamma9, kBT0.10, full paired face). aij117.59682 gave periodic p188.38433 vs density-3 p188.34498. Full-cycle three-bin RMS gaps improved 0.00571/0.00506→0.00523/0.00359 (left/right), with similar MD amplitude. Coupled final-window ROI pressure rose177.82→216.37. Drive LB mass −0.05% total/−2.39% reservoir; coherent traction mismatch persists. See VALIDATION.md and tests/paired_face_relaxation_20261119/rho4_pressure_matched.

- Wide density-4 job5458779 40×20×20 completed 128 retained cycles with 57,600 initial beads, 32 ranks and frozen paired-face build5458627. MD velocity residual RMS 0.03312→0.02285 vs 40×10×10. Three-bin RMS gaps left/right 0.00473/0.00606, with mixed changes. Eight-cycle buffer-free GIF and ten phase plots in tests/paired_face_relaxation_20261119/rho4_wide_yz20.

- Fine-grid job5458789 completed128 cycles at dx0.5, same 40×20×20 physical box, DPD seed, MD timestep, drive frequency, sound speed and physical viscosity. At drive onset pROI127.22 vs196.74 coarse; drive total LB mass −22.33% vs+1.40%. Matched-width 3-bin RMS gaps 0.03201/0.01031 vs0.00473/0.00606 coarse. Case tests/paired_face_relaxation_20261119/rho4_wide_dx05. Right acoustic characteristic outlet is feasible as a separate bridge prototype. See INTERFACE_MOMENTUM_AUDIT.md.

- Right extrapolation outlet uses lbmpy recurrence in CPU bridge, US-only opt-in MULTIXSCALE_RIGHT_EXTRAPOLATION_OUTFLOW=1. Corrected build5458836, pure-LB probes5458838 and coupled24-cycle dx1 test5458860 all exit0. Pure-LB reflection amplitude 0.055–0.059 vs wall 0.54–0.95 at interior probes, same profiles at 1 and32 ranks. Coupled outlet 0.057–0.058 at x34.5–37.5 vs wall 0.66–0.99. Original dx1 40×20×20, density4, same seed. Case tests/right_extrapolation_outflow_20261119; 8-cycle coupled GIF available. See VALIDATION.md.

- Linear CBC/LODI dx1 build5459633, pure-LB probes5459634 and 24-cycle coupled5459635 completed. Spatial mode fit at x37.5 gives pure-LB reflection amplitude ~0.33% extrapolation vs ~4.7% CBC and ~85% wall. The earlier ~6% extrapolation ratio used ideal impedance and overstates pure-LB reflection. Coupled local ratios 7.1–9.6% CBC vs5.7–5.8% extrapolation, total LB mass −4.08% vs−0.78%. Keep extrapolation for the tested drive. Case tests/right_characteristic_outflow_20261119.

- Five-cell right sponge build5459644 and pure-LB sweep5459645 completed exit0 on dx1. At x34.5 spatial reflected amplitude is 0.26% extrapolation alone, 3.64–5.03% extrapolation+sponge, 5.15% wall+sponge, 66.4% earlier weak-drive wall. Rest held to file precision. Opt-in MULTIXSCALE_RIGHT_SPONGE_STRENGTH; keep extrapolation for low reflection. Case tests/right_sponge_20261119.

- Half-strength paired relaxation with Sommerfeld-type outlet job5459776 completed 24 retained simulation cycles. Same dx1 seed/build as5458860. Three-bin RMS gaps left/right rise0.00661/0.00556→0.04025/0.02479. Right-reservoir ideal-impedance ratio stays near6%; driven total LB mass −0.92% vs−0.78%. Case tests/right_extrapolation_outflow_20261119/coupled_dx1_relax050.

- Paired face gain1.25 build5460074 and job5460075 completed 24 retained cycles with dx1 Sommerfeld-type outlet. Three-bin RMS gaps0.00875/0.01038 vs gain1.0 0.00661/0.00556. Gain1.0 MD face slabs rho4.055/4.043 vs LB4.144/4.137 in common units; estimated acoustic impedance ratio MD/LB~1.39 from approximate MD EOS. Case tests/paired_face_overrelaxation_20261119/coupled_dx1_relax125.

- Three-plane taper build5461386 and matched job5461394 completed exit0. Gain1 dx1 Sommerfeld outlet. Nearest-LB curvature RMS left/right 0.02279/0.01682→0.00964/0.00876, inferred two-bin closure≤5.90e−16. Three-bin gaps0.00554/0.00650 vs0.00661/0.00556. Left phase0.7 residual remains. Opt-in MULTIXSCALE_TAPERED_FACE_RELAXATION=1; figures/GIF in tests/paired_face_taper_20261119/coupled_dx1.

Docs: docs/coupling/{ARCHITECTURE,PHYSICS,BUILD_HPC,VALIDATION,SCALING}.md; SOURCE_AUDIT_20261117.md,HOST_OPTIMIZATION_20261117.md,HOST_OPTIMIZATION_V2_20261117.md,HOST_OPTIMIZATION_V3_20261117.md.
- Coupled shear sweep jobs5461895/5461911/5461913 (rates0.002/0.005/0.010, 300k target) stopped early for severe atom loss and T/pressure drift; no stationary viscosity fit. Stitched time-matched profiles/GIF in tests/shear_rate_sweep_20261119. This sweep used traction exchange alone. See docs/coupling/VALIDATION.md.
- Opt-in shear-only paired uy/uz relaxation implemented. Build5462347 and 4k comparison5462354 completed. Gain0.2 reduced y/z face gap RMS0.02819/0.03079→0.01156/0.01030, with impulse residual≤6.75e−14. Atom count and ROI pressure at step4000 worsened versus the control (47,814/149.30 vs52,104/198.43). No viscosity fit. See VALIDATION.md and tests/tangential_relaxation_20261119. Stronger shear5462367 at −0.020 reached8000: core slope −0.000127/−0.001944 for gain0/0.2, with worse mass/pressure at gain0.2. See INTERFACE_MOMENTUM_AUDIT.md. Direct handoff jobs5462373/5462374 verified exact OBMD reads at zero and both signs of shear after startup. Long shear5462386 and analysis5462387 completed50k at −0.020, gain0.2: final10k gradient −0.002385, particle count34,700 and ROI pressure80.44. Force audit5462409 matched achieved LB moments and actual OBMD force sums. Separate gain0 job5462404 completed50k at −0.020 with core slope +0.0000363, N48,410, ROI pressure164.74. Warm stronger shear5462434 at kBT1, rate−0.030, gain0 reached12k: final2k core gradient−0.01888, N39,366, ROI pressure105.23. Warm matched all-component gain0.2 job5462454 completed12k: core slope−0.03734, N49,373, ROI pressure170.86; plots and GIFs saved. Warm DPD viscosity and matched LB job5462494 measured nu0.86094±0.01316 and used LBnu0.07228. Slopes moved closer; see VALIDATION.md. Job5462523 completed12k at LBnu0.065: left LB/MD/right LB slopes −0.01687/−0.03231/−0.01713. See VALIDATION.md. Job5462531 targets100k with synchronized 5k-block averages at LBnu0.065. Periodic warm gamma sweep5462612 and analyzer5462631 measured nu0.861/0.999/1.266/1.604 at gamma9/18/36/54. Job5462531 completed100k; final 5k slopes −0.01423/−0.03804/−0.01450. Coupled warm gamma5462667 completed at gamma18/36/54, LBnu0.065. Gamma54 gave slopes −0.02491/−0.03228/−0.02384. Weak gain0.1 job5462669 completed at gamma9, with similar slope gap and greater slip and mass loss. Routed OBMD relaxation build5462688 and test5462689 completed12k at gamma9; force error≤5.23e−11, slope match did not improve.
- Gamma9 shear controls 5462771/5462774 completed 12k. Lower lattice viscosity .050 improved transient slope ratio to 1.40 from 2.02. Disabling only tangential relaxation at .065 increased y face RMS gap .0295→.1495 and left slope mismatch. Routed correction reached ~10% of late signed traction impulse in 5462689. Physical link/ROI flux balance remains open. See VALIDATION.md.
- Matched gamma9 shear job5463888 completed12k at lattice nu0.0722803. Force handoff verified. Oriented nominal OBMD loads 0.131/0.148 versus LB bulk flux estimates 0.053/0.058 MD units. Full interface balance remains open. See VALIDATION.md.
- Build5463909 and paired tests5463911 completed. Original OBMD shear loads were 2.6/3.0 times the measured LBM link flux. Opt-in streamed shear traction matched nominal OBMD loads within 2.7e−7 and brought slopes closer. MD ROI and overlap flux budgets remain open. See VALIDATION.md.
- Shared shear target: raw target test5463931_1 over-drove reservoirs and flattened MD. Revised build5463942/test5463943_1 used pre-edit link shear averaged with MD; 12k slopes −.02844/−.02806/−.02853, link-target residual4e−15. PNGs/GIFs saved. See VALIDATION.md.
- Normal link ultrasound build5463994 tests5463996/5463997. Opt-in normal exchange matches shared traction to5.7e−14; control max14.5. Nearest-bin gaps fell but MD amplitude .0461→.0285. Full acoustic validation remains open. See VALIDATION.md.
- Exact aij56.4 EOS job5464566: cDPD6.861 at rho4; fresh p_ref90.358 yields mapped cLB4.753. Coupled 40x20x20 US completed to step13200 (production outputs recovered from postprocessing exit1, Slurm5464578), 24 retained cycles. Central MD phase fit c7.858 (residual0.039). PNGs/GIF and speed/flux diagnostics in tests/us_aij564_20261120; aij-only change does not retain the old matched c because p_ref also controls dt.
- Pressure mapping review: density and velocity units give the existing multiplicative stress conversion. A proposed isotropic reference offset allows independent EOS slope matching at aij56.4. See PHYSICS.md. Implementation and simulation validation remain open.
- Opt-in MDLBM pressure_offset_md implemented for post-stream shared normal flux. Case tests/us_pressure_offset_20261120 sets cLB6.861147 and offset−97.943672 at measured p90.357681, reusing the equilibrated aij56.4 seed. Build5465823 and EQ/US5465824 completed exit0. Normal residual5.68e-14, driven MD fit c7.967 vs mapped cLB6.861. See VALIDATION.md.
- Pressure-offset gain comparison5465854 reached13200 with 24 retained cycles. Gain1→0.8 reduces left slope mismatch RMS .02402→.02187 but increases three-bin face jump .00800→.01823 and lowers MD harmonic .03556→.02925. Keep gain1. See tests/us_pressure_offset_gain080_20261120.
- Opt-in MULTIXSCALE_WIDE_LEFT_FACE_RELAXATION extends the tapered paired LB correction from 3 to 6 left reservoir planes. Build5465863 and matched US5465864 reached 24 retained cycles; left slope RMS .02402→.01541 and three-bin jump .00800→.00735. Results in tests/us_pressure_offset_wide_left_20261120.
- Six-plane US regional phase fits: MD core c7.965–7.980 across fit windows and averaging periods (two damped waves). Right LB c5.79–6.64 with same model, window-sensitive; left LB reaches fit bound in two windows. Regional results in tests/us_pressure_offset_wide_left_20261120/regional_phase_speeds.txt.
- Single damped sinusoid across six-plane US LBM–MD–LBM gives c8.507, attenuation .02973 and relative harmonic RMS .383 over 24 cycles without piston; including piston gives c8.860 and RMS .508. Fit PNG and script in tests/us_pressure_offset_wide_left_20261120.
- Acoustic refs5465933: homogeneous driven LBM c7.040 at f0.4244, periodic DPD at rho4.1206 longitudinal mode6 c7.986–8.008. OBMD tau×10 job5465932 reproduces baseline MD/LB profiles and mass record byte for byte. Retuned coupled job5465937 at fixed physical frequency and viscosity: uncoupled checks5465939 cLB7.957 and cDPD7.978; coupled MD c7.889, slope mismatch .01541→.01288, core rho4.121→3.949. Eq.19 signed-crossing feedback is separate from OBMD occupancy relaxation.
- Left MD taper trial uses four ROI bins with kick weights 1,1,2/3,1/3 and weighted-mass normalization, reusing the two ROI bins for the face estimate. Build5465960 and matched retuned US5465977 reached 24 retained cycles. MD edge curvature .02498→.01109, left three-bin jump .00806→.00545. See VALIDATION.md.
- MD-taper bump is drive-coherent and confined to four corrected bins: harmonic residual from interior damped-wave extrapolation .04162/.02058/.00869/.00410 at x7.5–10.5, .00037 at first uncorrected bin x11.5. Both 12-cycle halves show the pattern. See left_md_harmonic_residual.png in the MD taper case.
- Bare coupling control job5466015 completed 24 retained cycles: first-bin harmonic residual .04162→.00230, three-bin jump .00545→.19857, MD median amplitude .05489→.02246. Ran with retuned sound mapping, shared normal traction and outlet. All interface velocity feedback disabled and OBMD tau set to 1e12 to suppress replenishment requests; open-buffer deletion remains active.
- MD cosine taper trial widens the left kick to six ROI bins with unit two-bin face response and the existing weighted-mass impulse balance. Build5469671 and US5469672 reached 24 cycles: curvature .01109→.00898, face jump .00545→.00582, first-bin harmonic residual .04151→.04546. Both profile widths are dx. Keep four-bin reference.
- Gain0.95 with four-bin MD taper (5469700) gave little change in left slope or curvature and increased face jump .00545→.00646. See VALIDATION.md and tests/us_pressure_offset_md_gain095_20261120.
- Left gradient gain .05 trial 5469810 (plots 5469811) preserved momentum and the face velocity, but common-face slope mismatch .04436→.04399 was below block uncertainty and first MD bin core-wave residual increased .04162→.04448. Four-bin velocity-only taper stays reference. See VALIDATION.md and tests/us_gradient_diagnostics_20261120.
- Matched frequency sweep jobs 5469818/5469817 completed. At f .1061/.4244/.8488 left first-bin residual .01068/.04162/.09334, core velocity amplitude .07760/.06425/.02370, MD left kick power −2.16/+35.97/+26.66. Final eight cycles reproduce trend. See VALIDATION.md and tests/us_frequency_sweep_20261120.
- Low-frequency 120×10×10 run 5471008 completed 53,200 coupled steps after 20,000 periodic EQ steps. MD fit c7.921, density 4.1747, first-bin residual .00851 versus .01068 short box (.01054/.01058 at fixed c7.98). See tests/us_frequency_sweep_20261120/long.
- Long low-frequency zero-pressure-offset control 5471010 failed during unforced startup after the completed step-10 update. Initial raw LBM normal flux 245.94 vs MD ~90 shifted the first shared target to ~168.28. Next constraint detected a nonpositive population. See tests/us_frequency_sweep_20261120/long_no_offset.
- Low-frequency LBM30/MD60/LBM30 test 5471016 completed 53,200 coupled steps on 120×10×10. MD wave speed 7.89, first-bin deviation .01193 (.00993 final eight cycles), phase change −4.54° and −3.90° across left/right sampled face pairs. See tests/us_frequency_sweep_20261120/long_lbm.
- OBMD sweep in 30/60/30: jobs 5471017/5471019/5471018 finished. Reference/alpha .55/alpha .85/tau×10 left wave residual .01193/.00679/.01161/.01659. Alpha .55 also improves final eight cycles while preserving core density. Alpha .85 caused ~90,600 inserts and deletes each in the measured interval. See us_frequency_sweep_20261120/buffer_results.txt.
- Shorter tau tests at alpha .55 (5471029/5471030) completed. Nominal/half/quarter tau left kink .00679/.00768/.00883; final eight .00522/.00588/.00685. Best tested alpha .55, tau .00841478. See frequency sweep short_tau_results.txt.
- Best buffer case alpha .55 nominal tau: launch GIF and exponential decay fit in buffer_alpha055/shared. Full-box single-wave spatial decay .002258 per MD length (24-cycle fit); MD core with reflection .001377. Longer discard sensitivity in fit report.
- Bonded DPD gel pilot 5471070–5471072 complete in tests/us_frequency_sweep_20261120/hydrogel*. Swollen marker thickness ~21.5; strain at f .05305/.10611/.21221 is 1.179/.830/.263%. Nominal case has synchronized stress-colored particle and ux GIFs. See VALIDATION.md and gel README.
- Disordered gel 5471131 completed. 2925 positions sampled from fluid, 3810 short random bonds, transverse winding rank 2. Nominal acoustic thickness amplitude .19283 on mean22.4929 (.857%). Network figure and updated GIFs in tests/us_frequency_sweep_20261120/hydrogel_random.
- Polymer–solvent gamma36 gel 5471873 complete. Solvent/gel/high-drag receiver pressure 2.318/2.438/2.098; forward power ratios .520/.691/.546 across matched cycles9–20. Higher-drag ROI mean pressure also shifted from91.95 to84.16. Three-panel GIF in frequency sweep.
- Gel mechanics jobs 5471918 (polymer–polymer gamma 36) and 5471917 (harmonic K 7.5) completed. Reference/PP/soft forward power proxy .546/.743/.569; solvent mass fraction .6914/.6912/.6917 inside moving markers. See gel_mechanics_results.txt.
- Independent gel tests: Aps 56.4/61.4/66.4 gives solvent mass .69147/.68862/.68734 (5472286/5472287). New harmonic/dpd verified build 5472289. Grip loss gamma0/4/12 .005184/.003815/.005959, final six gamma12 gain 3%. Thick T .691→.633, thin .593→.441 with gamma12, so no monotonic thickness law (5472294/5472299/5472300). See GEL_ABSORPTION_TESTS.md.
- Gel longitudinal-loss demonstration complete. Fix gel/longitudinal verified build5472334/audit5472340. At eta0/300/900, T=.691/.241/.222 and R=.008/.085/.149. Eta300 locally removes 34.6% of inlet power at drive frequency, 26.2% via quiet subtraction. Strong case has higher reflected power and inconsistent quiet subtraction. See GEL_LONGITUDINAL_DAMPING.md and gel_bulk GIFs.
- Added gel scalar pressure phase plot and GIF in us_frequency_sweep_20261120. Uses synchronized MD trace pressure and converted LBM EOS pressure over cycles9–20. Added damping impulse is tracked separately in the power ledger.
- Presentation views: gel_pressure_overlay.{png,gif} overlays all damping cases on common axes, gel_beads_and_bonds.png uses the equilibrated network snapshot, and gel_bulk comparison labels describe sound getting through and echoing back.
- Added 32-frame gel_velocity_overlay.gif using common axes and matched drive phases for all three longitudinal-loss settings.
- 160×10×10 hydrogel jobs 5472425–5472428 complete after seed 5472422. Wide control/narrow damped/wide damped T=.494/.275/.073 and R=.035/.008/.032. Drive-coherent local loss narrow/wide=.318/.498 of inlet. See GEL_WIDER_BOX.md, gel_wide figures and GIFs.
- Matched gel-free 160-unit control 5473025 complete. Solvent forward amplitude fit decay .001808 per MD length (final six .001682), ~92% amplitude retained over48 units. Receiver u amplitude .06915. See gel_wide_with_solvent_amplitude.png and gel_wide_solvent_results.txt.
- Added code-specific profiling draft to scaling_mar2026/deliverable/Sections/profiling.tex, included in Section3. Verified timing table against frozen V3 CSVs. Explicit bounds on interpretation of Modify, cadence/payload ledger and instrumentation plan. TeX engine unavailable on login environment.
- Profiling builds 5473169/5473184 and benchmarks 5473171–5473174, 5473181, 5473186, 5473188: LBM advance 1.886/.283/.267 ms per update at 32/1024/2048 EQ, .337 ms at 32 ultrasound. OBMD deletion MPI 4.77→10.72 s per 5000 steps, >99% of deletion time. Figures integrated in deliverable profiling.tex; PDF rebuild pending TeX engine.
- DPD-only glycocalyx slit 5473556_0, 5473559_1/2 complete. Bare/short/long lower-wall harmonic direct loads 224.9/190.3/160.1, anchor loads 0/24.1/40.8, total vector amplitudes 224.9/213.5/197.9. Periodic body-force drive, no propagating wave. See tests/glycocalyx_dpd_20261121.
- Glycocalyx presentation updated with complete-chain tracking, phase-aligned DPD velocity GIFs and PyMOL bead–bond close-up with faded rear chains. DPD array 5473597 doubled drive .07→.14, long-brush harmonic anchor load 40.82→81.43.
- Experimental coupled slit walls built in 5473626. Corner normal stress recovers uniform reference 90.35768; unforced bare scans 5473628, 5473636 and 5473641 show severe solvent gain across all tested buffer targets. Weak-drive array 5473730, piston off versus 0.02, gained about 31% in both cases over 3840 steps. Driven brush and GIF remain unvalidated. See docs/coupling/SLIT_WALLS.md and coupled_equilibrium_drift.png.
- Smooth DPD slit calibrated separately in wall_calibration arrays 5473908/5473909. Cold kBT=.1 slip unresolved (strong layering or weak curvature); brush force residual 0.3%. Warm kBT=1 yielded b≈−.077±.044 at gamma8, closest to nominal no-slip. Coupled ledger build 5473897/test 5473899 reconciles MD insertion/deletion and shows both LB reservoirs and MD gain mass without drive. See docs/coupling/SLIT_WALLS.md.
- Opt-in Buscalioni-inspired mass closure build 5473957 uses actual MD crossings at common ROI cuts and reconciles LB storage via rest populations. EQ tests 5473967/5474283 closed mass to trace roundoff, 20k final pressure 90.77, min monitored PDF .02142. Weak bare ultrasound test 5474288 (build 5474287) completed six cycles; combined +7.04 MD units attributable to measured exterior exchange, budget closes to trace roundoff. Corrected fixed-bead-wall array 5474302 completed 12 cycles for bare and long .20 plus long .35. Maximum profile budget error .021 MD mass units and minimum PDF .02108. Left LB kink traced to the face and adjacent concentrated traction increment; second moments 5474311 gave negative PDFs, spreading mass 5474314 worsened kink. Matched ultrasound-onset ablation 5474334 confirmed active mass feedback amplifies startup face kink; removing it caused severe mass and pressure drift. See docs/coupling/SLIT_WALLS.md.
- Periodic-transverse cylindrical stone pilot in tests/kidney_stone_periodic_20261121. Array 5474403 completed fluid controls and elastic FCC cylinder at f=.1061/.2122 without slit mass correction. No fluid detected in sampled solid cores, min face PDF .02356, normalized spatially averaged core tension P95≈2.18/2.22. 3D cutaway GIF and rotation fit added; xz tilt −.314° before drive, final +.750° and +.328°, GIF velocity shading removed.

### Production Couette impulse and occupancy tests (22 November)

Array 5478622 varied the nominal tangential force support between the entire four-cell buffers and inner/outer one- or two-cell supports. The maximum left/right slope difference versus MD was 0.02965–0.03317 in the last 5k steps. The outer one-cell support sometimes emptied. With the same full buffers and viscosity, array 5478665 showed that a measured link load alone leaves an additional direct MD velocity-relaxation impulse. Zero gain allowed extrapolated face velocity jumps of order 0.3.

At fixed gain 0.10, array 5478695 deducted the direct MD kick from the measured link impulse, optionally including the change in momentum in the reconstructed LB plane. Over steps 24,001–48,000 the mean absolute gap across disjoint 6k blocks was 0.03087 for nominal traction, 0.01104 for measured link alone, 0.00236 with the kick deducted and 0.00211 with the layer storage also deducted. The prescribed per-update interface impulse was independently verified from the applied OBMD particle forces in the 32-rank smoke tests. The corrected slopes can coexist with residual interface slip or off-reference pressure. The [shear case](../../scaling_mar2026/tests/production/solvent/shear/README.md#shear-traction-force-support-and-buffer-occupancy) contains the plots, exact settings, alpha tests and longer second-seed validation.

At the second DPD seed, 5478754 maintained reservoir-mode bulk slope agreement throughout 96k. Its final-half mean gap across eight 6k blocks was 0.00216 (SD 0.00118). Interface jumps −0.0170/−0.0210 and final-window ROI density 4.583 and pressure 252.2 remain. Layer-inclusive gain .10 reached a smaller gap at 48k but a larger gap of 0.00767 in its final 5k window (5478770). Higher OBMD alpha runs 5478700 reached their requested buffer occupancy but depleted the core and strongly increased insertion/deletion activity. The reproducible production shear reference and canonical scaling configuration were kept separate from these validation modes.

### Closed Couette deletion-impulse validation

Current frozen build 5478831 with opt-in OBMD event, applied-force and LB raw-PDF diagnostics. Two 200-step smoke conditions (5478827) and an untraced driven reference (5478828) verified the ledgers and preserved six output traces exactly. Driven and zero-wall-speed runs 5478833 each completed 48k. Both returned the removed momentum to the matching MD buffer in the final window to roundoff. The driven run reached late central pressure 216.00 versus 192.92 in the zero-wall-speed control. The geometrically matched LB plus MD ROI volumes gained mass in both runs. The recorded LB layer mass change during reconstruction plus relaxation was +2082/+290 in the final window, while net flux from the numerical LB continuation was −2623/+3180. The full report separates these changes from MD ROI crossings and LB links adjacent to the wall planes. See scaling_mar2026/tests/shear_deletion_budget_20261122/comparison.txt.

### Pressure-ended, traction-driven Couette test

Build 5480886 and smoke 5480887 verified EOS end pressure 189.06017 MD and tangential flux targets to numerical precision. With stock OBMD alpha .90, 5480888 held MD ROI pressure near 189.8 through 24k, while normal flow persisted. Three identical startups with prescribed stresses .10, .025 and zero (5480893/97/96) hit nonpositive inner populations at 31,570/33,050/34,210. The outer reconstructions stayed positive and on target at those steps. Alpha .70 and the .90 variant with explicit normal relaxation off also failed in the initial pressure stage. The runs establish exterior boundary enforcement and identify an unresolved interior normal-flow instability. Files are under scaling_mar2026/tests/shear_pressure_traction_20261123.

### Staged standard moving-wall shear

Current-source build 5480911 adds absolute-step onset and optional ramp to ordinary moving Couette walls. Smoke 5480912 reproduced the measured wall velocity schedule within 6e−7 MD velocity units. Production run 5480942 at DPD gamma 4.5, lattice viscosity 0.055, alpha 0.70 and velocity-relaxation gain 0.10 completed 36k steps. The stationary stage ends at 12k and the wall velocity reaches ±0.585 at 16k. Final window central pressure 198.20 and slopes −0.02150/−0.03914/−0.02212, with monitored inner populations remaining positive. The 0.045 delayed full/half drive tests and longer immediate-start test reached negative inner populations. The alpha 0.90 case depleted and heated the MD core. See scaling_mar2026/tests/production/solvent/shear/README.md.

### Viscosity calibration of staged moving-wall shear

Periodic jobs 5480992, 5480993, 5480996 and 5481014 measured the gamma-4.5 warm DPD viscosity at reference and sampled coupled densities. Coupled runs 5480994, 5481003, 5481011 and 5481013 varied only lattice viscosity. In the last 5k of 5481011 at lattice viscosity .0614, the bulk dynamic viscosities were 3.469 in LBM and 3.406 ± .037 in the independent density-matched MD calibration. The slope mismatch persisted (−.01885/−.04099/−.01872). See the production shear README and tests/warm_gamma45_viscosity_20261123.

### Denser gel rerun and elastic bond energy

Array 5481063 reproduced the production gel trajectory, damping ledger and axial velocity profiles of 5478214. Both runs reached 24,320 steps. The width-24 gel minimum monitored face PDF was 0.02537. Explicit minimum-image harmonic spring energy agrees with LAMMPS run-zero job 5481068 on four frames to 2.8e−10 MD energy units. The cycle-9–16 mean elastic energy per bond was 0.193565 and the first/second harmonic amplitudes were 3.232% and 0.195% of the mean. See the gel production README for the 3D virial and energy views and the axial velocity comparison.
