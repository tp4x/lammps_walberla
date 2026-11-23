# CPU MD–LBM equilibrium example

The example stages the production solvent deck in a fresh run directory,
equilibrates a periodic DPD seed, measures its reference pressure, and starts
open-boundary DPD coupled to stationary waLBerla. The default box is
160 × 10 × 10 in MD units.

Load a C++20 compiler, MPI, CMake, Python 3 with PyYAML, and Boost with MPI,
serialization, filesystem, system and unit_test_framework. Use compatible
compiler and MPI modules during build and run. CMake fetches and patches the pinned waLBerla revision. From the repo root:

```bash
cmake -S lammps/cmake -B lammps/build_portable \
  -DCMAKE_BUILD_TYPE=Release -DLAMMPS_MACHINE=mpi \
  -DBUILD_MPI=ON -DBUILD_SHARED_LIBS=ON \
  -DPKG_DPD-BASIC=ON -DPKG_MOLECULE=ON -DPKG_OBMD=ON -DPKG_MDLBM=ON \
  -DLAMMPS_BUILD_WITH_WALBERLA=ON -DWALBERLA_BUILD_WITH_CUDA=OFF \
  -DESPRESSO_BUILD_WITH_WALBERLA_AVX=OFF
cmake --build lammps/build_portable --parallel 8
export LAMMPS_BIN="$PWD/lammps/build_portable/lmp_mpi"
"$LAMMPS_BIN" -h
```

From a compute node or allocation, run a one-rank smoke check:

```bash
cd scaling_mar2026/scaling/equilibrium_example
MPI_RANKS=1 WARMUP_STEPS=20 RUN_STEPS=200 bash run.sh ../eq-smoke
```

Submit from that same example directory. Add your site's account and
partition options:

```bash
sbatch --nodes=1 --ntasks=32 --time=00:30:00 run.sbatch ../eq-32
```

The default launcher is `mpirun -np <ranks>`. Set `MPI_LAUNCH='srun -n'`
if supported by your build and scheduler. For a paired control after
`eq-32` completes, reuse its initial state:

```bash
EQ_SEED_DIR="$(realpath ../eq-32)" COUPLING_MODE=nocoup \
  sbatch --nodes=1 --ntasks=32 --time=00:30:00 run.sbatch ../eq-nocoup-32
```

The nocoup control retains MD, OBMD and LBM while disabling feedback.
`EQ_SEED_DIR` must match the box and model. The final `Loop time` in
`lammps.out` covers the final integration interval (16,000 steps by default),
including its configured in-loop outputs. The seed and 2,000-step default
warmup run separately from that interval. Inspect the logs, profiles and
provenance before comparing timings. See the [Codex instructions](AGENTS.md)
and [other production cases](../../tests/production/PORTABLE.md).

Set `LB_DIAGNOSTICS=0` to disable reconstruction diagnostics for timing
after validating the same configuration. Use a consistent setting for all
timed cases.
