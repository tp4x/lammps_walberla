
#!/bin/bash

set -euo pipefail
cd "$(dirname "$0")"

maxnodes=${MAX_NODES:-2}      # maximum number of nodes to use
ranks=${RANKS_PER_NODE:-10}   # MPI ranks per node; must divide the LBM lattice
gpus=${GPUS_PER_NODE:-1}     # GPUs per node; multi-node qgpu requires 8
mode=${SCALE_MODE:-linear} # power or linear
hpc='karolina'

# Always regenerate particles after geometry changes.
(cd main && python3 generate_data.py)

python3 generate_scaling.py -N 1 ${maxnodes} -n ${ranks} -g ${gpus} -m ${mode} -H ${hpc}

for dir in ./scaling/node*_ngpus${gpus}_ncpus${ranks}/; do
  [[ -d "$dir" ]] || continue
  file=$(find "$dir" -maxdepth 1 -name '*.sbatch' -print -quit)
  echo "Prepared $file"
  if [[ ${SUBMIT:-0} == 1 ]]; then
    (cd "$dir" && sbatch "$(basename "$file")")
  fi
done

