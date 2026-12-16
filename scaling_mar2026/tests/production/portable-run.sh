#!/usr/bin/env bash
set -euo pipefail

production=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
case_name=${1:?Specify equilibrium, shear, ultrasound, gel, or obmd}
case "$case_name" in
    equilibrium|shear|ultrasound) deck="$production/solvent/$case_name";;
    gel|obmd) deck="$production/$case_name";;
    *) printf 'Unknown case %s\n' "$case_name" >&2; exit 2;;
esac
work=${2:?Specify a new run directory}
[[ ${LAMMPS_BIN:?Set LAMMPS_BIN to the rebuilt LAMMPS executable} = /* && -x "$LAMMPS_BIN" ]]
export SLURM_NTASKS=${SLURM_NTASKS:-${MPI_RANKS:-1}} OMP_NUM_THREADS=1
read -r -a mpi <<< "${MPI_LAUNCH:-mpirun -np}"
isolate_virtual_core=${MULTIXSCALE_ISOLATE_VIRTUAL_CORE:-0}
case "$isolate_virtual_core" in
    0) ;;
    1)
        if [[ "$case_name" == shear || "$case_name" == obmd || ${COUPLING_MODE:-coupled} != coupled ]]; then
            printf 'Virtual LBM core isolation requires a coupled equilibrium, ultrasound or gel run.\n' >&2
            exit 2
        fi;;
    *) printf 'MULTIXSCALE_ISOLATE_VIRTUAL_CORE must be 0 or 1.\n' >&2; exit 2;;
esac
for name in ${!MULTIXSCALE_@} ${!LB_COUPLING_@}; do unset "$name"; done
export FLOW_MODE=EQ COUPLING_MODE=${COUPLING_MODE:-coupled}
if [[ "$case_name" != equilibrium && "$COUPLING_MODE" != coupled ]]; then
    printf 'Only equilibrium supports the nocoup control in this launcher.\n' >&2
    exit 2
fi
if [[ -n ${EQ_SEED_DIR:-} && ( "$case_name" != equilibrium || "$EQ_SEED_DIR" != /* ) ]]; then
    printf 'EQ_SEED_DIR must be an absolute path and is supported only for equilibrium.\n' >&2
    exit 2
fi
revision=$(git -C "$production" rev-parse HEAD)
mkdir -- "$work"
cd -- "$work"
printf 'revision=%s\njob=%s\nranks=%s\nlauncher=%s\nbinary=%s\n' \
    "$revision" "${SLURM_JOB_ID:-local}" "$SLURM_NTASKS" "${mpi[*]}" "$LAMMPS_BIN" > provenance.txt
ldd "$LAMMPS_BIN" > linked-libraries.txt
sha256sum "$LAMMPS_BIN" > binary.sha256
awk '/=> \// {print $3}' linked-libraries.txt | sort -u | xargs -r -d '\n' sha256sum >> binary.sha256

run_lammps() {
    local input=$1 label=$2
    shift 2
    "${mpi[@]}" "$SLURM_NTASKS" "$LAMMPS_BIN" -in "$input" -log "log.$label" "$@" > "$label.out" 2> "$label.err"
}

if [[ "$case_name" == obmd ]]; then
    cp "$deck/in.equilibrium" "$production/solvent/in.seed" .
    run_lammps in.seed seed -var lo 25 -var hi 135 -var length 160 -var width 10 \
        -var height 10 -var temp 0.1 -var aij 56.4
    mv equilibrated.data solvent.data
    sha256sum in.seed in.equilibrium solvent.data > inputs.sha256
    run_lammps in.equilibrium lammps -var nbuf "${OBMD_NBUF:-1100}" -var steps "${RUN_STEPS:-20000}"
    exit
fi

cp "$deck"/{input.py,parameters.py,settings.py,box.yaml} .
if [[ "$case_name" == gel ]]; then export GEL_WIDTH=${GEL_WIDTH:-12}; fi
# Bootstrap parameter imports before the measured seed pressure is available.
printf '{"aij":56.4,"mean_pressure":90.36}\n' > eq_reference.json
if [[ "$case_name" == shear ]]; then
    export FLOW_MODE=shear SHEAR_RATE_MD=${SHEAR_RATE_MD:--0.030}
    sed -i 's/^gamma_dpd = .*/gamma_dpd = 4.5/; s/^lbm_visc = .*/lbm_visc = 0.055/' parameters.py
fi
python3 input.py > /dev/null  # validate the rank decomposition before running the seed

if [[ -n ${EQ_SEED_DIR:-} ]]; then
    cp "$EQ_SEED_DIR"/{equilibrated.data,eq_reference.json} .
    cmp box.yaml "$EQ_SEED_DIR/box.yaml"
elif [[ "$case_name" == gel ]]; then
    cp "$deck"/{in.solvent,in.equilibration,network.py} .
    run_lammps in.solvent seed
    if [[ "$GEL_WIDTH" == 0 ]]; then
        cp solvent.data equilibrated.data
    else
        python3 network.py solvent.data network.data "$GEL_WIDTH" > network.log
        run_lammps in.equilibration gel-equilibration
    fi
else
    cp "$production/solvent/in.seed" .
    python3 -c 'import parameters as p; print(p.xlo_md,p.xhi_md,p.xhi,p.yhi,p.zhi,p.temp,p.aij)' > seed-geometry.txt
    read -r lo hi length width height temp aij < seed-geometry.txt
    run_lammps in.seed seed -var lo "$lo" -var hi "$hi" -var length "$length" \
        -var width "$width" -var height "$height" -var temp "$temp" -var aij "$aij"
fi

if [[ -z ${EQ_SEED_DIR:-} ]]; then
    python3 - <<'PY'
import json
import math
from pathlib import Path

rows = []
for line in Path("seed.out").read_text().splitlines():
    fields = line.split()
    if len(fields) == 6 and fields[0].isdigit():
        try:
            row = [float(value) for value in fields]
        except ValueError:
            continue
        if row[0] >= 4000:
            rows.append(row)
if len(rows) < 5 or any(not math.isfinite(row[3]) for row in rows):
    raise SystemExit("Missing finite DPD seed pressure samples")
path = Path("eq_reference.json")
reference = json.loads(path.read_text())
reference["mean_pressure"] = sum(row[3] for row in rows) / len(rows)
path.write_text(json.dumps(reference, indent=2) + "\n")
PY
fi

if [[ "$isolate_virtual_core" == 1 ]]; then export MULTIXSCALE_ISOLATE_VIRTUAL_CORE=1; fi
export MULTIXSCALE_POST_STREAM=1 MULTIXSCALE_SECOND_ORDER_FACE=1
if [[ ${LB_DIAGNOSTICS:-1} == 1 ]]; then export LB_COUPLING_DIAGNOSTICS=1; fi
case "$case_name" in
    equilibrium)
        export MULTIXSCALE_IMPOSE_NORMAL_FLUX=1
        printf 'run %s\nrun %s pre no\n' "${WARMUP_STEPS:-2000}" "${RUN_STEPS:-16000}" > stage.in;;
    shear)
        export MULTIXSCALE_PAIRED_FACE_RELAXATION=0.10 MULTIXSCALE_SHEAR_NORMAL_RELAXATION=1
        export MULTIXSCALE_TANGENTIAL_RELAXATION=0.10 MULTIXSCALE_TRACE_STREAMED_FLUX=1
        export MULTIXSCALE_SHEAR_START_MD=12000 MULTIXSCALE_SHEAR_RAMP_MD=4000
        printf 'run %s\n' "${RUN_STEPS:-36000}" > stage.in;;
    ultrasound|gel)
        export MULTIXSCALE_US_ONSITE_INLET=1 MULTIXSCALE_RIGHT_EXTRAPOLATION_OUTFLOW=1
        export MULTIXSCALE_IMPOSE_NORMAL_FLUX=1 MULTIXSCALE_PAIRED_FACE_RELAXATION=1
        export MULTIXSCALE_TAPERED_FACE_RELAXATION=1 MULTIXSCALE_WIDE_LEFT_FACE_RELAXATION=1
        export MULTIXSCALE_TAPER_LEFT_MD_RELAXATION=1
        python3 - <<'PY'
