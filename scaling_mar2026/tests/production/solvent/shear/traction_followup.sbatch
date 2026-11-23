#!/bin/bash
#SBATCH --job-name=prod_shear_flux
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:15:00
#SBATCH --array=0-2
#SBATCH --output=shear-flux-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root="$PWD"
tests="$(realpath ../../..)"
source "$tests/dpd_temperature_us_20261119/loadmodules.sh"
reference="$root/legacy_simulations/run-5478061"
origin="$tests/imposed_shear_flux_20261120"
if [[ "$SLURM_ARRAY_TASK_ID" != 0 ]]; then
    origin="$tests/shared_link_target_20261120"
fi
artifacts="$(realpath "$origin/streamed-artifacts")"
(cd "$artifacts" && sha256sum -c "$origin/build/artifact_sha256.txt")
export LD_LIBRARY_PATH="$artifacts:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=1
for name in ${!MULTIXSCALE_@}; do unset "$name"; done
while IFS= read -r line; do export "$line"; done < "$reference/coupling_options.txt"
export LB_COUPLING_DIAGNOSTICS=1
viscosities=(0.065 0.065 0.0722803)
tags=(weak-drive-control weak-drive-shared-065 weak-drive-shared-072)
index=$SLURM_ARRAY_TASK_ID
viscosity=${viscosities[index]}
export SHEAR_RATE_MD=-0.0075
if [[ "$index" != 0 ]]; then
    export MULTIXSCALE_IMPOSE_SHEAR_FLUX=1 MULTIXSCALE_AVERAGE_LINK_SHEAR=1 MULTIXSCALE_RELAXATION_VIA_OBMD=1
fi
work="/scratch/project/eu-26-2/$(id -un)/solvent_production/$SLURM_JOB_ID"
mkdir -p "$work"
ln -s "$work" "$root/run-${SLURM_ARRAY_JOB_ID}-${tags[index]}"
cd "$work"
cp "$reference"/{input.py,parameters.py,settings.py,box.yaml,eq_reference.json,equilibrated.data,stage.in,coupling_options.txt} .
sed -i "s/^lbm_visc = .*/lbm_visc = $viscosity/" parameters.py
python3 input.py
env | LC_ALL=C sort | awk -F= '$1 ~ /^(MULTIXSCALE_|FLOW_MODE$|COUPLING_MODE$|SHEAR_RATE_MD$)/' > coupling_options.txt
sha256sum equilibrated.data in.simulation stage.in "$artifacts"/{lmp_mpi,liblammps_mpi.so.0,libespresso_walberla.so} > inputs.sha256
mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core \
  --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi' "$artifacts/lmp_mpi" -in in.simulation -log log.lammps > output.out 2> output.err
