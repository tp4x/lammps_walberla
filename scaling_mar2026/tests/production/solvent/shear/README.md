# Coupled solvent shear

The earlier gamma-9 benchmark is `run-5478171-nu-0.045`. Its 40 × 20 × 20 domain has left and right LBM spans of $11\,\Delta x_{MD}$ each and an intervening MD core of $18\,\Delta x_{MD}$. Its actual cuts are $x/\Delta x_{MD}=11$ and 29, as recorded by the MD ROI in the generated deck and the LBM profile region tags. The warm DPD solvent uses $k_BT=1$. The nominal wall-to-wall gradient is −0.030 in MD units. The lattice viscosity of that benchmark is 0.045.

The [production run](selected_moving_wall) is job **5480942**. It uses DPD gamma 4.5, alpha 0.70, lattice viscosity 0.055 and ordinary moving walls. Both walls remain stationary for 12,000 MD steps and ramp to transverse velocities ±0.585 over the next 4,000 steps. Normal and tangential interface velocity relaxation use gain 0.10 with the ordinary reconstructed stress transfer and stock OBMD. The stationary-wall stage settled temperature and left a nearly flat transverse profile. Particle inventory and pressure still fluctuate.

The 36,000-step run completed with minimum inner population 0.00604. Final central pressure and temperature were 193.09 and 1.0018. Over the last 5,000 steps, pressure averaged 198.20 and the left LBM, MD and right LBM slopes were −0.02150, −0.03914 and −0.02212. The mean absolute slope gap remains 0.01733. This selects a stable staged run for the requested setup while leaving viscosity and stress continuity as validation questions.

Use `sbatch --array=0 moving_wall.sbatch` here or `sbatch --array=1 run.sbatch` from the parent solvent folder. Optional launcher arguments specify duration, onset, ramp, shear rate and lattice viscosity. The run uses the checksum-verified build 5480911 and preserved warm DPD seed. [Final profiles](figures/solvent_shear.png) · [Staged results and pressure history](figures/moving_wall_stages.png) · [Animation](figures/solvent_shear.gif) · [Numerical results](moving_wall_results.txt)

The 0.045 delayed trials at full and half drive were stopped by negative inner populations at steps 25,380 and 25,360. The immediate-start 0.045 control completed 24,000 steps but its 36,000-step counterpart failed at 28,630. The higher occupancy test at alpha 0.90 completed, with late central pressure 75.27 and temperature 1.65. These trial links and Slurm logs are in `legacy_simulations/`. The legacy gamma-9 benchmark supplies the common input seed.

## Earlier viscosity comparison

The controlled changes kept the same initial particle state, code, 32-rank layout, wall forcing and geometry. Late gradients are fitted from the last 5,000 MD steps with two bins skipped on each edge of a solver region. The two time blocks in the comparison assess within-run variability.

| Lattice viscosity | Left LBM slope | MD slope | Right LBM slope | Minimum monitored face population |
| --- | --- | --- | --- | --- |
| 0.065 | −0.01929 | −0.04493 | −0.01841 | 0.02149 |
| 0.050 | −0.02160 | −0.03853 | −0.02169 | 0.01691 |
| **0.045** | **−0.02495** | **−0.03714** | **−0.02437** | **0.01739** |
| 0.041 | −0.02221 | −0.03675 | −0.02442 | 0.00130 |
| 0.0375 | −0.02385 | −0.03802 | −0.02330 | 0.00011 |

With viscosity 0.0275 the left/MD and right/MD gradient ratios briefly reached about 1.09 and 1.10 during steps 15,001–20,000. The simulation then reached a negative face population of −0.00062 and aborted near step 20,050. At matched forcing 0.045 improved the late gradient ratios to 0.67 and 0.66 from 0.43 and 0.41, with substantial positivity margin. The mismatch therefore narrowed but persists. MD ROI pressure at the end was 190.02, near the 189.06 seed reference, while MD inventory still fell from 41,600 to 37,253 particles.

