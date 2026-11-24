#!/bin/bash -l
#SBATCH --job-name=obmd-pmu
#SBATCH --partition=qcpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --hint=nomultithread
#SBATCH --time=03:00:00

set -euo pipefail

# Arguments: source revision, directory with the original inputs and hashes.
revision=${1:?Supply the Deucalion source revision}
inputs=$(realpath "${2:?Supply the Deucalion input directory}")
[[ $(uname -m) == x86_64 ]]
root=$(git -C "$SLURM_SUBMIT_DIR" rev-parse --show-toplevel)
revision=$(git -C "$root" rev-parse --verify "$revision^{commit}")
run="$SLURM_SUBMIT_DIR/job-$SLURM_JOB_ID"
mkdir "$run"
cd "$run"

cp --dereference -- "$inputs/in.obmd" "$inputs/solvent.data" "$inputs/deucalion.sha256" .
sha256sum in.obmd solvent.data > karolina.sha256
diff -u deucalion.sha256 karolina.sha256 > input-hash-check.txt
printf '%s\n' "$SLURM_JOB_ID" > job-id.txt
printf '%s\n' "$revision" > source-revision.txt

module purge
module load OpenMPI/4.1.6-GCC-13.2.0 CMake/3.27.6-GCCcore-13.2.0
export OMP_NUM_THREADS=1 FLOW_MODE=EQ MULTIXSCALE_PROFILE=0
export LC_ALL=C
lscpu > lscpu.txt
{
    module list
    gcc --version
    g++ --version
    mpirun --version
    mpicxx --showme
    cmake --version
} > toolchain.txt 2>&1

mkdir source
git -C "$root" archive "$revision" lammps | tar -x -C source
cmake -S source/lammps/cmake -B build \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc -DCMAKE_CXX_COMPILER=g++ \
    -DCMAKE_C_FLAGS=-march=native -DCMAKE_CXX_FLAGS=-march=native \
    -DBUILD_MPI=ON -DBUILD_OMP=OFF -DPKG_DPD-BASIC=ON -DPKG_OBMD=ON \
    -DLAMMPS_BUILD_WITH_WALBERLA=OFF -DLAMMPS_MACHINE=mpi \
    > configure.log 2>&1
cmake --build build --parallel "$SLURM_CPUS_PER_TASK" > build.log 2>&1
exe="$run/build/lmp_mpi"
sha256sum "$exe" > executable.sha256
ldd "$exe" > executable-libraries.txt

for repeat in 1 2 3; do
    mkdir "repeat-$repeat"
    (
        cd "repeat-$repeat"
        ln -s ../solvent.data solvent.data
        launcher=(mpirun -np 1 --map-by core --bind-to core --report-bindings)
        args=("$exe" -in "$run/in.obmd" -var warmup 25 -var timed 100 -var nbuf 1100 -log log.lammps)
        status=0
        "${launcher[@]}" perf stat -e task-clock,cycles,instructions -x , -o counters.csv -- \
            "${args[@]}" > stdout.txt 2> stderr.txt || status=$?
        printf '%s\n' "$status" > perf-exit-status.txt
        if (( status != 0 )) && [[ ! -e log.lammps ]]; then
            timing_status=0
            "${launcher[@]}" "${args[@]}" > timing-only.stdout.txt 2> timing-only.stderr.txt || timing_status=$?
            printf '%s\n' "$timing_status" > timing-only-exit-status.txt
        fi
        if (( status != 0 )); then
            printf 'Repeat %s exited with status %s. See repeat-%s/stderr.txt.\n' \
                "$repeat" "$status" "$repeat" >&2
        fi
    )
done
