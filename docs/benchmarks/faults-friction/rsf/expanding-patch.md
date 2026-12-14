---
sidebar_position: 6
title: "How long is an expanding aging-law patch?"
---

# How long is an expanding aging-law patch?

**At $a/b=0.8$ the midpoint state is about 7% above its large-speed estimate while the patch has reached only 58% of its predicted half-length.** The state can approach its estimate well before the length does. This comparison follows [Ampuero & Rubin (2008), Fig. 4, Eqs. 28–38 and Appendix A](https://doi.org/10.1029/2007JB005082).

![Elastic stressing-rate peaks define the two edges. The lower panels compare measured half-length and midpoint state with large-speed predictions.](./img/expansion.png)

**a** Elastic stressing rate. Dashed lines mark its two peaks, a distance $2L$ apart. **b** Slip rate at the same time. The shaded part, of length $W_{0.1}$, moves at 10% of the peak speed or faster. **c–d** Half-length and midpoint state at successive peak speeds.

## Two length measurements on the same snapshot

Use the [periodic mode II setup](../../../tutorial/tectonics/rsf/nucleation.md), aging law, $L_b=4.624$ m, remote stress rate 0.01 Pa/s and initial $\Omega$ drawn uniformly on $[0,1)$ with seed 2008. The top panels show the same fine-grid snapshot at a peak speed of 10 mm/s.

1. Apply the stored [elastic kernel](./elastic-kernel.md) to the velocity. It returns $\dot\tau_{el}/(b\sigma)$ in inverse seconds. Uniform loading has no effect on the peak positions.
2. Unwrap the period about the velocity maximum. Find the highest positive stressing rate on either side. Refine each grid maximum by fitting a parabola through the point and its two neighbors. For samples $y_-,y_0,y_+$, the vertex offset in cells is $(y_--y_+)/[2(y_--2y_0+y_+)]$.
3. Set $L=(x_R-x_L)/2$ and $x_m=(x_R+x_L)/2$. Interpolate $V$ and $\theta$ separately at $x_m$ and form $\Omega_m=V_m\theta_m/D_c$. This measurement requires a single identifiable pair of edges.

In panel a, $2L=42.37$ m. In panel b, counting all points with $V\ge0.1V_{\max}$ gives $W_{0.1}=40.97$ m. The apparent proximity depends on threshold. The midpoint lies well behind the velocity peak and $V_m/V_{\max}=0.390$. Using $\Omega$ at the velocity maximum instead would give about 213 instead of 1.56.

The lower panels use $V_{\max}$ as a common progress variable. Solid curves use 128 cells per $L_b$, open circles use 64, and dashed lines give the asymptotes. The paper includes additional initial loads. Here we compare the random-state family only and plot $\Omega_m$ on a linear scale.

## From state to effective stiffness

Suppose the interior is close to a trajectory with constant $\Omega$. Then $\dot V/V=-\dot\theta/\theta$. The aging law and the time derivative of friction imply

$$
\frac{D_c\dot V}{V^2}=1-\Omega^{-1}\equiv C_\Omega,\qquad
\dot\tau=\sigma(a-b)\frac{\dot V}{V},\qquad
k_*=-\frac{\dot\tau}{V}=\frac{\sigma(b-a)}{D_c}C_\Omega .
$$

In particular $k_*/k_c=C_\Omega$, where $k_c$ is the [critical spring stiffness](./critical-stiffness.md). That gives a local slider interpretation. The spatial model supplies the effective stiffness.

## Why expansion matters

Write $S>0$ for the stress drop relative to a slowly changing background, and $P$ for the peak-to-residual drop. [Balancing energy](../../../theory/rsf/weakening-work.md) in the uniform-drop approximation gives

$$
\frac{\pi L S^2}{2G'}\simeq\frac{D_c P^2}{2b\sigma},
\qquad L=\frac{L_b}{\pi}\left(\frac{P}{S}\right)^2.
$$

For fixed background speed $V_{\rm bg}$, state ahead $\theta_i$ and interior $\Omega$, the friction law gives

$$
S=\sigma\left[(b-a)\ln(V/V_{\rm bg})-b\ln\Omega\right],
\qquad P=b\sigma\left[\ln(V\theta_i/D_c)-\ln\Omega\right].
$$

Eliminate $\ln V$. Then $P=A S+B$, with $A=b/(b-a)$ and constant stress offset $B$. Setting $\beta=B/A$ yields $L=L_\infty(1+\beta/S)^2$ with $L_\infty=L_b/[\pi(1-a/b)^2]$.

At the center of the corresponding elastic crack $\delta=2LS/G'$. Differentiate both factors, keeping the change in length. With $\dot S\simeq-\dot\tau$ and negligible drift of the patch center,

$$
V_m=\frac{2\dot S}{G'}\left(L+S\frac{dL}{dS}\right),\qquad
L+S\frac{dL}{dS}=L_\infty\left[1-(\beta/S)^2\right].
$$

The first-order term cancels. Thus to first order $k_*\simeq G'/(2L_\infty)$ even while $L$ changes. Equating the two expressions for stiffness gives

$$
C_\Omega\simeq\frac{\pi}{2}(1-a/b),\qquad
\Omega_*\simeq\frac{1}{1-\pi(1-a/b)/2}.
$$

For nearly constant $C_\Omega$, $d(1/V)/dt=-C_\Omega/D_c$ gives the extrapolated remaining time $D_c/(C_\Omega V)$. The approximation requires a positive denominator and a near-constant interior state. It breaks down for the [high-state fixed patch](./fixed-patch.md).

## Finite-speed comparison

| $a/b$ | $L/L_b$ at 10 mm/s | $L_\infty/L_b$ | $\Omega_m$ | $\Omega_*$ |
| ---: | ---: | ---: | ---: | ---: |
| 0.50 | 1.487 | 1.273 | 4.817 | 4.660 |
| 0.70 | 2.627 | 3.537 | 2.015 | 1.891 |
| 0.80 | 4.581 | 7.958 | 1.561 | 1.458 |
| 0.90 | 15.591 | 31.831 | 1.235 | 1.186 |

At 0.5 the predicted length even falls below the fixed-patch scale. At 0.9 the predicted full length occupies about half the periodic domain. Both limits call for caution. These finite-speed snapshots cannot establish convergence to an infinite-domain asymptote.

Use the [shared run commands](../../../tutorial/tectonics/rsf/nucleation.md#vary-the-friction-parameters). The reported fine-grid fields are `L_Lb` and `omega_center` in `output/front_metrics.csv`. At 0.8 the coarse-grid values are 4.584 and 1.561. A [slip-law pulse](../../../tutorial/tectonics/rsf/pulse-tip.md) requires a different edge diagnostic.

## Separate the loading history from the mesh error

For the random run at $a/b=0.8$, replacing DES elasticity by the exact periodic elastic symbol changes $L/L_b$ from 4.5813 to 4.5828. The 42% difference from $L_\infty$ persists. A formal continuation to $10^4$ m/s gives $5.028L_b$ and $\Omega_m=1.559$. The evolution is nonmonotone. Increasing the cutoff alone does not recover the large-speed length.

For the smooth-load family in [Rubin & Ampuero (2005), Figs. 2 and 8](https://doi.org/10.1029/2005JB003686), set uniform $\theta_0=D_c/V_0$ and prescribe an initial velocity maximum $V_0$ at the center. The paper specifies the peak, outer value and length scale. We interpolate in log speed with a raised cosine. For distance $r$ from the center,

$$
R=2L_b/(1-a/b),\qquad
\log_{10}(V/V_0)=-\tfrac14[1-\cos(\pi\min(r/R,1))].
$$

This makes $\Omega=1$ at the center and $10^{-1/2}$ beyond $R$. First change the initial fields alone. Then reduce the loading to the value for the paper's triangles. All measurements below use 128 cells per $L_b$.

| Initial fields | Loading (Pa/s) | Peak rate (m/s) | $L/L_b$ | $\Omega_m$ | Error in $1-1/\Omega_m$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random state | 0.01 | 0.01 | 4.581 | 1.561 | +14.36% |
| Smooth peak | 0.01 | 0.01 | 6.642 | 1.448 | −1.50% |
| Smooth peak | 0.001 | 0.01 | 6.188 | 1.4585 | +0.07% |
| Smooth peak | 0.001 | 0.1 | 6.364 | 1.457 | −0.13% |

The final row matches the paper's Fig. 8 observation speed. Its length still falls 20% short of $7.958L_b$. The smooth peak brings both $\Omega_m$ and the paper's $C_\Omega$ within 2% at 10 mm/s. This is a different initial-value problem. The result supports the first-order stiffness cancellation above, with no comparable guarantee for the length. See [the paired tests](./fixed-patch.md#recover-the-low-state-initial-condition) and [reproduction commands](./numerical-accuracy.md).

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Export `DES` with the absolute path to the Linux 2D checkout including submodules and `3x3-C/lib3x3.a`. Run from the study directory. These runs are part of the [22-case archive](../../../tutorial/tectonics/rsf/nucleation.md#vary-the-friction-parameters). Reuse existing files. The shared `front_metrics.py` extraction needs all 22 cases. The [accuracy checks](./numerical-accuracy.md#reproduce-the-checks) use the additional files in `results/checks`.

<details>
<summary>Full input · aging at a/b = 0.5, 0.7, 0.8 and 0.9</summary>

`fault.py` takes $a/b$ from `--ab` and reads $b=0.01$, $D_c=0.0004$ m, $\sigma=10^8$ Pa and $G'=1.156\times10^{10}$ Pa from `parameters.py`. The period is $128L_b$, with $L_b=4.624$ m. Start with zero slip, $V_0=10^{-9}$ m/s and $\theta_0=\Omega_0 D_c/V_0$. Draw $\Omega_0$ once per $L_b/64$ and repeat each value on finer grids. `--stop` sets the base-ten exponent of the final peak speed in m/s.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
sh element.sh
for n in 64 128; do
  for ab in 0.5 0.7 0.8 0.9; do
    python fault.py 1 --ab "$ab" --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
      --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
      --triangle triangle.txt --elastic-refinement 1 --out results/fault
  done
done
```

</details>

<details>
<summary>Additional input · smooth initial peak and two loading rates</summary>

Keep the build from the first block. `--peaked` sets the initial velocity and uniform state from the cosine profile above. There is no random draw. Save through 0.1 m/s to include both observation speeds.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for n in 64 128; do
  for rate in 0.01 0.001; do
    python fault.py 1 --ab 0.8 --cells "$n" --length 128 --cfl 0.8 \
      --peaked --tau-dot "$rate" --units-per-m 1 --stop -1 \
      --triangle triangle.txt --elastic-refinement 1 --out results/checks
  done
done
```

</details>
