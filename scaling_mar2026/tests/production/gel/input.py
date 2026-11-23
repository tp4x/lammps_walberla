"""Generate the coupled MD–LBM LAMMPS input using parameters.py.

Run ``python3 input.py`` in the simulation directory.
"""

from pathlib import Path
import os

import parameters as p


INPUT_TEMPLATE = """
# ----------------- Variables Section -----------------
units           lj
boundary        f p p
atom_style      {atom_style}
comm_modify     vel yes
newton          on
{processors}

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
{bond_style}
read_data       {p.data_file}
# Preserve velocities from equilibrated.data

# ----------------- Settings Section -----------------
pair_coeff      * * {p.aij} {p.gamma_dpd} {p.rc}

{bond_coeff}
neighbor        {p.skin} bin
neigh_modify    delay 0 every 1

timestep        {p.dt}

fix             1 all nve
fix             2 all obmd 1 1 {p.seed_obmd} {p.dpxx} {p.freq} {p.alpha} {p.tau} {p.nbuf} &
                region1 leftB region2 rightB region3 leftshear &
                region4 rightshear region5 leftBin region6 rightBin &
                buffersize {p.buffer_size} gfac {p.gfac} stepparallel {p.step_parallel} stepperp {p.step_perp} &
                maxattempt {p.maxattempt} usher {p.usher_flag} {p.etarget} {p.ds0} {p.dtheta} {p.uovlp} {p.dsolvp} {p.eps} {p.nattempt} charged {p.charge_flag} coupling {p.obmd_coupling} pressure_ref {p.pressure_md_ref}

{wlblmp_fix}

compute         peratom all stress/atom NULL
# ----------------- Compute Section -----------------
group           roi_group dynamic all region roi every 1

compute         temproi_1 roi_group temp/profile 1 1 1 x 26

# number density
compute         ndenprof all chunk/atom bin/1d x lower {p.profile_bin_width} units box
fix             4 all ave/chunk {p.nmd} 1 {p.nmd} ndenprof density/number file nden_profile.out
variable        ptrace atom -(c_peratom[1]+c_peratom[2]+c_peratom[3])/(3.0*{profile_volume})
fix             spatial_pressure all ave/chunk {p.nmd} 1 {p.nmd} ndenprof v_ptrace norm none file md_pressure_profile.out
fix             velprof all ave/chunk {p.nmd} 1 {p.nmd} ndenprof vx vy vz file velocity_profile.out
# ----------------- Output Section -----------------
thermo          {p.out}
compute         roi_stress all reduce/region roi sum c_peratom[1] c_peratom[2] c_peratom[3]
variable        p_roi equal -(c_roi_stress[1]+c_roi_stress[2]+c_roi_stress[3])/(3*{roi_volume})
thermo_style    custom step atoms time etotal pe ke temp press c_temproi_1 v_p_roi
thermo_modify   flush yes


{gel_diagnostics}
include         stage.in
"""


def _wlblmp_fix_block():
    common = (
        f"fix            3 all {p.wlblmp_style} {p.nmd} {p.lbm_kbt} {p.lbm_visc} "
        f"{p.lbm_den} {p.lbm_seed} {p.lbm_dx} &\n"
        "                leftI leftI &\n"
        "                rightI rightI &\n"
        "                leftMDS leftMDS &\n"
        "                rightMDS rightMDS &\n"
        f"               mode {p.flow_mode} rho_md {p.rho_md_ref} pressure_offset_md {p.pressure_offset_md}"
    )
    if p.flow_mode == "US":
        common += f" ultrasound {p.ultrasound_velocity_amplitude_md} {p.ultrasound_frequency_md}"
    elif p.flow_mode == "shear":
        common += f" shear_velocity {p.shear_velocity_md}"
    elif p.flow_mode != "EQ":
        raise ValueError("Select exactly one flow mode: US, shear, or EQ")
    if p.coupling_mode == "coupled":
        return common + f" vtk {p.vtk_output}"
    return common


def processor_command():
    """Choose a uniform decomposition that divides every LBM dimension."""
    ntasks = int(os.environ.get("SLURM_NTASKS", "1"))
    cells = tuple(round(length / p.lbm_dx) for length in
                  (p.xhi - p.xlo, p.yhi - p.ylo, p.zhi - p.zlo))
    candidates = []
    for px in range(1, min(ntasks, cells[0]) + 1):
        if ntasks % px or cells[0] % px:
            continue
        for py in range(1, min(ntasks // px, cells[1]) + 1):
            if (ntasks // px) % py or cells[1] % py:
                continue
            pz = ntasks // (px * py)
            if cells[2] % pz:
                continue
            local = tuple(n // r for n, r in zip(cells, (px, py, pz)))
            if min(local) < 2:  # two ghost layers
                continue
            area = local[0]*local[1] + local[0]*local[2] + local[1]*local[2]
            candidates.append((area, (px, py, pz)))
    if not candidates:
        raise ValueError(f"{ntasks} MPI ranks cannot uniformly divide LBM grid {cells}")
    grid = min(candidates)[1]
    return "processors     " + " ".join(map(str, grid))


def write_in(in_file="in.simulation"):
    area = (p.yhi - p.ylo) * (p.zhi - p.zlo)
    width = int(os.environ["GEL_WIDTH"])
    if width not in (0, 12, 24, 48):
        raise ValueError("GEL_WIDTH must be one of 0, 12, 24 or 48")
    gel_diagnostics = ""
    if width:
        left_guard, right_guard = p.roi_xlo + 2, p.roi_xhi - 2
        gel_diagnostics = f"""group gel type 2
fix gel_loss all gel/longitudinal gel {width} {width//3} {p.longitudinal_viscosity} 10 gel_damping.out
compute gel_left gel reduce min x
compute gel_right gel reduce max x
variable gel_left_x equal c_gel_left
variable gel_right_x equal c_gel_right
fix gel_guard_l all halt 10 v_gel_left_x < {left_guard} error hard
fix gel_guard_r all halt 10 v_gel_right_x > {right_guard} error hard
dump gel_view gel custom 80 gel.dump id x y z
dump_modify gel_view sort id format float %.7g
"""
    Path(in_file).write_text(
        INPUT_TEMPLATE.format(p=p, wlblmp_fix=_wlblmp_fix_block(),
                              gel_diagnostics=gel_diagnostics,
                              atom_style="bond" if width else "atomic",
                              bond_style="bond_style harmonic\nspecial_bonds lj 1 1 1" if width else "",
                              bond_coeff="bond_coeff 1 15.0 0.5" if width else "",
                              processors=processor_command(),
                              profile_volume=area * p.profile_bin_width,
                              roi_volume=area * (p.roi_xhi - p.roi_xlo)),
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_in()
    print("Pressure mapping: p_MD=", p.pressure_md_ref, "stress_to_LB=", p.pressure_to_lbu)
    print("Sound speeds in MD units: LB=", p.sound_speed_lbm_md, "DPD EOS estimate=", p.sound_speed_dpd_eos)
    print("FLOW_MODE =", p.flow_mode)
    print("COUPLING_MODE =", p.coupling_mode)
    print("file in.simulation is written")
