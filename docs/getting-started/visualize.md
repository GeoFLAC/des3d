---
sidebar_position: 5
slug: /usage/visualize
---

# Visualizing outputs {#visualization}

## Output frames

DES writes each output frame as one **VTKHDF** file,
`modelname.save.NNNNNN.vtkhdf`: VTK's HDF5-based format, which
[ParaView](https://paraview.org) 5.11 and newer open directly, with no
conversion. A frame holds the mesh with its node and element fields, the
markers, and the checkpoint a [restart](../user-guide/running/restart.md)
reads. The [ParaView tutorial](../tutorial/fundamentals/paraview.md) walks
through opening a run and making the usual figures, and
[Output frames and fields](../user-guide/running/output.md) lists what a
frame holds and when frames are written.

## Adding calculated fields

`2vtk.py -u` writes the fields it calculates from the stored ones, such as
strain-rate and stress invariants and tensor components, into the frames
themselves, and lists the frames with their model times in
`modelname.save.vtkhdf.series`, which ParaView opens as a time series:

``` console
2vtk.py -u modelname
```

`2vtk.py -hdf modelname` writes the same fields into copies,
`modelname.NNNNNN.vtkhdf`, and leaves the frames unchanged. To have DES write
the fields as it runs instead, set `sim.has_derived_fields = yes`;
`sim.derived_fields` chooses which. Do not run `-u` while DES is still writing
the frames. Both options need `h5py` (`pip install h5py` or
`conda install h5py`).

## Converting to VTU

For tools that do not read VTKHDF, such as
[VisIt](https://visit-dav.github.io/visit-website/index.html), convert the
frames to VTU (node and cell data) and VTP (marker data, with `-m`) files:

``` console
2vtk.py modelname
```

`modelname` is the one defined in the config file. `2vtk.py -h` lists all
options. Frames of the older des-binary format (`modelname.save.NNNNNN`,
without an extension) are converted by `2vtk-legacy.py`.

Choose saved fields with the `[sim]` output settings in
`examples/defaults.cfg`, such as `has_marker_output` and
`is_outputting_averaged_fields`.

### PT force output

Accepted [PT solves](../user-guide/numerical-controls/solver.md) can save an optional nodal vector,
`PT residual force`. The Python reader and `2vtk.py` support this field.

| Field | Meaning |
|---|---|
| `force` | Legacy force, including artificial damping and constrained reactions. |
| `PT residual force` | Accepted undamped force projected onto admissible velocity perturbations. |

The PT vector's free-rank RMS is the reported residual, in N/m in 2D or N
in 3D. It describes the accepted solve on its reference geometry, **before**
hydraulic transport, mesh motion and stress rotation. For physical steps
with thermal diffusion enabled, temperature has already been advanced;
the report's `stage=before_physical_updates` does not precede that thermal
stage. This diagnostic time level is retained even when other output fields
are averaged. Force reassembled
from saved post-rotation stress can therefore differ from this diagnostic.

The vector is absent before any accepted solve, after remeshing until a
new solve is accepted, and at failed solves. New saves preserve it across
restart; older saves remain readable and acquire it after the next accepted
solve. It adds no checkpoint requirement. During conversion,
`2vtk.py` reports once if selected frames lack it and preserves the field
where available. An initial-frame notice can be expected in the
[elastic tutorial](../tutorial/fundamentals/elastic.md).

### Restarted models

A restarted model holds its frames from its restart frame on, and its
`.manifest` names the run it restarted from. `2vtk.py modelname-r` converts
only its own frames. With `-g`, `2vtk.py` follows the `.manifest` back through
the parents and converts the whole series: the parents' frames are converted
beside their own frames and linked under the restarted name, so the series
runs from frame 0. `-g -copy` writes them under the restarted name instead of
linking them.

```console
2vtk.py -g modelname-r
```

Each frame also carries its own origin — which model and machine wrote it,
and, on a restart, what it restarted from — as described in
[Provenance](../user-guide/running/diagnostics.md#provenance).

### Restarted models in ParaView

`2vtk.py -u -g modelname-r` adds the calculated fields to a restarted model's
whole series and writes one `modelname-r.save.vtkhdf.series` across the
restart chain, so ParaView opens the run as a single series instead of one
per restart leg.

:::caution HDF5 file locking
On some parallel or network filesystems, HDF5 file locking can cause a
`BlockingIOError`. DES3D disables HDF5 locking automatically when
writing VTKHDF output, so ParaView can open a frame while a run is still
writing it. If you encounter this error when running `2vtk.py`
externally, set `HDF5_USE_FILE_LOCKING=FALSE` in your environment.

The trade-off: with locking off, two runs that share a `modelname` are no
longer refused, and will corrupt each other's file. Give every run its own
`modelname`.
:::
