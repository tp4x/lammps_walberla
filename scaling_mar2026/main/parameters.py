
#!/usr/bin/env python
# -*- coding: utf-8 -*-

# simulation box
xlo = 0.0
ylo = 0.0
zlo = 0.0

Lx = 240.0
Ly = 80.0
Lz = 80.0

xhi = xlo + Lx
yhi = ylo + Ly
zhi = zlo + Lz

# random seeds
seed_atoms = 42
seed_obmd = 42
seed_dpd = 42

# model details
rho = 3
rc = 1.0
gamma_dpd = 4.5
temp = 1.0
aij = 209.6
NDPD = int(rho*Lx*Ly*Lz)

# OBMD settings
usher_flag = 1
charge_flag = 0

pxx = 188.0
pxy = 0.0
pxz = 0.0
dpxx = 0.0
freq = 0.0
alpha = 0.7
tau = 0.005

buffer_size = 0.15 * Lx
shear_size = 0.15 * Lx
nbuf = int(alpha * buffer_size / Lx * NDPD)

etarget = 31.03
ds0 = 1.0
dtheta = 0.02  # here not important
uovlp = 10**4
dsolvp = 1.5
eps = 1.0
nattempt = 40

gfac = 0.25
offset = 0.0
step_parallel = 0
step_perp = 1
maxattempt = 1

# simulation details
skin = 0.1  # 0.4      ## can we use smaller?
dt = 0.01  # 0.001464   ## can we use dt = 0.005?
steps = 2000
out = 10

