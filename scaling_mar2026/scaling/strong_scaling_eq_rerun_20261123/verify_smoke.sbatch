#!/bin/bash
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
python3 "$1/analyze.py" check "$2"
