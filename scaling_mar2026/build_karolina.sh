#!/bin/sh

module purge
module load GCC/12.2.0
module load CUDA/12.2.2
module load CMake/3.24.3-GCCcore-12.2.0
module load OpenMPI/4.1.4-GCC-12.2.0

export CXX=/home/it4i-nikntar/OBMD-LAMMPS-extension/code/lib/kokkos/bin/nvcc_wrapper

mkdir -p build_kk

cd build_kk

cmake ../cmake \
-D PKG_DPD-BASIC=on \
-D PKG_MOLECULE=on \
-D PKG_OBMD=on \
-D PKG_RIGID=on \
-D PKG_EXTRA-DUMP=on \
-D PKG_EXTRA-MOLECULE=on \
-D BUILD_MPI=yes \
-D LAMMPS_MACHINE=mpi \
-D PKG_KOKKOS=on \
-D Kokkos_ARCH_PASCAL60=no \
-D Kokkos_ARCH_AMPERE80=yes \
-D Kokkos_ENABLE_CUDA=yes \
-D Kokkos_ENABLE_OPENMP=yes

make -j 12
