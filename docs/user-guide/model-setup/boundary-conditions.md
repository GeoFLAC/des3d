---
sidebar_position: 3
slug: /usage/boundaryconditions
---

# Velocity and traction boundary conditions {#boundary-conditions}

A box model has six sides: `x0`/`x1` (west/east), `y0`/`y1` (south/north,
3D only) and `z0`/`z1` (bottom/top). A mesh with other planar boundaries can
add up to four more, `n0`–`n3` (see [Slant boundaries](#slant-boundaries)).
Each side takes its own conditions in the `[bc]` section, and three kinds of
condition act together:

- **Velocity**: `vbc_*` holds velocity components at given values.
- **Traction**: a `t` letter in `vbc_*`, or `stress_bc_*` with an integer
  code, applies a force per unit area.
- **Support under gravity**: a side whose normal is free carries the pressure
  of the rock or water beyond it, so a free side under gravity is not a
  traction-free side (see
  [Support under gravity](#automatic-boundary-support-under-gravity)).

`vbc_*` takes one letter per velocity component of the side, or an integer
code. Both forms go into the same table of conditions, and DES prints it at
startup with one line per side:

```text
[bc][side] name=x0 frame=-x,-y,+z types=vff values=1e-09,0,0 normal_follows_period=1 taper=0 support=0 max_speed=1e-09 release_time=none stress=none
```

`types` lists the letters in the order of `frame`, and `values` their values.
Check these lines when you set up a model.

## Side frames

Letters and their values refer to a frame attached to each side: the outward
normal $\mathbf n$, a horizontal tangent $\mathbf t_h$ and a second tangent
$\mathbf t_v$. In 3D, $\mathbf t_h = \mathbf{up}\times\mathbf n$ with $+z$ up,
and $+x$ on the top and bottom, where that product vanishes. The right-hand
rule gives $\mathbf t_v = \mathbf n\times\mathbf t_h$. In 2D each side keeps
its normal and the tangent in the x–z plane.

| Side | 3D frame $(\mathbf n, \mathbf t_h, \mathbf t_v)$ | 2D frame |
| --- | --- | --- |
| `x0` | (−x, −y, +z) | (−x, +z) |
| `x1` | (+x, +y, +z) | (+x, +z) |
| `y0` | (−y, +x, +z) | |
| `y1` | (+y, −x, +z) | |
| `z0` | (−z, +x, −y) | (−z, +x) |
| `z1` | (+z, +x, +y) | (+z, +x) |

## Conditions by component

Give `vbc_<side>` one letter per frame component, in the order of the frame,
and `vbc_val_<side>` one value per letter:

| Letter | Component | Value |
| --- | --- | --- |
| `v` | held at the value | velocity (m/s) along the frame axis, outward positive |
| `t` | loaded by a traction | traction (Pa) along the frame axis, outward and tension positive |
| `f` | free | not used; give 0 |

Both x walls of the 3D `examples/core-complex.cfg` move outward at 1e-9 m/s,
and its y walls hold their normal velocity at zero:

```cfg
[bc]
vbc_x0 = vff
vbc_val_x0 = [1e-9, 0, 0]
vbc_x1 = vff
vbc_val_x1 = [1e-9, 0, 0]
vbc_y0 = vff
vbc_val_y0 = [0, 0, 0]
vbc_y1 = vff
vbc_val_y1 = [0, 0, 0]
```

Each value points along its side's outward normal, so the same positive value
moves `x0` toward −x and `x1` toward +x. These letters give the same
conditions as `vbc_x0 = 1` with `vbc_val_x0 = -1e-9`, `vbc_x1 = 1` with
`vbc_val_x1 = 1e-9`, and `vbc_y0 = vbc_y1 = 1` with zero values in the
[code tables](#integer-codes). In 2D the x walls are `vf` with `[1e-9, 0]`.

**Normal component and support.** A free normal (`f`) carries the side's
support: on a side wall the reference pressure of the rock beyond it, the
Winkler foundation on `z0` and water loading on `z1`. A normal traction (`t`) is the
whole normal traction, without the support, so `t` with 0 makes a side
traction-free under gravity. With the Winkler foundation or water loading on
(both are on by default), the normal of `z0` or `z1` must be `f`, and any
other letter stops the run. The tangents can still be held, so
`vbc_z0 = fvv` with `vbc_val_z0 = [0, 0, 0]` sets the base on the Winkler
foundation without horizontal slip.

**Traction area.** A traction acts along its frame axis, per unit of each
facet's actual area. On a facet tilted by θ, a normal `t` on `z1` therefore
gives 1/cos θ times the vertical load of `stress_bc_z1 = 3`, which is per
unit of map area. The frame of a side wall or a z side is the global axes,
so its traction keeps its direction where the side bends, a vertical load on
a sloping top, for example; for a stress along each facet's own normal, use
`stress_bc_* = 4`. A traction on a [slant boundary](#slant-boundaries)
instead turns with each facet.

**Time and depth variation.** On a side wall, only a held normal (`v`)
follows the [period table](#time-varying-velocity) and, in 2D, the
[depth profile](#depth-varying-velocity-profile-2d-only). In 2D a held `x0`
normal also tapers over the bottom shear zone whatever the other letter. Of
the integer codes only `3` tapers, so with `bottom_shear_zone_thickness > 0`,
`vbc_x0 = vf` differs from code `1`.

With letters, `vbc_val_<side>_l` and `stress_bc_<side>` stop the run: give the
tangential values in the list and a traction as `t`.

## Integer codes {#integer-codes}

An integer code holds a fixed set of components, with values along the
global axes. Codes that hold no component stop the run.

### Side walls (`x0`, `x1`, `y0`, `y1`)

In 3D a side wall has three components: its normal, the horizontal shear
along the wall (y on the x walls, x on the y walls) and z.

| Code | Normal | Horizontal shear | z |
| --- | --- | --- | --- |
| `0` | free | free | free |
| `1` | `vbc_val_*` | free | free |
| `2` | free | 0 | 0 |
| `3` | `vbc_val_*` | 0 | 0 |
| `4` | free | `vbc_val_*` | 0 |
| `5` | 0 | `vbc_val_*` | 0 |
| `6` | `vbc_val_*` | `vbc_val_*_l` | free |
| `7` | `vbc_val_*` | 0 | free |

In 2D the components are the normal (x) and z:

| Code | Normal (x) | z |
| --- | --- | --- |
| `0` | free | free |
| `1` | `vbc_val_*` | free |
| `2` | free | 0 |
| `3` | `vbc_val_*` | 0 |
| `4` | 0 | `vbc_val_*` |
| `6` | `vbc_val_*` | `vbc_val_*_l` |

Codes `5` and `7` in 2D, and `11` and `13`, which belong to the
[slant boundaries](#slant-boundaries), stop the run on a side wall.

:::caution Code 4 means different things in 2D and 3D
In 2D it holds the normal at 0 and prescribes z. In 3D it leaves the normal
free, prescribes the horizontal shear and holds z at 0. Do not reuse a 2D
code-4 input in 3D.
:::

:::caution Code values follow the global axes
With an integer code, `vbc_val_x0`, `vbc_val_x1` and the others are signed
velocities along the global axes. A positive `vbc_val_x1` moves the east wall
east (outward), and a positive `vbc_val_x0` also moves the west wall east,
which is inward. The default model, `vbc_x0 = vbc_x1 = 1` with
`vbc_val_x0 = -1e-9` and `vbc_val_x1 = 1e-9`, pulls both walls outward.
Letter values are outward positive on every side.
:::

[Velocity boundary conditions (3D)](../tutorial/vbc) works through code `6`
on an oblique rift.

### Top and bottom (`z0`, `z1`)

| Code | Horizontal components | Normal (z) |
| --- | --- | --- |
| `0` | free | free |
| `1` | free | `vbc_val_*` |
| `2` | 0 | free |
| `3` | 0 | `vbc_val_*` |
| `4` *(2D only)* | `vbc_val_*` | 0 |
| `8` *(`z1` only)* | free | one shared vertical velocity: a rigid, frictionless platen |

With the Winkler foundation on, DES sets any `vbc_z0` code to `0` with a
warning, and water loading does the same to `vbc_z1` (see
[Support under gravity](#automatic-boundary-support-under-gravity)).
Otherwise a negative code, or one missing from the table, stops the run.

Under gravity, code `8` needs `has_water_loading = no`. Load the platen with
`stress_bc_z1`. Every top node must be free to move vertically, so the other
conditions must allow the platen's motion.

## Time-varying velocity

The held normal velocity of each side wall, `x0`/`x1` and in 3D `y0`/`y1`,
follows its own period table of multipliers of `vbc_val_*`. The ratio is
linear between the given times and constant before the first and after the
last. Repeat a time for a step:

```cfg
[bc]
num_vbc_period_x0 = 3
vbc_period_x0_time_in_yr = [1e6, 1e6, 2e6]   # non-decreasing, num_vbc_period_x0 of them
vbc_period_x0_ratio = [1., 0.5, 0.]          # vbc_val_x0 multiplier at each time
```

Here the wall moves at the full rate until 1 Myr, at half the rate just after,
and slows linearly to a stop at 2 Myr. The table scales a held normal only:
codes `1`, `3`, `6` and, in 3D, `7`, or a normal `v`. Tangential values, from
codes `4` and `5`, `vbc_val_*_l` or the tangential letters, stay constant.

## Depth-varying velocity profile (2D only)

The held normal velocity on `x0`/`x1` can also vary piecewise linearly with
depth, as a fraction of `vbc_val_x0`/`vbc_val_x1`, through two interior break
points given as fractions of the boundary's height (`0` = top, `1` = bottom):

```cfg
[bc]
vbc_val_division_x0_min = 0.3   # upper break point (fraction of height from the top)
vbc_val_division_x0_max = 0.7   # lower break point
vbc_val_x0_ratio0 = 1.0   # ratio at the top
vbc_val_x0_ratio1 = 1.0   # ratio at vbc_val_division_x0_min
vbc_val_x0_ratio2 = 0.5   # ratio at vbc_val_division_x0_max
vbc_val_x0_ratio3 = 0.5   # ratio at the bottom
```

## Other velocity controls

| Parameter | Effect |
| --- | --- |
| `bottom_shear_zone_thickness` | 2D, with `vbc_x0 = 3` or a held `x0` normal in letters: the `x0` wall velocity tapers linearly to 0 from this height (m) above the bottom down to the bottom. 0, the default, turns it off. |
| `vbc_val_z1_loading_period` | Time (s) after which `vbc_z1` no longer holds the velocity of the top; a traction `t` stays. Useful for a loading phase followed by free relaxation. |

## Tractions with integer codes

With an integer `vbc_*` code, `stress_bc_<side>` and `stress_val_<side>`
(Pa, tension positive) add a stress load:

| `stress_bc_*` | Load on each facet |
| --- | --- |
| `0` (default) | none |
| `1`, `2`, `3` | `stress_val_*` along x, y or z, times that component of the facet's area-weighted outward normal |
| `4` | `stress_val_*` along the facet's own outward normal |

2D accepts `1`, `3` and `4`; code `2`, an unknown code and any
`stress_bc_y0`/`stress_bc_y1` in 2D stop the run.

With codes `1` to `3`, the axis that matches the side (`1` on `x0`/`x1`, `2`
on `y0`/`y1`, `3` on `z0`/`z1`) loads the side with a normal stress per unit
of its projected area. An axis that lies along the side loads only its
tilted facets, such as those of a top with topography. Code `4` follows each
facet's normal and suits a curved or tilted side. A positive value pulls the
side outward and a negative one pushes it inward, on the low and high side of
each axis alike:

```cfg
[bc]
vbc_x1 = 0              # free east wall
stress_bc_x1 = 1        # stress along x
stress_val_x1 = -1e8    # Pa; compression pushes the wall inward
```

With an integer code, the load adds to the support that a free normal
carries. A normal `t` in letters replaces the support: `vbc_x1 = tff` with
`vbc_val_x1 = [-1e8, 0, 0]` is the whole normal traction of the wall.
Where the velocity condition holds a component, the held velocity overrides
the load on that component.

## Support under gravity {#automatic-boundary-support-under-gravity}

With gravity on (`control.gravity != 0`), a side wall whose normal is free
carries the pressure of the rock beyond it. Without it, a free side wall would
let material flow out under its own weight. The pressure is the
[reference pressure](./initial-stress.md#the-reference-pressure) that the
interior starts from, below the **initial** surface and fixed for the run, so
the wall starts on the stress next to it. Where the wall rises above the
initial surface and that surface lay below the sea, the wall carries only the
water above it. Where the surface at the wall later moves far, the support and
the interior drift apart again.

`z0` and `z1` carry support only when their own option is on:

| Side | Support | Controlled by |
| --- | --- | --- |
| `z0` (bottom) | Winkler foundation: hydrostatic pressure of a virtual fluid with the local material's density (+ `winkler_delta_rho`) below the model, balanced against a reference column whose rock surface lies at `z = 0` (with water loading, plus the water above `z = 0`) | `has_winkler_foundation` (default **on**), `winkler_delta_rho` (kg/m³) |
| `z1` (top) | water load on any part of the surface below `control.surf_base_level` | `has_water_loading` (default **on**), `sea_water_density` (kg/m³, default 1030) |

:::caution The Winkler foundation and water loading need a free normal
With `has_winkler_foundation` on, DES sets an integer `vbc_z0` code to `0`
with a warning, and letters must give the `z0` normal as `f`. Water loading
does the same to `vbc_z1`. Turn the option off to hold the normal velocity of
that side, and remember that `z0` and `z1` then carry no support. Without
gravity, DES turns both options off with a warning.
:::

`bc.consistent_pressure_load = yes` integrates the water, Winkler and
side-wall pressures against the nodal shape functions of each boundary facet,
and clips water loads at sea level.

The bottom can also rest on an elastic foundation: a restoring force
proportional to each bottom node's vertical displacement from its initial
position.

```cfg
[bc]
has_elastic_foundation = yes
elastic_foundation_constant = 1e11   # default
```

It is off by default. It does not free `vbc_z0`, so it can be combined with a
held velocity.

See [Solution scheme in DES3D](../../theory/solution-scheme/index.md#equation-of-motion)
for the boundary force these loads enter.

## Slant boundaries

A mesh with non-rectangular boundaries, such as an imported `.poly` or `.exo`
geometry, can define up to four more planar boundaries, `n0`–`n3`. Each takes
an integer code or letters.

| Code | Normal | Tangents |
| --- | --- | --- |
| `1` | `vbc_val_n*` | free |
| `3` | `vbc_val_n*` | 0 |
| `11` | `vbc_val_n*` along the horizontal part of the normal | free, including z |
| `13` | `vbc_val_n*` along the horizontal part of the normal | 0, including z |

```cfg
[bc]
vbc_n0 = 1
vbc_val_n0 = -1e-9   # m/s, positive outward
```

The value of a slant boundary is always relative to its outward normal: a
positive value points out of the domain. Letters use the frame of the
boundary's normal, built as for the box sides. Three patterns are accepted:
`v` on the normal with `f` or `t` on the tangents, `v` on every component with
tangential values 0, or `f` or `t` on every component. A slant boundary keeps
the normal of the starting mesh through the run and its restarts, even where
the boundary later bends. A traction `t` is the exception: on each facet its
frame turns with the facet, so that a normal traction stays normal to the
boundary where it bends, like a confining pressure.

**Corners and edges.** Where a slant boundary meets another side, a node on
both keeps every velocity condition there, values included: a slant boundary
moving out at 1 cm/yr beside a side held at 0 moves its corner along that
side. Where two conditions act on the same component, as code `11` does on x
beside `x0` or `x1`, the side earlier in the order `x0`, `x1`, `y0`, `y1`,
`z0`, `z1`, `n0`–`n3` keeps it. Where a side holds a velocity that takes the
corner off the slant boundary's plane, such as a moving side wall beside a
held slant boundary, the side wins and the slant boundary no longer meets it
there; nodes on the slant boundary then slide along its plane past the
corner, which can collapse the elements beside it.

## Restarts

A frame records the velocity conditions in force at its time. A restart with
the same conditions continues from the frame's velocities and repeats the run
exactly. A restart with changed conditions applies them at the nodes where
they change, from its first step.
