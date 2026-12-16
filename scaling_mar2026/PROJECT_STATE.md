# Simulation workspace state — 2026-11-22

The parent [PROJECT_STATE.md](../PROJECT_STATE.md) tracks coupling implementation,
validation and scaling. This file records current simulation and deliverable work.

## Deliverable

- D4.4 and the NIC status deck document the LAMMPS / bridge / waLBerla path,
  D3Q19 boundary moments, open-boundary handling, and benchmark configurations.
- Four ultrasound seeds (jobs 5463997 and 5464206–5464208) pass the user-set
  11.55 repeatability reference within 0.64%. The shared-run traction and
  velocity checks pass; the control fails the traction check as expected.
- The measured ultrasound phase speed does not match the current LB and DPD
  references. Acoustic calibration and full overlap conservation remain open.
  D4.4 PDF rebuild is pending because no TeX engine is installed in this workspace.
- The NIC deck now uses the corrected-inlet solvent ultrasound phase plot,
  the production shear profile, and the hydrogel thickness and polymer-loading
  results under `tests/production/`. The full-network gel still accompanies the
  tissue-domain schematic. The deck embeds full-network gel and solvent GIFs.
  The deck uses one volume time series and separates verification status,
  final report actions, and meeting decisions. Petra’s actions are marked
  complete in the accompanying PDF. Overhead analysis continues.
  Verification, CI, and meeting decision slides use diagrams from deliverable/nic_review_graphics.tex.
- D4.4 now includes the tissue-in-the-center ultrasound domain schematic and
  the latest hydrogel frequency-sweep plots: ten phase profiles averaged over
  cycles 9–20 and the synchronized gel-volume/axial-velocity history from
  `tests/us_frequency_sweep_20261120/gel_volume_phase/`. The gel is described as
  a reduced tissue-motivated model, not a calibrated tissue prediction. Rebuilt
  `deliverable/deliverable.pdf` successfully (21 pages); rendered pages checked.

## Scaling and accelerator results

- The 42-case current-build EQ campaign in
  `scaling/strong_scaling_eq_current_20261121/` completed for three sizes and
  32–2048 MPI ranks. Inputs use partially equilibrated MD starts. EQ disables
  velocity relaxation. At 2048 ranks Modify is 69–92% of loop time.
- Single-node GPU DPD with CPU waLBerla averaged 187.904 s versus 229.793 s
  for CPU DPD (1.223×). GPU waLBerla with GPU DPD averaged 198.496 s versus
  187.887 s for CPU waLBerla (5.65% slower).
- `backend cpu|gpu` is available on both WLBLMP fixes; CPU is the default.
  GPU LBM currently supports periodic-transverse EQ. Native CUDA interface
  reconstruction is opt-in; MPI halos and profile output still stage through
  host paths. Build 5477179 and staged/native smoke 5477180 passed.

## OBMD reduction change

- Commit `970e6014` combines left/right deleted-particle impulse sums into one
  six-value MPI_Allreduce. It was pushed to `origin/main`.
- CUDA build 5477842 passed. Paired 5,000-step EQ runs (job 5477857) produced
  identical final MD number-density profiles: all 80 bins match exactly.
  Timed 3,000-step loops were 187.771 s original and 187.308 s optimized;
  Modify was 29.221 and 29.085 s. One pair is insufficient to establish a
  reliable speedup. Profile job 5477918 found OBMD post-force averaging 22.51 s
  across ranks, versus 2.45 s in deletion and 1.44 s in deletion collectives.
- A follow-up pairs the left/right parallel-force normalization scan and MPI
  reduction. Commit `107bd8d6` was pushed after build 5477930 and CPU/GPU
  validation. GPU pairs 5477943/5477962 and CPU pair 5477988 matched final
  profiles exactly across 80 bins. GPU Modify fell by 0.27–0.37 s per 3,000
  steps, but GPU total loops were 2.5–2.8 s slower. On CPU, loop time fell
  168.592→166.875 s while Modify was unchanged (24.827→24.822 s). This does
  not establish a robust end-to-end speedup. CPU run used CPU DPD/Newton on;
  GPU-DPD pair runs used Newton off. qgpu required an unused A100 allocation
  for the CPU-path job.
- Reproduction scripts and raw outputs are in
  `tests/obmd_reduction_20261122/`.

## Portable Git handoff — 2026-11-23

- LAMMPS coupling sources and harmonic DPD bond style are in commit
  96e6a8a8. The portable CPU EQ example under scaling/equilibrium_example
  uses the source-only decks in tests/production. The launcher generates
  starting states and records executable and run provenance. Script staging was checked with a mock MPI launcher. Compute-node
  execution of the portable launcher remains to be verified.

## ARC scaling, 2026-11-24

- The ARC campaign in `scaling/strong_scaling_eq_arc_20261124/` covers three
  fixed boxes, two coupling modes and 32–2048 ranks. All 42 inputs were
  generated and checked. MPI binding probe 268121 passed. ARC needs all
  eight homogeneous AMD nodes for 2048 ranks.
- Original seed files are absent. This campaign uses the documented
  10,000-step DPD regeneration procedure. The seed and smoke tests are in
  `tests/strong_scaling_eq_arc_20261124/`. Build job 268115 lacked GCC 13
  on its compute node. The head-node GCC 13 build succeeded. Initial seed jobs
  268128–268130 failed to load `libjpeg.so.62`. The bundled JPEG library
  and UCX transport passed the two-node DPD smoke 268182.
- The corrected chain is seed jobs 268183–268185, smoke jobs 268186–268191
  and benchmark jobs 268192–268233. Collectors 268234 and 268235 write
  `scaling_arc.csv` and the log–log plot. The 2048-rank cases need all eight
  homogeneous nodes. Slurm's 24 November test estimated first availability
  on 1 December. Small and medium seeds and both smoke modes passed.
- At 11:46 CET, 36 of 42 timings were verified. All sizes and both modes
  completed through 1024 ranks. Only six 2048-rank cases and the final
  collector remain queued. The refreshed CSV and comparison plot give
  geometric mean ARC runtime of 1.161× Karolina across 36 matches and
  0.372× Deucalion across 33 matches.

## ARC profiling and OBMD optimization

- Profiles 268502–268505 tied the small-box scaling limit to OBMD deletion
  collectives. At 1024 ranks they took 2.385 s per 2,000 steps, versus
  0.004 s for scans and 0.016 s for LBM integration. The archived 45.263 s
  loop did not reproduce (17.133 s repeat). Evidence is in
  `tests/arc_bottleneck_profile_20261124/`.
- The opt-in atomic `obmd/opt` style cuts deletion collectives from eight
  to two per exchange and packs buffer counts. Separate GCC 13 build and
  paired jobs 268510–268511 and 268513–268514 passed. The 1024-rank loops
  were 2.25× and 1.61× faster. The 32-rank particle states and momentum
  ledgers matched byte for byte, including high turnover. See
  `tests/arc_obmd_opt_20261124/` for the build and validation records.
