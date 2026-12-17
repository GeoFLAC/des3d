---
sidebar_position: 8
---

# Remeshing

We assess the mesh quality at fixed temporal intervals and use specific
quality measures to decide whether to keep using the present mesh or
remesh. For example, if the smallest angle of an element is less than a
certain prescribed value, we remesh. 

## New mesh creation

The default mode of remeshing is to create a new mesh preserving the old mesh's boundaries.
The meshing libraries linked during the build are resued: `triangle` for 2D and `tetgen` for 3D.
To assist the meshing process, DES provides a point set for the meshing libraries to start with.
However, a group of nodes in the deformed mesh may be removed from the point set if any of the following criteria is met:

- Left outside of the new boundaries when a deformed or displaced boundary is restored to the
initial configuration
- Surrounded only by small elements 

Once all criteria are enforced, a final list of nodes is collected and used for constructing a new
mesh. During the process, new nodes might be inserted into the mesh or the mesh topology changed 
through edge-flipping (see the figure below) during the triangulation.

<img alt="edge flipping during remeshing" src="./img/edgeflipping.png" width="640"/>

<em>(above) Plastic strain distribution on a mesh before and after remeshing. Solid and dashed white lines are new and old element edges. 
Pink circles are newly added nodes.</em>

At extreme strain, a highly distorted mesh can have two boundary segments
meeting at a tiny angle, which sends `triangle`'s Steiner-point insertion
into a non-terminating splitting loop. The 2D-only parameter
`mesh.max_steiner_factor` (default `30`) caps the number of Steiner points
`triangle` may insert during remeshing at `factor × npoints`, bounding this
runaway; set it `<= 0` to restore the old unlimited behavior. It only
applies when no area constraint is active, so initial meshing is unaffected.

## Mesh optimization

