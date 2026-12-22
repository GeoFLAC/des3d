"""Generate ../wedge-strength.svg: the Mohr-Coulomb failure of the brittle layer of
wedge-phi1.cfg and wedge-phi5.cfg. The envelope tau = c + sigma_n tan(phi) of the intact rock
(4 MPa, 30 deg) with its cohesion intercept and friction angle, the Mohr circle at failure at
1.5 km depth with sigma3 = rho g z, and, dashed, the envelope after softening (0.4 MPa, 15 deg).
Stresses positive in compression. Run: python3 make_wedge_strength.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

C = dict(bg='#F7F6F2', rock='#9A7B3F', grey='#6B7280', txt='#374151')
MPa = 1e6
s3 = 2600.0 * 10.0 * 1.5e3             # vertical stress at 1.5 km: 39 MPa
phi0 = np.radians(30)
n = (1 + np.sin(phi0)) / (1 - np.sin(phi0))
s1 = n * s3 + 2 * 4e6 * np.sqrt(n)     # sigma1 at failure: 131 MPa

plt.rcParams.update({'font.family': 'sans-serif', 'font.size': 11, 'text.color': C['txt'],
                     'axes.labelcolor': C['txt'], 'axes.edgecolor': C['grey'], 'svg.fonttype': 'none'})
fig, ax = plt.subplots(figsize=(8, 4.6), facecolor=C['bg'])
ax.set_facecolor(C['bg'])
for side in ('top', 'right'):
    ax.spines[side].set_visible(False)

sn = np.linspace(0, 140e6, 200)
ax.plot(sn / MPa, (4e6 + sn * np.tan(phi0)) / MPa, color=C['rock'], lw=2.2,
        label='failure envelope, intact rock')
ax.plot(sn / MPa, (0.4e6 + sn * np.tan(np.radians(15))) / MPa, color=C['rock'], lw=1.6, ls='--',
        label='failure envelope after softening')
t = np.linspace(0, np.pi, 100)
ax.plot(((s1 + s3) / 2 + (s1 - s3) / 2 * np.cos(t)) / MPa, (s1 - s3) / 2 * np.sin(t) / MPa,
        color=C['grey'], lw=1.4)
ax.plot([s3 / MPa, s1 / MPa], [0, 0], 'o', color=C['txt'], ms=5)
ax.text(s3 / MPa - 2, 1.5, 'σ₃', fontsize=13, ha='right')
ax.text(s1 / MPa + 2, 1.5, 'σ₁', fontsize=13, ha='left')
ax.text((s1 + s3) / 2 / MPa + 22, (s1 - s3) / 2 / MPa + 1, 'Mohr circle at failure', fontsize=11,
        color=C['grey'], ha='left')
ax.annotate('c', (0, 4), (-7, 12), fontsize=13, color=C['rock'], annotation_clip=False,
            arrowprops=dict(arrowstyle='-', color=C['rock'], lw=0.8))
arc = np.linspace(0, phi0, 30)
ax.plot(22 * np.cos(arc), 4 + 22 * np.sin(arc), color=C['rock'], lw=0.9)
ax.plot([0, 28], [4, 4], color=C['rock'], lw=0.9, ls=':')
ax.text(24, 9.5, 'φ', fontsize=13, color=C['rock'])
ax.set_xlim(0, 140); ax.set_ylim(0, 75)
ax.set_aspect('equal')
ax.set_xticks([]); ax.set_yticks([])
ax.set_xlabel('normal stress σₙ (compression positive)', labelpad=8)
ax.set_ylabel('shear stress τ')
ax.set_title('Mohr–Coulomb: slip when τ = c + σₙ tan φ', fontsize=12.5, color=C['txt'], loc='left')
ax.legend(fontsize=10.5, frameon=False, loc='upper left')

fig.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'wedge-strength.svg')
fig.savefig(out, facecolor=C['bg'])
print('wrote', os.path.normpath(out))
