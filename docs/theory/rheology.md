---
sidebar_position: 4.5
slug: /theory/rheology
title: Rheology
description: The material laws DES offers, how each updates the stress, the power-law creep viscosity, strain softening, the tension cut-off, the Duvaut–Lions regularization and how materials mix in an element.
---

# Rheology

Each element carries one rheology, chosen for the whole model by
`mat.rheology_type`, and per-material parameters given as lists, one value
per material. This page gives the laws and their parameters. How the stress
is integrated over a time step, the visco-elastic update and the
Mohr–Coulomb return, is in [Constitutive update](./solution-scheme/constitutive.md).

Sign convention: stress and strain are positive in tension. In 2D the
strain and stress have the components $xx$, $zz$ and $xz$.

## The rheologies

| `rheology_type` | Stress update |
| --- | --- |
| `elastic` | linear elasticity |
| `viscous` | linear viscous flow, with incompressibility enforced by the bulk modulus (experimental) |
| `maxwell` | elastic and viscous in series |
| `elasto-plastic` | elasticity with Mohr–Coulomb plasticity |
| `elasto-visco-plastic` | Maxwell or elasto-plastic, whichever gives the smaller stress |
| `elasto-plastic-rate-state-friction` | elasto-plastic, with the friction coefficient from [rate-and-state friction](./rsf/index.md) |
| `elasto-visco-plastic-rate-state-friction` | elasto-visco-plastic, with rate-and-state friction |
| `elasto-duvautlions` | elasto-plastic, with the [Duvaut–Lions](#duvaut-lions-regularization) relaxation of the plastic return |
| `elasto-visco-duvautlions` | elasto-visco-plastic, with the Duvaut–Lions relaxation |
| `elasto-duvautlions-rate-state-friction` | elasto-plastic with rate-and-state friction, with the Duvaut–Lions relaxation |
| `elasto-visco-duvautlions-rate-state-friction` | elasto-visco-plastic with rate-and-state friction, with the Duvaut–Lions relaxation |

Short aliases ending in `-rsf` are accepted for the four rate-and-state
types.

## Elasticity

The stress increment from a strain increment $\Delta\boldsymbol\varepsilon$ is

$$
\Delta\sigma_{ij} = 2G\,\Delta\varepsilon_{ij} + \lambda\,\Delta\varepsilon_{kk}\,\delta_{ij},
\qquad \lambda = K - \tfrac{2}{3}G,
$$

with the bulk modulus $K$ (`mat.bulk_modulus`) and shear modulus $G$
(`mat.shear_modulus`). With pore-fluid flow the update acts on the effective
stress; see [Poromechanics](./poromechanics.md).

In 2D, `mat.is_plane_strain = yes` keeps the out-of-plane strain at zero and
tracks the out-of-plane stress $\sigma_{yy}$, which then enters the plastic
yield test. Without it, the 2D update uses only the in-plane components.

With `mat.ti_stiffness`, the elastic stiffness of an elastic or Maxwell
material is transversely isotropic about an axis, and
`mat.ti_viscosity_ratios` makes the Maxwell viscosity anisotropic; see
[Material anisotropy](../user-guide/model-setup/anisotropy.md).

## Viscous flow and the creep law

`viscous`, `maxwell` and the visco-plastic rheologies take their viscosity
from a power-law creep law (Chen & Morgan, 1990):

$$
\eta = \tfrac{1}{4}\,\dot\varepsilon_{II}^{\,1/n - 1}
\left(\tfrac{3}{4}A\right)^{-1/n}
\exp\!\left(\frac{E + PV}{nRT}\right)\times 10^{6}\ \text{Pa s},
$$

where

| Symbol | Meaning | Parameter |
| --- | --- | --- |
| $n$ | stress exponent | `mat.visc_exponent` |
| $A$ | pre-exponential coefficient, in MPa$^{-n}$ s$^{-1}$ | `mat.visc_coefficient` |
| $E$ | activation energy, J/mol | `mat.visc_activation_energy` |
| $V$ | activation volume, m³/mol | `mat.visc_activation_volume` |
| $\dot\varepsilon_{II}$ | second invariant of the strain rate, at least $10^{-30}$ s⁻¹ | |
| $P$ | pressure, positive in compression: $-(\sigma_{xx}+\sigma_{yy}+\sigma_{zz})/3$ in 3D and in plane strain, $-\mathrm{tr}\,\boldsymbol\sigma/2$ otherwise in 2D | |
| $T$ | element temperature, the mean of its nodes, K | |
| $R$ | 8.3144 J/mol/K | |

The factor $10^6$ converts MPa s to Pa s. With $V > 0$, compression raises
the viscosity, as in the usual form of the law. The result is clipped to
[`mat.min_viscosity`, `mat.max_viscosity`] (defaults $10^{18}$ and
$10^{24}$ Pa s). A constant viscosity is obtained with
`min_viscosity = max_viscosity`, as in the
[Maxwell benchmark](../benchmarks/mechanics/maxwell.md).

The `viscous` rheology sets the deviatoric stress to
$2\eta\,\mathrm{dev}(\dot{\boldsymbol\varepsilon})$ and the mean stress to
$K$ times the volumetric strain. `maxwell` integrates elastic and viscous
deformation in series over the step; its relaxation time is $\eta/G$.

## Plasticity

`elasto-plastic` limits the stress by the Mohr–Coulomb shear criterion and a
tension cut-off,

$$
f_s = \sigma_1 - N_\phi\,\sigma_3 + 2c\sqrt{N_\phi},\qquad
f_t = \sigma_3 - \sigma_t,\qquad
N_\phi = \frac{1 + \sin\phi}{1 - \sin\phi},
$$

with $\sigma_1 \le \sigma_2 \le \sigma_3$ the principal stresses (so
$\sigma_1$ is the most compressive), cohesion $c$ and friction angle
$\phi$. The stress is admissible while $f_s \ge 0$ and $f_t \le 0$. Plastic
flow in shear follows the dilation angle $\psi$ through
$N_\psi = (1 + \sin\psi)/(1 - \sin\psi)$, which may differ from $\phi$
(non-associated flow). The tension cut-off is

$$
\sigma_t = \min\!\left(\texttt{mat.max\_tension},\ \frac{c}{\tan\phi}\right),
$$

or `max_tension` alone when $\phi = 0$. The return to the yield surface,
including the edge where two shear faces meet, is described in
[Constitutive update](./solution-scheme/constitutive.md).

### Strain softening

Cohesion, friction angle and dilation angle change linearly with the
accumulated plastic strain $\varepsilon_p$ between two values:

$$
c(\varepsilon_p) = \begin{cases}
c_0, & \varepsilon_p < \varepsilon_{p0}\\[2pt]
c_0 + \dfrac{\varepsilon_p - \varepsilon_{p0}}{\varepsilon_{p1} - \varepsilon_{p0}}\,(c_1 - c_0), & \varepsilon_{p0} \le \varepsilon_p < \varepsilon_{p1}\\[8pt]
c_1, & \varepsilon_p \ge \varepsilon_{p1}
\end{cases}
$$

and likewise for $\phi$ and $\psi$. The parameters are `mat.pls0` and
`mat.pls1` ($\varepsilon_{p0}$, $\varepsilon_{p1}$), `mat.cohesion0` and
`mat.cohesion1`, `mat.friction_angle0` and `mat.friction_angle1`, and
`mat.dilation_angle0` and `mat.dilation_angle1` (degrees). Equal start
and end values give a material without softening. Softening is what lets a
brittle layer localize into shear bands; see the
[shear-band benchmark](../benchmarks/geodynamics/localization.md).

## Elasto-visco-plastic

`elasto-visco-plastic` computes both a Maxwell stress and an elasto-plastic
stress from the same strain increment and keeps the one with the smaller
second invariant. Cold, strong regions are therefore limited by
plasticity and hot, weak regions by viscous creep, with no separate switch.
Plastic strain accumulates only in elements that take the elasto-plastic
stress.

## Duvaut–Lions regularization {#duvaut-lions-regularization}

The Mohr–Coulomb return does not depend on the strain rate. With strain
softening, a shear band then has no width of its own: it is as narrow as
the mesh lets it be, and it narrows each time the mesh is refined. The
`*-duvautlions` types add a relaxation time $\tau$
(`mat.duvaut_lions_time`, one value per material). They are a numerical
regularization: they let the stress overshoot the yield surface and relax
back over $\tau$, which gives a band a width set by $\tau$ and the loading
rate.

### The update

Each step, from the elastic trial stress $\sigma^{tr}$ and its
rate-independent return $\bar\sigma$, the stress becomes

$$
\sigma = (1 - w)\,\sigma^{tr} + w\,\bar\sigma,\qquad w = \frac{\Delta t}{\tau + \Delta t},
$$

and the plastic-strain increment of the return is scaled by $w$. With
$\tau = 0$, $w = 1$ and each type gives its plastic type bit for bit. Under
steady loading the overstress settles at $2G\tau\dot\kappa$, with $G$ the
shear modulus and $\dot\kappa$ the rate of the plastic strain DES stores. The
[simple-shear benchmark](../benchmarks/mechanics/duvaut-lions-simple-shear.md)
checks both against the Laghost recursion for six relaxation times.

Further rules:

- The initial equilibrium solve keeps the rate-independent return.
- With `control.has_shear_heating`, the heat includes the work of the
  overstress.
- With `mesh.conservative_material_remap`, $\tau$ is averaged over the
  material volume fractions of an element.
- In `elasto-visco-duvautlions` and its rate-and-state variant, a successful
  plastic return allows the Maxwell stress to lie outside the yield surface,
  but no farther than the relaxed plastic stress. If the plastic return
  fails, DES exits with code `54` unless the Maxwell stress lies on or
  inside the yield surface and has a smaller second invariant than the
  plastic candidate.
- The types work with the explicit and the PT solvers and with MPI. GPU
  builds refuse them, as untested, and a positive $\tau$ is refused with
  `mesh.force_balanced_stress_remap`, whose projection onto the yield
  surface would remove the overstress at each remesh.

### Choosing τ and the mesh

`examples/core-complex-dl.cfg` follows the recipe that `--help` gives:

1. Pick a target band width $W$ and set
   $\tau \approx W\,\Delta c / (2.3\,G\,V)$, with $\Delta c$ the cohesion
   lost by softening (`cohesion0 - cohesion1`) and $V$ the slip rate of the
   fault. The factor 2.3 was measured on that example
   ($\tau = 3.3\times10^8$ s and $V \approx 2\times10^{-9}$ m/s give
   $W \approx 1.15$ km), so treat the formula as a scaling.
2. Give elements of about $W/5$ wherever a fault may start: a refined zone
   (`mesh.meshing_option = 2`) around the initial weak zone, so that the
   band forms on fine elements from the start, and MMG refinement by plastic
   strain (`mesh.mmg_metric_refine_coeff`) to follow faults as they grow.
3. Stop the refinement at about $W/5$. Its floor is
   `sqrt(mesh.smallest_size) × mesh.mmg_remesh_defensive_tiny_ratio × mesh.resolution`.

A larger $\tau$ widens the band but raises the overstress, 12–19 MPa on
that example.

### What it achieves

On the core-complex example, the horizontal width of the main fault at
40–50 kyr:

| Element size | Without Duvaut–Lions | With $\tau = 3.3\times10^8$ s |
| --- | ---: | ---: |
| 250 m (fixed mesh) | 0.75 km | 1.38 km |
| 167 m (fixed mesh) | 0.52 km | 1.35 km |
| 125 m (fixed mesh) | 0.33 km | 1.16 km |
| 62.5 m (fixed mesh) | – | 0.83 km |
| the example's mesh, about 200–225 m on the fault | 0.48 km | 1.48 km |

The 125 m and 62.5 m runs come from the code before it was merged, the
others from the merged code. Between 250 and 167 m the band narrows by 31 %
without the regularization and by 2 % with it. On finer meshes it still
narrows, much less than without it. Duvaut–Lions therefore reduces the mesh
dependence of the band width; it does not remove it, and a band narrower
than about three elements across follows the mesh. The derivation and the
convergence study are in the theory note,
[`doc/duvaut-lions-note/`](https://github.com/GeoFLAC/DynEarthSol/tree/master/doc/duvaut-lions-note),
in the DynEarthSol repository.

## Several materials in one element

Let $w_m$ be the volume fraction of material $m$ in the element. When
material fractions are unavailable, DES estimates them from marker counts.

In a mixture of isotropic materials, DES solves for the reference bulk and
shear moduli together. The [spherical self-consistent model](https://github.com/GeoFLAC/DynEarthSol/blob/master/benchmarks/poromechanics/pore-storage.md#material-mixtures)
treats each material as a spherical inclusion in the effective medium.
It uses the same three-dimensional material law in plane strain. This
applies to dry and fluid-bearing mixtures. A single material retains its
input moduli.

Viscosity follows a harmonic mean, so a weak constituent can control the
element's deformation.

$$
\frac{1}{\eta_e} = \sum_m \frac{w_m}{\eta_m}.
$$

The strength parameters (cohesion, friction and dilation angles) and thermal
conductivity use arithmetic means with weights $w_m$. Solid specific heat
is weighted by mass. For material densities $\rho_m(T)$ and specific heats
$c_m$, the mixture's specific heat is

$$
c_s(T) = \frac{\sum_m w_m \rho_m(T)c_m}{\sum_m w_m \rho_m(T)}.
$$

Anisotropic stiffness, fluidity and transport tensors follow their own
rules, given in [Material anisotropy](../user-guide/model-setup/anisotropy.md#elements-with-several-materials).

## Parameters

| Parameter | Meaning | Default |
| --- | --- | --- |
| `mat.rheology_type` | rheology, see the table above | required |
| `mat.num_materials` | number of materials; lists take one value per material | 1 |
| `mat.bulk_modulus`, `mat.shear_modulus` | $K$, $G$ (Pa) | [128.2e9], [80.5e9] |
| `mat.visc_exponent`, `mat.visc_coefficient` | $n$, $A$ | [3.05], [1.25e-1] |
| `mat.visc_activation_energy`, `mat.visc_activation_volume` | $E$, $V$ | [3.76e5], [0] |
| `mat.min_viscosity`, `mat.max_viscosity` | viscosity limits (Pa s) | 1e18, 1e24 |
| `mat.pls0`, `mat.pls1` | plastic strain where softening starts and ends | [0], [0.1] |
| `mat.cohesion0`, `mat.cohesion1` | cohesion before and after softening (Pa) | [4e7], [4e6] |
| `mat.friction_angle0`, `mat.friction_angle1` | friction angle (°) | [30], [5] |
| `mat.dilation_angle0`, `mat.dilation_angle1` | dilation angle (°) | [0], [0] |
| `mat.max_tension` | upper limit of the tension cut-off (Pa) | 1e9 |
| `mat.duvaut_lions_time` | Duvaut–Lions relaxation time $\tau$ (s), for the `*-duvautlions` types | [0] |
| `mat.is_plane_strain` | plane-strain update in 2D | no |

Most models set their own values. All parameters are listed in the
[parameter reference](../reference/parameters.md).

## Reference

Chen, Y., & Morgan, W. J. (1990). A nonlinear rheology model for mid-ocean
ridge axis topography. *Journal of Geophysical Research*, 95(B11),
17583–17604.
