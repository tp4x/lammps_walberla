#!/bin/bash
#SBATCH --job-name=prod_shared_link
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:15:00
#SBATCH --array=0-2
#SBATCH --output=shear-shared-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root="$PWD"
tests="$(realpath ../../..)"
source "$tests/dpd_temperature_us_20261119/loadmodules.sh"
origin="$tests/shared_link_target_20261120"
artifacts="$(realpath "$origin/streamed-artifacts")"
(cd "$artifacts" && sha256sum -c "$origin/build/artifact_sha256.txt")
archive="$origin/job-5463943"
prod="$root/legacy_simulations/run-5478217-weak-drive-shared-072"
tags=(archive-extended production-gain020 production-gain010)
index=$SLURM_ARRAY_TASK_ID
work="/scratch/project/eu-26-2/$(id -un)/solvent_production/$SLURM_JOB_ID"
mkdir -p "$work"
ln -s "$work" "$root/run-${SLURM_ARRAY_JOB_ID}-${tags[index]}"
cd "$work"
export LD_LIBRARY_PATH="$artifacts:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=1 COUPLING_MODE=coupled
for name in ${!MULTIXSCALE_@}; do unset "$name"; done
while IFS= read -r line; do export "$line"; done < "$archive/shear/options.txt"
if (( index == 0 )); then
    cp "$archive"/{parameters.py,box.yaml,settings.py,eq_reference.json} .
    cp "$archive/shear"/{in.simulation,equilibrated.data} .
else
    cp "$prod"/{input.py,parameters.py,settings.py,box.yaml,eq_reference.json,equilibrated.data} .
    if (( index == 2 )); then
        export MULTIXSCALE_PAIRED_FACE_RELAXATION=0.10 MULTIXSCALE_TANGENTIAL_RELAXATION=0.10
    fi
    python3 -B input.py
    sed -i 's/fix             velprof all ave\/chunk 100 10 1000/fix             velprof all ave\/chunk 10 1 10/' in.simulation
    rg -q 'velprof all ave/chunk 10 1 10' in.simulation
fi
printf 'run 24000\n' > stage.in
env | LC_ALL=C sort | awk -F= '$1 ~ /^(MULTIXSCALE_|FLOW_MODE$|SHEAR_RATE_MD$|LB_COUPLING_DIAGNOSTICS$)/' > options.txt
sha256sum in.simulation stage.in equilibrated.data "$artifacts"/{lmp_mpi,liblammps_mpi.so.0,libespresso_walberla.so} > inputs.sha256
mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core --mca pml ucx \
    --mca btl '^uct,ofi' --mca mtl '^ofi' "$artifacts/lmp_mpi" \
    -in in.simulation -log log.lammps > output.out 2> output.err
