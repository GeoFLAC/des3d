---
sidebar_position: 3
slug: /tutorial/lithospheric-rift
title: "Thermal structure: a lithospheric rift"
description: Rift a cold and a warm lithosphere and see how the geotherm sets how deep faults reach and how high the rift flanks rise.
---

# Thermal structure: a lithospheric rift

The [core complex](./core-complex.md)
has no temperature: its strength is the same at every depth. Real lithosphere
gets weaker downward, because creep speeds up steeply with temperature, and
how fast it does so depends on its thermal history. This tutorial rifts the
same 150 km thick plate twice, once cold (100 Myr old) and once warm
(20 Myr old), and follows how the geotherm decides where it is brittle, where
it flows, how deep the faults reach and how high the rift flanks rise.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Build | `make ndims=2` |
| Run time | about 45 minutes per run on 8 threads, for 2 Myr; the comparison below needs only the first 1 Myr |
| Inputs | [`rift-cold.cfg`](/tutorial/lithospheric-rift/rift-cold.cfg), [`rift-warm.cfg`](/tutorial/lithospheric-rift/rift-warm.cfg), [`rifting-2d.poly`](/tutorial/lithospheric-rift/rifting-2d.poly) and [`check_rift.py`](/tutorial/lithospheric-rift/check_rift.py), or the [bundle](/tutorial/lithospheric-rift/lithospheric-rift.zip) |
| Checked with | DynEarthSol `8349ddc` |

:::

## What you will learn

- How DES sets the initial temperature, and how conduction evolves it
- How a temperature-dependent creep law and plasticity combine into a strength
  that changes with depth
- How the base floats isostatically, and why a hot plate floats higher
- How the geotherm sets the depth of faulting and the relief of a rift

## Prerequisites

[Rifting a brittle crust: a core complex](./core-complex.md), for plasticity,
weak zones and remeshing, and
[Gravity and initial stress](../fundamentals/gravity.md). Put the bundle in a
new directory inside the DynEarthSol checkout.

## The model

`rift-cold.cfg` is DES's `examples/rifting-2d.cfg` with comments. A 500 km
wide, 150 km deep domain holds a crust over a mantle, read from
`rifting-2d.poly`; [Making a complex mesh with `.poly` file](../../user-guide/model-setup/poly-meshes.md) explains the
format. Its sides pull apart at 10⁻⁹ m/s each, and a Gaussian seed
of plastic strain at 30 km depth in the middle starts the rift.
`rift-warm.cfg` differs in one line, the plate age.

### Temperature

```cfg
[ic]
# Temperature: temperature_option = 0 (the default) is half-space cooling,
#   T = Ts + (Tm - Ts) erf(depth / sqrt(4 kappa age)).
oceanic_plate_age_in_yr = 100e6 # the age that sets the geotherm

[mat]
heat_capacity = [ 1000 ]        # J/kg/K
therm_cond = [ 3.3 ]            # W/m/K
alpha = [ 3e-5 ]                # thermal expansion, 1/K: hot rock is lighter
```

With the default `temperature_option = 0`, the initial temperature is that of
a half-space that has cooled from `bc.mantle_temperature` (1600 K) for the
plate's age, under a surface held at `bc.surface_temperature` (273 K). DES
takes the diffusivity κ = k/(ρc) from the material of element 0. Heat
conduction (`control.has_thermal_diffusion`) is on by default, so the
temperature then evolves, and it moves with the rock as the mesh deforms;
[Thermal evolution](../../theory/thermalevolution.md) gives the equation and
[Cooling of a half-space](../../benchmarks/heat/half-space-cooling.md) checks
conduction alone.
Other starting geotherms, such as a continental one with radiogenic crust, are
`temperature_option` 1 to 3; see `--help` and
[Temperature](../../user-guide/model-setup/temperature.md).

### Strength

```cfg
[mat]
rheology_type = elasto-visco-plastic   # the weaker of a viscous and a plastic response
# Power-law creep (Chen & Morgan 1990), viscosity ~ A^(-1/n) * strain_rate^((1-n)/n) * exp(E/(n R T)):
visc_exponent = [ 3.05 ]        # n
visc_coefficient = [ 1.25e-1 ]  # A, in MPa^-n s^-1
visc_activation_energy = [ 3.76e5 ]   # E, J/mol: the viscosity falls steeply with T
max_viscosity = 1e24
min_viscosity = 1e19
# Mohr-Coulomb plasticity with cohesion softening:
cohesion0 = [ 4e7 ]
cohesion1 = [ 4e6 ]
friction_angle0 = [ 30 ]
```

