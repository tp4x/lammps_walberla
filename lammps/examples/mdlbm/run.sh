#!/bin/bash
set -e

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

mkdir -p "$RUN_DIR/postprocessing"

if [ "$FLOW_MODE" = "shear" ]; then

    echo "Copying shear postprocessing files..."

    cp postprocessing/plot_density_profile.py \
       "$RUN_DIR/postprocessing/"

    cp postprocessing/plot_velocity_profile.py \
       "$RUN_DIR/postprocessing/"

    cp postprocessing/post_run_shear.sh \
       "$RUN_DIR/postprocessing/"

elif [ "$FLOW_MODE" = "US" ]; then

    echo "Copying US postprocessing files..."

    for file in postprocessing/*; do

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

        cp "$file" "$RUN_DIR/postprocessing/"

    done

fi


# ============================================================
# Run simulation
# ============================================================

ncpu=24
source="${BASE_DIR}/../../lammps/build/lmp_mpi"

cd "$RUN_DIR"

mpirun --oversubscribe -np ${ncpu} ${source} \
  -in in.simulation \
  -l log.lammps 2>&1 | tee debug.out

echo "Finished simulation: $RUN_NAME"
echo "Simulation mode was: $FLOW_MODE"
