#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --time=00:10:00
#SBATCH --output=pmu-%j.out
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
platform=$1
root=$PWD
source /cvmfs/software.eessi.io/versions/2023.06/init/lmod/bash
module load GCC/13.2.0 OpenMPI/4.1.6-GCC-13.2.0
export LD_LIBRARY_PATH="$EBROOTGCCCORE/lib64:$EBROOTGCCCORE/lib:${LD_LIBRARY_PATH:-}" OMP_NUM_THREADS=1
export FLOW_MODE=EQ MULTIXSCALE_PROFILE=0
mkdir "$platform/pmu-$SLURM_JOB_ID"
cd "$platform/pmu-$SLURM_JOB_ID"
ln -s "$root/solvent.data" solvent.data
srun --mpi=pmix --cpu-bind=verbose,cores /usr/bin/env -u LD_LIBRARY_PATH /usr/bin/perf stat \
    -e task-clock,cycles,instructions -x , -o counters.csv -- \
    /usr/bin/env LD_LIBRARY_PATH="$LD_LIBRARY_PATH" "$root/$platform/build/lmp_mpi" \
    -in "$root/in.obmd" -var warmup 25 -var timed 100 -var nbuf 1100 -log log.lammps \
    > stdout 2> bindings.err
