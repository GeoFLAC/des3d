---
sidebar_position: 8
slug: /user-guide/anisotropy
title: Material anisotropy
description: Make elastic stiffness, Maxwell viscosity, permeability and thermal conductivity transversely isotropic about an axis, or give the transport tensors in model coordinates.
---

# Material anisotropy

Four material laws can be anisotropic: elastic stiffness, Maxwell viscosity,
the intrinsic permeability of Darcy flow and thermal conductivity. Each can be
transversely isotropic (TI) about a symmetry axis: the same in every direction
of the plane normal to the axis and different along it. The two transport laws
also accept a tensor in model coordinates for any orientation or symmetry.

Each key turns on anisotropy for its own law, and a model without these keys
is isotropic. Every key takes one group of values for all materials or one
group per material, in material ID order.

| Key | Values | Law |
| --- | --- | --- |
| `mat.ti_axis` | `[x, y, z]`, default `[0, 0, 1]` | symmetry axis of the TI laws |
| `mat.ti_stiffness` | `[A, C, L, N, F]` (Pa) | elastic stiffness |
| `mat.ti_viscosity_ratios` | `[r1, r2, r3]` | Maxwell viscosity |
| `mat.ti_permeability_ratios` | `[in-plane, axial]` | permeability |
| `mat.permeability_factor_tensor` | `[xx, yy, zz, xy, xz, yz]` | permeability |
| `mat.ti_conductivity_ratios` | `[in-plane, axial]` | thermal conductivity |
| `mat.conductivity_factor_tensor` | `[xx, yy, zz, xy, xz, yz]` | thermal conductivity |

A 3D Maxwell material with all four TI laws:

```cfg
[control]
is_using_mixed_stress = no                       # TI rheology needs mixed stress off

[mat]
rheology_type = maxwell
ti_axis = [0, 0, 1]                              # vertical axis
ti_stiffness = [160e9, 200e9, 60e9, 75e9, 70e9]  # A, C, L, N, F in Pa; omit bulk_modulus and shear_modulus
ti_viscosity_ratios = [0.25, 0.5, 2]             # multipliers of the scalar Maxwell viscosity
ti_permeability_ratios = [1, 0.1]                # hydraulic_perm in the plane, a tenth of it along the axis
ti_conductivity_ratios = [1, 0.5]                # therm_cond in the plane, half of it along the axis
```

## The symmetry axis

`ti_axis` gives the axis in model coordinates, and DES normalizes it. In 2D
every axis lies in the x–z plane, and a nonzero y component stops the run.
`ti_axis` without one of the TI keys that use it also stops the run.

The axis is fixed in model coordinates. The stress rotates with the material
spin (the Jaumann rate), but the axis keeps its direction when layers fold or
blocks rotate. This suits a stiffness taken from a seismic model and
deformation with small rotations.

## Elastic stiffness

`ti_stiffness` lists Love's five TI stiffnesses in Pa, in the frame whose
direction 3 lies along the axis:

| Entry | A | C | L | N | F |
| --- | --- | --- | --- | --- | --- |
| Stiffness component | $C_{11} = C_{22}$ | $C_{33}$ | $C_{44} = C_{55}$ | $C_{66}$ | $C_{13} = C_{23}$ |

The values must give positive elastic energy: $A > N > 0$, $L > 0$ and
$F^2 < C(A-N)$. The isotropic limit is $A = C = \lambda + 2\mu$, $L = N = \mu$
and $F = \lambda$.

The stiffness also sets `mat.bulk_modulus` and `mat.shear_modulus` to its
Reuss averages, so the input must omit those two keys. The Reuss bulk modulus,

$$
K_R = \frac{(A-N)\,C - F^2}{(A-N) + C - 2F},
$$

is exact under hydrostatic stress. Mass scaling and the other scalar
estimates use these moduli, and the stress update uses the full tensor. TI
stiffness works with `rheology_type = elastic` and `maxwell`.

## Maxwell viscosity

`ti_viscosity_ratios` multiplies the scalar Maxwell viscosity (Pa s) in the
three volume-preserving modes of a TI dashpot:

| Ratio | Mode, in the axis frame |
| --- | --- |
| r1 | shear in the 13 and 23 components, which includes shear along planes normal to the axis |
| r2 | deformation within the plane normal to the axis: 12 shear and 11 − 22 extension |
| r3 | extension along the axis at constant volume |

`[1, 1, 1]` gives the scalar Maxwell law. A two-viscosity weak-plane model
changes only r1.

With stiffness $\mathbf{C}$ and dashpot fluidity $\mathbf{M}$, the material
law is

$$
\dot{\boldsymbol\varepsilon} = \mathbf{C}^{-1} : \dot{\boldsymbol\sigma} + \mathbf{M} : \operatorname{dev}\boldsymbol\sigma .
$$

DES evaluates the dashpot at the midpoint stress of the step. The axial mode
couples the axial and mean stresses through the normal block of the
stiffness. The time-step estimate uses a row-sum bound of the stiffness and
the smallest mode viscosity of the materials in each element. With
`control.has_shear_heating`, the viscous work density of a step is
$\Delta t\, \mathbf{s} : (\mathbf{M} : \mathbf{s})$, with $\mathbf{s}$ the
midpoint deviatoric stress, and DES deposits it as heat at the next physical
step.

