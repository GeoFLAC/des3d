---
sidebar_position: 4
slug: /tutorial/subduction
title: Subduction
description: Set up, run and interpret a subduction model with phase changes, a geotherm and a restart with DynEarthSol
---

import useBaseUrl from '@docusaurus/useBaseUrl';

# Subduction

This tutorial pushes an oceanic plate beneath an overriding plate with
DynEarthSol, with serpentinite and eclogite forming on markers as the slab
descends. It builds on [Rifting a brittle crust: a core complex](./core-complex.md):
it keeps that model's skeleton and adds several materials, viscous creep, a
geotherm, a `.poly` geometry, phase changes and material flowing in through
a side wall. It starts from a bundled 2D example, so you can run it as it is
and then change one ingredient at a time. It takes about half an hour.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Build | `make ndims=2`, from a source tree after 30 October 2026 |
| Run time | 22 minutes to 5 Myr on 6 threads, and two more for the restart |
| Inputs | `examples/subduction.cfg`, `examples/poly-subduction.poly` and the tutorial package |
| Checked with | DynEarthSol `68cc2a0` (slab-tip depths, mesh growth and step count as stated; serpentinite and eclogite counts within 10 %; deepest trench point about 1 km deeper than stated, within the run-to-run scatter described under Exercise 1) |

:::

## What you will learn

- How a slab-shaped initial geometry is built with a `.poly` file
- How viscous creep and a geotherm make the deep slab and the mantle wedge
  flow
- How marker phase changes add serpentinite and eclogite as the slab descends,
  and what the virtual-topology grid does for them
- How remeshing with MMG keeps the side walls in place while material flows
  in through one of them, and refines along the plate interface
- How to read the output: material, viscosity, temperature and velocity
- How to restart a run from a checkpoint with a changed boundary condition,
  and read what the model does when its forcing stops

What it adds to the core complex, one ingredient at a time:

| Ingredient | Core complex | Subduction |
|---|---|---|
| Geometry | A box, refined in the middle by the config | A `.poly` file with a slab already in the mantle |
| Materials | One | Six populated, four reserved for phase-change products |
| Rheology | Elasto-plastic | Elasto-visco-plastic with a geotherm |
| Seed | One planar weak zone | One dipping segment along the slab top |
| Walls | Both pulled apart | One pushed in, one fixed; material flows in through the wall |
| Phase changes | None | Serpentinization and eclogitization on a marker grid |
| Remeshing | Bottom restored | Bottom and side walls restored, which needs MMG |
| Run time, 6 threads | 12 minutes to 100 kyr | 22 minutes to 5 Myr |

Every run time quoted on this page is the wall-clock time on 6 threads of an
Apple M3 Max laptop; a 4-core machine of a few years ago takes two to three
times longer.

The tutorial has four steps, geometry, configuration, run, and what to look
for, followed by an exercise and a restart case.

:::tip Workshop package
For a hands-on class, download the <a href={useBaseUrl('/downloads/des-tectonics/DES-Tectonics-Tutorial.zip')}>tutorial package</a> (12 MB).
It holds a Jupyter notebook that draws every figure of this tutorial and of
the [core complex](./core-complex.md), the configs of both and all exercises
with the shell commands to run them, and reference results so the plots work
before your own runs finish. Start with its README; `resources/SETUP.md` has a
short build recipe.
:::

## Prerequisites

- ✅ [Rifting a brittle crust: a core complex](./core-complex.md): its build,
  its section on how the model works (plasticity, strain softening, weak
  zones, wall velocities, remeshing and markers) and its four steps
- ✅ Read [Making a complex mesh with `.poly` file](../../user-guide/model-setup/poly-meshes.md):
  this model reads its slab geometry from one
- ✅ Read [Weak zones](../../user-guide/model-setup/weak-zones.md): this model
  seeds the plate interface with a segment weak zone

## How the model works

On top of the elasto-plastic layer of the core complex, this model uses
`elasto-visco-plastic` rheology, a geotherm and phase changes.

| Component | Controls | Key parameters |
|-----------|----------|----------------|
| Viscous (power-law creep) | Ductile flow where it is hot | `visc_exponent`, `visc_coefficient`, `visc_activation_energy`, `min_viscosity`, `max_viscosity` |
| Temperature | Viscosity through creep; density through `alpha` | `temperature_option`, `oceanic_plate_age_in_yr`, `surface_temperature`, `mantle_temperature` |
| Phase changes | Marker material conversion at pressure–temperature boundaries | `phase_change_option`, `mattype_*`, `has_serpentinization`, `has_eclogitization` |

