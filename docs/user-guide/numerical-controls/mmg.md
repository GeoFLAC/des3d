---
sidebar_position: 2
slug: /tutorial/usingmmg
---

# Adaptive mesh refinement with MMG

## In a nutshell,

- MMG is part of every build: `make` pulls it in as a git submodule and builds it;
  no separate MMG install or `MMG_INCLUDE`/`MMG_LIB_DIR` setup is needed. Every remesh
  of an unstructured mesh (`meshing_elem_shape = 0`) uses it.
- `mesh.smallest_size` and `mesh.largest_size` set MMG's minimum and maximum element
  edge length, as a multiple of `mesh.resolution` (the same two parameters also bound
  `meshing_option = 2`'s coarse zone):

	- `largest_size = 30` (default): the largest element has edge length
	  `largest_size^(1/NDIMS) * resolution`
	- `smallest_size = 0.01` (default): the smallest element has edge length
	  `smallest_size^(1/NDIMS) * resolution`
- Remeshing with MMG is **conservative by default**: a remesh freezes (keeps as-is)
  every quiet element and only refines, repairs, or coarsens the elements that a
  specific rule flags, chiefly ones whose plastic strain grew since the last remesh.
  This replaces an earlier, simpler scheme that rebuilt the whole mesh from a
  plastic-strain-scaled size field every remesh. See
  [Conservative remeshing](#conservative-remeshing-freeze--required-policy) below.

:::danger `mmg_hmin_factor` and `mmg_hmax_factor` are retired
These two parameters no longer exist; using them now exits with "unknown or retired
key." Use `mesh.smallest_size`/`mesh.largest_size` instead. To keep the same element
sizes as before, convert the old values: `largest_size = mmg_hmax_factor^NDIMS` and
`smallest_size = mmg_hmin_factor^NDIMS / mmg_remesh_defensive_tiny_ratio` (the old
defaults, `mmg_hmax_factor = 2.0`/`mmg_hmin_factor = 0.2`, convert to
`largest_size = 4`/`smallest_size = 0.0267` in 2D and `largest_size = 8`/
`smallest_size = 0.00533` in 3D, using the new default `mmg_remesh_defensive_tiny_ratio = 1.5`).
:::

## Screenshots
- `examples/core-complex-mmg.cfg`
- `param.mesh.resolution`: 1 km
![examples of adaptive meshing for different hmax and hmin values](../../tutorial/img/mmg-results.png)


## Technical details

### Parameters for MMG

- `mmg_debug`: Turn on/off *debug* mode. In debug mode, MMG checks if all structures are allocated.
- `mmg_verbose`: Level of verbosity, -1 to 10, for MMG's own library output.
- `mesh.meshing_verbosity`: Screen output of DES's own remesh bookkeeping (not MMG's).
  At the default `-1`, a remesh prints only its trigger line, "Remeshing starts",
  "New mesh" and "Remeshing finished"; each MMG quality retry still prints one line
  naming the bad elements and what was unfrozen. Set it to `0` to restore the full
  stage-by-stage log (`[metric]`, `[collapse]`, `[freeze]`, `[unfreeze]`, `[require]`,
  `[corner]`, `[mmg]`, `[restore]`, `[GPU mem]`, `[quality]`), useful when tuning the
  `mmg_remesh_*` parameters below. `1`-`3` add Triangle/TetGen's own `-V` verbosity on top.
- `mesh.smallest_size`/`mesh.largest_size`: set MMG's minimum/maximum element edge
  length (see above); not MMG-specific, they also bound `meshing_option = 2`'s coarse zone.
- `mmg_hausd_factor`: Global Hausdorff distance (on all boundaries in the mesh), as a
  factor of `mesh.resolution`. Roughly speaking, the allowed difference between the
  boundary before and after mesh refinement or optimization. At the default 0.01, MMG
  refines a sharply bent free surface down to its size floor and can trigger the
  tiny-element check at nearly every quality pass; use 0.02-0.05 along a 3D fault scarp
  and 0.1 on the top/wall ridges next to restored side walls.

For more MMG parameters, refer to https://mmgtools.github.io/libmmg3d_8h.html#a964a06109019542d04f12263c3fae24d

For instance,
```JSON
mmg_debug = 0
mmg_verbose = 0
mmg_hausd_factor = 0.01
```

### Conservative remeshing (freeze / required policy)

Every MMG remesh defaults to **conservative**: it starts by
assuming every element is frozen (kept exactly as it is) and only refines, repairs,
or frees the elements a specific rule flags. This replaces an earlier scheme that
rebuilt the whole mesh from a plastic-strain-scaled size field at every remesh,
which diffused and coarsened the quiet far field over time.

In plain terms, by default:

- An element whose plastic strain grew by more than `mmg_remesh_active_plstrain`
  since the last remesh is split (its existing nodes are kept, so the band's strain
  carries over exactly).
- A distorted or tiny element is repaired by moving its nodes.
- An element far from its current size target is freed to coarsen or split.
- Most boundary nodes stay pinned; `remeshing_option = 13`'s restored side walls and
  the bottom boundary never move except through the specific rules that are allowed to.

This policy decides which elements MMG rebuilds. How the fields move onto the
rebuilt elements is a separate choice: the experimental
[conservative transfer](../../theory/remeshing.md#conservative-transfer-experimental)
options keep integrated quantities such as each material's volume and the
sensible heat.

| Parameter | Default | Effect |
|---|---|---|
| `mmg_remesh_active_plstrain` | 0.01 | Plastic-strain increment since the last remesh above which an element is split. Raise it to freeze more of a band; lower it (keep it > 0) to split more. |
| `mmg_remesh_defensive_quality_ratio` | 1.5 | Repairs an element once its quality falls below `min_quality` times this ratio, before it hits the remesh-triggering `min_quality` itself. 1 repairs only once the trigger is reached. |
| `mmg_remesh_defensive_tiny_ratio` | 1.5 | Gap, in element size, between the tiny-element remesh trigger and the smallest element MMG will build. Lower (minimum 1) means less of a gap, so back-to-back remeshes are more likely. |
| `mmg_remesh_size_recovery_ratio` | 1.4 | A quiet element finer than this factor times its size target is freed to coarsen. `0` disables size recovery (and the t = 0 weak-zone refinement); values above 1 free fewer fossil-fine elements. |
| `mmg_metric_refine_coeff` | 5 | Plastic-strain sensitivity of the target element size: target volume scales by `1/(1 + coeff * plastic_strain)`. `0` disables plastic refinement from a fresh start. Higher meshes a strained zone finer, at the cost of more elements and often a shorter time step. |
| `mmg_metric_refine_recover` | no | `no` (default): once refined, a node keeps its finest size target even as plastic strain there drops. `yes`: the target tracks the current plastic strain instead, so a refined zone can coarsen again. |
| `mmg_aniso_wall_ratio` | 0 (off) | At a `remeshing_option = 13` restored inflow wall, `>= 1` coarsens elements normal to the wall while keeping them fine along it (an aspect ratio), so an incoming column is carried by fewer, wider elements. |

Start from `examples/core-complex-mmg.cfg`, which lists every MMG key with a
one-line hint. `mmg_metric_refine_coeff` and `mmg_remesh_active_plstrain` are the
two most worth tuning first; in 3D, also `mmg_hausd_factor`.

:::caution Breaking: old checkpoints cannot restart
Conservative remeshing persists new per-node/per-element state (plastic strain since
the last remesh, size targets) in the checkpoint. A checkpoint written before this
change does not have that state, and restarting from it exits with a restart-mismatch
error (see [Checkpointing and restart](../running/restart.md)).
Finish or discard runs on the old binary before upgrading.
:::

### Using MMG for remeshing

MMG is built with every DES3D executable: `make` pulls it in as a git submodule and
builds it under `mmg/build` with CMake, with no manual install or path configuration.
`remesh()` calls `optimize_mesh()` (`optimize_mesh_2d()` in 2D) for an unstructured
mesh, `mesh.meshing_elem_shape = 0`; the structured meshes (`meshing_elem_shape = 1`,
and `2` in 2D) are regenerated instead.

### `optimize_mesh()`

#### Options for the boundaries

`mesh.remeshing_option` decides which boundaries are put back in place before MMG
adapts the mesh; it does not change how MMG sizes the elements.

| `remeshing_option` | Before MMG runs |
|---|---|
| `0` (default) | No boundary is modified. |
| `1` | The bottom nodes move back to the initial depth (`flatten_bottom`), and side-wall nodes left just above or below it are deleted. |
| `12` | 2D only: the x0 wall nodes move to the x of the wall's top corner (`flatten_x0`), and nodes left outside are deleted. For a wall pushed over a fixed bottom whose foot lags its top. |
| `13` | The bottom and the side walls (x0 and x1; y0 and y1 in 3D) move back to their initial positions, and material entering through a side wall takes the structure recorded at that wall. `--help` gives the details. |

#### Workflow during remeshing with MMG

1. Put back the boundaries the option selects (`flatten_*`), marking the nodes past or
   within reach of a restored plane.
2. Compute each node's target element size on the current mesh (`compute_metric_field`).
3. Remove the material left outside a restored boundary (`collapse_outside_nodes`), which
   would otherwise leave inverted elements.
4. Decide which nodes and elements MMG may change (`detect_flatten_broken`,
   `mark_quiet_required`), following the
   [conservative policy](#conservative-remeshing-freeze--required-policy) above.
5. With `remeshing_option = 13` and `mmg_aniso_wall_ratio > 0`, build the anisotropic
   metric at the restored walls.
6. Run MMG under the quality gate (`mmg_adapt_quality_gated`), which frees more of the mesh
   and retries when the result is not good enough.
7. Update the mesh-related data from the adapted mesh.

---

## Using MMG for initial mesh generation

For large 3D models (roughly >5 million elements), TetGen can be slow or
crash during the initial mesh generation step. DES3D supports an
optional two-stage initialization that uses TetGen to create a coarse
seed mesh and then refines it with MMG to the target resolution.

Enable it in your config file:

```cfg
use_mmg_init = 1
mmg_init_coarsening_factor = 10.0   # TetGen seed element volumes scaled by factor^NDIMS
```


| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_mmg_init` | `0` | Set to `1` to enable two-stage MMG initialization |
| `mmg_init_coarsening_factor` | `10.0` | TetGen builds its coarse seed mesh with element volumes scaled by `factor^NDIMS`; MMG then refines it to the target resolution. Higher = smaller coarse mesh = faster TetGen but more MMG work. |

:::tip When to use
Enable `use_mmg_init` when your 3D model has more than ~2 million target
elements and TetGen initialization takes more than a few minutes or
produces memory errors.
:::
