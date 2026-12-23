---
sidebar_position: 5
slug: /tutorial/gwb
title: Initial conditions from Geodynamic World Builder
description: Set the initial temperature, materials and weak zone of a DES model from a Geodynamic World Builder world file
---

# Initial conditions from Geodynamic World Builder

The [Geodynamic World Builder](https://geodynamicworldbuilder.github.io/)
(GWB, Fraters et al. 2019) describes a model's starting state as a list of
features, continental and oceanic plates, subducting slabs, faults, mantle
layers and plumes, each with its own temperature and composition models, in
one JSON file, the *world*. DES can take three of its initial fields from a
world: the temperature, the material of every marker and the weak zone. The
same world then describes the model for DES and for other codes that read GWB,
such as ASPECT.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D and 3D |
| Build | `make ndims=2 usegwb=1` (and `ndims=3`), with GWB installed |
| Inputs | `examples/gwb-subduction.cfg`, `gwb-slab-3d.cfg`, `gwb-core-complex.cfg` and their `.wb` worlds, added by DynEarthSol #117 |
| Checked with | revision not recorded on this page |

:::

## What you will learn

- How the three option-936 inputs take the temperature, the materials and
  the weak zone from a world
- How a GWB fault becomes a DES weak zone, and the two GWB conventions that
  decide where
- Three examples: a 2D subduction zone, a 3D slab, and a 2D core complex whose
  weak zone alone comes from GWB

## Prerequisites

- ✅ GWB installed and DynEarthSol built with `usegwb=1`, as in
  [Building with GWB](../../user-guide/model-setup/gwb.md#building-with-gwb)
- ✅ Read [How it works](../../user-guide/model-setup/gwb.md#how-it-works) and
  [Writing a world for DES](../../user-guide/model-setup/gwb.md#writing-a-world-for-des): the options, and
  what a world must contain for DES
- ✅ For the figures: Python 3 with `numpy` and `matplotlib`

## Example 1: a 2D subduction zone


`examples/gwb-subduction.cfg` and `.wb`: a 600 × 200 km cross section of a
continental plate (35 km crust), an oceanic plate (7 km crust) and a slab
descending from x = 450 km to about 180 km depth, with GWB's plate and
mass-conserving slab temperatures, and a 12 km-thick fault along the slab top to
80 km, the plate interface. All three options are on; the materials are
0 oceanic crust, 1 continental crust and 2 mantle. The weak zone is Gaussian:

```cfg
weakzone_plstrain = 1
gwb_fault_is_gaussian = yes
weakzone_standard_deviation = 2.5e3   # the 12 km thickness is about 5 sigma
```

```bash
cd DynEarthSol/examples
../dynearthsol2d gwb-subduction.cfg
```

![The 2D subduction example at t = 0: the GWB temperature at every node, the material of every marker, and the plastic strain of the Gaussian plate-interface weak zone](../img/gwb/gwb-subduction.png)

The initial mesh has 5372 elements and 21 488 markers: 743 of oceanic crust,
2443 of continental crust and 18 302 of mantle. 154 elements lie in the fault,
with plastic strain from 1 at the slab top down to 0.06 at the fault's edges,
6 km away.
The ragged isotherms above the slab follow a step in the world's temperature
at the slab top: at x = 330 km it drops by 285 K within 1 km at 33 km depth,
from the overriding plate's geotherm to the cold slab, and the 5 km mesh
samples that step. The example runs 100 kyr with fixed walls in about 8 s on
4 threads: it shows the initial fields rather than subduction.

## Example 2: a weak zone alone, in a core complex


`examples/gwb-core-complex.cfg` is the bundled `core-complex.cfg`, the model of
[the core-complex tutorial](./core-complex.md), with only its seed
fault taken from a world. Temperature and the single material stay DES's own:

```cfg
[ic]
weakzone_option = 936
weakzone_plstrain = 0.5
gwb_filename = gwb-core-complex.wb
```

```json
{"model":"fault", "name":"seed fault", "min depth":5e3, "max depth":10e3,
 "coordinates":[[47.113e3,-100e3],[47.113e3,100e3]], "dip point":[0,0],
 "segments":[{"length":12e3, "thickness":[2.08e3], "angle":[60]}]}
```

The fault reproduces the planar weak zone of `core-complex.cfg`: the plane
through (50 km, 0) dipping 60° toward −x, between 5 and 10 km deep, with the
1.2 km horizontal half-width as a 2 × 1.2 × sin 60° = 2.08 km thickness. Both
[fault conventions](../../user-guide/model-setup/gwb.md#faults) are at work: the trace is where the plane reaches the
5 km `min depth`, and the 12 km segment is longer than the 10 − 2.08 km it
must reach.

![core-complex.cfg with its planar weak zone, and gwb-core-complex.cfg with the GWB fault: the same 16 weak elements on the same mesh](../img/gwb/gwb-core-complex.png)

The two runs start from the same mesh, refined by MMG around the same 16 weak
elements, and stay identical: frame 3 matches bit for bit.

## Example 3: a 3D slab


`examples/gwb-slab-3d.cfg` and `.wb`: a 200 × 100 × 100 km box with a
continental plate (30 km crust) for x < 150 km, an oceanic plate (7 km crust)
beyond, a slab dipping from the trench at x = 150 km, and a 10 km-thick fault
along its top to 60 km depth. The slab steepens from 0° to 45° and ends inside
the box, its top at x ≈ 29 km and 64 km depth. In 3D the world has no cross
section.

```bash
../dynearthsol3d gwb-slab-3d.cfg
```

![A vertical section through the 3D example at y = 50 km: the temperature at the nodes, and the markers by material with the weak elements of the fault](../img/gwb/gwb-slab-3d.png)

The mesh has 10 118 elements and 40 472 markers (2646 oceanic crust, 6069
continental crust, 31 757 mantle); 654 elements lie in the fault. The front and
back faces are free slip: left free, they bulge outward, since the plates and
the slab weigh differently and no one reference pressure holds them all. The
example runs 5 kyr in about 7 s on 4 threads. Run it longer and the dense slab
sinks along the weak interface at velocities far above the 3.15 cm/yr push, and
the mesh is remeshed often.
