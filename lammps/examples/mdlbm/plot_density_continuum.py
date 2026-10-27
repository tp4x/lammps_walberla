"""
Plot average LBM density over time in the left and right continuum regions.

Left  continuum: x in [0,       xlo_md)  (lattice cells 0 .. Nx_cont-1)
Right continuum: x in [xhi_md,  xhi)     (lattice cells Nx_cont+Nx_md .. Nx-1)
"""

import os, re, base64
import xml.etree.ElementTree as ET
import numpy as np
import matplotlib.pyplot as plt

# ── simulation parameters ─────────────────────────────────────────────────────
dx    = 0.5599104143337066   # LBM lattice spacing [LJ length]
dt_MD = 0.001464             # MD timestep [LJ time]
nmd   = 26                   # MD steps per LBM step

Nx_cont = 9    # continuum cells on each side
Nx_md   = 60   # MD cells

# In lattice units (cell-centre coordinates):
#   left  continuum  : x_c  <  Nx_cont          (0.5 … 8.5)
#   right continuum  : x_c  >= Nx_cont + Nx_md   (69.5 … )
left_x_max  = Nx_cont                    # exclusive
right_x_min = Nx_cont + Nx_md            # inclusive

# ── file discovery ────────────────────────────────────────────────────────────
script_dir = os.path.dirname(os.path.abspath(__file__))
vtk_dir    = os.path.join(script_dir, "vtk_out", "density")
pvd_file   = os.path.join(script_dir, "vtk_out", "density.pvd")

# Read PVD to get ordered (timestep, vtu_path) pairs
pvd_tree = ET.parse(pvd_file)
datasets = [
    (int(ds.get("timestep")), os.path.join(script_dir, "vtk_out", ds.get("file")))
    for ds in pvd_tree.findall(".//DataSet")
]
datasets.sort(key=lambda t: t[0])

# ── helpers ───────────────────────────────────────────────────────────────────
def read_binary_array(da, dtype):
    """Decode a base64+binary-length-prefixed VTK DataArray."""
    raw  = base64.b64decode(da.text.strip())
    data = np.frombuffer(raw, dtype=dtype, offset=4)
    return data


def build_piece_masks(vtu_path):
    """
    Parse one VTU file and return, for each piece, the boolean masks that
    select cells in the left / right continuum.  The masks can be reused for
    all subsequent VTU files (identical grid structure).
    """
    tree   = ET.parse(vtu_path)
    pieces = tree.getroot().findall(".//Piece")
    masks  = []
    for p in pieces:
        pts  = read_binary_array(p.find("Points/DataArray"), np.float32).reshape(-1, 3)
        conn = read_binary_array(p.find("Cells/DataArray[@Name='connectivity']"), np.int32)
        off  = read_binary_array(p.find("Cells/DataArray[@Name='offsets']"), np.int32)
        n    = len(off)
        x_c  = np.empty(n, dtype=np.float32)
        for i in range(n):
            start    = int(off[i - 1]) if i > 0 else 0
            nodes    = conn[start : int(off[i])]
            x_c[i]   = pts[nodes, 0].mean()
        masks.append({
            "left":  x_c < left_x_max,
            "right": x_c >= right_x_min,
        })
    return masks


def read_density_averages(vtu_path, masks):
    """
    Given precomputed masks, extract mean density in left/right continuum.
    Returns (rho_left, rho_right).
    """
    tree   = ET.parse(vtu_path)
    pieces = tree.getroot().findall(".//Piece")
    vals_left, vals_right = [], []
    for p, m in zip(pieces, masks):
        dens = read_binary_array(p.find("CellData/DataArray[@Name='density']"), np.float32)
        if m["left"].any():
            vals_left.extend(dens[m["left"]].tolist())
        if m["right"].any():
            vals_right.extend(dens[m["right"]].tolist())
    rho_left  = float(np.mean(vals_left))  if vals_left  else float("nan")
    rho_right = float(np.mean(vals_right)) if vals_right else float("nan")
    return rho_left, rho_right

# ── main loop ─────────────────────────────────────────────────────────────────
print(f"Processing {len(datasets)} VTU files …", flush=True)

# Build masks from first file
masks = build_piece_masks(datasets[0][1])

steps, rho_L, rho_R = [], [], []
for i, (step, vtu) in enumerate(datasets):
    rl, rr = read_density_averages(vtu, masks)
    steps.append(step)
    rho_L.append(rl)
    rho_R.append(rr)
    if (i + 1) % 100 == 0:
        print(f"  {i+1}/{len(datasets)} done", flush=True)

steps  = np.array(steps)
rho_L  = np.array(rho_L)
rho_R  = np.array(rho_R)

# Convert LBM steps → physical time
time = steps * nmd * dt_MD

# ── plot ──────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(time, rho_L, label="Left continuum",  lw=1.2)
ax.plot(time, rho_R, label="Right continuum", lw=1.2)
ax.axhline(1.0, color="k", ls="--", lw=0.8, label="Initial LBM density")
ax.set_xlabel("Physical time [LJ units]")
ax.set_ylabel("Mean LBM density [LBU]")
ax.set_title("LBM density in continuum regions over time")
ax.legend()
fig.tight_layout()

out_png = os.path.join(script_dir, "density_continuum.png")
fig.savefig(out_png, dpi=150)
print(f"Saved → {out_png}")
plt.show()
