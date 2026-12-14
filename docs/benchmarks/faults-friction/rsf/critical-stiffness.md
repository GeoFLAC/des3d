---
sidebar_position: 2
title: "Critical stiffness of a spring slider"
---

# Critical stiffness of a spring slider

A softer spring unloads more slowly as the block accelerates. At the critical stiffness a small disturbance oscillates without linear damping.

## Problem setup

![Single-state slider with DES material responses and independent integration at five stiffnesses](./img/ruina5.png)

**a** Slider pulled at speed $U$ through a spring of stiffness $k$. **b** Shear stress after the drive step, offset vertically by stiffness. The solid curves use the DES friction routine. Open circles show an independent integration of the same slider equations (ODE). Gray lines mark the initial stress and the bar gives the stress scale $a\sigma$. Crosses mark $V/U=10^6$, where the calculation stops.

[Ruina (1983), Fig. 5](https://doi.org/10.1029/JB088iB12p10359) uses a massless slider with $b=2a$ and the slip law. Increase the drive from steady $0.7V_0$ to $V_0$. Use constant normal stress and vary only $k$.

## Deriving the stability boundary

Linearize about steady sliding at constant speed $U$. Define $v=\Delta V/U$, $w=U\Delta\theta/D_c$ and dimensionless time $s=Ut/D_c$. Then $\Omega=V\theta/D_c\simeq1+v+w$. Both $1-\Omega$ and $-\Omega\ln\Omega$ have first-order term $-(v+w)$. Consequently

$$
w'=-v-w,\qquad av'+bw'=-Kv,\qquad K=kD_c/\sigma.
$$

The second equation follows by differentiating the friction law at fixed normal stress and using $\dot\tau=k(U-V)$. Insert a mode $e^{\lambda s}$, eliminate $w=-v/(1+\lambda)$, and multiply by $1+\lambda$.

$$
a\lambda^2+(K+a-b)\lambda+K=0.
$$

For $a,K>0$, the sign of the middle coefficient determines decay or growth. A positive threshold exists for $b>a$. At zero damping,

$$
k_c=(b-a)\sigma/D_c,\quad \omega_c^2=(b-a)/a,\quad
\Delta u=2\pi D_c\sqrt{a/(b-a)} .
$$

The last expression is a distance per cycle. Divide by $U$ for time. With $b=2a$ a 0.1% control step gives $6.28319D_c$. The finite step is larger and needs the [nonlinear equations](../../../tutorial/tectonics/rsf/drive-vs-slip.md).

## Small-step stress history

For a small drive step from $U(1-\epsilon)$ to $U$, define $T=(\tau-\tau_{ss}(U))/\sigma$. Continuity gives $v(0)=-\epsilon$, $w(0)=\epsilon$ to first order, so $T_0=(b-a)\epsilon$ and $T'_0=K\epsilon$. Since $T=av+bw$, it obeys the same second-order equation. Define $\eta=(K+a-b)/(2a)$ and $\omega^2=K/a-\eta^2$. For $\omega^2>0$ the solution is

$$
T(s)=e^{-\eta s}\left[T_0\cos(\omega s)+
\frac{T'_0+\eta T_0}{\omega}\sin(\omega s)\right].
$$

For a repeated root, replace $\sin(\omega s)/\omega$ by $s$. For real distinct roots, use hyperbolic functions with $\sqrt{-\omega^2}$. Panel b uses initial stress as its reference, so the linear prediction on that scale is $(T-T_0)/a$.

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

On Linux, export `DES` with the absolute path to the source tree including submodules. Run from the study directory.

<details>
<summary>Full input · Fig. 5 only, including the small-step check</summary>

The paper's $0.7V_0$ is the **initial** speed, called `V0` in `parameters.py` ($10^{-9}$ m/s). The drive ratio is $1/0.7$. Use slip friction, $a=0.005$, $b=0.01$, $D_c=0.4$ mm and $\sigma=100$ MPa. Start at steady state with zero stress increment and zero slip. Stop at $u/D_c=40$ or $V/U=10^6$. `des_check` tests $h=0.02$ and $0.01$. The final trial prints successive maximum locations for the small-step period check.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
python - <<'PY'
from ruina import integrate, des_check

params = ([2.0], [1.0])  # B/A, d/d1
for fraction in (10.0, 2.0, 1.0, 1/1.2, 0.2):
    ref = integrate(params, fraction, ratio=1/0.7, end=40.0, tol=1e-10)
    errors, curve = des_check(fraction, 1/0.7, 40.0, ref)
    print(fraction, ref.y[0, -1], errors)

small = integrate(params, 1.0, ratio=1.001, end=40.0, tol=1e-10)
print(small.y_events[2][::2, 0])
PY
```

</details>

<details>
<summary>Full archive input · Figs. 5 and 7 with controls</summary>

Use this alternative to save the curves and CSV instead of printing just the Fig. 5 checks. Fig. 7 uses [two independent state variables](../../../theory/rsf/two-state-oscillations.md).

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh build.sh
python ruina.py
```

</details>

After the archive run, select figure 5 in `output/ruina_cases.csv`. Ratios 10 and 2 relax, 1 maintains oscillations, and $1/1.2$ and $1/5$ reach $V/U=10^6$ after about $9.75D_c$ and $3.00D_c$. The fourth stiffness label is faint in the scanned original and is read as $1/1.2$. The endpoint depends on the cutoff. No dynamic stress drop is predicted.

The mean interval between minima at $k=k_c$ is approximately $6.46D_c$ from the scanned figure and $6.50D_c$ from the coupled solution. Against DOP853, the maximum stress error divided by $a\sigma$ is below 0.000289 at matched $(u+\delta)/D_c$. This comparison checks the local material update and coupling. No mesh is involved.
