#!/usr/bin/env python3

import numpy as np
from sys import argv
import matplotlib
#matplotlib.use('TkAgg')
import matplotlib.pyplot as plt

Lx = 43.67301191832911
xlo_md = 5.03919372900336
xhi_md = 38.63381858902575
buffer_size = 5.039193729003359

LbufferEnd = xlo_md + buffer_size
RbufferStart = xhi_md - buffer_size

# ----------------------------------------------------------------------------------------------------- #

def split(list,size):
    return [list[i:i+size] for i in range(0, len(list), size)]

# ----------------------------------------------------------------------------------------------------- #


def plot_nds_timeseries(ts, distances, nds, start, stop):
    dist_ref  = np.mean(distances[start:stop], axis=0)
    bulk_mask = (dist_ref > LbufferEnd) & (dist_ref < RbufferStart)
    nds_bulk  = np.mean(nds[start:stop][:, bulk_mask], axis=1)

    fig, ax = plt.subplots(figsize=(9, 3))
    ax.plot(ts[start:stop], nds_bulk, lw=0.7, color='darkblue')
    ax.axhline(3.0, ls='--', lw=0.6, c='k', label=r'target $\rho=3$')
    ax.set_xlabel('MD timestep')
    ax.set_ylabel(r'$\langle \rho \rangle_\mathrm{bulk}$')
    ax.set_title('Bulk-averaged number density over time')
    ax.legend()
    plt.tight_layout()
    plt.savefig('nds_timeseries.png', dpi=300, bbox_inches='tight')
    plt.close()


def compute_ndenprof(file, bins, start, stop):
    timestep, nds_all, dist_all = [], [], []

    for lines in file:
        splittedline = lines.split()

        if lines.startswith('#') or not splittedline:
            continue

        # Header line: step, number_of_bins, total_atoms
        if len(splittedline) == 3:
            timestep.append(int(splittedline[0]))
            continue

        # Data line: chunk_id, coordinate, count, density
        if len(splittedline) == 4:
            chunk_id = int(splittedline[0])

            if 1 <= chunk_id <= bins:
                dist = float(splittedline[1])
                nds = float(splittedline[3])
                dist_all.append(dist)
                nds_all.append(nds)

    remainder = len(dist_all) % bins

    if remainder != 0:
        print(f"WARNING: discarding last {remainder} incomplete bin lines")
        dist_all = dist_all[:-remainder]
        nds_all = nds_all[:-remainder]

    nprofiles = len(dist_all) // bins
    print("complete profiles =", nprofiles)

    if stop > nprofiles:
        raise ValueError(f"stop={stop} exceeds available profiles={nprofiles}")

    distances = np.array(split(dist_all, bins))
    nds = np.array(split(nds_all, bins))

    ts_arr = np.array(timestep[:nprofiles])
    plot_nds_timeseries(ts_arr, distances, nds, start, stop)

    distancesEDT = distances[start:stop]
    ndsEDT = nds[start:stop]

    dist_avg = np.average(distancesEDT, axis=0)
    nds_avg = np.average(ndsEDT, axis=0)
    nds_err = np.std(ndsEDT, axis=0)

    bulk_mask_avg = (dist_avg > LbufferEnd) & (dist_avg < RbufferStart)
    mean_nds = np.mean(nds_avg[bulk_mask_avg])
    print("mean_nds =", mean_nds)

    if abs(mean_nds - 3.0) > 0.05:
        print("NDS is WRONG!")
    else:
        print("NDS is OK!")

    #print('np.shape(dist_avg) =', np.shape(dist_avg))
    #print('np.shape(nds_avg) =', np.shape(nds_avg))
    #print('np.shape(nds_err) =', np.shape(nds_err))

    #print("dist_avg =", dist_avg)
    #print("nds_avg =", nds_avg)

    # uncomment to plot chart
    fig = plt.figure(figsize=(4,3))
    ax = fig.add_subplot(111)
    ax.errorbar(dist_avg,nds_avg,yerr=nds_err,capsize=1.0,elinewidth=0.5,ecolor='grey',c='darkblue')
    ax.plot(dist_avg,nds_avg,linewidth=0.7,color='k')
    ax.axhline(y=3.0,ls='--',linewidth=0.7,c='k')

    ax.axvline(x=xlo_md, ls=':', linewidth=0.7, c='k')
    ax.axvline(x=xhi_md, ls=':', linewidth=0.7, c='k')

    ax.axvline(x=LbufferEnd, ls='-.', linewidth=0.7, c='darkred')
    ax.axvline(x=RbufferStart, ls='-.', linewidth=0.7, c='darkred')
    
    #ax.set_xlim(dist_avg[0],dist_avg[-1])
    ax.set_xlim(xlo_md, xhi_md)
    ax.set_xlabel('$L_{x}\ [U_{L}]$')
    ax.set_ylabel('$\\rho\ [U_{L}^{-3}]$')
    plt.savefig("nden_profile.png", dpi=300, bbox_inches="tight")
    plt.close()


# ----------------------------------------------------------------------------------------------------- #

if __name__ == "__main__":
    ndenprof_bins = int(argv[1]) 
    start = int(argv[2])
    stop = int(argv[3])

    file = open('nden_profile.out', 'r')
    compute_ndenprof(file,ndenprof_bins,start,stop)
