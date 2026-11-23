"""Build plotting data from the gel runs without including the overlap twice."""
import argparse
import csv
from pathlib import Path
import runpy
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]/"dpd_interface_sensitivity_20261119"))
from plot_velocity import read_profiles


def gel_frames(path):
    with path.open() as stream:
        while stream.readline().startswith("ITEM: TIMESTEP"):
            step = int(stream.readline())
            stream.readline()
            count = int(stream.readline())
            for _ in range(5):
                stream.readline()
            slab = np.asarray([stream.readline().split() for _ in range(count)], float)
            yield step, slab


def harmonic_bonds(run, tags):
    """Map fixed bond topology to dump rows and read the executed harmonic coefficients."""
    deck = [line.split("#")[0].split() for line in (run/"in.simulation").read_text().splitlines()]
    if ["bond_style", "harmonic"] not in deck or ["boundary", "f", "p", "p"] not in deck:
        raise ValueError("Expected harmonic bonds with fixed x and periodic y,z")
    coeff = {int(r[1]): (float(r[2]), float(r[3])) for r in deck if r[:1] == ["bond_coeff"]}
    ids = {int(tag): i for i,tag in enumerate(tags)}
    if len(ids) != len(tags):
        raise ValueError("Duplicate bead ID in gel dump")
    data = (run/"equilibrated.data").read_text()
    count = next(int(r.split()[0]) for r in data.splitlines() if r.strip().endswith(" bonds"))
    rows = data.split("\nBonds\n",1)[1].lstrip().splitlines()[:count]
    if len(rows) != count:
        raise ValueError("Incomplete gel bond topology")
    bonds, coeffs = [], []
    for row in rows:
        _, kind, a, b = map(int,row.split())
        bonds.append((ids[a],ids[b]))
        coeffs.append(coeff[kind])
    return np.asarray(bonds), np.asarray(coeffs).T


def elastic_cycle_summary(destination, width, times, energies, bond_count, start, period, dt, keep):
    # A time average of spring energy includes static prestress and thermal motion.
    relative = (times-start)/period
    table = np.c_[times,times*dt,relative,energies,energies/bond_count]
    np.savetxt(destination/f"elastic_energy_width_{width}.csv",table,fmt="%.12g",delimiter=",",
               header="step,time,drive_cycles,total_bond_energy,mean_energy_per_bond",comments="")
    t, energy = times[keep], energies[keep]
    phase = (t-start) % period
    phases = np.unique(phase)
    phase_mean = np.array([energy[phase==b].mean() for b in phases])
    phase_sd = np.array([energy[phase==b].std(ddof=1) for b in phases])
    np.savetxt(destination/f"elastic_energy_phase_width_{width}.csv",
               np.c_[phases/period, phase_mean,phase_sd,phase_mean/bond_count],
               fmt="%.12g",delimiter=",",
               header="phase_cycles,mean_total_energy,cycle_sample_sd,mean_energy_per_bond",comments="")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family":"serif", "font.serif":["STIXGeneral"],
                         "mathtext.fontset":"stix", "axes.formatter.use_mathtext":True})
    fig, ax = plt.subplots(figsize=(5.8,3.5),layout="constrained")
    phi = np.r_[phases/period,1.]
    center = np.r_[phase_mean,phase_mean[0]]/bond_count
    spread = np.r_[phase_sd,phase_sd[0]]/bond_count
    ax.fill_between(phi,center-spread,center+spread,color="#a6c8dd",alpha=.55,
                    label="±1 cycle-to-cycle SD")
    ax.plot(phi,center,color="#195575",marker="o",ms=3,label="Cycle mean")
    ax.set(xlim=(0,1),xticks=np.arange(5)/4,
           xlabel=r"Piston phase $\phi/(2\pi)$ (1 is one full cycle)",
           ylabel="Elastic energy per bond (MD units)")
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("#536275")
    ax.legend(frameon=False,fontsize=9)
    fig.savefig(destination/f"elastic_energy_phase_width_{width}.png",dpi=220)
    plt.close(fig)
    mean = energy.mean()
    return mean, [100*abs(complex_harmonic(energy,t,start,period/n))/mean for n in (1,2)]


