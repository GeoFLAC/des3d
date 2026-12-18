---
sidebar_position: 4
slug: /user-guide/output
title: Output frames and fields
---

# Output frames and fields

DES writes a run as a series of **frames**, `modelname.save.NNNNNN.vtkhdf`,
one VTKHDF file each. A frame holds the mesh with its node and element
fields, the markers, and the checkpoint a
[restart](./restart.md) reads; [ParaView](../../tutorial/fundamentals/paraview.md)
opens it directly. `modelname.info` lists the frames, one line each: frame,
step, time, time step, wall time and mesh size.

## When frames are written

| Key (`[sim]`) | Effect |
| --- | --- |
| `output_step_interval` | a frame every so many steps; 0 or unset writes none by step |
| `output_time_interval_in_yr` | a frame every so many years |
| `has_output_during_remeshing` | also a frame just before and just after each remesh; a run can restart from these too |

A run also ends with a frame of its last step, off the schedule. A restart
from that frame with the same limits runs no step.

## Markers

The markers are in every frame by default. `sim.has_separate_marker_file =
yes` writes them instead to `modelname.marker.NNNNNN.vtkhdf`, beside the
frame, which keeps the frames small for a run with many markers. A frame and
its marker file carry the same random id of their write, so a restart refuses
a marker file from another run. With `sim.has_marker_output = no` no frame
holds markers, and the run cannot restart.

## Averaged fields

The velocity, strain rate, plastic strain rate and stress of a single step
can oscillate in the explicit solver. With `sim.is_outputting_averaged_fields
= yes` (the default), frames also hold their averages over the
`mesh.quality_check_step_interval` steps before each mesh check, as
`velocity averaged`, `strain-rate averaged`, `plastic strain-rate averaged`
and `stress averaged`; the plain names hold the step's own values.

- Regular frames then come on mesh checks.
- A frame that no full window precedes (a run's first frame, a frame soon
  after a restart between mesh checks) holds the step's own values under the
  averaged names.
- `sim.is_waiting_for_full_window = yes` makes such a frame wait for the
  next mesh check that ends a full window, so that every regular frame holds
  averages. The run may then go a window or more past `max_steps` or
  `max_time_in_yr`.

`plastic strain-rate` is a rate, in 1/s. The accumulated `plastic strain`
includes the initial strain of a [weak zone](../model-setup/weak-zones.md),
so to see where material yields at a frame, look at the rate.

## Calculated fields

DES can write fields calculated from the stored ones into each frame, with
`sim.has_derived_fields = yes`. `sim.derived_fields` lists them (default
`[initial-position, invariants, tensor-components]`):

| Name | Fields |
| --- | --- |
| `initial-position` | `horizon` (each node's initial depth), `location_x` (and `location_y` in 3D) |
| `invariants` | `strain I` and `II`, `stress I` and `II`, `strain-rate II log10`, `effective viscosity` |
| `tensor-components` | each component of strain rate, strain and stress as its own field (`stress XX`, …) |
| `principal-stress` | `s1` and `s3`, the principal vectors of the deviatoric stress |
| `heat-flux` | `heat flux`, the conductive heat flux of each element, −k∇T, in W/m² |
| `darcy-flux` | `darcy flux`, the Darcy volume flux of each element, −(k·k_r/μ_f)(∇p + ρ_f g e_z), in m/s; needs hydraulic diffusion |
| `reference-pressure` | `reference pressure`, the [reference pressure](../model-setup/initial-stress.md#the-reference-pressure) at each element below the frame's surface |

Where a frame holds averaged fields, these use the averaged stress and strain
rate. Without `has_derived_fields`, `2vtk.py -u` adds the same fields to
finished frames, except `heat-flux`, `darcy-flux` and `reference-pressure`,
which need the run's state; see [Visualizing outputs](../../getting-started/visualize.md).

In 2D, vectors such as `velocity`, `s1`, `s3`, `heat flux` and `darcy flux`
have two columns (x, z) in the frame; ParaView shows them with a third,
virtual zero.
