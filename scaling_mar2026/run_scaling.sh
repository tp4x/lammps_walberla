
#!/bin/bash

# Deletes previously measured data 
bash clean_all.sh

maxnodes=2      # maximum number of nodes to use
ranks=12         # number of ranks per node (same as GPUs)
gpus=1          # number of GPUs per node
mode='linear'   # 'power' = 1, 2, 4, 8, 16, ... 'linear' = 1, 2, 3, 4, 5, ...
hpc='karolina'  # 'vega' or 'deucalion' or 'karolina', any other value does not specify an account in SBATCH

python3 generate_scaling.py -N 1 ${maxnodes} -n ${ranks} -g ${gpus} -m ${mode} -H ${hpc}

directory='.'

for dir in $directory/node*/
do
  cd $dir
  file=$(find -type f -name '*.sbatch')
  echo "Running sbatch $file"
  #sbatch $file
  cd ..
done

