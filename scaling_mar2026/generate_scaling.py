
#!/usr/bin/env python3

import os
import shutil
from pathlib import Path
import yaml
import numpy as np
from argparse import ArgumentParser

parser = ArgumentParser()

parser.add_argument('-N', '--nodes', dest = 'nodes', action = 'append', nargs = 2, default = None)
parser.add_argument('-m', '--mode', dest = 'mode', type = str, default = 'power')
parser.add_argument('-H', '--hpc', dest = 'hpc', type = str, default = 'karolina')
parser.add_argument('-n', '--ncpus', dest = 'ncpus', type = int, default = None)
parser.add_argument('-g', '--ngpus', dest = 'ngpus', type = int, default = None)
parser.add_argument('-s', '--step', dest = 'step', type = int, default = 1)


# collect all arguments
args = parser.parse_args()

start_node = int(args.nodes[0][0])
end_node = int(args.nodes[0][1])

mode = str(args.mode)

step = args.step

hpc = str(args.hpc)

ncpus = int(args.ncpus)

ngpus = int(args.ngpus)

numNodes = end_node - start_node + 1


if(mode == 'power'):
    arr = np.array(range(int(np.log2(numNodes) + 1)))
    node_list = 2**arr
if(mode == 'linear'):
    node_list = [1] + list(range(2, numNodes + 1, step))


VEGA_SLURM = """#SBATCH --account=s25r06-03-users
"""

DEUCALION_SLURM = """#SBATCH --account=eehpc-dev-2025d12-050g
"""

KAROLINA_SLURM = """#SBATCH --account=eu-26-2
"""

# default on vega
partition_header = "#SBATCH --partition=gpu"
slurm_header = ""

if(hpc == 'vega'):
    slurm_header = VEGA_SLURM
    partition_header = "#SBATCH --partition=gpu" # dev-a100-80?
if(hpc == 'deucalion'):
    slurm_header = DEUCALION_SLURM
    partition_header = "" # dev-a100-80?
elif(hpc == 'karolina'):
    slurm_header = KAROLINA_SLURM
    partition_header = "#SBATCH --partition=qgpu" # qgpu?


def write_slurm_script(N, ncpus, ngpus):
        # Karolina qgpu requires whole GPU nodes for multi-node jobs.
        allocated_gpus = 8 if hpc == "karolina" and N > 1 else ngpus
        N_tmp = str(N).zfill(3)
        ncpus_tmp = str(ncpus).zfill(3)
        text = f'''#!/bin/bash
#SBATCH --job-name="scaling_LMP_{N_tmp}_{ncpus_tmp}_{ngpus}"
{partition_header}
{slurm_header}
#SBATCH --time=00:40:00
#SBATCH --nodes={N}
#SBATCH --ntasks-per-node={ncpus}
#SBATCH --gres=gpu:{allocated_gpus}
#SBATCH --output=output.out
#SBATCH --error=output.err

set -euo pipefail
export OMP_NUM_THREADS=1
export OMP_PROC_BIND=false

# source="../../build_kk/lmp_mpi"

# exec="/ceph/hpc/home/tilen.potisk/MultiXscale/MX-Coupling/OBMD-LAMMPS-extension/code/build_gpu/lmp_mpi"

# karolina
exec="{Path(__file__).resolve().parents[1] / 'lammps/build_mpip/lmp_mpi'}"

# source /cvmfs/software.eessi.io/versions/2025.06/init/lmod/bash

# module use /cvmfs/dev.eessi.io/lammps/versions/2025.06/software/linux/x86_64/amd/zen2/modules/all/

# module load LAMMPS/26e5f79b4e5aa77b65fc4fbf314b206bf0530b45-foss-2024a-ALL_OBMD

#module purge
#module load GCC/12.2.0
#module load CUDA/12.2.2
#module load CMake/3.24.3-GCCcore-12.2.0
#module load OpenMPI/4.1.4-GCC-12.2.0

set +u
source loadmodules.sh
set -u


python3 input.py

# pure cpu
# srun lmp -in in.simulation -log log.lammps

# gpu package acceleration
#srun $exec -sf gpu -pk gpu {ngpus} -in in.simulation -log log.lammps

mpirun -np "$SLURM_NTASKS" --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi' $exec -in in.simulation -log log.lammps

# kokkos package acceleration
# srun $exec -sf kk -k on g {ngpus} -pk kokkos newton on neigh half -in in.simulation -log log.lammps
'''

        return text

for N in node_list:
    itmp = str(N).zfill(3)
    workspace = Path(__file__).resolve().parent
    case = workspace / 'scaling' / f'node{itmp}_ngpus{ngpus}_ncpus{ncpus}'
    case.mkdir(parents=True, exist_ok=True)
    for filename in ('input.py', 'parameters.py', 'dpd.data', 'loadmodules.sh', 'box.yaml'):
        shutil.copy2(workspace / 'main' / filename, case / filename)
    file_vega = (case / f'run_N{itmp}n{ncpus}g{ngpus}.sbatch').open('w')
    text_vega = write_slurm_script(N, ncpus, ngpus)
    file_vega.write(text_vega)
    file_vega.close()

