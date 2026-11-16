source /cvmfs/software.eessi.io/versions/2023.06/init/lmod/bash

module load GCC/13.2.0

module load OpenMPI/4.1.6-GCC-13.2.0

module load CMake/3.27.6-GCCcore-13.2.0

module load Python/3.11.5-GCCcore-13.2.0 

module load SciPy-bundle/2023.11-gfbf-2023b

module load matplotlib/3.8.2-gfbf-2023b

module load Boost/1.83.0-GCC-13.2.0 

module load Boost.MPI/1.83.0-gompi-2023b

export LD_LIBRARY_PATH=/cvmfs/software.eessi.io/versions/2023.06/software/linux/x86_64/amd/zen2/software/GCCcore/13.2.0/lib64:$LD_LIBRARY_PATH

export LD_LIBRARY_PATH=/cvmfs/software.eessi.io/versions/2023.06/software/linux/x86_64/amd/zen2/software/Boost.MPI/1.83.0-gompi-2023b/lib64:$LD_LIBRARY_PATH

export LD_LIBRARY_PATH=/cvmfs/software.eessi.io/versions/2023.06/software/linux/x86_64/amd/zen2/software/libjpeg-turbo/3.0.1-GCCcore-13.2.0/lib:$LD_LIBRARY_PATH

#module load FFTW/3.3.10-GCC-13.2.0
