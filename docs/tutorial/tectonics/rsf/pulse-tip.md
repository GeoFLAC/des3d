---
sidebar_position: 8
title: "Does the slip-law pulse follow the crack-tip solution?"
---

# Does the slip-law pulse follow the crack-tip solution?

**The pulse travels farther as $a/b$ increases in these three calculations. Its near-tip slip falls below the estimated amplitude, especially at 0.8.** The two comparisons below follow [Ampuero & Rubin (2008), Figs. 7–8 and Eqs. 45–47](https://doi.org/10.1029/2007JB005082).

## Follow each pulse in the laboratory frame

![Columns for a/b of 0.8, 0.9 and 0.95, with slip rate, accumulated slip, stress change and state in each column](./img/rsf/pulse_fields.png)

Use the [periodic interface](./nucleation.md) and the same initial draw in all columns. Each color marks the first crossing of a target peak speed. Columns cover different distances with the same horizontal scale. Read down a column at one fixed $x$. The peak of $V$ passes a point, the slip remains, and the stress changes sign relative to its earlier value.

The second and third rows subtract the local slip and stress at the first crossing of $10^{-8}$ m/s. They show $\Delta\delta/D_c$ and $\Delta\tau/(b\sigma)$. The dashed line in the last row marks $\Omega=1$. The stress reference is time-local to each run. This choice is distinct from subtracting a spatial far-field mean.

Between peak speeds of $10^{-6}$ and $10^{-2}$ m/s, the velocity maximum moves by $+0.98$, $+2.81$ and $-7.66$ in units of $L_b$. Both directions occur. This does not imply a preferred rupture direction for a given $a/b$.

## Align the pulses on their stress peaks

![Slip behind the stress maximum before and after scaling by the square root of the logarithmic velocity ratio](./img/rsf/pulse_tip.png)

For each snapshot, interpolate the **shear stress maximum** using a parabola through three grid points. Define $x'>0$ behind this tip, reversing the axis for right-moving fronts. The top row subtracts the slip at the tip from the slip at each point behind it. The lower row also divides by $\sqrt{\ln R_i}$. The dashed line is the leading near-tip prediction, extended across the window to show where it breaks down. Use targets from $10^{-5}$ m/s at 0.8 and from $10^{-6}$ m/s at 0.9 and 0.95. The figure shows decade crossings. The archive retains quarter decades.

The stress peak, the velocity peak and the [elastic stressing-rate peaks](../../../benchmarks/faults-friction/rsf/expanding-patch.md) are three distinct measurements. For the final fine-grid snapshots the stress maximum is ahead of the speed maximum by 6.54, 5.79 and 4.82 cells respectively. We use the sign of this separation to orient the profiles.

## Derive the amplitude without fitting

Let $\theta_i$ be the state just ahead of the front, and approximate the rapid local speed change by a step to $V_{\max}$. Define $R_i=V_{\max}\theta_i/D_c>1$. Under that approximation the [slip-law response](../../../benchmarks/faults-friction/rsf/reciprocal-steps.md) above steady strength is $b\sigma\ln(R_i)e^{-\delta/D_c}$. Its area gives the estimate

$$
G_c^{\rm step}\simeq b\sigma\ln R_i\int_0^\infty e^{-\delta/D_c}\,d\delta
=b\sigma D_c\ln R_i .
$$

To obtain the elastic prefactor, take a mode II crack of half-length $L$ under uniform stress drop $\Delta\tau$. The first sine mode of the [half-space operator](../../../benchmarks/faults-friction/rsf/fixed-patch.md) maps $\sqrt{1-\xi^2}$ to $T=-1$. Multiplying by $2L\Delta\tau/G'$ gives the slip producing that drop. At $x=L-x'$,

$$
\delta(x)=\frac{2\Delta\tau}{G'}\sqrt{L^2-x^2}
\simeq\frac{2\Delta\tau}{G'}\sqrt{2Lx'}
=\frac{2K_{II}}{G'}\sqrt{\frac{2x'}{\pi}} .
$$

Use $K_{II}=\Delta\tau\sqrt{\pi L}$ and $G=K_{II}^2/(2G')$. The leading elastic term outside a small weakening zone is then $\delta'\simeq4\sqrt{Gx'/(\pi G')}$. Apply this local approximation to the pulse, take $G\simeq G_c^{\rm step}$ and substitute $L_b=G'D_c/(b\sigma)$,

$$
\frac{\delta'}{D_c\sqrt{\ln R_i}}\simeq
\frac4{\sqrt\pi}\sqrt{\frac{x'}{L_b}}.
$$

This derivation requires a distance larger than the weakening zone and small relative to the slipping region. It gives no prediction of the pulse's full width. A finite pulse can lack a wide interval satisfying both conditions.

## Check amplitude and sensitivity

At $x'=0.5L_b$ and the 10 mm/s cutoff, the prediction is **1.596**. For reproducibility, sample $\theta_i$ at $0.5L_b$ ahead of the tip. Repeat at $1L_b$ to test that choice. The entries are $\delta'/(D_c\sqrt{\ln R_i})$.

| $a/b$ | 64 cells per $L_b$ | 128 cells per $L_b$ | 128, state sampled farther ahead | Fine-grid difference from prediction |
| ---: | ---: | ---: | ---: | ---: |
| 0.80 | 1.062 | 1.068 | 1.058 | −33% |
| 0.90 | 1.300 | 1.301 | 1.293 | −18% |
| 0.95 | 1.419 | 1.396 | 1.396 | −12% |

The spatial resolution and state sampling checks change the result less than the discrepancy with the asymptote at this distance. The gap could reflect the finite pulse width, a finite weakening zone or the imposed-step approximation. These checks cannot isolate a single cause or measure $G_c$ independently. See [local breakdown work](../../../theory/rsf/weakening-work.md) for the history-dependent observable.

Use the [shared run commands](./nucleation.md#vary-the-friction-parameters). In `output/front_metrics.csv` divide `slip_half_Dc` by the square root of `log_half` or `log_one`. The fields in `output/front_profiles.npz` are generated from the archived solutions, with linear spatial interpolation for off-grid slip and state.

## Does the tip approximation describe the material history?

![The global speed during local peak stress and the slip predicted from two work estimates](./img/rsf/pulse_history.png)

**a** At the 10 mm/s observation identify the material point $0.5L_b$ behind the stress peak. Read the global maximum speed when this site experienced peak stress. For $a/b=0.8$ it was only $8.4\times10^{-6}$ m/s ($0.0084$ mm/s). The front has accelerated by a factor of about 1,200 since then. The factors at 0.9 and 0.95 are about 6 and 1.9. These are ratios of global speeds, not the local velocity jump.

**b** The bars show slip computed with DES triangles and the DES friction routine. Compare them with the open circles (Eq. 47) and the diamonds (measured work). Define $g=G/(b\sigma D_c)$. The square-root solution gives $\delta'/D_c=4\sqrt{g\,x'/(\pi L_b)}$. At the chosen offset the energy required to match the amplitude would therefore be $g_{\rm req}=\pi(\delta'/D_c)^2/8$. Compare this with the step estimate $\ln R_i$ and the [actual local stress-history integral](../../../theory/rsf/weakening-work.md) through the cutoff. The diamonds substitute $W_b$ for $G$ in this expression.

| $a/b$ | Step estimate | $W_b/(b\sigma D_c)$ | $g_{\rm req}$ | Local logarithmic slope |
| ---: | ---: | ---: | ---: | ---: |
| 0.80 | 17.16 | 6.30 | 7.68 | 0.327 |
| 0.90 | 17.12 | 13.60 | 11.38 | 0.528 |
| 0.95 | 18.85 | 17.34 | 14.43 | 0.511 |

The slope is $\ln[\delta'(0.75L_b)/\delta'(0.25L_b)]/\ln 3$. A square root gives 0.5. At 0.8 even the shape differs substantially. At 0.9 and 0.95 the slope is closer, but the stress minimum is only $0.367L_b$ and $0.422L_b$ behind the tip. The measurement is close to the weakening region. The required separation of scales is weak.

Using the measured local work reduces the amplitude discrepancy at 0.8, but leaves differences of roughly 9–11% over the three runs. This substitution tests sensitivity. It cannot identify $G_c$ from $W_b$. At 0.8, refining both grids from 128 to 256 changes the normalized amplitude from 1.0678 to 1.0690, still far from 1.596. The [mesh tests](../../../benchmarks/faults-friction/rsf/numerical-accuracy.md) separate this persistent discrepancy from the discretization error.

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Export `DES` with the absolute path to the Linux 2D checkout including submodules and `3x3-C/lib3x3.a`. Run from the study directory. These runs are part of the [22-case archive](./nucleation.md#vary-the-friction-parameters). Reuse existing files. The shared `front_metrics.py` extraction needs all 22 cases. The [accuracy checks](../../../benchmarks/faults-friction/rsf/numerical-accuracy.md#reproduce-the-checks) use the additional files in `results/checks`.

<details>
<summary>Full input · slip at a/b = 0.8, 0.9 and 0.95</summary>

`fault.py` takes $a/b$ from `--ab` and reads $b=0.01$, $D_c=0.0004$ m, $\sigma=10^8$ Pa and $G'=1.156\times10^{10}$ Pa from `parameters.py`. The period is $128L_b$, with $L_b=4.624$ m. Start with zero slip, $V_0=10^{-9}$ m/s and $\theta_0=\Omega_0 D_c/V_0$. Draw $\Omega_0$ once per $L_b/64$ and repeat each value on finer grids. `--stop` sets the base-ten exponent of the final peak speed in m/s.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
sh element.sh
for n in 64 128; do
  for ab in 0.8 0.9 0.95; do
    python fault.py 2 --ab "$ab" --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
      --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
      --triangle triangle.txt --elastic-refinement 1 --out results/fault
  done
done
```

</details>

<details>
<summary>Additional input · 256-cell pulse and elastic refinement</summary>

Keep the build from the first block. The first pair doubles both grids at $a/b=0.8$. The last run refines only the elastic mesh. Compare it with the [128-sample spectral reference](../../../benchmarks/faults-friction/rsf/elastic-kernel.md#run-and-check).

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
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
