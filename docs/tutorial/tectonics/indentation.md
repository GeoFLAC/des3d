---
sidebar_position: 5
slug: /tutorial/indentation
title: "Map-view indentation: India and Asia"
description: Push a rigid India into a plastic Asia in a 2D map view with slant margins, and see how the eastern margins decide whether Asia escapes east or flows around the indenter.
---

# Map-view indentation: India and Asia

When India collided with Asia, Asia did not only thicken: blocks of it slid
east and south-east along great strike-slip faults, out of India's way.
Tapponnier and colleagues reproduced this "escape" by pushing a rigid
indenter into a layer of plasticine confined from above and below, with one
side left open. This tutorial builds the same experiment in DES: a 2D model
in **map view**, with no gravity, of an Asia whose outline is a polygon. Its
eastern margins are **slant boundaries**, and the model is run twice, with
one condition on one margin changed, to show how that margin decides where
Asia goes.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D, in map view |
| Build | `make ndims=2` |
| Run time | about 5 minutes per run on 12 threads, or 9 minutes each with the two runs side by side on 6 threads each, for 30 Myr |
| Inputs | [`escape.cfg`](/tutorial/indentation/escape.cfg), [`rotate.cfg`](/tutorial/indentation/rotate.cfg), [`asia.poly`](/tutorial/indentation/asia.poly) and [`check_indent.py`](/tutorial/indentation/check_indent.py), or the [bundle](/tutorial/indentation/indentation.zip) |
| Checked with | DynEarthSol `ad517c9` |

:::

## What you will learn

- How to set up a map-view model: no gravity, the second coordinate pointing
  north
- How to outline a polygonal domain in a `.poly` file and give its sides the
  slant-boundary flags `n0`–`n3`
- How the conditions on slant boundaries (free with the letters `ff`, or held
  along the normal with code `1`) control where material can leave
- How to read active faults from the plastic strain rate

## Prerequisites

[Your first model](../fundamentals/first-model.md) and
[Rifting a brittle crust: a core complex](./core-complex.md), for plasticity and
remeshing. [Making a complex mesh with `.poly` file](../../user-guide/model-setup/poly-meshes.md)
explains the `.poly` format. Put the bundle in a new directory inside the
DynEarthSol checkout.

## The model

![Asia in map view: the polygon, its six boundaries and their conditions](../img/indentation/setup.png)

### A map view

A 2D DES model lies in the x–z plane. Here x points east and z points north,
and the direction out of the plane is vertical. Two settings make that work:

```cfg
[control]
# A map view: no gravity, and the out-of-plane direction is vertical.
gravity = 0
surface_process_option = 0
```

With gravity off, z is just another horizontal direction, and DES switches
off its Winkler support at the base (it says so at startup). The model is in
plane strain: Asia cannot thicken, as in the plasticine experiments, where
plates above and below the layer kept it from thickening.

### The polygon

`asia.poly` lists six corners and six segments. Each segment's last number is
its boundary flag, which says which boundary condition it takes:

```text
6 1
0 0 1 16     # z0: the front of the Indian indenter
1 1 2 64     # n0: the Sunda margin
2 2 3 128    # n1: the western Pacific margin
3 3 4 2      # x1: the east
4 4 5 32     # z1: Siberia
5 5 0 1      # x0: the west
```

The box sides `x0`, `x1`, `z0` and `z1` (flags 1, 2, 16 and 32) must lie
along the axes. A side that does not, such as the two eastern margins, takes
one of the slant flags 64, 128, 256 and 512, for `n0` to `n3`, and DES works
out its normal from the starting mesh. `[mesh]` then reads the polygon:

```cfg
[mesh]
meshing_option = 90
poly_filename = asia.poly
xlength = 5000000.0
ylength = 0
zlength = 5500000.0
resolution = 100000
```

`xlength` and `zlength` are the extent of the polygon (it reaches from
1500 km south to 4000 km north). `ylength` is not used in 2D, but must be
given.

### Boundary conditions