TI viscosity requires `rheology_type = maxwell` and finite, positive
viscosity limits (`mat.min_viscosity` and `mat.max_viscosity`).

## Permeability and thermal conductivity

Each transport law multiplies its scalar property by a dimensionless,
symmetric, positive-definite tensor. The scalar properties are the intrinsic
permeability `mat.hydraulic_perm` (m²), which the fluid viscosity divides to
give the Darcy mobility, and the thermal conductivity `mat.therm_cond`
(W m⁻¹ K⁻¹). Give one of two forms for each law:

- `ti_permeability_ratios` or `ti_conductivity_ratios`: the multipliers
  $r_p$ in the plane normal to the axis and $r_a$ along it. For the unit axis
  $\mathbf{n}$ the tensor is $r_p\mathbf{I} + (r_a - r_p)\,\mathbf{n}\mathbf{n}^{\mathsf T}$.
- `permeability_factor_tensor` or `conductivity_factor_tensor`: six
  multipliers in model coordinates, `[xx, yy, zz, xy, xz, yz]`. A 2D model
  uses the xx, zz and xz components.

Giving both forms for one law stops the run. The pressure and temperature
updates use the same tensor in the diffusion term and in its explicit
stability bound. A prescribed outward Darcy flux and an insulated thermal
face keep their normal-flux conditions. The diffusion term of each law is in
[Poromechanics](../../theory/poromechanics.md) and
[Heat transport](../../theory/thermalevolution.md#discretization).

Two materials, each with its own axis:

```cfg
[mat]
num_materials = 2
rheology_type = maxwell
ti_axis = [0, 0, 1, 1, 0, 0]          # vertical in material 0, along x in material 1
ti_stiffness = [16e6, 20e6, 6e6, 7.5e6, 7e6, 30e6, 35e6, 10e6, 12e6, 9e6]
ti_viscosity_ratios = [0.25, 0.5, 2, 1, 0.5, 1.5]
hydraulic_perm = [1e-14, 1e-15]
ti_permeability_ratios = [1, 3, 1, 0.1]
therm_cond = [3, 2]
ti_conductivity_ratios = [3, 1, 2, 1]
```

## Elements with several materials

DES mixes tensors in model coordinates using material volume fractions.
If these are unavailable, it uses the fraction of markers of each material.

| Property | Mixture |
| --- | --- |
| TI stiffness | arithmetic (Voigt) mean |
| Maxwell fluidity | arithmetic mean; one common factor applies the viscosity limits to the harmonic mean of the material viscosities |
| thermal conductivity | arithmetic mean |
| permeability | harmonic mean in every direction: the mean of the inverse tensors, inverted |

For isotropic mixtures, DES solves jointly for the bulk and shear moduli
using the [spherical self-consistent model](../../theory/rheology.md#several-materials-in-one-element).
With the harmonic permeability, an
impermeable material keeps its element impermeable, and the element's fluid
viscosity scales the result. In an element that holds two layers, flow along
the layers adds in parallel and only flow across them adds in series, so the
element underestimates the permeability along the layers.

An element whose materials share one axis stays TI about that axis, and its
stress update has a closed form in the axis frame. An element that mixes
materials with different axes couples the modes, and DES solves a 6 × 6
system for its stress.

## Pore fluid

Saturated flow with TI stiffness uses the scalar Biot law with α = 1, which
is exact only for incompressible grains. With compressible grains, the Biot
coefficient of an anisotropic skeleton is the tensor
$\alpha_{ij} = \delta_{ij} - C_{ijkk}/(3K_s)$, and the axial and in-plane
couplings differ. DES therefore refuses `mat.bulk_modulus_s` and a
`mat.biot_coeff` other than 1 for porous materials with TI stiffness. TI
viscosity with isotropic stiffness keeps the general scalar Biot law.

## Requirements

TI rheology (`ti_stiffness` or `ti_viscosity_ratios`) requires:

- a non-MPI CPU executable;
- `rheology_type = elastic` or `maxwell`, and `maxwell` for TI viscosity;
- explicit mechanics: `control.has_PT = no` and
  `control.use_global_velocity_scaling = no`;
- `control.is_using_mixed_stress = no`, whose default is `yes`;
- `mat.is_plane_strain = yes` in 2D;
- with pore-fluid flow, `control.has_poroelastic_pressure_feedback = yes`,
  and with TI stiffness also incompressible grains (`biot_coeff = 1`, no
  `bulk_modulus_s`);
- no `control.has_thermal_pressurization` with TI stiffness;
- fully saturated pores (`mat.pore_saturation_option = [0]`).

The transport tensors run in every build. Permeability tensors also require
fully saturated pores. A GPU build accepts only one tensor shared by all
materials. DES stops at startup with a message when an input breaks one of
these requirements.

## Checks in DES

The residual-assembly material tests apply normal and tilted-axis strains.
They check stress relaxation in all three Maxwell modes against the discrete
midpoint solution, and that the closed-form update and the 6 × 6 solve give
the same stress in an element whose materials share one axis. The
directional transport check tests an off-diagonal flux, heat and fluid
conservation, and the decay of two exact modes. Run it from the DynEarthSol
checkout on a built executable:

```bash
python tests/functional/hydromechanics/check_anisotropic_transport.py ./dynearthsol2d OUTPUT --dimension 2
```
