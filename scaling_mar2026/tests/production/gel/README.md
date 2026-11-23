# Coupled ultrasound through hydrogel

Array 5478175 completed the solvent control and three hydrogel cases with widths 12, 24 and 48. All four use one 240×10×10 box, periodic transverse directions, and physical MD–LBM faces at x=72 and x=168. Each LBM reservoir spans 30% of the box. The five-unit OBMD buffers are excluded from plotted profiles.

Each case reuses the exact equilibrated seed of its matching case in the original array 5478040. The current array uses the corrected periodic on-site ultrasound inlet from build 5478144. The archived original array used the previous inlet. The hydrogel uses a disordered connected bead–spring network spanning the periodic transverse directions, with the same target polymer count and bond count per unit initial slab volume. The added momentum-conserving longitudinal viscosity is 300, with $3\,\Delta x_{MD}$ per bin and the same fractional taper. All cases use a piston amplitude of 0.20 at a period of 1280 MD steps. Upstream power differs by case despite that fixed piston setting. The right outlet uses the same Sommerfeld-type extrapolation as the prior coupled gel deck. The slit mass correction is disabled. Standard OBMD buffer occupancy control stays active.

The piston starts at step 3840 and the final eight of sixteen drive cycles are retained for statistics. All four completed through step 24320. Each run's Slurm output verifies the archived executable and libraries. Scratch runs contain the inputs, their hashes, the bond topology, and the output history. This set is a deliverable demonstration with one run per thickness. It does not certify combined mass conservation. MD atom counts fell from 42,400 initially to 38,476, 39,208, 39,912 and 38,861 for thicknesses 0, 12, 24 and 48. Final ROI pressures were 80.06, 83.46, 86.95 and 81.27 in MD units. The minimum reconstructed face population was 0.02443, and the maximum shared normal-stress residual was 5.7e-14 in MD stress units.

## Measurements

The volume estimate is the transverse box area times the span between the 2nd and 98th percentiles of the polymer bead positions in x. This measures the bulk slab extent and limits sensitivity to stray chain ends. The plot shows the fractional change from the mean of the last eight cycles. The CSV and notebook retain the absolute volumes. The retained means were 1142.4, 2280.5 and 4776.5 MD volume units for thicknesses 12, 24 and 48. The fundamental volume oscillation amplitude was 1.277%, 1.065% and 0.478% of those means.

The power figure shows drive-coherent energy removal by the added longitudinal viscosity. It reconstructs the even-step half-sweeps from the logged pre-update velocity jumps and bin masses, fits the drive harmonic, and squares the resulting amplitudes. The measured power is 10.36 ± 0.10, 17.94 ± 0.34 and 19.08 ± 0.25 MD energy/time. The error bars are four adjacent two-cycle block standard errors from a single trajectory per thickness. They do not include variability across independent runs. The separate total damping ledger includes incoherent fluctuations. The point at zero thickness denotes zero added gel damping.

The inlet power estimate uses the forward pressure characteristic reconstructed from LBM pressure and velocity harmonics on x=30–60. The direct coherent sink was 19.8%, 33.4% and 47.1% of that estimated inlet power. The CSV also gives the reduction in net pressure–velocity flux across the gel relative to the matched solvent control. This secondary proxy was 9.19, 15.83 and 14.02 MD energy/time. The direct ledger isolates the modeled damping contribution, and the flux proxy also includes native fluid, interfacial, and background differences. These are simulation-unit results.

## Reproduce

Run this directory's batch script with the project Slurm setup. The jobs write separate scratch directories and connect each run here with a symlink. After completion:

```bash
source ../../dpd_temperature_us_20261119/loadmodules.sh
python3 analyze.py 5478175
python3 render.py --skip-latex
```

The default reference output directory, `figures/full_network_reference`, includes the updated volume and power plots as vector PDFs and PNGs. The original PGFPlots templates can also be compiled with a Tectonic bundle that includes geometry and PGFPlots. The editable notebook plots the archived CSV tables and shows the synchronized phase GIF. Its plotting and formatting cells can run from this directory without touching the raw Slurm output.

## Denser gel and clearer wave views

The follow-up at width $24\,\Delta x_{MD}$ keeps the production box, piston, and bond spring
constant. Array 5478214 uses 3,218 polymer beads and 4,203 bonds, up from 2,925
and 3,838. The added polymer replaces solvent beads in the same bath, so the
change increases polymer loading at fixed initial total particle density. It
also halves the modeled longitudinal viscosity from 300 to 150. Array 5478215
isolates that viscosity change using the archived equilibrated network. Both
gel runs completed step 24,320 with positive monitored face populations
(minima 0.02537 and 0.02474). The solvent control in 5478214 reproduces the
archived solvent seed hash.

