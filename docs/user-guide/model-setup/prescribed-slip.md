---
sidebar_position: 7
slug: /user-guide/prescribed-slip
title: Prescribed fault slip
description: Put an earthquake of known slip into a model from one patch, a magnitude and mechanism, or a finite-fault table, and check that it entered as intended.
---

# Prescribed fault slip

The `[slip_source]` section puts an earthquake of known slip into a model. A
fault patch slips by the amount you give, at the time you give, and the rest of
the model responds. [Prescribed fault slip](../../theory/prescribed-slip.md) in
the Theory section explains how the slip becomes a strain in a band of elements.

| `slip_option` | The source is | You give |
| --- | --- | --- |
| `0` | off (default) | |
| `1` | one rectangular patch | center, orientation, size and slip |
| `2` | one earthquake | magnitude, hypocenter and mechanism |
| `3` | a finite-fault model | a table of patches |

It works in 2D and 3D, with explicit mechanics and with the
[PT solver](../numerical-controls/solver.md), and with every rheology that has
elasticity. `rheology_type = viscous` is rejected.

## Coordinates and angles

Positions are in meters, in the model's own coordinates: $x$ east, $y$ north and
$z$ up, with negative $z$ below the surface. Angles are in degrees and follow Aki
and Richards:

| Angle | Measured | Examples |
| --- | --- | --- |
| strike | clockwise from north (+$y$) | 0 runs north, 90 runs east |
| dip | down from the horizontal, above 0 and up to 90, toward strike + 90° | strike 0 dips east |
| rake | direction in which the hanging wall moves, in the fault plane | 0 left-lateral, 180 right-lateral, 90 thrust, −90 normal |

The azimuth of a [weak zone](./weak-zones.md) is defined separately. Check both
when you place a weak zone and a slip source on the same fault.

## One patch

This is the strike-slip source of the
[Okada benchmark](../../benchmarks/faults-friction/prescribed-slip/okada.md):

```ini
[slip_source]
slip_option    = 1
patch_center   = [150e3, 150e3, -10e3]  # x, y, z of the center (m)
patch_strike   = 0
patch_dip      = 90
patch_rake     = 0                      # left-lateral
patch_length   = 20e3                   # along strike (m)
patch_width    = 10e3                   # down dip (m)
patch_slip     = 1.0                    # m
```

`patch_center` is the middle of the patch. The depth of the top edge is
$-z - \tfrac12 W\sin(\text{dip})$, 5 km here.

## A magnitude and a mechanism

```ini
[slip_source]
slip_option    = 2
magnitude      = 6.5                    # Mw
hypocenter     = [150e3, 150e3, -10e3]
patch_strike   = 30
patch_dip      = 50
patch_rake     = 90
```

DES sizes the patch from the magnitude with the subsurface rupture length $L$ and
down-dip width $W$ of Wells and Coppersmith (1994, table 2A),
$\log_{10}(\text{km}) = a + b\,M_w$. The rake selects the row:

| Mechanism | Rake | $a$, $b$ for $L$ | $a$, $b$ for $W$ |
| --- | --- | --- | --- |
| strike slip | within 45° of horizontal | −2.57, 0.62 | −0.76, 0.27 |
| reverse | steeper, upward | −2.42, 0.58 | −1.61, 0.41 |
| normal | steeper, downward | −1.88, 0.50 | −1.14, 0.35 |

The moment is $M_0 = 10^{1.5M_w + 9.1}$ N m, and the slip is
$M_0/(\bar\mu L W)$ with $\bar\mu$ the mean shear modulus of the band. The patch
is centered on the hypocenter. If its top edge would rise above $z = 0$, DES
moves the patch down dip until the edge is at $z = 0$.

The input above gives a patch 22.4 km long and 11.4 km wide with 0.93 m of slip.
The relation gives a typical size for the magnitude. Wells and Coppersmith fit it
to $M_w$ 4.8–8.1 for strike slip, 4.8–7.6 for reverse and 5.2–7.3 for normal
faulting, and DES does not check the magnitude against these ranges. Use option 1
when you know the size of the rupture.

## A finite-fault model

```ini
[slip_source]
slip_option       = 3
subfault_filename = subfaults.txt
```

The table has one patch per line, with nine numbers: the center, the three
angles, the slip and the size.

```text
# x     y      z    strike dip rake slip length width   (m, degrees)
150e3  145e3  -8e3    0    60   90  0.8  10e3   8e3
150e3  155e3  -8e3    0    60   90  0.4  10e3   8e3
```