The smaller-drive trial at viscosity 0.043 completed with positive face populations. Enforcing shared streamed shear traction at viscosity 0.050 with that same smaller wall drive reached a negative face population and stopped near step 14,000. The positive production run keeps the weak-feedback, non-imposed shear closure. Earlier failed production attempts remain available under 5478044, 5478049 and 5478063.

The approximate late-time momentum-flux check in `check_shear_traction.py` converts lattice kinematic viscosity by $\Delta x^2/(n_{MD}\Delta t_{MD})$ and density by the reference MD-to-LBM density ratio. At 0.045 the bulk LBM viscous estimates were 0.0562 and 0.0550, and the advection estimated from the plane-averaged velocities contributed −0.0568 and −0.0528. The MD stress-per-bead times the average local bead count gave about 0.142 after volume normalization. These quantities use different estimators and the advection nearly cancels the viscous estimate. The slopes by themselves do not validate stress continuity or identify the material viscosity.

## Follow-up traction and solvent-viscosity tests

Array 5478217 runs at one-quarter of the production wall gradient (−0.0075).
The weak-drive control at lattice viscosity 0.065 completed and had late
slopes −0.00465/−0.01147/−0.00431. Shared traction at 0.065 and 0.0722803
reproduced its target to about 4.3e−15, but face populations became negative
after the last complete trace steps 17,340 and 20,620. At 0.0722803 the
12,001–17,000 slopes were −0.00824/−0.00828/−0.00804 before they diverged
again. The abort occurred at the state check before normal velocity
relaxation. This identifies the population failure, while the cause of the
preceding instability remains open. The logs and earlier slope windows are
in [the weak-drive comparison](shear_weak_drive_results.txt).

Array 5478395 instead increases the DPD dissipative coefficient at the full
production driving rate. It uses the production 0.045 lattice viscosity,
seed, coupling options, and archived binary. Both jobs complete 24,000 steps.
Gradients below are fitted over steps 19,001–24,000.

| DPD gamma | Left LBM | MD | Right LBM | Mean absolute LBM–MD gap | Minimum face PDF | Final MD atoms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 9 (archived production) | −0.02495 | −0.03714 | −0.02437 | 0.01248 | 0.01739 | 37,253 |
| 36 | −0.02525 | −0.03547 | −0.02705 | 0.00932 | 0.02014 | 37,098 |
| 54 | −0.02546 | −0.03451 | −0.02566 | 0.00895 | 0.02123 | 36,146 |

Gamma 54 reduces the late mean absolute slope gap by 28% and reduces the
extrapolated face jumps to about −0.00155 and +0.00082, from +0.01148 and
+0.01382. Gamma 36 gives similar improvement while retaining more particles.
Neither establishes steady matched gradients or a closed momentum budget.
The earlier windows drift, the MD inventory decreases, and changing gamma
changes the solvent transport properties. The production reference still uses
gamma 9.

The [late profile comparison](shear_gamma_profiles.png) and the
[diagnostics](shear_gamma_results.txt) can be rebuilt from this directory
after loading the simulation modules:

```bash
python3 compare_followup.py legacy_simulations/run-5478217-* shear_weak_drive_profiles.png
python3 compare_followup.py run-5478171-nu-0.045 legacy_simulations/run-5478395-* shear_gamma_profiles.png
```

## Region labels and profile variability

The [reference profile](figures/solvent_shear.png) shows the mean of five
matched, 1,000-step velocity profiles over the final 5,000 MD steps. The
fill is one sample standard deviation above and below the mean at each
bin. MD and LBM use the same sampling schedule. The profile curves and
their bands end at the owning solver's last bin, with dashed lines at the
physical coupling faces. The animation shows individual matched profiles.

Array 5478474 isolates LBM viscosity at DPD gamma 36 in the archived
11–29 geometry. Both cases reached step 24,000. Reducing lattice
viscosity from 0.045 to 0.041 or 0.043 widened the final mean absolute
slope gap from 0.00932 to 0.01179 or 0.01538. The 0.043 case reduced both
fitted interface jumps to at most 0.003 but ended with fewer MD particles
and a steeper MD profile. Nearly matched slopes at steps 12,001–17,000
did not persist. See [profile bands](shear_match_profiles.png),
[slope windows](shear_match_results.txt) and [bulk flux estimates](shear_match_traction.txt).

