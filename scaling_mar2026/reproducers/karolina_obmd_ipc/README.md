# Karolina single-rank DPD + OBMD IPC reproducer

The inputs reproduce the Deucalion hardware-counter jobs 2261720 (Arm)
and 2261721 (x86). Their raw counters are included. The seed file is a
regular file containing the exact equilibrated data read by both jobs.

From a clean checkout on the reproduction branch, apply the diagnostic
patch and set up the build directory:

```bash
pkg=scaling_mar2026/reproducers/karolina_obmd_ipc
git apply --check "$pkg/profiling.patch"
git apply "$pkg/profiling.patch"
cd "$pkg"
sha256sum -c inputs.sha256
ln -s ../../../lammps lammps
mkdir -p x86
(cd x86 && sbatch --account=YOUR_ACCOUNT --partition=YOUR_PARTITION ../build.sbatch baseline)
```

After the build succeeds, submit from this directory. Use the account,
partition and MPI launcher configured for your Karolina allocation.

```bash
sbatch --account=YOUR_ACCOUNT --partition=YOUR_PARTITION pmu.sbatch x86
```

Repeat the submission three times. Each job creates a separate
`x86/pmu-JOBID` directory with the counter and timing logs. See
`karolina_ipc_prompt.txt` for the comparison and provenance checklist.
