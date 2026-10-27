#!/bin/bash

mkdir -p build_gprof_shared_off_off 

cd build_gprof_shared_off_off

export Boost_ROOT=$BOOST_ROOT

cmake ../cmake \
-D PKG_DPD-BASIC=on \
-D CMAKE_C_COMPILER=$(which gcc) \
-D CMAKE_CXX_COMPILER=$(which g++) \
-D PKG_MOLECULE=on \
-D PKG_OBMD=on \
-D PKG_MDLBM=on \
-D BUILD_MPI=yes \
-D BUILD_SHARED_LIBS=OFF \
-D CMAKE_BUILD_TYPE=Release \
-D LAMMPS_BUILD_WITH_WALBERLA=on \
-D ESPRESSO_BUILD_WITH_WALBERLA_AVX=OFF \
-D CMAKE_EXPORT_COMPILE_COMMANDS=on \
-D CMAKE_CXX_FLAGS_RELEASE="-O3 -g -pg -DNDEBUG" \
-D CMAKE_EXE_LINKER_FLAGS="-pg" \
-D LAMMPS_MACHINE=mpi

make -j24

