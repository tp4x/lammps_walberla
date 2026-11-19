# Project state — 2026-11-17

## Layout and constraints
- main/ canonical; scaling_mar2026/scaling/ all scaling; scaling_mar2026/tests/ validation/equilibration/debugging. legacy/ read-only.
- Directory migration recorded in scaling_mar2026/DIRECTORY_MIGRATION.json. Raw logs preserved;14preexisting missing rejected-medium-state links documented.
- No generated kernels or underlying waLBerla code changed. Original physical model aij209.6,rho3 retained.

## Physics findings
- Corrected bridge replacement of MD isotropic pressure by LB trace; independent diagonal fluxes are now averaged.
- Mapping predicts rhoLB_eq/rhoLB_ref=pMD/p_ref; sound-speed mismatch alone does not shift matched reference intersection. Partial medium coupled output rhoMD≈3.122,T≈1.004 implies pDPD≈209.47 (approx EOS), ratio to measured p_ref188.57=1.1108, matching observed rhoLB≈1.11. This is a promising physical explanation, not confirmed local-stress/equilibrium validation.
- Prior grid tests had33177particles outside configured MD bounds and changed buffer rounding; not strict convergence evidence.
- Double-alpha suppresses replenishment; alpha-once worsened heating/compression, not promoted.
- Face moments are independent, propagation directions/sign/volume conversions verified; no further confirmed EQ-causal correction.
- Coupled physical stationarity/conservation still unresolved. Pure-DPD equilibration is necessary but not sufficient for physical production.

## Completed original scaling
- scaling/strong_scaling_a2096_20261117:36cases completed,64–2048ranks,three sizes160/240/320,5000warmup+5000timed.
- Best coupled: small1024rank17.285s,medium1024rank41.301s,large2048rank68.0897s (only2.3% faster than1024).
- Modify fractions at2048ranks91.36/81.12/75.51percent. Individual fixes not isolated.
- Endpoint LB density small~1.08,medium~0.905,large~1.073; ROI Tnear1 does not prove equilibrium.
- Full plots/review in that campaign/analysis/ and SCALING_REVIEW.md.

## Host optimization implementation
- Agent audits found every-rank full-global-grid profile scan. New get_local_x_profile API walks owned block cells once, reuses fields, preserves old getters.
- Coupled MD stress/rho/j/count for both slabs fused:10coupling-owned particle scans/reductions ->1pass/22-double Allreduce.
- Supplied MD third/fourth kinetic arrays are unused by active closures; skip calculation, preserve sized API placeholders. LB generated kernel ALREADY computes19raw moments in one sweep.
- Uncoupled no longer schedules unused per-atom virial work. No output cadence/model/kernel changes.
- V1 packed rootReduce profile variant numerically passed, but512rank coupled timing regressed18.62->24.14s. Not adopted.
- V2 snapshot restores original5profile Allreduces, retains local scan/fused sampling; the current tree adds V3 OBMD dead-work removal. Rebuild/relink and EQ comparisons16/64ranks passed(job5448358).
- Actual mutable build lammps/build_mpip. Frozen baseline scaling/strong_scaling_a2096_20261117/artifacts; V1 tests/host_optimization_20261117/artifacts_v1; V2 tests/host_optimization_v2_20261117/artifacts; selected V3 tests/host_optimization_v3_20261117/artifacts (production alias resolves here).
- V2 first copy hit quota; cancelled5448356, deduplicated69identical immutable library files, saved~1.06GB, completed28-file SHA256-verified bundle. Data/logs untouched.

## Enlarged datasets and tests
- New medium352x72x72 (3.30x lattice volume,5,194,368particles),large480x96x96 (3.375x,12,773,376). dx1,Nx_cont9,MD bounds9..Lx-9.
- Homogeneous50000step EQ5448157/5448156 passed geometry,N,velocities,drift checks; p188.5718119/188.5703286,T1.00018246/1.00027815.
- V1 coupled200step enlarged checks5448260/5448259 passed. Initial attempts had wrong executable path and failed before simulation; logs preserved.
- Fresh datasets require MD EQ; preserve velocities. Full acoustic crossing~30484/41569MDsteps, so5000warmup is ONLY timing warmup.

