"""Recreate the six-case Couette comparison and occupancy/exchange report."""
from pathlib import Path
import runpy
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from profiles import Profiles, md_rows, style, thermo
from compare_streamed_gains import face_jump
from plot_style import CASE_COLORS, mark_regions, profile_band

CASES = {
    "nominal": ["run-5478622-support-full", "run-5478700-alpha-0.8366600265340756-nominal",
                "run-5478700-alpha-0.90-nominal"],
    "streamed": ["run-5478665-link-gain-0.10", "run-5478700-alpha-0.8366600265340756-streamed",
                 "run-5478700-alpha-0.90-streamed"],
}


def load_case(name):
    folder = ROOT / name
    if not folder.is_dir():
        folder = ROOT / "legacy_simulations" / name
    params = runpy.run_path(str(folder / "parameters.py"))
    therm = thermo(folder)
    flux = np.loadtxt(folder / "LBM_FaceReconstruction.out", ndmin=2)
    complete = "Total wall time:" in (folder / "output.out").read_text() and therm[-1,0] == 48000
    link_steps = np.loadtxt(folder / "LBM_StreamedShearFlux.out", usecols=0, ndmin=1)
    record = dict(name=name, folder=folder, q=params, therm=therm, complete=complete, flux=flux,
                  last_link_step=link_steps[-1])
    if len(therm) < 6:
        return record
    p = Profiles(folder)
    steps, velocity = p.matched(shear=True)
    dens_steps, x, dens = md_rows(folder / "nden_profile.out")
    np.testing.assert_allclose(x, p.x)
    area = (params['yhi']-params['ylo'])*(params['zhi']-params['zlo'])
    assert area == 400
    binsize = params['profile_bin_width']
    buffers = [(x >= a) & (x < b) for a,b in ((params['xlo_md'],p.left),(p.right,params['xhi_md']))]
    occupancy = np.stack([dens[:,mask,0].sum(axis=1)*area*binsize
                          for mask in (*buffers,p.md)],axis=1)
    mass = np.loadtxt(folder / "MD_Mass.out", ndmin=2)
    initial = np.zeros(mass.shape[1])
    initial[1:3] = therm[0,1]
    record.update(p=p, steps=steps, velocity=velocity, ds=dens_steps, occupancy=occupancy,
                  mass=np.vstack([initial,mass]))
    return record


def window(case, stop):
    p, steps = case['p'], case['steps']
    start = stop - 5000
    chosen = (steps > start) & (steps <= stop)
    np.testing.assert_array_equal(steps[chosen], np.arange(start+1000,stop+1,1000))
    values = case['velocity'][chosen]
    mean = values.mean(axis=0)
    segments = [np.flatnonzero(s) for s in p.solvers]
    slopes = [np.polyfit(p.x[s[2:-2]],mean[s[2:-2]],1)[0] for s in segments]
    jumps = [face_jump(p.x, mean, a,b,face) for a,b,face in zip(segments,segments[1:],(p.left,p.right))]
    ds = case['ds']
    np.testing.assert_array_equal(ds[(ds>start)&(ds<=stop)], steps[chosen])
    counts = case['occupancy'][(ds>start)&(ds<=stop)].mean(axis=0)
    therm = case['therm']
    roi = therm[(therm[:,0]>start)&(therm[:,0]<=stop)]
    # Counters are sampled every 2800 steps. Use a common bracketing interval
    # when possible, or the last actual sample if the upper endpoint is absent.
    mass = case['mass']
    first = mass[mass[:,0]<=start][-1]
    last = mass[min(np.searchsorted(mass[:,0],stop),len(mass)-1)]
    rates = (last[[3,4]]-first[[3,4]])/(last[0]-first[0])
    result = [*slopes, np.mean(np.abs(np.array(slopes)[[0,2]]-slopes[1])), *jumps,
              *counts, roi[:,9].mean(), roi[-1,1]-therm[0,1], roi[:,8].mean(), first[0], last[0], *rates]
    return values, result


