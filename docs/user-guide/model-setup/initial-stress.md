---
sidebar_position: 2
slug: /user-guide/initial-stress
title: Initial stress
---

# Initial stress

`ic.initial_stress_option` chooses how the stress starts.

| `initial_stress_option` | Initial stress |
| --- | --- |
| `0` (default) | Isotropic, from the reference pressure below the surface (below). Zero stress when `control.gravity = 0`. |
| `1` | A homogeneous absolute stress tensor, `ic.initial_stress`; requires `control.gravity = 0`. |

```cfg
[ic]
initial_stress_option = 1
# 2-D: [sxx, szz, sxz]    3-D: [sxx, syy, szz, sxy, sxz, syz]
initial_stress = [sxx, szz, sxz]   # replace with your values (Pa)
```

In plane strain, option 1 starts the out-of-plane stress at `syy = (sxx + szz)/2`.

## The reference pressure

With gravity and option 0, every element starts with the isotropic stress
`-p_ref` at its centroid, and the strain that goes with it. `control.ref_pressure_option`
chooses the column `p_ref` is read from:

| `ref_pressure_option` | Reference column |
| --- | --- |
| `0` (default) | Lithostat of material `mat.mattype_ref`, `rho g depth`; with hydraulic diffusion its density includes the water of its initial porosity. |
| `1` | PREM. |
| `2` | PREM, modified for continents. |

Options 1 and 2 need a mesh no deeper than 2891 km, the last row of the PREM table.

The depth is measured below the **current surface**, not below `z = 0`. Under
relief, the load of the topography is attenuated with the depth `d` below the
local surface, mode by mode, as the mean stress under a periodic load on an
elastic half-space decays:

```text
h_eff(x, d) = sum_k h_k exp(-|k| d)
```

so the reference follows the local surface near the top and becomes the
lithostat below the mean surface at depth. A flat, dry top at `z = 0` starts
from the plain lithostat below `z = 0`.

With `bc.has_water_loading`, the reference also carries the weight of the water
above a surface that lies below the sea level `control.surf_base_level`
(density `bc.sea_water_density`), attenuated the same way. A flat seafloor
under water then starts in balance with its water load.

The same reference is used in three more places, so they agree with the start:

- the stress remap at each remesh, which moves only the stress relative to the
  reference of the current surface (see [Remeshing](../../theory/remeshing.md));
- the support of a side wall with a free normal, which carries the reference of
  the initial surface for the whole run (see
  [Boundary conditions](./boundary-conditions.md));
- the derived output field `reference-pressure` (`sim.derived_fields`), which
  writes `p_ref` of each element below the frame's surface.

:::caution A start under relief is not in equilibrium
An isotropic stress cannot balance the horizontal gradient of the reference
under relief; that needs shear stress. The attenuation confines the imbalance
to roughly the top wavelength of the relief, but the first steps still carry a
transient: peaks sink and valleys rise until the stress has adjusted. With the
PT solver, `ic.has_body_force_adjustment = yes` solves for an equilibrium
initial stress before the first step.
:::

:::note Winkler base
The [Winkler foundation](./boundary-conditions.md) at the bottom supports a
reference column whose rock surface lies at `z = 0` (with water loading, plus
the water above `z = 0`). A model whose mean surface lies away from `z = 0`
therefore starts with its base out of balance and moves until the foundation
carries its weight. Center the relief of a model with a Winkler base on
`z = 0` to avoid that.
:::

The [gravity tutorial](../../tutorial/fundamentals/gravity.md) compares the
lithostatic start with a layered column and an unstressed one.
