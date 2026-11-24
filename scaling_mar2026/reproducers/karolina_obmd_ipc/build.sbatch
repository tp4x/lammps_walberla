#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --time=00:25:00
#SBATCH --output=build-%j.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
variant=$1
source /cvmfs/software.eessi.io/versions/2023.06/init/lmod/bash
module load GCC/13.2.0 OpenMPI/4.1.6-GCC-13.2.0 CMake/3.27.6-GCCcore-13.2.0
export LD_LIBRARY_PATH="$EBROOTGCCCORE/lib64:$EBROOTGCCCORE/lib:${LD_LIBRARY_PATH:-}"
gcc --version
mpirun --version
lscpu
flags=()
if [[ $variant == tuned ]]; then
    flags=(-DCMAKE_CXX_FLAGS=-mcpu=a64fx -DCMAKE_C_FLAGS=-mcpu=a64fx -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON)
fi
cmake -S ../lammps/cmake -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
    -DLAMMPS_MACHINE=mpi -DBUILD_MPI=ON -DBUILD_SHARED_LIBS=ON -DPKG_DPD-BASIC=ON \
    -DPKG_OBMD=ON -DLAMMPS_BUILD_WITH_WALBERLA=OFF "${flags[@]}"
cmake --build build --target lmp --parallel "$SLURM_CPUS_PER_TASK"
file build/lmp_mpi
ldd build/lmp_mpi | tee linked-libraries.txt
if /usr/bin/grep -q 'not found' linked-libraries.txt; then exit 1; fi
build/lmp_mpi -h > lammps-help.txt
sha256sum build/lmp_mpi build/liblammps_mpi.so > binary.sha256