## Build and recent campaigns
- V3 final code: `fix_obmd.cpp` removes up to6 dead particle scans and10 unused MPI collectives/step. No force equation changes; no kernel edits. Complete-source incremental build succeeded; SHA256 bundle `tests/host_optimization_v3_20261117/artifacts`.
- V3 numerical regression5448582 passed8/8 exact file comparisons (16rank EQ/US/shear,64rank EQ; both modes). Same-allocation timings5448649 passed coarse gates; coupled512 baseline/V3=11.485/11.044s, coupled2048=17.272/16.033s (SD~4s), nocoup512=10.401/12.105s (V3 SD4.18s), nocoup2048=14.109/14.753s (V3 SD3.54s). No strong speedup claim; variability is high.
- Enlarged coupled200-step smokes passed: medium512r minPDF0.027673,TROI0.999822,moment residual1.1e-16; large1024r minPDF0.027579,TROI0.999904,residual5.6e-17. Physical stationarity remains unverified. Live medium traces show transient N loss in buffers; endpoints of 1024/2048 runs are ROI T~1.004, rhoMD~3.122, rhoLB~1.11. Approximate DPD EOS predicts rhoLB~1.1108 at that MD state; promising but needs local virial/flux measurements and longer stationarity validation.
- V3 is selected for the enlarged timing campaign; alias `tests/host_optimization_20261117/artifacts` points to frozen V3. `selection.json` and scaling `selected_code.json` record provenance. Finalizer5448759 exited nonzero only after release side effects, on completed IDs5448261–5448264. `sacct` confirms all24 campaign jobs completed exit0 and analysis5448285 completed.
- Enlarged campaign5448261–5448284 and analysis5448285 completed all24 jobs. `analysis/scaling_review.png/.pdf` plots all six log-log runtime series together (color=size; solid=coupled; dashed=uncoupled); script `plot_scaling_review.py`. Best points: small coupled1024/17.528s, nocoup512/15.478s; medium coupled2048/62.029s, nocoup2048/66.018s; large coupled2048/128.726s, nocoup2048/126.690s. Small rank curves are non-monotonic; one timing sample per point, so noisy. Medium coupled rhoMD≈3.122/rhoLB≈1.11 supports approximate EOS explanation but not stationary validation. Analysis_live/ preserves 13/24 partial snapshot. Main unchanged.
- User requested scaling from32ranks. Added18 V3 points (32/64/128 ranks × three sizes × coupled/nocoup) under matching campaign directories; copied setup/data and parameter preflights passed, generated processor decompositions checked. Uses frozen V3 executable, no source/main changes. Jobs5449486,5449489–5449505 and analyzer5449506 completed exit0. All42 cases (32–2048ranks) have timings; `analysis/summary.csv` is 42 rows plus header and the six-series log-log figure is regenerated. Best points: small coupled1024/17.528s and uncoupled512/15.478s; medium coupled/uncoupled2048/62.029/66.018s; largest coupled/uncoupled2048/128.726/126.690s. Relative32→2048 speedups: small4.61/4.96×, medium31.58/25.36×, largest39.89/33.53×. These are single samples, profile I/O included. Scaling baseline updated to32ranks; output plot then covers32–2048ranks. Larger low-rank wall limits are extended based on 256-rank measured runtimes.
- Small campaign comparison plot: enlarged campaign `analysis/small_campaign_comparison.png/.pdf`; inputs and equilibrated starting data match at shared ranks, and both use 5k warmup+5k timing. Equilibration does not explain differing appearance: original includes 64/128-rank points; shared coupled times agree within3%, including 2048-rank slowdown. Uncoupled and within-job times vary widely; cause unverified. New executable is host V3. Matched DPD start does not prove coupled stationarity.

