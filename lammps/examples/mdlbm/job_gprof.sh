#!/bin/bash

#SBATCH --job-name=mdlbm2
#SBATCH --account=eu-26-2
#SBATCH --output=mdlbm.out
#SBATCH --error=mdlbm.err
#SBATCH --time=00:10:00
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --gpus=1
#SBATCH --ntasks=24


export OMP_NUM_THREADS=1
mkdir -p gprof-results
export GMON_OUT_PREFIX="$PWD/gprof-results/gmon"

echo "Loading modules..."

source loadmodules.sh

python3 input.py

echo "Starting LAMMPS simulation on $(date)"

mpirun -np 12 -x GMON_OUT_PREFIX bash -c '
  exec ../../build_gprof_shared_off_off/lmp_mpi -in in.simulation -l log.lammps
'

echo "Finished LAMMPS simulation on $(date)"