Array 5478476 moves the cuts to 12 and 28 by starting the particle
domain at 8 and ending at 32. It retains the archived initial velocities
and particle positions inside that interval and removes 3,208 particles
from the two outer strips before the run. At lattice viscosity 0.045,
gamma 9 and gamma 36 both abort at the face-state check before normal
velocity relaxation. The last completed traced updates are 14,060 and
18,300, with minimum face populations −0.000233 and −0.000832. This
geometry is an exploratory case. See [failure diagnostics](shear_geometry_results.txt).
The production reference and its 11–29 cuts are retained.

## Shared-link archive reproduction

The [original shared-link study](../../../shared_link_target_20261120/job-5463943)
used MD cuts at 7 and 33, lattice viscosity 0.0722803, DPD gamma 9, and
paired-face and tangential gains both 0.20. Its imposed target was the
average of the pre-edit LBM link transfer and MD shear sample. The original
12,000-step run verified the nominal OBMD traction handoff against the
measured LBM link flux. The production weak-drive retries used the same
binary and libraries, but had 11–29 cuts, a different equilibrated seed,
gains of 0.10 and drive −0.0075 rather than −0.030.

Array 5478487 used the archived binary to follow up. Run 5478488 copied the
archived deck and seed and reached step 24,000. Both velocity profiles and
the streamed-traction trace reproduce byte for byte through step 12,000.
With two bins trimmed on both ends of each region, the slopes in the
12,000-step comparison window are −0.02850/−0.02806/−0.02854.
At steps 22,001–24,000 they are −0.02108/−0.03411/−0.02258. The
minimum monitored population is 0.01983 and final MD inventory
is 47,978 from 57,600. The shared-link traction test alone does not
establish a steady shear profile.

The two production-geometry runs shared the same seed, deck, strong wall
drive and lattice viscosity. Gain 0.20 (5478489) and gain 0.10 (5478487)
fail the state check before normal relaxation, after completed traced
updates 7,480 and 20,080. Minimum monitored populations are −0.001645
and −0.0007004. The archive extension and production retry differ in
both geometry and seed. This comparison isolates only the gains within
the production pair.

See [profiles](shear_shared_link_profiles.png) and
[diagnostics](shear_shared_link_results.txt). Reproduce the follow-up by
submitting `shared_link_followup.sbatch` from this directory.

## Lower-viscosity scan

Array 5478512 started from the 0.045 reference deck and seed, with the same
wall drive and no shared-link forcing. All three lower-viscosity runs
stopped at the face-state check before normal relaxation.

| Lattice viscosity | Last traced update | Minimum face population | Mean LBM–MD slope gap, steps 8,001–13,000 |
| --- | ---: | ---: | ---: |
| 0.045 (reference) | 24,000, completed | 0.017394 | 0.00831 |
| 0.0275 (previous test) | 20,050 | −0.000618 | 0.02598 |
| 0.020 | 16,860 | −0.003211 | 0.03652 |
| 0.012 | 14,950 | −0.002856 | 0.04843 |
| 0.006 | 13,730 | −0.000439 | 0.05211 |

The matched window ends before the first failure. As viscosity decreases,
MD develops a flatter profile over that window while the LBM gradients
steepen. The 0.045 reference remains selected. See the
[matched profiles and SD bands](shear_low_viscosity_profiles.png) and
[run diagnostics](shear_low_viscosity_results.txt).

```bash
sbatch viscosity_low.sbatch
python3 compare_low_viscosity.py shear_low_viscosity_profiles.png \
    run-5478171-nu-0.045 legacy_simulations/run-5478141-nu-0.0275 \
    legacy_simulations/run-5478512-nu-{0.020,0.012,0.006}
```

## Higher-viscosity scan

Array 5478568 changes only the lattice viscosity from the 0.045
reference, with shared-link forcing disabled. All three runs completed
24,000 steps. The independent warm DPD viscosity at reference density 4
is close to the 0.0722803 lattice setting after unit conversion.

