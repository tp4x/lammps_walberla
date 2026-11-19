# Strong scaling status

Source record: `scaling_mar2026/scaling/strong_eq_160x32x32_16_to_2048_cpu/analysis.md` and its README, logs, `jobs.json`, CSV and plots.

## Completed series

Fixed box 160×32×32, EQ, 5,000 MD steps, 436,224 initial DPD particles; coupled and uncoupled runs at 16, 32, 64, 128, 256, 512, 1024, 2048 MPI ranks. Sixteen jobs completed. These are LAMMPS timed-loop seconds; setup excluded. A single run per point; diagnostics/profile/trajectory output remains enabled. CPU solver on `qgpu`; GPUs were reserved but unused. Above 128 ranks node count changes. Thus timing includes output and startup transients, and estimates are not replicated solver-only benchmarks.

| Ranks | Coupled s | Uncoupled s | Coupled speedup | Uncoupled speedup | Coupled efficiency | Uncoupled efficiency |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 284.73 | 279.73 | 1.00× | 1.00× | 100.0% | 100.0% |
| 32 | 144.09 | 137.98 | 1.98× | 2.03× | 98.8% | 101.4% |
| 64 | 85.98 | 79.85 | 3.31× | 3.50× | 82.8% | 87.6% |
| 128 | 50.09 | 47.22 | 5.68× | 5.92× | 71.1% | 74.0% |
| 256 | 28.52 | 25.62 | 9.98× | 10.92× | 62.4% | 68.2% |
| 512 | 24.50 | 22.14 | 11.62× | 12.63× | 36.3% | 39.5% |
| 1024 | 20.66 | 22.24 | 13.78× | 12.58× | 21.5% | 19.7% |
| 2048 | 30.18 | 26.70 | 9.43× | 10.48× | 7.4% | 8.2% |

Best measured coupled loop: 1024 ranks (20.658 s); uncoupled: 512 ranks (22.144 s). Both series lose efficiency sharply at high rank counts; 2048 ranks is slower than the best point. This identifies a scaling limit but not a particular bottleneck. No profiling evidence identifies collectives, global searches, synchronization or load imbalance as cause; profile before optimizing.

## Next scaling work

The primary campaign requires three system sizes, coupled and uncoupled, fixed-size strong scaling, comparable initial conditions, and matched physical/output settings. Only the 160×32×32 series is summarized here. First resolve coupled physical instability and establish validated `main/` state. Then replicate timing points, separate initialization/I/O from timed solver work, record time per step, speedup, efficiency, throughput and coupling overhead, and compare node/rank placement consistently. Preserve job IDs, executable provenance and input snapshots. Generate runs from copies of `main/` under `scaling_mar2026/`; do not run directly in `main/`.


## Requested three-size original-aij campaign, 2026-11-17

User requested scaling at original aij209.6 despite unresolved coupling physics. New campaign scaling_mar2026/scaling/strong_scaling_a2096_20261117 contains36 cases:160x32x32,240x48x48,320x64x64; coupled/nocoup;64,128,256,512,1024,2048 ranks. Up to16nodes/case; at most4 active dependency chains. Inputs match original equilibrated MD geometry, dx1, measured size-specific reference pressures and original double-alpha. Canonical main copied before documented historical input overrides.5000 warmup+5000 timed steps; no trajectory dumps; profile output retained consistently. nocoup runs MD+OBMD+LB without feedback. No physically equilibrated coupled-state claim or pure-overhead attribution.

Preparation5447663 rebuilds/relinks, snapshots all executable/libraries, and checks init plus200-step diagnostic-on/off neutrality/finite PDFs/moment residuals before releasing timing jobs5447665–5447700. Auto analysis5447701 runs after all timing jobs, using existing collector to produce scaling.csv,scaling.png,scaling.pdf. Manifests record IDs/dependencies; replay-safe submit_campaign.py avoids duplicates. Initial helper failed before sbatch because login Python3.6 lacks capture_output; corrected to PIPE/universal_newlines, then all36 submitted. Previous diagnostic5447641 failed at EESSI initialization due set-u; preparation disables nounset during module initialization. Build/relink5447663 completed in log; smoke outcome pending at documentation time.

Earlier36-run original-aij dataset already completed under scaling/scaling_from_dpd_eq. It precedes trace-feedback correction. New campaign/PREVIOUS_RESULTS.md summarizes best historical timings. Medium coupled2048rank Modify45.27s(84.7%) vs1024rank17.15s(53.9%) localizes high-rank cost to fixes, not individual OBMD/bridge operations. Preserve historical/current provenance separately.

Preparation5447663 completed build/relink, initialization, and200-step diagnostic-on/off smoke checks successfully: all three profiles neutral, finite diagnostics, nonnegative PDFs, moment residual<1e-10. Frozen scaling artifacts exist; timing jobs may proceed.

