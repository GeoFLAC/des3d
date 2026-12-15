---
sidebar_position: 1
slug: /tutorial/first-model
title: Your first model
description: Write a configuration from scratch, run it, read the output, and check the result against an elastic solution.
---

# Your first model

The [Quickstart](../../getting-started/quickstart.md) runs a finished
example. This tutorial builds one from nothing: an elastic block, 10 km wide
and 5 km thick, shortened by pushing its left wall. You will write each
section of the configuration, run it, find the output, and check the stress
DES computes against the elastic solution. Finally you will change a boundary
condition and see the stress field respond.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Build | `make ndims=2` |
| Run time | under a second |
| Inputs | [`first-model.cfg`](/tutorial/first-model/first-model.cfg) and [`check_block.py`](/tutorial/first-model/check_block.py), or the [bundle](/tutorial/first-model/first-model.zip) |
| Checked with | DynEarthSol `8349ddc` |

:::

## What you will learn

- How a DES configuration is organized, and what each section sets
- How velocity boundary conditions load a model
- Which files a run writes, and how to look at them in ParaView or Python
- How to check a result against a solution you can write down

## Prerequisites

- DynEarthSol built in 2D, `make ndims=2`; see
  [Installation](../../getting-started/installation.md)
- Python 3 with `numpy`, `h5py` and `matplotlib`, and optionally
  [ParaView](https://www.paraview.org/) 5.11 or newer

Make a new directory inside the DynEarthSol checkout and put the two files of
the bundle in it:

```bash
mkdir first-model && cd first-model
# download first-model.cfg and check_block.py here, or unzip first-model.zip
```

## The configuration

A configuration is a text file of `key = value` lines grouped in sections.
A `#` starts a comment. Every key has a default, and `../dynearthsol2d --help`
lists them all with their meaning; a misspelled or retired key stops the run
at startup. Here is the whole of `first-model.cfg`, section by section.

### `[sim]`: what to run and what to write

```cfg
[sim]
modelname = block               # output files are block.*
max_time_in_yr = 1000           # run for 1000 years
output_time_interval_in_yr = 100   # write a frame every 100 years
has_output_during_remeshing = no
is_outputting_averaged_fields = no
```

The run stops at `max_time_in_yr` (or at `max_steps`, whichever comes first)
and writes a frame every `output_time_interval_in_yr`.

### `[mesh]`: the domain and its elements

```cfg
[mesh]
meshing_option = 1              # a rectangular box, roughly uniform elements
xlength = 10e3                  # 10 km wide
ylength = 10e3                  # read but unused in 2D
zlength = 5e3                   # 5 km thick; the top is z = 0, the base z = -5 km
resolution = 500                # element size, in metres
remeshing_option = 0            # no boundary restoration (no remeshing happens here)
```

DES works in SI units: metres, seconds, pascals, kilograms. The top of the box
is at z = 0 and z points up, so depths are negative. `meshing_option = 1`
fills the box with triangles of about `resolution`; later tutorials refine a
zone (`meshing_option = 2`) or read the outline from a
[`.poly` file](../../user-guide/model-setup/poly-meshes.md).

### `[control]`: the physics switched on

```cfg
[control]
gravity = 0                     # no gravity, so the wall alone loads the block
surface_process_option = 0      # no erosion or deposition
```

Everything else keeps its default. In particular the mechanics are solved
**explicitly**: DES treats the problem as a slow dynamic one with an inflated
mass and strong damping, and takes many small steps. The
[explicit-solver tutorial](./explicit-solver.md) explains those defaults;
the [elastic](./elastic.md) and [Maxwell](./maxwell.md) tutorials use the
pseudo-transient (PT) solver instead.

### `[bc]`: how the block is loaded

```cfg
[bc]
vbc_x0 = 1                      # left wall: normal velocity fixed ...
vbc_val_x0 = 1e-9               # ... at +1e-9 m/s (about 3 cm/yr), pushing right
vbc_x1 = 1                      # right wall: normal velocity fixed ...
vbc_val_x1 = 0                  # ... at zero
vbc_z0 = 1                      # base: vertical velocity fixed at zero, free to slide
vbc_val_z0 = 0
vbc_z1 = 0                      # top: free surface
surface_temperature = 273
mantle_temperature = 273
```

Each side of the box has a velocity code. `x0` and `x1` are the left and right
walls, `z0` the base and `z1` the top. Code `1` fixes the normal velocity at
`vbc_val_*` and leaves the other components free; `0` leaves the side free;
`3` fixes all components. So the left wall pushes right at 10⁻⁹ m/s, the right
wall does not move, the base is a frictionless floor, and the top is free.
The full list of codes is in `--help` and in
[Boundary conditions](../../user-guide/model-setup/boundary-conditions.md).

### `[ic]` and `[mat]`: the starting state and the material

```cfg
[ic]
weakzone_option = 0             # no weak zone

[mat]
rheology_type = elastic
rho0 = [2700]                   # density, kg/m3
bulk_modulus = [50e9]           # K, Pa
shear_modulus = [30e9]          # G, Pa
```

Material properties are lists, one entry per material; this model has one.

## Run

```bash
../dynearthsol2d first-model.cfg
```

The run takes under a second. It prints three warnings, which are expected
here: with no gravity, DES turns off the Winkler foundation and water loading,
and with one material it uses the simplest marker replenishment.

## Output

| File | Contents |
| --- | --- |
| `block.save.000000.vtkhdf` … `000010` | 11 frames, every 100 years, of all fields; any of them can also be [restarted](../../user-guide/running/restart.md) from |
| `block.info` | one line per frame: frame, step, time (s), time step (s), wall time (s), nodes, elements, boundary segments |
| `block.manifest` | how and where the run was built and run |

The last line of `block.info` reads about

```text
    10     17402  3.155819e+10  1.8121e+06  ...  127  214  38
```

1000 years took 17,402 steps of about 21 days each: a small time step is the
price of the explicit solver.

**ParaView** opens the `.vtkhdf` frames directly: in File → Open, pick the
numbered `block.save.*.vtkhdf` files, which ParaView groups as one time series,
press Apply, and colour by `stress` with component `0` (σxx).
[Visualizing outputs](../../getting-started/visualize.md) has more, including
`2vtk.py` for older viewers.

**Python** reads them with the `Dynearthsol.py` reader in the DES checkout:

```python
import sys
sys.path.insert(0, "..")
from Dynearthsol import Dynearthsol

des = Dynearthsol("block")
stress = des.read_field(des.frames[-1], "stress")   # per element: sxx, szz, sxz
print(stress[:, 0].mean())                          # about -2.5e8 Pa
```

## Check against the elastic solution

With a frictionless base and a free top, nothing resists the block vertically,
so σzz = 0. Plane strain forbids strain along y. Elasticity then gives a
uniform horizontal stress

$$
\sigma_{xx} = \frac{4G\,(K + G/3)}{K + 4G/3}\,\varepsilon_{xx},
\qquad
\varepsilon_{xx} = -\frac{V t}{L},
$$

with V the wall speed and L = 10 km the width. `check_block.py` compares the
mean σxx of every frame with it:

```bash
python3 check_block.py --source ..
```

```text
t =    100 yr  sxx =   -25.28 MPa (expected   -25.25), szz max |0.164| MPa, sxx spread 0.375 MPa
...
t =   1000 yr  sxx =  -252.87 MPa (expected  -252.47), szz max |0.061| MPa, sxx spread 0.098 MPa
largest difference from the solution: 0.16% of the final stress
```

![σxx against time: DES and the elastic solution](../img/first-model/block-stress.png)

The stress is uniform to within 0.1 MPa and σzz stays near zero. The 0.16 %
difference is not an error of the solver: DES follows the moving mesh, so it
accumulates the logarithmic strain ln(1 − Vt/L), which is 0.16 % larger than
Vt/L at 1000 years.

## Exercise: hold the base

Copy the configuration, give the copy a new `modelname`, and fix the base in
both directions with `vbc_z0 = 3`:

```bash
sed 's/^modelname = block /modelname = block-noslip /; s/^vbc_z0 = 1 /vbc_z0 = 3 /' \
    first-model.cfg > noslip.cfg
../dynearthsol2d noslip.cfg
```

![σxx at 1000 years with a free-slip base and a no-slip base](../img/first-model/block-sxx.png)

The base now holds the block back. Stress concentrates in the lower left
corner, where the pushed wall meets the fixed floor (here more than 800 MPa,
three times the free-slip value), and falls to a few tens of MPa near the base
on the right. `check_block.py` no longer applies: the solution above assumed a
frictionless base.

## Next

- [Looking at results in ParaView](./paraview.md) goes further with the output:
  time series, velocity arrows, deformed layers and profiles.
- [Elastic loading and equilibrium](./elastic.md) loads a small cell with a
  traction and solves it with the PT solver.
- [Quasi-static with the explicit solver](./explicit-solver.md) explains the
  inflated mass, the damping and the time step this run used.
