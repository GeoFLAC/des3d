---
sidebar_position: 5
slug: /benchmarks/duvaut-lions-simple-shear
title: Duvaut–Lions relaxation in simple shear
description: Shear a two-element cell of Mohr–Coulomb material with the Duvaut–Lions rheology and compare the stress with the Laghost viscoplastic recursion for six relaxation times.
---

# Duvaut–Lions relaxation in simple shear

The [Duvaut–Lions rheologies](../../theory/rheology.md#duvaut-lions-regularization)
let the stress overshoot the yield surface and relax back over a time
$\tau$. This benchmark checks that stress update on the smallest possible
model: a unit cell of two elements, sheared at a constant rate, compared
with the simple-shear recursion that E. Choi and S. Lee derived for the
Laghost code. Every node velocity is prescribed, so there is no wave,
localization or mesh effect. It runs in a few seconds.

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D |
| Build | `make ndims=2` |
| Run time | about 7 s for all six cases, one thread |
| Inputs | `benchmarks/duvaut_lions_simple_shear/` in the DynEarthSol repository |
| Checked with | DynEarthSol `de4bee2` |

:::

## Setup

| Setting | Value |
| --- | --- |
| Domain | 1 m × 1 m, two elements |
| Loading | the top moves sideways at $v = 10^{-5}$ m/s, the base is fixed; 3000 steps of 1 s |
| Material | `rheology_type = elasto-duvautlions`, $G$ = 200 MPa, $K$ = 200 MPa, $c$ = 1 MPa, $\phi = 30°$, $\psi = 0$, no softening |
| Cases | $\Delta t/\tau$ = 10, $10^{-2}$, $2\times10^{-3}$, $10^{-3}$, $5\times10^{-4}$ and $10^{-6}$, the Laghost values |

Each step DES computes an elastic trial stress $\sigma^{tr}$ and its
rate-independent return $\bar\sigma$, and keeps the blend

$$
\sigma_{n+1} = (1 - w)\,\sigma^{tr} + w\,\bar\sigma,\qquad w = \frac{\Delta t}{\tau + \Delta t}.
$$

For the shear stress of the cell this is Laghost's recursion

$$
\sigma^{tr} = \sigma_n + \frac{G\,v\,\Delta t}{H},\qquad
\sigma_{n+1} = \frac{\sigma^{tr} + (\Delta t/\tau)\,\bar\sigma}{1 + \Delta t/\tau},
$$

with $H$ = 1 m the cell height. The script integrates the recursion and
compares the shear-stress histories.

## Input and how to run

```bash
cd benchmarks/duvaut_lions_simple_shear
python3 run_benchmark.py --exe ../../dynearthsol2d --plot simple_shear_dl.png
```

`--workdir` keeps the runs and a `results.json`. CI runs the same check.

## What to look for

![Shear stress against the top displacement for the six relaxation times: DES (dots) and the Laghost recursion (lines)](./img/duvaut-lions-simple-shear.png)

| $\Delta t/\tau$ | $\tau$ (s) | Relative L2 error of the stress | Overstress against $2G\tau\dot\kappa$ |
| ---: | ---: | ---: | ---: |
| 10 | 0.1 | 8.0e-6 | 2.3e-7 |
| $10^{-2}$ | 100 | 1.4e-5 | 9.4e-9 |
| $2\times10^{-3}$ | 500 | 3.8e-5 | 1.8e-5 |
| $10^{-3}$ | 1000 | 5.7e-5 | 9.1e-5 |
| $5\times10^{-4}$ | 2000 | 7.5e-5 | 1.8e-4 |
| $10^{-6}$ | $10^6$ | 9.9e-5 | 3.2e-4 |

**The stress.** At $\Delta t/\tau = 10$ the cell yields at the
rate-independent strength, 0.87 MPa, and stays there. With a longer
relaxation time the stress overshoots the yield surface further and longer;
at $\Delta t/\tau = 10^{-6}$ it hardly relaxes in 3000 s and rises almost
elastically. DES follows the recursion in all six cases to a relative
error of at most $10^{-4}$. The benchmark requires $10^{-3}$. The small
residual comes from the finite rotation of the cell, which the recursion
leaves out.

**The plastic strain.** After yield, the overstress (the in-plane
Mohr-circle radius less the strength $c\cos\phi - \sigma_m\sin\phi$) must
equal $2G\tau\dot\kappa$, with $\kappa$ the plastic strain DES stores. It
does, to within $3.2\times10^{-4}$, so the engineering plastic shear strain
is $2\kappa$. The overstress does not depend on how far the cell has
rotated, so this check is sharper than the shear component alone.

## Limits

- **One cell.** The benchmark checks the stress update, not the width of a
  shear band. How the width depends on $\tau$ and the mesh is discussed in
  [Rheology](../../theory/rheology.md#duvaut-lions-regularization).
- **No softening, no dilation.** The strength is constant, so the
  rate-independent return is the same at every step.
