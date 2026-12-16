# Simulation workspace

Start with the [CPU MPI build and equilibrium example](scaling/equilibrium_example/README.md)
and the [production test suite](tests/production/README.md).

Run `bash run_scaling.sh` from this directory to prepare scaling cases under
`scaling/` using the input templates in `main/`. Set `SUBMIT=1` to submit the
generated jobs. The script accepts `MAX_NODES`, `RANKS_PER_NODE`,
`GPUS_PER_NODE` and `SCALE_MODE` overrides. Use a separate run directory for
each case and record the executable, starting data and rank count.
