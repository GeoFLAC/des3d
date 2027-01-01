#!/usr/bin/env python3
"""Figures and numbers of the slate-cleavage runs: plastic strain, with the cleavage as strokes, and
its rate at the end of each run, and the mean horizontal compression against shortening. Prints, for
each run, the compression at the end and how far the cleavage has turned inside and outside the
bands (plastic strain above 0.15).

usage: slate_figures.py DIR [DIR ...]   (each DIR holds a run of slate-cleavage.cfg, modelname slate)
Needs numpy, h5py and matplotlib. Writes slate-cleavage.png in the working directory.
"""
import glob
import re
import sys

import h5py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np

YEAR = 3.15576e7


def cleavage_angle(folder):
    """The angle of the cleavage from +x, counterclockwise (it rises to the right where positive),
    from the ti_axis of the run's cfg, or None without a plane."""
    text = open(f'{folder}/slate.cfg').read()
    if not re.search(r'^weak_plane_mattypes', text, re.M):
        return None
    nx, _, nz = (float(v) for v in re.search(r'^ti_axis = \[([^]]*)\]', text, re.M).group(1).split(','))
    return np.degrees(np.arctan2(-nx, nz))


def describe(angle):
    if angle is None:
        return 'no cleavage'
    if abs(angle) < 0.5:
        return 'horizontal cleavage'
    # Rising to the right, a plane dips to the left, toward the pushing wall.
    return f'cleavage dipping {abs(angle):.0f}° ' + ('toward the push' if angle > 0 else 'away from the push')


def frames(folder):
    return sorted(glob.glob(f'{folder}/slate.save.*.vtkhdf'), key=lambda p: int(p.split('.')[-2]))


def main():
    folders = sys.argv[1:]
    fig, axes = plt.subplots(len(folders) + 1, 2, figsize=(11, 2.3*len(folders) + 2.6),
                             gridspec_kw=dict(height_ratios=[1]*len(folders) + [1.3]), layout='constrained')
    curve = axes[-1, 0]
    axes[-1, 1].axis('off')
    for row, folder in enumerate(folders):
        angle = cleavage_angle(folder)
        label = describe(angle)
        shortening, load = [], []
        for path in frames(folder):
            with h5py.File(path, 'r') as f:
                x, conn, s = f['coordinate'][:], f['connectivity'][:], f['stress'][:]
                corners = x[conn]
                a, b = corners[:, 1]-corners[:, 0], corners[:, 2]-corners[:, 0]
                area = 0.5*np.abs(a[:, 0]*b[:, 1] - a[:, 1]*b[:, 0])
                shortening.append(1e4 - (x[:, 0].max() - x[:, 0].min()))
                load.append(-np.average(s[:, 0], weights=area)/1e6)
        curve.plot(np.array(shortening), load, label=label)
        with h5py.File(frames(folder)[-1], 'r') as f:
            x, conn = f['coordinate'][:]/1e3, f['connectivity'][:]
            pls, rate = f['plastic strain'][:], f['plastic strain-rate'][:]
            normal = f['weak plane normal'][:] if 'weak plane normal' in f else None
            time = float(np.ravel(f['time_sec'][()])[0])/YEAR
        message = f'{label:42s} compression at the end {load[-1]:5.0f} MPa'
        if normal is not None:
            a = np.radians(angle)
            start = np.array([-np.sin(a), np.cos(a)])
            turn = np.degrees(np.arccos(np.minimum(1, np.abs(normal @ start))))
            band = pls > 0.15
            if band.any():
                message += f'; cleavage turned {np.median(turn[band]):4.1f} deg in the bands, {np.median(turn[~band]):4.1f} outside'
        print(message)
        tri = mtri.Triangulation(x[:, 0], x[:, 1], conn)
        left, right = axes[row]
        im0 = left.tripcolor(tri, facecolors=pls, cmap='magma_r', vmin=0, vmax=0.5)
        im1 = right.tripcolor(tri, facecolors=np.log10(np.maximum(rate, 1e-17)), cmap='viridis', vmin=-15, vmax=-12)
        for ax in (left, right):
            ax.set_aspect('equal')
            ax.set_xlim(x[:, 0].min(), x[:, 0].max())
            ax.set_ylim(-4, x[:, 1].max() + 0.2)
        if normal is not None:
            # The cleavage of the element nearest each point of a grid, as a short stroke along the
            # plane: it has turned with the rock.
            centre = x[conn].mean(axis=1)
            for gx in np.arange(x[:, 0].min() + 0.25, x[:, 0].max(), 0.5):
                for gz in np.arange(-3.75, 0, 0.5):
                    k = np.argmin(np.hypot(centre[:, 0] - gx, centre[:, 1] - gz))
                    along = np.array([normal[k, 1], -normal[k, 0]])*0.18
                    left.plot([gx - along[0], gx + along[0]], [gz - along[1], gz + along[1]], c='teal', lw=0.8)
        left.set_title(f'{label}: plastic strain, {time/1e3:.0f} kyr', loc='left', fontsize=9)
        right.set_title('log10 plastic strain rate (1/s)', loc='left', fontsize=9)
        left.set_ylabel('z (km)')
    fig.colorbar(im0, ax=axes[:-1, 0], shrink=0.5)
    fig.colorbar(im1, ax=axes[:-1, 1], shrink=0.5)
    curve.set_xlabel('shortening (m)')
    curve.set_ylabel('mean horizontal\ncompression (MPa)')
    curve.legend(fontsize=8)
    fig.savefig('slate-cleavage.png', dpi=150)


if __name__ == '__main__':
    main()
