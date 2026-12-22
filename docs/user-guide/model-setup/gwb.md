---
sidebar_position: 10
slug: /user-guide/gwb
title: Initial conditions from Geodynamic World Builder
description: Build DynEarthSol with GWB, take the initial temperature, materials and weak zone from a world file, and write a world that DES can use
---

# Initial conditions from Geodynamic World Builder

The [Geodynamic World Builder](https://geodynamicworldbuilder.github.io/)
(GWB, Fraters et al. 2019) describes a model's starting state as a list of
features, continental and oceanic plates, subducting slabs, faults, mantle
layers and plumes, each with its own temperature and composition models, in
one JSON file, the *world*. DES can take three of its initial fields from a
world: the temperature, the material of every marker and the weak zone.
[The GWB tutorial](../../tutorial/tectonics/gwb.md) works through three
examples.

## Building with GWB


- ✅ GWB (CMake 3.5 or newer, a C++14 compiler) built as a shared library and
  installed, in under a minute on 4 cores:
  ```bash
  git clone https://github.com/GeodynamicWorldBuilder/WorldBuilder.git
  cmake -S WorldBuilder -B WorldBuilder/build -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=ON -DWB_ENABLE_TESTS=OFF -DWB_ENABLE_PYTHON=OFF \
    -DWB_MAKE_FORTRAN_WRAPPER=OFF -DCMAKE_INSTALL_PREFIX=$HOME/opt/WorldBuilder
  cmake --build WorldBuilder/build -j 4
  cmake --install WorldBuilder/build
  ```
  The `OFF` options skip parts DES does not use; with Python on, the install
  also runs GWB's `setup.py install` into the active Python. GWB installs its
  library in `bin/`, not `lib/`. Its `gwb-dat`, which prints a world's fields
  at given points, is not installed and stays in `WorldBuilder/build/bin/`.
- ✅ DynEarthSol with [GeoFLAC/DynEarthSol#117](https://github.com/GeoFLAC/DynEarthSol/pull/117),
  which adds option 936, built with `usegwb=1` (and `GWB_DIR` if GWB is not in
  `~/opt/WorldBuilder`); see [Build](../../getting-started/installation.md):
  ```bash
  make ndims=2 usegwb=1 GWB_DIR=$HOME/opt/WorldBuilder
  ```

## How it works


One input names the world, `ic.gwb_filename`. Option 936 of three `[ic]`
options takes a field from it; any of them can be used alone or together with
DES's other options. (936 reads as "gwb": 9 is a g, 3 on its side a w, 6 a b.)

| Option | Field | From the world |
|---|---|---|
| `temperature_option = 936` | temperature of every node | GWB temperature |
| `mattype_option = 936` | material of every marker | GWB composition *i* is mattype *i* |
| `weakzone_option = 936` | `weakzone_plstrain` in the weak elements, uniform or (with `gwb_fault_is_gaussian`) a Gaussian across the fault | the elements whose centroid lies in a GWB `fault` feature |

```cfg
[ic]
gwb_filename = gwb-subduction.wb
temperature_option = 936
mattype_option = 936
weakzone_option = 936
weakzone_plstrain = 1
```

- **Where the world is queried.** A point of the initial mesh lies at depth −z,
  since z = 0 is the surface. In 2D the world must have a `cross section`, and
  DES's x is the distance along it; in 3D, DES's x and y are the world's map
  coordinates and no cross section is needed.
- **When.** Only while the model is initialized; the world is then released.
  A restart cannot re-seed its weak zone from the world:
  `is_restarting_weakzone = yes` with `weakzone_option = 936` is an error.
- **Remeshing.** Materials ride on the markers, and temperature and plastic
  strain are carried over as usual. With MMG, DES refines the weak zone at
  t = 0, so a GWB fault also gets a finer initial mesh.

## Writing a world for DES


### Every point needs a material

GWB compositions are numbered 0, 1, 2, …; DES reads composition *i* as
mattype *i*, so number them in the order of the cfg's `[mat]` arrays. A marker
takes the composition that holds at least half of it. The world must give one
to every point of the domain, the mantle included: a marker with none, or with
only a composition ≥ `num_materials`, stops the run (exit 12) and names its
position and fractions.

In practice, give the mantle layer a composition of its own and fill each
plate and slab below its crust:

```json
{"model":"mantle layer", "name":"mantle", "max depth":300e3, "coordinates":[...],
 "composition models":[{"model":"uniform", "compositions":[2]}]},
{"model":"continental plate", "name":"overriding plate", "max depth":100e3, "coordinates":[...],
 "composition models":[{"model":"uniform", "compositions":[1], "max depth":35e3},
                       {"model":"uniform", "compositions":[2], "min depth":35e3, "max depth":100e3}]}
```

A later feature overrides an earlier one where they overlap, and a composition
model replaces the compositions it does not list with zero.

### Faults

Every `fault` feature is a weak zone. Two GWB conventions decide where:

- **A fault starts at its `min depth`.** Its `coordinates` are the trace of the
  fault surface at that depth, not at the surface. A fault confined to 5–10 km
  depth on a plane that crosses the surface at x = 50 km and dips 60° has its
  trace at x = 50 − 5/tan 60° = 47.113 km.
- **Segment length plus thickness must reach the deepest point.** A point
  deeper than the fault's total segment length plus its thickness lies outside
  it, even within `max depth`. Make the segments long enough, and let `max
  depth` end the fault.

A GWB fault's `thickness` is measured across the fault, while DES's
`weakzone_halfwidth` is measured horizontally: a planar DES zone of half-width
*h* dipping at θ is a GWB fault of thickness 2 *h* sin θ.

A fault without composition or temperature models changes neither, so a
plate-interface fault can be added on top of the materials and temperatures
above it.

By default every element in a fault gets the same `weakzone_plstrain`. With
`ic.gwb_fault_is_gaussian = yes`, the plastic strain falls off away from the
fault's plane as a Gaussian,

```text
plstrain = weakzone_plstrain × exp(−d² / 2σ²)
```

where *d* is the element centroid's distance from the plane (GWB measures it
across the fault, like the thickness) and σ is `ic.weakzone_standard_deviation`,
in metres. The fault's thickness still bounds the zone, so make it about 4–6 σ
for the strain to fade before the edge. An element in several faults takes the
largest value; GWB finds each fault's plane by its name, so the faults need
distinct names.

### Temperature

Set `bc.mantle_temperature` to the world's `potential mantle temperature`. DES
also takes the bottom temperature as the largest initial temperature.

### Initial stress

DES starts from a lithostatic stress, the reference pressure of
`control.ref_pressure_option`, which the side walls and the Winkler bottom also
use. The examples take it from the mantle (`ref_pressure_option = 0`,
`mat.mattype_ref = 2`). PREM's (option 1) is interpolated between table rows
35 km apart whose rounding gives each interval a slightly different density;
the excess over the model's own weight then steps at every row, which shows as
horizontal stripes, at 80, 115, 150 and 185 km depth, in a quiet model's strain
rate.

## Errors


| Symptom | Cause |
|---|---|
| exit 31: `... 936 needs the Geodynamic World Builder: build with usegwb=1` | DES was built without GWB |
| exit 11: `... 936 needs ic.gwb_filename` | no world named |
| exit 20: `cannot open ic.gwb_filename` | the world file is missing |
| exit 11: `ic.weakzone_option 936 cannot re-seed the weak zone of a restart` | a restart with `is_restarting_weakzone = yes` |
| exit 11: `Error: Geodynamic World Builder, world '...': ...` | GWB rejected the world; its own message follows. In 2D, a world without a `cross section` is one cause |
| exit 12: `... defines no material at x = (...)` | `mattype_option = 936` and a marker without a composition of at least 0.5 below `num_materials`; see [Every point needs a material](#every-point-needs-a-material) |
| exit 12: `ic.weakzone_option 936 needs a fault feature` | the world has no `fault` |
| exit 12: `ic.gwb_fault_is_gaussian needs the faults ... to have distinct names` | two faults share a name |
| exit 11: `ic.gwb_fault_is_gaussian needs ic.weakzone_standard_deviation > 0` | σ is 0 or negative |

## Testing


DynEarthSol's `GWB build` workflow builds GWB at a pinned commit, builds DES
in 2D and 3D with `usegwb=1`, and runs `tests/functional/gwb/check_gwb.py`. The
script compares frame 0 of a 2D and a 3D world with GWB's own `gwb-dat`
application point by point: every node temperature, every marker's material
and every weak element. It also checks the error exits above.

## References


- Fraters, M., Thieulot, C., van den Berg, A. & Spakman, W. (2019). The
  Geodynamic World Builder: a solution for complex initial conditions in
  numerical modeling. *Solid Earth*, 10, 1785–1807.
  [doi:10.5194/se-10-1785-2019](https://doi.org/10.5194/se-10-1785-2019)
