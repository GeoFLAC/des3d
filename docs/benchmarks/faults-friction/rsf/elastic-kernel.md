---
sidebar_position: 4
title: "Elastic stiffness of a periodic mode II fault"
---

# Elastic stiffness of a periodic mode II fault

How stiff a spring represents a slipping fault? Each Fourier mode sees a different stiffness. Here the elastic reference follows [Rubin & Ampuero (2005), section 2](https://doi.org/10.1029/2005JB003686).

## Problem setup

![A periodic interface with final velocity profiles from DES elements and spectral elasticity](./img/kernel.png)

**a** Periodic fault between two half-spaces, with remote shear stressing (arrows). The mesh is schematic. **b** Slip rate along part of the fault when the peak first reaches 10 mm/s. The solid lines use the stiffness assembled from DES triangles (DES). Open symbols show the Fourier solution (Spectral) at selected points. Both calculations use the same DES friction routine.

Two identical linear elastic half-spaces meet on a planar fault. Take plane strain, $\nu=0.25$, $G'=G/(1-\nu)=11.56$ GPa, $\sigma=100$ MPa, $b=0.01$, $a/b=0.8$ and $D_c=0.4$ mm. Use a periodic length $128L_b$, where $L_b=G'D_c/(b\sigma)=4.624$ m. The mean mode is loaded at 0.01 Pa/s. Normal traction increments vanish on the interface.

## Deriving the elastic reference

Use $x$ along the fault and $y>0$ above it. For a nonzero wavenumber $q=2\pi n/L$, let $Q=|q|$. Plane-strain equilibrium admits an Airy stress function $\Phi$ with $\sigma_{xx}=\Phi_{,yy}$, $\sigma_{yy}=\Phi_{,xx}$ and $\tau=-\Phi_{,xy}$. Compatibility gives $(\partial_y^2-q^2)^2\hat\Phi=0$. Decay away from the fault and zero incremental normal traction require

$$
\hat\Phi=(C+Dy)e^{-Qy},\qquad -q^2 C=0 .
$$

At $y=0$, $\hat\sigma_{xx}=-2QD$ and $\hat\tau=-iqD$. Plane-strain Hooke's law gives

$$
iq\hat u_x=\hat\epsilon_{xx}
=\frac{(1-\nu)\hat\sigma_{xx}-\nu\hat\sigma_{yy}}{2G}
=-QD/G'.
$$

Eliminate $D$ and use symmetry $\hat u_x=\hat\delta/2$. Differentiating in time then gives

$$
\hat\tau=-\frac{G'Q}{2}\hat\delta,\qquad
\dot{\hat\tau}=-\frac{G'Q}{2}\hat V.
$$

The stiffness is $k_\lambda=\pi G'/\lambda$ for wavelength $\lambda$. For a uniform steady reference, equating this to the [slider threshold](./critical-stiffness.md) gives the neutral wavelength $\lambda_c=\pi L_b/(1-a/b)=72.63$ m. This is a linear periodic mode. The fixed-patch half-length $1.3774L_b$ in the paper comes from a different free-boundary problem with zero tip stress intensity. The [fixed-patch benchmark](./fixed-patch.md) solves for that half-length.

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Run in the Linux study directory. Export `DES` with the absolute path to the 2D checkout including submodules and `3x3-C/lib3x3.a`.

<details>
<summary>Full input · DES and spectral pairs on both grids</summary>

`fault.py` takes $a/b$ from `--ab` and reads $b=0.01$, $D_c=0.0004$ m, $\sigma=10^8$ Pa and $G'=1.156\times10^{10}$ Pa from `parameters.py`. The period is $128L_b$, with $L_b=4.624$ m. Start with zero slip, $V_0=10^{-9}$ m/s and $\theta_0=\Omega_0 D_c/V_0$. Draw $\Omega_0$ once per $L_b/64$ and repeat each value on finer grids. `--stop` sets the base-ten exponent of the final peak speed in m/s. Law 1 is aging and law 2 is slip. Reuse any DES runs already saved by `fault.py`.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
sh element.sh
for n in 64 128; do
  for law in 1 2; do
    python fault.py "$law" --ab 0.8 --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
      --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
      --out results/fault
    python fault.py "$law" --ab 0.8 --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
      --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
      --triangle triangle.txt --elastic-refinement 1 --out results/fault
  done
done
```

</details>

The driver uses the same initial state as the [nucleation example](../../../tutorial/tectonics/rsf/nucleation.md). With `--triangle` it assembles the DES P1 stiffness and eliminates interior displacements. Otherwise it applies the exact symbol above. At wavelength $L_b$ the P1 stiffness error fell from 0.560% to 0.140% as the resolution doubled from 64 to 128 cells per $L_b$.

At the first crossing of 10 mm/s peak speed, $\sum|V_{\rm DES}-V_{\rm sp}|/\sum|V_{\rm sp}|$ over the entire period is 0.17% for aging and 2.12% for slip. The plot shows a common window. Both drivers share the friction routine and integrator. This isolates the elastic operator, without independently testing the friction law.

## Reduce the slip-law field error

Keeping the original random draw and doubling the resolution of both models to 256 cells per $L_b$ reduces the 2.12% discrepancy to 0.56%. With 128 friction samples per $L_b$, using four P1 edges per sample reduces it to 0.138% against the 128-sample spectral solution. These tests have different reference grids. See [the transfer derivation, full-field errors and run commands](./numerical-accuracy.md).

<details>
<summary>Full input · slip-law grid checks at a/b = 0.8</summary>

Compare the last run with the 128-sample spectral run above. Keep the additional files separate in `results/checks`.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
sh element.sh
python fault.py 2 --ab 0.8 --cells 256 --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
  --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
  --out results/checks
python fault.py 2 --ab 0.8 --cells 256 --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
  --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
  --triangle triangle.txt --elastic-refinement 1 --out results/checks
python fault.py 2 --ab 0.8 --cells 128 --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
  --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
  --triangle triangle.txt --elastic-refinement 4 --out results/checks
```

</details>
