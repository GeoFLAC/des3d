---
sidebar_position: 7
title: "When does a slip-law patch start to migrate?"
---

# When does a slip-law patch start to migrate?

A narrow patch can stay nearly in place or move along the fault. To tell these cases apart, follow both the speed maximum and a **fixed material position**. These tests revisit [Ampuero & Rubin (2008), Figs. 5–6 and Eqs. 40–44](https://doi.org/10.1029/2007JB005082).

## Compare the profiles first

![Speed and state profiles for slip-law faults with a/b of 0.5 and 0.6](./img/rsf/contraction.png)

Start from the [periodic half-space problem](./nucleation.md) with identical random initial state, loading and $D_c$. Change $a$ only. Set $x_0$ to the position of maximum velocity when $V_{\max}$ first crosses $10^{-6}$ m/s. The dotted line stays at this position throughout each run. The colors represent successively higher peak speeds, independent of the elapsed time.

**Left column.** The two flanks stay nearly symmetric. The outer dashed lines mark the [aging solution](../../../benchmarks/faults-friction/rsf/fixed-patch.md) at $x_0\pm L_n$, where $L_n=1.3774L_b$. The shaded band is $2L_S$ wide, the estimate derived below for the much shorter slip-law patch at the last snapshot. **Right column.** The right flank accelerates, and the peak moves away from $x_0$. The two final fast lengths are almost equal.

## Why the active region can shrink

For $\Omega=V\theta/D_c$ the slip law gives $\dot\theta/\theta=-(V/D_c)\ln\Omega$. The time derivative of friction is

$$
\dot\tau/\sigma=a\dot V/V-b(V/D_c)\ln\Omega .
$$

If $\ln\Omega$ is positive and varies slowly across the center, freeze it at the velocity peak. The weakening coefficient in the fixed-patch calculation becomes $b\ln\Omega_p$. The elastic length $G'D_c/(b\sigma)$ is then divided by $\ln\Omega_p$, giving

$$
L_S\simeq\frac{1.3774 L_b}{\ln\Omega_p}.
$$

At $a/b=0.5$, $\Omega_p$ grows from 48.54 to 233.48. The estimate falls from $0.355L_b$ to $0.253L_b$. The [stressing-rate peaks](../../../benchmarks/faults-friction/rsf/expanding-patch.md) give half-lengths of $0.442L_b$ and $0.322L_b$. The estimate captures the direction and underestimates the final half-length by about 22%. The bottom row shows why freezing $\ln\Omega$ across the entire patch is a strong approximation.

## Deriving the local acceleration diagnostic

![Acceleration factor, state at a fixed site, peak migration and length above ten percent of maximum velocity](./img/rsf/acceleration.png)

Solid curves use 128 cells per $L_b$. Circles sample the 64-cell runs. The horizontal coordinate is the instantaneous **global** maximum, used as a common stage marker. Quantities in the upper row use $V$ and $\theta$ at the fixed $x_0$ of each calculation. The dashed line in panel a marks $C_0=1$.

Divide the differentiated friction law by $aV\ln\Omega/D_c$ for $\Omega\ne1$. Obtain the acceleration from the stress rate, avoiding numerical differentiation of sparsely saved snapshots,

$$
C_0=\frac{D_c\dot V}{V^2\ln\Omega}=
\frac ba\left(1+\frac{D_c(\dot\tau_\infty+\dot\tau_{el})}
{b\sigma V\ln\Omega}\right).
$$

At a fixed position,

$$
\frac{d\ln\Omega}{dt}=\frac{\dot V}{V}+\frac{\dot\theta}{\theta}
=(C_0-1)\frac{V}{D_c}\ln\Omega.
$$

For $\Omega>1$ the sign changes at $C_0=1$. During monotone local acceleration, division by $d\ln V/dt$ gives $d\ln\Omega/d\ln V=1-1/C_0$. If $C_0$ stays constant over that interval,

$$
\Omega/\Omega_i=(V/V_i)^{1-1/C_0}.
$$

The same exponent appeared for [aging at large state](../../../benchmarks/faults-friction/rsf/fixed-patch.md), with a different acceleration factor. Following a moving maximum instead of a fixed position would generally add a spatial transport term to the state derivative.

## What the fixed site records

| $a/b$ | Minimum sampled $C_0$ | Final shift of peak in $L_b$ | Final $W_{0.1}/L_b$ |
| ---: | ---: | ---: | ---: |
| 0.5 | 1.178 | 0.023 | 0.609 |
| 0.6 | 1.060 | 0.523 | 0.602 |
| 0.7 | 0.882 | 0.688 | 0.398 |

At 0.7 the initial decrease in $\Omega$ reverses as $C_0$ crosses one. At 0.6 the recorded site stays above one in $C_0$ over this window, even while the velocity peak migrates. Later large $C_0$ values describe the site left behind. They cannot be used as a constant approximation at the moving front.

Use the [shared run commands](./nucleation.md#vary-the-friction-parameters) and `output/front_metrics.csv`. The table uses 17 snapshots per run on the fine grid, from $10^{-6}$ through $10^{-2}$ m/s. The random realization, fixed-site definition and speed window differ from the paper's center trajectories. These data do not establish a universal transition ratio. Continue with [the moving pulse](./pulse-tip.md).

## Is the shrinking-length error numerical?

At $a/b=0.5$ and 10 mm/s the predicted $L_S/L_b$ is 0.2526. The DES calculation gives 0.3224 and the spectral calculation 0.3216 on the same 128-cell grid. They agree within 0.3%. The DES value exceeds the estimate by 27.6% **relative to theory**. The 22% quoted above uses the measurement as denominator.

At the two stressing-rate peaks the mean of $\ln\Omega$ is 10.09, versus 5.45 at the velocity maximum. Freezing this coefficient at its central value loses a factor of 1.85 at the edges. This directly tests the assumption used in the derivation. Replacing it with a fitted constant would obscure the spatial variation. The [numerical checks](../../../benchmarks/faults-friction/rsf/numerical-accuracy.md) retain the original estimate and its residual.

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Export `DES` with the absolute path to the Linux 2D checkout including submodules and `3x3-C/lib3x3.a`. Run from the study directory. These runs are part of the [22-case archive](./nucleation.md#vary-the-friction-parameters). Reuse existing files. The shared `front_metrics.py` extraction needs all 22 cases. The [accuracy checks](../../../benchmarks/faults-friction/rsf/numerical-accuracy.md#reproduce-the-checks) use the additional files in `results/checks`.

<details>
<summary>Full input · slip at a/b = 0.5, 0.6 and 0.7</summary>

`fault.py` takes $a/b$ from `--ab` and reads $b=0.01$, $D_c=0.0004$ m, $\sigma=10^8$ Pa and $G'=1.156\times10^{10}$ Pa from `parameters.py`. The period is $128L_b$, with $L_b=4.624$ m. Start with zero slip, $V_0=10^{-9}$ m/s and $\theta_0=\Omega_0 D_c/V_0$. Draw $\Omega_0$ once per $L_b/64$ and repeat each value on finer grids. `--stop` sets the base-ten exponent of the final peak speed in m/s.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
sh element.sh
for n in 64 128; do
  for ab in 0.5 0.6 0.7; do
    python fault.py 2 --ab "$ab" --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
      --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
      --triangle triangle.txt --elastic-refinement 1 --out results/fault
  done
done
```

</details>

<details>
<summary>Additional input · spectral check of the shrinking length</summary>

Keep the build from the first block. Omit `--triangle` to use spectral elasticity with the same 128 fault samples per $L_b$.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python fault.py 2 --ab 0.5 --cells 128 --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
  --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
  --out results/checks
```

</details>
