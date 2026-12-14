---
sidebar_position: 1
title: "Aging and slip laws under reciprocal velocity steps"
---

# Aging and slip laws under reciprocal velocity steps

**The slip law gives mirror images. The aging law relaxes much faster after a decrease than after the reciprocal increase.** Compare at the same distance after each step and subtract each run's own final steady friction. At any given final speed, the two laws predict the same steady value.

## Reciprocal steps over four decades

![Relaxation after speed increases and reciprocal decreases for each law, the sum of each pair, and the largest sum at each speed ratio](./img/symmetry.png)

The top row reproduces the comparison in [Ampuero & Rubin (2008), Fig. 1](https://doi.org/10.1029/2007JB005082) using DES friction records. Choose a color in a or b and compare its solid and dashed curves across zero. Each pair starts from the same steady speed in two separate tests. The horizontal axis is $s=V_2t/D_c$, so the elapsed times differ. For aging, the largest decreases nearly overlap after a short distance even though they start at distinct values.

Panel c adds each pair **at equal $s$**. A zero sum means exact reflection. Circles mark the largest sampled sum of each aging pair. Panel d compares these maxima with the analytical curve derived below. Their growth with $R$ measures how asymmetric the aging law becomes. The largest absolute slip-law sum across all four pairs was below $2.3\times10^{-14}$. For the 100-fold pair the DES values at one characteristic distance are

| Law | $q(100,1)$ | $q(0.01,1)$ | Sum |
| --- | ---: | ---: | ---: |
| Aging | +3.622 | −0.453 | +3.169 |
| Slip | +1.694 | −1.694 | 0.000 |

## Problem setup

![A prescribed shear cell and the two relaxation curves for each law](./img/steps.png)

**a** Cell and boundary velocities. Dots mark the two element monitors. **b** Relaxation after a speed increase ($R=100$) and the reciprocal decrease ($R=0.01$). Lines are the analytical solutions $q_A$ and $q_S$ derived below. Symbols are DES output, thinned for display.

**Native 2D DES.** Two fixed plane-strain triangles fill a 1 m square. Prescribe horizontal speeds of zero at the base and $\sqrt{2}V_2$ at the top, with zero normal velocity. Under rate option 1 the total strain-rate invariant gives the constitutive speed $V_2$. Both element centers monitor the same homogeneous deformation. This distance includes elastic deformation.

Use $V_1=10^{-9}$ m/s, $a=0.008$, $b=0.010$, $D_c=400$ µm and $\mu_0=\tan 30^\circ$. Start each step from $\theta_1=D_c/V_1$ with $\sigma_{xx}=\sigma_{zz}=-100$ MPa and $\sigma_{xz}=50$ MPa. Set cohesion and dilation to zero. The setup panel highlights the 100-fold pair.

## Analytical reference

Let $R=V_2/V_1$ for a single run. The friction law is

$$
\mu=\mu_0+a\ln(V/V_1)+b\ln(V_1\theta/D_c).
$$

At steady state $\theta=D_c/V$, so $\mu_{ss,2}=\mu_0+(a-b)\ln R$. State is continuous at the step. This gives $\mu(0^+)-\mu_0=a\ln R$. Subtract the new steady value and set $s=V_2t/D_c$ to obtain

$$
q=(\mu-\mu_{ss,2})/b=\ln\Omega,\qquad \Omega=V_2\theta/D_c,\qquad \Omega(0)=R.
$$

Since $d\Omega/ds=\dot\theta$, the aging law gives $d(\Omega-1)/ds=-(\Omega-1)$. The slip law gives $dq/ds=\dot\theta/\Omega=-q$. Integrating each exponential yields

$$
q_A=\ln[1+(R-1)e^{-s}],\qquad q_S=(\ln R)e^{-s}.
$$

Here $q$ also equals $(\tau-\tau_{ss,2})/(b\sigma)$ for a frictional interface at fixed normal stress with $\tau=\sigma\mu$. The cell plot uses its friction coefficient. The cell's measured shear stress may lag the strength during elastic loading.

## Why the curves do or do not cancel

Take $R>1$ for the faster run and $1/R$ for its partner. Define $z=e^{-s}$ and $S=q(R,s)+q(1/R,s)$. For slip, $\ln(1/R)=-\ln R$ gives $S_S=0$ for every distance. For aging, add the two logarithms by multiplying their arguments,

$$
\begin{aligned}
S_A &= \ln\left[(1-z+Rz)(1-z+z/R)\right]\\
    &= \ln\left[1+\frac{(R-1)^2}{R}z(1-z)\right].
\end{aligned}
$$

For every finite $s>0$, $0<z<1$, so $S_A>0$. The increase retains more of its initial departure from steady friction. The difference vanishes just after the step and at infinite distance. Near $R=1$ it is second order in $R-1$, which explains why small steps can look symmetric.

Since $z(1-z)=1/4-(z-1/2)^2$, the largest sum occurs at the same distance for every pair,

$$
s_*=\ln 2,\qquad \delta_*=D_c\ln2,\qquad
S_{A,\max}=\ln\frac{(R+1)^2}{4R}.
$$

Here $\delta_*=0.277$ mm. At $R=100$ the predicted maximum is 3.23878 and the largest sampled sum is 3.23877. The line in panel d is this continuous solution. DES advances aging with a forward Euler step $h=V_2\Delta t/D_c$, so $\Omega_{n+1}-1=(1-h)(\Omega_n-1)$. Replacing $z$ by $(1-h)^n$ gives the discrete check used for the curves.

For either direction solve $q(s_{90})=0.1q(0)$ to find the distance over which 90% of the change has relaxed. For any single step ratio $r\ne1$,

$$
s_{90,A}=\ln\frac{r-1}{r^{0.1}-1},\qquad s_{90,S}=\ln 10 .
$$

For $r=100$ and $0.01$ the aging distances are 2.05 and 0.39 mm respectively. Both slip-law distances are 0.92 mm.

## Run and check

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

For a single test, save one of the following files as `input.cfg` in its own empty directory and run `"$DES/dynearthsol2d" input.cfg` there. Export `DES` with the absolute path to the built 2D checkout. These four files use 1,024 steps per $D_c$. The last block generates and runs the full set, including these four cases.

<details>
<summary>Full input.cfg · Aging · R = 100 (increase)</summary>

```ini
[sim]
modelname = result
max_steps = 24576
output_step_interval = 24576
is_outputting_averaged_fields = no
max_time_in_yr = 10000
output_time_interval_in_yr = 10000

[mesh]
xlength = 1
ylength = 1
zlength = 1
resolution = 1
quality_check_step_interval = 100
remeshing_option = 0

[control]
gravity = 0
fixed_dt = 3.90625
inertial_scaling = 1e5
surface_process_option = 0
use_global_velocity_scaling = true
damping_option = 1
rsf_slip_rate_projection_option = 1
has_moving_mesh = no

[ic]
weakzone_option = 0
initial_stress_option = 1
initial_stress = [-100000000.0,-100000000.0,49999999.99999999]

[bc]
vbc_x0 = 1
vbc_x1 = 1
vbc_val_x0 = 0
vbc_val_x1 = 0
vbc_y0 = 1
vbc_y1 = 1
vbc_val_y0 = 0
vbc_val_y1 = 0
vbc_z0 = 1
vbc_z1 = 4
vbc_val_z0 = 0
vbc_val_z1 = 1.4142135623730952e-07
surface_temperature = 273
mantle_temperature = 273

[mat]
rheology_type = elasto-plastic-rate-state-friction
is_plane_strain = yes
num_materials = 1
rho0 = [2700]
alpha = [0]
bulk_modulus = [19266666666.666668]
shear_modulus = [11560000000.0]
pls0 = [0]
pls1 = [0.1]
cohesion0 = [0]
cohesion1 = [0]
friction_angle0 = [30]
friction_angle1 = [30]
dilation_angle0 = [0]
dilation_angle1 = [0]
max_tension = 5.67e6
direct_a = [0.0080000000000000002]
evolution_b = [0.01]
characteristic_distance = [0.00040000000000000002]
characteristic_velocity = [1.0000000000000001e-09]
state_var_model = 1

[monitor]
enabled = yes
output_prefix = monitor
step_interval = 1
num_points = 2
points_x = [0.3333333333333333, 0.6666666666666666]
points_y = [-0.6666666666666666, -0.3333333333333333]
points_unit = m
write_header = yes
output_coord = no
output_velocity = no
output_stress = yes
output_dynamic_friction = yes
output_state_variable = yes
```

</details>

<details>
<summary>Full input.cfg · Slip · R = 100 (increase)</summary>

```ini
[sim]
modelname = result
max_steps = 24576
output_step_interval = 24576
is_outputting_averaged_fields = no
max_time_in_yr = 10000
output_time_interval_in_yr = 10000

[mesh]
xlength = 1
ylength = 1
zlength = 1
resolution = 1
quality_check_step_interval = 100
remeshing_option = 0

[control]
gravity = 0
fixed_dt = 3.90625
inertial_scaling = 1e5
surface_process_option = 0
use_global_velocity_scaling = true
damping_option = 1
rsf_slip_rate_projection_option = 1
has_moving_mesh = no

[ic]
weakzone_option = 0
initial_stress_option = 1
initial_stress = [-100000000.0,-100000000.0,49999999.99999999]

[bc]
vbc_x0 = 1
vbc_x1 = 1
vbc_val_x0 = 0
vbc_val_x1 = 0
vbc_y0 = 1
vbc_y1 = 1
vbc_val_y0 = 0
vbc_val_y1 = 0
vbc_z0 = 1
vbc_z1 = 4
vbc_val_z0 = 0
vbc_val_z1 = 1.4142135623730952e-07
surface_temperature = 273
mantle_temperature = 273

[mat]
rheology_type = elasto-plastic-rate-state-friction
is_plane_strain = yes
num_materials = 1
rho0 = [2700]
alpha = [0]
bulk_modulus = [19266666666.666668]
shear_modulus = [11560000000.0]
pls0 = [0]
pls1 = [0.1]
cohesion0 = [0]
cohesion1 = [0]
friction_angle0 = [30]
friction_angle1 = [30]
dilation_angle0 = [0]
dilation_angle1 = [0]
max_tension = 5.67e6
direct_a = [0.0080000000000000002]
evolution_b = [0.01]
characteristic_distance = [0.00040000000000000002]
characteristic_velocity = [1.0000000000000001e-09]
state_var_model = 2

[monitor]
enabled = yes
output_prefix = monitor
step_interval = 1
num_points = 2
points_x = [0.3333333333333333, 0.6666666666666666]
points_y = [-0.6666666666666666, -0.3333333333333333]
points_unit = m
write_header = yes
output_coord = no
output_velocity = no
output_stress = yes
output_dynamic_friction = yes
output_state_variable = yes
```

</details>

<details>
<summary>Full input.cfg · Aging · R = 0.01 (decrease)</summary>

```ini
[sim]
modelname = result
max_steps = 24576
output_step_interval = 24576
is_outputting_averaged_fields = no
max_time_in_yr = 10000
output_time_interval_in_yr = 10000

[mesh]
xlength = 1
ylength = 1
zlength = 1
resolution = 1
quality_check_step_interval = 100
remeshing_option = 0

[control]
gravity = 0
fixed_dt = 39062.5
inertial_scaling = 1e5
surface_process_option = 0
use_global_velocity_scaling = true
damping_option = 1
rsf_slip_rate_projection_option = 1
has_moving_mesh = no

[ic]
weakzone_option = 0
initial_stress_option = 1
initial_stress = [-100000000.0,-100000000.0,49999999.99999999]

[bc]
vbc_x0 = 1
vbc_x1 = 1
vbc_val_x0 = 0
vbc_val_x1 = 0
vbc_y0 = 1
vbc_y1 = 1
vbc_val_y0 = 0
vbc_val_y1 = 0
vbc_z0 = 1
vbc_z1 = 4
vbc_val_z0 = 0
vbc_val_z1 = 1.4142135623730953e-11
surface_temperature = 273
mantle_temperature = 273

[mat]
rheology_type = elasto-plastic-rate-state-friction
is_plane_strain = yes
num_materials = 1
rho0 = [2700]
alpha = [0]
bulk_modulus = [19266666666.666668]
shear_modulus = [11560000000.0]
pls0 = [0]
pls1 = [0.1]
cohesion0 = [0]
cohesion1 = [0]
friction_angle0 = [30]
friction_angle1 = [30]
dilation_angle0 = [0]
dilation_angle1 = [0]
max_tension = 5.67e6
direct_a = [0.0080000000000000002]
evolution_b = [0.01]
characteristic_distance = [0.00040000000000000002]
characteristic_velocity = [1.0000000000000001e-09]
state_var_model = 1

[monitor]
enabled = yes
output_prefix = monitor
step_interval = 1
num_points = 2
points_x = [0.3333333333333333, 0.6666666666666666]
points_y = [-0.6666666666666666, -0.3333333333333333]
points_unit = m
write_header = yes
output_coord = no
output_velocity = no
output_stress = yes
output_dynamic_friction = yes
output_state_variable = yes
```

</details>

<details>
<summary>Full input.cfg · Slip · R = 0.01 (decrease)</summary>

```ini
[sim]
modelname = result
max_steps = 24576
output_step_interval = 24576
is_outputting_averaged_fields = no
max_time_in_yr = 10000
output_time_interval_in_yr = 10000

[mesh]
xlength = 1
ylength = 1
zlength = 1
resolution = 1
quality_check_step_interval = 100
remeshing_option = 0

[control]
gravity = 0
fixed_dt = 39062.5
inertial_scaling = 1e5
surface_process_option = 0
use_global_velocity_scaling = true
damping_option = 1
rsf_slip_rate_projection_option = 1
has_moving_mesh = no

[ic]
weakzone_option = 0
initial_stress_option = 1
initial_stress = [-100000000.0,-100000000.0,49999999.99999999]

[bc]
vbc_x0 = 1
vbc_x1 = 1
vbc_val_x0 = 0
vbc_val_x1 = 0
vbc_y0 = 1
vbc_y1 = 1
vbc_val_y0 = 0
vbc_val_y1 = 0
vbc_z0 = 1
vbc_z1 = 4
vbc_val_z0 = 0
vbc_val_z1 = 1.4142135623730953e-11
surface_temperature = 273
mantle_temperature = 273

[mat]
rheology_type = elasto-plastic-rate-state-friction
is_plane_strain = yes
num_materials = 1
rho0 = [2700]
alpha = [0]
bulk_modulus = [19266666666.666668]
shear_modulus = [11560000000.0]
pls0 = [0]
pls1 = [0.1]
cohesion0 = [0]
cohesion1 = [0]
friction_angle0 = [30]
friction_angle1 = [30]
dilation_angle0 = [0]
dilation_angle1 = [0]
max_tension = 5.67e6
direct_a = [0.0080000000000000002]
evolution_b = [0.01]
characteristic_distance = [0.00040000000000000002]
characteristic_velocity = [1.0000000000000001e-09]
state_var_model = 2

[monitor]
enabled = yes
output_prefix = monitor
step_interval = 1
num_points = 2
points_x = [0.3333333333333333, 0.6666666666666666]
points_y = [-0.6666666666666666, -0.3333333333333333]
points_unit = m
write_header = yes
output_coord = no
output_velocity = no
output_stress = yes
output_dynamic_friction = yes
output_state_variable = yes
```

</details>

<details>
<summary>Full sweep input · 36 cells including the steady controls</summary>

Use a fresh study directory with the `benchmarks/simple_shear_rsf` templates in `$DES`. The driver writes `results/cell/{law}_{R}_{N}/input.cfg` for each law, ratio $R=10^d$ and resolution $N$. The two $R=1$ runs per law are steady controls. Each file sets $24N$ steps, $\Delta t=D_c/(RV_1N)$ and top speed $\sqrt{2}RV_1$.

```sh
set -eu
: "${DES:?Export DES with the absolute path to the built 2D source tree}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p results
python cell.py "$DES" --out results/cell --resolution 512 1024 \
  --decades -4 -3 -2 -1 0 1 2 3 4 > results/cells.csv
```

</details>

Read `dynamic_friction` and `state_variable` in the two monitor files. The first record precedes the step, so use the right limit above at zero. At $R=100$, halving the step reduces the maximum aging error in $q$ from 0.00257 to 0.00128. The slip error is below $2\times10^{-14}$.

The cancellation assumes prescribed, constant post-step speed. See [load-point control](../../../tutorial/tectonics/rsf/drive-vs-slip.md), the [work integral](../../../theory/rsf/weakening-work.md) and the [spatial profiles during nucleation](../../../tutorial/tectonics/rsf/nucleation.md#slip-rate-accumulated-slip-and-state).
