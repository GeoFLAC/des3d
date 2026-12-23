---
sidebar_position: 2
slug: /tutorial/tectonics
title: "Rifting a brittle crust: a core complex"
description: Set up, run and interpret a rifting model of a brittle layer that grows a metamorphic core complex with DynEarthSol
---

import useBaseUrl from '@docusaurus/useBaseUrl';

# Rifting a brittle crust: a core complex

This tutorial rifts a brittle crustal layer with DynEarthSol until a
metamorphic core complex grows. It starts from a bundled 2D example, so you
can run it as it is and then change one ingredient at a time.

The model moves material a long way under divergent forcing. Deformation
localizes where plastic strain accumulates, and with MMG remeshing the mesh
is refined there, so faults stay sharp as the model runs. It takes minutes on
a laptop. [Subduction](./subduction.md), which used to be the second part of
this tutorial, builds on it.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Build | `make ndims=2` |
| Run time | 12 minutes to 100 kyr on 6 threads |
| Inputs | `examples/core-complex.cfg` and the tutorial package |
| Checked with | DynEarthSol `68cc2a0` (relief, dip and element count as stated) |

:::

## What you will learn

- How a DES `.cfg` file is organized and which sections matter for tectonics
- How Mohr–Coulomb plasticity with strain softening produces faults, and how
  a weak zone and the wall velocities decide where and how fast
- How the base floats on a Winkler foundation, and what that does to the
  topography
- How remeshing keeps a Lagrangian mesh usable, what triggers it, and how MMG
  refines along the faults
- How to read the output: plastic strain, topography and velocity

This is the smallest model that shows a DES fault: one material, no
temperature, a box mesh, a planar seed, three run steps.

Every run time quoted on this page is the wall-clock time on 6 threads of an
Apple M3 Max laptop; a 4-core machine of a few years ago takes two to three
times longer.

The tutorial has four steps, geometry, configuration, run, and what to look
for, followed by exercises that change one parameter at a time.

:::tip Workshop package
For a hands-on class, download the <a href={useBaseUrl('/downloads/des-tectonics/DES-Tectonics-Tutorial.zip')}>tutorial package</a> (12 MB).
It holds a Jupyter notebook that draws every figure of this tutorial and of
[Subduction](./subduction.md), the configs of both and all exercises with the
shell commands to run them, and reference results so the plots work before
your own runs finish. Start with its README; `resources/SETUP.md` has a short
build recipe.
:::

## Prerequisites

