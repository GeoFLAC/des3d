---
sidebar_position: 6
slug: /tutorial/gravity
title: Gravity and initial stress
description: Start a column under gravity three ways, lithostatic, layered and unstressed, and see which stress each leaves.
---

# Gravity and initial stress

Every Earth model starts under its own weight, and the stress it starts with
decides much of what follows: whether faults are close to failure, how much the
surface moves in the first steps, how far the first frames are from
equilibrium. This tutorial puts a 10 km elastic column under gravity three
ways and checks each against the stress it should end with:

- **A.** one material, started from DES's default lithostatic stress;
- **B.** a lighter upper layer, started the same way;
- **C.** an unstressed column on which gravity is switched on, the way the
  [slope benchmarks](../../benchmarks/poromechanics/slopes/embankment.md) start.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Build | `make ndims=2` |
| Run time | under a second per run |
| Inputs | [`column.cfg`](/tutorial/gravity/column.cfg), [`layered.cfg`](/tutorial/gravity/layered.cfg), [`seed.cfg`](/tutorial/gravity/seed.cfg), [`settle.cfg`](/tutorial/gravity/settle.cfg) and [`check_column.py`](/tutorial/gravity/check_column.py), or the [bundle](/tutorial/gravity/gravity.zip) |
| Checked with | DynEarthSol `8349ddc` |

:::

## What you will learn

- What DES's default initial stress is, and when it is in equilibrium
- Why the density of the reference material matters
- How to start from an unstressed state and apply gravity as a load, with a
  restart
- How the two starts differ: an isotropic stress against one with
  σxx = ν/(1 − ν) σzz

## Prerequisites

[Your first model](./first-model.md) and
[Quasi-static with the explicit solver](./explicit-solver.md). Put the bundle
in a new directory inside the DynEarthSol checkout.

## The column

