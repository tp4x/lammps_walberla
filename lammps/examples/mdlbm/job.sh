#!/bin/bash

#SBATCH --job-name=mdlbm2
#SBATCH --account=eu-26-2
#SBATCH --output=mdlbm.out
#SBATCH --error=mdlbm.err
#SBATCH --time=01:00:00
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --gpus=1
#SBATCH --ntasks=24


export OMP_NUM_THREADS=1
export PERF_DIR="$PWD/perf-results-$SLURM_JOB_ID"
mkdir -p "$PERF_DIR"


lmp_exe="../../build/lmp"

echo "Loading modules..."

source loadmodules.sh

python3 input.py

echo "Starting LAMMPS simulation on $(date)"

mpirun -np 12 -x PERF_DIR bash -c '
  exec perf record \
    -e cycles:u \
    -F 199 \
    --call-graph dwarf,16384 \
    -o "$PERF_DIR/rank-${OMPI_COMM_WORLD_RANK}.data" \
    -- ../../build/lmp -in in.simulation -l log.lammps
'

echo "Finished LAMMPS simulation on $(date)"
