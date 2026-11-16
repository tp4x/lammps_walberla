# create and read input data 
# use reduced units
# system: DPD fluid


from random import randint
import os
# -------------------------------------------------------- #
def compute_N(rho, Lx, Ly, Lz):
    N = int(rho*Lx*Ly*Lz)
    return N
# -------------------------------------------------------- #

# simulation box  and geometry details
xlo = 0.0
ylo = 0.0
zlo = 0.0          
Lx_md = 33.59462486002239
yhi = 11.198208286674133
zhi = 11.198208286674133

Nx_md = 60
Ny = 20
Nz = 20
Nx_cont = 9

lbm_dx = yhi/Ny                 # 0.5599104143337067
buffer_size = 0.15 * Lx_md      # 5.039193729003359
interface_size = lbm_dx         # 0.5599104143337067
MDS_size = 2.0*lbm_dx           # 2.239641657334827

x_cont = Nx_cont * lbm_dx       # 5.03919372900336
xlo_md = x_cont                 # 5.03919372900336
xhi_md = xlo_md + Lx_md         # 38.63381858902575
xhi = xhi_md + x_cont           # 43.67301191832911

offset = 0.0
MDS_gap = 0.0

# Buffers/ROI inside MD domain
leftB_xlo  = xlo_md
leftB_xhi  = xlo_md + buffer_size

rightB_xlo = xhi_md - buffer_size
rightB_xhi = xhi_md

roi_xlo = xlo_md + buffer_size
roi_xhi = xhi_md - buffer_size


leftBin_xlo  = xlo_md + offset
leftBin_xhi  = xlo_md + buffer_size - offset

rightBin_xlo = xhi_md - buffer_size + offset
rightBin_xhi = xhi_md - offset

# Continum domain 
leftC_xlo  = xlo
leftC_xhi  = xlo_md

rightC_xlo = xhi_md
rightC_xhi = xhi

leftI_xlo  = xlo_md + buffer_size - interface_size
leftI_xhi  = xlo_md + buffer_size

rightI_xlo = xhi_md - buffer_size
rightI_xhi = xhi_md - buffer_size + interface_size

leftMDS_xlo  = roi_xlo + MDS_gap
leftMDS_xhi  = leftMDS_xlo + MDS_size

rightMDS_xhi = roi_xhi - MDS_gap
rightMDS_xlo = rightMDS_xhi - MDS_size
# model details
Nm = 8 
rho = 3
rc = 1.0
gamma_dpd = 4.5
seed_dpd = randint(0,pow(10,4))
temp = 1.0
aij = 209.6 
NDPD = compute_N(rho, Lx_md, yhi, zhi)

# OBMD settings
usher_flag = 1
charge_flag = 0

lbm_kbt = 0.0
lbm_visc = 0.166
lbm_den = 1.0
lbm_seed = 1
lbm_tau = 0.5 + 3.0*lbm_visc
nmd = 28
seed = randint(0,pow(10,4))

dpxx = 0.0
freq = 0.0
alpha = 0.7
tau = 0.005
nbuf = 1327
#nbuf = 1896
etarget = 31.03
ds0 = 1.0
dtheta = 0.02 # here not important
uovlp = pow(10,4)
dsolvp = 1.5
eps = 1.0
nattempt = 40

shear_size = 0.0
gfac = 0.25
step_parallel = 0
step_perp = 1       # check goes in to the routine 

maxattempt = 1

# -------------------------------------------------------- #
# Simulation mode from shell:
#   FLOW_MODE=shear
#   FLOW_MODE=US
# -------------------------------------------------------- #

flow_mode = os.environ.get("FLOW_MODE", "shear")

if flow_mode not in ("shear", "US", "EQ"):
    raise ValueError(
        f"Invalid FLOW_MODE='{flow_mode}'. Use 'shear', 'US', or 'EQ'."
    )

print("FLOW_MODE =", flow_mode)

vtk_output = "no"
# -------------------------------------------------------- #
# Coupling mode from shell:
#   COUPLING_MODE=coupled
#   COUPLING_MODE=nocoup
# -------------------------------------------------------- #

coupling_mode = os.environ.get("COUPLING_MODE", "coupled")   # for coupled simulations 
#coupling_mode = os.environ.get("COUPLING_MODE", "nocoup")     # for uncoupled simulations 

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

print("COUPLING_MODE =", coupling_mode)


# simulation details
skin = 0.4
dt = 0.001464           # MD

steps = 1000
#steps = 30000
out = 1000
out_traj = 2000

# --------------------------------------------------------------------------------------------- #
# write LAMMPS input script

in_file = "in.simulation"

