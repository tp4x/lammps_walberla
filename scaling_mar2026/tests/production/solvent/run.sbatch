#!/bin/bash
#SBATCH --job-name=solvent_ref
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:20:00
#SBATCH --array=0-2
#SBATCH --output=solvent-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root=$PWD
tests="$(realpath ../..)"
source "$tests/dpd_temperature_us_20261119/loadmodules.sh"
names=(equilibrium shear ultrasound)
case=${names[SLURM_ARRAY_TASK_ID]}
if [[ "$case" == shear ]]; then
    export SLURM_SUBMIT_DIR="$root/shear" SLURM_ARRAY_TASK_ID=0
    exec bash "$root/shear/moving_wall.sbatch"
fi
export FLOW_MODE=EQ COUPLING_MODE=coupled OMP_NUM_THREADS=1
unset MULTIXSCALE_CONSERVE_FACE_MASS MULTIXSCALE_SLIT_Y MULTIXSCALE_TRACE_FACE_MASS MULTIXSCALE_US_ONSITE_INLET
unset MULTIXSCALE_TRACE_STREAMED_FLUX MULTIXSCALE_IMPOSE_SHEAR_FLUX MULTIXSCALE_IMPOSE_NORMAL_FLUX MULTIXSCALE_AVERAGE_LINK_SHEAR
unset MULTIXSCALE_ACOUSTIC_C_MD_LBU MULTIXSCALE_BUSCALIONI_NORMAL_RELAXATION MULTIXSCALE_NORMAL_RELAXATION
unset MULTIXSCALE_RIGHT_CHARACTERISTIC_OUTFLOW MULTIXSCALE_RIGHT_SPONGE_STRENGTH
unset MULTIXSCALE_SHEAR_NORMAL_RELAXATION MULTIXSCALE_TANGENTIAL_RELAXATION MULTIXSCALE_RELAXATION_VIA_OBMD
unset MULTIXSCALE_RIGHT_EXTRAPOLATION_OUTFLOW MULTIXSCALE_TAPERED_FACE_RELAXATION
unset MULTIXSCALE_WIDE_LEFT_FACE_RELAXATION MULTIXSCALE_TAPER_LEFT_MD_RELAXATION
export LB_COUPLING_DIAGNOSTICS=1 MULTIXSCALE_POST_STREAM=1 MULTIXSCALE_SECOND_ORDER_FACE=1
origin="$tests/us_frequency_sweep_20261120/hydrogel160_solvent"
export MULTIXSCALE_IMPOSE_NORMAL_FLUX=1 MULTIXSCALE_TRACE_NORMAL_FLUX=1
export MULTIXSCALE_PAIRED_FACE_RELAXATION=1 MULTIXSCALE_TAPERED_FACE_RELAXATION=1
export MULTIXSCALE_WIDE_LEFT_FACE_RELAXATION=1 MULTIXSCALE_TAPER_LEFT_MD_RELAXATION=1
if [[ "$case" == ultrasound ]]; then
    export MULTIXSCALE_RIGHT_EXTRAPOLATION_OUTFLOW=1 MULTIXSCALE_US_ONSITE_INLET=1
fi
if [[ "$case" == ultrasound ]]; then
    artifacts="$(realpath "$root/ultrasound/inlet_artifacts")"
    manifest="$root/ultrasound/inlet_build/artifact_sha256.txt"
else
    artifacts="$(realpath "$origin/streamed-artifacts")"
    manifest="$origin/build/artifact_sha256.txt"
fi
(cd "$artifacts" && sha256sum -c "$manifest")
export LD_LIBRARY_PATH="$artifacts:${LD_LIBRARY_PATH:-}"
work="/scratch/project/eu-26-2/$(id -un)/solvent_production/$SLURM_JOB_ID"
mkdir -p "$work"
ln -s "$work" "$root/$case/run-$SLURM_ARRAY_JOB_ID"
cd "$work"
cp "$root/$case"/{input.py,parameters.py,settings.py,box.yaml,eq_reference.json} .
cp "$root/in.seed" .
run_lammps() {
    mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core \
      --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi' "$artifacts/lmp_mpi" "$@"
}
read -r lo hi length width height temp aij < <(python3 - <<'PY'
import parameters as p
print(p.xlo_md,p.xhi_md,p.xhi,p.yhi,p.zhi,p.temp,p.aij)
PY
)
run_lammps -var lo "$lo" -var hi "$hi" -var length "$length" -var width "$width" -var height "$height" -var temp "$temp" -var aij "$aij" -in in.seed -log log.seed > seed.out 2> seed.err
python3 - <<'PY'
import json,re
from pathlib import Path
rows=[]
for line in Path("seed.out").read_text().splitlines():
    if re.fullmatch(r'\s*\d+(?:\s+[-+.eE0-9]+){5}\s*', line):
        rows.append([float(x) for x in line.split()])
late=[r for r in rows if r[0]>=4000]
if len(late)<5: raise SystemExit("Missing equilibrated seed samples")
d=json.loads(Path("eq_reference.json").read_text())
d.update(mean_pressure=sum(r[3] for r in late)/len(late),mean_temperature=sum(r[2] for r in late)/len(late))
Path("eq_reference.json").write_text(json.dumps(d,indent=2)+"\n")
PY
python3 input.py
if [[ "$case" == ultrasound ]]; then
    python3 - <<'PY'
from pathlib import Path
import parameters as p
import settings as s
assert s.LB_STRIDE == p.nmd and s.EQ_STEPS % p.nmd == 0
Path("stage.in").write_text(
    f"run {s.EQ_STEPS}\n"
    f"fix_modify 3 start_ultrasound {s.AMPLITUDE} {1/(s.PERIOD*p.dt):.17g}\n"
    f"run {(s.DISCARD+s.CYCLES)*s.PERIOD} pre no\n"
)
PY
else
    printf 'run 16000\n' > stage.in
fi
sha256sum equilibrated.data in.seed in.simulation stage.in "$artifacts"/{lmp_mpi,liblammps_mpi.so.0,libespresso_walberla.so} > inputs.sha256
env | LC_ALL=C sort | awk -F= '$1 ~ /^(MULTIXSCALE_|FLOW_MODE$|COUPLING_MODE$|SHEAR_RATE_MD$)/' > coupling_options.txt
run_lammps -in in.simulation -log log.lammps > output.out 2> output.err
