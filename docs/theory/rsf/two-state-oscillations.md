---
sidebar_position: 2
slug: /theory/two-state-oscillations
sidebar_label: Two-state oscillations
title: "Period doubling with two state variables"
---

# Period doubling with two state variables

A single block can alternate between deep and shallow stress minima. Spatial heterogeneity is one possible explanation for a complex record, but two state variables alone can produce this pattern.

## Problem setup

![Massless slider and the last twelve normalized minima for each stiffness ratio](../img/rsf/ruina7.png)

**a** Slider with two state variables. **b** Last 12 stress minima of each run through $u/d_1=1000$, measured from the initial stress.

**Independent theory example.** This calculation integrates [Ruina (1983), Eq. 19 and Fig. 7](https://doi.org/10.1029/JB088iB12p10359) in Python. It uses no DES state routine or mesh. The original figure omits exact stiffnesses and the size of the perturbation. We use the ratios from [Gu et al. (1984), Figs. 13–14](https://doi.org/10.1016/0022-5096%2884%2990007-3), and apply case J's 18% increase in drive speed to all four stiffnesses.

## Deriving the neutral stiffness

Let $V_i$ be the initial steady speed, $p=\ln(V/V_i)$ and $w_j$ the change in each friction contribution divided by $a$. Normalize stress by $a\sigma$ and distances by $d_1$. With $x=u/d_1$, $s=\delta/d_1$, $D_j=d_j/d_1$, $\beta_j=b_j/a$ and $K=kd_1/(a\sigma)$,

$$
T=K(x-s)=p+\sum_j w_j,\qquad
\frac{dw_j}{ds}=-\frac{w_j+\beta_j p}{D_j}.
$$

All changes start at zero. For the finite step $R=U/V_i$, take $z=x+s$ so that $dx/dz=R/(R+e^p)$ and $ds/dz=e^p/(R+e^p)$. These remain bounded during rapid acceleration.

For infinitesimal departures from steady sliding, use time $V_i t/d_1$. A mode $e^{\lambda V_i t/d_1}$ satisfies $(1+\lambda D_j)w_j=-\beta_j p$ and $\lambda T=-Kp$. Substitution gives

$$
K=-\lambda\left(1-\sum_j\frac{\beta_j}{1+\lambda D_j}\right).
$$

Setting $\lambda=i\omega$ and separating imaginary and real parts gives

$$
1=\sum_j\frac{\beta_j}{1+\omega^2 D_j^2},\qquad
K_c=\sum_j\frac{\beta_j\omega^2D_j}{1+\omega^2D_j^2}.
$$

With $\beta=(1,0.84)$ and $D=(1,1/0.048)$, $K_c=0.080276$, equivalent to 0.876 using the mean distance. Removing the second state yields $K_c=\beta_1-1$ when $\beta_1>1$. Linearization locates neutral stability. Period doubling requires the nonlinear equations.

## Run and interpret

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. This example needs Python, NumPy and SciPy.

From the study directory run this independent example without building the DES library.

<details>
<summary>Full Python input · Fig. 7, tolerance test and four perturbations</summary>

Start from zero displacement, zero stress change and zero departures of both state terms from their initial steady values. `integrate` uses DOP853 in $z=(u+\delta)/d_1$ with maximum step 1, absolute tolerance `0.01 * tol` and relative tolerance `tol`. Stop at $u/d_1=1000$ or $V/U=10^6$. For an increase, the first $V=U$ event is a maximum. Every second event starting at index 1 is a minimum.

```python
from ruina import critical, integrate

params = ([1.0, 0.84], [1.0, 1/0.048])  # B_i/A, d_i/d1
print(critical(*params))
for fraction in (0.995, 0.90, 0.86, 0.852):
    sol = integrate(params, fraction, ratio=1.18, end=1000.0, tol=1e-10)
    fine = integrate(params, fraction, ratio=1.18, end=1000.0, tol=1e-12)
    z = sol.t[sol.t <= fine.t[-1]]
    print(fraction, abs(sol.sol(z)[1] - fine.sol(z)[1]).max())
    print(sol.y_events[2][1::2, 1][-12:])

for ratio in (1.05, 1.10, 1/1.10, 1/1.18):
    trial = integrate(params, 0.852, ratio, end=1000.0, tol=1e-10)
    print(ratio, trial.y[0, -1], trial.t_events[1])
```

</details>

At 0.90 the minima approach −1.174. At 0.86 they alternate between −1.723 and −1.153. At 0.852 the sequence is irregular over the sampled interval. A 10% perturbation there reaches the speed cutoff near $x=193$, whereas the 18% run remains bounded through $x=1000$. The small oscillation at 0.995 does not show the same growth as the first published trace. These are qualitative comparisons. A finite irregular record alone cannot establish chaos.
