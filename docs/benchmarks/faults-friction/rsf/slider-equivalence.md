---
sidebar_position: 3
title: "When elastic layers reduce to one spring"
---

# When elastic layers reduce to one spring

An elastic layer can concentrate deformation close to the fault while its mean traction follows the same curve as a single spring. The direct comparison must give both models the same drive history and solve for interface slip in both.

## Problem setup

![Two symmetrically driven strips with an inner soft layer and overlapping stress histories](./img/equivalent.png)

**a** The thick line marks the fault between two strips. The drawing shortens the horizontal dimension. Dashed sides are periodic. **b** Mean shear stress from two DES strip models and an independently integrated slider (ODE). All three have the same locked stiffness. Circles are thinned for display.

**DES elements with an external interface.** Two plane-strain strips each have height $H=1.08375$ m and periodic length $8H$. The outer edges translate at $\pm U/2$. The interface slips with zero increment in normal traction, and the DES friction routine updates its state. A 16-row mesh on each side uses two P1 triangles per square. Compare uniform strips, strips with an inner quarter four times softer than the rest, and an independent spring slider.

Hold $\sigma=100$ MPa, $a=0.008$, $b=0.01$, $D_c=0.4$ mm and slip-law friction fixed. Increase $U$ from steady $10^{-9}$ to $10^{-7}$ m/s. Match the locked stiffness at 4 GPa/m in all three cases. This requires rescaling the moduli when the structure changes.

## Deriving the equivalent stiffness

Uniform loading and state along the fault admit a solution independent of horizontal position. Shear equilibrium then gives $\partial\tau/\partial z=0$. Each layer carries the same traction increment, giving $\Delta\gamma_i=\Delta\tau/G_i$. The elastic displacement is the sum over **both** sides of the fault.

$$
u-\delta=\sum_i h_i\Delta\gamma_i=\Delta\tau\sum_i h_i/G_i,
\qquad k_{\rm eff}=\left(\sum_i h_i/G_i\right)^{-1}.
$$

Differentiation gives $\dot\tau=k_{\rm eff}(U-V)$. The homogeneous case gives $G/(2H)$. With $G=8.67$ GPa, this equals $8k_c$ for $k_c=(b-a)\sigma/D_c$. The complete nonlinear traction and slip histories follow the [same slider equations](../../../tutorial/tectonics/rsf/drive-vs-slip.md) as long as uniformity persists.

The displacement fraction across the soft part is its compliance fraction. With $G_{\rm in}=G_{\rm out}/4$,

$$
f_{\rm in}=\frac{(H/4)/G_{\rm in}}{(H/4)/G_{\rm in}+(3H/4)/G_{\rm out}}=\frac47 .
$$

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Export `DES` with the absolute path to the Linux 2D source tree with submodules and `3x3-C/lib3x3.a`. Run in a fresh study directory.

<details>
<summary>Full input · uniform and layered strips with the reference slider</summary>

`layer.py` uses $8m$ columns for $m$ rows per side, $G=8.67$ GPa before rescaling, $\nu=0.25$ and $k_{\rm eff}=4$ GPa/m. Start at zero incremental stress with $\theta_i=4\times10^5$ s. Stop at $u/D_c=10$. `--h` sets the adaptive step factor.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
sh element.sh
python layer.py --case uniform layered --law slip --rows 16 \
  --ratio 100 --h 0.25 --out results/layer
```

Read the two locked tests in Python.

```python
import numpy as np

for case in ("uniform", "layered"):
    with np.load(f"results/layer/{case}_slip_100_16_0.25.npz") as data:
        gamma = data["gamma"]
        fraction = gamma[:len(gamma)//4].sum() / gamma.sum()
        print(case, data["stress_error_MPa"], fraction)
```

</details>

The NPZ files store `stress_error_MPa` and the locked shear field `gamma`. For the full suite, `compare.py` computes `shear_fraction` from that field and writes it to `output/layer_summary.csv`. At matched load displacement, maximum absolute stress differences from the independent DOP853 slider were 0.0000125 MPa and 0.0000512 MPa. The separate locked test gave 25% and 57.1% of displacement in the inner quarter. A single effective stiffness does not uniquely determine that partition. See [lateral variation](../../../tutorial/tectonics/rsf/lateral-stiffness.md) for the first loss of uniformity.
