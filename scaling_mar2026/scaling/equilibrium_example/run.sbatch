#!/usr/bin/env bash
#SBATCH --job-name=mdlbm-eq
#SBATCH --cpus-per-task=1
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
exec bash ./run.sh "${1:?Specify a new run directory}"