### Thermal structure

The core complex is isothermal. This model sets an initial geotherm by half-space cooling
(`temperature_option = 0`, `oceanic_plate_age_in_yr`), and temperature then
evolves by conduction and advection. It feeds back into the viscosity through
the creep law, which is what makes the deep slab and the mantle wedge flow.
The other options are for continents: 1 is a linear continental gradient
over `lithospheric_thickness`, 2 adds the equilibrium of crustal radiogenic
heating, 3 puts an adiabatic mantle under the continental gradient, and 90
reads a temperature grid from a file.

## The model

:::note This tutorial needs a recent master
The example below, `examples/subduction.cfg`, and the phase-change engine it
uses (`phase_change_option = 3` on a virtual-topology marker grid) reached
DynEarthSol `master` on 30 October 2026 with
[pull request #110](https://github.com/GeoFLAC/DynEarthSol/pull/110). A clone
or build from before that date does not have them: `git pull` and rebuild
with `make ndims=2` first. A quick check is
`./dynearthsol2d --help | grep -c serpentinization`, which must print a
number above zero.
:::

The example
[`examples/subduction.cfg`](https://github.com/GeoFLAC/DynEarthSol/blob/master/examples/subduction.cfg)
with its mesh file `poly-subduction.poly` pushes an oceanic plate under a
fixed overriding plate. A short slab is already in the mantle at the start,
so the plate interface exists from the first step. Two metamorphic reactions
run on the markers as the slab descends: mantle just above the slab top
becomes **serpentinite**, a weak and light layer that lubricates the
interface, and slab crust that sinks past the basalt-to-eclogite boundary
becomes **eclogite**, dense enough to add slab pull. Everything that was
missing from the core complex appears here: several materials, viscous creep, a
geotherm, a `.poly` geometry, phase changes and material flowing in through
a side wall.

| | Setting |
|---|---|
| Domain | 400 × 160 km, 6 km resolution, a 10 km halo of refined mantle around the slab (`poly-subduction.poly`) |
| Initial slab | Oceanic crust 7 km thick, from the trench at x = 125–139 km dipping 30° to 40 km depth |
| Forcing | Left plate pushed at +1e-9 m/s (3.15 cm/yr) into a fixed right wall (`vbc_val_x1 = 0`) |
| Duration | 5 Myr, a frame every 50 kyr; about 23 min alone on 6 threads, 31 min when two runs share the machine; 5.8 million steps |
| Rheology | `elasto-visco-plastic`, 10 materials of which 6 are populated; cohesion 40 → 4 MPa and friction 30° → 15° over 0.1 plastic strain; sediment and serpentinite at 3° |
| Phase changes | `phase_change_option = 3`: serpentinization and eclogitization on, the other rules off |
| Weak zone | One 30° segment along the slab top (`weakzone_option = 5`), seeding the plate interface |
| Thermal | Half-space cooling, 80 Myr plate; surface 273 K, mantle 1573 K |
| Remeshing | MMG required; `remeshing_option = 13` restores the side walls so the incoming plate keeps its layering |
| Surface | Hillslope diffusion, `surface_diffusivity = 5e-7` m²/s; deposits become sediment |

### Step 1: The initial geometry and mesh

A subducting slab needs a pre-existing dipping interface, which a weak zone
alone cannot supply. `poly-subduction.poly` defines it as a region of oceanic
crust already inside the mantle, following
[Making a complex mesh with `.poly` file](../../user-guide/model-setup/poly-meshes.md):

```
 0------------------------------------------7  z = 0: top, free surface
 1------------------------------------------6  z = -2 km: sediment / crust
 2----12--8=====9--13-----------------------5  z = -9 km: crust / mantle
 |      \  \  0  \   \                      |
 |       \  10----11   15                   |  10-11: slab end, cut normal to the dip
 |        \         \ /                     |  12-14: halo below the slab
 |         14-------/                       |  13-15: halo above the slab
 |                                          |
 3------------------------------------------4  z = -160 km: bottom
```

| Region | Material | Max element area | What it is |
|---|---|---|---|
| 0 | 3, sediment | 4 km² | The top 2 km across the whole domain |
| 1 | 0, oceanic crust | 8 km² | 2 to 9 km depth across the whole domain |
| 2 | 0, oceanic crust | 8 km² | The slab, 7 km thick, 30° dip, ending at 34–40 km depth |
| 3 | 2, mantle | 10 km² | A 10 km halo around the slab, refined so the serpentinite layer is resolved |
| 4 | 2, mantle | 1000 km² | The rest of the mantle, coarse |

Three things to notice:

- No region holds serpentinite or eclogite. Those materials exist only
  because the phase-change rules create them.
- The halo is what makes the example affordable: 6 km elements everywhere
  except a band where the interface needs them finer.
- The internal segments shape only the initial mesh: MMG remeshes without
  them. After the first remesh the slab is carried by the markers alone, which
  is why `has_marker_output = yes` is set.

![Initial geometry around the trench: sediment over oceanic crust, the 7 km slab dipping 30° to 40 km depth, the refined mantle halo, and the 3 km virtual-topology grid with the cells above the slab top that turn mantle into serpentinite](../img/tectonics/subduction-geometry.svg)

The grid drawn over the slab is the virtual topology used by the
serpentinization rule, explained [below](#the-phase-change-rules). Its cells
are half an element wide, so the one-element-thick slab crust gets its own
row of crust-dominant cells instead of being averaged with the mantle.

### Step 2: The configuration

```cfg title="subduction.cfg (abridged; the file itself is fully commented)"
[sim]
modelname = model-subduction
max_time_in_yr = 5e6
output_time_interval_in_yr = 50e3
has_marker_output = yes

[mesh]
meshing_option = 90
poly_filename = poly-subduction.poly
xlength = 400e3
zlength = 160e3
resolution = 6e3            # times vt_size = serpentinization grid cell
smallest_size = 0.04
quality_check_step_interval = 1000
min_quality = 0.2
remeshing_option = 13       # restore the side walls (needs MMG)
mmg_hausd_factor = 0.1
max_boundary_distortion = 1
mmg_aniso_wall_ratio = 2

[markers]
init_marker_option = 1
replenishment_option = 12

[control]
ref_pressure_option = 1     # PREM
surface_process_option = 1
surface_diffusivity = 5e-7
inertial_scaling = 1e4

[bc]
surface_temperature = 273
mantle_temperature = 1573
vbc_x0 = 1
vbc_x1 = 1
vbc_val_x0 = 1e-9           # +x, 3.15 cm/yr
vbc_val_x1 = 0              # fixed backstop
has_water_loading = no

[ic]
weakzone_option = 5
weakzone_plstrain = 1
weakzone_num_segments = 1
weakzone_segments_inclination = [30]
weakzone_segments_halfwidth   = [0.6]
weakzone_segments_xcenter     = [0.42]
weakzone_segments_zcenter     = [0.135625]
weakzone_segments_depth_min   = [0.000]
weakzone_segments_depth_max   = [0.19375]
weakzone_segments_x_min       = [0.275]
weakzone_segments_x_max       = [0.575]
oceanic_plate_age_in_yr = 80e6

[mat]
rheology_type = elasto-visco-plastic
num_materials = 10
phase_change_option = 3
mattype_oceanic_crust = 0
mattype_mantle = 2
mattype_sediment = 3
mattype_serpentinite = 4
mattype_eclogite = 5
serpentinization_thickness = 5e3
#                 [ ocean0   (1)      mant2   sed3    serp4   eclg5  ... ]
rho0            = [ 2880,    2800,    3300,   2400,   3200,   3480,  ... ]
friction_angle0 = [ 30,      30,      30,     3,      3,      30,    ... ]
friction_angle1 = [ 15,      15,      15,     3,      3,      15,    ... ]
pls1            = [ 0.1 ]
max_viscosity = 1e24
min_viscosity = 1e19
```

Section by section, with what is new relative to the core complex:

- **`[sim]`** writes a frame every 50 kyr and the markers with it, since the
  materials live on the markers once the poly segments are gone.
- **`[mesh]`** reads the `.poly` file (`meshing_option = 90`).
  `remeshing_option = 13` restores the left and right walls to their initial
  positions at every remesh, so the plate entering through the left wall
  arrives with its sediment-over-crust-over-mantle layering intact. This
  option needs MMG. `mmg_aniso_wall_ratio = 2` lets the incoming column be
  carried on elements twice as long normal to the wall as along it.
- **`[markers]`** `replenishment_option = 12` refills an element that has
  lost its markers with its own single material, which keeps thin layers
  from vanishing.
- **`[control]`** `ref_pressure_option = 1` uses the PREM reference
  pressure; the phase-change rules read pressure and temperature at the
  marker's depth below the current free surface. `inertial_scaling = 1e4`
  lengthens the time step ten times over the default, buying speed at a
  known cost in accuracy, which the file's comments quantify.
- **`[bc]`** pushes only the left wall. The right wall is a fixed backstop,
  so the trench sits still in the model frame and the slab is fed from the
  left. The two temperatures set the half-space geotherm with the 80 Myr
  age in `[ic]`.
- **`[ic]`** seeds the interface with a single 30° plastic weak zone along
  the slab top, extending a few km into the mantle wedge. Values are
  fractions of the domain.
- **`[mat]`** has ten material slots. Five are populated by the initial mesh
  or the active rules: oceanic crust, mantle, sediment, serpentinite and
  eclogite. Slot 1 is kept free for continental crust, and four more, hydrous
  mantle, sedimentary rock, metasediment and schist, are the targets of rules
  that are switched off, so they stay empty. Each `mattype_*` tells the rule
  engine which slot plays which role.

#### The phase-change rules

`phase_change_option = 3` runs every 10 steps over all markers. A rule fires
only when its switch is on and its source and target are distinct, valid
materials; the run stops at input otherwise.

| Transition | Rule | Switch |
|---|---|---|
| Mantle → serpentinite | In the antigorite pressure–temperature field (Ulmer & Trommsdorff 1995), shallower than `serpentinization_max_depth` (150 km), and with a grid cell within `serpentinization_thickness` below the marker whose oceanic crust and sediment share exceeds `wet_crust_fraction_threshold` (one half) | `has_serpentinization` (on) |
| Serpentinite → mantle | Above 550 °C and outside the antigorite field | `has_serpentinization` (on) |
| Oceanic crust → eclogite | Past the basalt–eclogite boundary (Hacker 2003); one way | `has_eclogitization` (on) |
| Hydrous mantle → mantle | Chlorite-out boundary (Grove et al. 2009) | `has_hydrous_mantle_dehydration` (off) |
| Sediment → sedimentary rock → metasediment → schist | Compaction, then metamorphic thresholds | `has_sediment_metamorphism` (off) |

The "crust below" test is what makes serpentinization follow the slab
instead of the whole mantle. DES keeps a coarse background grid of marker
materials, the **virtual topology**, with cells of `resolution × vt_size`
(3 km here). A mantle marker looks down through that grid as far as
`serpentinization_thickness`, 5 km here, so one cell, and converts if it
finds a cell that is mostly crust. The grid is built at the start, rebuilt
after each remesh and carried through checkpoints, so a restart continues
with the same cells. Two details worth knowing: the reach is counted in
whole cells, so it can differ from the nominal thickness by up to two
cells; and the pressure the rules read is the element mean stress, not a
fixed lithostat, so tectonic over- and underpressure shift the reaction
boundaries slightly.

The parameters you will change most often:

| Parameter | What it sets |
|-----------|--------------|
| `vbc_val_x0` | Convergence rate, m/s |
| `oceanic_plate_age_in_yr` | Thermal age, hence strength and negative buoyancy, of the incoming plate |
| `friction_angle0/1` of sediment and serpentinite | Plate-interface strength; controls dip and forearc style |
| `serpentinization_thickness` | How thick the weak layer above the slab can grow, in whole grid cells; must be positive and at least one cell, so "none" is `has_serpentinization = no` |
| `has_serpentinization`, `has_eclogitization` | Turn each reaction off for a control run |
| `rho0` of eclogite | Slab pull at depth |
| `surface_diffusivity` | Trench fill and forearc erosion |
| `max_time_in_yr` | 5 Myr is about 160 km of convergence |

### Step 3: Run

Run from `examples/` so the `.poly` path resolves:

```bash
cd DynEarthSol/examples
OMP_NUM_THREADS=6 ../dynearthsol2d subduction.cfg
```

The full run takes about 22 minutes on 6 threads, with the mesh growing from
about 2600 to 4500 elements. Output goes to `model-subduction.save.*`; the
step counter in the log advances about a million steps per 0.9 Myr.

:::tip Smoke run first
Before committing to the full run, set `max_time_in_yr = 500e3` and
`output_time_interval_in_yr = 25e3`. That is 2 to 3 minutes on 6 threads and
already shows the serpentinite layer along the slab top and a sediment-filled
trench, enough to confirm the build, the MMG remeshing and the phase changes
all work. Then restore the two lines.
:::

### Step 4: What to look for

```bash
python ../2vtk.py model-subduction
```

Open `model-subduction.*.vtu` in ParaView. Fields to look at:

- **material** on the markers, to see serpentinite and eclogite appear
- **plastic strain**, the plate interface and any forearc faults
- **viscosity**, the cold slab against the weak wedge
- **temperature**, the slab's thermal anomaly and the heated wedge corner

![Material with velocity arrows (left) and viscosity with isotherms (right) at 0.5, 1, 2.5 and 5 Myr, cropped to the slab: the tip sinks from 48 to 124 km depth, serpentinite (purple) lines the slab top and fills the wedge corner, eclogite (red) grows from the slab tip](../img/tectonics/subduction-evolution.png)

Things to look for as the run proceeds (the figure is the reference run):

- **Serpentinite from the first frame.** The slab is already in place, so
  mantle just above its top converts at once: about 370 markers by 0.5 Myr,
  3200 by 5 Myr. On the viscosity panels this layer sits at the 10¹⁹ Pa s
  floor and is the weakest material in the model.
- **Eclogite starts at the slab tip.** A few dozen markers have converted by
  0.5 Myr, where the tip sits near 50 km; the count grows to about 380 by
  5 Myr, when the deepest 30 km of the slab is eclogite.
- **The slab tip** reaches 50 km at 0.5 Myr, 85 km at 2.5 Myr and about 125
  km at 5 Myr, keeping a dip of 30–35° on its way down. The cold core stays
  at the 10²⁴ Pa s viscosity cap and drags the isotherms down with it.
- **The wedge corner serpentinizes wholesale.** The mantle between the
  overriding plate's crust and the slab top lies within one grid cell of
  crust, so by 2.5 Myr a body 20–25 km thick and 50 km long has converted.
  This is the geometric rule at work, not a thermal one; Exercise 1 shows
  how `serpentinization_thickness` controls it.
- **The trench** fills with sediment and the overriding plate's crust bends
  down into it, while the incoming plate at the left wall keeps its three
  layers thanks to the restored wall.

{/* Numbers are from the DynEarthSol master (cce59ab5b) run subd-master-ref (analysis/examples/376, 379, 384). */}

#### How the mesh keeps up

![Mesh size and remeshing of the reference run: elements grow from 2603 to 4466 over 200 remeshes, split by plastic strain with each remesh marked by its trigger, and the cumulative remesh count by trigger](../img/tectonics/subduction-remeshing.png)

The mesh grows by two thirds over the run, and the left panel shows where
the new elements go. Elements with no plastic strain fall from 2500 to about
2000 as the deforming band widens into them, and they stay coarse at a
median of 4.5 km. Fully softened elements, those past `pls1 = 0.1`, grow from
none to about 1900, 42 % of the mesh, at a median size of 2.1 km against the
6 km resolution and the 1.5 km MMG floor. That is the MMG metric at work:
`mmg_metric_refine_coeff` shrinks the target size where plastic strain has
accumulated, along the plate interface and in the wedge, and nowhere else.

The 200 remeshes have three triggers, each checked every
`quality_check_step_interval` steps. A **tiny element** is one whose area has
dropped below `smallest_size` times the resolution squared. **Low quality** is
an element quality below `min_quality`, 0.2 here. **Bottom drift** is a bottom
node more than `max_boundary_distortion` times `resolution`, 6 km here, from
the 160 km base. The first two are the ordinary triggers and fire throughout.
Bottom drift belongs to the first million years, 26 of its 28 remeshes, while
the slab tip sinks through the lower mantle and the
[Winkler bottom](./core-complex.md#the-bottom-a-winkler-foundation) adjusts;
after that it stops. Each remesh moves
the element count by only a few tens, because the conservative MMG mode
freezes elements that are not yielding, distorted or tiny. Remeshing takes
under 1 % of the wall time; the phase changes take 5 %.

### Exercise 1: change the thickness of the serpentinite layer

`serpentinization_thickness` sets how far above the slab top mantle can
convert, counted in 3 km grid cells. It must be positive, so the zero case
is the rule switched off.

| Run | Thickness | Change | What you should see |
|-----|-----------|--------|---------------------|
| None | 0 km | `has_serpentinization = no` | The interface locks. The slab tip falls behind from 2 Myr on and reaches only 100 km at 5 Myr, the slab necks and tears below the overriding plate, and both plates thicken and buckle: the trench reaches 9 km at 2.5 Myr, 3 km deeper than the reference |
| Reference | 5 km | `serpentinization_thickness = 5e3` (one cell) | Steady subduction to 125 km at 5 Myr; trench deepens to 6.5 km by 3 Myr and recovers to 4 km; about 3200 serpentinite and 380 eclogite markers |
| Thick | 10 km | `serpentinization_thickness = 10e3` (two cells) | Half again as much serpentinite (4600 markers) in a wedge body that reaches further down the slab; trench about 1 km shallower on average, with less swing; slab tip 120 km; a quarter fewer eclogite markers |

![Serpentinite layer none, 5 km and 10 km across the whole 400 km domain at 5 Myr: material, phase-change markers and velocity arrows per run, then slab-tip depth, trench depth and marker counts against time](../img/tectonics/subduction-serp-thickness.png)

What the comparison shows:

- **The weak layer is what makes this model subduct.** Without it the
  sediment seed alone cannot keep the interface slipping; convergence goes
  into thickening and buckling the plates, the slab falls behind and tears
  below the overriding plate, and the velocity arrows show the whole
  overriding plate being pushed instead of the slab sliding under it. Such a
  run also works the mesh hard: the thickened plates load the Winkler bottom
  unevenly and most of its remeshes are bottom-drift triggers, and an earlier
  build of this case died in a remeshing failure at 3.45 Myr.
- **A thicker layer lubricates more.** With two cells the trench is shallower
  by about 1 km on average and swings less, the forearc high is lower, and
  the wedge-corner body is larger. The slab tip ends 4 km shallower.
- **Eclogite responds indirectly.** The 10 km run has about 300 eclogite
  markers at 5 Myr against 380 in the reference. The rule did not change; the
  thicker weak layer keeps the slab crust shallower and warmer where it would
  otherwise cross the reaction boundary.
- **Time step and cost barely change**: 5.7 to 5.9 million steps for the two
  subducting runs, about 22 minutes alone on 6 threads; the locked run takes
  4.3 million steps and 17 minutes because its plates move more slowly.

The reference and the 10 km run were each made twice, on the pull request's
branch and on `master` after the merge, with the same configuration. The
pairs agree on everything above, but differ in detail: the 10 km trench ended
1 km shallower than the reference in one pair and 0.5 km deeper in the other,
and the eclogite deficit was 40 % in one and 22 % in the other. That is the
chaotic scatter of a remeshing model. Read differences of that size as
suggestive, and the locking of the 0 km case, which starts by 1 Myr and grows,
as robust.

### Restart case: stop the convergence and see what carries on

A run can be continued from any frame with changed settings: every frame DES
writes holds the data a restart needs. The reference run's last frame is
frame 100, at 5 Myr. The example is already
set up to restart from it; switch the restart on, give the run another two
million years and stop the push:

```cfg
is_restarting = yes
restarting_from_modelname = model-subduction
restarting_from_frame = 100
max_time_in_yr = 7e6
vbc_val_x0 = 0                    # the left plate is held still
```

The restart runs in the same directory as the parent, reads its frame 100 and
checkpoint, and writes frames 100 to 140 of its own; the extra two million
years take about two minutes. The question it answers is which parts of the model were
driven by the push and which carry on by themselves once convergence stops, as
after a collision or a plate reorganisation.

![The reference run at 5 Myr and its restart at 7 Myr with the left wall held still: material with velocity arrows and viscosity with isotherms, then trench depth and forearc high, slab-tip depth, deep-slab temperature and marker counts from 3 to 7 Myr with the restart marked](../img/tectonics/subduction-stop-convergence.png)

- **The slab stops.** Its tip sank 13 km per million years while pushed and
  less than 1 km in the two million years after. There is no slab pull to
  speak of here: the plate it hangs from is held at the wall, and sinking
  further would mean stretching a plate at the 10²⁴ Pa s viscosity cap. This
  model subducts because it is pushed. The peak speed in the domain falls from
  19 to 1 cm/yr.
- **The surface rebounds first, then smooths.** Within the first million
  years the trench shallows from 3.8 to 1.8 km and the forearc high rises from
  2.6 to 5.3 km; the whole overriding plate between x = 100 and 300 km comes
  up by 1.5 to 2.5 km. That is isostatic rebound: the shear on the plate
  interface that was holding the overriding plate down is gone. After that
  the levels hardly move, the high eases back to 4.6 km, and surface diffusion
  takes over: at `surface_diffusivity = 5e-7` it reaches √(κt) ≈ 6 km in two
  million years, enough to cut the root-mean-square slope between x = 60 and
  340 km by a third while the overall relief stays near 6 km. Diffusion rounds
  the slopes; it does not remove the relief. The incoming plate next to the
  held wall sags by up to 6 km, a wall effect to be aware of.
- **The slab warms and reacts until it runs out of crust.** Below 60 km the
  slab's mean temperature rises by 50 °C over the two million years, because
  nothing cold arrives any more. Eclogite is the one thing that speeds up: 381
  markers at 5 Myr become 588 by 5.75 Myr as the stationary crust heats across
  the basalt–eclogite boundary and the eclogite front climbs from 87 to 71 km
  depth. Then it stops, at 610 markers by 7 Myr: the crust above 71 km is too
  shallow to cross the boundary however warm it gets, so a stationary slab
  saturates. Serpentinite grows by 190 markers in the first half million
  years, then stops too: its rule is geometric and needs new mantle to be
  brought over crust.

Two cautions. Pick a restart frame that is not a remesh step, since a
checkpoint written on one is not bit-recoverable. And a restart is a new
realization of a chaotic run, so compare it with the parent's trend, as the
bottom row does, rather than with a single frame.

Change one parameter at a time, and keep a log of what you changed.

## Troubleshooting

The rows marked "observed" come from runs made for this tutorial; the
others are the usual causes.

| Symptom | Cause and fix |
|---------|---------------|
| Time step shrinks and the run slows | `dt` follows the smallest element; the mesh has refined more than you want. Raise `smallest_size` or lower `mmg_metric_refine_coeff` |
| Stops at input with a `mattype_*` message | Each active rule needs its source and target set to distinct, valid materials; check the `mattype_*` lines against `num_materials` |
| Stops at input: `serpentinization_thickness` too small | It must be at least one grid cell, `resolution × vt_size` |
| Serpentinite appears far from the slab | The rule has no temperature gate below 150 km; a slab bend can make a whole grid column crust-dominant. Set `serpentinization_wet_crust_margin >= 0` to confine it |
| Slab stalls, plates thicken and buckle | The interface is too strong: this is the `has_serpentinization = no` case of Exercise 1. Check `mattype_serpentinite` is set and the sediment and serpentinite friction angles are low. Such a run also piles up bottom-drift remeshes and can end in `[DES exit 41]`; to carry it on, restart from the last checkpoint with `max_boundary_distortion` halved to 0.5 |

## Next Steps

- Copy the example files to start your own model, rather than writing configs from scratch
- Add surface processes with [GoSPL coupling](../advanced/couplinggospl.md)
- Refine the mesh around faults with [MMG](../../user-guide/numerical-controls/mmg.md)
- See how restarts work in general in [Restarting a run](../fundamentals/restart.md)

## References

- Choi, E., Tan, E., Lavier, L. L. & Calo, V. M. (2013). DynEarthSol2D: an
  efficient unstructured finite element method to study long-term tectonic
  deformation. *J. Geophys. Res. Solid Earth*, 118, 2429–2444.
- Tan, E., Lavier, L. L., Van Avendonk, H. J. A. & Heuret, A. (2012). The
  role of frictional strength on plate coupling at the subduction interface.
  *Geochem. Geophys. Geosyst.*, 13, Q10006.
- Hacker, B. R., Abers, G. A. & Peacock, S. M. (2003). Subduction factory 1:
  theoretical mineralogy, densities, seismic wave speeds, and H₂O contents.
  *J. Geophys. Res.*, 108, 2029.
- Ulmer, P. & Trommsdorff, V. (1995). Serpentine stability to mantle depths
  and subduction-related magmatism. *Science*, 268, 858–861.
- Grove, T. L., Till, C. B., Lesher, E., Chatterjee, N., Médard, E. &
  Gaetani, G. A. (2009). The role of H₂O in subduction zone magmatism.
  *Annu. Rev. Earth Planet. Sci.*, 37, 503–520.
