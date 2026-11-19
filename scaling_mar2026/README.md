# Simulation workspace

- `main/`: canonical input templates; do not run simulations here.
- `scaling/`: all current and historical strong-scaling campaigns, timings and plots.
- `tests/`: equilibration, physical validation and debugging simulations.
- `legacy/`: read-only historical scripts.

Current completed three-size campaign: `scaling/strong_scaling_a2096_20261117/`. Its `analyze_all.py` generates performance and physics figures; see `ANALYSIS_USAGE.md`.

From a campaign directory, load `source ../../main/loadmodules.sh`, then run `python3 analyze_all.py`. Historical campaign-specific analyzers remain with their data.

The generic generator `bash run_scaling.sh` now prepares case folders under `scaling/` using copies of `main/`; SUBMIT=1 enables submission. Other options: MAX_NODES, RANKS_PER_NODE, GPUS_PER_NODE, SCALE_MODE.

Validated homogeneous DPD states: `tests/dpd_only_eq_160_240_320_50000_steps/`. Historical scaling from those states: `scaling/scaling_from_dpd_eq/`.

All moved paths are listed in `DIRECTORY_MIGRATION.json`. Absolute/relative data links and operational metadata were repaired. Raw simulation logs and legacy files were preserved.
