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

## Single-core OBMD benchmark

- Karolina reproduction scripts are in tests/obmd_slowdown_diagnosis_20261123/.
  GCC 13.2.0 and Open MPI 4.1.6 modules are available. The original Deucalion
  inputs, hashes, source revision, and 100-step loop times are still needed.
  The separate Arm scaling CSV does not contain these data. No jobs submitted.