`column.cfg` is a 10 km × 10 km box of elastic rock, K = 50 GPa and
G = 30 GPa (Poisson's ratio ν = 0.25), density 2700 kg/m³, with 500 m
elements. The sides are rollers and the base is a roller, so the column can
only move up and down; the top is free.

```cfg
[control]
gravity = 10                    # m/s2, pointing down (-z)
characteristic_speed = 1e-9     # no boundary moves, so give the solver a speed scale (m/s)

[bc]
vbc_x0 = 1                      # roller sides: no horizontal motion
vbc_val_x0 = 0
vbc_x1 = 1
vbc_val_x1 = 0
vbc_z0 = 1                      # roller base: no vertical motion
vbc_val_z0 = 0
vbc_z1 = 0                      # free top

[ic]
initial_stress_option = 0       # lithostatic: sxx = szz = -rho g depth
```

No boundary moves, so the explicit solver has no speed from which to take its
pseudo wave speed: `characteristic_speed` supplies it (see
[the explicit-solver tutorial](./explicit-solver.md#how-the-explicit-solver-works)).
Each case runs 100 years, enough for the column to settle.

## Case A: the lithostatic start

With gravity on and `initial_stress_option = 0`, DES starts every element at an
isotropic stress equal to the weight of rock above its centre,
σxx = σzz = −ρ g × depth, using the density of the reference material
(`mat.mattype_ref`, material 0 by default). For a single material this is
already in equilibrium: the vertical stress grows with depth exactly as the
weight does, and nothing pushes sideways.

```bash
../dynearthsol2d column.cfg
```

## Case B: a lighter upper layer

`layered.cfg` makes the top 3 km a second, lighter material:

```cfg
[ic]
initial_stress_option = 0       # lithostatic, from the density of mat.mattype_ref
mattype_option = 1              # horizontal layers of materials
num_mattype_layers = 2
layer_mattypes = [1, 0]         # material 1 on top, material 0 below
mattype_layer_depths = [0.3]    # the interface at 0.3 * zlength = 3 km

[mat]
num_materials = 2
mattype_ref = 0                 # the initial stress uses material 0's density
rho0 = [2700, 2200]             # material 1 is lighter
```

The initial stress still uses 2700 kg/m³ everywhere, so it carries a weight
the upper layer does not have: 15 MPa too much from 3 km down. The column is
out of equilibrium at the first step and expands until σzz matches its true
weight.

```bash
../dynearthsol2d layered.cfg
```

## Case C: switch gravity on

To start without stress, first write a frame of an unstressed column without
gravity, then restart from it with gravity on. `seed.cfg` runs no steps and
writes frame 0:

```cfg
[sim]
modelname = seed
max_steps = 0                   # write frame 0 and stop

[control]
gravity = 0                     # no gravity yet

[ic]
initial_stress_option = 1       # a given homogeneous stress ...
initial_stress = [0, 0, 0]      # ... of zero
```

`settle.cfg` is `column.cfg` with three lines added to `[sim]`, which start it
from that frame (see [Restart](../../user-guide/running/restart.md)):

```cfg
[sim]
modelname = settle
is_restarting = yes             # start from a saved frame ...
restarting_from_modelname = seed
restarting_from_frame = 0       # ... frame 0 of the seed run
```

```bash
../dynearthsol2d seed.cfg
../dynearthsol2d settle.cfg
```

Gravity now acts on a column with no stress to hold it up, so it compresses
until the stress carries the weight.

## Compare

```bash
python3 check_column.py column layered settle --source ..
```

```text
column     szz - weight: rms  0.00 MPa, max  0.00 MPa;  sxx/szz = 1.000;  top of the column at z = +0.00 m
layered    szz - weight: rms  0.19 MPa, max  0.80 MPa;  sxx/szz = 1.015;  top of the column at z = +1.42 m
settle     szz - weight: rms  1.36 MPa, max  4.02 MPa;  sxx/szz = 0.328;  top of the column at z = -14.95 m
```

![σzz and σxx against depth in the three columns](../img/gravity/column-stress.png)

In all three, σzz ends as the weight of the rock above. What differs is σxx
and how far the surface moved.

- **A** never moves: its start is its end.
- **B** rises 1.42 m. The vertical stress relaxes by the extra weight it was
  given, and the column expands by that stress change over the constrained
  modulus K + 4G/3, which adds up to 1.42 m. σxx relaxes too, but only by
  ν/(1 − ν) = 1/3 of the change in σzz, so it stays close to isotropic.
- **C** sinks 15 m, the same integral for the full weight, and its σxx is
  a third of σzz: 0.328 here, and 0.332 with 250 m elements. A laterally
  confined elastic column under its own weight carries only ν/(1 − ν) of the
  vertical stress sideways.

The two starts are both in equilibrium, but they are different states. At the
base of the column, A has no shear stress at all, and C has a stress
difference σxx − σzz of 180 MPa, more than the cohesion of most rocks. Which
one a model should start from is a choice about the history of the rock, not a
numerical detail: an isotropic start suits rock that has had time to relax
under long-term creep; settling suits a fresh load on a rock that cannot creep,
as the slope tutorials assume. Once the rheology can yield, the choice decides
whether the first steps already fail.

## Exercises

- Refine case C to `resolution = 250` (both `seed.cfg` and `settle.cfg`) and
  check that σxx/σzz approaches 1/3.
- In case B, set `mattype_ref = 1` so the start uses the upper layer's
  density, and predict whether the column now rises or sinks, and by how much.
- Change `shear_modulus` to change Poisson's ratio, and compare the σxx/σzz
  of case C with ν/(1 − ν).

## Going further

- Deep models (`zlength` of hundreds of kilometres) can take the reference
  pressure from the PREM Earth model instead of a uniform density:
  `control.ref_pressure_option = 1` or `2`.
- With the PT solver, `ic.has_body_force_adjustment = yes` solves for an
  initial stress in equilibrium before the first step, so a case like B starts
  balanced instead of settling during the first steps.
- A homogeneous stress other than zero, for models without gravity, is
  [`initial_stress_option = 1`](../../user-guide/model-setup/initial-stress.md).