Live analysis added: campaign/analyze_live.py writes LIVE_REPORT.md and live_scaling CSV/JSON/PNG. Watcher started with --watch 60 (60-second interval), process session80022; only completed second-loop timings, incomplete reference points left blank; latest density/T indicators included. Initial completed small coupled128/256/512-rank times47.913/26.881/18.069s;64-rank reference pending at that snapshot.

Full standalone analysis added: scaling_mar2026/scaling/strong_scaling_a2096_20261117/analyze_all.py. NumPy/Matplotlib, --watch 60, --no-case-plots, --root/--output/--formats. Exports performance, timing breakdown, load imbalance, coupled/nocoup ratios, per-case physics histories/profiles/impulses, CSV/JSON and REPORT.md to analysis/. Usage in campaign/ANALYSIS_USAGE.md. Current campaign data analyzed; no simulation inputs changed.

Full analyzer first run completed successfully on partial campaign (13/36 timings at snapshot); generated PNG/PDF and summary tables, checked performance figure and metrics against raw logs. Extended version adds impulse, load-imbalance and coupled-comparison figures; current rerun in progress. Final queued analysis invokes analyze_all.py even if strict timing collection fails, preserving partial diagnostics.

## Completed campaign and directory review

All36 original-aij209.6 runs completed; refreshed analysis at new location scaling_mar2026/scaling/strong_scaling_a2096_20261117. Best coupled small1024ranks17.285s(29.1%eff vs64), medium1024ranks41.301s(45.0%), large2048ranks68.0897s(34.4%). Large1024ranks69.6965s is only2.3% slower with half ranks; one sample/point does not resolve such a small difference reliably. At512ranks coupled efficiencies55.7%,77.7%,82.2% for small/medium/large.

At2048ranks Modify accounts91.36%,81.12%,75.51% of coupled runtime, so fixes dominate high-rank cost; individual-fix profiling remains necessary. Coupled and nocoup particle counts differ, so timing differences are not pure overhead. Medium endpoint active LB density~0.904–0.908 while small~1.079–1.085 and large~1.072–1.074; ROI T near1 does not establish equilibrium.

Focused figure: campaign/analysis/scaling_review.png and.pdf, generated by plot_scaling_review.py. Full review: campaign/SCALING_REVIEW.md. Aggregate performance/physics/timing/load-imbalance plots regenerated and visually inspected. All36 current manifest paths/data links validated; all historical job-manifest directories valid.

User-requested organization: scaling_mar2026/scaling/ holds5 current/historical campaigns; results renamed tests. All167 existing symlinks retargeted,16 additional preexisting stale template links repaired.14 preexisting links to absent medium rejected-equilibration data remain intentionally unresolved; no valid medium file was produced. Inventory in DIRECTORY_MIGRATION.json. Raw logs/legacy unchanged. Generic generator now writes under scaling/; relative module paths, jobs metadata, docs and AGENTS updated. No simulation or source build needed for this reorganization.

See [host optimization and enlarged tests](HOST_OPTIMIZATION_20261117.md): local-only LB profiles, fused MD sampling, unchanged kernels, regression5448154, benchmarks5448160–5448175, enlarged equilibration5448157/5448156, and gated24-case scaling5448207–5448230.

V1 collective variant regressed512rank coupled timing and was not selected. V2 restores the original profile Allreduces, but timing evidence was inconclusive. Complete-source V3 removes dead OBMD scans/reductions; selected for the enlarged timing campaign after numerical equivalence, enlarged smoke and coarse timing gates. See HOST_OPTIMIZATION_V2_20261117.md and HOST_OPTIMIZATION_V3_20261117.md for versioned details.


## Enlarged medium/large campaign with host V3

Campaign: `scaling_mar2026/scaling/strong_scaling_hostopt_enlarged_20261117/`, with 160x32x32 small,352x72x72 medium and480x96x96 large; original aij209.6, dx1,Nx_cont9. Medium/large are about3.30x/3.375x previous lattice-cell volumes. New homogeneous DPD equilibration was required and performed for both sizes (50,000 steps; pMD 188.5718119/188.5703286,T 1.00018246/1.00027815). The saved velocities are preserved. Physical coupled stationarity is not established; 5,000 warmup steps are far shorter than one LB acoustic crossing.

Complete-source V3 passed8/8 exact short diagnostic comparisons and200-step coupled smokes: medium512r minPDF0.0276731, max moment residual1.1e-16, ROI T0.999822; large1024r minPDF0.0275791, residual5.6e-17, ROI T0.999904. Serialized baseline/V2/V3 timing comparisons passed the coarse screen, but rank2048 and uncoupled samples show high V3 variability. Do not claim a proven speedup from these two samples per version. In early medium coupled timing output, MD atom count fell from about5.16M to4.81M and global T rose from~1.09 to~1.17 over the initial5,000-step timing warmup, while ROI T remained near1. Treat this as a transient observation pending full time-series analysis; it reinforces that periodic DPD equilibration alone does not establish a coupled stationary production state.