import os
from pathlib import Path
import parameters as p
import settings as s

steps = int(os.environ.get("RUN_STEPS", (s.DISCARD + s.CYCLES) * s.PERIOD))
snapshot = "write_data geometry.data nocoeff\n" if os.environ.get("GEL_SNAPSHOT") == "1" else ""
Path("stage.in").write_text(
    f"run {s.EQ_STEPS}\n"
    f"fix_modify 3 start_ultrasound {s.AMPLITUDE} {1 / (p.dt * s.PERIOD):.17g}\n"
    f"run {steps} pre no\n"
    + snapshot
)
PY
        ;;
esac
python3 input.py
env | LC_ALL=C sort | awk -F= '$1 ~ /^(MULTIXSCALE_|LB_COUPLING_|FLOW_MODE$|COUPLING_MODE$|GEL_WIDTH$|SHEAR_RATE_MD$)/' > coupling_options.txt
sha256sum equilibrated.data box.yaml eq_reference.json in.simulation stage.in > inputs.sha256
run_lammps in.simulation lammps
if [[ "$isolate_virtual_core" == 1 ]] && ! grep -Fq 'WLBLMP virtual core isolation active' lammps.out; then
    printf 'The selected LAMMPS binary did not confirm virtual core isolation. Check the build and linked libraries.\n' >&2
    exit 1
fi