As described in [Adaptive mesh refinement with MMG](../user-guide/numerical-controls/mmg.md), a user can choose link 
[MMG](https://mmgtools.org) when building DES. MMG performs mesh optimization allowing a metric-based 
element size variation and the metric itself can be defined in terms of one of the physical variables 
like accumulated plastic strain.

## Variable mapping from old to new mesh

After the new mesh is created, the boundary
conditions, derivatives of shape function, and mass matrix have to be
re-calculated. 

Also, an inter-mesh mapping of variables is performed. 
For data associated to nodes (e.g., velocity and
temperature), we use linear interpolation of the data from the old mesh
to evaluate the field at the new nodal location. The experimental
[conservative transfer](#conservative-transfer-experimental) options
replace some of these mappings.

For data associated to elements (e.g., stress and strain), DES3D uses
**Superconvergent Patch Recovery (SPR)** (Zienkiewicz & Zhu, 1992), blended
with a plain nearest-neighbor (NN) remap, per element, by how elastic that
element currently is:

- SPR first projects each element's centroid value onto the nodes of its
  patch by fitting a linear polynomial in patch-relative coordinates, then
  evaluates that polynomial at each new nodal position. This produces a
  smooth, higher-order-accurate nodal field that is subsequently
  re-sampled back to the new element centroids, eliminating the spurious
  velocity spikes and checkerboard stress patterns that appeared with a
  plain nearest-neighbor scheme.
- But SPR's smoothing also relaxes elastic stress that should instead carry
  over unchanged (a cold, slowly-deforming element's memory of past
  loading), so each element's stress is blended between its NN-remapped
  value and its SPR-recovered value by the Deborah number, De = (element
  Maxwell time) / (time since the last remesh): a high-De (cold, elastic)
  element keeps its NN stress; a low-De (weak, viscous) element takes the
  SPR average. The blend is a smoothstep in `log10(De)`, controlled by two
  parameters:

  | Parameter | Default | Meaning |
  |---|---|---|
  | `mesh.remesh_deborah_min` | `1.0` | De at or below which the remeshed stress is purely the SPR recovery. |
  | `mesh.remesh_deborah_max` | `100.0` | De at or above which the remeshed stress is purely the NN-remapped stress. |

  `remesh_deborah_min` must be positive and less than `remesh_deborah_max`,
  or the run exits with a config error (see [Exit codes](../user-guide/running/diagnostics.md#exit-codes)).
  Widen the gap to blend more of the domain; narrow it to make the switch
  sharper.
- The free surface is pinned to its exact physical condition (zero normal
  and shear stress) after the blend, rather than relying on SPR's
  one-sided, less reliable extrapolation there, and an element whose shape
  and neighbors are unchanged by the remesh keeps its pre-remesh stress
  bit-exactly rather than being re-interpolated at all.

If a node's patch is geometrically degenerate (e.g., a boundary node
with fewer neighbours than degrees of freedom), SPR falls back to a
simple weighted average of the surrounding element centroid values.

Both the NN and the SPR paths move only the stress relative to the
[reference pressure](../user-guide/model-setup/initial-stress.md#the-reference-pressure),
not the large background pressure itself. Before the remap, each old element's
reference pressure below the old surface is added to its stress; after it,
each new element's reference below the new surface is subtracted again. The
reference is the one the initial stress starts from: below the current
surface, with the relief attenuated with depth and, with water loading, the
water above the surface included. So a remesh under relief or under water
does not smear the background stress across the moved surface.

> Zienkiewicz, O. C., & Zhu, J. Z. (1992). The superconvergent patch
> recovery and a posteriori error estimates. Part 1: The recovery
> technique. *International Journal for Numerical Methods in
> Engineering*, 33(7), 1331–1364.
> https://doi.org/10.1002/nme.1620330702

## Conservative transfer (experimental)

The default mapping evaluates each field at the new nodes and cells. It does
not keep integrated quantities such as the total plastic strain, the volume of
each material or the sensible heat, and it can leave nodal forces out of
balance after a remesh. Five experimental options transfer these quantities
through the exact overlaps of the old and new cells. Each is off by default
and can be turned on alone:

| Option | Transfers |
| --- | --- |
| `mesh.conservative_plstrain_remap` | accumulated plastic strain |
| `mesh.conservative_radiogenic_remap` | radiogenic power per unit volume |
| `mesh.conservative_material_remap` | the volume of each material, and in hydraulic runs the pore volume |
| `mesh.conservative_temperature_remap` | sensible heat |
| `mesh.force_balanced_stress_remap` | stress, corrected to keep the nodal forces |

### Cell overlaps

Each new cell takes the volume-weighted contribution of every old cell it
overlaps. A new cell that repeats an old one copies its values, and a new
cell that lies inside a single old cell copies that cell's average. Volume
that remeshing cuts away takes its contents with it. Remeshing options 1 and
13 also add volume where they restore the bottom or a side wall; that volume
receives prescribed or interpolated values (see
[Volume added beneath the bottom](#volume-added-beneath-the-bottom)).

### Plastic strain and radiogenic power

`conservative_plstrain_remap` transfers accumulated plastic strain as a cell
average. Added volume, including side-wall inflow, starts with zero plastic
strain.

`conservative_radiogenic_remap` transfers radiogenic power per unit volume,
$\rho H$, and recovers the specific heating $H$ with the new density. Added
volume at a single flat receiving wall of uniform material and heating takes
that material's density and source. Other added volume takes the interpolated
or restored source and the density of its receiving cell.

### Material volumes

`conservative_material_remap` transfers the volume fraction of each material
in each cell, and material properties then use these fractions. Each old cell
that holds more than one material is cut by planes into one region per
material. Its nine largest fractions get regions, and any others are spread
through the cell. The plane normals are fitted to the fractions of the cells
that share a vertex (LVIRA, a least-squares interface reconstruction), so a
contact stays about one cell wide. A new cell gives any fraction at or below
`1e-9` of its solid volume to its largest material. Added volume takes the
prescribed inlet material at a flat bottom or side wall and the fractions of
its replenished markers elsewhere. Hydraulic runs transfer the pore and solid
volumes together, and the fractions also set the unsaturated pore shares,
relative permeability and storage.

Other changes of composition use the same fractions:

- A phase change moves each converted marker's share of its material's
  volume in its cell. The volume of a material with no markers in a cell does
  not convert.
- Surface deposition adds `mat.mattype_sediment` to the solid of the cell it
  enlarges, and erosion removes volume at the cell's composition. Under MPI
  with `surface_process_option = 1`, the root process then handles the
  surface at every step.

Checkpoints store the fractions as `material volume fractions`. A restart
from such a checkpoint with the option off warns that properties will use
marker weights. After each remesh the log reports where the markers and the
fractions disagree:

```text
    Material remap: marker and fraction dominant materials differ in ...% of the domain volume
```

### Sensible heat

`conservative_temperature_remap` keeps the sensible heat
$\int C\,(T - 273\ \text{K})\,dV$ of the material that stays in the domain,
with the volumetric heat capacity $C$ of the heat solver; in saturated runs
$C$ includes the pore water. The 273 K datum is the reference temperature of
`mat.rho0`. Volume that remeshing cuts away removes its heat, and added
volume brings the prescribed inlet heat or the interpolated temperature after
boundary restoration.

Each rebuilt cell passes its heat defect to its free nodes. When temperature
bounds limit that correction, the free nodes of the cells that share a vertex
take the rest. The correction counts the heat capacity of the surviving cells
that share the adjusted nodes, and nodes supported only by unchanged cells
keep their interpolated temperature. Nodes on a fixed-temperature face are not
free. Heat that the bounds or the fixed nodes prevent from being restored
goes to the error stream:

```text
Temperature remap: heat residual (target minus actual) ... J/m; unplaced absolute defect ... across N cells.
```

At fixed sensible heat, a small relative increase in heat capacity lowers the
temperature anomaly $T - 273$ K by about the same fraction. A shift in
composition changes the capacity, so use `conservative_material_remap` with
this option. With thermal expansion (`mat.alpha`), the capacity uses the
corrected cell temperature.

### Stress and nodal forces

`force_balanced_stress_remap` is for dry explicit runs: DES stops at startup
when it is combined with `control.has_hydraulic_diffusion` or
`control.has_PT`. The remap starts from the overlap-weighted stress. Its force
target on each free velocity component is the interpolated old nodal
acceleration times the new nodal mass, less the part along the rigid motions
the boundary conditions allow. A Newton solve then changes the stress as
little as possible, in the volume-weighted Frobenius norm that the yield
projection also uses, while it meets the force target and, for plastic
rheologies, the Mohr–Coulomb and tension limits. Rate-and-state strength uses
the transferred friction coefficient. Volume outside the old mesh starts from
the default stress remap.

The solve works on patches of rebuilt cells joined by shared nodes. A patch
that misses its force target adds up to three layers of neighboring cells.
Where the linear solve fails, the patch keeps the yield-limited overlap
stress. The log reports each remesh:

```text
      Stress remap cells: ... rebuilt, in ... patches with ... free nodes
      Stress remap (... Newton steps, ... CG iterations): initial force mismatch RMS ..., final RMS ..., removed rigid-mode RMS ..., ... cells beyond the yield limits, ... cells held at them
```

Water, Winkler and side-wall pressures enter the force target. With
`bc.consistent_pressure_load = yes`, DES integrates them against the nodal
shape functions of each boundary facet, at every step and across remeshes.

### Volume added beneath the bottom

Remeshing options 1 and 13 restore the bottom, which adds volume beneath the
old bottom. By default they also reset an insulated bottom to the highest
initial basal temperature, except with initial temperature options 4 and 5.
Three keys describe the added material:

| Key | Meaning |
| --- | --- |
| `mesh.remesh_bottom_material` | material index of the added volume for the radiogenic, material and temperature remaps; `-1`, the default, takes the receiving cell's values |
| `mesh.remesh_bottom_temperature` | temperature of the added volume (K); it supplies its heat and keeps an insulated bottom free of the reset |
| `mesh.remesh_bottom_reference_depth` | depth (m, positive downward from z = 0) at which the added volume has `remesh_bottom_temperature`; below and above it the temperature follows the adiabat of the bottom material |

`remesh_bottom_temperature` requires `conservative_temperature_remap`, a bottom
material and remeshing option 1 or 13. Without a reference depth, the added
volume has a uniform temperature. With one, the temperature at depth $d$ is
$T_b \exp[\gamma (d - d_b)]$ with $\gamma = \alpha g / c_p$ of the bottom
material. Without `remesh_bottom_temperature`, a bottom held at a
[depth-dependent temperature](../user-guide/model-setup/temperature.md#adiabatic-boundary)
gives the added volume that profile, with $\gamma$ of the bottom material. A
prescribed side inlet takes precedence at the corner it shares with the
bottom, and fixed temperature boundaries still apply. Markers follow
their usual transfer and replenishment.

```cfg
[mesh]
remeshing_option = 1
conservative_material_remap = true
conservative_temperature_remap = true
remesh_bottom_material = 1
remesh_bottom_temperature = 1600
remesh_bottom_reference_depth = 100000   # optional: 1600 K at 100 km depth, adiabatic around it
```

### Checking a run

`sim.has_output_during_remeshing = yes` writes frames just before and just
after each remesh, which show what the transfer changed. The DynEarthSol
checkout has a functional check for each option in `tests/functional`:
`check_plastic_strain_remap.py`, `check_material_remap.py`,
`check_temperature_remap.py` and `check_stress_remap.py`.

<!-- When most of the deformation is focused in and around a few deformation
zones like shear bands, most of the elements outside of the zones deform
only slightly and thus mostly remain unaffected by remeshing. The high
degree of similarity between the new and old meshes makes projecting the
fields of variables between the meshes very easy. For nodes and elements
unaffected by remeshing, which are the majority, a simple injection
suffices. That is, the data of the nodes and elements of the old mesh
are mapped onto the nodes and elements which are collocated with them in
the new mesh. -->

<!-- When deformation is not localized but distributed over a broad region of
the domain, remeshing might result in a new mesh that is very different
from the old one. Then, an inter-mesh mapping of variables becomes
necessary. -->

