# Single-core DPD + OBMD hardware counters on Karolina

Supply the original Deucalion `in.obmd`, the bytes reached through its
`solvent.data` symlink, and the LAMMPS Git commit used for that benchmark.
Keep the inputs outside the repository. On Deucalion, from the benchmark
directory, record their hashes in this order before transferring the files:

```bash
sha256sum in.obmd solvent.data > deucalion.sha256
```

The Karolina input directory must contain `in.obmd`, `solvent.data` (either
a file or a resolvable symlink), and `deucalion.sha256`. Make the benchmark
commit available in this repository, then submit from this folder:

```bash
sbatch --account=PROJECT pmu.sbatch DEUCALION_COMMIT /path/to/verified-inputs
```

The script checks local hashes against the Deucalion manifest and builds
the requested commit on the allocated x86 node. It uses GCC 13.2.0 and
Open MPI 4.1.6, Release mode with `-march=native`, MPI, DPD-BASIC and OBMD.
waLBerla and OpenMP are disabled. All three repeats run sequentially in
separate directories with one rank bound to a core, 25 warmup steps, 100
timed steps and `nbuf=1100`.

`job-JOBID/` contains the build cache and logs, toolchain, CPU description,
source revision, job ID, both checksum manifests, and each repeat's
`counters.csv`, LAMMPS log and stderr when produced. Inspect the repeat's
`stderr.txt` and `perf-exit-status.txt` if counters are missing.
If the perf command fails before LAMMPS writes a log, the script tries
the same run without perf and records its output in `timing-only.*.txt`
and `timing-only-exit-status.txt`.

```bash
python3 summarize.py job-JOBID
```

IPC is instructions divided by cycles for the whole LAMMPS process.
The reference IPCs are 0.611 (A64FX) and 1.405 (EPYC 7742). To report
Deucalion / Karolina runtime ratios, pass `--a64fx-seconds` and
`--epyc7742-seconds` with each Deucalion run's second `Loop time` in
seconds. The script uses the corresponding second loop for Karolina.
`scaling_arm.csv` covers a different workload and cannot supply these times.

The original Deucalion batch script, inputs, recorded hashes, source
revision and loop times were unavailable when this launcher was written.