V3 was selected solely to run the requested performance campaign after no material regression was detected by the coarse gate. First8 small jobs5448261–5448268 completed exit0; medium/large cases5448269–5448284 are active/chained, with analysis job5448285. Current states and output paths are in the campaign `jobs.json`; selection and SHA provenance in `selected_code.json`. Main simulation configuration was not modified. Review performance and per-step breakdowns after the campaign finishes, then repeat physical stationarity/conservation validation before treating any timings as production results.


Live partial review: `scaling_mar2026/scaling/strong_scaling_hostopt_enlarged_20261117/analysis_live/REPORT.md` and PNG/PDF figures, refreshed at13/24 completed timing points. Medium coupled512/1024/2048 endpoints have ROI T≈1.003–1.004, MD ROI density≈3.122 and active LB density≈1.109–1.11; medium nocoup1024/2048 are near MD density2.992/LB density1. The coupled data agree with the approximate EOS mapping noted in PHYSICS.md. These are single end points before an acoustic crossing, not stationarity proof. The analyzer preserves partial timing labels and produces final results in `analysis/` when job5448285 runs.


Final enlarged-box review after all24 jobs and analysis5448285 completed: campaign `SCALING_REVIEW.md`; the all-six-series log-log runtime plot is `analysis/scaling_review.png/.pdf`, generated by `plot_scaling_review.py` (color denotes size; solid coupled, dashed uncoupled). Per-size speedup/efficiency values remain in `analysis/summary.csv` and `analysis/REPORT.md`. Best observed points were small coupled1024r/17.528s, small nocoup512r/15.478s, medium coupled2048r/62.029s, medium nocoup2048r/66.018s, large coupled2048r/128.726s and large nocoup2048r/126.690s. Small points are non-monotonic and every point is a single timing sample; treat them as noisy. Physical stationarity/conservation remains unvalidated.

Small-curve comparison with `strong_scaling_a2096_20261117`: see the enlarged campaign `analysis/small_campaign_comparison.png/.pdf` and its section in `SCALING_REVIEW.md`. At shared ranks, small-system data and inputs match exactly (including `dpd.data`), and both campaigns run 5,000 warmup plus 5,000 timed steps. Thus equilibration does not explain the difference between the plotted curves. The old plot includes 64/128-rank points absent from the new campaign, which makes the old early trend appear smoother. Coupled timings agree within about3% at all shared ranks, including the 2048-rank slowdown. Uncoupled timings and within-job loop timings vary substantially; likely runtime variability, but its cause is unverified. The new campaign uses the host V3 executable and the old one the original executable, so treat this as comparison, not a controlled performance regression/speedup test. Same initial state also does not establish physical coupled stationarity.

User requested the enlarged strong-scaling series extend down to32ranks. Low-rank extension prepared with copied campaign configs and matched equilibrated data in each rank-specific directory:18 new cases (three sizes × two modes ×32/64/128ranks), all using frozen V3 executable. Before submission, parameter/preflight checks passed for all18, and generated LBM processor grids were checked. Resource request uses one node with2/4/8 GPUs for32/64/128 MPI tasks, following existing qgpu scaling conventions; wall limits are increased for medium/large32-rank workloads based on measured256-rank timing. Jobs5449486,5449489–5449505 submitted; final analyzer5449506 waits on all extension jobs and regenerates the all-six-series log-log runtime plot plus the small campaign comparison. `analyze_all.py` now uses32ranks as the speedup/efficiency reference. The small jobs completed successfully; medium and first large cases are running, with later cases dependency queued. The old validation gate IDs were already completed but Slurm rejected references to them, so the extension was submitted after confirming the successful gate states. No source or `main/` inputs changed.

Campaign extension status (2026-11-17): all small and medium 32/64/128-rank cases completed successfully. Large coupled ranks32/64/128 and uncoupled rank32 were running at last check; large uncoupled ranks64/128 and aggregate analyzer5449506 remain dependency queued. Live `LBM_X_Profile.out` files continue growing. No failed jobs observed. Analyzer regenerates the 32–2048-rank all-six-series figures and summary metrics after all jobs.

Final 32-rank extension report (2026-11-18): all42 runs and analyzer5449506 completed exit0. The refreshed six-series log-log plot in `scaling_mar2026/scaling/strong_scaling_hostopt_enlarged_20261117/analysis/scaling_review.png` spans32–2048 ranks. Best timed points: small coupled1024/17.528s, uncoupled512/15.478s; medium coupled/uncoupled2048/62.029/66.018s; largest coupled/uncoupled2048/128.726/126.690s. Speedup relative to32 ranks at2048 is small4.61/4.96×, medium31.58/25.36×, largest39.89/33.53× (coupled/uncoupled). The small system scales poorly beyond its best point; large and medium keep improving to2048. Single timing sample per point, profile I/O included; see campaign `SCALING_REVIEW.md` and `analysis/summary.csv` for caveats and data.

For future scaling reviews, deliver only a log–log plot of measured simulation time versus MPI ranks. Keep raw timings and provenance available for reproducibility.
