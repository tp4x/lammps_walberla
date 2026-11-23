# Production simulation suite

This folder is beside the kidney-stone pilot in `scaling_mar2026/tests/`. Each case directory holds its input provenance and analysis. Batch decks stage simulations in dedicated run directories. Open the notebooks from their matching case directories, where they can see the simulation output and plotting code.

| Folder | Simulation and outputs |
| --- | --- |
| `solvent/equilibrium` | Coupled baseline and instructions for strong-scaling studies on other box sizes |
| `solvent/shear` | Coupled transverse shear driven by opposing wall velocities |
| `solvent/ultrasound` | Coupled ultrasound with an extrapolation outlet, full-box density and phase-averaged axial velocity |
| `gel` | Fixed-box gel thickness series and solvent control, with volume and absorption analysis |
| `obmd` | Standalone DPD/OBMD equilibrium and instructions for diagnosing the OBMD implementation |

The coupled cases use periodic transverse boundaries. Their physical regions occupy approximately 30% LBM, 40% DPD and 30% LBM along x. The overlapping particle buffers supply the open boundary and are excluded from the physical DPD length. For plotted profiles each physical x position is taken from its owning solver.

The deliverable copies of the verified figures and animations are in `scaling_mar2026/deliverable/figures/production/`. The notebooks stay beside the run inputs so their data paths remain usable.

## Editable figures and instructions

- [Coupled equilibrium notebook](solvent/equilibrium/analysis.ipynb) and [strong-scaling instructions](solvent/equilibrium/AGENTS.md)
- [Coupled shear notebook](solvent/shear/analysis.ipynb)
- [Coupled ultrasound notebook](solvent/ultrasound/analysis.ipynb)
- [Gel volume and power notebook](gel/gel_figures.ipynb)
- [Standalone DPD–OBMD notebook](obmd/obmd_equilibrium.ipynb) and [OBMD improvement instructions](obmd/AGENTS.md)

## Shear and gel follow-up

- [Shear slope and stability comparison](solvent/shear/README.md#follow-up-traction-and-solvent-viscosity-tests)
- [Denser gel run, stress-wave animation and volume comparison](gel/README.md#denser-gel-and-clearer-wave-views)

## Archived simulations

Superseded run links and their Slurm logs are in each case's
`legacy_simulations/` directory where applicable. These directories
contain older shear trials, the original ultrasound inlet runs, and the
original gel array 5478040. The current shear production reference, matched-viscosity source deck,
and the full-support and gain-0.10 controls remain in the shear
directory. The rejected higher-alpha trials are archived. Superseded high-viscosity, support, streamed-traction, and gain
trials are in the shear archive. The gel thickness and density comparisons
remain in the gel directory. Equilibrium and standalone OBMD have only their
current runs. Run links still point to the original scratch data.

To reproduce the archived shear comparisons, run these from `solvent/shear/`
with the production Python modules loaded.

```bash
python3 compare_streamed_obmd.py run-5478568-nu-0.0722803 \
  legacy_simulations/run-5478592-streamed-{direct,buffer}
python3 compare_streamed_gains.py \
  legacy_simulations/run-5478665-link-gain-{0.0,0.025,0.050} run-5478665-link-gain-0.10
python3 analyze_shear_support.py shear_support_profiles.png run-5478622-support-full \
  legacy_simulations/run-5478622-support-{inner1,outer1,inner2,outer2}
```