`#` starts a comment, and patches with zero slip are skipped. A malformed line
stops the run and names the line.

`utils/slip_source.py` in the DynEarthSol repository writes this table from a
USGS or SRCMOD `.fsp` file. `--origin` gives the position of the epicenter in the
model:

```bash
python3 utils/slip_source.py model.fsp --origin 150e3 150e3 -o subfaults.txt
```

It prints the number of subfaults and their total moment, and the moment in the
file's header when there is one. Compare the two. The total uses a shear modulus
of 30 GPa unless you pass `--mu`. Depths are written as $z = -\text{depth}$. With
topography, check that the patches lie at the intended depth below the ground.

## Timing

| Parameter | Meaning | Default |
| --- | --- | --- |
| `slip_start_time_in_yr` | model time when the slip starts (yr) | 0 |
| `slip_duration_in_yr` | length of the linear ramp (yr); 0 applies all of the slip in the first step after the start | 0 |

The ramp follows model time. A ramp shorter than the time step is applied in one
step. No slip is applied while DES equilibrates the initial stress.

The static displacement is reached once the model is back in equilibrium. The PT
solver reaches it within the step. With explicit mechanics, continue until the
displacement stops changing between frames.

## Mesh and box

- **Refine around the patch.** `band_halfwidth` (default 1) is in units of
  `mesh.resolution`. The whole patch must lie where the mesh has that element
  size, for example inside the refined zone of `meshing_option = 2`. A band that
  contains no element centroid stops the run.
- **Use several elements across the patch.** In the Okada benchmark, 10 elements
  across the patch width gave a surface error of 2%, and 5 gave 5 to 8%.
- **Keep the walls far away** when the answer should be that of a half-space. The
  3D benchmark uses a 300 km box for a 20 km patch. In 2D the displacement decays
  only as $1/r$, and the benchmark uses a 3000 km box for a 10 km patch.

## Check the log

DES reports the band when the slip starts. The option 2 input above, on a 2 km
mesh, prints the following; long lines are wrapped here.

```text
  Prescribed slip: eigenstrain band of half-width 2000.000000 m
                   on 1 patch(es), 68853 elements
    patch 0: 308 elements, effective width 3.9341e+03 m,
             mean shear modulus 3.0000e+10 Pa,
             length 2.2387e+04 m, width 1.1350e+04 m, slip 9.2871e-01 m,
             M0 7.0795e+18 N m (band sum 7.0795e+18), Mw 6.50
```

- *Effective width* is the band's volume over the patch area. It should be close
  to twice the half-width. A value far from that means too few elements.
- *Mean shear modulus* shows which material the fault cuts.
- *M0* and *Mw* should match the earthquake. In 2D, *M0* is per meter out of the
  plane and *Mw* is left out.

The individual patches are listed for up to 10 patches.

## Limits in 2D

The 2D model is a vertical section facing north, so only slip within that section
can be prescribed:

- `patch_rake` must be `90` or `-90`;
- `patch_strike = 0` dips toward $+x$, and `180` dips toward $-x$;
- `patch_center` and `hypocenter` take two values, `[x, z]`;
- `patch_length` is ignored, as are `y` and `length` in a table.

Other orientations, such as strike slip, stop the run with exit code `11`, or
`12` when they come from a table.

## Restart

A restart needs the markers in the frames, so keep `sim.has_marker_output = yes`.
Within a ramp, the checkpoint holds the source and its band, and the restarted
run applies only the slip that is left. The source must be the same as in the
original run. If it differs, the run stops with exit code `22` and the message
`Cannot change the prescribed slip source during an active ramp`.

A new source can be given when restarting after the ramp has ended. See
[Checkpointing and restart](../running/restart.md).

## Scope

The benchmarks cover displacement from buried patches, with the top edge 5 km
deep or more. Patches that reach the surface have not been compared with a
reference. Inside the band, and within one band thickness of it, the
displacement and stress are those of the band; see
[What the band resolves](../../theory/prescribed-slip.md#what-the-band-resolves).

All parameters are listed in the
[parameter reference](../../reference/parameters.md#slip_source).

## Reference

Wells, D. L., & Coppersmith, K. J. (1994). New empirical relationships among
magnitude, rupture length, rupture width, rupture area, and surface displacement.
*Bulletin of the Seismological Society of America*, 84(4), 974–1002.
