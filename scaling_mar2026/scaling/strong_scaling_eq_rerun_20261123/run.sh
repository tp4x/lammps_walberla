#!/bin/bash
set -eo pipefail
campaign=$1
mode=$2
cd "$SLURM_SUBMIT_DIR"
source loadmodules.sh
set -u
export OMP_NUM_THREADS=1
export LD_LIBRARY_PATH="$campaign/artifacts:${LD_LIBRARY_PATH:-}"
while read -r option; do
    case "$option" in
        MULTIXSCALE_*|LB_COUPLING_*) unset "$option" ;;
    esac
done < <(compgen -e)
export FLOW_MODE=EQ COUPLING_MODE="$mode"
python3 -B input.py
launcher=(mpirun -np "$SLURM_NTASKS" --bind-to core --map-by "ppr:${SLURM_NTASKS_PER_NODE}:node"
          --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi')
"${launcher[@]}" "$campaign/artifacts/lmp_mpi" -in in.simulation -log log.lammps
python3 -B "$campaign/analyze.py" check "$mode"