India is the front `z0`, held in both components and moving north at
5 cm/yr. Siberia (`z1`) and the east (`x1`) are fixed, and the west (`x0`) is
a north–south line that Asia can slide along:

```cfg
[bc]
vbc_z0 = 3
vbc_val_z0 = 1.58444e-09   # 5 cm/yr north
vbc_z1 = 3
vbc_val_z1 = 0
vbc_x1 = 3
vbc_val_x1 = 0
vbc_x0 = 1
vbc_val_x0 = 0
```

The two runs differ only in the western Pacific margin `n1`. The Sunda
margin `n0` is free of stress in both: the letters `ff` leave its normal and
its tangent free, with zero traction on both.

| Run | `vbc_n0` (Sunda) | `vbc_n1` (western Pacific) |
| --- | --- | --- |
| `escape` | `ff`, values `[0, 0]` | `ff`, values `[0, 0]` |
| `rotate` | `ff`, values `[0, 0]` | `1`, value `0`: the normal held at 0, the tangent free |

Code `1` on a slant boundary holds the velocity along its outward normal and
leaves the rest free, so in `rotate` the Pacific margin can slide along
itself but neither opens nor closes, like a subduction zone that does not
retreat. See [Slant boundaries](../../user-guide/model-setup/boundary-conditions.md#slant-boundaries)
for the other codes and the letters.

### The material

With no gravity there is no confining pressure, so friction would add no
strength. Asia is instead a cohesive elasto-plastic material that weakens
with plastic strain, as plasticine does:

```cfg
[mat]
rheology_type = elasto-plastic
pls0 = [0]
pls1 = [0.3]
cohesion0 = [1e8]
cohesion1 = [2e7]
friction_angle0 = [0]
friction_angle1 = [0]
min_viscosity = 1e24
max_viscosity = 1e24
```

The cohesion falls from 100 to 20 MPa over a plastic strain of 0.3, so shear
bands, once started, keep weakening and localize into faults. The viscosity
limits are not used by this rheology, but DES caps the time step at
0.5 `min_viscosity` / shear modulus whatever the rheology, and the default
of 10¹⁸ Pa s would make the run 60 times longer.

### Time step and remeshing

`control.inertial_scaling = 1e4`, a tenth of the default, makes the time
step ten times longer. The model still reaches a quasi-static state
between steps, because nothing in it changes fast. India pushes the mesh
1500 km in 30 Myr, so the mesh is remeshed when its elements get too
distorted; `remeshing_option = 0` keeps every boundary in place, and
`smallest_size = 0.3` stops the new mesh refining below about half the
resolution, which would shorten the time step.

## Run

```bash
OMP_NUM_THREADS=6 ../dynearthsol2d escape.cfg
OMP_NUM_THREADS=6 ../dynearthsol2d rotate.cfg
```

Each run writes a frame every 1 Myr. Then

```bash
python3 check_indent.py escape rotate --frames 2 10 20 30 -o indentation.png
```

prints, for each run and frame, how far India has advanced, how fast and
which way the block just east of the indenter moves, and how far the centres
of the two margins have moved (azimuths in degrees clockwise from north),
and plots the figure below:

```text
escape    2 Myr: India advanced   101 km; block east of it  4.9 cm/yr toward  97 deg; centre of the Sunda margin moved   109 km toward   4 deg, of the Pacific margin    96 km toward  80 deg
escape   10 Myr: India advanced   501 km; block east of it  5.4 cm/yr toward  95 deg; centre of the Sunda margin moved   367 km toward  41 deg, of the Pacific margin   531 km toward  80 deg
escape   20 Myr: India advanced  1001 km; block east of it  7.0 cm/yr toward  95 deg; centre of the Sunda margin moved   754 km toward  46 deg, of the Pacific margin  1114 km toward  79 deg
escape   30 Myr: India advanced  1501 km; block east of it 10.0 cm/yr toward  98 deg; centre of the Sunda margin moved  1253 km toward  51 deg, of the Pacific margin  1796 km toward  80 deg
rotate    2 Myr: India advanced   100 km; block east of it  5.3 cm/yr toward 186 deg; centre of the Sunda margin moved   137 km toward 284 deg, of the Pacific margin    66 km toward 200 deg
rotate   10 Myr: India advanced   500 km; block east of it  4.8 cm/yr toward 172 deg; centre of the Sunda margin moved   455 km toward 254 deg, of the Pacific margin   464 km toward 201 deg
rotate   20 Myr: India advanced  1001 km; block east of it  4.0 cm/yr toward 149 deg; centre of the Sunda margin moved   752 km toward 241 deg, of the Pacific margin   951 km toward 201 deg
rotate   30 Myr: India advanced  1500 km; block east of it 13.5 cm/yr toward 149 deg; centre of the Sunda margin moved   979 km toward 235 deg, of the Pacific margin  1415 km toward 201 deg
```

## What to look for

![Plastic strain rate (the active faults) and speed with velocity arrows at 2, 10, 20 and 30 Myr, for the escape and the rotate runs](../img/indentation/indentation.png)

**A rigid wedge ahead of India.** In both runs, two shear bands start at the
corners of the indenter within the first 2 Myr and bound a triangle of Asia
that moves north with India as if part of it. The free-slip west side acts as
a mirror, so the model is half of a symmetric indenter twice as wide. This is
the dead zone of slip-line theory for a punch pressed into a plastic
material.

**`escape`: Asia moves east.** With both eastern margins free, everything
south of a long left-lateral fault, from the apex of the wedge to the eastern
side, slides east as one block (azimuth 95–98°), like Indochina and South
China along the Altyn Tagh and Kunlun faults. North of the fault Asia does
not move. Both margins move away from India: the Pacific margin 1800 km
east-north-east by 30 Myr. The block moves faster than India pushes,
5 cm/yr at first and 10 cm/yr by 30 Myr: as the wedge's eastern band turns
flatter, a small advance of the wedge pushes the block a long way east.
After about 15 Myr that band stops and the deformation at the west side
spreads into a broad zone where the wedge's apex slides along `x0`.

**`rotate`: Asia flows around the indenter.** Holding the Pacific margin
closes the way east. The block next to India now moves south (186° at
2 Myr), then south-east, swinging clockwise around India's eastern corner,
the analogue of the Eastern Himalayan Syntaxis, and leaves through the free
Sunda margin, which is pushed 1000 km out to the south-west. New faults
form one after another as the flow bends: an arc around the indenter at
2 Myr, bands near the corner at 10 and 20 Myr, and by 30 Myr one shear zone
that wraps around the corner, through which Asia flows at up to 13 cm/yr.

**The held margin slides along itself.** In `rotate`, the centre of the
Pacific margin moves 1400 km, always toward 201°, which is its own strike
(21°) the other way: code `1` lets it slide but never move off its line. In
`escape` the same margin moves toward 80°, nearly perpendicular to itself.

## Limits

- The model is plane strain: Asia cannot thicken. The real Tibetan plateau
  took up much of India's advance by thickening, which needs a 3D model or a
  thin-sheet model.
- A free margin lets Asia leave without resistance. Real margins resist: the
  Sunda and Pacific subduction zones retreat only as fast as their slabs
  allow. Here each margin either resists completely or not at all.
- At 100 km resolution a fault is two or three elements wide, about 300 km.
  The pattern of faults is right; their width is set by the mesh.

## Exercises

- Make India narrower: move corner 1 in `asia.poly` from 2500 km to 1500 km
  east, and see how the wedge, the escape fault and the speed of the escaping
  block change.
- Swap the roles of the margins: hold the Sunda margin with code `1` and
  free the Pacific one. Where does Asia go now?
- Halve the cohesion weakening (`cohesion1 = [6e7]`). Do the faults still
  localize, or does Asia deform everywhere?

## Next

[Convergent wedges](./accretionary-wedge.md) looks at a convergent margin in
cross section, and [Initial conditions from GWB](./gwb.md) shows how to set up
more complex geometries.
