# Codex handoff for the MD–LBM coupling project

This is a curated summary of the recent work and decisions for starting a fresh session in `/home/it4i-tpotisk/test_coupling`.

## Paste into the new session

> Read `AGENTS.md`, `PROJECT_STATE.md`, and `CODEX_HANDOFF.md` in this workspace. Use the linked production decks, notebooks, and validation records as the starting point for my next request. The production cases, publication graphics, and current limitations are listed here. Preserve the completed runs and validate the next change against the appropriate archived reference before updating a production default.

## Where to start

- [Production suite and notebook index](scaling_mar2026/tests/production/README.md) has coupled solvent equilibrium, shear, and ultrasound, a coupled gel thickness sweep, and a standalone DPD–OBMD equilibrium case.
- [Deliverable graphics index](scaling_mar2026/deliverable/figures/production/README.md) points to the 16 copied and checksum-verified graphics. PNGs, GIFs, and LaTeX-rendered gel PDFs are included. Editable notebooks stay in the production source directories with their data and helper scripts.
- [Coupling validation record](docs/coupling/VALIDATION.md) has the production tests and earlier comparison cases. [Slit walls and mass-balance notes](docs/coupling/SLIT_WALLS.md) cover the separate experimental wall geometry.
- `lammps/src/MDLBM/` owns the LAMMPS coupling fix, time stepping, and unit conversion. `lammps/src/OBMD/` owns particle insertion, deletion, and buffer forces. `lammps/src/walberla_bridge/` owns the lattice integration, boundary populations, and the bridge to waLBerla. Project instructions protect the generated kernels and underlying waLBerla sources. Use each test's pinned binary and manifest when reproducing its results.

## Completed production work

The physical coupled regions occupy 30% LBM / 40% MD / 30% LBM along x. The transverse directions are periodic. DPD overlap buffers are outside the plotted MD ROI. These periodic decks keep standard OBMD occupancy control and disable the experimental slit mass correction.

| Case | Current reference |
| --- | --- |
| Coupled solvent equilibrium | Run 5478044, (160\times10\times10), interfaces 48 and 112. Final-quarter MD means were density 3.7844, pressure 79.55 and temperature 0.10087, from seed density 4 and pressure 90.34. This pressure shift matters for selecting a scaling benchmark. [Scaling instructions and reusable prompt](scaling_mar2026/tests/production/solvent/equilibrium/AGENTS.md) |
| Coupled solvent ultrasound | On-site periodic CPU D3Q19 inlet in build 5478144, matched test array 5478145. The piston amplitude stayed 0.200, and the first fluid cell recovered from 0.10312 to 0.20443 over cycles 7–18. The new closure reconstructs only missing incoming populations and infers density from known populations. It replaces the old wall plus equilibrium-PDF overwrite in the production deck. The right end retains its Sommerfeld-type extrapolation. [Solvent setup](scaling_mar2026/tests/production/solvent/README.md) |
| Coupled solvent shear | Selected job 5480942, 36,000 steps. Standard moving walls, DPD gamma 4.5, alpha 0.70, lattice viscosity 0.055, paired velocity-relaxation gain 0.10. Stationary through 12k followed by a ramp to ±0.585 through 16k. Final 5k pressure 198.20 and left LBM / MD / right LBM slopes −0.02150 / −0.03914 / −0.02212. [Production setup and results](scaling_mar2026/tests/production/solvent/shear/README.md) |
| Coupled gel ultrasound | Array 5478175 reran the original seeds with the corrected inlet. Fixed (240\times10\times10) box, interfaces 72 and 168, thicknesses 0, 12, 24 and 48. Retained cycles 9–16. The drive-coherent energy removed by the modeled gel damping was 10.36, 17.94 and 19.08 MD energy/time at thicknesses 12, 24 and 48, about 20%, 33% and 47% of estimated incoming power. The 3D cutaway uses actual bonds and colors beads by the phase-dependent axial bond virial. Synchronized pressure and velocity are shown below it. [Gel setup and analysis](scaling_mar2026/tests/production/gel/README.md) |
| Standalone DPD–OBMD equilibrium | Array 5478037 completed 20,000 steps for each of three buffer-occupancy targets with no LBM fix. Its insertion/deletion ledger reconciled against independent particle counts. The 1450-target case exercised both insertion and deletion, and is the useful starting point for auditing those operations. [OBMD instructions](scaling_mar2026/tests/production/obmd/AGENTS.md) |

## Recent diagnostic context

- The earlier glycocalyx slit needed nonperiodic transverse walls. Its conservative closure uses actual particle crossings of the inner MD–LBM faces and accounts for external exchange during ultrasound. It stopped the severe mass and pressure drift, but a matched ablation showed that its current rest-population update amplified the startup velocity kink. Suppressing that update restored substantial mass drift. Keep this diagnosis separate from the periodic production inlet fix. [Slit diagnostics](docs/coupling/SLIT_WALLS.md)
- The [cylindrical kidney-stone pilot](scaling_mar2026/tests/kidney_stone_periodic_20261121/README.md) used periodic y,z, DPD solvent and an elastic FCC bead-and-bond cylinder inside MD. It completed both frequencies and matched solvent controls in array 5474403. The measured x–z tilt was already −0.31 degrees before the piston started, and both final tilts were under one degree. The final GIF is a 3D stress cutaway with synchronized velocity and no green region. This pilot measures elastic stress and has no fracture law or calibrated mineral parameters.
- If the next request concerns shear, use the synchronized slope and traction diagnostics in `production/solvent/shear/`. Lowering lattice viscosity alone did not establish equal traction. If the next request concerns scaling or OBMD, open the corresponding per-case `AGENTS.md` first.