def main():
    cases = {mode:[load_case(n) for n in names] for mode,names in CASES.items()}
    all_cases = sum(cases.values(),[])
    cohort = [c for c in all_cases if 'steps' in c and c['steps'][-1]>=5000]
    if not cohort:
        raise ValueError('No case has five matched profiles.')
    common = int(min(c['steps'][-1] for c in cohort))
    style()
    fig, axes = plt.subplots(1,2,figsize=(9.5,4.7),sharey=True,layout="constrained")
    lines = [
        f"Profile comparison over steps {common-4999}–{common}. Five synchronized 1000-step profiles per case.",
        "Slopes exclude two bins per end. Face jumps are right minus left limits from the nearest three bins.",
        "Buffer counts integrate averaged number density in [7,11) and [29,33), A=400. P is mean MD ROI pressure.",
        "dN is endpoint whole-MD inventory relative to step zero. Gross rates are particles per MD step over the printed counter interval.",
        "The two OBMD traction modes use full buffer support, tangential gain 0.10 and lattice viscosity 0.0722803.",
        "Only the nominal alpha=0.70 control uses the full-support build of liblammps; the other five share an identical executable/library bundle.",
        "",
        "Matched-window comparison",
        "mode       alpha    mean slope gap    face jumps L/R    buffer populations L/R    ROI population    ROI pressure    gross insert/delete per step",
    ]
    for mode, group in cases.items():
        for case in group:
            if 'steps' not in case or case['steps'][-1] < common:
                continue
            _, row = window(case, common)
            lines.append(f"{mode:<9}  {case['q']['alpha']:.5f}    {row[3]:.5f}          "
                         f"{row[4]:+.4f}/{row[5]:+.4f}      {row[6]:.1f}/{row[7]:.1f}               "
                         f"{row[8]:.1f}          {row[9]:.2f}          {row[-2]:.3f}/{row[-1]:.3f}")
    for ax,(mode,group) in zip(axes,cases.items()):
        for color,c in zip(CASE_COLORS,group):
            q, therm, flux = c['q'], c['therm'], c['flux']
            lines.extend(["",c['name'],
                          f"48k complete={c['complete']}  final thermo step={therm[-1,0]:g}  last streamed step={c['last_link_step']:g}  "
                          f"min monitored PDF={flux[:,4].min():.6g}  initial/final ROI P={therm[0,9]:.4f}/{therm[-1,9]:.4f}  "
                          f"initial/final ROI T={therm[0,8]:.5f}/{therm[-1,8]:.5f}  initial/final N={therm[0,1]:g}/{therm[-1,1]:g}  controller target={q['alpha']*q['nbuf']:.2f}/buffer"])
            if not c['complete']:
                errors = (c['folder'] / "output.err").read_text().splitlines()
                lines.extend(dict.fromkeys(line for line in errors if line.startswith("Exception:")))
            if 'steps' not in c or c['steps'][-1] < 5000:
                lines.append("Fewer than five complete profiles; excluded from fits and figure.")
                continue
            lines.append("stop  slopeL  slopeMD  slopeR  absGap  jumpL  jumpR  countL  countR  countROI  P  dN  T_ROI  counterStart  counterStop  ins/step  del/step")
            end = int(c['steps'][-1])
            for stop in sorted({12000,24000,36000,48000,common,end}):
                if stop > end:
                    continue
                values, row = window(c,stop)
                lines.append(f"{stop}  "+"  ".join(f"{v:.6f}" for v in row))
                if stop == common:
                    profile_band(ax,c['p'],values,(color,)*3,label=rf"$\alpha={q['alpha']:.3g}$")
        mark_regions(ax,cohort[0]['p'])
        ax.legend(loc="lower left",frameon=False,fontsize=9)
        ax.set_title("Nominal OBMD traction" if mode=="nominal" else "Streamed OBMD traction",pad=29)
    fig.suptitle(f"Couette velocity at steps {common-4999:,}–{common:,}\nShading shows ±1 sample SD across five matched profiles",fontsize=13)
    fig.savefig(ROOT / "alpha_profiles.png")
    (ROOT / "alpha_results.txt").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    main()
