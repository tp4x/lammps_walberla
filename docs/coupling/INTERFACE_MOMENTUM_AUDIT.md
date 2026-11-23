# Interface momentum and outer walls, 2026-11-19

## Outer x boundaries

Both `wlblmp` and `wlblmp/nocoup` advance the same CPU double precision
LB integrator. The lattice is nonperiodic in x and periodic in y and z.
Each update collides, communicates the PDFs used by streaming, streams, and
then applies the outer walls. They are on the first and last lattice
nodes, reported at xlo+dx/2 and xhi−dx/2 in the profile. The wall node
separation is (Nx−1)dx.

| Mode | Left outer wall | Right outer wall |
| --- | --- | --- |
| EQ | Stationary no slip | Stationary no slip |
| Ultrasound | Prescribed sinusoidal x velocity, zero transverse velocity | Stationary no slip, reflecting termination |
| Shear | Zero normal velocity, y velocity −U | Zero normal velocity, y velocity +U |

The wall kernel solves five incoming PDFs while preserving the other
fourteen. For the unforced case it sets jx=jz=0, jy=ρUy,
Πyy=ρ(1/3+Uy²), and Πzz=ρ/3. Density follows from zero normal
velocity, so pressure is free to respond. See
[wall equations](../../lammps/src/walberla_bridge/src/lattice_boltzmann/generated_kernels/MovingWallVelocityBCSweepDoublePrecision.cpp#L22)
and [integration](../../lammps/src/walberla_bridge/src/lattice_boltzmann/LBWalberlaImpl.hpp#L715).
Compare [Krastins et al. (2020)](https://doi.org/10.1002/fld.4856)
for the on-grid D3Q19 velocity and pressure closures.

In ultrasound the code runs the stationary reconstruction on both
sides, then uses `set_node_velocity` on the left to replace all 19
populations with equilibrium at the density from the stationary wall
and prescribed velocity (with the usual half-force correction).
This erases the outgoing nonequilibrium information even at zero drive
phase. The profile reports the prescribed velocity cache on that plane.
The geometry is fixed and the right end has no outlet or absorber.
`MULTIXSCALE_POST_STREAM` changes when the internal faces are reconstructed
relative to integration. The outer wall code is the same in both orders.

Let A be the sum of known PDFs with x velocity pointing out of the
domain, C the sum of those with zero x velocity, B the sum of incoming
PDFs, and s the inward direction sign (+1 at xmin, −1 at xmax). At a true
on-grid velocity closure that preserves the known PDFs,
ρ=A+B+C and ρUx=s(B−A), hence ρ=(2A+C)/(1−s Ux).
The current US reset uses ρ=2A+C and achieves the target velocity by
changing known PDFs too. Its density and outgoing populations therefore
differ from the prescribed-velocity incoming-only closure. Its mass
and wave response should be calibrated in an uncoupled LBM tube before
assigning any measured mismatch to the internal faces.

In a force-free homogeneous LBM tube, sum the two outer planes with
half weights and all interior planes with full weights. The stationary
closure balances this inventory exactly in EQ and shear. For the current
US driver the change per update is half the previous wall-plane sum of
ρUx in lattice units. The other half is absent because the new wall
density is reconstructed with Ux=0 before the reset. An incoming-only
on-grid velocity closure would instead give the average of the old and
new wall fluxes. This distinction does not require assigning a physical
moving-wall volume to the fixed-grid drive.

## Internal interface and OBMD impulse

- [MDLBM sampling](../../lammps/src/MDLBM/fix_wlblmp.cpp#L866) averages
  negative per-atom stress in each two-cell MD sampling slab with
  `stress/atom NULL`. This contains laboratory-frame kinetic flux and
  virial, so an additional ρuu term here would double count advection.
  The conversion for momentum flux is (ρLB,ref/ρMD,ref)(dtLB/dx)².
  The bridge uses the raw LB second moment sampled one lattice plane
  toward the reservoir. This cell moment and an interval-integrated
  streaming-link flux are different observables.
- [OBMD](../../lammps/src/OBMD/fix_obmd.cpp#L610) reads the last target
  in pre_exchange and applies pressure-tensor traction +AΠ_xi to the left
  MD buffer and −AΠ_xi to the right. It also redistributes the momentum
  of deleted particles, using the signed deleted momentum divided by
  dtMD, to compensate for deletion on the MD side. Insertion is controlled
  by buffer occupancy and creates zero-velocity beads in the current
  path. The printed stress and deletion impulses are requested loads.
  The force can be skipped when a buffer has zero weight. In the current
  input OBMD precedes MDLBM in post_force and receives a held target;
  on the MD step when MDLBM updates, OBMD has already read the previous
  target. This is an explicit timing offset to include in a flux balance.
- [Bridge targets](../../lammps/src/walberla_bridge/src/lattice_boltzmann/LBWalberlaImpl.hpp#L1810)
  impose three components Πxx, Πxy, Πxz and two mixed fourth moments.
  The five altered PDFs have the same cx=s, with s=+1 at the left
  internal face and s=−1 at the right. These are arrivals from the reservoirs
  into the reconstruction layers.
  For the plain closure, the instantaneous edit therefore has
  Δρ=ΔΠxx, Δjx=sΔρ, Δjy=sΔΠxy and Δjz=sΔΠxz in lattice units.
  There is no separate normal-velocity or mass constraint. The
  characteristic option changes an additional pair of PDFs to impose
  normal velocity, so its momentum change must also be counted.
  Neither path passes an equal-and-opposite measured update impulse or
  a corresponding mass transfer to OBMD. This is a missing discrete
  conservation mechanism. A shared target and a small reconstruction
  residual alone do not imply that a particular run has a large net
  momentum error.

For job 5457814, the first 1,000 driven post-stream updates (steps
40020–60000) give cumulative PDF replacement mass changes of +9143.63
left and +9952.91 right in lattice mass units. These are immediate
before/after edits, not net fluxes across a physical control surface.
The implied sum of the associated signed normal momentum edits is
−809.28 in lattice momentum units. The full lattice storage rises by
19214.74 over the same window. Reservoir storage rises by 6698.30.
The full lattice evolves through the MD span as well and must not be
added directly to physical MD inventory.

The next diagnostic is a per-face ledger with physical control volumes:
integrate actual outgoing/incoming LB momentum across links, record the
PDF rewrite as its own term, and record the actual MD force impulse
and signed particle insertion/deletion and plane-crossing fluxes.
Account for storage in the buffer and the external wall impulse.
Use consistent units and the same interval endpoints on both sides.
Separate this from a homogeneous LB-only wall calibration with the
same drive, checking mass and reflected-wave phase.

## Candidate nonreflecting right outlet

Ultrasound currently reconstructs a stationary wall at both ends after
streaming, then drives the left plane. The right end therefore reflects.
An opt-in right characteristic outlet can replace the right stationary
wall operation in the bridge. Keep the 14 known D3Q19 populations and use
the incoming acoustic characteristic to constrain the five arrivals.

At low Mach number and zero mean flow, impose
`p' − rho0 cs ux' = 0` with `cs=1/sqrt(3)` in lattice units. For the
right x face, let K be the sum of the known populations, Q the sum of
the outgoing cx=+1 populations, and S the sum of the five cx=−1 arrivals.
Then rho=K+S and jx=Q−S, giving
`S = (Q + cs*(rho0−K))/(1+cs)` in the force-free case. A forced
implementation must include the half-force momentum correction. Close
the other four degrees of freedom using transverse momentum and stress,
and refresh the right velocity cache from the final PDFs.

Validate on a pure-LBM planar pulse with the stationary wall as control.
At the drive frequency compare the magnitude ratio of incoming
`p'−rho0 cs ux'` to outgoing `p'+rho0 cs ux'` signals at interior probes,
with a provisional target below 0.1. Check rest equilibrium, positive
populations, mean density and outlet mass flux before coupled validation.
A damping layer needs adequate length and a graded onset. The present
short right reservoir favors trying the characteristic outlet first.

Primary references: [Izquierdo and Fueyo](https://doi.org/10.1103/PhysRevE.78.046707)
and [Wissocq et al.](https://doi.org/10.1016/j.jcp.2016.11.037). The local
formula above is the proposed planar linear prototype.

### Extrapolation outlet prototype

The CPU bridge now accepts `MULTIXSCALE_RIGHT_EXTRAPOLATION_OUTFLOW=1`.
During US, it applies lbmpy's ExtrapolationOutflow recurrence to the
five incoming links per right-plane cell. It samples the post-collision
PDF at that link's tangential source on the last fluid plane after the
streaming halo exchange. In lattice units the new ghost value is
`cs*previous_fluid+(1-cs)*previous_ghost` with `cs=1/sqrt(3)`. Both
history values start at the local post-collision PDF on the first
driven update. The existing pull gather streams the resulting PDFs and
updates the velocity cache. The right wall reconstruction and cache
override are skipped in this mode. The implementation uses the
published lbmpy rule in the host bridge.

[lbmpy ExtrapolationOutflow documentation](https://cs10.gp.rrze.fau.de/pycodegen/lbmpy/sphinx/boundary_conditions.html)

### Linear CBC/LODI outlet prototype

`MULTIXSCALE_RIGHT_CHARACTERISTIC_OUTFLOW=1` enables the US-only
characteristic projection about rest. The extrapolation outlet supplies
the five incoming populations as a provisional kinetic closure. After
streaming, the bridge rescales those five populations by a common factor
to impose the incoming acoustic invariant with the configured reference
density. The fourteen other populations are preserved, and the right
plane's velocity cache is updated using the same force convention as
streaming. The scheme is the integrated planar linear LODI condition for
a fixed incoming invariant. It omits the nonlinear, transverse-gradient
and pressure relaxation terms of more general CBC formulations.

The comparison uses dx=1, the original 28-update drive period and the same
interior reflection probes as the extrapolation test. See
[Wissocq et al.](https://arxiv.org/abs/1701.07734) for the general LODI and
regularized LBM treatments.

### Phase-resolved outermost LBM points at the MD interfaces

In the wide dx=1 outlet case the left and right physical interfaces
lie at x=7 and x=33. The MD momentum flux is sampled in x=[7,9) and
[31,33) using the kinetic and virial stress/atom sum over the full
cross section, divided by slab volume with the pressure-tensor sign.
The LBM raw PDF second moment is averaged over the full planes with
centers x=5.5 and x=34.5. The bridge applies the half-MD, half-LBM
targets at x=6.5 and x=33.5 after streaming. OBMD uses the returned
traction in its respective buffer. Stress sampling is once per LB
update and has no temporal phase averaging.

The final paired axial impulse changes only the reconstructed LBM
plane on each side. For gain 1.25, using the 24 retained cycles and the
same interpolation as the phase figure, the right face velocity kicks
at phases 0.1, 0.6 and 0.7 are +0.04331, −0.04117 and −0.02749 MD
velocity units after subtracting the cycle mean. The plotted three-point
curvatures `u_near − 2*u_next + u_third` are +0.02405, −0.02700 and
−0.02124. Subtracting the applied impulse per LBM plane mass gives the
pre-kick curvatures −0.01925, +0.01416 and +0.00626. The final velocity
correction therefore reverses the curvature at these phases. In the
gain-1.25 left profile at phase 0.7 the kick is about +0.00007 and the
pre-kick curvature remains −0.00730. The pre-kick estimate includes
both the current traction solve and the effects of previous updates.
This audit isolates the immediate velocity kick but does not isolate
the effect of changing the stress averaging rule.

### Tapered paired face relaxation

The opt-in `MULTIXSCALE_TAPERED_FACE_RELAXATION=1` distributes the
axial velocity impulse over the first three lattice planes on each
reservoir side. A common velocity amplitude A is multiplied by weights
w=(1,2/3,1/3). This gives zero added second difference on the first
three planes. Because the face estimator is the original two-point
extrapolation, its LBM change is (1.5w0−0.5w1)A=7A/6. The total
lattice impulse is A times the weighted sum of plane masses. MD
receives its opposite uniformly across the sampling slab. The solver
uses these responses to set A and applies one global limiter to
preserve the taper if donor populations are near their lower bound.
The individual opposite axial PDF exchanges preserve mass and the
raw second moment tensor on every corrected cell.

The traction prescription remains the arithmetic average of MD and
LBM stresses. The new comparison is an isolated change to velocity
feedback on the Sommerfeld-type outlet case.

The use of velocity relaxation near an interface follows the general
particle–continuum approach of [Delgado-Buscalioni and De Fabritiis
(2007)](https://doi.org/10.1103/PhysRevE.76.036709). Distributing the
reaction over multiple LB nodes also has precedent in interpolated
particle–LB friction coupling, for example [Tretyakov and
Dünweg](https://arxiv.org/abs/1610.02733). Those methods apply different
coupling operators. The three-plane linear weights, extrapolated face
constraint and stress-preserving axial PDF exchange are the specific
discretization implemented here.

### Acoustic speeds and separate pressure references

Under the current absolute-pressure conversion, the reference LBM
pressure in MD units is rho_ref*c_LB². The measured periodic DPD
pressure 188.34178 at rho_ref=4 therefore fixes c_LB=6.86188.
The DPD isothermal EOS estimate gives c_MD=9.75286. At the drive
frequency, the corresponding pure LBM profile fit gives phase
speed about 7.04. A damped two-wave fit of the first harmonic in the
inner 18–20 MD bins gives 11.55–11.65 in the original coupled outlet
case and 11.63 in the taper case. The relative fit residual in those
windows is 0.45–0.67%. These are apparent coupled phase speeds, not
an independent homogeneous DPD measurement.

A sound-speed-matched mapping can set the physical LB step from the
measured homogeneous DPD phase speed, then map diagonal perturbations
relative to the two equilibrium pressures. Use
`Pi_LB = p_LB,0 I + S*(Pi_MD - p_MD,0 I)`, with
`p_LB,0=rho_LB,ref/3`, and invert this map before passing the shared
traction to OBMD. The pressure offset must also be applied consistently
to initial traction and pressure diagnostics. Off-diagonal fluxes only
use the unit factor S. This would preserve the DPD force parameters
and the reference pressure in the MD fluid while independently setting
the LBM pressure slope. It is a proposed mapping and needs equilibrium
and acoustic validation.

### Paired tangential velocity relaxation for shear

At each face, extrapolate mass-weighted MD and LB tangential velocities
to the same physical x coordinate using bins on their respective sides.
The implementation uses a shear-only gain g and one LB plane. If the
impulse J goes to LB and −J goes to MD, a two-bin linear extrapolation
has response 1.5 J / M_LB on the LB side when only the nearest plane
receives the kick. Both MD bins receive the same velocity increment
−J / M_MD. Use J = g (u_MD,face − u_LB,face) /
(1.5 / M_LB + 1 / M_MD), component by component, in common units.
Share the actual applied impulse with MD after any positivity limit.
A taper can be added using the corresponding weighted response.

Apply the LB correction after the existing traction reconstruction.
Opposite increments to the +y and −y axial populations shift y momentum.
The ±z pair gives the same construction for z. Each exchange preserves
density, normal momentum and every raw second moment. In particular,
the axial populations have c_x=0, so this correction leaves the
reconstructed x-link populations and their immediate traction alone.
The viscous part obtained by subtracting the advective flux need not be
unchanged when u_x is nonzero. Subsequent streaming can change traction.

The velocity relaxation of Delgado-Buscalioni and De Fabritiis (2007),
section III.C, guides the use of a local velocity mismatch alongside
flux coupling. The equal and opposite two-domain impulse above is a
proposed adaptation for this code. First compare a zero-drive case and
a weak wall-driven case with relaxation off and on. Measure same-face
slip, actual tangential impulse and traction on both sides, including
OBMD buffer storage and particle exchange. In a steady Couette state
the total shear flux must be consistent through the two interfaces and
the bulk. Quantify the relaxation contribution before using the run to
fit viscosity. The previously observed pressure and mass drift remain
separate validation criteria.

Enable the correction with `MULTIXSCALE_TANGENTIAL_RELAXATION` in [0,1]
and `MULTIXSCALE_POST_STREAM=1`. The default gain is zero. The
`MD_LB_TangentialRelaxation.out` diagnostic reports the requested and
applied LB impulse and the actual MD impulse in MD units, indexed by
coupling step, face and velocity component (1 for y, 2 for z).
The implementation reuses the axis-parameterized host face update.

### Shear traction handoff in job 5462354

Bridge moment 7 is the LB raw xy moment. The bridge averages it with
the mapped MD slab pressure tensor xy component, returns the average
in slot 3 and reconstructs the face with that same target.
FixWLBLMP converts slot 3 back to MD units. OBMD extracts it in
pre_exchange and post_force distributes +A Pxy on the left buffer
and −A Pxy on the right. The force numerator and denominator use
the same region and particle masses. These orientations are consistent
with a positive x flux of y momentum and the left wall driving +y.
For the tested atomic input, there is no missing slot or sign reversal.

For steps above 2,000 through 4,000, means of the 100-step logged
left/right shared Pxy were 0.280/0.339 (control) and 0.196/0.216
(gain 0.2). The corresponding central MD velocity gradients from
linear fits over x=9.5–30.5 were +0.000222 and +0.000113 in MD units,
against nominal wall rate −0.005. The OBMD cumulative stress impulse
at step 4,000 was +3349/−3726 (control) and +2390/−2443 (gain 0.2).
The ledger integrates the prescribed stress loading and cannot
measure transport across the buffer–ROI cut. The earlier conclusion
that relaxation improves face slip does not establish shear in the core.

The saved diagnostics lack independent LB and MD Pxy at each update.
A raw post-stream second moment is used as though it were the
discrete link flux. Matching this moment does not establish equality
of the actual tangential flux through the two faces and into the MD ROI.
Resolve this by logging signed LB link impulse, both source stresses,
and MD ROI flux (particle crossings and interaction forces across the
cut), with buffer momentum storage and insertion/deletion accounted
for. A steady fit also requires a stable pressure and density state.

### Stronger shear and OBMD force audit

Job 5462367 used the frozen build 5462347 at nominal shear rate −0.020,
with walls +0.390 and −0.390, for 8,000 MD steps per gain. Over steps
4,000–8,000 the core gradient was −0.000127 at gain 0 and −0.001944 at
gain 0.2. The logged shared left/right Pxy averaged 0.876/0.914 and
0.745/0.755. At gain 0.2 the oriented mean y relaxation impulse per
area per LB interval was +0.00219/+0.00039. Its mean absolute value
was 0.048 on either face. The correction fluctuates but contributes
little mean traction in this case. At step 8,000 the control had
50,053 particles and ROI pressure 178.51. Gain 0.2 had 46,331 and 147.04.

OBMD loads the full buffer with mass-weighted tangential forces and
normalizes by the sum of the same particle masses. It replenishes
the momentum of exiting particles separately. Inserted particles start
with zero velocity, so addition of mass dilutes local mean velocity
before other impulses. That effect cannot explain the early losses
by itself, since both stronger cases logged zero insertions through
step 5,600. The force targets update through PRE_EXCHANGE. The
8,000-step runs each rebuilt the neighbor lists 8,000 times, so
rebuild scheduling does not explain this result.

Velocity continuity should compare extrapolations at the same face.
In a piecewise linear steady profile, the common shear flux across
an interface is −(u_R − u_L)/(d_L/mu_L + d_R/mu_R), where the samples
are a distance d away from the face and mu is dynamic viscosity.
This gives a common interface velocity and permits distinct gradients.
Any relaxation impulse must be counted in the total momentum budget,
along with the reconstructed LB link transfer and the MD buffer balance.

### Direct OBMD traction read check

Build 5462373 added the opt-in MULTIXSCALE_TRACE_HANDOFF diagnostic
in the publisher and OBMD reader. Job 5462374 completed three
1,000-step, 32-rank tests at nominal shear 0, −0.020 and +0.020.
Each yielded 990 exact matches for all six components against the
last publication strictly before the OBMD read. No component was
zero after the first publication. Tangential traction was initialized
to zero for the first ten reads. Explicit resets to zero in OBMD are
in its uncoupled branch. Late shared Pxy left/right was +0.073/+0.073
at zero drive, +0.530/+0.608 at −0.020, and −0.559/−0.541 at +0.020.
The check validates the scalar handoff under these inputs. It leaves
the physical momentum transfer through the buffer and across lattice
links open. Data and checker in tests/traction_handoff_20261119.

### Reconstructed shear moment and actual buffer force

Build 5462405 extends MULTIXSCALE_TRACE_HANDOFF to record the MD and
LB shear inputs and independently forward-transform the reconstructed
face populations into achieved moments. OBMD sums before/after
differences in the particle force array across ranks for both
tangential traction force components. Job 5462409 ran 1,000 steps
each at rates −0.020 and +0.020 with all velocity relaxation off.
At −0.020, mean late raw LB Pxy, MD Pxy and shared Pxy were
0.6363/0.4244/0.5303 on the left and 0.6905/0.5216/0.6061 on
the right, in MD stress units. Reversing the walls reversed the
signs. The achieved LBM moment mean matched its target to
6.83e−18 in lattice units. The converted published target matched to
1.11e−16 in MD stress units. OBMD read that last publication exactly
and actual traction force increments matched signed area times
that read to 5.75e−12 MD force units. Direct lattice link transfer
and momentum crossing the buffer–ROI cut remain unmeasured.
Outputs are in tests/shear_force_audit_20261119/job-5462409.

### OBMD insertion and deletion bounds in the shear case

The MD domain is [2,38], with ROI [7,33] and insertion buffers [2,7]
and [33,38]. try_inserting uses the requested insertion region's
extents and rechecks every candidate after USHER before atom creation.
try_deleting scans both outer MD bounds (2 and 38, with a 1e−6
tolerance) independently of its region argument. Calls with the left
and right arguments therefore repeat the same scan. Neither call
deletes an atom merely for crossing an ROI boundary.

The occupancy setpoint is independent of those coordinates. The
generator sets nbuf=5,600 after applying alpha=0.7 to the nominal
8,000 atoms per buffer. OBMD uses alpha*nbuf=3,920 and truncates
the requested correction to an integer. try_inserting acts only
when that integer is positive. The 50k control logged zero insertions
and 6,744 outer deletions through step 5,600. At step 47,600 it had
7,683 insertions and 15,478 deletions, exactly accounting for the
49,805 remaining from 57,600. This verifies event accounting and
identifies the low replenishment setpoint. It does not establish
the cause of the outflow or justify a new setpoint on its own.

### Velocity samples used for relaxation

The shear and ultrasound setups examined here place leftMDS at
[7,9) and rightMDS at [31,33), inside the MD ROI [7,33).
The paired corrections use these slabs for all velocity components.
Each slab is split into two bins and the mass-weighted bin means
are extrapolated as 1.5 times the nearest minus 0.5 times the
next. The LB estimate uses its corresponding reservoir-side planes.
The paired reaction is applied to the same MD sampling slabs.
In canonical inputs, derive the slabs from the ROI edges and keep
the sampling gap zero when using the two-bin extrapolation.

### Shear moment convention at lower lattice viscosity

In the 0.065 case the physical kinematic viscosity mapped from LB
is 0.7742 in MD units, versus the independent warm DPD reference
0.86094 ± 0.01316. Late reservoir densities are 3.7617 and 3.7618 in
MD units, for dynamic viscosity 2.912. The MD core density is 3.8817,
so a local MD dynamic viscosity would need calibration at that density.
A simple viscosity mismatch of this size does not account for the
roughly twofold MD/LB slope ratio, and the reference estimate has the
opposite sign for equal physical flux.

There is a separate conversion issue to test. The bridge's pressure
tensor getter uses nu/(nu+1/6) = 1−omega/2 on off-diagonal terms.
The interface bypasses that getter and averages the raw LB xy moment
with the MD momentum flux, then uses the average as an LB raw moment
and an MD mechanical load. For bulk shear the viscous contribution
of the pre-collision nonequilibrium stress carries this factor after
the advective contribution rho*ux*uy has been separated. At nu=0.065
it is 0.2806, not 0.5. This bulk relation alone does not give the
true discrete link flux at a reconstructed interface. A direct
link-impulse check and an inverse map for the LB moment target are
needed before changing the shared-stress convention.

### Streamed shear across the reservoir cuts

The CPU bridge sums the arriving populations immediately after streaming. At a cut between nodes (k-1) and (k), the signed flux of component (a=y,z) is the plane average of `sum(c_a f_i at k for c_x=+1) - sum(c_a f_i at k-1 for c_x=-1)`. MPI sums owned cells across the periodic yz plane. The left cut is at the first reconstructed LB cell and the right cut is at the first right reservoir cell. In the 40-cell test these cuts are x=6 and x=34. The MD ROI faces are x=7 and x=33. Reconstruction edits the nodes on the inner side of the cuts. Its later effect on reservoir momentum crosses the measured links on a subsequent stream.

`MULTIXSCALE_TRACE_STREAMED_FLUX` records signed xy and xz in MD stress units with the contemporaneous raw reconstruction targets. `MULTIXSCALE_STREAMED_SHEAR_TRACTION` sends the measured shear fluxes to OBMD on the next MD interval. It pairs the nominal tangential OBMD impulse with the measured reservoir transfer using the existing opposite face signs. Normal traction, LB reconstruction targets, and the separate velocity relaxation are preserved. Per-face MD ROI flux and the momentum budget of the overlapping cells require separate measurements.

A source check derived each D3Q19 direction from the generated double-precision streaming offsets and compared all six second-moment rows coefficient by coefficient. Rows 4–9 of MomentComputeSweep agree with the direct products (c_alpha c_eta). For xy, both the measurement kernel and reconstruction matrix implement `-f7 + f8 + f9 - f10`. The left coupling plane uses West reconstruction, which overwrites the (c_x>0) populations arriving from the left reservoir, whereas the right uses East, which overwrites (c_x<0) populations arriving from the right reservoir. At either reservoir cut, reconstruction therefore edits the arrivals headed away from the reservoir. It enforces a local raw moment while the outgoing transfer back to the reservoir still depends on subsequent collision and streaming. A common-traction boundary should enforce a constraint on the two half-range contributions to the link impulse, with an explicit choice of which domain owns the reconstruction layer.

### Imposing the shared shear on the reservoir arrivals

The opt-in `MULTIXSCALE_IMPOSE_SHEAR_FLUX` mode keeps the same shared target on the bridge and OBMD sides. The bridge measures the reservoir cut during streaming and sets the shear moment of its incoming half range before the next collision. For component (a) and inward link direction (s=c_x), it increments the two (c_a=pm1) populations by `±s*(target - streamed)/2`. This preserves mass and normal momentum at the edited reservoir node and changes the signed link transfer by exactly the target residual. The bridge updates cached velocity and rejects nonpositive edited PDFs. It computes the reservoir flux using the original outgoing populations plus the measured edit to the arrivals. This excludes subsequent reconstruction edits on the other side of the cut. OBMD applies the shared traction with its existing face-area and sign conversion during the following interval. The overlap reconstruction and the separate velocity relaxation still run. This is a constraint on the reservoir budget, with a separate MD ROI budget still required.

When `MULTIXSCALE_AVERAGE_LINK_SHEAR` is also set, the bridge forms the shared xy and xz targets by averaging the pre-edit streamed flux and the MD sample, both in lattice units. This avoids using the raw shear moment at the same reservoir nodes as the boundary edit. The average is then used in both the moment reconstruction and OBMD.

### Ultrasound Pxx recheck

The forward kernel computes the correct raw second moment, a sum of all ten populations with nonzero x velocity. The normal streamed momentum flux at a reservoir cut instead sums the positive-x arrivals at the right destination and the negative-x arrivals at the left destination. Both enter with positive sign because the flux weights are the squared x velocities. The same local-moment versus link-flux distinction identified for shear therefore applies to the current Pxx handoff. OBMD applies plus area times the published target on the left and minus area times the target on the right, separately from deletion feedback. The exact normal flux discrepancy in the current ultrasound setup has not yet been measured. A normal closure must account for mass as well as momentum because varying the total population in one incoming half range changes both mass and the normal momentum transfer. Resolve equilibrium and drive-frequency contributions separately.

### OBMD deletion impulse in Couette run 5478754

At the outer MD cuts x=7/33, `FixObmdMerged::try_deleting` accumulates the signed particle momentum immediately before removal. Inserted particles start at zero velocity. In `pre_exchange`, the MPI-reduced deletion momentum is divided by the MD time step and added to the buffer force alongside the stress load. `post_force` distributes this force over the surviving buffer particles. The MD ROI cuts lie at x=11/29, and the streamed LB traction in this run is measured at x=10/30.

The deletion compensation is local to MD. Neither the pinned OBMD extract interface nor the current shear handoff exports this impulse to LB. The LBM samples MD stress and velocity, which can respond indirectly to the buffer forcing. Between steps 91,000 and 96,000 in 5478754, the left cumulative deletion impulse changed by (−1897.9, +358.76, −44.54), with zero recorded change on the right. With area 400 this corresponds to requested average force per area (−0.1130, +0.0214, −0.0027) in MD units, prior to integration endpoint corrections. See `OBMD_BufferImpulse.out` in the preserved run.

A whole-MD momentum ledger must include the removed momentum and its force compensation with opposite signs. The existing compensation restores the deleted momentum locally in MD when the force is fully applied. A transfer to LBM would need an accompanying change to the MD compensation and a consistent rule for mass transfer. To distinguish flux and overlap storage, close balances at the outer MD cuts, MD ROI cuts and LB streamed cuts before changing the allocation.
