# Coupling source audit, 2026-11-17

## Confirmed configuration and implementation findings

1. Recent dx=1.6 and dx=0.8 screens read equilibrated particles from x=9..151, but define MD bounds 14.4..145.6. There are exactly 33177 initial particles outside those bounds (16567 left,16610 right). OBMD fix_obmd.cpp:829–831 clips them. This is a configuration error and an initial transient, not unexplained nonconservation. New controls use Ny=32, dx=1, x_cont=9, matching the original particles.
2. main parameters.py:137 already puts alpha in nbuf; OBMD fix_obmd.cpp:627–629 applies it again. With alpha=.7, insertion threshold is .49 of homogeneous buffer count. Negative insertion requests do not delete particles (try_inserting around 1101 only acts for positive requests). Thus double alpha suppresses replenishment; whether intended profile needs one or two factors is unvalidated. New single_alpha test removes only the Python factor.
3. Previously corrected bridge isotropic-pressure replacement removed MD pressure feedback. All new tests use the successfully rebuilt correction.
4. MD third/fourth moments computed in fix_wlblmp.cpp are passed to the bridge but only size-checked at LBWalberlaImpl.hpp:1589–1592; their values are unused by the active closures. This is confirmed wasted work, not yet an optimization target.

## Remaining hypotheses and checks

- Bridge interface uses raw pre-collision moments, whereas pressure getters apply off-diagonal relaxation correction nu/(nu+1/6). Need Chapman–Enskog derivation separating advective equilibrium flux from viscous nonequilibrium stress before changing exchange.
- Update order: MDLBM post_force reconstructs first, then integrates LB; active push scheme collides then streams. OBMD pre_exchange obtains the most recently exported targets, so time staggering must be included in impulse balance.
- Face constraint rows are independent; adding arbitrary rho/j targets would overconstrain the five incoming populations. Reconstruction can change local mass through incoming flux; measure global balance over a full update.
- The fourth-moment closure using sampled MD density may produce negative populations. For the OLD isotropic trace-reset path with LB density r and sampled MD density q at zero momentum, incoming axial f=5r/18-2r²/(9q), negative for r/q>1.25 (e.g. r=1.3,q=1 gives -0.014444). This counterexample establishes no unconditional positivity, not that it starts current failures; the corrected blended target requires its own test.
- OBMD force normalization uses matching global/local profiles and conserves the requested force for populated buffers. Left/right normal forces have opposite signs and include deleted-particle momentum compensation. No confirmed area-factor error found.
- Inserted particles have zero velocity (fix_obmd.cpp:1260–1262), needing DPD thermalization. Current no-insertion diagnostics do not implicate that in initial cooling. Per-particle rmass and fix subgroup handling have limitations outside current all/unit-mass setup.

## Sound speed: what the candidate tests

For unit mass, p=nT+A*a*n² and cDPD²=T+2*A*a*n, A=.101*rc^4. Pressure matching makes cLB²=p_ref/n. If p_ref is reset to the same DPD EOS after each a change, cLB²=T+A*a*n; both slopes coincide only for a=0 at positive A,n. Different sound speeds alone do not require a displaced equilibrium pressure intersection.

At fixed p_ref=188.571412857, n=3,T=1,rc=1, cLB=7.92824934. The analytic candidate a=102.074484519802 matches that approximate slope. Its EOS pressure is 95.78570643, so intended normalized LB equilibrium density at that new pressure would be 0.50795455, not one. Keeping the pressure mapping fixed is intentional; this is not simultaneous pressure/sound matching. Actual sound speed and viscosity are unmeasured. Changing a changes the fluid model and transport; main is untouched.

## Submitted controls

All 16 ranks, correct original geometry, same binary: baseline job 5447601; single_alpha job 5447604; sound_candidate job 5447603. Baseline and single_alpha run 5000 steps; candidate re-equilibrates periodically for 50000 steps before its 5000-step coupled screen. Re-equilibration pressure/temperature and drift must be checked before interpreting the coupled candidate. Case README records modifications. Scaling remains gated.

Sound candidate first attempt 5447603 failed before trajectory generation: Pair Coeffs in data requires pair_style before read_data. Corrected ordering; logs preserved in sound_candidate/failed_5447603/. Replacement job 5447606 submitted; baseline5447601 and single_alpha5447604 were running.

## Independent agent review and matched control outcomes

Baseline5447601 and single_alpha5447604 completed5000 steps. Baseline final global/ROI T1.030711/1.010854, ROI density3.109199, left/right LB means1.084778/1.076619. Single-alpha T1.275618/1.013414, ROI3.223457, LB1.171730/1.168373. Removing duplicate alpha increases compression/heating; not validated for promotion. Raw summary: tests/source_audit_sound_20261117/matched_control_summary.json.

Three independent read-only reviews verified MD stress volume/sign/unit conversion, virial scheduling, correct boundary propagation directions and force normalization for unit-mass/all particles. No new confirmed EQ-causal source fix found. LB raw nonequilibrium moments versus physical stress getter correction needs derivation/shear validation; half-step MD stress timing and instantaneous temporal sampling need diagnostics. West/East reconstruct incoming populations toward reservoirs; interior MD_middle streaming alone is not a shielding error.

New opt-in diagnostics in nonprotected LBWalberlaImpl.hpp wrap reconstruction and forward-transform achieved moments: count,mass before/after,minimum PDF,max residual for rows4/7/8/16/17,MD density,target normal stress. MDLBM logs whole-grid and reservoir lattice mass. They do not clip PDFs, constrain density, or change targets; forward transform reuses scratch moments after reconstruction. Enabled by LB_COUPLING_DIAGNOSTICS. New cases under tests/reconstruction_diagnostics_20261117: init,200-step on/off instrumentation controls,5000-step coupled and fixed-pressure nocoup. Rebuild/relink and checks pending. Source edits do not overwrite active executable; compile-only object target used while sound candidate remains active.
