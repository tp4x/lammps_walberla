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

Preliminary outcomes: nmd=25 failed at step 102750 because the
experimental acoustic interface produced a nonpositive face population.
nmd=32 completed all 64 retained cycles; nmd=50 was still running at
the latest check and had accumulated 30 complete retained cycles. Its
count had fallen from 436224 to about 375210 by step 166000, so inspect
mass and pressure histories before comparing wave quality. The nmd=25
failure makes “nmd=25 is best” unconfirmed. An additional nmd=20 probe
(job 5454692) is submitted from the same seed and setup; its larger MD
timestep makes this a stability probe, not a preferred production setting.
The phase-average plots now autoscale y independently per phase panel to
make small oscillations visible. Regenerated plots reported 53 cycles for
nmd=25 before failure, 64 for nmd=32, and 30 for nmd=50 at analysis time.
