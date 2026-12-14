---
sidebar_position: 4
slug: /tutorial/explicit-solver
title: Quasi-static with the explicit solver
description: See how inertial scaling, damping and the time-step limits of the explicit solver decide the accuracy and the cost of a quasi-static run.
---

# Quasi-static with the explicit solver

Most DES models, including every tectonic tutorial here, use the explicit
solver. It solves a slow problem as a dynamic one: each node carries an
inflated mass, forces are damped, and many small steps let stress waves
spread the load. This tutorial reruns the block of
[Your first model](./first-model.md) to show what the three controls do:
`inertial_scaling` sets how quasi-static the run is, the damping removes the
waves, and the time-step limits set the cost. A point monitor records what
happens between frames.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Build | `make ndims=2` |
| Run time | under a second per run |
| Inputs | [`explicit.cfg`](/tutorial/explicit-solver/explicit.cfg) and [`check_explicit.py`](/tutorial/explicit-solver/check_explicit.py), or the [bundle](/tutorial/explicit-solver/explicit-solver.zip) |
| Checked with | DynEarthSol `8349ddc` |

:::

## What you will learn

- How the explicit solver turns a slow problem into a dynamic one, and why
  that needs `inertial_scaling` to be large enough
- What the damping does, seen through a point monitor
- How to find which limit sets the time step, with `debug.dt`
- When to reach for the PT solver instead

## Prerequisites

[Your first model](./first-model.md): this tutorial uses its block, its
elastic solution and its output. Put the bundle in a new directory inside the
DynEarthSol checkout.

## The model

`explicit.cfg` is the block of the first tutorial with two additions. The
solver controls are written out at their defaults:

```cfg
[control]
gravity = 0
is_quasi_static = yes           # inflate the mass and damp, to reach equilibrium each step
inertial_scaling = 1e5          # pseudo wave speed = inertial_scaling * the wall speed
damping_option = 1              # damp each node's force against its velocity ...
damping_factor = 0.8            # ... with this strength (0 to 1)
dt_fraction = 1                 # take the largest stable step
```

and a [point monitor](../../user-guide/running/point-monitors.md) records the
velocity and stress in the middle of the block every 10 steps:

```cfg
[monitor]
output_prefix = explicit-monitor  # writes explicit-monitor_point_0.csv
enabled = yes
step_interval = 10
num_points = 1
points_x = [5000]               # the middle of the block
points_z = [-2500]
output_stress = yes
```

The monitor point follows the material, and the CSV has one row per record:
step, time, position, velocity and the three stress components.

## How the explicit solver works

Each step DES computes the force on every node from the stresses around it,
turns force into acceleration with the node's mass, and moves the node. For
a quasi-static problem the forces should balance at every moment, but an
explicit scheme only reaches balance through stress waves crossing the
model, and with the real density the stable step would be a fraction of a
second. DES therefore inflates the mass so that the waves travel at a pseudo
wave speed

$$
c = V \times \texttt{inertial\_scaling},
$$

where V is the largest boundary speed (or `characteristic_speed` when no
boundary moves). A wave crosses the block in L/c, and the step is about half
the time it takes to cross one element. Two conditions follow:

- the crossing time L/c must be much shorter than the time over which the
  loading changes, or the model is no longer quasi-static: here L/c is about
  3 years for `inertial_scaling = 1e5`, against a run of 1000 years;
- the larger `inertial_scaling`, the smaller the step, so the run costs more.

The damping takes energy out of the waves, so the model settles instead of
ringing. The [mass scaling](../../theory/solution-scheme/massscaling.md) and
[dynamic relaxation](../../theory/solution-scheme/dynamicrelaxation.md) pages
give the details.

## Run the reference

```bash
../dynearthsol2d explicit.cfg
python3 check_explicit.py explicit --source ..
```

```text
explicit       17402 steps  mean sxx   -252.9 MPa (solution -252.9), range   -252.9 ..   -252.8
```

This is the run of the first tutorial: 17,402 steps for 1000 years, and a
uniform stress that matches the solution.

## Exercise 1: lower `inertial_scaling`

Make two copies with `inertial_scaling` 10 and 100 times smaller. Each copy
needs its own `modelname` and monitor prefix:

```bash
for s in 1e4 1e3; do
  sed "s/^modelname = explicit .*/modelname = scaling-$s/;
       s/^inertial_scaling = 1e5 /inertial_scaling = $s /;
       s/^output_prefix = explicit-monitor/output_prefix = scaling-$s-monitor/" \
      explicit.cfg > scaling-$s.cfg
  ../dynearthsol2d scaling-$s.cfg
done
python3 check_explicit.py scaling-1e3 scaling-1e4 explicit --source ..
```