| Lattice viscosity | Left LBM slope | MD slope | Right LBM slope | Mean absolute gap | Minimum face population |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.045 | −0.02495 | −0.03714 | −0.02437 | 0.01248 | 0.01739 |
| 0.065 (archived) | −0.01929 | −0.04493 | −0.01841 | 0.02608 | 0.02149 |
| 0.0722803 | −0.01788 | −0.04414 | −0.01769 | 0.02636 | 0.02282 |
| 0.090 | −0.01578 | −0.04635 | −0.01526 | 0.03083 | 0.02163 |
| 0.120 | −0.01362 | −0.05008 | −0.01296 | 0.03679 | 0.02257 |

Fits use steps 19,001–24,000. Higher viscosity increases the monitored
positivity margin and widens the slope mismatch. The 0.0722803 case
retained 38,154 of 41,600 MD particles and ended at ROI pressure 224.13
versus 190.02 at 0.045. The 0.045 deck remains the production reference.

[Mean profiles and SD bands](shear_high_viscosity_profiles.png) ·
[Run diagnostics](shear_high_viscosity_results.txt) ·
[Bulk flux estimates](shear_high_viscosity_traction.txt)

```bash
sbatch viscosity_high.sbatch
python3 compare_low_viscosity.py shear_high_viscosity_profiles.png \
    run-5478171-nu-0.045 legacy_simulations/run-5478061 \
    run-5478568-nu-0.0722803 legacy_simulations/run-5478568-nu-{0.090,0.120} --title "Higher-viscosity shear"
```

## Shear traction, force support and buffer occupancy

All matched-viscosity trials use a 40 × 20 × 20 box, the original equilibrated coordinates, MD faces at 11 and 29, imposed slope −0.030, and lattice viscosity 0.0722803. This maps to 0.86070 in MD units, compared with the independent periodic DPD measurement of 0.86094 at reference density 4. The continuum comparison requires equal *dynamic* viscosity at the sampled fluid state. Fits omit two bins at each edge of each domain.

In steps 19,001–24,000, the nominal traction sent to OBMD was 0.18059/0.19920, while the streamed flux at the left/right LB cuts was 0.05661/0.06599. Supplying the measured link traction reduced the slope gap but left the direct velocity-relaxation kick as an additional MD impulse. Subtracting this measured impulse before applying the next held force reduced the gap further. Including the change in momentum of the reconstructed LB plane accounts for storage when the plane is part of the LB control volume. Neither mode imposes a target gradient.

The table compares the same DPD noise seed and gain 0.10. Slopes are averages across the second half of each 48,000-step run. The last column is the mean absolute MD–LBM slope difference across faces and four disjoint 6,000-step blocks. Its spread is one block SD.

| Traction delivered to OBMD | Left LBM | MD | Right LBM | Mean gap ± SD |
| --- | ---: | ---: | ---: | ---: |
| Nominal | −0.01569 | −0.04648 | −0.01554 | 0.03087 ± 0.00202 |
| Measured LB link | −0.02485 | −0.03571 | −0.02450 | 0.01104 ± 0.00097 |
| Measured link minus direct kick | −0.03111 | −0.02889 | −0.03139 | 0.00236 ± 0.00098 |
| Measured link minus kick and layer storage | −0.03034 | −0.02854 | −0.03049 | 0.00211 ± 0.00116 |

[Matched profiles with SD and slope history](shear_impulse_budget.png) · [Independent 6,000-step block results](../../../shear_reservoir_budget_20261122/late_blocks_48k.txt) · [Impulse budget, slips and run instructions](../../../shear_reservoir_budget_20261122/README.md)

The five force-support tests in array 5478622 retained the original nominal traction. In the final 5,000 steps their **maximum** side-specific slope gap was 0.02965–0.03317. The outermost one-cell support skipped 1,096 left and 1,149 right applications when it held no eligible mass. The full buffers had zero skips. Array 5478665 kept the full buffers and supplied measured link traction. Across gains 0 to 0.10, lowering the gain to zero produced final extrapolated velocity jumps −0.362/−0.316. See the [support profiles](shear_support_profiles.png), [force and stress diagnostics](shear_support_results.txt) and [gain and slip results](streamed_gain_results.txt).

