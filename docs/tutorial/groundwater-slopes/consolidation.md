---
sidebar_position: 2
slug: /tutorial/consolidation
title: "Consolidation: a first groundwater model"
description: Turn on groundwater flow, load a saturated column, and follow the pressure drain away as Terzaghi predicts.
---

# Consolidation: a first groundwater model

Load wet soil and the water in its pores takes the load first. Only as the
water drains does the load pass to the grains, and the soil settles. This
tutorial builds that model in DES, a saturated 10 m column with a load on top
and drainage through the top, and follows it against Terzaghi's solution. It
introduces every key a groundwater model needs, which the slope tutorials
that follow use without explaining. The
[Terzaghi benchmark](../../benchmarks/poromechanics/poroelastic-consolidation/terzaghi.md)
checks the same problem more strictly; here the aim is to understand it.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Build | `make ndims=2` |
| Run time | about 30 s per run on two threads |
| Inputs | [`consolidation.cfg`](/tutorial/consolidation/consolidation.cfg) and [`check_consolidation.py`](/tutorial/consolidation/check_consolidation.py), or the [bundle](/tutorial/consolidation/consolidation.zip) |
| Checked with | DynEarthSol [`bdccf439`](https://github.com/GeoFLAC/DynEarthSol/commit/bdccf4396f9598dbfee658f14869b5f3edc5da9b) |

:::

## What you will learn

- Which keys turn on groundwater flow, and what each material property does
- How hydraulic boundary conditions (`hbc_*`) drain or seal a model
- What happens the instant a saturated soil is loaded, and how long draining takes
- Why permeability and the drainage path trade off against each other

## Prerequisites

The [fundamentals](../fundamentals/first-model.md), in particular the
[PT solver](../fundamentals/elastic.md), which this model uses. Put the
bundle in a new directory inside the DynEarthSol checkout.

## The model

A column 1 m wide and 10 m tall, with rollers on its sides and base, carries a
100 kPa load on its top. Water can leave only through the top. There is no
gravity, so the only pressure is the one the load makes.

### Turning the water on

```cfg
[control]
gravity = 0                     # only the load makes pressure
has_hydraulic_diffusion = yes   # Darcy flow of the pore water
has_PT = yes                    # equilibrium at every step: no elastic waves after the load
has_moving_mesh = no            # small strain: the mesh stays where it is
fixed_dt = 1                    # physical step, in seconds
```

`has_hydraulic_diffusion` adds a pore pressure at every node and lets water
flow by Darcy's law. Flow sets a real time scale, seconds to years, so the
model uses the [PT solver](../fundamentals/elastic.md) with a fixed physical
step instead of the explicit solver's tiny ones. The strains are small, so the
mesh can stay put.

### The soil and the water

```cfg
[ic]
porosity_by_mattype = [0.3]     # pore volume fraction

[mat]
rheology_type = elastic
bulk_modulus = [1e7]            # drained bulk modulus of the soil skeleton, Pa
shear_modulus = [1e7]           # Pa
bulk_modulus_s = [37e9]         # bulk modulus of the grains, Pa: Biot alpha = 1 - K/K_s
hydraulic_perm = [1.03e-12]     # intrinsic permeability, m2
fluid_rho0 = 1000               # water: density, kg/m3 ...
fluid_bulk_modulus = 2.17e9     # ... bulk modulus, Pa ...
fluid_visc = 1.002e-3           # ... and viscosity, Pa s
```

- `bulk_modulus` and `shear_modulus` are those of the **skeleton**, the
  grain framework with the water free to leave. This soft soil is several
  thousand times more compressible than its grains.
- `bulk_modulus_s` is the grains' own modulus. Together they give the
  **Biot coefficient** α = 1 − K/K_s, here 0.9997: almost all of the pore
  pressure pushes on the skeleton.
- Porosity and the moduli of water and grains give the **storage** S, how much
  water a unit of soil takes in per pascal of pressure at fixed volume.
- `hydraulic_perm` and `fluid_visc` set how easily water flows. Each soil can
  have its own permeability, so keep the brackets around `hydraulic_perm`.
  All soils share the same water. Give each water property as one number
  without brackets.

### Where water may go

```cfg
[bc]
hbc_x0 = 0                      # no water through the sides ...
hbc_x1 = 0
hbc_z0 = 0                      # ... or the base ...
hbc_z1 = 1                      # ... but the top drains: pore pressure held at 0
stress_bc_z1 = 3                # a vertical traction on the top ...
stress_val_z1 = -1e5            # ... of 100 kPa compression
```

Each side has a hydraulic code, like the velocity codes: `0` lets no water
through, `1` holds the pressure at its initial value (zero here), `2` holds it
at a prescribed value and `3` prescribes the flux; see
[Boundary conditions](../../user-guide/model-setup/boundary-conditions.md).

## What to expect

The moment the load arrives the water cannot leave, so the column responds
**undrained**: the pore pressure jumps by

$$
p_0 = \frac{\alpha/M}{S + \alpha^2/M}\,P \approx 99.7\ \text{kPa},
$$

where M = K + 4G/3 is the constrained modulus and P the load; p₀/P is
Skempton's coefficient B. Water then drains out through the top and the
pressure decays as a diffusion with coefficient

$$
c_v = \frac{k/\mu}{S + \alpha^2/M} = 0.0239\ \text{m}^2/\text{s},
$$

over the time scale H²/c_v, about 4200 s for the 10 m drainage path H.
Terzaghi's series gives the pressure at every depth and time. As the water
leaves, the load passes to the skeleton and the column settles, from the
undrained settlement to the drained one.

## Run and compare

```bash
../dynearthsol2d consolidation.cfg
python3 check_consolidation.py consolidation.cfg --source ..
```

```text
consolidation.cfg: alpha = 0.99973, c_v = 0.02391 m2/s, p0 = 99.66 kPa (B = 0.9966), drainage length 10 m, time scale length^2/c_v = 4182 s
  t =    600 s  T = 0.143  max |p - Terzaghi| = 0.099% of the load
  t =   1200 s  T = 0.287  max |p - Terzaghi| = 0.068% of the load
  ...
  t =   8400 s  T = 2.008  max |p - Terzaghi| = 0.001% of the load
```

The script reads the material and boundaries from the configuration, so it
also works for the variants below. The pore pressure is a nodal field,
`pore pressure`, in the frames and in ParaView.

## Exercise: drain it faster, two ways

Make one copy with four times the permeability, and one that drains through
its base as well:

```bash
sed 's/^modelname = consolidation/modelname = permeable/;
     s/^hydraulic_perm = \[1.03e-12\]/hydraulic_perm = [4.12e-12]/' consolidation.cfg > permeable.cfg
sed 's/^modelname = consolidation/modelname = two-sided/;
     s/^hbc_z0 = 0 /hbc_z0 = 1 /' consolidation.cfg > two-sided.cfg
../dynearthsol2d permeable.cfg
../dynearthsol2d two-sided.cfg
python3 check_consolidation.py consolidation.cfg permeable.cfg two-sided.cfg --source ..
```

![Pore pressure against depth, DES and Terzaghi, for the three columns](./img/consolidation/consolidation-pressure.png)

Four times the permeability makes c_v four times larger. Draining both ends
halves the longest path, to 5 m, which shortens H²/c_v four times too. Both
bring the time scale from 4200 s to 1050 s, and both match Terzaghi within
0.11 % of the load. The pressure profiles differ, one-sided against
symmetric, but the settlement does not:

![Degree of consolidation against time for the three columns](./img/consolidation/consolidation-settlement.png)

The two faster columns settle along the same curve, which hides one of them
in the plot. How fast soil consolidates depends on permeability and on the
square of the drainage path in the same way, which is why thin drainage
layers in a clay speed up its settlement so much.

## Next

The [slope benchmarks](../../benchmarks/poromechanics/slopes/slope.md) use the
same keys, with gravity, a `.poly` mesh and plasticity: rising groundwater,
rainfall and rapid drawdown load a slope until it slides, and DES is compared
with limit-equilibrium estimates.