# -------------------------------------------------------- #
def write_in(in_file):

    file_to_write = open(in_file, 'w')

    content_4in = f"""
# ----------------- Variables Section -----------------
units           lj
boundary        f p p
atom_style      atomic
comm_modify     vel yes
newton          on

# FOR MD
region          leftB block {leftB_xlo} {leftB_xhi} {ylo} {yhi} {zlo} {zhi}
region          rightB block {rightB_xlo} {rightB_xhi} {ylo} {yhi} {zlo} {zhi}
region          leftshear block {0.0} {0.0} {0.0} {0.0} {0.0} {0.0}  # same as buffer
region          rightshear block {0.0} {0.0} {0.0} {0.0} {0.0} {0.0} 
region          leftBin block {leftBin_xlo} {leftBin_xhi} {ylo+offset} {yhi-offset} {zlo+offset} {zhi-offset}
region          rightBin block {rightBin_xlo} {rightBin_xhi} {ylo+offset} {yhi-offset} {zlo+offset} {zhi-offset}
region          roi block {roi_xlo} {roi_xhi} {ylo} {yhi} {zlo} {zhi}

#FOR continuum
region          leftC block {leftC_xlo} {leftC_xhi} {ylo} {yhi} {zlo} {zhi}
region          rightC block {rightC_xlo} {rightC_xhi} {ylo} {yhi} {zlo} {zhi}
region          leftI block {leftI_xlo} {leftI_xhi} {ylo} {yhi} {zlo} {zhi}
region          rightI block {rightI_xlo} {rightI_xhi} {ylo} {yhi} {zlo} {zhi}
#region          leftMDS block {roi_xlo} {roi_xlo+MDS_size} {ylo} {yhi} {zlo} {zhi}
#region          rightMDS block {roi_xhi-MDS_size} {roi_xhi} {ylo} {yhi} {zlo} {zhi}
region leftMDS block {leftMDS_xlo} {leftMDS_xhi} {ylo} {yhi} {zlo} {zhi}
region rightMDS block {rightMDS_xlo} {rightMDS_xhi} {ylo} {yhi} {zlo} {zhi}
# ----------------- Interaction Section -----------------
pair_style      dpd {temp} {rc} {seed_dpd}

# ----------------- Atom Definition Section -----------------
#read_data       dpd_8map_obmd.data
read_data       dpd_8map_obmd_shifted.data
velocity        all zero linear

# ----------------- Settings Section -----------------
pair_coeff      * * {aij} {gamma_dpd} {rc}

neighbor        {skin} bin
neigh_modify    delay 0 every 1

timestep        {dt}

fix             1 all nve
fix             2 all obmd 1 1 {seed} {dpxx} {freq} {alpha} {tau} {nbuf} &
                region1 leftB region2 rightB region3 leftshear & 
                region4 rightshear region5 leftBin region6 rightBin &
                buffersize {buffer_size} gfac {gfac} stepparallel {step_parallel} stepperp {step_perp} &
                maxattempt {maxattempt} usher {usher_flag} {etarget} {ds0} {dtheta} {uovlp} {dsolvp} {eps} {nattempt} charged {charge_flag} coupling {obmd_coupling}


{f'''fix        3 all wlblmp {nmd} {lbm_kbt} {lbm_visc} {lbm_den} {lbm_seed} {lbm_dx} &
                leftI leftI &
                rightI rightI &
                leftMDS leftMDS &
                rightMDS rightMDS &
                mode {flow_mode} vtk {vtk_output}''' if coupling_mode == "coupled" else f'''fix             3 all wlblmp/nocoup {nmd} {lbm_kbt} {lbm_visc} {lbm_den} {lbm_seed} {lbm_dx} &
                leftI leftI &
                rightI rightI &
                leftMDS leftMDS &
                rightMDS rightMDS &
                mode {flow_mode}'''}

compute         peratom all stress/atom NULL
# ----------------- Compute Section -----------------
group           roi_group dynamic all region roi every 1

compute         temproi_1 roi_group temp/profile 1 1 1 x 50

# number density
compute         ndenprof all chunk/atom bin/1d x lower 1.1198208286674132 units box
fix             4 all ave/chunk 28 1 28 ndenprof density/number file nden_profile.out
fix             velprof all ave/chunk 28 1 28 ndenprof vx vy vz file velocity_profile.out
# ----------------- Output Section -----------------
thermo          {out}
thermo_style    custom step atoms time etotal pe ke temp press c_temproi_1 
# dump            out all yaml 100 trajectory.yaml id type x y z vx vy vz 
# dump_modify     out sort id pad 5 time yes thermo yes 

dump d1 all custom 1000 traj.lammpstrj id type x y z vx vy vz
dump_modify d1 sort id
run             {steps}
    """
    file_to_write.write(content_4in)
    file_to_write.close()

# -------------------------------------------------------- #

# write input script
if __name__ == "__main__":
     write_in(in_file)
     print(f"file {in_file} is written")
