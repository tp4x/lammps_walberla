#!/bin/bash
#SBATCH --job-name=prod_shear_geometry
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:15:00
#SBATCH --array=0-1
#SBATCH --output=shear-geometry-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root="$PWD"
tests="$(realpath ../../..)"
source "$tests/dpd_temperature_us_20261119/loadmodules.sh"
reference="$root/legacy_simulations/run-5478061"
origin="$tests/imposed_shear_flux_20261120"
artifacts="$(realpath "$origin/streamed-artifacts")"
(cd "$artifacts" && sha256sum -c "$origin/build/artifact_sha256.txt")
export LD_LIBRARY_PATH="$artifacts:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=1
for name in ${!MULTIXSCALE_@}; do unset "$name"; done
while IFS= read -r line; do export "$line"; done < "$reference/coupling_options.txt"
export LB_COUPLING_DIAGNOSTICS=1
gammas=(9 36)
index=$SLURM_ARRAY_TASK_ID
gamma=${gammas[index]}
viscosity=0.045
work="/scratch/project/eu-26-2/$(id -un)/solvent_production/$SLURM_JOB_ID"
mkdir -p "$work"
ln -s "$work" "$root/run-${SLURM_ARRAY_JOB_ID}-faces12-28-gamma-${gamma}"
cd "$work"
cp "$reference"/{input.py,parameters.py,settings.py,box.yaml,eq_reference.json,equilibrated.data,stage.in,coupling_options.txt} .
sed -i "s/^lbm_visc = .*/lbm_visc = $viscosity/" parameters.py
sed -i "s/^gamma_dpd = .*/gamma_dpd = $gamma.0/" parameters.py
sed -i "s/^Nx_cont = .*/Nx_cont = 8/" parameters.py
python3 input.py
sed -i '/^read_data /a region staged_domain block 8.0 32.0 INF INF INF INF units box\ngroup staged_inside region staged_domain\ngroup staged_outside subtract all staged_inside\ndelete_atoms group staged_outside compress no' in.simulation
env | LC_ALL=C sort | awk -F= '$1 ~ /^(MULTIXSCALE_|FLOW_MODE$|COUPLING_MODE$|SHEAR_RATE_MD$)/' > coupling_options.txt
sha256sum equilibrated.data in.simulation stage.in "$artifacts"/{lmp_mpi,liblammps_mpi.so.0,libespresso_walberla.so} > inputs.sha256
mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core \
  --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi' "$artifacts/lmp_mpi" -in in.simulation -log log.lammps > output.out 2> output.err
