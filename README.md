# nmd=1, fixed-small-step coupling diagnostic

This short diagnostic used `nmd=1`, fixed `dtMD=0.00364109556`, kBT=0.01, relaxation 0.50 and ultrasound amplitude 0.20. It used the equilibrated kBT=0.01 DPD seed and measured reference pressure from the preceding case. The 640-LB-update period preserves the 0.4287 cycles/MD-time drive frequency. LB viscosity was scaled to preserve the prior physical shear-viscosity estimate.

Job 5458080 failed during its initial unforced stage within 10 steps. At the existing LB grid spacing, reducing dtLB from 0.072895 to 0.003641 changes cLB from 7.92 to 158.56 MD velocity units, versus the DPD EOS estimate of 11.27. The inferred initial LB interface traction was about 75,429 MD pressure units, against MD stress near 188; face reconstruction also produced a negative population. The earlier nmd=1 job 5457818 failed with dtMD=0.07282 and extreme DPD heating. Neither is a valid physical comparison.

A physically matched nmd=1 test needs a smaller lattice spacing as well, or an interface implementation that decouples MD and LB physical timesteps. At fixed sound speed the spacing would be about 20 times smaller, increasing the three-dimensional lattice cell count by roughly 8,000 times.
