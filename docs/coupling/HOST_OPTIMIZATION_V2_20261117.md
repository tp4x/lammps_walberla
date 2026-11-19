# Collective revision and same-node tests

## Why V1 was not adopted

V1 removed the global LB scan and fused MD sampling, but also replaced5profile Allreduces with2packed root-only Reduces. Full matched small-box tests showed coupled512rank baseline18.61645s versus V1 24.14195s (2samples/build). Pair/Neigh times were unchanged; Modify rose from10.4–11.2s to16.2s.2048rank V1 coupled times28.39/49.24s were highly variable. Fewer collective calls did not establish a speedup. Larger timing jobs were put on user hold before release.

V2 retains the owned-cell bulk profile API, fused both-slab sampling, skipped unused MD higher tensors and omitted unused nocoup scheduling, but restores the original4gx-double+count MPI_Allreduce sequence. No generated kernel edits. Build/relink passed; optimized V2 snapshot is tests/host_optimization_v2_20261117/artifacts.

## Quota recovery

First V2 bundle copy hit user disk quota; validation5448356 was cancelled before trusting the incomplete bundle. The repair replaced69byte-identical duplicate frozen library files by hardlinks to immutable matching frozen copies, nominally saving1,060,863,688bytes. No simulation data/logs removed. Mutable build products were not hardlinked. Complete28-file V2 bundle verified with SHA256; cancelled evidence retained. STORAGE_REPAIR.json and artifact_sha256.json document it.

## Numerical and timing validation

V1 numerical regression5448154 passed8scenario comparisons (EQ/US/shear coupled/nocoup16ranks and EQ both modes64ranks). V2 regression5448358 passed4EQ mode/rank comparisons at16/64ranks after original collective order restored. These are short deterministic/tolerance checks, not long-time physical validation.

Four allocation-controlled timing jobs5448369–5448372 compare baseline,V2,V1,V1,V2,baseline sequentially on the SAME nodes for each512/2048rank coupled/nocoup combination. Each run has5000warmup+3000timed steps, preserving the original particle start. This controls hardware and monotone run-order drift better than separate-node runs. Two samples still provide only coarse uncertainty. Reports live in paired_*_r*/result.json, with raw timings and sampleSD.

The paired jobs completed. At512 ranks, means were close to or faster than baseline; at2048, large run-to-run variation made the means inconclusive. Their `pass` value is only a coarse two-sample rule that requires a slowdown to exceed both5percent and2estimatedSEM; it is not a confidence statement. The rule can pass despite a higher V2 mean when uncertainty is large. V2 was not selected.

## Enlarged datasets/checks and release

Both50000-step homogeneous DPD equilibrations passed: medium5,194,368particles with p188.5718119,T1.00018246; large12,773,376 with p188.5703286,T1.00027815. V1 enlarged coupled200-step smoke checks5448260/5448259 passed, minPDF0.0276731/0.0275791 and moment residuals at roundoff. Original smoke attempts5448235/5448234 had executable-path launch errors, retained and corrected before any trajectory.

Finalizer5448377 was held and cancelled before execution. It did not run V2 enlarged checks or select V2. The V3 gate subsequently validated the complete-source bundle, passed enlarged smoke checks, selected V3 and released the24timing jobs5448261–5448284. Analysis5448285 remains dependent on the campaign.

Physical production remains distinct:5000step timing warmup is shorter than one acoustic crossing (~30,484MDsteps medium and41,569large). Stationarity/conservation is not established. These are requested performance benchmarks from equilibrated MD starts. No physical model or unvalidated canonical configuration changes promoted to main.
