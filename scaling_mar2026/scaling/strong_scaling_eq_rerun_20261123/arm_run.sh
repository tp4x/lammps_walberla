#!/bin/bash
# Usage: bash arm_run.sh CAMPAIGN CASE_DIR MODE MPI_RANKS
# Run inside a scheduler allocation after loading the target site's modules.
set -euo pipefail
campaign=$(realpath "$1")
case_dir=$(realpath "$2")
mode=$3
ranks=$4
: "${ARM_LMP:?Set ARM_LMP to the ARM-built lmp_mpi executable}"
export OMP_NUM_THREADS=1
while IFS= read -r name; do
    case "$name" in MULTIXSCALE_*|LB_COUPLING_*) unset "$name";; esac
done < <(compgen -e)
export FLOW_MODE=EQ COUPLING_MODE="$mode"
cd "$case_dir"
python3 -B input.py
# Adapt this invocation to the site's supported MPI launcher and binding.
mpirun -np "$ranks" "$ARM_LMP" -in in.simulation -log log.lammps
python3 -B "$campaign/analyze.py" check "$mode"
