#!/bin/bash
#SBATCH --job-name=shear_moving_wall
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:35:00
#SBATCH --output=moving-wall-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root="$PWD"
ref=$(realpath run-5478171-nu-0.045)
source ../../../imposed_shear_flux_20261120/loadmodules.sh
artifact_dir=$(realpath ../../../shear_moving_wall_20261123/artifacts)
(cd "$artifact_dir" && sha256sum -c ../artifact_sha256.txt)
export LD_LIBRARY_PATH="$artifact_dir:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=1
for name in ${!MULTIXSCALE_@}; do unset "$name"; done
export COUPLING_MODE=coupled FLOW_MODE=shear SHEAR_RATE_MD=${4:--0.030}
export MULTIXSCALE_POST_STREAM=1 MULTIXSCALE_SECOND_ORDER_FACE=1
export MULTIXSCALE_PAIRED_FACE_RELAXATION=0.10 MULTIXSCALE_SHEAR_NORMAL_RELAXATION=1
export MULTIXSCALE_TANGENTIAL_RELAXATION=0.10 LB_COUPLING_DIAGNOSTICS=1 MULTIXSCALE_TRACE_STREAMED_FLUX=1
export MULTIXSCALE_SHEAR_START_MD=${2:-12000} MULTIXSCALE_SHEAR_RAMP_MD=${3:-4000}
alphas=(0.70 0.90)
alpha=${alphas[SLURM_ARRAY_TASK_ID]}
steps=${1:-36000}
variant=${6:-standard}
case "$variant" in
    standard) ;;
    no-tangential) unset MULTIXSCALE_TANGENTIAL_RELAXATION ;;
    no-kick) unset MULTIXSCALE_TANGENTIAL_RELAXATION MULTIXSCALE_SHEAR_NORMAL_RELAXATION MULTIXSCALE_PAIRED_FACE_RELAXATION ;;
    *) printf 'Unknown relaxation variant: %s\n' "$variant" >&2; exit 2 ;;
esac
suffix=
if [[ $variant != standard ]]; then suffix="-$variant"; fi
work="/scratch/project/eu-26-2/$USER/shear_moving_wall/run-$SLURM_JOB_ID"
mkdir -p "$work"
ln -s "$work" "$root/run-$SLURM_ARRAY_JOB_ID-moving-wall-alpha-$alpha$suffix"
cd "$work"
cp "$ref"/{input.py,parameters.py,settings.py,box.yaml,eq_reference.json,in.simulation,equilibrated.data} .
sed -i 's/^gamma_dpd = 9.0$/gamma_dpd = 4.5/' parameters.py
sed -i "s/^lbm_visc = .*/lbm_visc = ${5:-0.055}/" parameters.py
sed -i "s/^alpha = .*/alpha = $alpha/" parameters.py
python3 input.py
rg -q '^pair_coeff.* 4\.5 1\.0$' in.simulation
rg -q "mode shear rho_md 4 shear_velocity " in.simulation
printf 'run %s\n' "$steps" > stage.in
env | LC_ALL=C sort | awk -F= '$1 ~ /^(MULTIXSCALE_|FLOW_MODE$|COUPLING_MODE$|SHEAR_RATE_MD$|LB_COUPLING_DIAGNOSTICS$)/' > coupling_options.txt
sha256sum equilibrated.data in.simulation stage.in "$artifact_dir"/{lmp_mpi,liblammps_mpi.so.0,libespresso_walberla.so} > inputs.sha256
mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core \
  --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi' "$artifact_dir/lmp_mpi" -in in.simulation -log log.lammps >output.out 2>output.err
