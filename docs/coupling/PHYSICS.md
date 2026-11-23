# Coupling physics, units, and equations of state

Detailed parameter provenance is in `scaling_mar2026/COUPLING_PARAMETERS.md`. This document separates implemented mappings from physical hypotheses. No new EOS simulation or independent numerical fit was made for this handoff.

## Flux and moment constraints

The target scheme evaluates MD and LBM stresses independently, converts to common units, averages corresponding components, and feeds the shared stress to both domains. Keep pressure tensor and Cauchy-stress conventions explicit: the current documented conversion negates LAMMPS `stress/atom`, divides by slab volume, and treats the result as positive pressure/momentum-flux tensor. In moving flow the kinetic term is included, so it is raw momentum flux, not solely thermodynamic pressure.

For a face normal to x, population moments include density `rho = Σ_i f_i`, momentum `rho*u = Σ_i c_i f_i`, and second-order momentum flux `Π = Σ_i c_i c_i f_i`; orientation/sign changes for opposite faces must be checked. Advective momentum flux belongs in `Π`; compare its normal and tangential components using the same convention on both sides.

The active face reconstruction has five unknown incoming populations and uses five independent constraints (rows 4, 7, 8, 16, 17). Omitting separate density/momentum rows is not itself an error; for these populations, changes in density, normal momentum and Pxx are algebraically linked. The populations must still be checked for positivity and the coupled domain for global mass/momentum conservation. See the source-audit correction below.

## Dimensional mappings in the current template

Definitions: `dx` is LBM spacing in MD length; `dt_LB = nmd*dt` is the LBM time step in MD time; `rho_MD` is reference mass density. For unit-mass beads:

```
u_LB  = u_MD * dt_LB/dx
f_LB  = f_MD * dt_LB
S     = (rho_LB/rho_MD) * (dt_LB/dx)^2
p_LB  = S * p_MD
nu_LB = nu_MD * dt_LB/dx^2
```

Stress tensor uses the same factor `S`. These follow from pressure scaling as density times velocity squared. If bead masses change, mass density and data-generation assumptions must change consistently.

The documented pressure-matching choice is

```
dt = dx/nmd * sqrt(rho_MD/(3*p_MD_ref))
```

because isothermal D3Q19 has `p_LB = rho_LB/3`. `rho_MD` is an input rather than a hidden hard-coded reference. This determines mapping and physical duration per fixed step count; it is not an MD timestep stability criterion.

## DPD and LBM EOS / compressibility

The approximate DPD pressure used by the template is `p = n*T + 0.101*rc^4*a*n^2`; for `n=3`, `T=1`, `a=209.6`, `rc=1`, it gives `193.5264`. Use homogeneous equilibrated measured pressure for quantitative work, not hybrid-box global pressure (which includes continuum-only/empty MD volume and buffer transients).

For unit bead mass, the approximate isothermal DPD sound speed is `c_DPD^2 = T + 2*0.101*rc^4*a*n`; at the values above, `c_DPD=11.3145`. The pressure-matched LBM value in MD units is `c_LB_MD^2=p_ref/rho_MD`, reported as `c_LB_MD=8.03174` for the template reference. Thus matching mean pressure does not match `dp/d(rho_mass)` or acoustic impedance. Changing the DPD conservative parameter affects EOS and requires evaluation of viscosity and other properties; do not silently change it.

There is no validated quantitative explanation/prediction for the observed LBM density above one in the available records. Plausible contributors include boundary mass drift, stress normalization/reference mismatch, OBMD source/sink imbalance, and unequal compressibilities. Different compressibilities alone are not established as sufficient. Measure EOS slopes and global/interface mass balance before accepting non-unit equilibrium density or changing reference parameters. Never force density to one without physical justification.

## Other documented model choices