```text
scaling-1e3     1894 steps  mean sxx   -258.0 MPa (solution -252.9), range   -346.0 ..   -198.3
scaling-1e4     1894 steps  mean sxx   -253.2 MPa (solution -252.9), range   -255.6 ..   -251.3
explicit       17402 steps  mean sxx   -252.9 MPa (solution -252.9), range   -252.9 ..   -252.8
```

![Final σxx across the block for inertial_scaling 1e5, 1e4 and 1e3](../img/explicit-solver/explicit-scaling.png)

Two things happen.

- **Accuracy.** At `1e4` the crossing time is 30 years and the stress is
  still within about 1 % of the solution. At `1e3` it is 300 years, a third of the
  run: inertia and damping now carry part of the load, and σxx grows from
  −200 MPa at the fixed wall to −350 MPa at the pushing one, although its
  mean is still close.
- **Cost.** Both runs took 1,894 steps. Lowering `inertial_scaling` tenfold
  cut the step count tenfold once, and then not again. Another limit took over.

## Find the limit that sets the step

`debug.dt` prints every limit the step is the smallest of. Run one step of
the reference with it:

```bash
sed 's/^\[sim\]/[sim]\nmax_steps = 1/; s/^modelname = explicit .*/modelname = dbg/;
     s/^\[control\]/[debug]\ndt = yes\n\n[control]/' explicit.cfg > dbg.cfg
../dynearthsol2d dbg.cfg | grep "dt:"
```

```text
step #0  dt: 1.66667e+07 1.79769e+308 1.31749e+10 1.79769e+308 1.81486e+11 1.81486e+06 sec, ...
```

The numbers are, in order, the limits from viscous relaxation (Maxwell),
rate-and-state friction, heat diffusion, fluid diffusion, advection (no node
may move more than half an element) and the elastic pseudo waves;
1.8 × 10³⁰⁸ means the limit does not apply. The elastic limit,
1.8 × 10⁶ s, is the smallest and sets the step. At `inertial_scaling = 1e4`
it grows tenfold, to 1.8 × 10⁷ s, and now the Maxwell limit, 1.7 × 10⁷ s,
is smaller.

That Maxwell limit is 0.5 η_min / G. DES applies it to every material, even
an elastic one, with `mat.min_viscosity`, 10¹⁸ Pa s by default. In a
viscous model it is the real limit of how fast stress relaxes; in this
elastic block it only caps the step. Raising `min_viscosity` (to at most
`max_viscosity`) would lift the cap, but as Exercise 1 showed, a larger step
from a smaller `inertial_scaling` is only worth having while the run stays
quasi-static.

## Exercise 2: turn the damping off

```bash
sed 's/^modelname = explicit .*/modelname = no-damping/;
     s/^damping_option = 1 /damping_option = 0 /;
     s/^output_prefix = explicit-monitor/output_prefix = no-damping-monitor/' \
    explicit.cfg > no-damping.cfg
../dynearthsol2d no-damping.cfg
python3 check_explicit.py explicit no-damping --source ..
```

`check_explicit.py` also plots the velocity the monitor recorded, divided by
the wall speed V. At the middle of the block a quasi-static run moves at V/2.

![Velocity at the middle of the block, with and without damping](../img/explicit-solver/explicit-damping.png)

With the default damping the velocity settles at V/2 within about 60 years.
Without damping the stress waves never die out: the middle of the block
swings between moving backwards at 0.3 V and forwards at 1.3 V for the whole
run. The frames hide this. Every 100 years the stress happens to be within
0.2 % of the solution in both runs, because an elastic block keeps no memory
of its history. A material that does, a plastic one that yields on the peaks
of those waves, would not forgive it.

## When to use the PT solver

The explicit solver needs no matrix and handles large deformation, remeshing,
plasticity and changing contacts with the same small steps, which is why
long tectonic runs use it. Its cost is the step count. When the loading is
slow compared with any wave, and the physics has its own time scale (creep,
fluid flow, heat), the [pseudo-transient (PT) solver](./elastic.md) instead
iterates each physical step to equilibrium and can take steps of any size; see
[Choosing a mechanical solver](../../user-guide/numerical-controls/solver.md).

For models whose speed changes a lot over time, such as earthquake cycles,
`use_global_velocity_scaling = yes` sets c from the fastest-moving node
instead of the boundary speed; the
[rate-and-state tutorial](../tectonics/rsf/rate-state-friction.mdx) uses it.

## Next

[Gravity and initial stress](./gravity.md) adds the load every Earth model
starts with.