def pressure_tape(path, steps, x):
    values = []
    wanted = set(steps)
    with path.open() as stream:
        data = (line.split() for line in stream if line.strip() and not line.startswith("#"))
        for header in data:
            step, count = map(int,header[:2])
            rows = [next(data) for _ in range(count)]
            if step in wanted:
                frame = np.asarray(rows,float)
                np.testing.assert_allclose(frame[:,1],x)
                values.append(frame[:,3])
    result = np.asarray(values)
    if result.shape != (len(steps),len(x)):
        raise ValueError(f"Missing pressure samples in {path}")
    return result


def complex_harmonic(values, steps, start, period):
    phase = np.exp(-2j*np.pi*(steps-start)/period)
    return 2*np.einsum("t,t...->...",phase,values)/len(steps)


def coherent_power(rows, start, period, dt, eta, area, dx, bins):
    """Reconstruct the split damping updates on the logged even MD steps."""
    if rows.shape[1] != 4+2*bins or np.any(rows[:,0] % 2):
        raise ValueError("Unexpected gel damping trace format or sweep parity")
    masses = rows[:,4+bins:]
    jumps = rows[:,5:4+bins]
    velocity = np.column_stack((np.zeros(len(jumps)),np.cumsum(jumps,axis=1)))
    faces = np.arange(1,bins)
    taper = .5*(1-np.cos(np.pi*np.minimum(4*np.minimum(faces,bins-faces)/bins,1)))
    result = 0.0
    for face in (*range(bins-2,-1,-1),*range(bins-1)):
        mass0, mass1 = masses[:,face],masses[:,face+1]
        reduced_mass = mass0*mass1/(mass0+mass1)
        delta = velocity[:,face+1]-velocity[:,face]
        exponent = eta*area*taper[face]*dt/(2*dx*reduced_mass)
        coefficient = .5*reduced_mass*(-np.expm1(-2*exponent))/dt
        harmonic = complex_harmonic(np.sqrt(coefficient)*delta,rows[:,0],start,period)
        result += .5*abs(harmonic)**2
        impulse = reduced_mass*(-np.expm1(-exponent))*delta
        velocity[:,face] += impulse/mass0
        velocity[:,face+1] -= impulse/mass1
    return result


