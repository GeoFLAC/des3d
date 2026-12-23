---
sidebar_position: 1
slug: /tutorial/couplinggospl
title: Coupling with GoSPL
description: Learn how to couple DynEarthSol with GoSPL for landscape evolution modeling
---

import useBaseUrl from '@docusaurus/useBaseUrl';

# Coupling DynEarthSol with GoSPL

This tutorial runs DynEarthSol coupled with **GoSPL** (Global Scalable Paleo Landscape Evolution) to simulate the interaction between tectonic deformation and surface processes like erosion and sediment transport.

:::info At a glance

| | |
| --- | --- |
| Dimension | 3D |
| Build | `make ndims=3 usegospl=1`, with GoSPL installed; see [Coupling with GoSPL](../../user-guide/model-setup/gospl.md#installation) |
| Run time | depends on domain size; see the tips on shrinking the domain |
| Inputs | `gospl_driver/examples/` in the DynEarthSol repository |
| Checked with | revision not recorded on this page |

:::

## What is GoSPL?


[GoSPL](https://github.com/Geodels/gospl) is a Python-based landscape evolution model that simulates:
- **Hillslope diffusion** — DES already does this natively (`surface_process_option = 1`, `surface_diffusivity`); see e.g. [Rifting a brittle crust: a core complex](../../tutorial/tectonics/core-complex.md)
- **River incision and sediment transport** — new to DES, added through the coupling
- **Marine deposition** — also added through the coupling
- **Flexural isostasy** — GoSPL's own simplified stand-in for tectonics; coupled with DES, much more sophisticated tectonic motions are available instead, through DES's own mechanical solver

When coupled with DynEarthSol, you can study how tectonic processes (uplift, extension, compression) interact with surface erosion over geological timescales.

## Prerequisites

- ✅ GoSPL, `gospl_extensions` and DynEarthSol built in 3D with
  `usegospl=1`, as in [Coupling with GoSPL: Installation](../../user-guide/model-setup/gospl.md#installation),
  or the Docker image of [Running with Docker](../../user-guide/model-setup/gospl.md#running-with-docker),
  which has them all
- ✅ Read [How coupling works](../../user-guide/model-setup/gospl.md#how-coupling-works): what DES and GoSPL
  exchange at each coupling event, and the limits of the coupling

## Worked example: a Gaussian weak zone rift


The [`gospl_driver/examples`](https://github.com/GeoFLAC/DynEarthSol/tree/master/gospl_driver/examples)
directory holds a ready-to-run pair of files: a DES config,
`gaussian-weakzone-3d-with-gospl.cfg`, and its GoSPL YAML,
`gospl_config_gaussian_weakzone_3D.yml`. The parameters were chosen to match
[an ASPECT + FastScape reference model](https://jaykeum.github.io/aspect-fastscape-coupling/docs/), so the results are comparable to
that work (in review for JGR). The weak zone's Gaussian along-strike shift (`weakzone_option
= 4`) is explained in [Weak zones](../../user-guide/model-setup/weak-zones.md#gaussian-along-strike-shift-weakzone_option--4).

| | Setting |
|---|---|
| Domain | 100 × 80 × 10 km, 1 km base mesh resolution, GoSPL mesh at 500 m |
| Forcing | ±1.5 cm/yr extension in x; a Gaussian weak zone seeds the rift |
| Duration | 1 Myr, output every 20 kyr, coupling every 200 steps |
| Surface law | `K = 1e-5`, `m = 0.4`, `n = 1`, hillslope `Ka = 1e-2` m²/yr |
| Boundaries | East and west open, north and south fixed base-level outlets (`bc: 'fofo'`) |
| Sea level | −2000 m, so marine processes stay inactive |

### Exercise 1: run the reference case

```bash
conda activate gospl
cd DynEarthSol/gospl_driver/examples   # the YAML path resolves from here
../../dynearthsol-gospl ./gaussian-weakzone-3d-with-gospl.cfg
```

If you prefer to manage the environment yourself, set `PYTHONPATH` and run the
executable directly:

```bash
conda activate gospl
export PYTHONPATH="$HOME/opt/gospl_extensions/cpp_interface:${PYTHONPATH}"
cd DynEarthSol/gospl_driver/examples
../../dynearthsol3d ./gaussian-weakzone-3d-with-gospl.cfg
```

Watch for the coupling messages in the log. Output is written to
`output_gaussian_weakzone_3D/` every 20 kyr.

![Plastic strain in standalone DynEarthSol (left), coupled DynEarthSol (middle) and topography with flow accumulation in GoSPL (right) at 0.12, 0.24, 0.36 and 0.48 Myr](../img/DES_standalone_coupled_comparison.png)

Things to look for as the run proceeds:

- a rift valley opening above the weak zone, with uplifted flanks;
- channels organizing down those flanks as the relief grows;
- sediment accumulating in the axial low.

### Exercise 2: adjust the problem size

If the progress of the example model is found to be too slow on your computing environment, consider reducing the problem size. Three independent ways to do that:

- **Shrink the domain.** To advance significantly in model time over a reasonable amount of wall clock time, it is recommended to reduce the `y` dimension, originally 80 km, down to 10 km or so, keeping everything else the same. The Gaussian geometry of the weak zone will be lost but the action of the coupled physics will be still visible.
- **Start with larger elements.** Raise `resolution` (default `1e3`, in `[mesh]`) — it sets the base target element size for both the initial mesh and every remeshing target afterward, so a larger value means fewer, coarser elements from the very first step, across the whole domain, not just where strain localizes. This is the most direct lever on element count and wall-clock time; it leaves the domain size and the Gaussian weak zone's shape untouched.
- **Cap how finely the weak zone refines, instead.** Lower `mmg_metric_refine_coeff` (default 5, in `[mesh]`) — it sets how strongly plastic strain drives local refinement, with target element volume scaling as `1/(1 + coeff · plastic_strain)`, so a smaller value keeps the strained band coarser and the element count down without touching the domain size or losing the Gaussian weak zone's along-strike shape. See [Conservative remeshing](../../user-guide/numerical-controls/mmg.md#conservative-remeshing-freeze--required-policy) for the full parameter set this belongs to.

Finish this exercise before moving on: settle on a domain size, `resolution`,
and/or `mmg_metric_refine_coeff` that finishes in a reasonable time on your
machine, and keep that `.cfg` around — the compression exercise below reuses it.

### Exercise 3: vary the erodibility

Change one line in the YAML, `spl: K`, and rerun. Nothing needs rebuilding.

| Run | `spl: K` | What you should see |
|-----|----------|---------------------|
| Reference | `1.0e-5` | Rivers keep pace with uplift; moderate flank relief |
| Weak erosion | `1.0e-6` | Tectonics dominates: higher, sharper flanks, little sediment |
| Strong erosion | `1.0e-4` | Flanks worn down as they rise; the valley fills faster |

As an optional second experiment, set `gospl_coupling_frequency = 50` in the
`.cfg` and check whether the result changes. If it does, the coupling interval
was too coarse.

Change one parameter at a time, and keep a log of what you changed.

### Exercise 4: a compression case

Everything so far has been extensional. This exercise reuses whichever
reduced-size setup you settled on in
[Exercise 2](#exercise-2-adjust-the-problem-size), so the run stays fast
enough to watch. Before running anything:

1. Make sure you have a scaled-down `.cfg` from Exercise 2 that finishes in a
   reasonable time on your machine.
2. Copy that file to a new name, e.g. `cp your-scaled-down.cfg compression.cfg`.
3. In the new file's `[bc]` section, flip the sign of `vbc_val_x0` and
   `vbc_val_x1`: whatever value was pulling the two end walls apart
   (extension) now pushes them together (convergence) at the same rate.
   Everything else — domain size, `mmg_metric_refine_coeff`, the dipping weak
   zone — stays as it was.

Only once the copy exists and both signs are flipped, run it the same way as
Exercise 1, pointing at the new file:

```bash
../../dynearthsol-gospl ./compression.cfg
```

Where the reference case opens a rift valley, this one should raise a
shortening welt along the weak zone instead, with GoSPL now eroding the
rising relief and depositing in the lows beside it rather than filling an
axial graben. See [Visualizing results](../../user-guide/model-setup/gospl.md#visualizing-results) to watch
the two cases side by side.


## Next Steps


- Copy the example pair to start your own model, rather than writing configs from scratch;
  [Coupling with GoSPL](../../user-guide/model-setup/gospl.md#configuration) lists every coupling option
- Learn about [GoSPL configuration options](https://gospl.readthedocs.io/)
- See the [example configurations](https://github.com/GeoFLAC/DynEarthSol/tree/master/gospl_driver/examples) and their README for the parameter rationale
- Read [`gospl_driver/README.md`](https://github.com/GeoFLAC/DynEarthSol/tree/master/gospl_driver/README.md) for the coupling in detail
