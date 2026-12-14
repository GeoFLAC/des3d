---
sidebar_position: 4
title: "Stepping the drive speed versus prescribing slip"
---

# Stepping the drive speed versus prescribing slip

The same 100-fold speed change has different consequences at a moving boundary and at a frictional contact. The slider can briefly move much faster than the spring end.

## Problem setup

![Slider and load point with both laws at two stiffnesses](./img/rsf/drive.png)

**a** Slider pulled through a spring of stiffness $k$. **b** Slider speed divided by the new drive speed $U$. Symbols and labels give the peak of each history.

**Material test with an external driver.** A massless slider moves at speed $V$ under constant compressive stress $\sigma=100$ MPa. The load point accelerates from $V_1=10^{-9}$ m/s to $U=100V_1$. The DES material routine advances state. An external solver imposes force balance. Use $a=0.008$, $b=0.010$, $D_c=0.4$ mm, $\theta_i=D_c/V_1$. Compare $k=8k_c$ with $k=32.697k_c$, where $k_c=(b-a)\sigma/D_c=0.5$ GPa/m.

## Derivation

Let $u$ and $\delta$ be additional load and slip distances. The same shear traction acts on spring and slider. Differentiate $\tau-\tau_i=k(u-\delta)$ and $\tau=\sigma\mu$ to get

$$
k(U-V)=\sigma\left(a\frac{\dot V}{V}+b\frac{\dot\theta}{\theta}\right).
$$

A step in $U$ leaves spring extension and $\theta$ continuous. Since $a>0$, $V$ is continuous too. At the stress maximum $V=U$ with $V$ crossing from below. The velocity maximum generally occurs later.

Set $x=u/D_c$, $p=\ln(V/V_1)$, $w=\ln(V_1\theta/D_c)$, $R=U/V_1$, $v=e^p/R$, and $\kappa=kD_c/(b\sigma)$. Since $dx/dt=U/D_c$, division by this rate gives the independent initial-value problem

$$
w'=\begin{cases}e^{-w}/R-v & \text{aging},\\-v(p+w)&\text{slip},\end{cases}
\qquad p'=\frac{\kappa(1-v)-w'}{a/b},\qquad p(0)=w(0)=0 .
$$

If sliding settles, $p=-w=\ln R$ and $\Delta\tau_{ss}=(a-b)\sigma\ln R=-0.921$ MPa. The transient peaks require nonlinear integration.

## Direct comparison with a cell

In the [prescribed cell](../../../benchmarks/faults-friction/rsf/reciprocal-steps.md), elastic simple shear gives $\dot\tau=G\sqrt{2}V_2/H$. With $G=11.56$ GPa and $H=1$ m this slope per effective distance is $16.35$ GPa/m, or $32.697k_c$. Matching the slope leaves two differences. The cell uses the total deformation rate and a Mohr–Coulomb yield surface. The slider uses interface slip and $\tau=\sigma\mu$.

| Quantity | Aging | Slip |
| --- | ---: | ---: |
| Cell peak increase in shear stress (MPa) | 2.135 | 1.684 |
| Slider peak speed divided by $U$, $8k_c$ | 2.269 | 49.155 |
| Slider peak speed divided by $U$, $32.697k_c$ | 1.175 | 1.950 |

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Use a fresh Linux study directory. Export `DES` with the path to the built 2D checkout including submodules and `benchmarks/simple_shear_rsf`. The slider calls the DES material library. The cell runs `dynearthsol2d`.

<details>
<summary>Full slider input · two stiffnesses and both laws</summary>

`slider.py` takes no arguments. For both laws, set $R=U/V_1=10^d$. At $8k_c$ use $d=\pm1,\pm2$. At $\sqrt{2}G/H$ use $d=\pm1,\ldots,\pm4$. Start with zero incremental stress and slip. Stop at $u/D_c=32$. The driver tests step factors 0.04, 0.02, 0.01, 0.005 and 0.0025 until the log error is at most 0.002 after at least two trials. It requires a reduction by a factor of at least three. DOP853 uses relative tolerance `2e-11`, absolute tolerance `2e-13` and maximum step 0.2. Histories go to `results/slider/`.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
mkdir -p results
python slider.py > results/sliders.csv
```

</details>

<details>
<summary>Full cell input · 100-fold increase with both laws</summary>

The driver generates both complete `input.cfg` files. To run one by hand, copy the corresponding $R=100$ file from [reciprocal steps](../../../benchmarks/faults-friction/rsf/reciprocal-steps.md#run-and-check).

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python cell.py "$DES" --out results/cell --decades 2 --resolution 1024
```

</details>

The slider driver compares log speed and log state against DOP853 at the same load distances. Maximum absolute error over 24 histories was below $5.73\times10^{-4}$. For a comparison where both models solve for slip, use [matched elastic layers](../../../benchmarks/faults-friction/rsf/slider-equivalence.md).
