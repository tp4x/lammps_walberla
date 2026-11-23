"""Style and uncertainty bands shared by the shear figures."""
import numpy as np

REGIONS = ("LBM", "MD", "LBM")
REGION_COLORS = ("#2457A7", "#B32638", "#137C79")
CASE_COLORS = ("#2457A7", "#B32638", "#137C79", "#A55916", "#6948A4")
POSITION_LABEL = r"Axial position $x/\Delta x_{MD}$"
VELOCITY_LABEL = r"Transverse velocity $u_y$"
BAND_LABEL = "Shading shows ±1 sample SD across matched profiles"


def mark_regions(ax, data):
    lo, hi = data.x[0]-.5, data.x[-1]+.5
    ax.axvspan(data.left,data.right,color="#F2E4E6",alpha=.45,zorder=0)
    data.mark_interfaces(ax)
    for name, a, b in zip(REGIONS,(lo,data.left,data.right),(data.left,data.right,hi)):
        ax.text((a+b)/2,1.025,name,transform=ax.get_xaxis_transform(),
                ha="center",va="bottom",color="#8B2635" if name == "MD" else "#30496D",
                fontweight="semibold")
    ax.set(xlim=(lo,hi),xlabel=POSITION_LABEL,ylabel=VELOCITY_LABEL)
    ax.grid(axis="y",color="#E4E7EC",linewidth=.65,zorder=0)


def profile_band(ax, data, window, colors, label=None):
    """Draw the mean and sample SD independently on each solver's grid."""
    if len(window) < 2:
        raise ValueError("Need at least two matched samples for a standard deviation")
    mean = window.mean(axis=0)
    std = window.std(axis=0,ddof=1)
    for index,(region,color) in enumerate(zip(data.solvers,colors)):
        x = data.x[region]
        y = mean[region]
        spread = std[region]
        ax.fill_between(x,y-spread,y+spread,color=color,alpha=.20,linewidth=0,zorder=2)
        ax.plot(x,y,color=color,lw=2,label=label if index==0 else None,zorder=3)
    return mean
