"""Simulation parameters used by input.py.

This module intentionally keeps primary knobs near the top and derives the
remaining geometry from equations so changing a few values updates everything
consistently.
"""

from random import randint
import math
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

Nx_md = 60
Ny = 20
Nz = 20
Nx_cont = 9

offset = 0.0
MDS_gap = 0.0

# ---------------------------------------------------------------------------
# Derived geometry
# ---------------------------------------------------------------------------
lbm_dx = (yhi - ylo) / Ny
x_cont = Nx_cont * lbm_dx
Lx_md = xhi - xlo - 2.0 * x_cont
if Lx_md <= 0.0:
    raise ValueError("Simulation box must leave room for a positive MD length.")
buffer_size = 0.15 * Lx_md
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

rho = 3
rc = 1.0
gamma_dpd = 4.5
seed_dpd = 12345
temp = 1.0
aij = 209.6
NDPD = int(rho * Lx_md * (yhi - ylo) * (zhi - zlo))

# Initial configuration supplies the box, particles, and masses.
data_file = "dpd.data"

# ---------------------------------------------------------------------------
# OBMD settings
# ---------------------------------------------------------------------------
usher_flag = 1
charge_flag = 0

dpxx = 0.0
freq = 0.0
alpha = 0.7

dt = 0.001464

tau = 5 * dt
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
lbm_visc = 0.166
lbm_den = 1.0
lbm_seed = 1
lbm_tau = 0.5 + 3.0 * lbm_visc
nmd = 28
vtk_output = "no"

flow_mode = os.environ.get("FLOW_MODE", "shear")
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

steps = 1000
out = 100
out_traj = 2000

profile_bin_width = 2.0 * lbm_dx
