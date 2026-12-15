---
sidebar_position: 4
slug: /tutorial/vbc
title: Velocity boundary conditions (3D)
---

# Velocity boundary conditions (3D)

A side wall of a 3D model has three velocity components: its normal, a
horizontal tangent and a vertical tangent. Each wall can hold any of them,
so the walls can move apart and slide past each other at once. This page
sets up the oblique rift of `examples/oblique-rift-3d.cfg` in both input
forms. The full reference, in 2D and 3D and with tractions and support under
gravity, is in
[Velocity and traction boundary conditions](../usage/boundaryconditions).

## Oblique extension

The rift opens along x, and its walls slide along y:

| Wall | Along x | Along y | z |
| --- | --- | --- | --- |
| `x0` | 1 cm/yr toward −x | 0.5 cm/yr toward +y | free |
| `x1` | 1 cm/yr toward +x | 0.5 cm/yr toward −y | free |
| `y0`, `y1` | free | 0 | free |

Each x wall moves at about 27° (arctan 0.5) from the x axis.

With letters, each x wall holds its normal and horizontal tangent and leaves
the vertical free (`vvf`). The frame is (−x, −y, +z) on `x0` and
(+x, +y, +z) on `x1`, so the outward-positive values are the same on both
walls:

```cfg
[bc]
vbc_x0 = vvf
vbc_val_x0 = [3.17e-10, -1.59e-10, 0]   # m/s: 1 cm/yr along n = -x, 0.5 cm/yr toward +y
vbc_x1 = vvf
vbc_val_x1 = [3.17e-10, -1.59e-10, 0]   # m/s: 1 cm/yr along n = +x, 0.5 cm/yr toward -y
vbc_y0 = vff
vbc_val_y0 = [0, 0, 0]
vbc_y1 = vff
vbc_val_y1 = [0, 0, 0]
```

The example itself uses integer code `6`. It holds the normal at
`vbc_val_*` and the horizontal shear at `vbc_val_*_l`, both as velocities
along the global axes, and leaves z free:

```cfg
[bc]
vbc_x0 = 6
vbc_val_x0 = -3.17e-10     # x velocity (m/s)
vbc_val_x0_l = 1.59e-10    # y velocity (m/s)
vbc_x1 = 6
vbc_val_x1 = 3.17e-10
vbc_val_x1_l = -1.59e-10
vbc_y0 = 1
vbc_val_y0 = 0
vbc_y1 = 1
vbc_val_y1 = 0
```

The two inputs give the same conditions and the same run. The `[bc][side]`
lines that DES prints at startup show the same types and values for both,
except that a code prints a zero along a negative axis as `-0`. Run the
example from the DynEarthSol checkout:

```bash
./dynearthsol3d examples/oblique-rift-3d.cfg
```

## What else to know

- Both held components count toward the largest boundary speed, which sets
  the mass scaling and the time step.
- A [period table](./boundary-conditions.md#time-varying-velocity) scales the
  normal value only. The shear value stays constant.
- Integer codes `4`, `5` and `7` hold other combinations of the three
  components; see the
  [code table](./boundary-conditions.md#side-walls-x0-x1-y0-y1).