This tutorial follows the fundamental-mechanics tutorials and the
[convergent wedges](./accretionary-wedge.md#stress-strain-and-failure), which
explain the stress–strain curve, Mohr–Coulomb and strain softening. Before
starting, ensure you have:

- ✅ DynEarthSol compiled in 2D, `make ndims=2` (a plain `make` builds only
  the 3D executable); see [Build](../../getting-started/installation.md)
- ✅ Python 3 with `numpy` for `2vtk.py`, and
  [ParaView](https://www.paraview.org/) or another VTK viewer; see
  [Visualizing outputs](../../getting-started/visualize.md)
- ✅ Read [Weak zones](../../user-guide/model-setup/weak-zones.md): this
  model seeds a fault with a planar weak zone

[Velocity boundary conditions (3D)](../../user-guide/model-setup/vbc-3d.md) and
[Rate-and-state friction](../rsf/rate-state-friction.mdx) are not needed here: the
example is 2D with steady wall velocities and no earthquake cycles. The
next tutorials, [Thermal structure: a lithospheric rift](./lithospheric-rift.md)
and [Subduction](./subduction.md), build on this one; [Coupling with GoSPL](../advanced/couplinggospl.md) later
adds surface processes to models like these.

## How the model works

DynEarthSol's rheology is built from responses that can be switched on per
run with `rheology_type`. This model uses `elasto-plastic`; the
[subduction tutorial](./subduction.md) adds viscous creep, temperature and
phase changes.

| Component | Controls | Key parameters |
|-----------|----------|----------------|
| Elastic | Short-term stress build-up | `bulk_modulus`, `shear_modulus` |
| Plastic (Mohr–Coulomb, strain softening) | Brittle faulting | `cohesion0/1`, `friction_angle0/1`, `dilation_angle0/1`, `pls0/1` |


### Strain softening

Faults in DES are bands of elements that have yielded. A band localizes only
if the material gets weaker as it deforms: cohesion and friction angle drop
linearly from their `0` values to their `1` values as accumulated plastic
strain goes from `pls0` to `pls1`. Fast softening (small `pls1`) favours one
long-lived fault; slow softening spreads deformation over many short-lived
faults.

![Strain softening in core-complex.cfg: cohesion drops from 44 to 4 MPa between plastic strain 0 and 0.5, friction stays at 30°, the weak-zone seed starts fully softened](../img/tectonics/strain-softening.svg)

### Seeding deformation: the weak zone

In a uniform model nothing selects where the first fault forms, so the
location of localization is uncontrolled and depends on mesh noise. A weak
zone is a region given an initial plastic strain `weakzone_plstrain`, which
pre-softens it and pins the first fault. This model uses a planar seed
(`weakzone_option = 1`), the subduction model a dipping multi-segment one. The other shapes
are described in [Weak zones](../../user-guide/model-setup/weak-zones.md).

### Driving deformation: velocity boundary conditions

`vbc_x0` and `vbc_x1` set the condition type on the left and right walls; type
1 fixes the normal velocity and leaves the shear component free. `vbc_val_x0`
and `vbc_val_x1` are the normal velocities in m/s, positive toward +x, so a
negative value on the left wall and a positive one on the right wall pull the
model apart. The top is a free surface.

### The bottom: a Winkler foundation

The base of the model is not fixed. It rests on a Winkler foundation
(`bc.has_winkler_foundation`, on by default, so the config does not set it):
DES treats the space below the model as a fluid as dense as the rock just
above the base, and pushes on each bottom facet with that fluid's pressure,

$$
p = p_0 - \rho\,g\,(z + H),
$$

with $H$ the depth of the model (`zlength`), $z$ the height of the facet
and $p_0$ the lithostatic pressure at depth $H$ under a reference column
whose surface is at $z = 0$. At the start the base lies at $z = -H$ and
carries exactly $p_0$, the weight of the rock above it. Where the base rises,
the pressure under it falls by $\rho g$ per metre; where it sinks, the
pressure grows. A column that has lost weight is pushed up and one that has
gained weight sinks, until each column's weight matches the pressure under
it: the model floats isostatically. Here that is what lets the footwall of
the fault rise as slip unloads it, the rolling hinge, while the hanging wall
drops into a basin.

Because the foundation decides how the base moves vertically, it takes over
the bottom's velocity condition: an integer `vbc_z0` becomes 0, free, with a
warning. `bc.winkler_delta_rho` makes the fluid denser than the rock, in
kg/m³. The [lithospheric rift](./lithospheric-rift.md) and
[subduction](./subduction.md) tutorials use the same bottom;
[Support under gravity](../../user-guide/model-setup/boundary-conditions.md#automatic-boundary-support-under-gravity)
gives the details.

### Remeshing and markers

A Lagrangian mesh follows the material, so elements distort as faults slip.
Every `quality_check_step_interval` steps DES checks three triggers: a
**tiny element**, whose area has dropped below `smallest_size` × `resolution`²;
**low quality**, the worst element quality below `min_quality`; and **boundary
drift**, a boundary node more than `max_boundary_distortion` × `resolution`
from where it started. Any of them rebuilds the mesh and maps the fields onto
it. `remeshing_option = 1` restores the bottom boundary to its
initial depth. Markers carry material identity across remeshes. With MMG the
rebuild is adaptive: elements are sized from accumulated plastic strain, so
faults get finer elements and the quiet far field stays coarse. See
[Remeshing](../../theory/remeshing.md) and [MMG](../../user-guide/numerical-controls/mmg.md).

## The model

The bundled example
[`examples/core-complex.cfg`](https://github.com/GeoFLAC/DynEarthSol/blob/master/examples/core-complex.cfg)
stretches a single 10 km brittle layer with a pre-cut dipping fault. With
strain softening the fault keeps slipping, its footwall rises and rotates,
and the fault surface flattens into a dome. This is the rolling-hinge
mechanism of metamorphic core complexes (Lavier, Buck & Poliakov 1999), and
it is the fastest way to see every ingredient of a DES tectonic run.

![Animated sketch of the rolling hinge: a pre-softened seed in a stretching brittle layer cuts to the surface, the hanging wall drops into a basin, the footwall rises, and the fault flattens into a dome as it is exhumed](../img/tectonics/core-complex-rolling-hinge.svg)

| | Setting |
|---|---|
| Domain | 100 × 10 km, 1 km resolution refined in the central 40 km (`meshing_option = 2`, `refined_zonex = [0.3, 0.7]`) |
| Forcing | ±1e-9 m/s (3.15 cm/yr per side, 6.3 cm/yr total) extension in x |
| Duration | 50 kyr as shipped (3.2 km of total extension), output every 1.5 kyr |
| Rheology | `elasto-plastic`, one material (ρ = 2700 kg/m³), cohesion 44 → 4 MPa over 0.5 plastic strain, friction 30° fixed |
| Weak zone | Planar (`weakzone_option = 1`), dipping 60°, 1.2 km half-width, in the lower half of the layer at x = 50 km |
| Surface | Hillslope diffusion, `surface_diffusivity = 1e-7` m²/s |
| Thermal | Isothermal, 273 K |

### Step 1: The initial geometry and mesh

This model needs no mesh file. The box, its refinement and the seed fault are all
set in the config: `meshing_option = 2` meshes a rectangle at `resolution`
between `refined_zonex = [0.3, 0.7]`, 30 to 70 km, and lets elements grow to
`largest_size` times the area outside, about 3 km on an edge. The seed is a
planar weak zone through (50 km, 0) dipping 60° toward −x, 1.2 km wide and
confined to the lower half of the layer, where it is given a plastic strain
equal to `pls1` so it starts fully softened.

![Initial geometry and mesh of core-complex.cfg: the 100 by 10 km layer, a 1 km element in the refined zone between 30 and 70 km against elements of about 3 km outside it, the planar weak-zone seed dipping 60° in the lower half of the layer under x = 50 km, the wall velocities, the free surface and the Winkler bottom, with the parameter names that set each](../img/tectonics/core-complex-setup.svg)

### Step 2: The configuration

```cfg title="core-complex.cfg"
[sim]
modelname = result3
max_time_in_yr = 50000
output_time_interval_in_yr = 1500
has_output_during_remeshing = no
is_outputting_averaged_fields = no

[mesh]
meshing_option = 2
xlength = 100e3
ylength = 10e3
zlength = 10e3
resolution = 1e3
largest_size = 10
smallest_size = 0.01
refined_zonex = [0.3, 0.7]
refined_zoney = [0.0, 1.0]
refined_zonez = [0.0, 1.0]
quality_check_step_interval = 500
remeshing_option = 1

[control]
surface_process_option = 1
surface_diffusivity = 1e-7
dt_fraction = 1.0
inertial_scaling = 1e5

[bc]
vbc_x0 = 1
vbc_x1 = 1
vbc_val_x0 = -1e-9
vbc_val_x1 = 1e-9
vbc_y0 = 1
vbc_y1 = 1
vbc_val_y0 = 0
vbc_val_y1 = 0
has_water_loading = no
surface_temperature = 273
mantle_temperature = 273

[ic]
weakzone_option = 1
weakzone_azimuth = 15
weakzone_inclination = -60
weakzone_halfwidth = 1.2
weakzone_depth_min = 0.5
weakzone_depth_max = 1.0
weakzone_xcenter = 0.5
weakzone_ycenter = 0.5
weakzone_zcenter = 0
weakzone_plstrain = 0.5

[mat]
rheology_type = elasto-plastic
rho0 = [2700]
alpha = [0]
bulk_modulus = [50e9]
shear_modulus = [30e9]
pls0 = [0]
pls1 = [0.5]
cohesion0 = [4.4e7]
cohesion1 = [4e6]
friction_angle0 = [30]
friction_angle1 = [30]
min_viscosity = 1e24
```

Section by section:

- **`[sim]`** names the output (`result3.save.*`) and runs 50 kyr with a frame
  every 1.5 kyr. Instantaneous rather than averaged fields are written.
- **`[mesh]`** builds a 100 × 10 km box. `meshing_option = 2` refines the
  central 40 % in x at `resolution`, and lets the flanks coarsen up to
  `largest_size` times that. `ylength` is read but unused in 2D.
  `remeshing_option = 1` flattens the bottom back to 10 km depth at every
  remesh.
- **`[control]`** turns on surface diffusion and sets the mass scaling.
  `inertial_scaling` is the factor by which density is inflated to lengthen
  the elastic time step; see [Mass scaling](../../theory/solution-scheme/massscaling.md). With no
  viscosity in play, this parameter and the element size set `dt`.
- **`[bc]`** pulls the two walls apart at 3.15 cm/yr each. The `vbc_y*`
  lines matter only in 3D. Water loading is off because the surface starts at
  sea level and would otherwise be loaded as it subsides.
- **`[ic]`** cuts the seed fault. Positions are fractions of the domain:
  `weakzone_xcenter = 0.5` is x = 50 km, and `weakzone_depth_min/max = 0.5, 1.0`
  confines the seed to the lower 5 km. `weakzone_halfwidth` is in units of
  `resolution`. `weakzone_plstrain = 0.5` equals `pls1`, so the seed starts
  fully softened. `weakzone_azimuth` is a 3D parameter and is ignored here.
- **`[mat]`** is one material. Cohesion softens by a factor of 11; friction
  does not. `min_viscosity` is irrelevant for `elasto-plastic` but must be set.

The parameters you will change most often:

| Parameter | What it sets |
|-----------|--------------|
| `max_time_in_yr` | Total extension; 100 kyr gives 6.3 km and a clear dome |
| `weakzone_inclination` | Dip of the seed fault; the sign picks which way it dips |
| `pls1` | Plastic strain needed to fully soften; smaller localizes faster |
| `cohesion1` | Strength after softening; lower = sharper fault |
| `surface_diffusivity` | How fast relief is smoothed; controls footwall exhumation |
| `vbc_val_x0`, `vbc_val_x1` | Extension rate at each wall, m/s |
| `resolution`, `refined_zonex` | Element size and where it is fine |

### Step 3: Run

```bash
cd DynEarthSol/examples
OMP_NUM_THREADS=6 ../dynearthsol2d core-complex.cfg
```

As shipped the file stops at 50 kyr, which is enough to see the fault break
through and the footwall start to rise; if you did the
[Quickstart](../../getting-started/quickstart.md), you already have this run. The figures below run to 100 kyr,
when the dome is fully formed; to reproduce them, change one line:

```cfg
max_time_in_yr = 100000
```

The log prints one line per `output_time_interval_in_yr` with the step count,
model time and `dt`, and a `remeshing` notice whenever the mesh is rebuilt.
Output goes to `result3.save.*` and `result3.info` in the working directory.

Cost on a laptop: the stock 50 kyr run takes a few minutes. To 100 kyr the
run took 12 minutes on 6 threads while another run shared the machine,
6.2 million steps, 23 remeshes, 720 to about 1300 elements. Remeshing is about
0.03 % of the wall time; the time step, not the mesh, is the cost.

:::tip How MMG remeshes
MMG sizes elements
from accumulated plastic strain, within a band set by two parameters the file
already has: the largest edge is `resolution × largest_size^(1/2)` and the
smallest `resolution × (smallest_size × mmg_remesh_defensive_tiny_ratio)^(1/2)`,
3.2 km and 0.12 km here, and it is conservative, freezing elements that are
not yielding, distorted or tiny so that each remesh touches mainly the fault
band. To 100 kyr the run ends with about 1300 elements after 23 remeshes.

The build is described in [Adaptive mesh refinement with MMG](../../user-guide/numerical-controls/mmg.md).
The full parameter list, with a one-line tuning rule for each, is in the
`[mesh]` section of
[`examples/defaults.cfg`](https://github.com/GeoFLAC/DynEarthSol/blob/master/examples/defaults.cfg)
and in `dynearthsol2d --help`. These parameters are in DynEarthSol `master`
since [PR #95](https://github.com/GeoFLAC/DynEarthSol/pull/95), October 2026.
:::

### Step 4: What to look for

```bash
python ../2vtk.py result3
```

Open `result3.*.vtu` in ParaView. Fields to look at:

- **plastic strain**, the fault, and whether it stays one band
- **surface topography**, footwall uplift and hanging-wall basin
- **strain rate**, where slip is happening now, as opposed to where it has happened
- **the mesh itself**, how element size tracks the fault after remeshing

![Core-complex run with MMG at 25, 50, 75 and 100 kyr: plastic strain on the mesh with the surface drawn (left), log10 strain rate with velocity arrows (right), then the surface profiles at the four times and relief and fault-band dip against time](../img/tectonics/core-complex-evolution.png)

The left column is where slip has accumulated and how the mesh follows it;
the right column is where slip is happening now. They differ: at 50 kyr the
strain rate shows a second, antithetic band under the footwall at x = 55–65
km that never gains enough plastic strain to show on the left. The bottom
row quantifies the rolling hinge: the fault band steepens to 49° while it
breaks through, then rotates steadily to 35° by 100 kyr as relief grows to
3.8 km.

Things to look for as the run proceeds (the figure is the reference run):

- **Breakthrough.** The seed fault cuts up to the surface at about 13 kyr
  and the footwall starts to rise; the velocity arrows show the
  footwall moving up and to the right while the hanging wall slides left.
- **Relief.** By 50 kyr the surface has a footwall crest of 1.4 km near
  x = 54 km and a basin of 1.2 km near x = 50 km, 2.6 km of relief; by
  100 kyr the crest is 2.2 km at x = 56 km and the relief 3.8 km.
- **The rolling hinge.** The fault rotates to a shallower dip as it is
  exhumed, from about 47° at 25 kyr to 35° at 100 kyr; the band of high
  plastic strain curves from steep at depth to gentle near the surface, and
  its exhumed upper part drapes the footwall dome.
- **The mesh.** After a remesh the elements along the fault are smaller than
  in the far field with MMG, and uniform with Triangle; the MMG run grows
  from 720 to about 1300 elements over 100 kyr.

### Exercise 1: change the surface diffusivity

| Run | `surface_diffusivity` | What you should see at 100 kyr |
|-----|-----------------------|-------------------------------|
| Reference | `1e-7` | Sharp footwall crest 2.2 km high, basin 1.7 km deep, 3.8 km of relief |
| Moderate | `1e-6` | The same structure a little smoothed: crest 1.8 km, basin 1.6 km, 3.4 km of relief |
| Strong erosion | `1e-5` | Relief capped at 1.5 km from about 50 kyr on; the crest is planed to 1 km and the basin filled to 0.5 km while the fault keeps slipping |

![Surface diffusivity 1e-7, 1e-6 and 1e-5 at 100 kyr: passive horizons of initial depth in 1 km bands with the fault band shaded, then the surface profiles, relief against time, and the initial depth of the rock now at the surface](../img/tectonics/core-complex-diffusivity.png)

The coloured bands are passive horizons: every node carries its initial
position through remeshing in the `coord0` field, so contouring the initial
depth on the present mesh shows where each layer of the original crust has
gone. Read them together with the surface panels:

- **The fault is the same in all three runs.** The band dips 41° to 42° at
  50 kyr and 34° to 36° at 100 kyr and reaches a plastic strain of 3.7
  whatever the diffusivity. Diffusion acts on the surface only.
- **So is the exhumation.** Rock from 8 km depth has risen to about 4 km
  depth at x = 48 km in all three, the horizons under the dome are bent
  the same way, and the rock exposed at the surface came from 1.4 to 2.3 km in
  every run. The fault sets how far the footwall rises; erosion does not add
  to it here.
- **What changes is the topography.** At 1e-5 m²/s the relief stops growing
  at about 50 kyr because the crest is planed as fast as the fault lifts it and
  the debris fills the basin. The same exhumation then shows as a low dome
  rather than a sharp crest.

That is why relief alone is a poor measure of what a fault has done, and why
the horizons are worth drawing. Each run took 4 to 12 minutes on 6 threads.

### Exercise 2: change how small the elements may get

Two parameters decide how
fine the mesh becomes along the fault. `smallest_size` is the area of the
smallest allowed element relative to one of edge `resolution`: with MMG it
sets the floor of the refinement band,
`resolution × (smallest_size × mmg_remesh_defensive_tiny_ratio)^(1/2)`, and
for every remesher it sets the tiny-element trigger, an element compressed
below `smallest_size` of its nominal area forcing a remesh. Both scale with
its square root, so a factor of 100 in `smallest_size` is a factor of 10 in
element edge. `mmg_metric_refine_coeff` is the target: MMG aims for an
element area of the initial one divided by `1 + coeff × plastic strain`, so
at the default 5 an element at a plastic strain of 4 is asked to shrink to a
fifth of its initial edge. The mesh can only be as fine as the target asks
and the floor allows.

| Run | `smallest_size` | Smallest MMG element | What you should see |
|-----|-----------------|----------------------|---------------------|
| No refinement | `1` | 1.2 km | A diffuse band 3 km wide that never sharpens; the run takes an eighth of the time |
| Stock | `0.01` | 0.12 km | A sharp fault, about 1300 elements; 12 min |
| Very fine | `0.001` | 0.04 km | The same mesh as stock, since the target rather than the floor limits refinement; 5 % more steps for nothing |
| Very fine, stronger target | `0.001` with `mmg_metric_refine_coeff = 10` | 0.04 km | Now the band refines: 1770 elements, 70 % more in the band, and a second fault splays into the hanging wall |

![smallest_size 1, the stock 0.01, 0.001, and 0.001 with a doubled refinement coefficient at 100 kyr: plastic strain on the mesh for each](../img/tectonics/core-complex-smallest-size.png)

All four rows were run. Going up to `smallest_size = 1` costs resolution:
the fault still forms in the same place and the surface still domes, but
the band cannot be narrower than the elements it runs through, so the strain
is spread over a 3 km wide zone and the fault never sharpens. The time step
is on average seven times longer, since it follows the smallest element, and
the whole run takes an eighth of the time.

Going down to `0.001` alone buys nothing. The smallest element in the stock
run is 0.17 km, above the 0.12 km floor, so the floor was not what stopped
the refinement; the target was. Lowering the floor further cannot refine the
band, and what it does change is the tiny-element trigger: squeezed elements
may now shrink to a third of the size before a remesh repairs them, so the
time step can fall further. Here that costs only 5 % more steps, but it is a
cost with nothing in return.

Raising the target as well, `mmg_metric_refine_coeff = 10`, is what makes
the lower floor useful. The band now holds 560 elements instead of the stock
run's 330, at a median edge of 0.29 km instead of 0.43, and the smallest element reaches
0.12 km, still above the 0.04 km floor. The fault is drawn more sharply and
the maximum plastic strain is a little higher, 4.1 against 3.7. The finer
band also lets a second fault split off the main one into the hanging wall
from about 50 kyr; by 100 kyr it reaches the surface at x = 45 km and opens
a second, smaller basin there.

![The same four runs: final surface topography, then element count and maximum plastic strain against time, and the elements of each run at 100 kyr split by plastic strain](../img/tectonics/core-complex-smallest-size-series.png)

Away from that splay the surface hardly notices: the three refined runs end
with the same crest and basin to within 0.2 km, and only the unrefined run is
lower and broader. The
lesson is that the two parameters work as a pair: the target asks for refinement
where plastic strain accumulates, the floor caps how far it may go, and
moving one without the other changes the cost of the run more than its
result.

**The surface converges; the band width does not.** The fault's band is a few
elements across whatever their size: its median edge fell from 0.43 to
0.29 km with the finer floor. Plasticity with strain softening has no length
of its own, so the width of a shear band follows the mesh, while results such
as the relief above converge. Before reading a band width, or anything that
depends on it, as a result, run the model at two resolutions and compare. The
[Duvaut–Lions rheologies](../../theory/rheology.md#duvaut-lions-regularization)
(`rheology_type = elasto-duvautlions`) give a band a width of its own and
reduce this dependence; `examples/core-complex-dl.cfg` is this model with
them.

Change one parameter at a time, and keep a log of what you changed.

### Going further: a lithospheric rift

`core-complex.cfg` has no mantle, no temperature and no viscosity.
[`examples/rifting-2d.cfg`](https://github.com/GeoFLAC/DynEarthSol/blob/master/examples/rifting-2d.cfg)
adds all three: a 500 × 150 km crust-over-mantle lithosphere read from a
`.poly` file (the one used in [Making a complex mesh](../../user-guide/model-setup/poly-meshes.md)),
`elasto-visco-plastic` rheology, a 100 Myr half-space geotherm and a Gaussian
weak zone. It runs for 2 Myr at 6 km resolution. Much of what
[Subduction](./subduction.md) adds appears there first, so it is a good
intermediate step; [Thermal structure: a lithospheric rift](./lithospheric-rift.md) works
through it, on a cold and a warm plate.

## Troubleshooting

The rows marked "observed" come from runs made for this tutorial; the
others are the usual causes.

| Symptom | Cause and fix |
|---------|---------------|
| Strain stays diffuse, no single fault | The band cannot be narrower than its elements: `smallest_size` too large (observed at 1, Exercise 2) or `resolution` too coarse. Or softening is too slow: `pls1` large, or `weakzone_plstrain` below `pls1` so the seed is not pre-softened |
| Fault dies and a new one forms | Slow softening or a thick layer favours several short-lived faults over one long-lived one; lower `pls1` or thin the layer (Lavier, Buck & Poliakov 2000) |
| Time step shrinks and the run slows | `dt` follows the smallest element; the mesh has refined more than you want. Raise `smallest_size` or lower `mmg_metric_refine_coeff` (observed: 0.017 yr at the stock 0.01 against 0.11 yr at 1) |

## Next Steps

- Continue with [Subduction](./subduction.md), which adds viscous creep, a
  geotherm, a `.poly` geometry and phase changes to this skeleton
- Copy the example files to start your own model, rather than writing configs from scratch
- Add surface processes with [GoSPL coupling](../advanced/couplinggospl.md)
- Refine the mesh around faults with [MMG](../../user-guide/numerical-controls/mmg.md)
- Go to 3D with `oblique-rift-3d.cfg` and `conjugate-faults-3d.cfg`; see
  [Velocity boundary conditions (3D)](../../user-guide/model-setup/vbc-3d.md) and [Weak zones](../../user-guide/model-setup/weak-zones.md)

## References

- Choi, E., Tan, E., Lavier, L. L. & Calo, V. M. (2013). DynEarthSol2D: an
  efficient unstructured finite element method to study long-term tectonic
  deformation. *J. Geophys. Res. Solid Earth*, 118, 2429–2444.
- Lavier, L. L., Buck, W. R. & Poliakov, A. N. B. (1999). Self-consistent
  rolling-hinge model for the evolution of large-offset low-angle normal
  faults. *Geology*, 27, 1127–1130.
- Lavier, L. L., Buck, W. R. & Poliakov, A. N. B. (2000). Factors
  controlling normal fault offset in an ideal brittle layer. *J. Geophys.
  Res.*, 105, 23431–23442.
