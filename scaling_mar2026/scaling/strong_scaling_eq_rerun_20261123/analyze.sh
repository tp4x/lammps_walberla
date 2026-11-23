#!/bin/bash
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
source ../../main/loadmodules.sh
python3 -B analyze.py plot