- Interface stress blend is 50/50 for each independently measured raw stress component; higher moments use an existing closure.
- `lbm_kbt=0`; fluctuating-hydrodynamics matching has not been calibrated.
- OBMD insertion energy `etarget=0.101*a*rho^2` is not a thermodynamic pressure target.
- Ultrasound pressure-amplitude conversion `A=p_amp/(rho_MD*c_LB_MD)` is a linear single-travelling-wave impedance estimate; reflections and interfaces alter measured pressure.

### DPD viscosity scale and OBMD traction audit (2026-11-18)

For the standard DPD thermostat weights, the ideal-fluid estimate
`mu ≈ 45 kBT/(4 pi gamma rc^3) + 2 pi gamma n^2 rc^5/1575` gives
`mu≈0.9573` at `T=1`, `gamma=4.5`, number density `n=3`, and `rc=1` in
reduced units. Dividing by bead mass density 3 gives `nu≈0.3191`. This
estimate neglects conservative-force contributions; it is not quantitatively
reliable for the present strong `aij=209.6` and must be treated only as a
thermostat-only scale. The configured LB `nu=0.166` in lattice units maps to
`nu_MD=nu_LB*dx^2/dt_LB≈2.279`, and to dynamic viscosity `mu_MD≈6.84` for
`dx=1`, `dt_LB=0.0728219`, and `rho_MD=3`. Müller–Plathe measurements give DPD kinematic shear viscosity 1.81–1.83
at gamma=4.5, below the mapped LB value 2.279. See [VALIDATION.md](VALIDATION.md)
for results across three gamma values and their uncertainties. Conservative
virial transport can materially change DPD viscosity. Acoustic attenuation
depends on longitudinal viscosity, including bulk viscosity, so shear
viscosity alone is not a full ultrasound calibration. See [DL_MESO DPD
transport notes](https://ccp5.gitlab.io/DL_MESO/DPDTheory.html) and Marsh,
Backx & Ernst, [Phys. Rev. E 56, 1676](https://doi.org/10.1103/PhysRevE.56.1676).

Source audit of the current pressure feed: `LBWalberlaImpl.hpp::set_moment_tensors`
averages each of six raw momentum-flux components 50:50 after converting MD
stress into LBU. `fix_wlblmp.cpp::interface_flux_planes` converts the returned
common targets back to MD units. `fix_obmd.cpp` reads them through the fix
interface. On an x-normal open face, OBMD applies `(Pxx,Pxy,Pxz)`, the three
components of traction `P·n`; `Pyy,Pzz,Pyz` are not components of traction on
that plane. The normal forces have opposite signs on the left and right,
consistent with their opposing outward normals. No confirmed bug was found in
the tensor average, unit round trip or traction-component selection. This does
not establish that raw LBM moments equal physical viscous stress or validate
long-time acoustic transmission. OBMD applies forces every MD step (`nfreq=1`);
the shared traction is refreshed every LBM update (`nmd=50`) and held between
updates. At a coincident force call, fix ordering means OBMD consumes the
previously computed target. Initial normal targets are initialized to the
pressure-matched reference value, not zero.


## Source audit 2026-11-17: corrected interpretation

The active bridge at LBWalberlaImpl.hpp:1735–1750 replaced the MD isotropic trace by the measured LB trace before blending. Algebraically trace(target)/3=p_LB regardless of p_MD. This is a confirmed violation of independent stress averaging. The bridge now uses the original MD diagonal fluxes; no generated code was edited. Short numerical regression and enlarged-box smoke validation passed; long-time physical validation remains pending.

Under the pressure-matched conversion S=rho_LB_ref/(3*p_ref), equilibrium consistency requires rho_LB/rho_LB_ref=p_MD/p_ref. The homogeneous DPD reference at rho=3,T≈1 measured p_ref=188.5718, so this predicts rho_LB/rho_LB_ref=1 at that state. A new partial enlarged-medium coupled run gives a plausible explanation for the elevated LB value: at its ~10,000-step endpoint the analyzer reports rho_MD,ROI≈3.122, T_ROI≈1.004 and active rho_LB≈1.11. The approximate DPD EOS p_MD≈rho*T+0.101*a_ij*rho^2 with a_ij=209.6 gives p_MD≈209.472 and p_MD/p_ref≈1.11083, essentially the observed LB density. This makes the elevation quantitatively consistent with the increased MD ROI density under the approximate EOS, rather than an automatic implementation defect or a sound-speed-only effect. It is not confirmed: pressure was estimated from the approximate homogeneous EOS, not measured as a local coupled virial, and the sample is shorter than an LB acoustic crossing. Measure local kinetic+virial MD stress, LB stress, particle flux and steady-state density/pressure over several crossings. Do not force density to one.

Correction to earlier face diagnosis: five incoming populations admit five independent constraints. Rows {4,7,8,16,17} choose one from each independent face class and form a rank-sufficient stress reconstruction. Omitting rho/j rows is not itself a confirmed defect; adding them freely would overconstrain the solve. For all changed populations cx=±1, hence delta(rho)=delta(Pxx), delta(jx)=±delta(Pxx). Assess full-domain conservation including interface flux, not local density constancy after reconstruction. Primary reference: Krastins, Kao, Pericleous & Reis, https://onlinelibrary.wiley.com/doi/full/10.1002/fld.4856 , section 3.1/Table 2.

Current MD stress sampling (fix_wlblmp.cpp:602–663) negates slab-integrated stress/atom and divides by slab volume; conversion at line 903 is dimensionally consistent. Density/momentum sampling at 790–834 supports per-particle/type masses. Alpha is confirmed present twice (main parameters.py:137; OBMD fix_obmd.cpp:627–629); whether that is erroneous relative to the intended buffer-density profile remains unvalidated. It is held fixed to isolate pressure feedback.

See [2026-11-17 source audit](SOURCE_AUDIT_20261117.md) for exact initialization mismatch, corrected alpha interpretation, moment closure and stress-time hypotheses, sound-speed derivation, and jobs 5447601/5447604/5447603. These supersede prior speculation that occupancy feedback directly deletes over-target particles.

## Equilibration versus timing after box enlargement

Original-aij fresh random states require homogeneous periodic DPD equilibration at matching density/geometry; saved velocities must be preserved. Medium352x72x72 passed50000step count/velocity/pressure/temperature checks with p188.5718119,T1.00018246. Coupled stationarity is a separate requirement. Under present pressure-matched mapping and nmd50, LB sound propagation per MDstep is dx/(50sqrt3), so a full-domain acoustic crossing needs Lx*50sqrt3/dx MDsteps: about30484 for medium352 and41569 for large480. The scheduled5000warmup is much shorter than either crossing; it is only a timing warmup and cannot certify production physical equilibration. Several crossings may still be insufficient if damping/mass balance is wrong. Check density/stress/particle/temperature drift, uncertainties and conservation rather than selecting a fixed step count blindly. Current enlarged runs remain performance benchmarks.

### Small-box ultrasound conversion check

The cycle-average case uses dx = 1, nmd = 50, MD dt = 0.0014564382231943172, reference mass densities 3 and 1, and measured MD pressure 188.571412857. The LB update interval is 0.07282191116 MD time units. MD to LB factors are 1/3 for mass density, 0.07282191116 for velocity and frequency, 0.02427397039 for momentum density, and 0.001767676915 for pressure or stress. The inverse velocity factor is 13.73213067. The reference MD pressure maps to 1/3 in lattice units. For a general reference lattice density, the inverse EOS diagnostic is p_MD = p_ref*rho_LB/rho_LB_ref. The small-box diagnostic uses rho_LB_ref = 1.

The case parameters calculate dt and print the expected stress factor. The coupled fix recomputes the factors from its live timestep, spacing and reference densities. The LB bridge averages the converted MD momentum flux with the LB raw moment and the fix converts the resulting interface stress back before OBMD reads it. Ultrasound amplitude and frequency are converted when the piston starts. The postprocessor independently converts stored lattice velocities back to MD units. Measured piston samples in the switch smoke agree with the requested sinusoid to within 1e-6 MD velocity units.

This check verifies the reference mapping and drive conversion. The acoustic impedance and viscosity remain uncalibrated, and the equivalence of the raw LB moment and physical nonequilibrium stress remains open.

### Ultrasound source and termination

For a plane piston with small displacement, linear acoustics permits prescribing the normal fluid velocity on the mean wall plane. With A=0.1, f=0.0536411 and c_LB=7.928 in MD units, the piston Mach number is 0.0126, displacement amplitude A/(2πf) is 0.297 and LB wavelength is 147.8. A rigid far wall gives a pressure antinode and normal velocity node. In a uniform lossless reference tube with that termination the complex pressure shape is proportional to cos(k(L−x)) and velocity to sin(k(L−x)), where k=2πf/c. The coupled tube can also reflect at its internal interfaces.

In LBWalberlaImpl.hpp the push update streams, applies the stationary reconstruction on both x faces and then sets all xmin populations to equilibrium with the local density and prescribed velocity. The setter preserves local density at that instant but discards outgoing nonequilibrium information. The fixed-plane drive generates sound. Quantitative validation of its impedance and mass response remains open. The driven MD pressure and particle-count drift has no established causal attribution. A homogeneous LB-only cavity with the same walls provides a source calibration before interpreting transmission across MD–LBM interfaces.

### Independent acoustic and pressure references

The stress unit conversion in MDLBM is consistent with the density and
velocity units. In MD units the multiplier for lattice stress is
`S = (rho_MD_ref / rho_LB_ref) * (dx / dt_LB)^2`. The constraint
`c_LB^2 = p_MD_ref / rho_MD_ref` comes from identifying the unshifted
lattice equilibrium pressure with the absolute DPD pressure.

A local continuum EOS matched in pressure and slope can instead use
`p_phys = p_MD_ref + c_target^2 * (rho_phys - rho_MD_ref)`. Set
`dt_LB = dx / (sqrt(3) * c_target)`. For the full momentum flux tensor
the conversion is `Pi_phys = S * Pi_LB + (p_MD_ref - rho_MD_ref *
c_target^2) * I`. Use the inverse for MD-to-LB conversion. The constant
changes the diagonal baseline, leaving shear flux and advective terms
with their original multiplicative conversion. A different lattice
reference density alone cancels out of the converted pressure when the
physical reference density is held fixed.

At rho=4 and c_target=6.861147 the raw LB equilibrium pressure represents
188.3014 MD units. The fresh-seed pressure 90.357681 implies a physical
pressure offset of about -97.944 MD units. For dx=1 and nmd=10 the MD
step would be approximately 0.008415. This is a proposed linear EOS
matching model. It needs consistent treatment of both exchange directions,
including the streamed normal flux target and its inverse population
edit, OBMD handoff and physical pressure diagnostics. Verify the raw
stationary flux at the actual measurement cut before applying the offset.
LB population reconstruction and outlet calculations should use lattice
variables. Higher moments need a closure in lattice variables and should
not receive an arbitrary pressure offset. Validate the proposed model
with an unforced reference followed by a weak pulse and a driven run.

MDLBM accepts `pressure_offset_md` on `fix wlblmp` for shared normal
link flux in post-stream EQ or US. The default offset is zero. The offset
sets the initial OBMD handoff, shifts the MD diagonal tensor into lattice
units before the shared closure, and shifts physical normal diagnostics
and the OBMD target back out. The population edit uses the inverse map.
The experimental input is under `tests/us_pressure_offset_20261120`.

With paired tapered relaxation enabled, the experimental
`MULTIXSCALE_WIDE_LEFT_FACE_RELAXATION=1` uses six left LBM planes with
linear weights from 1 to 1/6. The amplitude accounts for the weighted
mass of all six planes and the response of the two-bin face estimate.
MD receives the opposite applied impulse. The axial population swap
preserves each plane's density and raw second moments. The stencil
excludes the driven wall and retains the positivity limit.

The retuned ultrasound tests use x bins of width dx and the full
transverse section for both solvers. MD profiles average equal-mass bead
velocities; LBM output averages node velocities. The paired constraint
uses mass-weighted velocity in the nearest two MD bins and LBM planes
at the same update step. This sampling footprint is separate from the
spatial footprint of the applied kick. The optional six-bin MD cosine
taper normalizes its weights so the two-bin extrapolation has unit
response. The weighted mass then gives the correct opposite impulse.

### Experimental left-face derivative feedback (ultrasound)

With unit-spaced bin indices counted away from the left interface, a quadratic
continuation gives the MD derivative times dx as -2u0+3u1-u2. The left LBM
derivative has the opposite stencil sign because its indices run toward
decreasing x. Evaluate both after paired velocity relaxation. In the four left
ROI bins apply velocity changes proportional to (1,3,-r,-r), where
r=(m0+3m1)/(m2+m3) uses the instantaneous global bin masses. This yields zero
net impulse, zero change in the linear face estimate 1.5u0-0.5u1, and derivative
response (7+r)/dx times the proportionality coefficient. Derivative matching
is an experimental smoothness constraint, not an additional normal-flux law.
It redistributes momentum locally and can change acoustic transmission even
with zero net impulse. The finite-difference comparison at x=7 must distinguish
a derivative inferred at the common face from adjacent slopes centered at
x=6 and x=8. No free interior left LBM planes remain between the six-plane taper
and the driven plane in the 40-cell reference geometry.

### Tangential traction in the production Couette overlap

For steady planar Newtonian flow the viscous shear traction is proportional to dynamic viscosity times the transverse velocity gradient. Comparing slopes requires dynamic viscosity at the sampled density and temperature, and negligible mean normal advection or a separate measurement of its momentum flux. The production periodic DPD calibration matched *kinematic* viscosities at the reference state. Buffer forcing, particle exchange, storage and temperature or density drift can invalidate a comparison made solely from the input viscosities.

In the 40 × 20 × 20 case, MD profiles start/end at x=11/29 while the measured streamed LB cuts are at x=10/30. The archived nominal load at steps 19,001–24,000 was 0.18059/0.19920 versus an actual link flux of 0.05661/0.06599. The OBMD accumulator corroborated application of the nominal load. In direct tangential relaxation mode the MD interface separately receives a particle velocity impulse J. For a control volume ending on the active reservoir link, the requested OBMD impulse over the next coupling interval is s A Δt Π_link − J (s is + on the left and − on the right). For a control volume including the reconstructed plane its measured momentum change must also be deducted. The per-interval check covers these specific channels. A full domain balance also requires particle exchange, wall impulse and endpoint storage. See tests/shear_reservoir_budget_20261122 under scaling_mar2026.

The production shear deck uses nbuf=floor(6400 α) beads at reference density and fix obmd regulates toward α nbuf per buffer. The resulting target fraction is approximately α². Compare measured counts and insertion/deletion rates to determine what the controller actually achieves.

An LBM pressure boundary sets density through the EOS. The exterior normal momentum flux includes the contribution from normal flow, so pressure and normal momentum flux are distinct. The pressure-ended Couette option imposes both end densities at one and prescribes the net streamed exterior xy traction. Two independent even population combinations use mirror-x outgoing populations with a weighted density increment. For periodic transverse directions, the resulting plane-integrated force has the same signed xy flux at both ends, and acts in opposing y directions on the fluid. These boundary conditions permit normal mass exchange and do not constrain the mean transverse translation. A pressure-stationary MD core can have nonzero normal flow.
