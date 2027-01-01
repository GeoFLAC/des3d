---
sidebar_position: 7
slug: /tutorial/slate-cleavage
title: "Foliated rock: a plane of weakness in slate"
description: Give a slate its cleavage as a plane of weakness that turns with the rock, shorten a block of it at four cleavage angles, and see how the angle sets its strength and the kink bands it forms.
---

# Foliated rock: a plane of weakness in slate

Slate splits along its cleavage, shale along its bedding, schist along its
foliation. Such rock is strong across these planes and weak along them, so
its strength depends on the direction it is loaded in. This tutorial gives a
slate its cleavage as a **plane of weakness**: the rock keeps its
Mohr–Coulomb strength, and the cleavage has a strength of its own. It then
shortens a block of the slate four times, without cleavage and with the
cleavage horizontal, at 30° and at 60°, and compares how strong the block is
and how it deforms.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D, in cross section, plane strain |
| Build | `make ndims=2` |
| Run time | 3 to 8 minutes per run on 2 threads, for 50 kyr |
| Inputs | [`slate-cleavage.cfg`](/tutorial/slate-cleavage/slate-cleavage.cfg) and [`slate_figures.py`](/tutorial/slate-cleavage/slate_figures.py), or the [bundle](/tutorial/slate-cleavage/slate-cleavage.zip) |
| Checked with | DynEarthSol `9b1a192` |

:::

## What you will learn

- How the strength of a rock with one plane of weakness depends on the angle
  between the plane and the load, and why there is a range of angles where
  the plane cannot slip
- How to give a material a plane of weakness with `mat.weak_plane_mattypes`
  and orient it with `mat.ti_axis`
- How the plane turns with the rock, and how that turning can weaken a
  block or harden it
- Why slip on the cleavage forms kink bands across it, and what a smeared
  plane of weakness cannot do

## Prerequisites

[Your first model](../fundamentals/first-model.md) and
[Rifting a brittle crust: a core complex](./core-complex.md), for Mohr–Coulomb
plasticity, strain softening and remeshing. A DynEarthSol build that has
`mat.weak_plane_mattypes`; `doc/weak-plane.md` in the DynEarthSol repository
describes the model in full. Put the bundle in a new directory inside the
DynEarthSol checkout.

## The strength of a rock with a plane of weakness

Take a rock with one set of weak planes and compress it with $\sigma_1$. Let
$\theta$ be the angle between $\sigma_1$ and the normal of the planes. The
planes slip when the shear stress on them reaches their own Mohr–Coulomb
strength, $\tau = c_w - \sigma_n \tan\phi_w$ (tension positive), and Jaeger
(1960) showed that the unconfined strength is then

$$
\sigma_1 = \frac{2 c_w}{(1 - \tan\phi_w\cot\theta)\sin 2\theta} .
$$

This is weakest when the planes lie about 30–40° from $\sigma_1$. When the
planes are nearly parallel or nearly perpendicular to $\sigma_1$, they carry
almost no shear stress, or so much normal stress that friction locks them:
there the formula gives no failure ($\theta \le \phi_w$, or $\theta$ near
90°), and the rock fails through its intact strength. The result is the
U-shaped curve that laboratory tests of slate and shale show:

