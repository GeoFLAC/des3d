---
slug: /tutorial/tectonics/rsf/lateral-stiffness
sidebar_position: 5
title: "Local slip when the mean stiffness is matched"
---

# Local slip when the mean stiffness is matched

After a threefold increase in drive speed, the single slider peaks at 1.47 times the drive speed. The DES mean peaks at 1.44, while one location reaches 1.91. Each peak is taken over its own time series.

## Problem setup

![Along-fault stiffness variation and speed envelope around a single slider prediction](./img/lateral.png)

**a** Modulus ratio in the soft band, with darker shading for softer material. The drawing shortens the horizontal dimension. The dashed sides are periodic. **b** Slip rate divided by the new drive speed $U$. Shading spans the minimum and maximum along the fault in the DES model at each load displacement. The dashed line is the slider, integrated independently (ODE).

Two periodic plane-strain strips of height $H=1.08375$ m and width $8H$ move at outer speeds $\pm U/2$. In the quarter nearest the interface on each side set

$$
G_{\rm in}(x)=0.25G_{\rm out}[1+0.6\cos(2\pi x/(8H))].
$$

The mesh samples this profile at column centers. Scale both moduli to match mean locked stiffness $4$ GPa/m. Use identical slip-law parameters $a=0.008$, $b=0.01$, $\sigma=100$ MPa and $D_c=0.4$ mm. Start from steady $V_i=10^{-9}$ m/s and increase $U$ to $3V_i$.

## Deriving the first departure from uniform slip

The DES triangle supplies the elastic matrix. Partition its degrees of freedom into interface displacements $b$ and freely equilibrating displacements $f$. With fixed outer boundaries in their moving frame, $K_{ff}u_f+K_{fb}u_b=0$. Substituting $u_f=-K_{ff}^{-1}K_{fb}u_b$ into the boundary force gives

$$
S=K_{bb}-K_{bf}K_{ff}^{-1}K_{fb},\qquad
K=S/(2\Delta x).
$$

The two mirror halves each take half the relative displacement. Dividing nodal force per unit thickness by $\Delta x$ gives traction. For the final scaled operator let $r=K\mathbf1$ and $\bar r=k_{\rm eff}$. At the speed step all sites still move at $V_i$. Thus

$$
\dot{\boldsymbol\tau}=K(U\mathbf1-\mathbf V),\qquad
\dot\tau_i(0^+)=r_i(U-V_i).
$$

The mean initial stress rate matches the slider exactly. Its spatial standard deviation is $|U-V_i|\,{\rm sd}(r)$. Since $\dot\theta_i(0^+)=0$, differentiating friction gives $\dot V_i(0^+)=V_i r_i(U-V_i)/(a\sigma)$. Local speeds diverge immediately if the row sums vary.

Symmetry of $K$ gives the exact mean equation

$$
\dot{\bar\tau}=\bar r(U-\bar V)-{\rm Cov}(r,V),
$$

where covariance uses equal node weights and division by the number of nodes. The scalar spring misses this term. At the initial instant the covariance is zero. Its initial derivative is $V_i(U-V_i){\rm Var}(r)/(a\sigma)$. The measured row-sum variation predicts a mean initial loading rate of 8.00 Pa/s with a spatial standard deviation of 2.36 Pa/s in the threefold test. These are analytical predictions from the locked stiffness.

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Use a fresh Linux study directory with `DES` pointing to the 2D source tree and `3x3-C/lib3x3.a` built.

<details>
<summary>Full input · lateral contrast at two speeds and two resolutions</summary>

`layer.py` uses $8m$ columns for $m$ rows per side, $G=8.67$ GPa before rescaling, $\nu=0.25$ and $k_{\rm eff}=4$ GPa/m. Start at zero incremental stress with $\theta_i=4\times10^5$ s. Stop at $u/D_c=10$. `--h` sets the adaptive step factor.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
sh element.sh
python layer.py --case lateral --law slip --rows 16 32 \
  --ratio 3 100 --h 0.25 --out results/layer
```

</details>

In `results/layer/*.npz` inspect `locked_Pa_m`, `peak_mean`, `peak_local` and `peak_slider`. All three speed peaks are stored as multiples of $U$. Multiply by $1000U$ with $U$ in m/s to obtain mm/s. The 16-row locked stiffness has coefficient of variation 0.295. At threefold loading the maximum mean stress discrepancy is 0.055 MPa. At 100-fold loading the local peak changes from 5.38 to 10.89 mm/s when the row count increases from 16 to 32. The latter peak remains mesh-sensitive. The bulk material in this calculation is elastic.

Compare the [uniform limit](./slider-equivalence.md).
