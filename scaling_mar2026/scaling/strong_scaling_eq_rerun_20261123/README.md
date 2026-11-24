# Equilibrium strong scaling, 23 November 2026

The cases are copied from scaling_mar2026/main and use the same three boxes, initial states and reference pressures as strong_scaling_eq_current_20261121. Both coupled wlblmp and uncoupled wlblmp/nocoup run 5,000 warmup plus 5,000 measured MD steps at 32–2048 MPI ranks. The timed loop excludes initialization and warmup. Thermodynamic and profile output is enabled identically across ranks and modes. Both solvers run on CPUs.

The 32-rank smoke jobs 5481156–5481161 gate each size's production jobs. The first submitted benchmark IDs 5481162–5481203 were canceled automatically after a smoke collector selected the wrong manifest. The fixed collector verified all six completed smoke simulations. Replacement benchmark IDs 5481222–5481249 and 5481252–5481265 and dependent collector 5481266 are recorded in jobs.json. Original IDs and output remain recorded. A frozen bundle from build 5480911 is used. The MDLBM and OBMD source hashes match committed sources. The LBM bridge is from build 5480886 and includes optional pressure-boundary code, disabled in these EQ runs. Dependency checksums are under artifacts/ and provenance/. DPD seed checksums are in provenance/seeds_sha256.txt.

The small, medium and largest boxes are 160×32×32, 240×48×48 and 320×64×64. Input density is 3, temperature 1, DPD conservative coefficient 209.6 and friction 4.5. Input files identify full geometry, time step and units. The medium and large seeds were generated with 10,000 periodic DPD steps. Their original equilibration records are in tests/scaling_eq_current_smoke_20261121/md. The coupled state and transport conservation need independent physical validation. These timings benchmark the implementation and chosen states.

Use python3 analyze.py partial with project Python modules to inspect completed cases; python3 analyze.py plot requires all 42. Output is a log–log simulation-time plot and raw CSV. The ARM handoff is in this campaign folder.

## Completed results

All 42 replacement benchmark jobs and collector 5481266 completed successfully. The CSV records every verified 5,000-step timing, job ID and initial/final particle counts. The plot reports measured loop time on log–log axes.

| Size | Mode | Lowest measured time | MPI ranks | Time at 32 ranks | Time at 2048 ranks |
| --- | --- | ---: | ---: | ---: | ---: |
| Small | Coupled | 15.474 s | 1024 | 135.790 s | 31.479 s |
| Small | Uncoupled | 15.002 s | 512 | 110.497 s | 27.075 s |
| Medium | Coupled | 35.855 s | 1024 | 504.072 s | 65.287 s |
| Medium | Uncoupled | 26.771 s | 1024 | 415.804 s | 33.928 s |
| Largest | Coupled | 52.424 s | 2048 | 1327.290 s | 52.424 s |
| Largest | Uncoupled | 52.976 s | 2048 | 1096.860 s | 52.976 s |

These are single samples per point. Particle exchange changes the total MD count during warmup and timing. Check scaling.csv before attributing changes exclusively to rank count. The temporal evolution of the coupled equilibrium state and its pressure offsets remain validation questions.

## Karolina and Deucalion comparison

Run `python3 replot.py` with Matplotlib loaded to regenerate `scaling.pdf` and `scaling.png` directly from the archived timing CSVs. The figure uses one framed log–log panel per box size, with shared axes and no grid. Panel titles give box dimensions in `u_l`. Color identifies the platform, and line style and marker shape identify coupling mode.

The figure includes 42 Karolina timings and 39 Deucalion ARM timings. The Deucalion CSV uses regenerated seeds and has no measurements for the 320 × 64 × 64 box at 32 and 64 coupled ranks or 32 uncoupled ranks. The plot shows the available measurements.

The geometric mean of the Deucalion-to-Karolina runtime ratios is 3.095 across 39 cases matched by box size, coupling mode and rank count. The fit weights each matched case equally on the log scale. Individual ratios span 1.819 to 3.951.

Both timing series measure the full LAMMPS run loop with the waLBerla LBM solver active. The coupled fix `wlblmp` exchanges interface fluxes. The uncoupled reference `wlblmp/nocoup` still advances waLBerla with `lb->integrate()` and disables MD–LBM flux exchange.
