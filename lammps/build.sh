#!/bin/bash

mkdir -p build

cd build

export Boost_ROOT=$BOOST_ROOT

cmake ../cmake \
-D PKG_DPD-BASIC=on \
-D CMAKE_C_COMPILER=$(which gcc) \
-D CMAKE_CXX_COMPILER=$(which g++) \
-D PKG_MOLECULE=on \
-D PKG_OBMD=on \
-D PKG_MDLBM=on \
-D BUILD_MPI=yes \
-D BUILD_SHARED_LIBS=on \
-D CMAKE_BUILD_TYPE=Debug \
-D LAMMPS_BUILD_WITH_WALBERLA=on \
-D ESPRESSO_BUILD_WITH_WALBERLA_AVX=OFF \
-D CMAKE_EXPORT_COMPILE_COMMANDS=on \
-D LAMMPS_MACHINE=mpi

make -j8

