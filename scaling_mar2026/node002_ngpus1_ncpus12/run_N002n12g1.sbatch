#!/bin/bash
#SBATCH --job-name="scaling_LMP_002_012_1"
#SBATCH --partition=qgpu
#SBATCH --account=eu-26-2

#SBATCH --time=00:40:00
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=12
#SBATCH --gres=gpu:1
#SBATCH --output=output.out
#SBATCH --error=output.err

export OMP_PROC_BIND=false

# source="../../build_kk/lmp_mpi"

# exec="/ceph/hpc/home/tilen.potisk/MultiXscale/MX-Coupling/OBMD-LAMMPS-extension/code/build_gpu/lmp_mpi"

# karolina
exec="../../lammps/build_mpip/lmp_mpi"

# source /cvmfs/software.eessi.io/versions/2025.06/init/lmod/bash

# module use /cvmfs/dev.eessi.io/lammps/versions/2025.06/software/linux/x86_64/amd/zen2/modules/all/

# module load LAMMPS/26e5f79b4e5aa77b65fc4fbf314b206bf0530b45-foss-2024a-ALL_OBMD

#module purge
#module load GCC/12.2.0
#module load CUDA/12.2.2
#module load CMake/3.24.3-GCCcore-12.2.0
#module load OpenMPI/4.1.4-GCC-12.2.0

source loadmodules.sh


python3 input.py

# pure cpu
# srun lmp -in in.simulation -log log.lammps

# gpu package acceleration
#srun $exec -sf gpu -pk gpu 1 -in in.simulation -log log.lammps

mpirun -np "$SLURM_NTASKS" --mca pml ucx --mca btl '^uct,ofi' --mca mtl '^ofi' $exec -in in.simulation -log log.lammps

# kokkos package acceleration
# srun $exec -sf kk -k on g 1 -pk kokkos newton on neigh half -in in.simulation -log log.lammps
