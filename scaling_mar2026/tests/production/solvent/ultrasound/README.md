# Production solvent ultrasound

Job 5481018 ran 3,840 MD steps at rest followed by 18 driven cycles of 1,280 MD steps each. The period comprises 128 LBM updates. The first six driven cycles are discarded. The velocity figure overlays four piston phases. The figure and GIF both average cycles 7–18 and label the two LBM regions and the MD core. The previous run 5478145 is archived. The equilibrated coordinates and both MD and LBM velocity profile files match the previous run byte for byte.

Normalized piston phase is `φ/(2π) = n/128` within each cycle. The piston clock starts at zero on the first driven LB update. Phase 0.25 is π/2 radians and the positive velocity peak. Phase 0.5 is π radians. Phase 1 is 2π radians, a full cycle, and wraps to phase 0. The plotting notebook checks the sampled piston velocity against the expected sinusoid before generating the phase averages.

The published figures and GIF show axial velocity only. Pressure and density diagnostics remain in the simulation outputs. [Phase profiles](figures/solvent_ultrasound_velocity_phases.png) · [Animation](figures/solvent_ultrasound.gif) · [Inlet velocity comparison](figures/solvent_inlet_ab.png)

From the parent solvent directory, reproduce the run with `sbatch --array=2 run.sbatch` and regenerate the figures with `python3 render.py ultrasound` after loading the project Python modules. The historical inset velocity comparison can be regenerated here with `python3 analyze_inlet.py legacy_simulations/legacy-inlet-5478145 legacy_simulations/onsite-inlet-5478145`.

The [instantaneous velocity GIF](figures/solvent_ultrasound_snapshots.gif) shows individual profiles from cycle 18. It uses the same 32 phases, axis limits, region labels and colors as the phase-averaged GIF.
