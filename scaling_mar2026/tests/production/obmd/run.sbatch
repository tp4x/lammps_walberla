#!/bin/bash
#SBATCH --job-name=obmd_eq
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:20:00
#SBATCH --output=obmd-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root="$PWD"
tests="$(realpath ../..)"
source "$tests/coupled_gpu_20261122/loadmodules.sh"
export OMP_NUM_THREADS=1
while read -r option; do
    case "$option" in MULTIXSCALE_*|LB_COUPLING_*) unset "$option";; esac
done < <(compgen -e)
build="${OBMD_BUILD_DIR:-$(cat "$tests/obmd_reduction_20261122/build-directory-pair.txt")}"
build="$(realpath "$build")"
export LD_LIBRARY_PATH="$build:/apps/all/CUDA/12.4.0/lib64:${LD_LIBRARY_PATH:-}"
targets=(605 1050 1450)
index="${SLURM_ARRAY_TASK_ID:-0}"
target="${OBMD_BUFFER_TARGET:-${targets[index]}}"
nbuf="$(awk -v n="$target" 'BEGIN {print int(n/0.55 + 0.5)}')"
steps="${OBMD_STEPS:-20000}"
seed="${OBMD_SEED:-$tests/us_frequency_sweep_20261120/hydrogel_wide_seed/seeds/solvent/solvent.data}"
work="/scratch/project/eu-26-2/$USER/production/obmd/$SLURM_JOB_ID"
mkdir -p "$work"
ln -s "$work" "$root/target-${target}-${SLURM_ARRAY_JOB_ID:-$SLURM_JOB_ID}"
cd "$work"
cp "$root/in.equilibrium" .
ln -s "$(realpath "$seed")" solvent.data
printf 'obmd_target=%s\nnbuf=%s\nsteps=%s\nexecutable=%s/lmp_mpi\n' "$target" "$nbuf" "$steps" "$build" > run_metadata.txt
sha256sum in.equilibrium solvent.data "$build/lmp_mpi" "$build/liblammps_mpi.so" > inputs.sha256
mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core \
    --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi' \
    "$build/lmp_mpi" -var nbuf "$nbuf" -var steps "$steps" -in in.equilibrium > output.out 2> output.err
