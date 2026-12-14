---
sidebar_position: 6
title: "Expanding and migrating nucleation zones"
---

# Expanding and migrating nucleation zones

A single slider records one velocity. A spatial model can distinguish a widening fast region from one that moves away from its starting point. This example tests the qualitative contrast in [Ampuero & Rubin (2008), Figs. 3 and 7](https://doi.org/10.1029/2007JB005082).

## Problem setup

![A periodic fault and the extent of fast slip at five matched peak speeds](./img/rsf/fronts.png)

**a** Periodic fault with a random initial state $\Omega_0(x)$. **b** Region slipping at 10% of the peak speed or faster, labeled with its length $W_{0.1}$.

Use a periodic mode II interface of length $128L_b$ between elastic half-spaces. Condensed DES triangles supply the elastic response. An external quasi-static driver and the DES material routine advance the fault. Set $G'=11.56$ GPa, $\sigma=100$ MPa, $a=0.008$, $b=0.010$, $D_c=0.4$ mm and $L_b=G'D_c/(b\sigma)=4.624$ m.

Start with uniform $V_0=10^{-9}$ m/s and draw $\Omega_0=V_0\theta_0/D_c$ uniformly between zero and one on a grid of spacing $L_b/64$ using seed 2008. Repeat each sample twice at resolution $L_b/128$. Use the same draw for both laws. The random field is a controlled substitute for the unreported original draw. It also differs in sampling interval from the paper's 0.1 m grid.

## Slip rate, accumulated slip and state

![Five matched peak speeds for aging on the left and slip on the right. Rows show slip rate, added slip and the state ratio.](./img/rsf/profiles.png)

Read **down each column** at the same position along the fault. Then compare the two columns at the same color. Each color marks the first crossing of a target peak speed from $10^{-6}$ to $10^{-2}$ m/s. The two laws reach these stages at different times. All panels use the same spatial window. The bars above retain only the part of each speed profile at or above 10% of its peak.

**a–b · Slip rate.** For aging the fast region spreads on both sides and stays fast inside, a crack-like pattern. For slip the fast region narrows and moves right, a pulse-like pattern. At $x/L_b=44$ the speed at the last stage is 35.4% of the peak for aging and 0.022% for slip. The lines are DES results. The open circles show the final [spectral reference](../../../benchmarks/faults-friction/rsf/elastic-kernel.md).

**c–d · Added slip.** The reference time $t_0$ is the first crossing of $10^{-8}$ m/s, earlier than the first color shown. At each point,

$$
\Delta\delta(x,t)/D_c=\frac{1}{D_c}\int_{t_0}^t V(x,t')\,dt'.
$$

The largest added slip grows from $9.26D_c$ to $37.01D_c$ across the displayed aging profiles and from $3.86D_c$ to $5.02D_c$ for slip. The inset in d magnifies the same slip profiles over $42\le x/L_b\le47$. The shared vertical scale shows how a narrow high-speed pulse can pass a point with relatively little additional slip.

**e–f · Departure from steady state.** The dashed line marks $\Omega=1$. For aging the two large peaks in $\Omega$ move apart. For slip the strongest peak stays close to the advancing edge. At any instant the friction excess over steady friction at the **local** speed is $(\mu-\mu_{ss}(V))/b=\ln\Omega$. This gives a direct connection to the [reciprocal velocity steps](../../../benchmarks/faults-friction/rsf/reciprocal-steps.md).

## Deriving the evolution equations

The [elastic half-space solution](../../../benchmarks/faults-friction/rsf/elastic-kernel.md) gives a restoring operator $\mathcal K$ with Fourier multiplier $G'|\xi|/2$ and zero mean mode. For $\dot\tau_\infty=0.01$ Pa/s, the differentiated friction law at fixed compression $\sigma$ must balance the elastic stressing rate.

$$
\sigma\left(a\frac{\dot V}{V}+b\frac{\dot\theta}{\theta}\right)
=\dot\tau_\infty-\mathcal K V.
$$

Let $\Omega=V\theta/D_c$. Since $\dot\theta/\theta=(V/D_c)(\dot\theta/\Omega)$, substitution gives

$$
\frac{\dot V}{V}=\frac{\dot\tau_\infty-\mathcal K V}{a\sigma}
+\frac{bV}{aD_c}
\begin{cases}
1-\Omega^{-1} & \text{aging},\\
\ln\Omega & \text{slip}.
\end{cases}
$$

Near $\Omega=1$ both terms in braces reduce to $\Omega-1$ at first order. Far above steady state the aging term approaches one and the slip term grows logarithmically. This local difference changes the feedback on acceleration. The nonlocal operator and initial conditions determine the evolving shape. The equation alone does not require a pulse.

To see why a prescribed step and a moving front differ, differentiate $q=\ln\Omega$ at a fixed location. Use $ds=V\,dt/D_c$ for the local increment of normalized slip. Then

$$
\frac{dq}{ds}=\frac{d\ln V}{ds}+\frac{\dot\theta}{\Omega}
=\frac{d\ln V}{ds}+
\begin{cases}
e^{-q}-1 & \text{aging},\\
-q & \text{slip}.
\end{cases}
$$

The first term vanishes after an imposed step at constant speed. At a moving front, acceleration continually changes the local reference speed. Mirror symmetry of the slip law for reciprocal steps therefore does not imply mirror symmetry of the spatial profiles.

## Run and measure

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Export `DES` with the absolute path to the Linux 2D source tree with submodules and `3x3-C/lib3x3.a`. Run from the study directory.

<details>
<summary>Full input · paired 128-cell runs at a/b = 0.8</summary>

`fault.py` takes $a/b$ from `--ab` and reads $b=0.01$, $D_c=0.0004$ m, $\sigma=10^8$ Pa and $G'=1.156\times10^{10}$ Pa from `parameters.py`. The period is $128L_b$, with $L_b=4.624$ m. Start with zero slip, $V_0=10^{-9}$ m/s and $\theta_0=\Omega_0 D_c/V_0$. Draw $\Omega_0$ once per $L_b/64$ and repeat each value on finer grids. `--stop` sets the base-ten exponent of the final peak speed in m/s. Law 1 is aging and law 2 is slip. Each run saves 25 first crossings at quarter-decade intervals from $10^{-8}$ to $10^{-2}$ m/s.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
sh element.sh
for law in 1 2; do
  python fault.py "$law" --ab 0.8 --cells 128 --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
    --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
    --triangle triangle.txt --elastic-refinement 1 --out results/fault
done
```

</details>

At each target use the first saved state crossing that peak speed, independently for each law. The rows are **not equally spaced in time**. For threshold $f$ define total active length by a spatial integral and its grid approximation,

$$
W_f=\int_0^L \mathbf{1}_{V(x)\ge f V_{\max}}\,dx
\simeq \Delta x\sum_j \mathbf{1}_{V_j\ge fV_{\max}} .
$$

| Peak speed | Aging $W_{0.1}$ | Slip $W_{0.1}$ |
| --- | ---: | ---: |
| 0.001 mm/s | 21.17 m | 13.80 m |
| 10 mm/s | 40.97 m | 2.71 m |

The aging region grows in both directions. The slip region narrows and moves right. Changing the seed can reverse that direction. The final ordering persists at 5% and 20%. The lengths count all fast cells. Compare these widths with the [half-length measured from stress-rate peaks](../../../benchmarks/faults-friction/rsf/expanding-patch.md). Slower material behind the front can keep slipping.

These are quasi-static interface solutions. They do not establish dynamic rupture, a universal law-to-shape correspondence, or spontaneous localization in a finite-thickness DES plastic layer. See [weakening work](../../../theory/rsf/weakening-work.md) for the energy diagnostic.

## Vary the friction parameters

For aging, compare the [fixed-patch limit](../../../benchmarks/faults-friction/rsf/fixed-patch.md) with the [expanding patch](../../../benchmarks/faults-friction/rsf/expanding-patch.md). For slip, first examine [when the velocity peak starts to move](./slip-acceleration.md), then [align the profiles on the stress maximum](./pulse-tip.md).

These four pages use the same 22 DES runs at two resolutions. Keep `triangle.txt`, `des_rsf.so` and the two $a/b=0.8$ files from [the paired test](#run-and-measure). The next block completes the archive, including the [high-state control](../../../benchmarks/faults-friction/rsf/fixed-patch.md#numerical-check). Skip cases already present.

<details>
<summary>Full sweep input · 20 additional DES runs and extraction for all 22</summary>

Run after the pair above. The first loop adds both coarse-grid cases at $a/b=0.8$. The second adds nine cases per resolution. Only aging at $a/b=0.3$ uses the high-state draw $[1,2)$. With all 22 files already available, use just the last command.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for law in 1 2; do
  python fault.py "$law" --ab 0.8 --cells 64 --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
    --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
    --triangle triangle.txt --elastic-refinement 1 --out results/fault
done
for n in 64 128; do
  python fault.py 1 --ab 0.3 --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
    --omega-min 1 --omega-max 2 --units-per-m 1 --stop -2 \
    --triangle triangle.txt --elastic-refinement 1 --out results/fault
  for ab in 0.5 0.7 0.9; do
    python fault.py 1 --ab "$ab" --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
      --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
      --triangle triangle.txt --elastic-refinement 1 --out results/fault
  done
  for ab in 0.5 0.6 0.7 0.9 0.95; do
    python fault.py 2 --ab "$ab" --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
      --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
      --triangle triangle.txt --elastic-refinement 1 --out results/fault
  done
done
python front_metrics.py --folder results/fault --out output
```

</details>

The script writes `output/front_metrics.csv` and `output/front_profiles.npz`. The table lists 17 snapshots of each run. `target` is the requested peak speed and `vmax` the first computed speed at or above it, both in m/s. Lengths are in units of $L_b$ and stiffness in units of $b\sigma/D_c$. Blank entries mark diagnostics that do not apply to a run.