Each element takes the weaker of two responses: viscous creep, whose
viscosity falls by orders of magnitude as the rock heats, and Mohr–Coulomb
yielding, whose strength grows with pressure. Near the surface, where it is
cold, creep is too stiff and the rock yields: it is brittle and faults. At
depth creep wins and the rock flows. The depth where they cross, the
brittle–ductile transition, follows the geotherm. `max_viscosity` and
`min_viscosity` bound the creep law. [Viscous flow and the creep
law](../../theory/rheology.md#viscous-flow-and-the-creep-law) and
[Elasto-visco-plastic](../../theory/rheology.md#elasto-visco-plastic) give the
laws.

### Isostasy

```cfg
[ic]
isostasy_adjustment_time_in_yr = 50e3   # let the column float to balance before t = 0
```

The base of the model rests on the Winkler foundation of the
[core complex](./core-complex.md#the-bottom-a-winkler-foundation). Before the
first step, DES lets the column settle on it for 50 kyr. Hot rock is
lighter, by `alpha` per kelvin, so the plate rises during this spin-up: in these runs the whole surface lifts by 3.6 km on the
cold plate and 5.1 km on the warm one. Only differences in elevation mean
anything, so the topography below is measured from the far field.

## Run

```bash
OMP_NUM_THREADS=8 ../dynearthsol2d rift-cold.cfg
OMP_NUM_THREADS=8 ../dynearthsol2d rift-warm.cfg
```

Each run writes a frame every 10 kyr and takes about 45 minutes on 8 threads
for its 2 Myr. Run them side by side if you have the cores. `check_rift.py`
works on a run still in progress, so you can compare them at 1 Myr, frame 100,
after about half an hour:

```bash
python3 check_rift.py rift-cold rift-warm --frame 100 --source ..
```

```text
rift-cold: plate age 100 Myr; kappa = 1.18e-06 m2/s; centre temperature within 3 K of half-space cooling; 1000 K at 68 km, 1300 K at 105 km depth
  at frame 10: viscosity at its cap (1e+24 Pa s) down to 36 km
  at 1.0 Myr: faults (plastic strain > 0.5) reach 33 km; rift floor -10.2 km, highest flank +6.3 km
rift-warm: plate age 20 Myr; kappa = 1.18e-06 m2/s; centre temperature within 4 K of half-space cooling; 1000 K at 30 km, 1300 K at 50 km depth
  at frame 10: viscosity at its cap (1e+24 Pa s) down to 13 km
  at 1.0 Myr: faults (plastic strain > 0.5) reach 18 km; rift floor -5.3 km, highest flank +2.3 km
```

## What to look for

![Temperature at the start and viscosity after 100 kyr at the rift centre, for the cold and the warm plate](../img/lithospheric-rift/rift-profiles.png)

**The geotherm.** Both plates start on half-space cooling profiles, within
4 K. The 1000 K isotherm lies at 68 km under the cold plate and at 30 km under
the warm one: the warm plate is cold only in its top few tens of kilometres.

**The strength.** After the first 100 kyr, once strain rates exist, the
viscosity shows where creep is too stiff to matter: at its cap of
10²⁴ Pa s, the cold plate down to 36 km and the warm plate only to 13 km.
Below that it falls by four orders of magnitude, within about 30 km on the
warm plate and over about 100 km on the cold one.

![Topography and plastic strain after 1 Myr of extension, cold and warm plate](../img/lithospheric-rift/rift-faults.png)

**The faults.** Plastic strain shows where the plates have faulted. On the
cold plate, a pair of conjugate faults cut down to 33 km and meet beneath the
rift. On the warm plate they reach only 18 km before the hot rock below
flows instead. In both, the faults stop a few kilometres below the depth
where the viscosity leaves its cap.

**The topography.** A thick, strong layer flexes and lifts the rift flanks: on the cold plate they stand 6.3 km above the far field and the rift
floor lies 10.2 km below it. The thin, weak layer of the warm plate makes a
shallower rift, 5.3 km deep, with flanks only 2.3 km high. After 2 Myr the
flanks are +5.9 and +2.1 km.

## Exercises

- Try an intermediate age, 50 Myr, and see where its fault depth and flank
  height fall between the two.
- Halve `visc_activation_energy` on the cold plate. Creep then depends less on
  temperature: does the brittle layer get thicker or thinner?
- Set `has_thermal_diffusion = no` and compare the warm plate after 2 Myr.
  Without conduction, the hot mantle that rises under the rift keeps its
  heat; with it, the rift cools from above.

## Next

[Convergent wedges](./accretionary-wedge.md) builds a brittle model pushed
from one side; [Initial conditions from GWB](./gwb.md) shows how to set up
temperature, materials and weak zones from a world description instead of
from configuration options.