![Unconfined strength against the dip of the planes from the compression: Jaeger's curve, and the return of DES at a material point, for rock with c = 20 MPa and φ = 30°, and planes with c = 5 MPa and φ = 20°](../img/slate-cleavage/strength.png)

The red points come from DES itself, the return of one element loaded as in
the formula; they lie on the curve.

## The model

A block of slate 10 km long and 4 km deep, in plane strain, with gravity and
a free top. The left wall pushes at 1 cm/yr; the right wall and the bottom
are free-slip. Both the rock and its cleavage soften with plastic strain, so
that deformation localizes.

```cfg
[mat]
rheology_type = elasto-plastic
is_plane_strain = yes
pls0 = [0]
pls1 = [0.2]
cohesion0 = [20e6]       # the rock
cohesion1 = [4e6]
friction_angle0 = [30]
friction_angle1 = [30]

ti_axis = [-0.5, 0, 0.8660]       # normal of the cleavage
weak_plane_mattypes = [0]         # material 0 has a cleavage
weak_plane_cohesion0 = [4e6]
weak_plane_cohesion1 = [1e6]
weak_plane_friction_angle0 = [20]
weak_plane_friction_angle1 = [15]
weak_plane_dilation_angle0 = [0]
weak_plane_dilation_angle1 = [0]
weak_plane_max_tension = [1e6]
```

- `weak_plane_mattypes` lists the materials that have a plane of weakness.
  The other `weak_plane_*` keys give one value for all of them, or one each.
- The cleavage is the plane normal to `mat.ti_axis`. A normal
  $(-\sin a, 0, \cos a)$ gives a cleavage at $a$ degrees from x, rising to
  the right where $a > 0$; with the push from the left, that is a cleavage
  dipping toward the pushing wall.
- Its cohesion, friction and dilation soften over the same `pls0` to `pls1`
  as those of the rock. `weak_plane_max_tension` is the tension at which the
  cleavage opens.

**The cleavage turns with the rock.** Each element keeps the normal of its
cleavage, which starts along `ti_axis` and then turns as the normal of a
material plane does: where the rock rotates or flattens, so does its
cleavage. Frames hold it as `weak plane normal`, and the figure script draws
it as short strokes.

## Run

Make four folders, copy `slate-cleavage.cfg` into each as `slate.cfg`, and
set the cleavage:

| folder | `ti_axis` |
| --- | --- |
| `none` | remove `ti_axis` and every `weak_plane_*` line |
| `horizontal` | `[0, 0, 1]` |
| `dip30` | `[-0.5, 0, 0.8660]`, as shipped |
| `dip60` | `[-0.8660, 0, 0.5]` |

Then, in each folder,

```bash
OMP_NUM_THREADS=2 ../../dynearthsol2d slate.cfg
```

and, from the bundle directory,

```bash
python3 slate_figures.py none horizontal dip30 dip60
```

which prints, for each run, the mean horizontal compression at the end and
how far the cleavage has turned inside and outside the bands of high plastic
strain, and plots the figure below:

```text
no cleavage                                compression at the end   181 MPa
horizontal cleavage                        compression at the end   137 MPa; cleavage turned 51.8 deg in the bands,  0.1 outside
cleavage dipping 30° toward the push       compression at the end   114 MPa; cleavage turned 11.5 deg in the bands,  1.7 outside
cleavage dipping 60° toward the push       compression at the end   168 MPa; cleavage turned 16.0 deg in the bands,  1.2 outside
```

## What to look for

![Plastic strain with the cleavage as strokes (left) and plastic strain rate (right) at 50 kyr, for no cleavage, a horizontal cleavage and a cleavage at 30° and 60°, and the mean horizontal compression against shortening](../img/slate-cleavage/runs.png)

**No cleavage: conjugate faults.** Two faults cut the block at about 40° to
the push, as in any brittle layer. The block carries about 180 MPa on
average once they have formed.

**Cleavage at 30°: the weakest block.** The cleavage lies near the weakest
angle of the curve above, and the block yields at about 115 MPa, 60 % of the
intact rock. Slip on the cleavage concentrates in bands, but the bands run
**across** the cleavage, not along it. Inside them the cleavage has turned by
about 12°. These are kink bands, a common structure in slates and phyllites.

**Cleavage at 60°: kink bands that harden.** The block starts weak, at
140 MPa, but its bands turn their cleavage away from the weakest angle, and
the load climbs to 170 MPa by 500 m of shortening.

**Horizontal cleavage: faults that weaken the rock.** The push is parallel to
the cleavage, so the cleavage cannot slip, and the block first fails like
intact rock, at 220 MPa. But inside the new faults the cleavage turns, by
about 50°, into an angle at which it can slip, and the block weakens to
130–140 MPa. Without the turning of the cleavage, this block would keep
the strength of intact rock.

## Limits

- **No faults along the cleavage.** The plane of weakness is smeared over
  every element. Slip on it gives the same strain in a band parallel to the
  cleavage as in a band across it, and here the turning of the cleavage
  relative to the stress favours the kink bands. Even a weak seed laid along
  the cleavage stops slipping after a while. The brittle fractures along
  cleavage that laboratory samples show come from a discrete weakness: to
  get a fault along the cleavage, put a weak zone or a layer of another
  material along it in the mesh.
- **The bands depend on the mesh.** With a finer mesh there are more,
  narrower bands, as for any softening plasticity. Their orientation and the
  strength of the block do not change much.
- The plane needs `elasto-plastic` or `elasto-visco-plastic` rheology,
  isotropic elasticity and explicit mechanics. With hydraulic diffusion, pore
  pressure acts on its effective normal stress, as on the rock.

## Exercises

- Try the cleavage dipping away from the push: `ti_axis = [0.5, 0, 0.8660]`.
  Is the block as weak as with the cleavage dipping toward the push? Which
  way do the kink bands run?
- Make the cleavage as strong as the rock
  (`weak_plane_cohesion0 = [20e6]`, `weak_plane_friction_angle0 = [30]`, and
  the same for `1`). Which of the four runs change?
- Stretch the block instead: push the left wall out
  (`vbc_val_x0 = -3.17e-10`) with a vertical cleavage,
  `ti_axis = [1, 0, 0]`. Where does the cleavage open, and at what tension?

## Next

[Convergent wedges](./accretionary-wedge.md) builds a fold-and-thrust belt,
where a cleaved layer could take the place of the brittle wedge.

## References

Jaeger, J. C. (1960). Shear failure of anisotropic rocks. *Geological
Magazine*, 97(1), 65–72.
