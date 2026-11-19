# Coupling controls and physical units

Edit main/parameters.py, then regenerate scaling folders with run_scaling.sh.
No C++ rebuild is needed to change these parameters after this update is built.
Existing generated folders contain copies: changing main does not change those copies.

## Driving controls (MD/LJ units)

```python
flow_mode = "US"                       # or "shear", "EQ"
ultrasound_velocity_amplitude_md = 0.1 # peak piston velocity, length/time
ultrasound_frequency_md = 0.1          # cycles/time, not angular frequency
ultrasound_pressure_amplitude_md = None
shear_rate_md = 0.01                   # signed du_y/dx
```

US imposes ux=A sin(2 pi f t) at xmin. Frequency must be below the LB
Nyquist limit; resolving a wave requires substantially more than two LB steps
per period. Its phase starts at zero on the first LB update. For shear, walls
have velocities -U and +U with U=rate*(Lx-dx)/2. This is the nominal full-domain
wall shear rate, not a guarantee of a uniform local gradient through the hybrid
interfaces. The ultrasound driver remains the existing velocity-node method;
no collision, streaming, or generated boundary kernels were changed.

Setting ultrasound_pressure_amplitude_md overrides the velocity amplitude
with A=p_amp/(rho_MD*c_LB_MD). This is only the linear, single travelling-wave
impedance estimate. Reflections/standing waves and interfaces change the
measured pressure. It is not a prescribed-pressure boundary condition.

## What is automated

Let dx be the LB spacing in MD lengths, dt_LB=nmd*dt the LB timestep in MD
time, and rho_MD the reference MASS density (unit-mass beads in this template).

    u_LB = u_MD * dt_LB/dx
    f_LB = f_MD * dt_LB
    S = (rho_LB/rho_MD) * (dt_LB/dx)^2
    p_LB = S*p_MD
    nu_LB = nu_MD * dt_LB/dx^2

These follow from pressure having units of mass density times velocity squared.
The tensor conversion uses the same S; LAMMPS stress/atom is negated and divided
by slab volume before conversion to a positive pressure/momentum-flux tensor.
The kinetic term remains included, so this is raw momentum flux rather than a
purely thermodynamic pressure tensor in moving flow.

The present pressure-matching scheme chooses

    dt = dx/nmd * sqrt(rho_MD/(3*p_MD_ref))

because standard isothermal D3Q19 has p_LB=rho_LB/3. Python computes dt and
passes rho_MD to C++; the former hidden reference density of 3 is now an input.
OBMD's uncoupled pressure is also supplied from the same reference.
Changing geometry, density or reference pressure therefore updates the mapping.
Changing this derived dt changes the physical duration of a fixed number of
steps. It is not an automatic MD timestep stability criterion.

pressure_md_measured=None uses the approximate DPD equation of state
p=n*T+0.101*rc^4*a*n^2. For n=3, T=1, a=209.6, rc=1 it gives 193.5264.
The old reference 189 was inherited from the code, not measured in our tests.
Set pressure_md_measured to a homogeneous, equilibrated DPD measurement for
quantitative work. Do not use the global pressure of the hybrid box: it includes
continuum-only/empty MD volume and buffer transients.

viscosity_md_measured=None retains nu_LB=0.166. Supplying measured DPD kinematic
viscosity enables the conversion above; no universal value is inferred from
DPD friction alone. lbm_kbt remains zero: matching fluctuating hydrodynamics
requires a separate coarse-graining/calibration decision.

## Why pressure matching is not complete acoustic matching

For unit bead mass the approximate isothermal DPD sound speed is
c_DPD^2=T+2*0.101*rc^4*a*n, whereas the pressure-matched LB scheme has
c_LB_MD^2=p_ref/rho_MD. Here c_DPD=11.3145 and c_LB_MD=8.03174.
Matching mean pressure alone cannot match the derivative dp/d(rho_mass)
of the nonlinear DPD EOS. Matching compressibility/sound speed, viscosity,
impedance and attenuation requires further calibration and a pressure-offset
or EOS-aware coupling formulation. No claim of quantitative acoustic matching
is made by the conversion code or the stability tests.

The current interface additionally replaces MD isotropic stress with the
measured LB isotropic stress before blending. That is a modelling choice which
filters direct MD isotropic-pressure feedback; it needs reconsideration for
bidirectional acoustic transmission. It has not been silently changed here.

## Remaining fixed assumptions found in the audit

* Interface stress blend is 50/50 LB and corrected MD; higher moments use the
  existing closure. These are algorithmic choices, not unit conversions.
* OBMD expects coupling fix ID `3`; coupling expects stress compute `peratom`.
* OBMD impulse/mass diagnostics are every 100 MD steps; LB profiles every nmd.
  VTK scheduling has fixed multipliers (20 and 50) when enabled.
* x walls and y/z periodicity, one-cell interfaces, two-cell MD sampling slabs,
  and buffer fraction 0.15 remain the current geometry/model choices.
* USHER etarget=0.101*a*rho^2 is retained from the old setup. It is an insertion
  energy target and must not be interpreted as the reference thermodynamic
  pressure or automatically equated to it; it warrants separate calibration.
* Unit bead mass is assumed by the data generator. C++ rho_md is mass density,
  and changing particle masses requires updating the template consistently.
* Legacy C++ defaults (rho_MD=3, US A=0.05/f=1/24 in LBU, shear U=0.04 in LBU,
  OBMD p=189) remain for old input files. New generated inputs explicitly
  override these, so they are no longer hidden controls for this workflow.

Sources: https://dl-sdg.github.io/RESOURCES/DOCUMENTS/DPDTheory.html (DPD EOS and
compressibility); https://ludwig.epcc.ed.ac.uk/inputs/parameters.html (LB
viscosity and thermal-fluctuation parameters). Unit conversions above are
explicit dimensional derivations applied to this implementation.

## Validation of configurable controls

The rebuilt executable completed 1,500 steps each in coupled US, coupled shear,
and uncoupled US mode (jobs 5441797/5441798/5441799). Boundary profiles agree
with the requested sinusoid over 30 LB updates (maximum output-rounding error
4.94e-9 lattice velocity units) and with both shear wall velocities over 60
samples (maximum error 1.21e-8). These verify the control plumbing, not acoustic
transmission coefficients or DPD transport properties.

LB sound-speed/unit reference:
https://espressomd.github.io/tutorials/lattice_boltzmann/lattice_boltzmann_theory.html

The EQ validation with automatic EOS pressure also completed all 5,000 steps
(job 5441796), with zero dangerous neighbour builds. Logs are retained in
validation_controls_eq/, validation_controls_us/, validation_controls_shear/,
and validation_controls_nocoup/.

## Exclusive flow selection

Select exactly one flow_mode: "US", "shear", or "EQ" (or set FLOW_MODE).
The generator emits only ultrasound options in US mode, only shear_velocity
in shear mode, and neither in EQ mode. Inactive controls in parameters.py
are ignored. Both wlblmp and wlblmp/nocoup reject driving keywords for another
mode and reject repeated mode keywords. Inactive lattice driving values are
explicitly zeroed in the coupling setup. Old generated inputs containing both
ultrasound and shear_velocity keywords must be regenerated.

Mode parser regression: validation_modes/check_modes.py covers both coupling
styles, all three valid modes, mixed options, and duplicate mode keywords.