| Gel at width $24\,\Delta x_{MD}$ | Mean volume | Fundamental volume amplitude | Modeled coherent sink | Core bond virial harmonic RMS per bead |
| --- | ---: | ---: | ---: | ---: |
| Original, viscosity 300 | 2280.49 | 1.065% | 17.94 | 0.05085 |
| Original network, viscosity 150 | 2249.94 | 1.128% | 10.54 | 0.04803 |
| Denser network, viscosity 150 | 2251.36 | 1.213% | 12.07 | 0.04368 |

The denser, lower-damping gel has a 14% larger fractional volume oscillation
than the original, with lower coherent bond-virial amplitude per bead in the
common core (axial bin centers between 114 and 127). These are single-network
comparisons. The change in loading also changes bond topology. The volume
statistics use the same final eight cycles as the archived runs.

The [production GIF](figures/full_network/gel_wave.gif) and
[high-resolution still](figures/full_network/gel_stress_full_network.png)
show all 3,218 beads and 4,203 bonds in a true orthographic 3D view. The
transverse axes span `10 × 10` in MD length units. Transverse seam bonds
are split at each periodic face and drawn on both sides. Darker foreground
bonds and lighter rear bonds show depth. Colors assign the drive-coherent
axial bond virial per bead from the transversely averaged axial bins.
The lower panel shows axial velocity for the gel (solid red) and solvent
control (dashed blue). Dashed connectors identify the magnified axial span.
Phase is `φ/(2π)`, where 1 is one full cycle. The geometry dump at each
plotted phase precedes the matching fluid profile by one LB update.

The [phase map](figures/full_network/gel_stress_phase.png) shows the coherent
virial across the gel. The [amplitude comparison](figures/response_followup/gel_stress_amplitude_comparison.png)
uses a common scale across runs. The [volume comparison](figures/response_followup/gel_volume_comparison.png)
starts at elapsed cycle 7, the start of the eighth driven cycle.

Reproduce the follow-up figures from this directory after loading the existing
simulation modules:

```bash
python3 analyze.py 5478214 --widths 0 24 --destination data/denser_damping150
python3 analyze.py 5478215 --widths 0 24 --control-job 5478214 --destination data/damping150
python3 render.py --skip-latex --data-dir data/denser_damping150 --output-dir figures/full_network --widths 24
python3 render.py --skip-latex --data-dir data/damping150 --output-dir figures/full_network_damping150 --widths 24
python3 render.py --skip-latex
python3 compare_response.py figures/response_followup
```

## Rerun 5481063 and elastic bond energy

The denser width-24 gel and width-zero solvent reran in array 5481063. Both completed at step 24,320. The previous 5478214 outputs are archived. The network trajectory, gel damping ledger, solvent and gel velocity profiles, and executed inputs all reproduced the previous data exactly. See [checksums](data/energy_5481063/reproduction_sha256.csv).

The [elastic-energy GIF](figures/full_network/gel_energy_wave.gif) and [still](figures/full_network/gel_energy_full_network.png) show the phase-averaged elastic energy change per bead. The analysis assigns half of each bond's energy to each endpoint, averages phases over cycles 9–16 and pools beads in axial bins of width $1.5\,\Delta x_{MD}$. The movie removes each bin's cycle mean and shows the full phase dependence. A fixed diverging scale shows increases and decreases throughout the cycle. The archived arrays retain the absolute instantaneous energies. For a harmonic bond this energy is $K(r-r_0)^2$, with the executed coefficients and transverse minimum-image separation. It is a scalar measure of spring deformation that increases under both extension and compression. The signed axial virial remains the directional stress measure. The [energy phase curve](figures/full_network/gel_energy_phase.png) shows a mean of 0.19357 MD energy per bond over cycles 9–16, with first- and second-harmonic amplitudes of 3.23% and 0.195% of the mean. The mean includes prestress and thermal fluctuations. The reconstructed total energy agreed with the native LAMMPS bond energy within $2.8\times10^{-10}$ at four saved configurations.

The [velocity comparison](figures/full_network/gel_velocity_phases.png) overlays the gel and solvent at four exact piston phases. Reproduce the rerun and views from this directory with:

```bash
GEL_POLYMER_FACTOR=1.10 GEL_TEST_VISCOSITY=150 PRODUCTION_GEL_INLET=onsite sbatch --array=0,2 run.sbatch
python3 analyze.py 5481063 --widths 0 24 --destination data/energy_5481063
python3 render.py --skip-latex --data-dir data/energy_5481063 --output-dir figures/full_network --widths 24
python3 render.py --skip-latex --movie-only --color-by elastic-energy --data-dir data/energy_5481063 --output-dir figures/full_network --widths 24
python3 plot_velocity_phases.py data/energy_5481063 figures/full_network/gel_velocity_phases.png
```

The bottom panel of the elastic-energy view shows the gel's relative volume change, averaged at matching phases over cycles 9–16. Its horizontal axis is time within a cycle divided by the period, and the marker identifies the phase displayed in the network and velocity panels.
