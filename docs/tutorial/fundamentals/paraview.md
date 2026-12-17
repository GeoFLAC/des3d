---
sidebar_position: 2
slug: /tutorial/paraview
title: Looking at results in ParaView
description: Open DES's VTKHDF frames in ParaView with their model times, separate the mesh from the markers, and make maps, arrows, deformed horizons and profiles, by hand and by script.
---

# Looking at results in ParaView

DES writes every frame as a `.vtkhdf` file that
[ParaView](https://www.paraview.org/) opens directly, with no conversion. This
tutorial takes the frames of the [Quickstart](../../getting-started/quickstart.md)
core complex through the steps most models need: open the series with its model
times, separate the mesh from the markers, colour the mesh by a field, add
velocity arrows, draw how the initial layering has deformed, and plot a profile
through time. Every step is done by hand in ParaView and then by a script that
renders the same figures without opening a window.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Software | ParaView 6.2.1 (DES's [visualizing page](../../getting-started/visualize.md) lists 5.11 as the oldest that reads VTKHDF) |
| Data | the frames of the Quickstart run, `examples/core-complex.cfg` |
| Inputs | [`make_figures.py`](/tutorial/paraview/make_figures.py) |
| Checked with | DynEarthSol `dc17edc` |

:::

## What you will learn

- How to open a run as a time series in model years
- What each frame holds: the mesh with its node and element fields, and the markers
- How to add the fields DES can calculate from the others, such as strain-rate invariants
- Five filters that cover most figures: Extract Block, Glyph, Contour, Cell Data to Point Data and Plot Over Line
- How to turn what you did by hand into a script

## Prerequisites

Run the [Quickstart](../../getting-started/quickstart.md), or any model, and
install ParaView from [paraview.org](https://www.paraview.org/download/).
Work in the run's directory; the Quickstart's model name is `result3`.

## Prepare the frames

Two things are worth adding before opening the frames: the model time of each
frame, and the fields DES calculates from the ones it stores.
`2vtk.py -u` does both:

```bash
../2vtk.py -u result3
```

It writes into each frame the strain and stress invariants, the logarithm of
the strain rate, each tensor component as its own field, and `horizon`, the
initial depth of every node. It also lists the frames with their times in
`result3.save.vtkhdf.series`. Do not run it while DES is still writing the
frames. To have DES write the same fields as it runs instead, set
`sim.has_derived_fields = yes`; `sim.derived_fields` chooses which.

## Open the series

In ParaView, **File → Open** `result3.save.vtkhdf.series` and press **Apply**.
The time toolbar now runs from 0 to 50,000 in model years; opening the
`.vtkhdf` files directly also works, but numbers the frames 0, 1, 2… instead.

Each frame holds two blocks:

| Block | What it is | Its fields |
| --- | --- | --- |
| `grid` | the mesh | node (point) fields: `velocity`, `temperature`, `displacement`, `horizon`, …; element (cell) fields: `plastic strain`, `stress`, `strain-rate II log10`, `material`, … |
| `markerset` | the markers, as points | `markerset.mattype`, `markerset.id`, … |

Shown together, the markers hide the mesh. Add **Extract Block** (find any
filter with **Ctrl+Space** and its name) and tick only the mesh block in its
list; through the series file it is labelled `Block 0_grid`. Apply it to the series again and tick only `markerset` to look at the
markers, for example coloured by `markerset.mattype` in a model with several
materials.

## Colour by a field

Select the Extract Block of the mesh, choose `plastic strain` in the colouring
menu of the toolbar, and **Surface With Edges** as its representation. Set
the colour range with **Rescale to Custom Range**, here 0 to 2, so that it
does not change from frame to frame. Go to the last time.

![Plastic strain on the mesh after 50 kyr: one fault, with finer elements around it](../img/paraview/plastic-strain.png)

Element fields such as plastic strain are constant in each element, which is
why the mesh shows through. The edges also show the mesh adaptation: MMG has
made the elements finer around the fault.

Some fields are always positive and span several orders of magnitude, such as
`viscosity` and the strain rate: a weak fault and the strong blocks around it
differ by a factor of a thousand or more. On a linear colour scale everything
but the largest values falls into one colour, so show them on a logarithmic
scale. Either colour by a field that already holds the logarithm, as
`strain-rate II log10`, or tick **Use Log Scale When Mapping Data To Colors**
in the **Color Map Editor** (the gear in its header shows the advanced
options). The log scale needs a positive range, so set the lower end of a
custom range above zero.

## Velocity arrows

Colour the mesh by `strain-rate II log10` (range −15.5 to −13), then add a
**Glyph** to the Extract Block: **Glyph Type** Arrow, **Orientation Array** and
**Scale Array** `velocity`, a **Scale Factor** of about 8e11 (a speed of
10⁻⁹ m/s becomes an arrow 0.8 km long), and **Glyph Mode** "Every Nth Point"
so that the arrows do not crowd.

![Strain rate after 50 kyr with velocity arrows](../img/paraview/strain-rate.png)

The fault is the band of high strain rate, and the arrows show the footwall
rising along it. A second band, on the right, is a new fault starting in the
hanging wall.

## Deformed horizons

`horizon` holds each node's initial depth, and the nodes move with the rock, so
lines of equal `horizon` are lines that were horizontal at the start. Add a
**Contour** of the mesh by `horizon` with values every kilometre, from −1000 to
−9000, and colour the lines white over the plastic strain.

![Lines that were horizontal at the start, over the plastic strain](../img/paraview/horizons.png)

The horizons step across the fault: the one that started at 5 km depth lies
about 1.2 km higher on the footwall side, to the right, than on the hanging
wall side after 50 kyr, and bends up as it nears the fault, the rolling hinge
of the [rifting tutorial](../tectonics/rifting-subduction.md).

## A profile through time

**Plot Over Line** samples fields along a line. It reads node values, so first
add **Cell Data to Point Data** to the Extract Block, which averages the
element fields to the nodes. Then add Plot Over Line to it, from
(30 km, −3 km) to (70 km, −3 km), and plot `strain-rate II log10` against
`Points_X`. Moving the time shows the profile change; to compare times in one
chart, add a **Force Time** to the line for each time and show them together.

![Strain rate along a line at 3 km depth, after 15, 30 and 50 kyr](../img/paraview/profile.png)

The fault is the peak at x = 49 km. It sharpens between 15 and 30 kyr, and
by 50 kyr the second fault has started at x = 62 km.

## The same by script

Everything above can be recorded and replayed. **Tools → Start Trace** writes
the Python of each step you take in the window; `make_figures.py` is such a
script, tidied. It renders the four figures of this page without opening a
window:

```bash
pvbatch make_figures.py
```

or paste it into **View → Python Shell**. Its core is short:

```python
from paraview.simple import *

series = OpenDataFile("result3.save.vtkhdf.series")
mesh = ExtractBlock(Input=series, Selectors=["//grid"])      # the mesh, not the markers
GetAnimationScene().AnimationTime = series.TimestepValues[-1]

view = CreateView("RenderView")
shown = Show(mesh, view)
ColorBy(shown, ("CELLS", "plastic strain"))
SaveScreenshot("plastic-strain.png", view, ImageResolution=[1400, 520])
```

A script is the way to make the same figure from many runs, or from every
frame of a run for an animation, and `pvbatch` runs it on a cluster where there
is no display.

## Other cases

- **A restarted run** holds its frames from the restart on, and its parent
  holds the earlier ones. `2vtk.py -u -g` links them into one series under the
  restarted run's name.
- **Separate marker files**: with `sim.has_separate_marker_file`, the markers
  are in `result3.marker.NNNNNN.vtkhdf`, listed in `result3.marker.vtkhdf.series`.
- **3D**: the same steps apply. Add a **Slice** or **Clip** to see inside the
  model.
- **Older viewers**: `2vtk.py result3`, without `-u`, writes `.vtu` files that
  any VTK reader opens.

## Exercises

- Colour the mesh by `stress II` and find where the stress is largest. Is it on
  the fault?
- Make an animation: **File → Save Animation** of the strain rate, over all frames.
- Extend `make_figures.py` with a fifth figure, the temperature or the
  `effective viscosity` of your own model.