## Active work and next steps
- Literature review qualification: the 2007 scheme explicitly accounts for signed mass crossing, unlike our OBMD occupancy control. This is a formulation difference and conservation diagnostic target, not evidence that explicit mass injection is required for the original stress-driven code, which transmitted waves. Preserve original wave transmission as the functional baseline. See docs/coupling/FLUX_LITERATURE_REVIEW.md.
- Small-box characteristic US nmd sweep under tests/us_nmd_sweep_20261118: nmd25 job5454521 failed at step102750 (nonpositive acoustic face population); nmd32 job5454522 completed; nmd50 job5454523 and exploratory smaller nmd20 job5454692 running. nmd=25 is not validated as best. Per-phase velocity plots now autoscale y independently; see VALIDATION.md and case README.
- Experimental acoustic characteristic interface in the bridge: opt-in during US, shared Pxx and a separate LB normal momentum correction. Build 5454250 and 64-rank smoke 5454251 completed exit 0 under tests/us_acoustic_interface_20261118. Four-cycle median MD harmonic rose 0.00682→0.01538 versus the matched post-stream reference. Velocity gap persists and the switch transient is unresolved. Paired MD–LB exchange remains outstanding. See REIS_INTERFACE_REVIEW.md.
- Müller–Plathe job 5454211 completed exit 0. DPD kinematic shear viscosity at gamma=2/4.5/9 is 1.802/1.810/1.867 in MD units, with a weaker drive at gamma=4.5 giving 1.828. Mapped LB shear viscosity is 2.279. DPD bulk attenuation remains unmeasured. Raw runs and summary under tests/dpd_muller_plathe_20261118, see VALIDATION.md.
- US audit: after cycle mean subtraction, left LB–MD velocity jump at quarter/three-quarter phases is −0.029/+0.028 (legacy) and −0.033/+0.035 (post-stream). OBMD receives the previous shared Pxx to log precision. The five-PDF face solve is exact but leaves velocity unmatched and rewrites mass without a paired MD transfer. See REIS_INTERFACE_REVIEW.md.
- Coupling recheck: fused MD sampler preserves the old sums. Post-stream reconstruction and face velocity cache correction are opt-in and marked *** multixscale. Build 5453546 and f32 A=0.10 control 5453556 and post-stream 5453553 completed exit 0 in tests/us_post_stream_20261118. MD ROI median drive amplitude 0.00397/0.00525, driven LB reservoir 0.05575/0.05182. No clear restoration of acoustic transmission. See REIS_INTERFACE_REVIEW.md.
- Short-wave small-box tests f32/f24 (periods in LB updates), jobs 5451718/5451719, under tests/us_short_waves_20261118. Nominal phase budgets 6.99/9.31 wavelengths. Velocity-only live comparison against layered analytical solution. See docs/coupling/REIS_INTERFACE_REVIEW.md. Prior A=0.05 case finished with 24 sampled cycles and a marked LB–MD velocity amplitude difference at both faces.
- US wave results: A=0.1 live plot current_waves.png at the test root. Cycles 7–18 show a right-wall pressure antinode consistent with reflection. Small-box amplitude 0.05 comparison job 5450974 adds direct MD pressure bins in tests/us_cycle_average_small_a005_20261118.
- Smallest-box US follow-up in `scaling_mar2026/tests/us_cycle_average_small_20261118/`. Build 5450683 completed. First run 5450706 stopped in the smoke checker because box.yaml was missing. Measured smoke piston velocities match the prescribed phase. Added the link and submitted retry 5450774. Same-process EQ to US switch preserves both fluids. Stationarity screen after 100k or 200k unforced steps before driving. Particle count is reported without gating the drive, per user guidance. Passed the relaxed screen at 100k and switched to US in place, A=0.1 and f=0.0536411. At 309.5k steps 16 driven cycles were complete. Cycle averages of particle count and ROI stress trace rose from 396755 and 195.15 (cycle 1) to 442093 and 261.83 (cycle 16). ROI T stayed near 1. Final plan is 6 discarded cycles and 24 retained cycles at 16 phases.
- Small MD-only seed equilibrated at rho=3, N=436224, final-window p=188.5714 and T=1.00028. Earlier small coupled V3 EQ at 64 ranks is not stationary at 10k. Last two 2500-step means: LB rho 1.00361→1.06967, MD ROI rho 3.09124→3.09910, N 403492→403384, T_ROI 1.00642→1.00255. See VALIDATION for normal stresses and pressure conventions.
- Prior US examples 5449790–5449793 completed. Single-cycle profiles are noisy. In prior f100, OBMD deletions account for the count decline. Review new unforced screen and phase figures before drawing acoustic conclusions.
- Coupled flux conservation and pressure consistency remain open. Use measured timing and profile evidence for further performance work.

Docs: docs/coupling/{ARCHITECTURE,PHYSICS,BUILD_HPC,VALIDATION,SCALING}.md; SOURCE_AUDIT_20261117.md,HOST_OPTIMIZATION_20261117.md,HOST_OPTIMIZATION_V2_20261117.md,HOST_OPTIMIZATION_V3_20261117.md.
