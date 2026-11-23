#!/bin/bash
#SBATCH --job-name=onsite_inlet_build
#SBATCH --account=eu-26-2
#SBATCH --partition=qgpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --gpus-per-node=1
#SBATCH --time=00:30:00
#SBATCH --output=inlet_build/slurm-%j.out
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
root=$PWD
tests="$(realpath ../../..)"
repo="$(realpath "$tests/../..")"
source "$tests/dpd_temperature_us_20261119/loadmodules.sh"
base="$(realpath "$tests/us_frequency_sweep_20261120/hydrogel160_solvent/streamed-artifacts")"
scratch="/scratch/project/eu-26-2/$(id -un)/onsite_inlet/$SLURM_JOB_ID"
mkdir -p "$scratch"
git -C "$repo" rev-parse HEAD > inlet_build/revision.txt
git -C "$repo" diff -- lammps/src/walberla_bridge/src/lattice_boltzmann/LBWalberlaImpl.hpp > inlet_build/inlet-source.diff
module list > inlet_build/modules.txt 2>&1
cmake --build "$repo/lammps/build_mpip" -j "$SLURM_CPUS_PER_TASK" > inlet_build/compile.log 2>&1
for library in "$base"/lib*.so*; do
    case "${library##*/}" in
        liblammps*|libespresso_walberla.so) continue ;;
    esac
    cp -L "$library" "$scratch"/
done
cp "$repo/lammps/build_mpip/"{lmp_mpi,liblammps_mpi.so.0,libespresso_walberla.so} "$scratch"/
ln -s liblammps_mpi.so.0 "$scratch/liblammps_mpi.so"
(cd "$scratch" && sha256sum * > "$root/inlet_build/artifact_sha256.txt")
export LD_LIBRARY_PATH="$scratch:${LD_LIBRARY_PATH:-}"
ldd "$scratch/lmp_mpi" > inlet_build/ldd.txt
grep -F "$scratch/libespresso_walberla.so" inlet_build/ldd.txt
"$scratch/lmp_mpi" -h > inlet_build/styles.txt
ln -sfnT "$scratch" inlet_artifacts
