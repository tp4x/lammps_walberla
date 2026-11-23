"""Simulation parameters used by input.py.

This module intentionally keeps primary knobs near the top and derives the
remaining geometry from equations so changing a few values updates everything
consistently.
"""

import json
import math
import runpy
import os
from pathlib import Path

import yaml

# ---------------------------------------------------------------------------
# Primary geometry knobs
# ---------------------------------------------------------------------------
# Resolve beside this module so imports also work from another directory.
with Path(__file__).with_name("box.yaml").open(encoding="utf-8") as box_file:
    box = yaml.safe_load(box_file)["simulation_box"]

xlo, xhi, ylo, yhi, zlo, zhi = (
    float(box[name]) for name in ("xlo", "xhi", "ylo", "yhi", "zlo", "zhi")
)
if not all(math.isfinite(value) for value in (xlo, xhi, ylo, yhi, zlo, zhi)):
    raise ValueError("Simulation box coordinates must be finite.")
if xhi <= xlo or yhi <= ylo or zhi <= zlo:
    raise ValueError("Each simulation box upper bound must exceed its lower bound.")

Ny = 10
Nx_cont = 67

offset = 0.0
MDS_gap = 0.0

flow_mode = os.environ.get("FLOW_MODE", "EQ")

# ---------------------------------------------------------------------------
# Derived geometry
# ---------------------------------------------------------------------------
lbm_dx = (yhi - ylo) / Ny
x_cont = Nx_cont * lbm_dx
Lx_md = xhi - xlo - 2.0 * x_cont
if Lx_md <= 0.0:
    raise ValueError("Simulation box must leave room for a positive MD length.")
# Whole-cell slabs keep the one-cell interface disjoint from its control surface.
buffer_cells = 5
buffer_size = buffer_cells * lbm_dx
if 2.0 * (buffer_size + 2.0 * lbm_dx + MDS_gap) >= Lx_md:
    raise ValueError("MD domain is too short for buffers and sampling slabs.")
interface_size = lbm_dx
MDS_size = 2.0 * lbm_dx

xlo_md = xlo + x_cont
xhi_md = xlo_md + Lx_md

# Buffers/ROI inside MD domain
leftB_xlo = xlo_md
leftB_xhi = xlo_md + buffer_size
rightB_xlo = xhi_md - buffer_size
rightB_xhi = xhi_md

roi_xlo = xlo_md + buffer_size
roi_xhi = xhi_md - buffer_size

leftBin_xlo = xlo_md + offset
leftBin_xhi = xlo_md + buffer_size - offset
rightBin_xlo = xhi_md - buffer_size + offset
rightBin_xhi = xhi_md - offset

leftBin_ylo = ylo + offset
leftBin_yhi = yhi - offset
leftBin_zlo = zlo + offset
leftBin_zhi = zhi - offset

rightBin_ylo = ylo + offset
rightBin_yhi = yhi - offset
rightBin_zlo = zlo + offset
rightBin_zhi = zhi - offset

# Continuum domain
leftC_xlo = xlo
leftC_xhi = xlo_md
rightC_xlo = xhi_md
rightC_xhi = xhi

leftI_xlo = xlo_md + buffer_size - interface_size
leftI_xhi = xlo_md + buffer_size
rightI_xlo = xhi_md - buffer_size
rightI_xhi = xhi_md - buffer_size + interface_size

leftMDS_xlo = roi_xlo + MDS_gap
leftMDS_xhi = leftMDS_xlo + MDS_size
rightMDS_xhi = roi_xhi - MDS_gap
rightMDS_xlo = rightMDS_xhi - MDS_size

# ---------------------------------------------------------------------------
# Model details
# ---------------------------------------------------------------------------

rho = 4  # particle number density; generator uses unit bead mass
rho_md_ref = rho  # mass density for unit-mass DPD beads
rc = 1.0
gamma_dpd = 9.0
seed_dpd = 12348
temp = runpy.run_path(str(Path(__file__).with_name("settings.py")))["DPD_KBT"]
equilibrium_reference = json.loads(Path(__file__).with_name("eq_reference.json").read_text())
aij = equilibrium_reference["aij"]
NDPD = int(rho * Lx_md * (yhi - ylo) * (zhi - zlo))

# Initial configuration supplies the box, particles, and masses.
data_file = "equilibrated.data"

# ---------------------------------------------------------------------------
# OBMD settings
# ---------------------------------------------------------------------------
usher_flag = 1
charge_flag = 0

dpxx = 0.0
freq = 0.0
alpha = 0.55

