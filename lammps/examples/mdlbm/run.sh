#!/bin/bash
set -eo pipefail

# Usage:
# ./run.sh simulation_name shear
# ./run.sh simulation_name US

if [ -z "$1" ] || [ -z "$2" ]; then
  echo "Usage:"
  echo "  ./run.sh simulation_name shear"
  echo "  ./run.sh simulation_name US"
  exit 1
fi

RUN_NAME="$1"
FLOW_MODE="$2"

# Check simulation mode
if [[ "$FLOW_MODE" != "shear" && "$FLOW_MODE" != "US" && "$FLOW_MODE" != "EQ" ]]; then
    echo "Error: FLOW_MODE must be 'shear', 'US', or 'EQ'"
    exit 1
fi

# Make it available to input.py
export FLOW_MODE

BASE_DIR=$(pwd)
RUN_DIR="${BASE_DIR}/runs/${RUN_NAME}"

# mpiP is prebuilt in the home directory. Override MPIP_LIB if you have
# another build of libmpiP.so for the MPI installation used by LAMMPS.
MPIP_LIB=${MPIP_LIB:-"$HOME/test_vtune/.mpip-build/libmpiP.so"}
if [ ! -f "$MPIP_LIB" ]; then
  echo "Error: mpiP library not found: $MPIP_LIB" >&2
  exit 1
fi

source "$BASE_DIR/loadmodules.sh"

# Keep mpiP on the same MPI library as the loaded mpirun. The prebuilt
# profiling library also needs binutils and libunwind at run time.
mpi_lib_dir="$(dirname "$(dirname "$(command -v mpirun)")")/lib"
export LD_LIBRARY_PATH="$mpi_lib_dir:/apps/all/binutils/2.40-GCCcore-13.2.0/lib64:/apps/all/libunwind/1.6.2-GCCcore-13.2.0/lib:${LD_LIBRARY_PATH:-}"

if [ -d "$RUN_DIR" ]; then
  echo "Error: run folder already exists: $RUN_DIR"
  echo "Choose another name, or delete/rename the old folder."
  exit 1
fi

mkdir -p "$RUN_DIR"

echo "Starting simulation: $RUN_NAME"
echo "Simulation mode: $FLOW_MODE"
echo "Run directory: $RUN_DIR"

# Generate input files
/usr/bin/python3 input.py

# Copy input/setup files
cp input.py "$RUN_DIR/"
cp in.simulation "$RUN_DIR/"
cp *.py "$RUN_DIR/" 2>/dev/null || true
cp *.data "$RUN_DIR/" 2>/dev/null || true


# ============================================================
# Copy case-specific postprocessing files
# ============================================================

if [ ! -d "$BASE_DIR/postprocessing" ]; then
    echo "No postprocessing directory found; continuing without postprocessing scripts."
elif [ "$FLOW_MODE" = "shear" ]; then

    echo "Copying shear postprocessing files..."

    for file in plot_density_profile.py plot_velocity_profile.py post_run_shear.sh; do
        if [ -f "$BASE_DIR/postprocessing/$file" ]; then
            mkdir -p "$RUN_DIR/postprocessing"
            cp "$BASE_DIR/postprocessing/$file" "$RUN_DIR/postprocessing/"
        fi
    done

elif [ "$FLOW_MODE" = "US" ]; then

    echo "Copying US postprocessing files..."

    for file in "$BASE_DIR"/postprocessing/*; do

        # Skip directories such as:
        # data/, density_bin/, density_time/, sound_speed/
        [ -f "$file" ] || continue

        name="$(basename "$file")"

        # Skip shear-only files
        case "$name" in
            plot_density_profile.py|plot_velocity_profile.py|post_run_shear.sh)
                continue
                ;;
        esac

        mkdir -p "$RUN_DIR/postprocessing"
        cp "$file" "$RUN_DIR/postprocessing/"

    done

fi


# ============================================================
# Run simulation
# ============================================================

ncpu=24
source="${BASE_DIR}/../../build_mpip/lmp_mpi"
if [ ! -x "$source" ]; then
  echo "Error: LAMMPS executable not found: $source" >&2
  exit 1
fi

cd "$RUN_DIR"

report_dir="$RUN_DIR/mpip-results"
mkdir -p "$report_dir"
echo "mpiP report directory: $report_dir"

# Use shared memory for ranks on one node. TCP remains available if the
# allocation spans nodes; this avoids the inaccessible mlx5/UCX devices.
# Disable vader's CMA mechanism because cross-process reads fail with EPERM
# in this environment ("Read -1, expected ... errno = 1").
# Preload mpiP in the MPI ranks only; mpiP writes its report at MPI_Finalize.
mpirun --mca pml ob1 --mca btl self,vader,tcp \
  --mca btl_vader_single_copy_mechanism none -np "$ncpu" env \
  LD_PRELOAD="$MPIP_LIB" MPIP="-f $report_dir -k 2" \
  "$source" \
  -in in.simulation \
  -l log.lammps 2>&1 | tee debug.out

echo "Finished simulation: $RUN_NAME"
echo "Simulation mode was: $FLOW_MODE"
