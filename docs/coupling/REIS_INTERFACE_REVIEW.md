# D3Q19 faces in the small-box ultrasound runs

## What the moment method establishes

At a flat face the streaming stencil leaves five incoming directions with the same normal component. Krastins, Kao, Pericleous and Reis group the 19 moments into five independent classes on those unknowns. Their velocity boundary selects three momentum components and two tangential diagonal second moments. Their pressure boundary selects density, two tangential momenta, and the same two diagonal moments. They derive and test straight on-grid fluid boundaries with these particular physical constraints. [Primary paper, sections 3.1–3.2, Table 2 and Appendix A](https://doi.org/10.1002/fld.4856)

## Implemented MD–LBM interface

The active periodic-y,z face solve selects raw moments 4, 7, 8, 16 and 17. In x-normal coordinates these are Πxx, Πxy, Πxz, Sxxyy and Sxxzz. This selects one member of each independent class. To see why the solve has full rank, label the unknown populations by transverse velocity (0, +y, −y, +z, −z). Πxx fixes their total, the two shear moments fix signed transverse differences, and the two fourth moments fix the sums of the y and z pairs. These five equations determine the five populations. The west and east internal faces reconstruct directions travelling into their respective LB reservoirs. [Face rows and directions](../../lammps/src/walberla_bridge/src/lattice_boltzmann/generated_kernels/PdfReconstructionSweepDoublePrecision.cpp)

The bridge sets normal and shear traction targets to the arithmetic average of the measured MD and LB momentum fluxes in lattice units. Two additional targets come from a Gaussian fourth-moment closure. For example, Sxxyy = (Πxx Πyy + 2Πxy²)/ρ − 2jx²jy²/ρ³. The density and momentum in this closure come from the MD slab. The fix sends the common traction back to OBMD in MD units with opposite area orientations at left and right. Raw non-equilibrium LB momentum flux and kinetic-plus-virial MD stress must represent the same hydrodynamic stress at the chosen time centers. That equivalence still needs a collision-model and forcing check. [Closure](../../lammps/src/walberla_bridge/src/lattice_boltzmann/LBWalberlaImpl.hpp) · [Coupling update](../../lammps/src/MDLBM/fix_wlblmp.cpp) · [OBMD forcing](../../lammps/src/OBMD/fix_obmd.cpp)

Each modified direction has cx = s = ±1, so a single face update obeys Δρ = ΔΠxx and Δjx = s ΔΠxx in lattice units. Thus incoming normal momentum and density follow from the known populations and traction. In particular, writing MD ρ and j into scratch slots does not directly set the realized interface fluid velocity. Matching the five chosen targets to machine precision verifies algebraic reconstruction. The coupling fix applies the reconstruction before calling the LB integrator, which collides and then streams. The instantaneous target residual therefore cannot by itself measure the momentum transported by the next streaming step. For a clean material interface the acoustic tests are continuity of normal velocity and normal traction after extrapolation to the same face, plus a balance of mass and impulse including OBMD insertion and deletion. Those physical tests are still open. The published convergence results do not transfer directly to this custom flux closure.

## Outer piston and spatial sampling

The outer x-wall kernel first reconstructs the five incoming populations so their sum equals the outgoing sum and the normal momentum vanishes. With zero prescribed tangential wall velocity this is a stationary on-grid moment boundary. At xmin alone the US branch then resets all 19 populations to equilibrium at the reconstructed density and the prescribed sinusoidal normal velocity. The final imposed velocity is correct and the reset erases outgoing nonequilibrium stress. At xmax the stationary reconstruction remains. [Wall kernel](../../lammps/src/walberla_bridge/src/lattice_boltzmann/generated_kernels/MovingWallVelocityBCSweepDoublePrecision.cpp) · [US branch](../../lammps/src/walberla_bridge/src/lattice_boltzmann/LBWalberlaImpl.hpp)

In the 160-unit box, the left MD measurement slab spans x=30–32 and the left LB measurement plane is centered at 28.5. At the right the MD slab spans 128–130 and the LB plane is centered at 131.5. Averaging separated samples can introduce phase and amplitude errors at short wavelength. A 2.5-unit center separation corresponds to 30°–45° of phase for a single travelling wave of wavelength 30–20 units. A layered standing-wave reference should be sampled over the same bins, with common continuity planes at 30 and 130. Drift, viscous attenuation and impedance mismatch all affect interpretation of that comparison.

## Velocity continuity in the completed low-frequency comparison

For the completed A=0.05 case at f=0.0536411, all 256 phases of each of the 24 retained cycles give the following magnitudes of the complex fundamental of x velocity. The uncertainty column is the root mean square complex standard error across six consecutive four-cycle blocks, in MD velocity units.

| Side and position | Harmonic amplitude | Complex standard error |
|---|---:|---:|
| Left LBM, 29.5 | 0.04779 | 0.01663 |
| MD, 31 | 0.00393 | 0.00580 |
| MD, 129 | 0.00355 | 0.00403 |
| Right LBM, 130.5 | 0.03937 | 0.01605 |

The neighboring MD bins respond much more weakly than the LB bins at this frequency. The observations involve different spatial bins and a drifting system. The magnitudes and errors support investigating velocity transfer before interpreting the fitted acoustic reflection coefficient. The sampled 16-phase curves give slightly different estimates because they use fewer frames per cycle.

The executed half-amplitude log enables OBMD coupling and the coupled wlblmp style. All six MD slab stresses enter the shared target calculation. OBMD reads three traction components per x face and applies the oriented area load plus particle-transfer momentum terms via the buffer weights. No skipped parallel-force warning appeared in this production stdout. The zero third- and fourth-order MD placeholder arrays reach only size checks in the bridge. The active fourth moments come from the closure above. Direct empirical higher-order MD exchange would require a change of model and target definitions.

A separate check fitted constant, linear drift, sine and cosine to each retained cycle of the normal stress targets actually read by OBMD. The left/right drive-frequency amplitudes are 0.173/0.213 MD pressure units, with complex block standard errors 0.441/0.471 from six four-cycle blocks. The underlying load varies, but the coherent part is poorly resolved. Corresponding LB EOS-pressure amplitudes at the measurement planes x=28.5 and 131.5 are 0.122/0.238 (errors 0.469/0.499). EOS pressure differs from raw normal momentum flux under flow. Identifying the stage that attenuates the signal requires separate, synchronous raw MD and LB normal flux, reconstructed target, actual applied buffer force and subsequent streamed flux.

OBMD distributes the normal area load over a 21-unit buffer. With gfac=0.25, the normal weight is constant per unit mass over its outer 15.75 units and tapers to zero across the 5.25 units nearest the ROI. For the two short-wave cases the nominal MD wavelengths are 26.37 and 19.77. Thus the applied normal forcing spans roughly one wavelength. Spatial cancellation or a phase lag between the distributed force and the ROI velocity is a testable mechanism, even when the force normalization and area-integrated target are correct.

## Post-stream reconstruction experiment

The fused MD sampler was rechecked against the separate loops. Both use the same half-open volume, owned particles, group filter, mass, kinetic momentum and minus-stress-over-volume convention. The fused reduction does not reset MD velocity. The active D3Q19 face solve sets exactly Πxx, Πxy, Πxz, Sxxyy and Sxxzz. The other three averaged stress components enter the fourth-moment closure or are unused. MD density and momentum support that closure and have no independent face constraints. OBMD receives the common traction, with a force spread over the MD buffer. Particle insertion starts new particles with zero velocity. The higher-amplitude 0.20 case had zero insertions through step 226,800, so cold insertion alone cannot explain the weak response there.

The original order reconstructs before collision then streams. Collision can modify the imposed nonconserved moments. Streaming replaces the five reconstructed slots with arrivals from the hidden LB center at the end of the update. The hidden center has a measurable drive harmonic in the legacy case, so an oscillation in the right reservoir does not establish transmission through the particles. The new opt-in MULTIXSCALE_POST_STREAM order reconstructs on the streamed state and refreshes the cached face velocity from PDFs and force without replacing population data. This enforces the targets at the end of the LB update and discards the direct arrival from the hidden center on those five directions. The next collision still acts on the reconstructed state. Quantitative acoustic response and conservation remain to be measured.

Matched small-box f32 timing tests use the same new frozen binary, initial seed, 64 ranks, 16,000 EQ steps, A=0.10 and 25,600 driven MD steps. The short EQ stage is an acoustic smoke comparison. Four periods are dropped and 12 averaged. MULTIXSCALE_TRACE writes step, side (0 left, 1 right), measured MD and inferred LB normal momentum flux, common target, MD mass density and MD x momentum density in MD units. Inferred LB normal flux is twice the shared target minus the sampled MD normal flux. Existing face diagnostics log the reconstruction residual and minimum population. Build 5453546 gates jobs 5453556 (control) and 5453553 (post-stream), in tests/us_post_stream_20261118.

Build and both f32 smoke jobs completed with exit code 0. The median amplitude of the drive-frequency x velocity over the MD ROI after 12 retained cycles was 0.003969 control and 0.005247 post-stream, in MD units. The median amplitudes in the driven LB reservoir were 0.055750 and 0.051817. In the far LB reservoir they were 0.023303 and 0.026181. The MD mode stays weak and advancing the reconstruction in the output time level did not restore clear transmission. Early blocks still show acoustic ringing from the intentionally short pre-drive stage, so these results do not establish the significance of the small change. Both tests remained numerically stable in the observed window, with positive minimum face populations and maximum face residual of 1.11e-16. The test root contains both averaged velocity plots and wave_summary.txt.

## Quarter cycle discontinuity and conservation audit

The 12 retained cycles of the f32, A=0.10 comparison (jobs 5453556 and
5453553) give the following velocities in MD units. Subtract each bin's
own cycle mean before comparing the oscillations. Phase zero is the first
LB update after the drive is turned on. The left pair of sample centers is
x=29.5 (LB) and x=31 (MD). Their 1.5-unit separation can affect the
comparison, so these values are jumps between bins rather than extrapolated
traces at the same position.

| Case | Left LB/MD cycle mean | Left LB minus MD at 0.25 | Left LB minus MD at 0.75 | Left LB/MD fundamental amplitude |
| --- | --- | ---: | ---: | --- |
| Legacy order | +0.02732 / −0.03442 | −0.02898 | +0.02752 | 0.02619 / 0.00248 |
| Post-stream | +0.06492 / −0.02405 | −0.03271 | +0.03464 | 0.03446 / 0.00287 |

There is substantial mean flow in these short runs and an independent
oscillatory discrepancy. The sign reversal remains after mean subtraction.
The right samples x=130.5 and x=129 have mean-subtracted fundamental
mismatch amplitudes 0.01516 (legacy) and 0.00846 (post-stream). Unforced
ringing limits quantitative interpretation. Validate continuity with
complex-amplitude extrapolation to each common plane and an EQ-only control.

The left shared Pxx target has fundamental amplitudes 0.3677 and 0.3632
in MD pressure units for the legacy and post-stream cases respectively.
The underlying LB sample amplitudes are 0.7359 and 0.7323, while the MD
sample amplitudes are 0.2456 and 0.06264. The logged OBMD normal loads match
the previous shared Pxx target on both sides to 0.0005 pressure units,
consistent with output rounding. This compares independent files
`MD_LB_Traction.out` and `OBMD_BufferImpulse.out`. The former's LB
component is inferred from the target and MD source. In the stock Verlet
sequence, OBMD reads in pre_exchange, before WLBLMP refreshes the shared
load in post_force. This produces a one MD step handoff delay at update
steps. Holding the load between updates adds roughly half an LB update of
phase lag (5.6 degrees at a period of 32 updates). This delay is small
compared with the observed attenuation.

### Face solve and what iteration can change

For fixed known populations, write b_k for the target of row k minus the
contribution from known populations. If s is the common x direction of
the five unknowns, the solutions are the axial population
b4−b16−b17, the two xy populations (b16±s*b7)/2, and the two xz
populations (b17±s*b8)/2. The coefficient determinant has magnitude 4.
Nonnegative populations require b16≥|b7|, b17≥|b8| and b4≥b16+b17.
The active reconstruction solves these constraints to roundoff in both
runs. However, it also changes density and momentum according to
delta(rho)=delta(Pxx), delta(jx)=s*delta(Pxx),
delta(jy)=s*delta(Pxy), and delta(jz)=s*delta(Pxz). The MD j and rho
passed to the kernel are not independent enforced targets on these faces.
At linear order about rest, a normal-stress correction generates a normal
velocity correction through the same PDF change, without a velocity
residual that could independently drive that correction.

Summed immediate changes in face mass from `LBM_FaceReconstruction.out`
(left/right, lattice mass units) were +3743/+3882 during EQ and +362/+558
during drive for legacy ordering. Post-stream gave +3428/+3506 during EQ
and −1349/−1833 during drive. These are local changes at reconstruction,
not the final mass balance of the active LB reservoirs. Streaming, walls and
hidden LB cells contribute to the latter. These changes nevertheless show
that a shared stress can directly introduce a mass and a momentum change
on LB. OBMD particle insertion/deletion uses its own occupancy and escape
rules. It does not pair those events with the LB mass correction. OBMD
also applies the shared traction across a spatial buffer. Agreement of the
two prescribed stresses therefore cannot establish mass, momentum or
acoustic energy transmission across the common plane.

Repeating the same face solve with fixed known populations and fixed
targets returns the same result. Stress-only iteration cannot remove the
velocity mismatch. For example, if the measurement and reconstructed
plane coincided, repeatedly blending its latest stress with frozen MD
stress would converge to the MD stress without enforcing velocity.
A coupled iteration would need feedback on a normal velocity or mass
flux residual, plus a traction residual, and an interface scheme with
enough independent controls to act on both. A planar acoustic
characteristic solve is a useful candidate for the common state. It needs
co-located estimates of the outgoing waves and an acoustic impedance on
each side. The present five moving populations cannot prescribe its
normal velocity and stress independently. A half-link flux formulation or
an exchange layer with independent mass and momentum deposition would
have to be derived and tested before changing the coupling model.

A useful next discrimination is a same-frequency periodic DPD sound mode
decay to measure bulk propagation and attenuation, alongside a no-drive
coupled baseline. On the coupled run, separately tally LB population flux
across the shared plane, MD mass and impulse crossing each ROI boundary,
and OBMD sources. Compare the fundamental complex pressure and velocity
on both sides and the cycle-averaged acoustic power
`A_face * Re(p_hat * conjugate(u_hat))/2` for peak phasors. This can
separate reflected power, buffer losses and bulk damping.

### Bulk damping, buffer forcing and fourth moments

For the post-stream case the left common Pxx harmonic of 0.363 divided
by the estimated DPD impedance, 3×11.31 ≈ 33.9, gives a traveling wave
velocity scale of 0.0107 for a localized planar pressure load. The MD
wavelength is about 26.4, comparable with OBMD's 21-unit force support.
For uniform buffer occupancy, the modulus of the spatial Fourier
transform of the normalized OBMD weight at this wavenumber is 0.365.
Applying it to the localized estimate gives a scale of 0.0039, near
the measured first MD bin amplitude 0.00287. The actual force density,
reflected waves, particle impulse compensation and pressure phase can
change this estimate. It supports testing the buffer's transfer function
separately by prescribing the recorded common stress in an OBMD-only
simulation.

The bridge's mixed fourth moments use Gaussian closure with converted
MD density. At rest with common isotropic stress P, it gives
Qxxyy = Qxxzz = P²/rho_MD_LBU. A D3Q19 equilibrium instead has
Qxxyy = Qxxzz = rho_LB/9 and P = rho_LB/3. Their ratio is
rho_LB/rho_MD_LBU, so matching the mean pressure with unequal mapped
densities can impose spurious kinetic moments. As a scale estimate, the
earlier medium-box values rho_LB≈1.11 and rho_MD≈3.122 imply a 6.7%
difference. At fixed Pxx the fourth targets redistribute populations
without providing independent mass or velocity control. This closure
is also approximate in transverse flow because D3Q19 omits directions
with all three velocity components nonzero. No independent transmission
error has been attributed to the fourth closure.

A cell's raw Pxx includes contributions from distributions in both
directions and is sampled at one instant. The momentum flux through a
discrete streaming link uses the two populations that actually cross
that link at the streaming phase. The equal cell stress targets therefore
do not provide a discrete pairwise impulse balance. This distinction
matters especially here, where the lattice is also evolved inside the MD
span. Include that stream/reconstruction split explicitly in any discrete
conservation audit.

The generated matrix gives determinant −4 on both orientations with
the kernel's population ordering. The closed form agrees with a
direct numerical solve within 5.6e−17 across 1,000 perturbations per
orientation. In force-free lattice units, holding known populations
fixed, a prescribed normal velocity u* requires
`delta(Pxx) = (rho_old*u* − jx_old)/(s − u*)`. It therefore fixes
the available normal stress change. Independent prescription of a
different Pxx would be incompatible with the unchanged known PDFs.

A longer independent check uses job 5452449 (A=0.20, f32, 100,000 EQ
steps). In the first five nonoverlapping 32-cycle windows after
discarding six cycles, the left LB face fundamental amplitude spans
0.0443–0.0463 and the MD x=31 bin spans 0.00127–0.00406 in MD units.
After subtracting means, the quarter cycle gaps range from −0.0495
to −0.0398 at phase 0.25 and +0.0400 to +0.0451 at 0.75. The means
vary substantially between windows. This reproduces the oscillatory
mismatch after a longer EQ and sampling interval, while the size of
the mean flow remains time dependent.

For small waves about a common static reference, a one-dimensional
characteristic solve uses p* + Z_L u* = p_L + Z_L u_L and
p* − Z_R u* = p_R − Z_R u_R, with consistently oriented velocity and
Z_i = rho_i c_i. These equations preserve the outgoing acoustic
information and yield a common normal traction and normal velocity.
They should use pressure perturbations about the matched reference and
states extrapolated to the same plane. For the current fixed open
control planes, the discrete transport must also account for density
and any mass storage assigned to the buffer. These relations suggest a
physical residual for a future predictor/corrector. If iterating,
iterate the same physical time interval from saved states or solve
for the interface state with a response model. Repeatedly advancing
the fluids while updating the target would change the physical time.

The periodic Müller–Plathe measurement at the production gamma gives
nu_MD≈1.81, below the configured LB shear viscosity 2.28 mapped to MD
units. In weakly damped isothermal acoustics, its shear contribution
to the spatial attenuation coefficient is (2/3)*nu_MD*omega²/c³.
At f=0.42913 and c≈11.31, this is about 0.0061 per MD length. Shear
damping by itself gives about 0.54 amplitude retention over the
100-unit ROI and 0.99 over the 1.5-unit bin separation. Bulk viscosity
and frequency-dependent attenuation remain to be measured. The
abrupt reduction in the observed profiles is consistent with an
interface or buffer response, while bulk damping can affect the
downstream profile.

There is also a stress time-centering issue to check before adjusting the
blend. The bridge pressure getter scales off-diagonal entries by
nu/(nu+1/6)≈0.499 at nu=0.166, whereas the coupling samples the raw second
moments. For an unforced relaxation mode with relaxation rate omega_r,
averaging its pre- and postcollision nonequilibrium moments gives
(1 − omega_r/2) times the precollision nonequilibrium moment. A correction
derived this way must preserve the equilibrium pressure and advective
flux and distinguish the trace and deviatoric modes. Applying the getter's
off-diagonal factor to the entire tensor would also rescale the reference
pressure. A streaming-link impulse diagnostic avoids inferring that flux
from the getter or from a single cell moment.

## Experimental characteristic interface

The opt-in MULTIXSCALE_ACOUSTIC_C_MD_LBU setting supplies a positive
MD sound speed in lattice units. During US, with POST_STREAM enabled,
the bridge samples plane density and normal momentum in addition to
the six stresses. It uses the left-going and right-going acoustic
characteristics from the appropriate fluid on each face to calculate
a common Pxx and normal velocity. OBMD receives that Pxx through its
existing traction handoff. The other coupled stresses use the
arithmetic blend. Unforced EQ uses the original post-stream path to
allow like-for-like acoustic comparisons.

The five-population reconstruction still runs unmodified. A separate
host correction transfers half the desired momentum change from the
west axial population to the east axial population. The D3Q19 matrix
confirms that this changes jx while leaving density and the five
prescribed moments unchanged. Both the incoming and outgoing axial
populations are affected. Populations are checked for positivity and
the maximum achieved normal velocity residual is logged. The actual
LB and MD normal stress samples are available in the new bridge
diagnostic because the old diagnostic inferred the LB value from
the equal-weight blend.

This is a prototype for small-amplitude acoustic tests. It uses the
DPD EOS sound speed estimate, pressure samples displaced from the
interface, and a linear acoustic interpretation of raw Pxx. It
does not deposit an equal and opposite MD impulse for the added
odd LB moment or match particle mass exchange to the streaming flux.
The new boundary condition sets the LB face velocity to the common
state. The particle velocity responds to the shared traction through
the existing buffer dynamics. A physically conservative implementation
still needs paired link flux and particle transfers.

Build 5454250 and small-box run 5454251 use
`scaling_mar2026/tests/us_acoustic_interface_20261118`. The run keeps
the 64-rank, 16,000-step EQ preparation of the previous comparison,
then uses A=0.10, a period of 32 LB updates, and eight cycles.

Build 5454250 and job 5454251 completed with exit code 0. The
characteristic run used the verified frozen executable and matched
the reference mass at the drive switch. The 512 driven face updates
had a minimum PDF of 0.02237 and maximum normal velocity residual of
6.25e−17 in lattice units. The maximum five-moment reconstruction
residual was 1.11e−16. Over the same four retained cycles in both runs,
the median MD drive harmonic increased from 0.00682 to 0.01538 in
MD velocity units. The adjacent-bin harmonic mismatch decreased
from 0.0387 to 0.0357 on the left and 0.0231 to 0.0131 on the right.
The driven left reservoir amplitude decreased from 0.0790 to 0.0546.
The right reservoir amplitude decreased from 0.0441 to 0.0256.
The result shows a stronger MD response in this window. The face
profile still has a velocity mismatch, and the short windows are
sensitive to transients. In particular, the new case's first two
retained cycles alone yield a much larger median MD harmonic of 0.090.
The active LB reservoir mass changes by +1.38% from drive switch to
end, versus −2.49% in the reference. This is not a conservation check.

The experiment remains opt-in. The wave plot and matched window
summary are in the experiment directory. A no-drive interface switch
control and resolved flux/impulse balance are needed to distinguish
transmitted acoustic power from a transient caused by switching the
interface model.

## Proposed low-reflection right outlet for planar ultrasound

The US branch currently streams, applies the stationary reconstruction
and zeroes the wall velocity cache at both ends, then drives xmin.
At xmax a rigid wall has unit ideal pressure reflection coefficient.
A separate right outlet in the bridge should replace both right-wall
operations. After streaming, retain all 14 known PDFs and update the
five incoming directions with cx=-1. Refresh the velocity cache from
the resulting PDFs and force. Keep the rigid termination selectable
for standing-wave validation.

For small planar disturbances about a quiescent LB state with density
rho0, the incoming characteristic p'−rho0*cs*u' vanishes at a matched
right outlet. In lattice units p'=cs²*(rho−rho0), cs=1/sqrt(3), and
rho0*u'≈jx. Write Kρ and Kj for the mass and x momentum of the 14 known
populations, and B for the sum of the five incoming ones. Then
rho=Kρ+B and jx=Kj−B, so B=[Kj−cs*(Kρ−rho0)]/(1+cs). This directly
sets one independent scalar constraint. At rest it gives B=rho0/6.
The formula assumes zero forcing and negligible mean flow. Select
rho0 from the prepared right reservoir and monitor its mean pressure.

A first kinetic closure is to extrapolate incoming nonequilibrium
populations from the neighboring interior plane, add the equilibrium
at the inferred boundary state, then distribute the sum correction
among the five in proportion to stencil weights. The correction's
sum fixes B and its transverse first moments vanish. Test positivity,
global mass including the outlet flux, and reflection in a homogeneous
LB tube. Use complex incident and reflected amplitudes in that tube,
with viscous propagation calibrated if necessary. Compare at the same
reference plane with the rigid outlet and at the f32 drive frequency.
The current analytical plotting reference assumes a rigid end and
must use a matched impedance termination for an outlet comparison.
This is an untested discrete proposal for normal incidence. See
[Izquierdo and Fueyo](https://doi.org/10.1103/PhysRevE.78.046707).

## Second order face closure, 2026-11-19

Krastins et al., Table 2, groups moments by their coefficients on the
five unknown D3Q19 face populations. Map the paper to the code by the
velocity monomials, since PDF numbering and face names differ. The paper's
outer west face has incoming c_x=+1. The bridge calls the left internal
face West and replaces c_x=−1 populations entering the left LB reservoir
from the MD side. The right internal face replaces c_x=+1. The transverse
even moments have the same coefficient identities on both faces.

The legacy set Πxx, Πxy, Πxz, Sxxyy, Sxxzz is independent. At rest with
matched MD and LB pressure but different mapped densities, its Gaussian
fourth moment target P²/ρ_MD need not equal the D3Q19 value ρ_LB/9.
For ρ_LB=1.11 and ρ_MD=3.122/3 in lattice units, the values are about
0.13155 and 0.12333. The closure can force a population redistribution
at an otherwise consistent LB equilibrium.

The opt-in `MULTIXSCALE_SECOND_ORDER_FACE` path selects Πxx, Πxy, Πxz,
Πyy, and Πzz. The first three carry the shared traction as before. The
last two are the arithmetic mean of MD and LB transverse diagonal flux
components. This adapts Reis's moment choice to a traction interface.
His velocity and pressure conditions use different constraints and
would not preserve all three prescribed traction components. Density and
normal momentum share the Πxx class. Tangential momentum components share
the Πxy and Πxz classes, so selecting them in addition would overconstrain
the five incoming PDFs.

The bridge runs its existing forward moment transform at each applied node
and supplies Sxxyy* = Πyy* − (Πyy−Sxxyy)_before, similarly in z.
The subtracted quantity uses only c_x=0 populations and is unchanged by
the reconstruction. This uses the existing kernel without editing it.
Face diagnostics check the achieved lower-order targets when enabled. A
standalone D3Q19 matrix calculation using 1,000 positive population sets
per orientation found full rank and maximum residual 2.22e−16 for each
orientation. The reconstruction still couples mass and normal momentum
edits, so the separate control-volume conservation audit remains needed.

Build 5457852 and dependent 40×10×10 smoke 5457853 use the dedicated
`tests/reis_second_order_face_20261119` case. The smoke reuses the
equilibrated seed and settings from control 5457813.

Both jobs completed with exit code 0 and the smoke manifest matches the
rebuilt bridge and executable. In the 40×10×10 comparison, the maximum
moment residual was 1.11e−16 for both closures. The minimum face
population rose from 0.01215 to 0.01881. Reservoir mass drift from the
US switch to the endpoint changed from −23.91% to −12.70%. The
eight-cycle adjacent-bin fundamental velocity differences, left/right
in MD units, changed from 0.0631/0.0587 to 0.0769/0.0602. Sampling
variation across the four-cycle blocks remains large. This run verifies
the constraints and numerical feasibility. It does not establish improved
transmission or conservation, so the new closure remains opt-in.

## Legacy profile comparison and normal velocity relaxation

The scripts in `scaling_mar2026/legacy_analysis/` use nmd=28,
24 LB updates per period, and phase zero at MD step 28 for their original
runs. Their stride and phase-origin logic agrees with the current
plotter once the actual drive start and period are supplied. The two
velocity unit conventions are equivalent: legacy converts MD velocity
to LB units, and the current plotter converts LB to MD units. Legacy
velocity displays the full MD span including both overlap buffers,
omits the imposed piston node, and averages raw velocity independently
at each selected phase. The current plot uses matched whole cycles,
subtracts the local cycle mean, and shows MD inside the ROI. Legacy
density uses the ROI and plots relative density perturbation about
each bin's own mean. That normalization does not show mean density
or absolute mass drift.

In the completed nmd20 follow-up, the same 128 retained cycles were
used to regenerate both views. At phases 0.25 and 0.75 the nearest
left-bin oscillatory differences (LB minus MD) were −0.03442 and
+0.03596 MD velocity units. Simple two- and three-bin extrapolations
to the same face location give −0.03578/−0.03695 and
+0.03924/+0.03744. These are estimates sensitive to the local model,
but the sign reversal and magnitude survive the change of sampling
coordinate. At the right face the raw adjacent-bin values are about
−0.026 at both phases and the oscillatory component is at most 0.005
in these same-coordinate fits. The eight-cycle reduced tests are
noisier. The second-order case gives about −0.086 to −0.096 at phase
0.25 on the left and +0.044 to +0.045 at phase 0.75. The reusable
comparison script and figures are under the test case directories.

A possible research test is symmetric relaxation as an exchange
impulse. For effective adjoining control volumes with masses M_MD and
M_LB and normal velocities extrapolated to the same plane and time,
use theta=1−exp(−dt_LB/tau), and apply
J=theta (u_MD−u_LB)/(1/M_MD+1/M_LB) to LB and −J to MD. The isolated
correction reduces the jump by factor 1−theta and preserves total
momentum. With consistent control volumes, theta=1 equalizes the
two velocities in this idealized correction. It removes relative
kinetic energy, which must be treated as added dissipation and measured
in a wave transmission test. Fitted velocities and actual controlled
means can differ, so a measured response is needed before interpreting
tau as a physical timescale.

The five incoming populations cannot impose both normal traction and
normal momentum independently. A separate LB axial-pair exchange,
as in the existing acoustic option, changes jx while preserving mass
and the even normal moment. If e is transferred from f_W to f_E, then
Delta jx=2e, limited by −f_E < e < f_W. A coupled relaxation would
return the negative of the actual limited impulse to MD at a consistent
time center. The older acoustic option omitted this return and failed
positivity at nmd20 and nmd25. Relaxation alone does not account for
streaming flux, particle transfer, or buffer storage. Those still
belong in the control-volume ledger. The velocity and density of the
two representations should also be checked separately when interpreting
mass flux through the fixed interface.

## Continuum-side normal relaxation following the 2007 flux scheme

Delgado-Buscalioni and De Fabritiis (2007), Sec. III A–C and Eqs. 12,
18–19, advance both fluids with a common oriented momentum flux.
They add a small relaxation in the first continuum cell toward the
MD velocity, with both velocities extrapolated to the interface,
and average over a short window (one exchange interval in their runs).
They explicitly discuss the impact of directly modifying particle
velocities and choose the continuum-side correction. Their MD force
and continuum mass-crossing bookkeeping are separate parts of the
method. See [the paper](https://doi.org/10.1103/PhysRevE.76.036709).

`MULTIXSCALE_BUSCALIONI_NORMAL_RELAXATION` is the test option for this
strategy in our D3Q19 setup. The current MDLBM/OBMD stress exchange
continues to set the traction. At each completed MD step during US,
two half slabs adjacent to each ROI edge accumulate mass and momentum.
One LBM update later, reduce the accumulators and extrapolate their
mass-weighted velocities from the bin centers to the shared plane.
On the continuum side, the reconstructed face plane and the next
reservoir plane provide the extrapolate. There is one continuum
sample per exchange interval. For face-plane velocity U1 and its
reservoir neighbor U2, the face estimate is 1.5 U1 − 0.5 U2.
A relaxation fraction α gives a requested first-plane
velocity change (α/1.5)(U_MD,H − U_LB,H).

The axial population exchange is mass neutral and leaves all six
instantaneous second moments unchanged, including the three prescribed
traction components. LBM receives the positivity-limited correction.
MD receives its original stress force via OBMD, with no extra particle
kick in this mode. Log the added LBM impulse as its own budget term:
instantaneous traction preservation does not mean the next streamed
link flux is unchanged. The signed molecular mass transfer rule and
interval averaging of the stress in the paper are separate from this
test and are not implemented by this velocity option.

The preliminary `MULTIXSCALE_NORMAL_RELAXATION` path has an additional
paired MD reaction and uses the two control-volume means. Its initial
smoke results (5457866–5457868) are excluded: binary hashes show the
incremental rebuild 5457864 reused the initial 5457860 library, and
the logged updates were every MD step. The fixed implementation gates
the callback explicitly by the coupled fix stride. The paper-style
option is tested with rebuild 5457869, followed by control 5457877,
weak α=0.05 5457878 and moderate α=0.20 5457879.

Build 5457869 recompiled both libraries and relinked LAMMPS. All three
simulations reached step 11680 with eight complete matched cycles.
The Slurm scripts exited after an auxiliary plotting import failed.
The plots and checks were regenerated from the saved frames after
repairing the import. Both active cases recorded exactly 768 corrections
(384 LB updates times two faces), and no limiter activations or direct
MD impulses. The maximum reconstructed moment residual before the axial
edit was 1.11e−16 in all cases. The axial populations' contributions to
the prescribed second moments are identical, so the edit preserves them
to roundoff.

| Normal relaxation fraction | Min face PDF before the axial edit | Driven LB reservoir mass change | Median MD drive amplitude |
| --- | ---: | ---: | ---: |
| 0 | 0.01881 | −12.70% | 0.02377 |
| 0.05 | 0.01415 | −29.09% | 0.01178 |
| 0.20 | 0.02058 | −4.12% | 0.01961 |

At fraction 0.20 the extrapolated left oscillatory gaps decrease in
magnitude at both quarter phases. The right driven gap grows at phase
0.75. MD response amplitude decreases, so improved agreement near the
left face does not establish improved transmission. The supplemental LB
impulse over the driven stage is −316.03 and +685.91 MD momentum units
for 0.05 and 0.20 respectively across both faces. Assess this contribution
with the measured streaming and buffer fluxes before scaling up or
promoting the experiment.
