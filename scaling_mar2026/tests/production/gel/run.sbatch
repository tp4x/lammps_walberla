#!/bin/bash
#SBATCH --job-name=prod_gel
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:30:00
#SBATCH --array=0-3
#SBATCH --output=gel-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root="$PWD"
source ../../dpd_temperature_us_20261119/loadmodules.sh
if [[ "${PRODUCTION_GEL_INLET:-onsite}" == "onsite" ]]; then
    inlet_root="$root/../solvent/ultrasound"
    artifacts="$(realpath "$inlet_root/inlet_artifacts")"
    manifest="$inlet_root/inlet_build/artifact_sha256.txt"
    export MULTIXSCALE_US_ONSITE_INLET=1
else
    artifacts="$(realpath ../../gel_longitudinal_damping_20261121/artifacts)"
    manifest="$root/../../gel_longitudinal_damping_20261121/build/artifact_sha256.txt"
    unset MULTIXSCALE_US_ONSITE_INLET
fi
(cd "$artifacts" && sha256sum -c "$manifest")
export LD_LIBRARY_PATH="$artifacts:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=1 FLOW_MODE=EQ COUPLING_MODE=coupled
export MULTIXSCALE_POST_STREAM=1 MULTIXSCALE_IMPOSE_NORMAL_FLUX=1
export MULTIXSCALE_RIGHT_EXTRAPOLATION_OUTFLOW=1 MULTIXSCALE_SECOND_ORDER_FACE=1
export MULTIXSCALE_PAIRED_FACE_RELAXATION=1.00 MULTIXSCALE_TAPERED_FACE_RELAXATION=1
export MULTIXSCALE_WIDE_LEFT_FACE_RELAXATION=1 MULTIXSCALE_TAPER_LEFT_MD_RELAXATION=1
export LB_COUPLING_DIAGNOSTICS=1
unset MULTIXSCALE_CONSERVE_FACE_MASS MULTIXSCALE_SLIT_Y MULTIXSCALE_TRACE_FACE_MASS
unset MULTIXSCALE_ACOUSTIC_C_MD_LBU MULTIXSCALE_RIGHT_CHARACTERISTIC_OUTFLOW
unset MULTIXSCALE_RIGHT_SPONGE_STRENGTH MULTIXSCALE_BUSCALIONI_NORMAL_RELAXATION
unset MULTIXSCALE_NORMAL_RELAXATION MULTIXSCALE_TANGENTIAL_RELAXATION
widths=(0 12 24 48)
export GEL_WIDTH="${widths[SLURM_ARRAY_TASK_ID]}"
folder="/scratch/project/eu-26-2/it4i-tpotisk/production_gel/$SLURM_JOB_ID"
mkdir -p "$folder"/{seed,production}
ln -s "$folder" "$root/width-${GEL_WIDTH}-${SLURM_ARRAY_JOB_ID}"
cd "$folder"
cp "$root"/{in.solvent,in.equilibration,network.py} seed/
cp "$root"/{input.py,parameters.py,box.yaml,eq_reference.json,settings.py} production/
run_lammps() {
    mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core \
        --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi' \
        "$artifacts/lmp_mpi" -in "$1" -log "$2.log" > "$2.out" 2>"$2.err"
}
if [[ -n "${GEL_TEST_VISCOSITY:-}" ]]; then
    [[ "$GEL_TEST_VISCOSITY" =~ ^[0-9]+([.][0-9]+)?$ ]]
    sed -i "s/^longitudinal_viscosity = .*/longitudinal_viscosity = $GEL_TEST_VISCOSITY/" production/parameters.py
fi
cd seed
if [[ -n "${PRODUCTION_GEL_SEED_ARRAY:-}" ]]; then
    [[ "${GEL_POLYMER_FACTOR:-1}" == 1 ]]
    seed_run="width-${GEL_WIDTH}-${PRODUCTION_GEL_SEED_ARRAY}"
    seed_path="$root/$seed_run/seed/equilibrated.data"
    if [[ ! -f "$seed_path" ]]; then
        seed_path="$root/legacy_simulations/$seed_run/seed/equilibrated.data"
    fi
    cp "$seed_path" .
else
    run_lammps in.solvent bath
    if (( GEL_WIDTH )); then
        python3 network.py solvent.data network.data "$GEL_WIDTH" > network.log
        run_lammps in.equilibration equilibration
    else
        cp solvent.data equilibrated.data
    fi
fi
cd ../production
ln -s ../seed/equilibrated.data equilibrated.data
python3 input.py
python3 - <<'PY'
from pathlib import Path
import parameters as p
import settings as s
Path("stage.in").write_text(f"run {s.EQ_STEPS}\n"
    f"fix_modify 3 start_ultrasound {s.AMPLITUDE} {1/(p.dt*s.PERIOD):.17g}\n"
    f"run {(s.DISCARD+s.CYCLES)*s.PERIOD} pre no\n")
PY
env | sort | awk -F= '$1 ~ /^(MULTIXSCALE_|LB_COUPLING|GEL_|FLOW_MODE|COUPLING_MODE)/' > coupling_options.txt
sha256sum equilibrated.data in.simulation stage.in "$artifacts/lmp_mpi" "$artifacts/libespresso_walberla.so" > inputs.sha256
run_lammps in.simulation output
