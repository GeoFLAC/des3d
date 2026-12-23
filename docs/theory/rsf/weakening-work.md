---
sidebar_position: 3
slug: /theory/weakening-work
sidebar_label: Weakening and breakdown work
title: "Work above steady strength and local breakdown work"
---

# Work above steady strength and local breakdown work

What does the area under a weakening curve measure? A controlled velocity step supplies a fixed reference strength. During nucleation each location experiences its own speed history and stress minimum.

## Problem setup

![Definition of breakdown work and its medians at two observation cutoffs for both laws](../img/rsf/work.png)

**a** Sketch of the breakdown work at one site. The shaded area lies above the minimum stress $\tau_m$, between the slip at the peak and at the minimum. **b** Medians at two cutoffs on the periodic fault. Whiskers span the middle 50% of sampled sites and are about as small as the symbols for the slip law.

This page compares two experiments. Both use $b=0.01$, $a/b=0.8$, $D_c=0.4$ mm and a compressive reference stress of 100 MPa. The [velocity step](../../benchmarks/faults-friction/rsf/reciprocal-steps.md) uses a prescribed cell. The [nucleation test](../../benchmarks/faults-friction/rsf/nucleation.md) uses a periodic interface and DES elastic elements.

## Deriving the step integral

Take a speed increase $R=V_2/V_1>1$ from steady sliding. With $s=V_2t/D_c$ and $q=(\mu-\mu_{ss,2})/b$, integrating the excess strength along the prescribed rate history gives

$$
G_{\rm step}=b\sigma D_c\int_0^\infty q(s)\,ds .
$$

The slip law has $q=(\ln R)e^{-s}$, so $G_{\rm step,S}=b\sigma D_c\ln R$. For aging, $q=\ln[1+(R-1)e^{-s}]$. The substitution $y=(R-1)e^{-s}$ converts this integral to the dilogarithm.

$$
\frac{G_{\rm step,A}}{b\sigma D_c}
=\int_0^{R-1}\frac{\ln(1+y)}{y}\,dy
=-{\rm Li}_2(1-R).
$$

For large $R$ the interval $1\ll y\le R-1$ contributes $\int(\ln y)/y\,dy$, giving leading growth $\tfrac12(\ln R)^2$. At $R=100$ the DES integrals through $24D_c$ give 4.875 and 1.842 kJ/m² for aging and slip. The analytical limits are 4.877 and 1.842 kJ/m². These use $\sigma\Delta\mu$, not the measured cell shear stress.

## Deriving the finite-window diagnostic

Select the local traction peak at slip $\delta_p$ and the subsequent minimum $\tau_m$ at $\delta_m$ through the cutoff. Subtracting the rectangle under that minimum gives

$$
W_b=\int_{\delta_p}^{\delta_m}\tau\,d\delta-\tau_m(\delta_m-\delta_p)
\simeq\sum_{j=p}^{m-1}\left[\frac{\tau_{j+1}+\tau_j}{2}-\tau_m\right]
(\delta_{j+1}-\delta_j).
$$

A constant traction offset cancels. The implementation resets the sum on a new peak and updates the stored work on each new minimum. For a linear weakening slope $b\sigma/D_c$, a peak-to-residual drop $\Delta\tau_{pr}$ implies weakening distance $D_c\Delta\tau_{pr}/(b\sigma)$. The triangular area then becomes $D_c(\Delta\tau_{pr})^2/(2b\sigma)$, the approximation in [Ampuero & Rubin (2008), Eq. 28](https://doi.org/10.1029/2007JB005082).

For an ideal mode II crack of half-length $L$ with uniform stress drop $\Delta\tau$, the classical intensity $K_{II}=\Delta\tau\sqrt{\pi L}$ gives $G=K_{II}^2/(2G')$. Equating this to the triangle gives $L=(L_b/\pi)(\Delta\tau_{pr}/\Delta\tau)^2$, where $L_b=G'D_c/(b\sigma)$. This requires a near-tip weakening law and an independently justified crack geometry. The calculation below does not test that energy balance.

## The large-speed aging limit

For a slowly evolving background state, let $R=V/V_{\rm bg}$ and assume the initial state is of order $D_c/V_{\rm bg}$. During a rapid near-tip speed increase the peak retains this initial state. In the interior take $\ln\Omega$ to be small relative to $\ln R$. The state contribution then drops by approximately $b\sigma\ln R$ from peak to residual, while the stress drop from the background is approximately $(b-a)\sigma\ln R$ because the direct effect adds $a\sigma\ln R$. Substitution into the crack balance gives the asymptote of Eq. 32,

$$
L_\infty=\frac{L_b}{\pi}\left(\frac{b}{b-a}\right)^2 .
$$

At $a/b=0.8$ this predicts a **half-length** of 36.80 m. The total length of cells moving above 10% of peak speed is a different observable. The [expanding-patch benchmark](../../benchmarks/faults-friction/rsf/expanding-patch.md) compares this prediction with the spacing of the stressing-rate peaks. The [slip-law pulse test](../../benchmarks/faults-friction/rsf/pulse-tip.md) compares the corresponding slip-law integral with a crack-tip profile.

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Use a fresh Linux study directory. Export `DES` with the absolute path to the 2D checkout including submodules and `3x3-C/lib3x3.a`.

<details>
<summary>Full input · prescribed-step work at R = 100</summary>

The driver generates both complete `input.cfg` files. To run one by hand, copy the corresponding $R=100$ file from [reciprocal steps](../../benchmarks/faults-friction/rsf/reciprocal-steps.md#run-and-check). Read `Gstep_J_m2` and `exact_J_m2` from standard output.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python cell.py "$DES" --out results/cell --decades 2 --resolution 1024
```

</details>

<details>
<summary>Full input · periodic fault and work at both cutoffs</summary>

`fault.py` takes $a/b$ from `--ab` and reads $b=0.01$, $D_c=0.0004$ m, $\sigma=10^8$ Pa and $G'=1.156\times10^{10}$ Pa from `parameters.py`. The period is $128L_b$, with $L_b=4.624$ m. Start with zero slip, $V_0=10^{-9}$ m/s and $\theta_0=\Omega_0 D_c/V_0$. Draw $\Omega_0$ once per $L_b/64$ and repeat each value on finer grids. `--stop` sets the base-ten exponent of the final peak speed in m/s.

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

With the two archives in place, run only this Python calculation to recover the medians.

```python
import numpy as np

for law in ("aging", "slip"):
    with np.load(f"results/fault/fe_{law}_0.8_128_128_0.8_2008.npz") as data:
        during, drop, work = data["work"]
        sites = (during[-1] >= 1e-5) & (during[-1] < 1e-4)
        for i in (-5, -1):
            print(law, data["target"][i], sites.sum(),
                  np.median(work[i, sites]) / 1000)  # kJ/m²
```

</details>

Use the saved `work` array. For seed 2008, select sites whose local peak occurred while the domain maximum speed was between $10^{-5}$ inclusive and $10^{-4}$ m/s exclusive. Use the same final selection at both cutoffs. At 1 and 10 mm/s, respectively, the medians are 25.98 and 30.07 kJ/m² for aging (201 sites), and 2.84 and 3.14 kJ/m² for slip (23 sites). Sites are spatially correlated. Neither these finite-window estimates nor the prescribed-step integrals establish the dynamic fracture energy $G_c$.
