---
sidebar_position: 8
slug: /tutorial/restart
title: Restarting a run
description: Resume an interrupted run, extend a finished one, and start a second stage with changed inputs from the first stage's result.
---

# Restarting a run

Every frame DES writes is also a checkpoint, so a run can continue from any
of them. This tutorial uses that for the three things restarts are for:

1. **resume** a run that was interrupted, by a crash, a wall-time limit or a
   killed job, and get exactly what the uninterrupted run would have given;
2. **extend** a run that finished, to a later model time;
3. **start a second stage** with changed inputs, using the result of the
   first stage as its initial condition: here, a rift that is shortened again.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Model | the [Quickstart](../../getting-started/quickstart.md) core complex, `examples/core-complex.cfg` (model `result3`, 35 frames over 50 kyr) |
| Inputs | [`restart.zip`](/tutorial/restart/restart.zip): `resume.cfg`, `from20.cfg`, `extend.cfg`, `invert.cfg`, `check_restart.py` |
| Run time | 5 min for the full run on 4 threads; 2–6 min for each restart |
| Checked with | DynEarthSol `88a517f` |

:::

## What you will learn

- What a restart needs in the cfg, and what it reads from the frame instead
- How a resumed run reproduces the uninterrupted one bit for bit
- How frames are numbered after a restart, and what happens to the files it overwrites
- Which inputs a restart reads, and which it does not

## Prerequisites

Run the [Quickstart](../../getting-started/quickstart.md), and work in its
run directory, with its frames `result3.save.000000.vtkhdf` …
`000034.vtkhdf`. Unpack the bundle there. `check_restart.py` needs NumPy and
h5py, and Matplotlib for its figure.

## What a restart needs

A restart is the original cfg with three keys added to `[sim]`:

```cfg
[sim]
modelname = result3-r
is_restarting = yes
restarting_from_modelname = result3
restarting_from_frame = 20
```

`restarting_from_frame` is the number in the frame's file name, which the
first column of `result3.info` also lists, not a step number. The frame
provides the mesh, the markers and every field. The cfg provides everything
else, so keep it the same unless you mean to change something.

## 1. Resume an interrupted run

Start the Quickstart run again and stop it after about a minute and a half,
as a crash or a scheduler would:

```bash
OMP_NUM_THREADS=4 timeout -s KILL 100 ../dynearthsol2d core-complex.cfg
tail -n 2 result3.info
```

Here the run had written frames up to 14 when it was killed. Use the last
frame that `.info` lists; if the run died while writing that frame and the
restart cannot read it, use the one before. Set it in `resume.cfg`, which
keeps the model name `result3`, and continue:

```bash
OMP_NUM_THREADS=4 ../dynearthsol2d resume.cfg
```

The run writes frame 14 again and goes on to frame 34. Before it overwrites
anything, DES renames the frame it restarts from to
`result3.save.000014.vtkhdf.old` and the info file to `result3.info.old`;
delete them once you are satisfied. Compare the result with an
uninterrupted run, kept in another directory:

```bash
python3 check_restart.py compare ../uninterrupted/result3 result3 14 34
```

```text
frame 14: 167 datasets, identical
...
frame 34: 167 datasets, identical
the two runs are identical
```

Every dataset of every frame matches, apart from `frame id` and the wall
time, which differ between any two runs. That holds for a different number
of threads too: the same restart on 8 threads instead of 4 gave identical
frames. (With the PT solver, use one thread for a byte-exact continuation;
see [Checkpointing and restart](../../user-guide/running/restart.md).)

## 2. Extend a finished run

The Quickstart run stops at `max_time_in_yr = 50000`. To see what happens
next, restart from its last frame with a later end time. `extend.cfg` uses
the model name `result3-x`, so the original run stays as it is:

```cfg
[sim]
modelname = result3-x
is_restarting = yes
restarting_from_modelname = result3
restarting_from_frame = 34
max_time_in_yr = 80000
```

```bash
OMP_NUM_THREADS=4 ../dynearthsol2d extend.cfg
```

The new run numbers its frames from 34 on, `result3-x.save.000034.vtkhdf` to
`000055.vtkhdf`, at the same 1.5 kyr interval, and its model time continues
from 50 to 80 kyr. Open `result3.save.*` and `result3-x.save.*` together in
ParaView to see the whole 80 kyr.

The same works from any earlier frame: `from20.cfg` restarts at frame 20
(30 kyr) unchanged, and `check_restart.py compare result3 result3-r 20 34`
finds it identical to the original from frame 20 on.

