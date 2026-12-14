---
sidebar_position: 5
title: "Why a fixed aging patch selects a half-length of 1.3774 Lb"
---

# Why a fixed aging patch selects a half-length of 1.3774 Lb

**A spring can reproduce the acceleration at the center once its stiffness is known. The spatial problem selects that stiffness and the shape of the accelerating patch together.** This benchmark follows [Rubin & Ampuero (2005), Eqs. 13–24 and Figs. 4–5](https://doi.org/10.1029/2005JB003686).

![Two roots of the crack equations, effective stiffness and the approach of velocity and elastic stressing rate to the fixed-patch shapes](./img/fixed_patch.png)

**a** The orange zero gives the onset of positive acceleration within the assumed family. The dark zero removes the tip singularity. **b** At $a/b=0.3$, the solid line uses 128 cells per $L_b$ and circles use 64. **c–d** Colors give peak speeds in the fine-grid run. The dashed black solution is defined inside the patch. Each snapshot is centered on its own velocity peak. Only velocity is divided by its peak. Stress rate uses the same velocity scale converted to stress rate by $b\sigma/D_c$.

## From force balance to a single unknown length

Take identical elastic half-spaces in plane strain, constant compression $\sigma$, and aging evolution $\dot\theta=1-\Omega$, with $\Omega=V\theta/D_c\gg1$. Then $\dot\theta/\theta\simeq -V/D_c$. Neglect the remote stressing rate relative to local rates. Seek an even velocity profile with fixed support,

$$
V=V_p(t)f(\xi),\quad \xi=(x-x_p)/L,\quad
f(0)=1,\quad f=0\ \text{for }|\xi|\ge1,\quad
\ell=L/L_b,\quad L_b=G'D_c/(b\sigma).
$$

Inside the patch, the [mode II kernel](./elastic-kernel.md) on an infinite line gives $\dot\tau_{el}=G'V_p T/(2L)$ with $T=-|\partial_\xi|f$. Differentiate friction and divide by $b\sigma V_p/D_c$,

$$
\frac{T}{2\ell}=\frac{a}{b}\frac{D_c\dot V_p}{V_p^2}-f,
\qquad
f+\frac{T}{2\ell}=c=1+\frac{T(0)}{2\ell}.
$$

The left side depends only on space and the right side only on time. Their common value must be constant. Define the effective center stiffness $k_p=-\dot\tau_{el}(0)/V_p$. Then

$$
\frac{k_p D_c}{b\sigma}=1-c,\qquad C_1=\frac ba c,\qquad
\frac{d(1/V_p)}{dt}=-\frac{C_1}{D_c},\qquad
V_p(t)=\frac{V_p(0)}{1-C_1 V_p(0)t/D_c}.
$$

This last equation also follows from a [slider](./critical-stiffness.md) with $\dot\tau=-k_pV_p$ in the same limit. Its pole is a quasi-static extrapolation.

## How the tip condition selects the solution

`patch_limits.py` solves the paper's integral equation by a sine expansion. This is an independent discretization of the same continuum problem. Write $\xi=\cos\phi$ and expand $f=\sum_{n\ {\rm odd}} A_n\sin(n\phi)$. Odd indices enforce reflection symmetry. With the principal value taken inside the patch,

$$
T(\xi)=-\frac1\pi\,\mathrm{PV}\int_{-1}^1\frac{f'(s)}{\xi-s}\,ds
=-\sum_n n A_n\frac{\sin(n\phi)}{\sin\phi}.
$$

To see this, substitute $s=\cos\psi$. The integrals $I_n=\mathrm{PV}\int_0^\pi \cos(n\psi)/(\xi-\cos\psi)\,d\psi$ have $I_0=0$ (use $t=\tan(\psi/2)$) and $I_1=-\pi$. The cosine recurrence gives $I_{n+1}=2\xi I_n-I_{n-1}$ for $n\ge1$, hence $I_n=-\pi\sin(n\phi)/\sin\phi$.

Multiply the shape equation by $2\sin\phi\sin(m\phi)/\pi$ and integrate from zero to $\pi$. Orthogonality gives the diagonal elastic term. Expanding the product of sines into cosines gives

$$
\sum_n\left(M_{mn}-\frac{n}{2\ell}\delta_{mn}\right)A_n
=c\,\delta_{m1},\qquad
M_{mn}=\frac{2}{\pi}\left[
\frac{1}{1-(m-n)^2}-\frac{1}{1-(m+n)^2}\right].
$$

Add $\sum_n A_n\sin(n\pi/2)=1$ to solve for the coefficients and $c$ at every trial $\ell$. Near a tip $f\sim\phi\sum_n nA_n$ and $\phi\sim\sqrt{2(1-\xi)}$. The square-root term vanishes when $\sum_n nA_n=0$. Equivalently, using the normalization of Eq. 20 with lengths in $L_b$,

$$
K=\frac{2\sqrt\ell}{\pi}\int_0^1\frac{T(\xi)}{\sqrt{1-\xi^2}}\,d\xi
=-\sqrt\ell\sum_n nA_n.
$$

Here $\int_0^{\pi/2}\sin(n\phi)/\sin\phi\,d\phi=\pi/2$ for odd $n$, since the ratio expands into one plus even cosine harmonics. Only the zero of $K$ is needed.

| Odd modes | $\ell$ at $c=0$ | $\ell$ at $K=0$ | $c$ at $K=0$ | $T(0)$ at $K=0$ |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 0.578887 | 1.377373 | 0.378072 | −1.713253 |
| 64 | 0.578887 | 1.377377 | 0.378072 | −1.713259 |
| 128 | 0.578887 | 1.377377 | 0.378072 | −1.713259 |

## When is neglecting healing consistent?

At the center $d\ln\Omega/dt=\dot V_p/V_p+\dot\theta/\theta\simeq(C_1-1)V_p/D_c$. Divide by $d\ln V_p/dt=C_1V_p/D_c$ and integrate,

$$
\frac{\Omega}{\Omega_i}\simeq
\left(\frac{V_p}{V_{p,i}}\right)^{1-1/C_1}.
$$

Thus $\Omega$ grows for $a/b<c=0.378072\ldots$. At larger ratios the neglected healing term can regain importance. This consistency criterion differs from the linear stability of a uniformly sliding spring.

## Numerical check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

For the transient use the [periodic setup](../../../tutorial/tectonics/rsf/nucleation.md) with $a/b=0.3$ and initial $\Omega$ uniform on $[1,2)$, seed 2008. In the original SI calculation the low-state draw hit the speed floor. The higher-state control tests the large-$\Omega$ limit with a different initial condition. It is excluded from the common-draw comparison.

<details>
<summary>Full input · continuum reference</summary>

The independent solve uses 16, 32, 64 and 128 odd sine modes. In units of $L_b$, Brent’s method brackets the tip condition on $[1,1.6]$ and the neutral condition on $[0.4,1]$. The driver saves the 281-point scan over $[0.35,1.75]$ and the 1,001-point profile to `output/patch_limits.npz`.

```sh
python patch_limits.py
```

</details>

<details>
<summary>Full input · high-state aging at a/b = 0.3</summary>

Export `DES` with the absolute path to the Linux 2D checkout including submodules and `3x3-C/lib3x3.a`. Run from the study directory.

`fault.py` takes $a/b$ from `--ab` and reads $b=0.01$, $D_c=0.0004$ m, $\sigma=10^8$ Pa and $G'=1.156\times10^{10}$ Pa from `parameters.py`. The period is $128L_b$, with $L_b=4.624$ m. Start with zero slip, $V_0=10^{-9}$ m/s and $\theta_0=\Omega_0 D_c/V_0$. Draw $\Omega_0$ once per $L_b/64$ and repeat each value on finer grids. `--stop` sets the base-ten exponent of the final peak speed in m/s.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
sh element.sh
for n in 64 128; do
  python fault.py 1 --ab 0.3 --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
    --omega-min 1 --omega-max 2 --units-per-m 1 --stop -2 \
    --triangle triangle.txt --elastic-refinement 1 --out results/fault
done
```

</details>

At 10 mm/s the fine-grid effective stiffness is $0.59660\,b\sigma/D_c$, about 4.1% below the fixed-patch prediction $0.62193\,b\sigma/D_c$. The coarse-grid value is 0.59653 in the same units. The [stressing-rate half-length](./expanding-patch.md) is $1.339L_b$. The finite-speed profile still has tails outside the ideal patch. See the [reproduction commands](../../../tutorial/tectonics/rsf/nucleation.md#vary-the-friction-parameters) for the shared postprocessing.

## Test the slider prediction against the clock

Pick the cell at the final velocity maximum and use that same cell at both ends of the last saved interval. Its speed rises from 5.624 to 10.003 mm/s in 0.02306 s. The reciprocal-speed slope supplies a check independent of the instantaneous elastic kernel,

$$
\overline C=\frac{D_c}{t_2-t_1}\left(\frac1{V(t_1)}-\frac1{V(t_2)}\right).
$$

For the local force balance, restore healing and remote loading in the differentiated aging law. With $\kappa=k_pD_c/(b\sigma)$ this gives

$$
C(t)=\frac{D_c\dot V}{V^2}
=\frac ba\left(1-\Omega^{-1}-\kappa+
\frac{D_c\dot\tau_\infty}{b\sigma V}\right).
$$

| Model or measurement | Dimensionless acceleration |
| --- | ---: |
| Constant spring from the limiting shape, negligible healing and loading | 1.2602 |
| Local force balance at the start of the interval | 1.3566 |
| Time average from the two saved speeds | 1.3507 |
| Local force balance at the end of the interval | 1.3439 |

The measured average falls between the instantaneous estimates. The constant spring underpredicts that average by 6.7%. The spatial patch is still changing shape and stiffness. Substituting the measured stiffness into the local equation is a diagnostic of the force balance. Only the constant-spring estimate is independent of the simulated spatial fields. The archived columns are `C_interval` and `C_instant`.

## Recover the low-state initial condition

![Errors at 10 mm/s for two starting states and two loading profiles](./img/aging_limits.png)

**a** Both runs use the same seed, $128$ cells per $L_b$, $\dot\tau_\infty=0.01$ Pa/s and the first crossing of 10 mm/s. The original high-state control adds one to each random draw. Removing that shift restores the initial distribution in [Rubin & Ampuero (2005), Fig. 1](https://doi.org/10.1029/2005JB003686). **b** The separate $a/b=0.8$ experiment changes the [initial stress distribution](./expanding-patch.md). Shading marks the 2% target. The two panels have different vertical ranges.

### Why the original run stopped

The low-state run reaches a minimum speed of $2.44\times10^{-24}$ m/s during healing. The DES material routine uses a numerical minimum rate of $10^{-16}$ in its input units. An SI run would therefore evaluate a modified law. For this diagnostic, convert the **three length-dependent arguments** at the material boundary to the same new length unit. For $s$ units per metre,

$$
(V',V_0',D_c')=s(V,V_0,D_c),\quad
\frac{V'}{V_0'}=\frac{V}{V_0},\quad
\frac{V_0'\theta}{D_c'}=\frac{V_0\theta}{D_c},\quad
\frac{V'\Delta t}{D_c'}=\frac{V\Delta t}{D_c}.
$$

These ratios determine friction and state evolution. Time, state, elasticity, stress and archived SI fields are unchanged. This tests the untruncated logarithmic law. The compiled material code and the default metre convention are unchanged. A model that assigns physical meaning to the SI rate floor would be a different problem.

At $s=10^6$ the scaled rate still reaches the guard. Those attempts were excluded. At $s=10^9$ the lower limit corresponds to $10^{-25}$ m/s. The 64-cell run repeated with $s=10^{12}$ differs by less than $10^{-10}$ percent in full-field relative $L^1$ velocity at 10 mm/s. The same check with metres and nanometres in the high-state control also passes. Each scaled material call checks the trial rate and state bounds.

### Which predictions meet 2%?

| Observable | High state $[1,2)$ | Low state $[0,1)$ | Theory |
| --- | ---: | ---: | ---: |
| $\kappa$ | 0.5966 | 0.6185 | 0.6219 |
| $\overline C$ | 1.3507 | 1.2715 | 1.2602 |
| Normalized velocity shape, relative $L^1$ difference | 6.15% | 0.79% | 0% |
| Stress-rate peak half-distance in $L_b$ | 1.3388 | 1.3251 | 1.3774 |

Scalar differences use the theoretical denominator. For the shape check center the profile on the sampled velocity maximum and divide by its speed. Compare the entire period with the analytical $f$ at its predicted scale, zero outside the patch. No width or amplitude is fitted. **With the low-state draw, stiffness, acceleration and shape meet 2%.** The peak half-distance misses by 3.80%. Normalized profile area gives an independent effective half-length $L_n\sum_j(V_j/V_p)/\sum_j f_j=1.3881L_b$. This integral has much lower sensitivity to the slowly slipping tails than the edge locations of the differentiated elastic field. It does not replace the peak measurement.

Keeping the original high-state draw and continuing the quasi-static equations to a formal $10^4$ m/s gives $\overline C=1.2677$ and $\kappa=0.6198$. This demonstrates a finite-stage effect. Such speeds are outside the physical range of this quasi-static model. The original 10 mm/s high-state comparison still misses the tolerance.

See [numerical accuracy](./numerical-accuracy.md) for controls and reproduction.

<details>
<summary>Full input · low state, unit checks and high-state continuation</summary>

Use the build and both high-state archives above. `--units-per-m` rescales length arguments only in material calls. The continuation to $10^4$ m/s is a formal limit. The table uses the first crossing of 0.01 m/s.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for n in 64 128; do
  python fault.py 1 --ab 0.3 --cells "$n" --length 128 --seed 2008 --cfl 0.8 \
    --omega-min 0 --omega-max 1 --units-per-m 1e9 --tau-dot 0.01 --stop -1 \
    --triangle triangle.txt --out results/checks
  python continue_fault.py "results/fault/fe_min1_max2_aging_0.3_${n}_128_0.8_2008.npz" \
    --stop 4 --out results/checks
done
python fault.py 1 --ab 0.3 --cells 64 --omega-min 1 --omega-max 2 \
  --units-per-m 1e9 --triangle triangle.txt --stop -2 --out results/checks
python fault.py 1 --ab 0.3 --cells 64 --omega-min 0 --omega-max 1 \
  --units-per-m 1e12 --triangle triangle.txt --stop -1 --out results/checks
```

</details>
