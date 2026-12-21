"""Generate ../wedge-strength.svg: Mohr-Coulomb envelopes and stress-strain curves of the
materials of wedge-phi1.cfg and wedge-phi5.cfg.

(a) Peak and residual envelopes, tau = c + sigma_n tan(phi), of the brittle layer
    (30 -> 15 deg, 4 -> 0.4 MPa) and of the decollement (1 or 5 deg, 4 -> 0.4 MPa), with
    the Mohr circles at failure of the brittle layer at 1.5 km depth, sigma3 = rho g z.
(b) The brittle layer at 1.5 km shortened horizontally in plane strain: differential stress
    sigma1 - sigma3 = (N - 1) sigma3 + 2 c sqrt(N), N = (1 + sin phi)/(1 - sin phi), against
    the differential strain e1 - e3 = (sigma1 - sigma3)/(2G) + 2 kappa, with kappa the plastic
    strain DES stores (engineering plastic shear strain = 2 kappa).
(c) The decollement sheared on a horizontal plane under the normal stress at 3 km depth:
    tau = c + sigma_n tan(phi) against gamma = tau/G + 2 kappa.
Cohesion and friction angle change linearly with kappa from 0 to 0.1. Stresses positive in
compression here. Run: python3 make_wedge_strength.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

C = dict(bg='#F7F6F2', rock='#9A7B3F', dec1='#2F6FB0', dec5='#7C3AED', grey='#6B7280', txt='#374151')
RHO, G_ACC, G = 2600.0, 10.0, 30e9
PLS1 = 0.1
MPa = 1e6


def soft(k, a0, a1):
    return a0 + (a1 - a0) * np.clip(k / PLS1, 0, 1)


def nphi(phi_deg):
    s = np.sin(np.radians(phi_deg))
    return (1 + s) / (1 - s)


s3 = RHO * G_ACC * 1.5e3           # vertical stress at 1.5 km: 39 MPa
sn_dec = RHO * G_ACC * 3.0e3       # normal stress on the decollement at 3 km: 78 MPa

plt.rcParams.update({'font.family': 'sans-serif', 'font.size': 10.5, 'text.color': C['txt'],
                     'axes.labelcolor': C['txt'], 'xtick.color': C['txt'], 'ytick.color': C['txt'],
                     'axes.edgecolor': C['grey'], 'svg.fonttype': 'none'})
fig = plt.figure(figsize=(12, 9.2), facecolor=C['bg'])
grid = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])
axes = [fig.add_subplot(grid[0, :]), fig.add_subplot(grid[1, 0]), fig.add_subplot(grid[1, 1])]
for ax in axes:
    ax.set_facecolor(C['bg'])
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)

# (a) envelopes and Mohr circles
ax = axes[0]
sn = np.linspace(0, 140e6, 200)
for c, phi, col, lab in ((4e6, 30, C['rock'], 'brittle layer'), (4e6, 1, C['dec1'], 'decollement, 1°'),
                         (4e6, 5, C['dec5'], 'decollement, 5°')):
    phi1 = 15 if phi == 30 else phi
    ax.plot(sn / MPa, (c + sn * np.tan(np.radians(phi))) / MPa, color=col, lw=2, label=f'{lab}, peak')
    ax.plot(sn / MPa, (0.4e6 + sn * np.tan(np.radians(phi1))) / MPa, color=col, lw=2, ls='--',
            label=f'{lab}, residual')
for c, phi, ls in ((4e6, 30, '-'), (0.4e6, 15, '--')):
    s1 = nphi(phi) * s3 + 2 * c * np.sqrt(nphi(phi))
    t = np.linspace(0, np.pi, 100)
    ax.plot(((s1 + s3) / 2 + (s1 - s3) / 2 * np.cos(t)) / MPa, (s1 - s3) / 2 * np.sin(t) / MPa,
            color=C['rock'], lw=1, ls=ls, alpha=0.8)
    ax.plot([s3 / MPa, s1 / MPa], [0, 0], 'o', color=C['rock'], ms=3.5)
for x, txt, xy in ((s3 / MPa, 'σ₃ = ρgz at 1.5 km', (22, -8)), (67.3, 'σ₁ after softening', (67.3, -8)),
                   (130.9, 'σ₁ at peak', (130.9, -8))):
    ax.annotate(txt, (x, 0), xy, fontsize=9.5, color=C['grey'], ha='center', annotation_clip=False,
                arrowprops=dict(arrowstyle='-', color=C['grey'], lw=0.8))
ax.text(100, 47.5, 'Mohr circle at peak', fontsize=9.5, color=C['rock'], ha='center')
ax.text(53, 15.5, 'after softening', fontsize=9.5, color=C['rock'], ha='center')
ax.axvline(sn_dec / MPa, color=C['grey'], lw=0.8, ls=':')
ax.text(sn_dec / MPa + 1.5, 44, 'σₙ on the decollement\nat 3 km', fontsize=9.5, color=C['grey'], va='top')
ax.set_xlim(0, 140); ax.set_ylim(0, 60)
ax.set_aspect('equal')
ax.set_xlabel('normal stress σₙ (MPa, compression positive)', labelpad=34)
ax.set_ylabel('shear stress τ (MPa)')
ax.set_title('(a) Mohr–Coulomb: τ = c + σₙ tan φ', fontsize=11.5, color=C['txt'], loc='left')
ax.legend(fontsize=9, frameon=False, loc='upper left', ncol=3)

# (b) brittle layer, differential stress against strain
ax = axes[1]
k = np.linspace(0, 0.13, 400)
ds = (nphi(soft(k, 30, 15)) - 1) * s3 + 2 * soft(k, 4e6, 0.4e6) * np.sqrt(nphi(soft(k, 30, 15)))
e = np.concatenate([[0], ds / (2 * G) + 2 * k])
d = np.concatenate([[0], ds])
ax.plot(e * 100, d / MPa, color=C['rock'], lw=2.2)
ax.annotate(f'peak {ds[0] / MPa:.0f} MPa\nafter {ds[0] / (2 * G) * 100:.2f} % elastic strain',
            (ds[0] / (2 * G) * 100, ds[0] / MPa), (4, 96), fontsize=9.5, color=C['grey'],
            arrowprops=dict(arrowstyle='-', color=C['grey'], lw=0.8))
ax.annotate(f'residual {ds[-1] / MPa:.0f} MPa\nonce κ ≥ {PLS1:g}', (2 * PLS1 * 100 + 1, ds[-1] / MPa),
            (14, 52), fontsize=9.5, color=C['grey'], arrowprops=dict(arrowstyle='-', color=C['grey'], lw=0.8))
ax.annotate('softening: c and φ fall\nas κ grows from 0 to 0.1', (8, 62), (8.5, 75), fontsize=9.5, color=C['rock'],
            arrowprops=dict(arrowstyle='-', color=C['rock'], lw=0.8))
ax.set_xlim(0, 26); ax.set_ylim(0, 110)
ax.set_xlabel('strain ε₁ − ε₃ (%), elastic + 2κ')
ax.set_ylabel('differential stress σ₁ − σ₃ (MPa)')
ax.set_title('(b) Brittle layer at 1.5 km, shortened', fontsize=11.5, color=C['txt'], loc='left')

# (c) decollement, shear stress against shear strain
ax = axes[2]
for phi, col in ((1, C['dec1']), (5, C['dec5'])):
    tau = soft(k, 4e6, 0.4e6) + sn_dec * np.tan(np.radians(phi))
    g = np.concatenate([[0], tau / G + 2 * k])
    ax.plot(g * 100, np.concatenate([[0], tau]) / MPa, color=col, lw=2.2, label=f'φ = {phi}°')
    ax.text(25.5, tau[-1] / MPa + 0.4, f'{tau[-1] / MPa:.1f} MPa', fontsize=9.5, color=col, ha='right')
ax.set_xlim(0, 26); ax.set_ylim(0, 13)
ax.set_xlabel('shear strain γ (%), elastic + 2κ')
ax.set_ylabel('shear stress τ (MPa)')
ax.set_title('(c) Decollement at 3 km, sheared', fontsize=11.5, color=C['txt'], loc='left')
ax.legend(fontsize=9, frameon=False, loc='upper right')

fig.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'wedge-strength.svg')
fig.savefig(out, facecolor=C['bg'])
print('wrote', os.path.normpath(out), f'(peak {ds[0]/MPa:.1f}, residual {ds[-1]/MPa:.1f} MPa)')
