---
sidebar_position: 1
slug: /user-guide/restart
title: Checkpointing and restart
---

# Checkpointing and restart

Every output frame holds the checkpoint data that a restart needs, in a
`/Checkpoint` group outside the `VTKHDF` group, so ParaView does not show it.
A run can restart from any frame, and DES3D writes no separate checkpoint
files. With unchanged controls, the restart tests compare saved physical
state with uninterrupted runs. Use one OpenMP thread for byte-exact PT
continuation; multi-thread ADR reductions can change the last bits. The
checkpoint holds, among other state:

- `dt` and the time-step controls
- `max_global_vel_mag`
- `reference_frame_time`
- `info_display_next_step`
- `dhacc` (surface marker correction)
- `strain_rate`, `viscosity`, `volume_old`
- `plastic strain-rate` (`delta_plstrain`), so a restarted run's diagnostic
  output matches a continuous one

Copy the original config and edit its existing `[sim]` section to select
a checkpoint explicitly, giving the restart a distinct output name:

```cfg
[sim]
modelname = result-r
is_restarting = yes
restarting_from_modelname = result
restarting_from_frame = 10
```

Replace `result` and `10` with your original model prefix and any output
frame, then run the executable with that edited config. The
[restart tutorial](../../tutorial/fundamentals/restart.md) resumes an
interrupted run, extends a finished one and starts a second stage with
changed inputs. Frame numbers are
output-frame indices, not necessarily physical step numbers. Keep the
original physical controls and set the stopping step/time to permit
continuation. DES3D requires both restart-selection parameters; rerunning
an unchanged fresh config does not automatically find a checkpoint.

A restart also reads the markers, from the frame or, with
`sim.has_separate_marker_file = yes`, from the frame's marker file
`<model>.marker.NNNNNN.vtkhdf`. A restart refuses a marker file of another
write. With `sim.has_marker_output = no`, no frame holds the markers and the
run cannot restart.

PT restores saved velocity, next-step dt and velocity scale, and does not
repeat completed initial equilibration. Its optional running scale requires
the stored history; old checkpoints without it cannot silently start a new
history. Hydraulic checkpoints also require the raw signed pressure
increment and the saved ordering that determines whether it has already
been consumed. Dry checkpoints do not require that hydraulic record. See
[PT restart and limits](../numerical-controls/solver.md#failure-restart-and-limits).

A checkpoint written during the ramp of a [prescribed slip
source](../model-setup/prescribed-slip.md#restart) also holds the source and its
band. The restart must use the same source.

:::danger Frame revision 5.4
DES3D writes revision 5.4 frames. The `revision` and `restart_revision`
attributes give the two numbers. In models with several materials, the
checkpoint records the `mixture version`. With evolving porosity it also
records the `pore closure version` used to interpret the saved pore strain.
With rate-and-state friction it records the earthquake in progress, and with
GoSPL the coupling.

- DES3D reads revisions 5.2 and 5.3 directly, except a frame of a run with
  rate-and-state friction, which needs conversion. Revision 5.2 stores the
  reference pressure for side walls with a free normal under gravity.
- Revision 5.1 lacks that reference. A direct restart requires zero gravity
  or no side wall with a free normal.
- A restart with GoSPL stops with exit code `22` after its first coupling,
  and after step 0 from a frame that does not record the coupling. Set
  `control.gospl_allow_inexact_restart = yes` to continue anyway, with a
  warning. GoSPL then starts again: its sediment is lost, its time is
  `time.start`, and its surface is that of DES.

When restarting an older hydraulic model with mixed materials, DES can use
the saved water mass to recover pressure or filling fraction. An inconsistent
water mass stops the restart. Update the [pore-fluid properties](../../reference/configuration.md)
in the configuration file even when the checkpoint can be read directly.

An unsupported revision or a dimension mismatch stops a direct restart
with exit code `22`. Use an executable of the same dimension as the model.
For an older frame that needs conversion, run the following command on
the des-binary `.save`/`.chkpt` pair or `.vtkhdf` frame.

```bash
python utils/convert_checkpoint.py modelname FRAME -o DIR
```

The tool needs NumPy and h5py. It writes a `.vtkhdf` checkpoint frame to
`DIR` and prints the `restarting_from_modelname` and `restarting_from_frame`
to set. A converted frame has no record of the initial surface, so its
free-normal side walls take the reference below the converted frame's
surface instead.
:::

:::danger Conservative MMG remeshing adds new checkpoint records
Checkpoints now also carry `nremesh`, `plstrain_remesh`, and, in MMG builds,
`surface dh` and `refined_elem_size_n` (plus, with `remeshing_option = 13`,
`side_prof_*`). A checkpoint written before this change does not have these
records, and restarting from it is a restart-mismatch error (`21`/`22`).
Continue such checkpoints with their matching executable and preserve the
original data; the new state is not inferred automatically. See
[Conservative remeshing](../numerical-controls/mmg.md#conservative-remeshing-freeze--required-policy)
for what changed in MMG remeshing itself.
:::

Accepted shear heat is saved as energy, so a changed timestep must not
reinterpret an old power as a new energy. The shear-heating checkpoint
stores its version, pending extensive energy and accepted power together;
missing members or an unsupported version are rejected. A power-only
intermediate checkpoint is not converted. These model-specific guards apply
in addition to the file-format revision.

A frame also records the velocity boundary conditions in force at its time.
A restart with the same conditions continues from the frame's velocities. A
restart with changed conditions applies them where they change; see
[Velocity and traction boundary conditions](../model-setup/boundary-conditions.md#restarts).

Every frame also embeds the full `.info` row
(steps, time, dt, walltime, node/element/segment counts). If a run's
`.info` file is lost, `utils/recreate_info.py` rebuilds it from the frame
files alone; `restart()` also falls back to this embedded metadata
automatically when `.info` is missing.
