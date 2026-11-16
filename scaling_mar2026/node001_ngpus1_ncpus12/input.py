"""Generate the coupled MD–LBM LAMMPS input using parameters.py.

Run ``python3 input.py`` in the simulation directory.
"""

from pathlib import Path

import parameters as p


INPUT_TEMPLATE = """
# ----------------- Variables Section -----------------
units           lj
boundary        f p p
atom_style      atomic
comm_modify     vel yes
newton          on

# FOR MD
region          leftB block {p.leftB_xlo} {p.leftB_xhi} {p.ylo} {p.yhi} {p.zlo} {p.zhi}
region          rightB block {p.rightB_xlo} {p.rightB_xhi} {p.ylo} {p.yhi} {p.zlo} {p.zhi}
region          leftshear block {p.shear_size} {p.shear_size} {p.shear_size} {p.shear_size} {p.shear_size} {p.shear_size}
region          rightshear block {p.shear_size} {p.shear_size} {p.shear_size} {p.shear_size} {p.shear_size} {p.shear_size}
region          leftBin block {p.leftBin_xlo} {p.leftBin_xhi} {p.leftBin_ylo} {p.leftBin_yhi} {p.leftBin_zlo} {p.leftBin_zhi}
region          rightBin block {p.rightBin_xlo} {p.rightBin_xhi} {p.rightBin_ylo} {p.rightBin_yhi} {p.rightBin_zlo} {p.rightBin_zhi}
region          roi block {p.roi_xlo} {p.roi_xhi} {p.ylo} {p.yhi} {p.zlo} {p.zhi}

#FOR continuum
region          leftC block {p.leftC_xlo} {p.leftC_xhi} {p.ylo} {p.yhi} {p.zlo} {p.zhi}
region          rightC block {p.rightC_xlo} {p.rightC_xhi} {p.ylo} {p.yhi} {p.zlo} {p.zhi}
region          leftI block {p.leftI_xlo} {p.leftI_xhi} {p.ylo} {p.yhi} {p.zlo} {p.zhi}
region          rightI block {p.rightI_xlo} {p.rightI_xhi} {p.ylo} {p.yhi} {p.zlo} {p.zhi}
region          leftMDS block {p.leftMDS_xlo} {p.leftMDS_xhi} {p.ylo} {p.yhi} {p.zlo} {p.zhi}
region          rightMDS block {p.rightMDS_xlo} {p.rightMDS_xhi} {p.ylo} {p.yhi} {p.zlo} {p.zhi}
# ----------------- Interaction Section -----------------
pair_style      dpd {p.temp} {p.rc} {p.seed_dpd}

# ----------------- Atom Definition Section -----------------
#read_data       dpd_8map_obmd.data
read_data       {p.data_file}
velocity        all zero linear

# ----------------- Settings Section -----------------
pair_coeff      * * {p.aij} {p.gamma_dpd} {p.rc}

neighbor        {p.skin} bin
neigh_modify    delay 0 every 1

timestep        {p.dt}

fix             1 all nve
fix             2 all obmd 1 1 {p.seed_obmd} {p.dpxx} {p.freq} {p.alpha} {p.tau} {p.nbuf} &
                region1 leftB region2 rightB region3 leftshear &
                region4 rightshear region5 leftBin region6 rightBin &
                buffersize {p.buffer_size} gfac {p.gfac} stepparallel {p.step_parallel} stepperp {p.step_perp} &
                maxattempt {p.maxattempt} usher {p.usher_flag} {p.etarget} {p.ds0} {p.dtheta} {p.uovlp} {p.dsolvp} {p.eps} {p.nattempt} charged {p.charge_flag} coupling {p.obmd_coupling}

{wlblmp_fix}

compute         peratom all stress/atom NULL
# ----------------- Compute Section -----------------
group           roi_group dynamic all region roi every 1

compute         temproi_1 roi_group temp/profile 1 1 1 x 50

# number density
compute         ndenprof all chunk/atom bin/1d x lower {p.profile_bin_width} units box
fix             4 all ave/chunk {p.nmd} 1 {p.nmd} ndenprof density/number file nden_profile.out
fix             velprof all ave/chunk {p.nmd} 1 {p.nmd} ndenprof vx vy vz file velocity_profile.out
# ----------------- Output Section -----------------
thermo          {p.out}
thermo_style    custom step atoms time etotal pe ke temp press c_temproi_1


#dump            d1 all custom {p.out_traj} traj.lammpstrj id type x y z vx vy vz
#dump_modify     d1 sort id
run             {p.steps}
"""


def _wlblmp_fix_block():
    common = (
        f"fix            3 all {p.wlblmp_style} {p.nmd} {p.lbm_kbt} {p.lbm_visc} "
        f"{p.lbm_den} {p.lbm_seed} {p.lbm_dx} &\n"
        "                leftI leftI &\n"
        "                rightI rightI &\n"
        "                leftMDS leftMDS &\n"
        "                rightMDS rightMDS &\n"
        f"               mode {p.flow_mode}"
    )
    if p.coupling_mode == "coupled":
        return common + f" vtk {p.vtk_output}"
    return common


def write_in(in_file="in.simulation"):
    Path(in_file).write_text(
        INPUT_TEMPLATE.format(p=p, wlblmp_fix=_wlblmp_fix_block()),
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_in()
    print("FLOW_MODE =", p.flow_mode)
    print("COUPLING_MODE =", p.coupling_mode)
    print("file in.simulation is written")
