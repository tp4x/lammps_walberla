# Pure-solvent coupled production references

The solver geometry assigns the physical MD region to 40% of x and each adjacent LBM region to 30%. Each DPD end extends five cells beyond the MD region into an overlap buffer. All transverse boundaries are periodic.

| Case | Box | Physical MD interval | Drive |
| --- | --- | --- | --- |
| Equilibrium | 160 × 10 × 10 | 48–112 | Stationary ends |
| Shear | 40 × 20 × 20 | 12–28 | Couette walls in y, nominal gradient −0.030 |
| Ultrasound | 160 × 10 × 10 | 48–112 | Left piston amplitude 0.20 and right Sommerfeld-type extrapolation |

The shorter shear box reduces the time to establish the profile. The shear reference is warm with $k_BT=1$ and the production shear viscosity of 0.055 in lattice units. Equilibrium and ultrasound use the $k_BT=0.1$ acoustic solvent. Case settings and inputs record model and coupling choices. Equilibrium and ultrasound generate a new periodic DPD seed and update their pressure mapping. Shear reuses the verified warm seed and first runs with stationary walls before ramping up the wall velocity. Each run archives the generated deck and executable hashes.

The ultrasound run enables the existing right-end discrete characteristic extrapolation, which is the Sommerfeld-type outlet used by the project, along with post-stream coupling and normal traction. The equilibrium run uses stationary ends. The shear run uses standard moving Couette walls and paired interface velocity relaxation. The coupled periodic runs use the original OBMD occupancy rule without the experimental slit mass correction.

Submit from this folder with **sbatch run.sbatch**. The default 32 ranks divide all current grids. Use the array override 0 for equilibrium, 1 for shear, or 2 for ultrasound. Any rank override must divide the lattice dimensions. The file equilibrium/AGENTS.md provides a reusable scaling prompt and analysis instructions.

Each case has an analysis.ipynb with writable plotting cells. Open it from that case directory or run **python3 render.py equilibrium shear ultrasound** here after loading the project Python modules with **source ../../dpd_temperature_us_20261119/loadmodules.sh**. Use RESULTS_RUN to select a specific completed run for a single-case render. Notebook plots are exported to its figures subfolder. They use STIX math rendering and need Python 3, NumPy, Matplotlib and Pillow. The ultrasound figures show axial velocity. The phase overlay and animation both average cycles 7–18. The normalized piston phase 1 corresponds to 2π radians. See the [ultrasound run and phase convention](ultrasound/README.md).

Array 5478044 supplied equilibrium and ultrasound. Its shear task stopped in input generation because 32 ranks could not divide the 60 × 10 × 10 grid. The 24-rank shear retry 5478049 stopped with invalid face populations. The current shear figures use the completed staged moving-wall case 5480942. See [shear provenance and results](shear/README.md).

The equilibrium run completed 16,000 steps. Its seeded state was density 4 and pressure 90.34. The final-quarter MD means were 3.7844 and 79.55, respectively, while the temperature remained 0.10087. Within the last quarter, first-half and second-half MD density means were 3.78456 and 3.78428, and pressure means were 79.534 and 79.560. The overall MD inventory fell from 29,600 to 26,198 particles. The relatively steady sampled state is therefore distinct from the seeded equilibrium. The minimum monitored population was 0.02351.

The ultrasound reference completed 18 cycles and retained the last 12. Its mean left/MD/right densities were 4.1543, 4.1745 and 4.1477 in common MD units. The minimum monitored population was 0.02360. The RHS open boundary uses extrapolated populations on links entering from the outside ghost layer. This is a discrete Sommerfeld-type condition with convective Courant number 1/√3 in lattice units.

## Acoustic inlet

Solvent ultrasound now uses the opt-in on-site velocity closure developed for periodic transverse D3Q19 with the CPU double-precision bridge. This reconstructs only the populations entering the inlet and obtains density from the populations already known after streaming. The original boundary first used zero-normal-velocity reconstruction and then replaced all boundary populations with equilibrium at the prescribed speed, which erased information from the interior.

Build 5478144 and A/B array 5478145 use the same 32-rank periodic solvent seed and pressure reference, with 3840 unforced steps and 18 driven cycles in both branches. The right extrapolation outflow, timestamps, and plotted inlet positions agree between branches. The legacy and on-site run directories are archived in `ultrasound/`. The on-site branch is the default plotted production run. Use `RESULTS_RUN` to inspect the legacy branch with the same notebook. The comparison plot and numeric diagnostic are in `ultrasound/figures/solvent_inlet_ab.png` and `ultrasound/inlet_ab_results.txt`.
