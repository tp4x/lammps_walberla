"""Render the LaTeX figures and a phase-aligned trajectory GIF."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import ConnectionPatch

ROOT = Path(__file__).resolve().parent
COLORS = ("#167D80", "#4054A4", "#AF571E")
SOLVENT_COLOR = "#667085"
POSITION_LABEL = r"Axial position $x/\Delta x_{MD}$"
VOLUME_LABEL = r"Bulk volume $V/(\Delta x_{MD})^3$"
STRESS_COLORS = LinearSegmentedColormap.from_list(
    "gel_stress", ("#20255C", "#5066C1", "#F7F5F0", "#D36A35", "#81251B"))

WIDTHS = (12, 24, 48)

def latex_figures(tectonic=None):
    executable = tectonic or os.environ.get("TECTONIC") or shutil.which("tectonic")
    if not executable:
        raise RuntimeError("Set TECTONIC to the path of the Tectonic LaTeX engine")
    out = ROOT/"figures"
    out.mkdir(exist_ok=True)
    raster_env = dict(os.environ)
    raster_env.pop("LD_LIBRARY_PATH",None)
    for source, name in (("volume_fig.tex","gel_volume_time"),
                         ("power_fig.tex","gel_absorbed_power")):
        subprocess.run([executable,"--only-cached","--outdir",str(out),source],
                       cwd=ROOT,check=True)
        pdf = out/f"{name}.pdf"
        (out/f"{Path(source).stem}.pdf").replace(pdf)
        subprocess.run(["pdftoppm","-png","-singlefile","-r","220",str(pdf),
                        str(out/name)],env=raster_env,check=True)

def periodic_segments(beads, bonds, lengths):
    """Split minimum-image bonds at each transverse periodic box face."""
    start = beads[bonds[:, 0]]
    end = beads[bonds[:, 1]]
    delta = end - start
    delta[:, 1:] -= lengths * np.rint(delta[:, 1:] / lengths)
    raw_end = start + delta
    crosses = ((raw_end[:, 1:] < 0) | (raw_end[:, 1:] > lengths)).any(axis=1)
    ordinary = np.stack((start[~crosses], raw_end[~crosses]), axis=1)
    pieces = []
    for a, displacement in zip(start[crosses], delta[crosses]):
        cuts = [0., 1.]
        for axis, length in enumerate(lengths, 1):
            last = a[axis] + displacement[axis]
            if last < 0 or last > length:
                boundary = 0 if last < 0 else length
                cuts.append((boundary - a[axis]) / displacement[axis])
        cuts = np.unique(cuts)
        for lo, hi in zip(cuts[:-1], cuts[1:]):
            points = a + np.array([lo, hi])[:, None] * displacement
            points[:, 1:] -= lengths * np.floor(points[:, 1:].mean(axis=0) / lengths)
            pieces.append(points)
    return np.concatenate((ordinary, np.asarray(pieces).reshape(-1, 2, 3)))


def gif(colors=COLORS, data_dir=ROOT/"data", output_dir=None, widths=WIDTHS,
        color_by="stress", movie_only=False):
    if output_dir is None:
        output_dir = ROOT/"figures"/"full_network_reference"
    output_dir.mkdir(parents=True, exist_ok=True)
    data = [np.load(data_dir/f"gel_width_{width}.npz") for width in widths]
    control = np.load(data_dir/"solvent.npz")
    sample = data[widths.index(24)]
    positions, bonds = sample["movie_positions"], sample["bonds"]
    n_frames = len(positions)
    if color_by == "stress":
        edges, harmonic = binned_stress(sample)
        centers = (edges[:-1]+edges[1:])/2
        valid = np.isfinite(harmonic)
        values = [np.interp(beads[:,0], centers[valid], np.real(
            harmonic[valid] * np.exp(2j*np.pi*i/n_frames))) for i, beads in enumerate(positions)]
        limit = max(np.quantile(abs(harmonic[valid]), .95), np.finfo(float).eps)
        norm, cmap, extend = plt.Normalize(-limit, limit), STRESS_COLORS, "both"
        color_label = r"Coherent axial bond virial per bead (MD energy)"
    else:
        phase_energy = sample["bead_elastic_energy_phase"]
        if (phase_energy.shape != positions.shape[:2] or
                not np.isfinite(phase_energy).all() or phase_energy.min() < 0):
            raise ValueError("Phase-averaged energies must match the movie frames and be nonnegative")
        edges, binned = axial_bin_average(sample, phase_energy)
        centers = (edges[:-1]+edges[1:])/2
        valid = np.isfinite(binned).all(axis=0)
        change = binned[:, valid] - binned[:, valid].mean(axis=0)
        values = [np.interp(beads[:,0], centers[valid], field)
                  for beads, field in zip(positions, change)]
        limit = max(np.quantile(abs(change), .95), np.finfo(float).eps)
        norm, cmap, extend = plt.Normalize(-limit, limit), STRESS_COLORS, "both"
        color_label = "Elastic energy relative to cycle mean (MD energy per bead)"

    curves = [d["u_phase"] for d in [control,*data]]
    n_phases = curves[0].shape[0]
    max_speed = 1.12*max(abs(curve).max() for curve in curves)
    x = control["profile_x"]
    faces = sample["roi_bounds"]
    domains = np.split(np.arange(len(x)),np.searchsorted(x,faces))
    labels = ("Solvent",*(rf"$w={width}\,\Delta x_{{\rm MD}}$" for width in widths))
    palette = ("#285A9C",*("#B02D46" if width==24 else colors[WIDTHS.index(width)] for width in widths))
    lengths = np.asarray(sample["transverse_lengths"] if "transverse_lengths" in sample else (10.,10.))
    xlo, xhi = positions[:,:,0].min()-.25, positions[:,:,0].max()+.25
    from mpl_toolkits.mplot3d.art3d import Line3DCollection
    from matplotlib.patches import Rectangle
    with plt.rc_context({"font.family":"serif","font.serif":["STIXGeneral","DejaVu Serif"],
                         "mathtext.fontset":"stix","axes.grid":False,
                         "axes.spines.right":True,"axes.spines.top":True,"font.size":11}):
        show_volume = color_by == "elastic-energy"
        bottom = 1.65 if show_volume else 0.0
        height = 6.8 + bottom
        def y(value):
            return (value*6.8 + bottom)/height
        def panel(left, low, width, high):
            return [left, y(low), width, high*6.8/height]

        fig = plt.figure(figsize=(9.0,height),dpi=125)
        gel_ax = fig.add_axes(panel(.055,.415,.795,.515), projection="3d", proj_type="ortho", computed_zorder=False)
        gel_ax.set_box_aspect((xhi-xlo,*lengths), zoom=1.36)
        elevation, azimuth = 23, -56
        gel_ax.view_init(elev=elevation, azim=azimuth)
        el, az = np.deg2rad([elevation, azimuth])
        toward_camera = np.array([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)])
        depth = positions @ toward_camera
        depth_edges = np.linspace(depth.min()-.1,depth.max()+.1,10)
        gel_ax.set(xlim=(xlo,xhi),ylim=(0,lengths[0]),zlim=(0,lengths[1]),
                   xlabel=r"$x/\Delta x_{\rm MD}$",ylabel=r"$y/\Delta x_{\rm MD}$",
                   zlabel=r"$z/\Delta x_{\rm MD}$")
        gel_ax.set_yticks([0,5,10]); gel_ax.set_zticks([0,5,10])
        gel_ax.tick_params(labelsize=8,pad=0)
        gel_ax.grid(False)
        for axis in [gel_ax.xaxis, gel_ax.yaxis, gel_ax.zaxis]:
            axis.set_pane_color((.96,.966,.975,.40))
            axis.labelpad = 0
        frame = panel(.075,.413,.742,.519)
        fig.add_artist(Rectangle(frame[:2],*frame[2:],transform=fig.transFigure,
                                 fill=False,lw=.8,edgecolor="#56616B"))
        phase_label = fig.text(.817,y(.949),"",ha="right",fontsize=12)
        fig.text(.075,y(.949),r"Gel network, $w=24\,\Delta x_{\rm MD}$",fontsize=14)
        color_ax = fig.add_axes(panel(.849,.500,.018,.345))
        fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=color_ax,
                     extend=extend,label=color_label)
        velocity_ax = fig.add_axes(panel(.075,.103,.795,.223))
        extent = (x[0]-.5, *faces, x[-1]+.5)
        for j,(a,b,region) in enumerate(zip(extent,extent[1:],("LBM","MD","LBM"))):
            velocity_ax.axvspan(a,b,facecolor=("#E8F1F9","#FCF0E9","#E8F1F9")[j],zorder=-3)
            velocity_ax.text((a+b)/2,.94,region,transform=velocity_ax.get_xaxis_transform(),
                             ha="center",va="top",fontsize=9,color=("#285984","#8B4929","#285984")[j])
        velocity_ax.axvspan(xlo,xhi,color="#735892",alpha=.12,zorder=-2)
        for face in faces: velocity_ax.axvline(face,color="#70808E",ls=":",lw=.75)
        for edge, upper_corner in ((xlo,frame[0]),(xhi,frame[0]+frame[2])):
            velocity_ax.axvline(edge,color="#745B88",ls="--",lw=.8)
            fig.add_artist(ConnectionPatch(xyA=(upper_corner,frame[1]),coordsA=fig.transFigure,
                xyB=(edge,1),coordsB=velocity_ax.get_xaxis_transform(),
                linestyle=(0,(4,3)),linewidth=.9,color="#745B88",clip_on=False,zorder=0))
        velocity_ax.axhline(0,color="#70808E",lw=.6,zorder=-1)
        velocity_ax.set(xlim=(extent[0],extent[-1]),ylim=(-max_speed,max_speed),
                        xlabel=POSITION_LABEL,ylabel=r"Axial fluid velocity $u_x$")
        lines = []
        for case, (line_color,label) in enumerate(zip(palette,labels)):
            lines.append([velocity_ax.plot(x[d],np.zeros(len(d)),c=line_color,lw=1.5,
                              ls="--" if case==0 else "-", label=label if j==0 else None)[0] for j,d in enumerate(domains)])
        velocity_ax.legend(ncol=len(labels),fontsize=9,loc="upper center",bbox_to_anchor=(.5,-.255),
                           frameon=False,handlelength=2)
        if show_volume:
            from settings import CYCLES
            volume = np.genfromtxt(data_dir/"volume_width_24.csv", delimiter=",", names=True)
            cycles = volume["drive_cycles"]
            retained = cycles > cycles.max() - CYCLES
            fractional = cycles[retained] % 1
            volume_phase = np.unique(fractional)
            trace = np.array([volume["volume_deviation_pct"][retained][fractional == p].mean()
                              for p in volume_phase])
            volume_phase = np.r_[volume_phase, 1.]
            trace = np.r_[trace, trace[0]]
            volume_ax = fig.add_axes([.075,.064,.795,1.12/height])
            volume_ax.axhline(0,color="#AAB5C2",lw=.6)
            volume_ax.plot(volume_phase,trace,color="#735892",lw=1.6)
            cursor = volume_ax.axvline(0,color="#536275",lw=.8,ls="--")
            point, = volume_ax.plot([0],[trace[0]],"o",color="#735892",ms=5)
            volume_ax.set(xlim=(0,1),xticks=np.arange(5)/4,
                          xlabel=r"Time within one cycle $t_{\mathrm{cycle}}/T$",
                          ylabel=r"$\Delta V/\overline{V}$ (\%)")
        images = []
        for i, beads in enumerate(positions):
            phase = i/n_frames
            phase_index = round(phase*n_phases) % n_phases
            segments = periodic_segments(beads,bonds,lengths)
            # Paint successive camera-depth slices back to front so foreground
            # strands can occlude distant beads, including at the periodic faces.
            segment_bins = np.clip(np.digitize(segments.mean(axis=1) @ toward_camera,depth_edges)-1,
                                   0,len(depth_edges)-2)
            bead_bins = np.digitize(depth[i],depth_edges)-1
            artists = []
            for layer in range(len(depth_edges)-1):
                front = layer/(len(depth_edges)-2)
                a = 0.42 + 0.58*front
                ink = (1-a)*np.ones(3) + a*np.array([.17,.21,.26])
                edges3d = Line3DCollection(segments[segment_bins==layer],colors=ink,
                                           linewidths=.58+.2*front,zorder=2+2*layer)
                gel_ax.add_collection3d(edges3d)
                artists.append(edges3d)
                keep = bead_bins==layer
                rgba = cmap(norm(values[i][keep]))
                rgba[:,:3] = (1-a) + a*rgba[:,:3]
                nodes = gel_ax.scatter(*beads[keep].T,c=rgba,s=11.5,
                                       depthshade=False,edgecolors=ink,linewidths=.26,zorder=3+2*layer)
                artists.append(nodes)
            phase_label.set_text(rf"$\phi/(2\pi)={phase:.3f}$   ($1\equiv 2\pi$)")
            for curve,group in zip(curves,lines):
                for d,line in zip(domains,group): line.set_ydata(curve[phase_index,d])
            if show_volume:
                cursor.set_xdata([phase, phase])
                point.set_data([phase], [np.interp(phase,volume_phase,trace)])
            fig.canvas.draw()
            images.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:,:,:3]).quantize(colors=256))
            if i == n_frames//4:
                name = "gel_stress_full_network.png" if color_by=="stress" else "gel_energy_full_network.png"
                fig.savefig(output_dir/name,dpi=240)
            for artist in artists: artist.remove()
        name = "gel_wave.gif" if color_by=="stress" else "gel_energy_wave.gif"
        images[0].save(output_dir/name,save_all=True,append_images=images[1:],duration=125,loop=0)
        plt.close(fig)
    if not movie_only:
        with plt.rc_context({"font.family":"serif", "font.serif":["STIXGeneral"],
                             "mathtext.fontset":"stix", "axes.grid":False,
                             "axes.spines.top":True, "axes.spines.right":True}):
            volume_and_stress(data_dir,output_dir,widths,colors,sample)


def volume_and_stress(data_dir, output_dir, widths, colors, sample):
    fig, (ax, absolute) = plt.subplots(2,1,figsize=(8,5),sharex=True,layout="constrained")
    for width in widths:
        color = colors[WIDTHS.index(width)]
        rows = np.genfromtxt(data_dir/f"volume_width_{width}.csv",delimiter=",",names=True)
        cycle = rows["drive_cycles"]
        keep = cycle >= 7
        ax.plot(cycle[keep],rows["volume_deviation_pct"][keep],color=color,label=rf"Width ${width}\,\Delta x_{{MD}}$")
        absolute.plot(cycle[keep],rows["volume"][keep],color=color)
    ax.set(ylabel="Volume change (%)",xlim=(7,cycle.max()))
    absolute.set(xlabel="Elapsed drive cycles",ylabel=VOLUME_LABEL)
    ax.axhline(0,color=".7",lw=.8)
    ax.legend()
    fig.savefig(output_dir/"gel_volume_cycle8_onward.png",dpi=180)
    if widths == WIDTHS:
        fig.savefig(output_dir/"gel_volume_time.pdf")
        fig.savefig(output_dir/"gel_volume_time.png",dpi=220)
        power_figure(data_dir,output_dir)
    plt.close(fig)

    edges, phase = binned_stress(sample)
    sample_phase = np.linspace(0,1,129)
    wave = np.real(np.exp(2j*np.pi*sample_phase[:,None])*phase[None,:])
    limit = np.nanquantile(abs(wave),.93)
    fig,ax = plt.subplots(figsize=(7,3.5),layout="constrained")
    im = ax.pcolormesh((edges[:-1]+edges[1:])/2,sample_phase,wave,cmap=STRESS_COLORS,vmin=-limit,vmax=limit,shading="auto")
    ax.set(xlabel=POSITION_LABEL,ylabel=r"Piston phase $\phi/(2\pi)$",
           title=r"$\phi/(2\pi)=1$ is one full cycle")
    ax.grid(False)
    fig.colorbar(im,ax=ax,extend="both",label="Coherent axial bond virial change per bead")
    fig.savefig(output_dir/"gel_stress_phase.png",dpi=180)
    plt.close(fig)


def power_figure(data_dir, output_dir):
    data = np.genfromtxt(data_dir/"gel_summary.csv",delimiter=",",names=True)
    fig, ax = plt.subplots(figsize=(5.6,3.4),layout="constrained")
    ax.plot(data["width"],data["coherent_power"],color=SOLVENT_COLOR,alpha=.55)
    for row,color in zip(data,(SOLVENT_COLOR,*COLORS)):
        ax.errorbar(row["width"],row["coherent_power"],yerr=row["coherent_se"],
                    color=color,marker="o",capsize=3)
    ax.set(xlabel=r"Gel width $/\Delta x_{MD}$",ylabel="Absorbed power (MD energy/time)",
           xticks=data["width"])
    ax.spines[["right","top"]].set_visible(False)
    ax.grid(axis="y",color="#E4E7EC",linewidth=.7)
    ax.set_axisbelow(True)
    fig.savefig(output_dir/"gel_absorbed_power.pdf")
    fig.savefig(output_dir/"gel_absorbed_power.png",dpi=220)
    plt.close(fig)


def binned_stress(sample):
    edges, binned = axial_bin_average(sample, sample["bead_bond_phase"])
    return edges, np.fft.rfft(binned, axis=0)[1]*2/len(binned)


def axial_bin_average(sample, field):
    # Average over transverse directions using fixed axial bead assignments.
    edges = np.arange(103,139.01,1.5)
    positions = sample["movie_positions"][:,:,0].mean(axis=0)
    binned = np.full((len(field),len(edges)-1),np.nan)
    for j,(left,right) in enumerate(zip(edges[:-1],edges[1:])):
        mask = (positions >= left) & (positions < right)
        if mask.sum() >= 20:
            binned[:,j] = field[:,mask].mean(axis=1)
    return edges, binned


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tectonic")
    parser.add_argument("--skip-latex",action="store_true")
    parser.add_argument("--skip-gif",action="store_true")
    parser.add_argument("--data-dir",type=Path,default=ROOT/"data")
    parser.add_argument("--output-dir",type=Path)
    parser.add_argument("--widths",type=int,nargs="+",default=WIDTHS)
    parser.add_argument("--color-by", choices=("stress", "elastic-energy"), default="stress")
    parser.add_argument("--movie-only", action="store_true")
    args = parser.parse_args()
    if not args.skip_latex:
        latex_figures(args.tectonic)
    if not args.skip_gif:
        gif(data_dir=args.data_dir,output_dir=args.output_dir,widths=args.widths,
            color_by=args.color_by,movie_only=args.movie_only)
