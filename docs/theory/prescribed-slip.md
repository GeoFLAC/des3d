---
sidebar_position: 5.5
slug: /theory/prescribed-slip
title: Prescribed fault slip
description: How DES turns the slip of a fault patch into an eigenstrain in a band of elements, why the seismic moment does not depend on the mesh, and what the band resolves.
---

# Prescribed fault slip

An earthquake whose slip is already known can be put into a model directly: a
fault patch slips by a given amount, and the surrounding material deforms in
response. DES calls this a *prescribed slip source*. The slip is an input. For
faults whose slip follows from stress and friction, see
[Rheology](./rheology.md#plasticity) and
[Rate-and-state friction](./rsf/index.md).

Displacement in DES is continuous from element to element, so a fault cannot
open a jump between two nodes. The slip is spread over a thin band of elements
around the patch as an inelastic shear strain, an *eigenstrain*. The band shears
by the prescribed slip, and outside it the displacement approaches that of a
fault with a sharp jump.

![Left, the 41 elements that carry the slip of a thrust on a 0.5 km mesh, with arrows showing the hanging wall moving up. Right, displacement along the slip direction on a line across the fault: Okada's solution jumps by 1 m at the fault, and DES makes the same change across the band](./img/prescribed-slip-band.png)

**a** Band of a 10 km wide thrust patch that dips 45° and slips 1 m. Dashed
lines mark the band's nominal edges. **b** Displacement along the slip direction
on the line through the patch center, normal to the fault, compared with
[Okada's solution](../benchmarks/faults-friction/prescribed-slip/okada.md).

## From slip to eigenstrain

A rectangular patch has area $A$, unit normal $\mathbf n$ pointing into the
hanging wall, and slip vector $\mathbf s$, the motion of the hanging wall
relative to the footwall. The band is the set of elements whose centroids lie
within the patch's length and width and within a distance $h_b$ of its plane.
With $V_b$ the total volume of those elements, each of them receives

$$
\boldsymbol\varepsilon^{*} = \frac{A}{V_b}\,
\tfrac12\left(\mathbf s\otimes\mathbf n + \mathbf n\otimes\mathbf s\right).
$$

For a band of uniform thickness $2h_b$, $V_b/A = 2h_b$ and the engineering shear
strain is $s/(2h_b)$. Integrated across the band, it gives back the slip $s$.

In 2D, $A$ is the patch width, $V_b$ is the area of the band's elements, and
both are per unit length out of the plane.

## Moment conservation

Elements stick out of the nominal band or leave gaps along its edges, so $V_b$
depends on the mesh. The factor $A/V_b$ removes that dependence. The integral of
the eigenstrain over the band is

$$
\int \boldsymbol\varepsilon^{*}\,dV =
\tfrac{A}{2}\left(\mathbf s\otimes\mathbf n + \mathbf n\otimes\mathbf s\right)
$$

on every mesh. The seismic moment follows from the volume-weighted mean shear
modulus $\bar\mu$ of the band,

$$
M_0 = \bar\mu\,A\,s .
$$

The band in the figure has $V_b/A = 1007.2$ m, against a nominal thickness of
1000 m. Its shear strain is $1/1007.2 = 9.93\times10^{-4}$, and the moment is
exactly that of 1 m of slip.

When several patches overlap, as in a finite-fault model, their eigenstrains
add.

## How it enters the stress

The slip grows with the fraction $f(t)$, a linear ramp that starts at $t_0$ and
lasts $T$:

$$
f(t) = \min\!\left[1,\ \max\!\left(0,\ \frac{t - t_0}{T}\right)\right].
$$

With $T = 0$ the whole slip enters in the first step after $t_0$. In each step
DES subtracts the new share of the eigenstrain from the total strain increment
before it calls the material law:

$$
\Delta\boldsymbol\varepsilon^{\rm load} =
\dot{\boldsymbol\varepsilon}\,\Delta t - \Delta f\,\boldsymbol\varepsilon^{*} .
$$

Only the remainder loads the stress. The band first carries the stress
$-2G\,\Delta f\,\boldsymbol\varepsilon^{*}$, which is out of balance with its
surroundings, and the model deforms until equilibrium is restored. The result is
the static displacement field of the earthquake.

The slip vector lies in the fault plane, so $\mathbf s\cdot\mathbf n = 0$ and the
eigenstrain has no trace. It adds no volume change of its own.

After the ramp the band is released and its elements behave like the rest of
their material. A Maxwell material then relaxes the stress left by the slip, and
an elasto-plastic one yields where that stress reaches the yield surface.

The output field `strain` is the total strain, so in the band it includes the
eigenstrain.

## What the band resolves

The slip is resolved to about the thickness of the band. In the 2D thrust above,
the displacement difference between two points on opposite sides of the fault,
averaged over the middle 6 km of the patch, compares with Okada's sharp fault as
follows:

| Distance from the fault, each side | DES | Okada |
| ---: | ---: | ---: |
| 0.125 km | 0.212 m | 0.970 m |
| 0.25 km | 0.404 m | 0.940 m |
| 0.5 km (band edge) | 0.693 m | 0.882 m |
| 1 km | 0.773 m | 0.773 m |
| 2 km | 0.596 m | 0.596 m |

From one full band thickness outward the two agree to the last digit shown.
Closer to the fault, the displacement and stress are those of the band.

A half-width $h_b$ of one element size, two elements across the band, is the
default and gave the smallest error in the tests. For the 3D strike-slip patch on
a 1 km mesh, half-widths of 0.5, 1 and 2 elements gave surface errors of 2.8%,
1.7% and 3.0%. A thinner band is not resolved by the mesh, and a thicker one
spreads the slip farther.

## Where to go next

- [Prescribe an earthquake](../user-guide/model-setup/prescribed-slip.md): inputs,
  orientation, timing and restart.
- Benchmarks: [a half-space](../benchmarks/faults-friction/prescribed-slip/okada.md),
  [layered crust](../benchmarks/faults-friction/prescribed-slip/layered.md) and
  [relaxation after the slip](../benchmarks/faults-friction/prescribed-slip/maxwell.md).