# Match p_LB = rho_LB/3 to the MD reference pressure used by OBMD.
# stress_to_lbu = (rho_LB/rho_MD) * (nmd*dt/dx)**2.
# With dx=1, the old nmd=28 imposed p_MD=595 instead of 189.
# Approximate DPD EOS; replace with a measured homogeneous-equilibrium
# pressure for quantitative work. None selects the EOS estimate automatically.
pressure_md_measured = equilibrium_reference["mean_pressure"]
dpd_eos_alpha = 0.101 * rc**4
pressure_md_eos = rho * temp + dpd_eos_alpha * aij * rho**2
pressure_md_ref = pressure_md_eos if pressure_md_measured is None else pressure_md_measured
if not math.isfinite(pressure_md_ref) or pressure_md_ref <= 0:
    raise ValueError("Reference MD pressure must be positive and finite")
nmd = 10
sound_speed_target = 6.861147 * 32 / 28
dt = lbm_dx / (nmd * math.sqrt(3.0) * sound_speed_target)
pressure_offset_md = pressure_md_ref - rho_md_ref * sound_speed_target**2

tau = 0.008414777721416343  # Hold the baseline physical relaxation time.
nbuf = int(buffer_size/Lx_md * alpha * NDPD)
etarget = 0.101 * aij * rho**2
ds0 = 1.0
dtheta = 0.02
uovlp = 10000
dsolvp = 1.5
eps = 1.0
nattempt = 40
seed_obmd = 112233

shear_size = 0.0
gfac = 0.25
step_parallel = 0
step_perp = 1
maxattempt = 1

# ---------------------------------------------------------------------------
# LBM settings
# ---------------------------------------------------------------------------
lbm_kbt = 0.0
# Supply measured MD kinematic viscosity to match transport automatically.
# None preserves the previous lattice viscosity (not a calibrated DPD value).
viscosity_md_measured = None
lbm_visc = (0.166 * 28 / 32) if viscosity_md_measured is None else viscosity_md_measured * (nmd * dt) / lbm_dx**2
lbm_den = 1.0
lbm_seed = 1
lbm_tau = 0.5 + 3.0 * lbm_visc
vtk_output = "no"

# Only the controls for flow_mode are active; EQ has no driving.
# Driving controls in MD (LJ) units. Frequency is cycles/time, NOT radians/time.
ultrasound_velocity_amplitude_md = 0.1
ultrasound_frequency_md = 1.0 / (32 * nmd * dt)
# Optional linear travelling-wave pressure estimate; overrides velocity above.
# This does not prescribe or guarantee the pressure in a reflecting cavity.
ultrasound_pressure_amplitude_md = None
shear_rate_md = 0.01  # du_y/dx; symmetric walls -U,+U

lbm_dt_md = nmd * dt
sound_speed_lbm_md = lbm_dx / (math.sqrt(3.0) * lbm_dt_md)
sound_speed_dpd_eos = math.sqrt((temp + 2 * dpd_eos_alpha * aij * rho))
if flow_mode == "US" and ultrasound_pressure_amplitude_md is not None:
    ultrasound_velocity_amplitude_md = ultrasound_pressure_amplitude_md / (rho_md_ref * sound_speed_lbm_md)
# Wall planes are the first and last lattice nodes, separated by Lx-dx.
shear_velocity_md = 0.5 * shear_rate_md * (xhi - xlo - lbm_dx) if flow_mode == "shear" else 0.0
pressure_to_lbu = (lbm_den / rho_md_ref) * (lbm_dt_md / lbm_dx)**2
if not math.isfinite(lbm_visc) or lbm_visc <= 0:
    raise ValueError("LB viscosity must be positive and finite")
if flow_mode == "US":
    for name, value in (("US amplitude", ultrasound_velocity_amplitude_md),
                        ("US frequency", ultrasound_frequency_md)):
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and nonnegative")
    if ultrasound_frequency_md * lbm_dt_md >= 0.5:
        raise ValueError("Ultrasound frequency exceeds the LB Nyquist limit")
elif flow_mode == "shear" and not math.isfinite(shear_rate_md):
    raise ValueError("Shear rate must be finite")
for length in (xhi-xlo, yhi-ylo, zhi-zlo):
    if not math.isclose(length/lbm_dx, round(length/lbm_dx), abs_tol=1e-10):
        raise ValueError("All box dimensions must contain an integer number of LB cells")

if flow_mode not in ("shear", "US", "EQ"):
    raise ValueError(
        f"Invalid FLOW_MODE='{flow_mode}'. Use 'shear', 'US', or 'EQ'."
    )

coupling_mode = os.environ.get("COUPLING_MODE", "coupled")
if coupling_mode not in ("coupled", "nocoup"):
    raise ValueError(
        f"Invalid COUPLING_MODE='{coupling_mode}'. Use 'coupled' or 'nocoup'."
    )

if coupling_mode == "coupled":
    obmd_coupling = 1
    wlblmp_style = "wlblmp"
else:
    obmd_coupling = 0
    wlblmp_style = "wlblmp/nocoup"

# ---------------------------------------------------------------------------
# Simulation details
# ---------------------------------------------------------------------------
skin = 0.4

steps = 60000
out = 10 * nmd
out_traj = 2000

profile_bin_width = 1.0 * lbm_dx

longitudinal_viscosity = 300.0
