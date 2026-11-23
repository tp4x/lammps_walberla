#!/bin/bash
#SBATCH --job-name=prod_shear_alpha
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:25:00
#SBATCH --array=0-3
#SBATCH --output=shear-alpha-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root="$PWD"
tests="$(realpath ../../..)"
source "$tests/dpd_temperature_us_20261119/loadmodules.sh"
reference="$root/run-5478568-nu-0.0722803"
origin="$tests/imposed_shear_flux_20261120"
artifacts="$(realpath "$origin/streamed-artifacts")"
(cd "$artifacts" && sha256sum -c "$origin/build/artifact_sha256.txt")
export LD_LIBRARY_PATH="$artifacts:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=1
for name in ${!MULTIXSCALE_@}; do unset "$name"; done
while IFS= read -r line; do export "$line"; done < "$reference/coupling_options.txt"
unset MULTIXSCALE_IMPOSE_SHEAR_FLUX MULTIXSCALE_AVERAGE_LINK_SHEAR
export LB_COUPLING_DIAGNOSTICS=1
alphas=(0.8366600265340756 0.90 0.8366600265340756 0.90)
alpha=${alphas[SLURM_ARRAY_TASK_ID]}
mode=nominal
if (( SLURM_ARRAY_TASK_ID >= 2 )); then
    mode=streamed
    export MULTIXSCALE_STREAMED_SHEAR_TRACTION=1
fi
work="/scratch/project/eu-26-2/$(id -un)/solvent_production/$SLURM_JOB_ID"
mkdir -p "$work"
ln -s "$work" "$root/run-${SLURM_ARRAY_JOB_ID}-alpha-$alpha-$mode"
cd "$work"
cp "$reference"/{input.py,parameters.py,settings.py,box.yaml,eq_reference.json,equilibrated.data,stage.in,coupling_options.txt} .
sed -i "s/^alpha = .*/alpha = $alpha/" parameters.py
python3 input.py
printf 'run 48000\n' > stage.in
env | LC_ALL=C sort | awk -F= '$1 ~ /^(MULTIXSCALE_|FLOW_MODE$|COUPLING_MODE$|SHEAR_RATE_MD$|LB_COUPLING_DIAGNOSTICS$)/' > coupling_options.txt
sha256sum equilibrated.data in.simulation stage.in "$artifacts"/{lmp_mpi,liblammps_mpi.so.0,libespresso_walberla.so} > inputs.sha256
mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core \
  --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi' "$artifacts/lmp_mpi" -in in.simulation -log log.lammps > output.out 2> output.err
