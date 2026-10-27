
from parameters import *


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

region          leftB block {xlo} {buffer_size} {ylo} {yhi} {zlo} {zhi}
region          rightB block {xhi-buffer_size} {xhi} {ylo} {yhi} {zlo} {zhi}
region          leftshear block {buffer_size-shear_size} {buffer_size} {ylo} {yhi} {zlo} {zhi}
region          rightshear block {xhi-buffer_size} {xhi-buffer_size+shear_size} {ylo} {yhi} {zlo} {zhi}
region          leftBin block {offset} {buffer_size-offset} {offset} {yhi-offset} {offset} {zhi-offset}
region          rightBin block {xhi-buffer_size+offset} {xhi-offset} {offset} {yhi-offset} {offset} {zhi-offset}
region          roi block {buffer_size} {xhi-buffer_size} {ylo} {yhi} {zlo} {zhi}

# ----------------- Interaction Section -----------------
pair_style      dpd {temp} {rc} {seed_dpd}

# ----------------- Atom Definition Section -----------------
region          simbox block {xlo} {xhi} {ylo} {yhi} {zlo} {zhi}
create_box      1 simbox

create_atoms    1 random {NDPD} {seed_atoms} simbox

mass            1 1.0
# ----------------- Settings Section -----------------
pair_coeff      * * {aij} {gamma_dpd} {rc}

neighbor        {skin} bin
neigh_modify    delay 0 every 1

timestep        {dt}

fix             1 all nve
fix             2 all obmd 1 1 {seed_obmd} {pxx} {pxy} {pxz} {dpxx} {freq} {alpha} {tau} {nbuf} &
                region1 leftB region2 rightB region3 leftshear &
                region4 rightshear region5 leftBin region6 rightBin &
                buffersize {buffer_size} gfac {gfac} stepparallel {step_parallel} stepperp {step_perp} &
                maxattempt {maxattempt} usher {usher_flag} {etarget} {ds0} {dtheta} {uovlp} {dsolvp} {eps} {nattempt} charged {charge_flag}

# ----------------- Compute Section -----------------
# temperature
group           roi_group dynamic all region roi
compute         troi roi_group temp/profile 1 1 1 x 50

# ----------------- Output Section -----------------
thermo          {out}
thermo_style    custom step time etotal c_troi spcpu

run             {steps}
    """
    file_to_write.write(content_4in)
    file_to_write.close()

# -------------------------------------------------------- #

# write input script
if __name__ == "__main__":
     write_in(in_file)
     print(f"file {in_file} is written")

