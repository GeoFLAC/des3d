---
sidebar_position: 2
slug: /benchmarks/prescribed-slip-layered
title: "Strike slip in layered crust"
description: Compare the surface displacement from a buried strike-slip fault in a layered crust with STATIC1D, and check that DES reproduces the change the layers make.
---

# Strike slip in layered crust

Crustal layers change the displacement of an earthquake by a few percent. This
benchmark places a vertical strike-slip fault across two crustal layers and
compares DES with STATIC1D, which solves the static deformation of a layered
spherical Earth semi-analytically (Pollitz, 1996).

**DES differs from STATIC1D by 1.9% at the surface. The layers change the
displacement by 4.58% in STATIC1D and by 4.60% in DES.**

:::info At a glance

| | |
| --- | --- |
| Dimension | 3D |
| Build | `make ndims=3 opt=2 openmp=1` |
| Run time | 3.1 minutes per model, 16 threads |
| Inputs | `static1d/` in the [study bundle](/downloads/prescribed-slip/prescribed-slip.zip) |
| Checked with | DynEarthSol `dc17edc4` |

:::

## Setup

The fault is the strike-slip patch of the
[half-space benchmark](./okada.md): 20 km long, 10 km wide, centered 10 km deep,
with 1 m of left-lateral slip. The layers are the LITHO1.0 profile
(Pasyanos et al., 2014) at 36° N, 129° E in Korea:

| Depth (km) | Density (kg/m³) | $K$ (GPa) | $G$ (GPa) |
| --- | ---: | ---: | ---: |
| 0–0.007 | 2110 | 9.97 | 2.42 |
| 0.007–13.1 | 2678 | 56.44 | 32.55 |
| 13.1–25.9 | 2777 | 63.55 | 37.66 |
| 25.9–38.6 | 2954 | 81.76 | 46.99 |
| 38.6–45.2 | 3300 | 121.18 | 69.38 |
| below 45.2 | 3300 | 124.40 | 60.62 |

A second pair of models gives every layer $G$ = 30 GPa and $K$ = 50 GPa. The
difference between the layered and the uniform model is the effect of the layers.

The DES box is 600 × 600 × 150 km with 1 km elements near the fault, gravity off,
a free top and fixed sides and bottom. The [PT solver](../../../user-guide/numerical-controls/solver.md)
brings it to equilibrium. The STATIC1D solution sums spherical-harmonic degrees up to
10,000, in higher working precision than the distributed program uses. Receivers lie on a 1.5 km grid, and the comparison uses the 1257 of them
within 30 km of the patch center.

## Input and how to run

[Download the study bundle](/downloads/prescribed-slip/prescribed-slip.zip) and
run from its `static1d/` folder:

```bash
OMP_NUM_THREADS=16 /path/to/DynEarthSol/dynearthsol3d layered.cfg
OMP_NUM_THREADS=16 /path/to/DynEarthSol/dynearthsol3d uniform.cfg
cd ..
python extract.py static1d static1d/layered.cfg static1d/uniform.cfg
```

`extract.py` prints the differences below. `static1d.csv` holds the STATIC1D
displacement at every receiver, so STATIC1D itself is not needed.

## Result

![The layers and the band in DES, surface displacement in layered crust from STATIC1D and DES, the change made by the layers in each code, and the difference between the codes](./img/static1d-maps.png)

**a** Section through the middle of the fault, colored by shear modulus; the
dashed box is the band. **b, c** Surface displacement in the layered crust.
**d, e** Layered minus uniform, for each code. **f** DES minus STATIC1D. Panels
**d–f** share one scale in millimeters.

| Compared | Relative $L_2$ difference |
| --- | ---: |
| DES against STATIC1D, layered | 1.93% |
| DES against STATIC1D, uniform | 1.91% |
| Layered against uniform, STATIC1D | 4.58% |
| Layered against uniform, DES | 4.60% |
| STATIC1D against Okada, uniform | 0.49% |

The layers do not add to the error of DES: it is 1.9% with and without them, and
close to the 1.7% of the half-space benchmark. The effect of the layers itself,
up to 2.7 mm in STATIC1D and 2.9 mm in DES, has the same pattern in both. The two
effects differ by 8% of their size.

The last row bounds what the comparison can show. STATIC1D solves a sphere and
Okada a flat half-space, and the two differ by 0.5% here.

## Limits

- The layers change the displacement by 4.6%, a little more than twice the
  difference between the codes. The layered and the uniform DES model share one
  mesh, so most of the discretization error cancels in their difference.
- The 7 m top layer is far thinner than the 1 km elements, and DES does not
  resolve it. Giving that layer the properties of the one below changes the DES
  surface displacement by 0.44%.
- The fixed sides matter farther out. At 50 to 100 km from the fault the
  difference grows to 6–9% in this box.

## References

Pasyanos, M. E., Masters, T. G., Laske, G., & Ma, Z. (2014). LITHO1.0: An updated
crust and lithospheric model of the Earth. *Journal of Geophysical Research: Solid
Earth*, 119(3), 2153–2173. https://doi.org/10.1002/2013JB010626

Pollitz, F. F. (1996). Coseismic deformation from earthquake faulting on a layered
spherical Earth. *Geophysical Journal International*, 125(1), 1–14.
https://doi.org/10.1111/j.1365-246X.1996.tb06530.x