## 3. A second stage with changed inputs

A restart reads the boundary conditions, material properties and controls
from its cfg, so a run can change course at any frame. Take the rift at 30
kyr (frame 20) as the initial condition of a second stage in which the
walls move inward at the same speed: `invert.cfg` flips the signs of the
wall velocities.

```cfg
[sim]
modelname = result3-inv
is_restarting = yes
restarting_from_modelname = result3
restarting_from_frame = 20

[bc]
vbc_val_x0 = 1e-9
vbc_val_x1 = -1e-9
```

```bash
OMP_NUM_THREADS=4 ../dynearthsol2d invert.cfg
python3 check_restart.py plot result3 result3-inv 20 34
```

The log prints the new conditions (`[bc][side] name=x0 … values=1e-09`).

![Plastic strain at the end of stage 1, after continued extension, and after the second stage of shortening, with the surface of each](../img/restart/inversion.png)

Shortening reactivates the same fault in reverse. Where extension went on to
build a 1380 m footwall high and a 1410 m deep hanging-wall basin by 50 kyr,
the second stage lowers the high from 840 m to 350 m and lifts the basin
floor from −1060 m to −920 m: the start of a basin inversion.

## Which inputs a restart reads

The rule: **a restart takes the state from the frame, and everything else from
the cfg.** The keys that only build the initial state are therefore not used,
and DES says nothing when they change. The others act from the first step.

| | Keys | On restart |
| --- | --- | --- |
| **Initial temperature** | `ic.temperature_option` and its plate ages, `lithospheric_thickness`, `radiogenic_*`, `surface_heat_flux`, `temperature_background`, `temperature_anomaly_*`, the external temperature files (`Temp_filename`, `Nodes_filename`, `Connectivity_filename`) | not used: the temperature comes from the frame |
| **Initial stress and pore pressure** | `ic.initial_stress_option`, `ic.initial_stress`, `ic.pore_pressure_option`, `ic.pore_pressure_value`, `ic.undrained_uniaxial_load` | not used: the stress and pore pressure come from the frame |
| **Initial materials and markers** | `ic.mattype_option`, `ic.layer_mattypes`, `ic.mattype_layer_depths`, `markers.init_marker_option`, `markers.init_marker_spacing` | not used: the markers, with their materials, come from the frame |
| **Weak zone** | `ic.weakzone_*` | used only with `ic.is_restarting_weakzone = yes`, which sets the zone's plastic strain in the elements inside it and keeps the frame's elsewhere |
| **Initial mesh** | `mesh.meshing_option`, `poly_filename`, `exo_filename`, `refined_zone*` | not used: the mesh comes from the frame |
| **Domain size** | `mesh.xlength`, `ylength`, `zlength` | the mesh keeps the frame's size, but the mesh-quality checks that decide when to remesh still read these, and `zlength` also the Winkler support at the base; keep them unchanged |
| **Remeshing** | `mesh.resolution`, `smallest_size`, `largest_size`, the MMG and remap options | used at the next remesh |
| **Everything else** | boundary conditions, `[mat]` (properties, rheology type, even the number of materials: the markers keep their material), `[control]`, output and end time | used from the first step |

A few keys of the first rows still act later: `ic.temperature_option` and
`ic.hydrostatic_head` set the temperature and pore pressure of material that
remeshing adds at the bottom or the sides, as in the original run.

So a second stage changes what acts from now on (forces, properties,
controls), not the state it starts from, apart from a new weak zone; to change
that state, start a new run.

## Things to know

- A restart needs the markers. With `sim.has_marker_output = no` no frame
  holds them, and the run cannot restart. With
  `sim.has_separate_marker_file = yes` they are in
  `<model>.marker.NNNNNN.vtkhdf`, which must sit next to the frame.
- A frame number that does not exist stops the run with exit code 20
  (`cannot open HDF5 file for reading`).
- Frames written by an older DES may need converting first; see
  [Checkpointing and restart](../../user-guide/running/restart.md).
- With `sim.has_output_during_remeshing = yes`, the frames written just before
  and after each remesh are restart points too.

## Exercises

- Restart from frame 20 with `vbc_val_x0 = -3e-9` and `vbc_val_x1 = 3e-9`.
  How much higher is the footwall at 50 kyr than with the original speed?
- Turn off the surface diffusion (`control.surface_process_option = 0`) in a
  second stage from frame 20. How does the topography at 50 kyr change?
- Resume a run in a directory without its `result3.info`. Where does the
  restart take the step and time from?
