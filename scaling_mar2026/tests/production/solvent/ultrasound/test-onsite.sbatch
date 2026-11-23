#!/bin/bash
#SBATCH --job-name=onsite_inlet_ab
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:15:00
#SBATCH --array=0-1
#SBATCH --output=inlet-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root=$PWD
tests="$(realpath ../../..)"
source "$tests/dpd_temperature_us_20261119/loadmodules.sh"
artifacts="$(realpath inlet_artifacts)"
(cd "$artifacts" && sha256sum -c "$root/inlet_build/artifact_sha256.txt")
export LD_LIBRARY_PATH="$artifacts:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=1 LB_COUPLING_DIAGNOSTICS=1
unset MULTIXSCALE_US_ONSITE_INLET MULTIXSCALE_CONSERVE_FACE_MASS MULTIXSCALE_SLIT_Y
while IFS= read -r option; do export "$option"; done < legacy_simulations/run-5478044/coupling_options.txt
case=legacy-inlet
if (( SLURM_ARRAY_TASK_ID == 1 )); then
    export MULTIXSCALE_US_ONSITE_INLET=1
    case=onsite-inlet
fi
work="/scratch/project/eu-26-2/$(id -un)/onsite_inlet/$SLURM_JOB_ID"
mkdir -p "$work"
ln -s "$work" "$case-$SLURM_ARRAY_JOB_ID"
cp "$root/legacy_simulations/run-5478044"/{in.simulation,stage.in,parameters.py,settings.py,box.yaml,eq_reference.json,equilibrated.data} "$work"/
cd "$work"
env | LC_ALL=C sort | awk -F= '$1 ~ /^(MULTIXSCALE_|FLOW_MODE$|COUPLING_MODE$|LB_COUPLING_DIAGNOSTICS$)/' > coupling_options.txt
sha256sum in.simulation stage.in equilibrated.data "$artifacts"/{lmp_mpi,liblammps_mpi.so.0,libespresso_walberla.so} > inputs.sha256
mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core --mca pml ucx \
  --mca btl '^uct,ofi' --mca mtl '^ofi' "$artifacts/lmp_mpi" -in in.simulation > output.out 2> output.err
