#!/bin/bash
#SBATCH --job-name=prod_shear_support
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --gpus-per-node=1
#SBATCH --time=00:25:00
#SBATCH --array=0-4
#SBATCH --output=shear-support-%A_%a.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root=$PWD
tests="$(realpath ../../..)"
source "$tests/dpd_temperature_us_20261119/loadmodules.sh"
bundle="$tests/shear_force_support_20261122"
artifacts="$bundle/artifacts"
(cd "$artifacts" && sha256sum -c "$bundle/artifact_sha256.txt")
reference="$root/run-5478568-nu-0.0722803"
export LD_LIBRARY_PATH="$artifacts:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=1
for name in ${!MULTIXSCALE_@}; do unset "$name"; done
while IFS= read -r line; do export "$line"; done < "$reference/coupling_options.txt"
export MULTIXSCALE_TRACE_HANDOFF=1 LB_COUPLING_DIAGNOSTICS=1
tags=(full inner1 outer1 inner2 outer2)
tag=${tags[SLURM_ARRAY_TASK_ID]}
work="/scratch/project/eu-26-2/$(id -un)/solvent_production/$SLURM_JOB_ID"
mkdir -p "$work"
ln -s "$work" "$root/run-${SLURM_ARRAY_JOB_ID}-support-$tag"
cd "$work"
cp "$reference"/{parameters.py,settings.py,box.yaml,eq_reference.json,equilibrated.data,in.simulation} .
python3 - "$tag" <<'PY'
from pathlib import Path
import re
import sys
tag = sys.argv[1]
bounds = {"full":(7,11,29,33),"inner1":(10,11,29,30),"outer1":(7,8,32,33),
          "inner2":(9,11,29,31),"outer2":(7,9,31,33)}
lo,hi,rlo,rhi = bounds[tag]
path = Path("in.simulation")
s = path.read_text()
for region,left,right in (("leftshear",lo,hi),("rightshear",rlo,rhi)):
    s,n = re.subn(r"(?m)^region\s+"+region+r" block .*$",f"region {region} block {left} {right} 0 20 0 20 units box",s)
    assert n == 1
s,n = re.subn(r"(pressure_ref [^\n]+)",r"\1 shear_regions yes",s,count=1)
assert n == 1
s=s.replace("include         stage.in","fix summed all ave/chunk 100 10 1000 ndenprof c_peratom[4] norm none file md_total_xy.out\ninclude         stage.in")
path.write_text(s)
PY
printf 'run 48000\n' > stage.in
env | LC_ALL=C sort | awk -F= '$1 ~ /^(MULTIXSCALE_|FLOW_MODE$|COUPLING_MODE$|SHEAR_RATE_MD$|LB_COUPLING_DIAGNOSTICS$)/' > coupling_options.txt
sha256sum in.simulation stage.in equilibrated.data "$artifacts"/{lmp_mpi,liblammps_mpi.so.0,libespresso_walberla.so} > inputs.sha256
mpirun -np "$SLURM_NTASKS" --bind-to core --map-by core --mca pml ucx \
  --mca btl '^uct,ofi' --mca mtl '^ofi' "$artifacts/lmp_mpi" -in in.simulation -log log.lammps > output.out 2> output.err