def analyze(job, destination, widths=(0, 12, 24, 48), control_job=None):
    destination.mkdir(parents=True,exist_ok=True)
    summary = []
    control_flux = None
    for width in widths:
        array = control_job if width == 0 and control_job else job
        case = ROOT/f"width-{width}-{array}"
        if not case.exists():
            case = ROOT/"legacy_simulations"/case.name
        run = case/"production"
        if "Total wall time:" not in (run/"output.out").read_text():
            raise RuntimeError(f"Run incomplete: {run}")
        p = runpy.run_path(str(run/"parameters.py"))
        s = runpy.run_path(str(run/"settings.py"))
        start, period, discard, cycles = (s[k] for k in ("EQ_STEPS","PERIOD","DISCARD","CYCLES"))
        first, end = start+discard*period, start+(discard+cycles)*period
        stride = p["nmd"]
        steps = np.arange(first+stride,end+1,stride)
        dt = p["dt"]
        area = (p["yhi"]-p["ylo"])*(p["zhi"]-p["zlo"])
        x = np.arange(p["xlo"]+.5,p["xhi"],1)
        md = (x>=p["roi_xlo"]) & (x<p["roi_xhi"])
        ux = np.empty((len(steps),len(x)))
        lb_to_md = p["lbm_dx"]/p["lbm_dt_md"]
        ux[:,~md] = read_profiles(run/"LBM_X_Profile.out",True,steps[0],stride,len(steps),
                                  x[~md],lb_to_md)
        ux[:,md] = read_profiles(run/"velocity_profile.out",False,steps[0],stride,len(steps),x[md],1)
        if not np.isfinite(ux).all():
            raise ValueError(f"Missing profile samples in {run}")
        u_phase = ux.reshape(cycles,period//stride,len(x)).mean(axis=0)
        md_pressure = pressure_tape(run/"md_pressure_profile.out",steps,x)
        p_md = complex_harmonic(md_pressure,steps,start,period)
        u_md = complex_harmonic(ux,steps,start,period)
        net_axial_power = .5*area*np.real(p_md*np.conj(u_md))
        if width == 0:
            control_flux = net_axial_power
        lb_probe = (x>=30)&(x<60)
        # Density and velocity harmonics in pure LBM upstream. Form p+ from
        # the acoustic characteristics based on the local reference impedance.
        # read_profiles reads velocity, so read plane density from its own column.
        lb_positions = {position: i for i,position in enumerate(x[~md])}
        step_indices = {step: i for i,step in enumerate(steps)}
        rho = np.full((len(steps),sum(~md)),np.nan)
        with (run/"LBM_X_Profile.out").open() as stream:
            for line in stream:
                fields = line.split()
                if len(fields)==9 and fields[0].isdigit():
                    step, position = int(fields[0]),float(fields[2])
                    if step in step_indices and position in lb_positions:
                        rho[step_indices[step],lb_positions[position]] = float(fields[4])
        if not np.isfinite(rho).all():
            raise ValueError(f"Missing LBM pressure samples in {run}")
        impedance = p["rho_md_ref"]*p["sound_speed_lbm_md"]
        pressure = md_pressure.copy()
        pressure[:,~md] = rho*(p["rho_md_ref"]/p["lbm_den"])*p["sound_speed_lbm_md"]**2
        passing = (complex_harmonic(pressure[:,lb_probe],steps,start,period)
                   + impedance*complex_harmonic(ux[:,lb_probe],steps,start,period))/2
        pressure_phase = pressure.reshape(cycles,period//stride,len(x)).mean(axis=0)
        pressure_phase -= pressure_phase.mean(axis=0)
        inlet = area*np.mean(abs(passing)**2)/(2*impedance)
        flux = np.loadtxt(run/"LBM_StreamedNormalFlux.out")
        residual = np.max(abs(flux[:,3:5]-flux[:,5:7]))
        face = np.loadtxt(run/"LBM_FaceReconstruction.out")
        minimum_pdf = face[:,4].min()
        if minimum_pdf <= 0:
            raise ValueError(f"A nonpositive reconstructed population in {run}")
        row = dict(width=width,inlet_power=inlet,coherent_power=0.0,coherent_se=0.0,
                   total_removed_power=0.0,volume_mean=0.0,volume_amplitude_pct=0.0,
                   shared_traction_residual=residual,minimum_face_pdf=minimum_pdf,
                   flux_loss=0.0,control_flux_loss=0.0,excess_flux_loss=0.0,
                   elastic_energy_mean=0.0,elastic_energy_per_bond=0.0,
                   elastic_first_harmonic_pct=0.0,elastic_second_harmonic_pct=0.0)
        if width:
            damping = np.loadtxt(run/"gel_damping.out")
            retained = damping[(damping[:,0]>first)&(damping[:,0]<=end)]
            np.testing.assert_array_equal(retained[:,0],steps)
            total_loss = retained[:,2].sum()
            cumulative = damping[damping[:,0]==end,3][0]-damping[damping[:,0]==first,3][0]
            np.testing.assert_allclose(total_loss,cumulative,rtol=1e-8,atol=1e-9)
            def power(samples):
                return coherent_power(samples,start,period,dt,p["longitudinal_viscosity"],
                                      area,3,width//3)
            coherent = power(retained)
            blocks = np.array([power(block) for block in np.split(retained,4)])
            times, volume, movie_positions = [], [], []
            energies, movie_energies = [], []
            bead_bond_phase = None
            box_lengths = np.array([p["yhi"]-p["ylo"],p["zhi"]-p["zlo"]])
            for step, beads in gel_frames(run/"gel.dump"):
                lo,hi = np.quantile(beads[:,1],(.02,.98))
                times.append(step)
                volume.append(area*(hi-lo))
                if bead_bond_phase is None:
                    tags = beads[:,0].copy()
                    bonds, (spring_k, rest_length) = harmonic_bonds(run,tags)
                    bead_bond_phase = np.zeros((period//80,len(beads)))
                    elastic_phase = np.zeros_like(bead_bond_phase)
                    phase_count = np.zeros(period//80)
                np.testing.assert_array_equal(tags,beads[:,0])
                position = beads[:,1:]
                diff = position[bonds[:,1]]-position[bonds[:,0]]
                diff[:,1:] -= box_lengths*np.rint(diff[:,1:]/box_lengths)
                length = np.linalg.norm(diff, axis=1)
                extension = length-rest_length
                bond_energy = spring_k * extension**2
                energies.append(bond_energy.sum())
                if first <= step <= end:
                    bead_energy = sum(np.bincount(endpoint,weights=0.5*bond_energy,minlength=len(tags))
                                      for endpoint in bonds.T)
                    np.testing.assert_allclose(bead_energy.sum(),energies[-1],rtol=1e-12)
                    if step > first:
                        phase_bin = (step-first)//80 % (period//80)
                        # Each endpoint receives half the signed axial bond virial.
                        virial = spring_k*extension*diff[:,0]**2/length
                        for endpoint in bonds.T:
                            np.add.at(bead_bond_phase[phase_bin],endpoint,virial)
                        elastic_phase[phase_bin] += bead_energy
                        phase_count[phase_bin] += 1
                    if step < first+period:
                        movie_positions.append(position)
                        movie_energies.append(bead_energy)
            times = np.asarray(times)
            volume = np.asarray(volume)
            keep = (times>first)&(times<=end)
            mean_vol = volume[keep].mean()
            vol_amp = abs(complex_harmonic(volume[keep],times[keep],start,period))
            cycle = (times-start)/period
            np.savetxt(destination/f"volume_width_{width}.csv",
                       np.c_[times,times*dt,cycle,volume,100*(volume/mean_vol-1)],fmt="%.10g",delimiter=",",
                       header="step,time,drive_cycles,volume,volume_deviation_pct",comments="")
            left = (x >= 120-width/2-9) & (x < 120-width/2-3)
            right = (x >= 120+width/2+3) & (x < 120+width/2+9)
            control_drop = control_flux[left].mean()-control_flux[right].mean()
            flux_drop = net_axial_power[left].mean()-net_axial_power[right].mean()
            row.update(flux_loss=flux_drop,control_flux_loss=control_drop,
                       excess_flux_loss=flux_drop-control_drop)
            row.update(coherent_power=coherent,coherent_se=blocks.std(ddof=1)/2,
                       total_removed_power=total_loss/((end-first)*dt),
                       volume_mean=mean_vol,volume_amplitude_pct=100*vol_amp/mean_vol)
            np.testing.assert_array_equal(phase_count, np.full(len(phase_count),cycles))
            elastic_phase /= phase_count[:,None]
            mean_energy, harmonics = elastic_cycle_summary(destination,width,times,np.asarray(energies),
                                                           len(bonds),start,period,dt,keep)
            row.update(elastic_energy_mean=mean_energy,elastic_energy_per_bond=mean_energy/len(bonds),
                       elastic_first_harmonic_pct=harmonics[0],elastic_second_harmonic_pct=harmonics[1])
            bead_bond_phase /= phase_count[:,None]
            bead_bond_phase -= bead_bond_phase.mean(axis=0)
            np.savez_compressed(destination/f"gel_width_{width}.npz",
                                cycle=cycle,volume=volume,movie_positions=movie_positions,
                                profile_x=x,u_phase=u_phase,pressure_phase=pressure_phase,
                                bonds=bonds,bead_bond_phase=bead_bond_phase,
                                bead_elastic_energy_frames=movie_energies,bead_elastic_energy_phase=elastic_phase,
                                bead_ids=tags.astype(np.int64),movie_steps=times[(times>=first)&(times<first+period)],
                                roi_bounds=[p["roi_xlo"],p["roi_xhi"]])
        else:
            np.savez_compressed(destination/"solvent.npz",profile_x=x,u_phase=u_phase,pressure_phase=pressure_phase)
        print(f"{width:2d}: min face PDF {minimum_pdf:.5g}, normal stress residual {residual:.3g}, "
              f"drive-coherent absorbed power {row['coherent_power']:.6g}, "
              f"incident power {inlet:.6g}, volume harmonic {row['volume_amplitude_pct']:.4g}%")
        summary.append(row)
    with (destination/"gel_summary.csv").open("w",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job")
    parser.add_argument("--destination",type=Path,default=ROOT/"data")
    parser.add_argument("--widths", type=int, nargs="+", default=(0, 12, 24, 48))
    parser.add_argument("--control-job")
    args = parser.parse_args()
    analyze(args.job,args.destination,args.widths,args.control_job)