Run `python3 compare_impulse_budget.py` here to regenerate the matched-viscosity figure. The [production index](../../README.md#archived-simulations) lists reproduction commands for the archived controls.

To repeat the layer-inclusive 48,000-step run from this directory with the archived production-compatible binary and fixed initial seed:

```bash
cd ../../../shear_reservoir_budget_20261122
sbatch --array=1 run.sbatch 48000
```

The optional second argument changes the DPD thermostat seed. Use `sbatch --array=1 run.sbatch 96000 481516` for the longer layer-inclusive confirmation. The second run starts from the same coordinates.

### Does increasing alpha improve the shear flow?

The generator multiplies the reference population by alpha and truncates to an integer. The OBMD insertion feedback multiplies that result by alpha again. With 6,400 particles per full-density buffer, the effective targets at α=0.70, √0.70 and 0.90 are 3,136, 4,479.48 and 5,184. The α=0.70 input therefore requests approximately 49% of the reference occupancy. Measured counts can exceed this target.

Array 5478700 tested the two larger values under nominal traction and measured-link traction at gain 0.10. In the last 5k steps the buffers averaged about 4,486 or 5,193 particles, close to target. The central MD region, initially expected to hold 28,800 particles at density 4, instead averaged 15,976–18,946. Nominal/streamed pressures were 53.93/57.00 at √0.70 and 80.98/80.42 at 0.90, versus a homogeneous reference of 189.06. Gross insertion rates rose to 212–669 particles per MD step in the final counter interval. A smaller slope gap in a depleted fluid does not validate a viscosity match. The reference target remains α=0.70. [Alpha profiles and sample SD](alpha_profiles.png) · [Measured buffer counts, slip, pressure, temperature and gross exchange](alpha_results.txt)

Reproduce the four higher-target runs with `sbatch alpha_support.sbatch`, and regenerate the figure/table with `python3 compare_alpha.py`. Superseded run links and logs for 5478700 are under `legacy_simulations/`.

### Longer confirmation and pressure drift

With the same coordinates, a different DPD thermostat seed (481516), α=0.70, full buffers and gain 0.10, the reservoir-only impulse budget gave the most consistent gradient match. Array 5478754 completed 96,000 steps. Over eight disjoint 6,000-step blocks in the second half, the left LBM / central MD / right LBM mean slopes were −0.02891 / −0.03111 / −0.02912. The mean absolute gap was 0.00216 with block SD 0.00118. In the last 5,000 steps the two interface jumps were −0.0170/−0.0210, mean ROI density was 4.583, and mean ROI pressure was 252.2 versus the homogeneous reference of 189.06. The layer-inclusive gain-0.10 comparison had a particularly small gap at 48,000 steps but reached 0.00767 in its final window. Run 5478754 is a tangential momentum validation result. It fails the production pressure stationarity check. Between the 48k and 96k windows, mean central MD pressure rose from 216.0 to 252.2 as density rose from 4.254 to 4.583 and temperature stayed near 1. Over the same interval the recorded LB reservoir mass increased by 15.2%. Both domains gained mass during this interval. The run held DPD gamma at 9.0 and matched the input kinematic viscosities by setting the lattice viscosity to 0.0722803. The canonical main deck uses gamma 4.5.

From this directory, reproduce the reservoir-only confirmation using:

```bash
cd ../../../shear_reservoir_budget_20261122
sbatch --array=0 run.sbatch 96000 481516
```

[96k velocity profiles and pressure histories](../../../shear_reservoir_budget_20261122/confirmation_profiles.png) · [Second-half means and block SD](../../../shear_reservoir_budget_20261122/late_blocks_96k.txt) · [Per-window impulse and slip diagnostics](../../../shear_reservoir_budget_20261122/reservoir_96k.txt)

In the final reservoir-mode window the LB bulk densities were 5.283/5.281 in MD units, while the central MD density was 4.583. At the fixed LB kinematic viscosity 0.86070 that gives a dynamic viscosity of about 4.55 on both LB sides, compared with the reference-state estimate 3.44. The operating-state MD viscosity has not been independently measured. Thus a residual slope gap is compatible with both a changing material state and remaining flux differences. The fitted viscous plus bulk advective flux estimates were 0.1367/0.1355 in LB, compared with an approximate MD bulk stress of 0.1127. The MD diagnostic multiplies averaged per-particle stress by averaged counts and the LB estimate uses plane-averaged velocities. These diagnostics do not directly measure the full microscopic cross-plane momentum flux. [Bulk density and flux estimates](../../../shear_reservoir_budget_20261122/bulk_traction_96k.txt)

The isolated layer-inclusive test 5478779 repeated 5478695 at gain 0.10 with the higher α=√0.70. The deck comparison verified that only α and its derived nbuf changed. Both cases began with 41,600 particles at ROI pressure 189.13. At step 48,000 the higher target left 24,831 particles, pressure 53.71 and temperature 1.482. The matched α=0.70 control ended with 37,538 particles, pressure 201.75 and temperature 1.002. [Matched slopes and particle exchange](../../../shear_reservoir_budget_20261122/alpha_layer_results.txt)

In its last 5k window the higher-alpha corrected run increased the slope gap from 0.00120 to 0.02022. The two buffers each held about 4,486 particles while the MD ROI held 16,048 versus 30,105 in the control. Gross exchange increased from approximately 0.07 insertions and 0.06 deletions per MD step to about 236 of each.

### Late shear flux in the selected moving-wall run

For job 5480942 in steps 31,001–36,000, the MD/LB gradient ratio is about 1.8. Equal viscous traction would require MD dynamic viscosity near 1.50 versus approximately 2.70 in LB. The viscosity of the gamma-4.5 MD fluid at its coupled operating state has not been measured independently.

The nominal OBMD shear loads were 0.2374/0.2459 in the left/right positive-x flux convention, corroborated by the independently accumulated OBMD nominal force impulse. The measured streamed LB fluxes at cuts 10/30 were 0.07795/0.08060 over the corresponding handoff interval. The approximate MD bulk xy momentum flux was 0.1501. The LB bulk viscous estimates were 0.05802/0.05970, with resolved advection −0.02722/−0.02662. The nominal force, raw link flux and bulk stress estimates cover distinct surfaces and the nominal force excludes direct paired relaxation. The measured difference provides evidence that a viscosity-only explanation is incomplete. These quantities can be regenerated using check_shear_traction.py and the preserved force and streamed traces.

### Velocity relaxation comparison

Jobs 5480990 and 5480991 repeated the selected 36k trajectory setup with the tangential kick disabled and with both kicks disabled, respectively. The wall schedule, shared moment target, stock OBMD and physical inputs were identical. Both runs completed with positive monitored populations. The table uses steps 31,001–36,000. Velocity jumps are the extrapolated value to the right of each cut minus the value to its left.

| Interface velocity relaxation | Central pressure | Mean absolute slope gap | Left/right velocity jumps | Streamed LB xy flux, left/right | Nominal MD xy load, left/right |
| --- | ---: | ---: | ---: | ---: | ---: |
| Normal and tangential | 198.20 | 0.01733 | 0.0364 / 0.0325 | 0.0779 / 0.0806 | 0.2374 / 0.2459 |
| Normal only | 205.99 | 0.04312 | 0.5683 / 0.6097 | 0.1529 / 0.1483 | 0.3931 / 0.4154 |
| No kicks | 125.40 | 0.01803 | 0.0851 / 0.0594 | 0.0602 / 0.0284 | 0.1992 / 0.0701 |

The nominal-to-link discrepancy persists with the kicks off. Removing the tangential kick alone greatly increases slip. Removing both also depletes the MD fluid while the walls are stationary. The production selection keeps both relaxation terms. Reproduce by passing `no-tangential` or `no-kick` as the sixth argument to `moving_wall.sbatch` after `36000 12000 4000 -0.030 0.055`. Trial links and logs are in `legacy_simulations/`.

### Periodic calibration for the production gamma 4.5 solvent

Periodic Müller–Plathe momentum-exchange runs used the production DPD parameters and time step. At density 4, job 5480992 measured dynamic viscosity 3.02337 ± 0.07225 and kinematic viscosity 0.75584 ± 0.01806 in MD units. Uncertainty is one standard error estimated from four time blocks. With the production lattice spacing and coupling time this maps to lattice viscosity 0.063475 ± 0.001517. At density 4.10012, job 5480993 measured dynamic viscosity 3.14904 ± 0.06115. At the previous 0.055 run's bulk densities, this gives a lattice value near 0.0641 for the dynamic match.

Coupled job 5480994 changed only the lattice viscosity to 0.063475, retaining the same DPD seed, wall ramp, OBMD occupancy and both velocity relaxation kicks. It completed 36k with positive monitored populations. The final 5k slopes were −0.01953 / −0.04241 / −0.01962, with mean slope gap 0.02283, compared with 0.01733 at lattice viscosity 0.055. Pressure averaged 219.57 and temperature 1.0019. The calibrated case is kept as the reference for the viscosity comparison. The production launcher still selects the lower-pressure run 5480942. [Matched-viscosity stages](figures/matched_viscosity_moving_wall.png) · [Periodic calibration](../../../warm_gamma45_viscosity_20261123/README.md)

To repeat the calibrated case use `sbatch --array=0 moving_wall.sbatch 36000 12000 4000 -0.030 0.063475`.

The 0.063475 coupling run reached bulk MD density 4.31524 and mean LBM density 4.67377. A third periodic calibration, job 5480996, measured MD dynamic viscosity 3.23141 ± 0.03572 at that MD density. The LBM dynamic viscosity was 3.53265, 9.32% higher. The viscosity calibration must be checked against the resulting coupled density as well as the input reference state.

A first refinement, job 5481003 at lattice viscosity 0.06005, completed 36k. It gave bulk MD and mean LBM densities 4.07807 and 4.10362. The measured-density estimate for MD dynamic viscosity was 3.12136 by interpolation, versus 2.93434 for LBM. The final slope gap was 0.01932 and central pressure averaged 198.64. The 0.06005 value therefore fell 5.99% below the dynamic match. See viscosity_mapping.py and the saved reports viscosity_mapping_baseline.txt, viscosity_mapping_matched.txt and viscosity_mapping_dynamic.txt.

| Coupled job | Lattice kinematic viscosity | Bulk MD dynamic viscosity | Bulk LBM dynamic viscosity | LBM relative to MD | Central pressure |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5480942 | .055 | 3.144 (interpolated) | 2.699 | −14.2% | 198.20 |
| 5481003 | .06005 | 3.121 (interpolated) | 2.934 | −6.0% | 198.64 |
| 5481013 | .0607 | 3.224 (interpolated) | 3.336 | +3.5% | 216.64 |
| **5481011** | **.0614** | **3.406 ± .037 (measured)** | **3.469** | **+1.9%** | **223.49** |
| 5480994 | .063475 | 3.231 ± .036 (measured) | 3.533 | +9.3% | 219.57 |

The table uses the final 5k from each 36k run. LBM dynamic viscosity is the mapped kinematic viscosity multiplied by the measured mean bulk LBM density. Periodic calibration 5481014 used density 4.34664 to match 5481011's bulk MD density of 4.34666. The remaining viscosity difference is smaller than the change in the MD estimate when trimming one more bin per half of the periodic profile (2.8%). The shear slopes of 5481011 were −0.01885 / −0.04099 / −0.01872. Keep 5481011 as the matched-viscosity control for the momentum-transfer comparison. Use `sbatch --array=0 moving_wall.sbatch 36000 12000 4000 -0.030 0.0614`. [Profiles and pressure](figures/moving_wall_nu0614.png) · [Viscosity calculation](viscosity_mapping_nu0614.txt)
