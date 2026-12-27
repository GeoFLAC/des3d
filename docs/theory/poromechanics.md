---
slug: /theory/poromechanics
sidebar_position: 6
---

# Poromechanics

DES3D can couple the flow of one pore fluid with deformation of the solid
skeleton. Pore pressure changes the effective stress and therefore the
strength, and deformation changes the pore pressure. Optional extensions
cover partly saturated ground, groundwater heat transport, thermal
pressurization, evolving porosity and permeability, and an immobile matrix
reservoir. Fluid and heat transport use explicit substeps. The mechanical
solver can use ordinary explicit stepping, GVS or PT relaxation; local
pressure/content conversions do not introduce a global implicit flow solve.
Saturated and partly saturated flow, groundwater heat transport, thermal
pressurization and anisotropic permeability are in DynEarthSol master.
Evolving porosity and permeability, matrix storage and finite-density water
are not yet merged; their sections give the keys of DynEarthSol [3774df0](https://github.com/GeoFLAC/DynEarthSol/tree/3774df00ba1708a4f70a836d2073f845653aac64),
which master does not accept.

Hydraulics is enabled with `control.has_hydraulic_diffusion = yes`.

## Conventions

Stress and strain are positive in tension, as elsewhere in DES3D. Pore
pressure $p$ is positive in compression, so suction is $-p$. The vertical
coordinate $z$ points up, and gravity acts in $-z$. The volumetric strain is
$\varepsilon_v$ and the mean stress $\sigma_m$.

## Governing equations

### Effective stress

The skeleton responds to the effective stress
([Biot, 1941](https://doi.org/10.1063/1.1712886)):

$$
\boldsymbol\sigma' = \boldsymbol\sigma + \alpha\,p\,\mathbf I,
$$

where $\boldsymbol\sigma$ is the total stress and $\alpha$ the Biot–Willis
coefficient ([Biot and Willis, 1957](https://doi.org/10.1115/1.4011606)).
The drained modulus $K_d$ is `mat.bulk_modulus`. Supply
`mat.bulk_modulus_s` to derive $\alpha = 1-K_d/K_s$, or supply
`mat.biot_coeff` to derive $1/K_s = (1-\alpha)/K_d$. When both are
supplied, they must satisfy the same relation. Omitting both selects
incompressible grains with $\alpha=1$ in porous material.

The plastic yield and friction laws use a separate pressure coefficient
`mat.failure_pressure_coeff`, which defaults to 1. Pore pressure shifts
the mean stress used for failure. The saved total stress balances the
external loads.

### Fluid content

The fluid content is the linear excess fluid volume per unit bulk volume
([Rice and Cleary, 1976](https://doi.org/10.1029/RG014i002p00227))

$$
\zeta = \alpha\,\varepsilon_v + \frac{p}{M} - \beta\,(T - T_0),
\qquad
\frac1M = \frac{\phi}{K_f} + \frac{\alpha-\phi}{K_s},
$$

with reference porosity $\phi$ (initialized by `ic.porosity_by_mattype`), fluid bulk modulus $K_f$
(`mat.fluid_bulk_modulus`) and Biot modulus $M$. The thermal term applies
only with thermal pressurization (below). A porous material requires
$0<\phi\le\alpha\le1$. Nonporous material can occupy elements of the same
mesh and contributes zero hydraulic storage, flux and pressure coupling.

### Darcy flow

The Darcy flux is

$$
\mathbf q = -\frac{k_r}{\mu}\,\mathbf k\,
\left(\nabla p + \rho_f\, g\,\mathbf e_z\right),
$$

where $\mu$ is the fluid viscosity (`mat.fluid_visc`), $\rho_f$ the
reference fluid density (`mat.fluid_rho0`) and $k_r$ the relative
permeability ($k_r=1$ when saturated). The permeability tensor is the
scalar intrinsic permeability (`mat.hydraulic_perm`, m²) times a
dimensionless symmetric positive-definite tensor, isotropic by default.
`mat.permeability_factor_tensor = [xx,yy,zz,xy,xz,yz]` gives it in model
coordinates; `mat.ti_permeability_ratios = [in-plane, axial]` gives a
transversely isotropic tensor about `mat.ti_axis`. In 2D its x–z part is used
([Material anisotropy](../user-guide/model-setup/anisotropy.md)). Fluid mass balance closes the system:

$$
\frac{\partial \zeta}{\partial t} + \nabla\cdot\mathbf q = Q,
$$

where $Q$ is a volumetric source from wells or point sources.

### Weight of the saturated rock

For the default hydraulic model, gravity uses the mixture density

$$
\rho = (1-\phi)\,\rho_s + \phi\, S\,\rho_f ,
$$

with the temperature-dependent solid density $\rho_s$ and saturation $S$
($S=1$ when saturated). The same density loads a wet Winkler foundation.
The reference solid density is `mat.rho0`. Without hydraulics, gravity uses
the solid density alone.

This gravity density must be distinguished from inertial mass. With
`control.is_quasi_static = yes`, ordinary explicit mechanics and GVS use
fictitious masses set by [mass scaling](./solution-scheme/massscaling.md).
The default hydraulic model's unscaled mass and wave estimates use the
saturated mixture ($S=1$), even when gravity uses a lower saturation. The
finite-density model below has a separate inventory-based weight.

## Coupling in time

Each physical step advances mechanics once and pressure over the same
interval. Which quantity drives the pressure depends on the mechanical
solver.

**Strain-driven form (default content model).** With ordinary explicit
mechanics or GVS and pressure feedback enabled, pressure advances first
from the strain rate projected from the current velocity:

$$
\frac1M\,\dot p = -\alpha\,\dot\varepsilon_v - \nabla\cdot\mathbf q + Q .
$$

The stress and nodal forces then use the new pressure. Unscaled physical
inertia also uses this ordering. The sealed elastic limit gives the
undrained longitudinal wave; relative-fluid inertia is not integrated as a
separate momentum equation.

**Fixed-stress form (PT mechanics).** Mechanics first reaches equilibrium for
the step. In elastic materials, the pressure source is computed from the
accepted change in mean total stress. Storage uses the fixed-stress form
([Kim et al., 2011](https://doi.org/10.1016/j.cma.2010.12.022)):

$$
S_\sigma\,\Delta p = -\frac{\alpha}{K_b}\,\Delta\sigma_m
- \Delta t\,(\nabla\cdot\mathbf q - Q),
\qquad
S_\sigma = \frac1M + \frac{\alpha^2}{K_b}.
$$

$K_b = K$ in 3D. In 2D, $\sigma_m$ is the in-plane mean stress and
$K_b = K + G/3$. The pressure change enters the effective stress in the next
mechanical update. Saving it in checkpoints makes restarts exact. Because
mechanics sees the pressure one step late, the coupling error is first
order in $\Delta t$.

For viscous and plastic materials, the source uses the accepted projected
volumetric strain. For saturated isothermal flow at fixed properties this gives

$$
S_\sigma(p_{n+1}-p_n) = -\alpha\Delta\varepsilon_v
+ \frac{\alpha^2}{K_b}(p_n-p_{n-1})
- \Delta t\,(\nabla\cdot\mathbf q-Q).
$$

The lagged pressure term accounts for the pending fixed-stress buffer. The
[sealed column](../benchmarks/poromechanics/material-strength/plastic-content.md)
checks the pressure recurrence and water budget.

`control.has_poroelastic_pressure_feedback = no` removes the mechanical
source term and uses the reduced fixed-stress storage $S_\sigma$ for either
inertia setting. Pressure still diffuses and acts on the effective stress.

### Pressure sampled by a plastic return

The fixed-stress mechanical return samples $p_n$, while a completed saved
frame pairs its stress with $p_{n+1}$. For a saturated Mohr–Coulomb material,
let $N=(1+\sin\phi)/(1-\sin\phi)$ and $q_c=2c\sqrt N$. The admissible
slack at the sampled pressure and the saved-frame diagnostic obey

$$
f_n=\sigma_{\min}+\alpha p_n-N(\sigma_{\max}+\alpha p_n)+q_c,
$$

$$
f_{\rm saved}=f_n-(N-1)\alpha(p_{n+1}-p_n).
$$

A negative saved-frame slack during a pressure rise can therefore measure
coupling lag. In the recorded pressure-driven slope, doubling 404 to 808
steps reduces the minimum in-plane saved-pressure slack from −205.617 to
−102.843 Pa; using the sampled pressure gives −0.000744 and −0.000226 Pa.
This timing check does not replace the three-principal material return
checks. Hydraulic subcycling does not remove the mechanical lag.

The [Bishop cell](../benchmarks/poromechanics/unsaturated-flow/bishop-cell.md)
checks the rate equation and stabilization with partial saturation.

### Hydraulic substeps

Pressure diffusion often needs smaller steps than mechanics. Within each
physical step DES3D advances pressure in explicit substeps. Their size is
set by the assembled lumped storage and conductance. A long physical step,
including `control.fixed_dt`, can therefore contain many stable transport
substeps. This does not make an oversized mechanical step stable or remove
the coupling lag. Mechanics,
porosity and other histories advance once per physical step. Scheduled
flux and source amounts use their exact schedule integrals; prescribed
pressures are imposed at substep endpoints.

With the automatic time step, the hydraulic diffusion limit also caps the
mechanical step. `control.hydraulic_dt_multiplier` (an integer, default 1)
lets one mechanical step span that many diffusion limits, so that the
pressure is advanced in several substeps per step. Values above 1 require
hydraulic diffusion and `control.fixed_dt = 0`. Check the coupling during
rapid transients by lowering the multiplier.

## Boundary and initial conditions

Each face has a hydraulic type, `bc.hbc_x0` to `bc.hbc_z1` (y faces in 3D
only):

| Type | Condition |
| --- | --- |
| `0` | No normal flow (default) |
| `1` | Hold the initial nodal pressure |
| `2` | Prescribed pore pressure (Pa) |
| `3` | Prescribed outward Darcy flux (m/s) |

For the `x0` face, `bc.hbc_val_x0` gives the value at ratio 1. Multiply this
value by the piecewise-linear table `bc.hbc_period_x0_time_in_yr` and
`bc.hbc_period_x0_ratio`, with `bc.num_hbc_period_x0` entries. Each face uses
its own suffix and table. A repeated time makes a step, with the ratio held
outside the table. The default ratio is 1. Pressure uses the substep end,
and flux uses the exact substep average. A negative flux supplies fluid.
Prescribed-pressure faces must have agreeing pressure histories at their
shared nodes.

`ic.pore_pressure_option` sets the initial pressure:

| Value | Initial pressure |
| --- | --- |
| `0` (default) | Hydrostatic, $p = \rho_f g\,(z_h - z)$, with the zero-pressure elevation $z_h$ set by `ic.hydrostatic_head`. `ic.undrained_uniaxial_load` (Pa, compressive) adds, at nodes off the pressure boundaries, the uniform undrained pressure that this load gives a laterally confined column of the reference material; a top traction applies the load to the solid. `ic.excess_pore_pressure` is a legacy alias. |
| `1` | Linear in $x$ between the pressures prescribed on the x0 and x1 faces |
| `2` | Uniform, `ic.pore_pressure_value` |

Above the water table the hydrostatic pressure is negative (suction).

## Wells and point sources

The `[fluid_source]` section defines wells and point sources. Positive rates
add fluid and negative rates remove it. Rates are m³/s in 3D and m²/s per
unit out-of-plane length in 2D.

**Wells** are vertical screens configured by `num_wells`, `well_x`,
`well_y` (3D), `well_screen_bottom`, `well_screen_top`, and `well_rate`.
The rate is spread uniformly over the screen and integrated against the
element shape functions. `well_period_ratio` at `well_period_time_in_yr`
multiplies every well rate. Each hydraulic substep uses the exact time
average of this shared period table.

**Point sources** are enabled by a positive `num_points`. Each point takes
a constant signed rate or a signed total amount over its own time window.
Screen segments and points move with the material. Keep each source list in
the same order when restarting from a checkpoint.

## Partly saturated flow

Setting `mat.pore_saturation_option` to a nonzero value per material enables
Richards flow ([Richards, 1931](https://doi.org/10.1063/1.1745010)) with
the gas phase at zero gauge pressure. With suction $s=\max(-p,0)$, effective
saturation $S_e$ and residual saturation $S_r$
(`mat.pore_saturation_residual`), the saturation is
$S = S_r + (1-S_r)\,S_e$:

| `pore_saturation_option` | $S_e$ | $k_r$ |
| --- | --- | --- |
| `0` | 1 (saturated) | 1 |
| `1` van Genuchten–Mualem | $\left[1+(a s)^n\right]^{-m}$, $m=1-1/n$ | $S_e^{1/2}\left[1-\left(1-S_e^{1/m}\right)^m\right]^2$ |
| `2` Brooks–Corey–Burdine | $(a s)^{-n}$ for $a s>1$, else 1 | $S_e^{3+2/n}$ |
| `3` Gardner | $e^{-a s}$ | $S_e$ |

Here $a$ is `mat.pore_saturation_alpha` (1/Pa; an $a$ per metre of
pressure head converts as $a/(\rho_f g)$) and $n$ is
`mat.pore_saturation_n`
([van Genuchten, 1980](https://doi.org/10.2136/sssaj1980.03615995004400050002x);
[Mualem, 1976](https://doi.org/10.1029/WR012i003p00513)). For Brooks–Corey,
$1/a$ is the air-entry pressure and $n$ the pore-size index. Gardner uses
one $a$ for both $S_e$ and $k_r$. An element with several materials takes
the harmonic mean of $k\,k_r$ over that of $k$ at each node, so its materials
pass water in series, and the element $k_r$ is the mean of its nodal values.

The pressure-dependent nodal content is $\phi S(p)+s p$, where $s$ is
$1/M$ in the strain-driven form or $S_\sigma$ in the fixed-stress form. The
experimental `mat.pore_saturation_storage_option = 1` keeps the fluid part
$\phi_0/K_f$ of $1/M$ only in the water, so the content becomes
$(\alpha-\phi_0)p/K_s+\phi S+\phi_0 S p/K_f$ plus the fixed-stress terms; it
requires $(\alpha-\phi)/K_s+\phi S_r/K_f>0$ and shortens the explicit step by
the ratio of that storage to the saturated one.
Mechanical source increments are assembled separately. DES3D updates this
content explicitly and inverts it for pressure node by node. Its positive
capacity gives one local root. Effective stress uses Bishop's form with $\chi = S_e$
([Lu et al., 2010](https://doi.org/10.1029/2009WR008646)):

$$
\boldsymbol\sigma' = \boldsymbol\sigma + \alpha\,S_e(p)\,p\,\mathbf I .
$$

Suction therefore adds apparent cohesion to a partly saturated slope.
$S_e p$ is the equivalent pore pressure ([Coussy, 2004](https://doi.org/10.1002/0470092718)),
with $\chi = S_e$ as its current law.

The stress takes $\alpha\,d(S_e p) = \alpha\,(S_e + p\,dS_e/dp)\,dp$,
while the water content takes $\alpha\,S_e\,d\varepsilon_v$. The two
coupling coefficients differ by $\alpha\,p\,dS_e/dp$, so the coupled system
has no stored-energy potential. This is the form of
Lewis and Schrefler (1998) with $\chi = S_e$, and a wetting
and drying cycle under load need not return the work put in. For the same
reason the remesh correction of the pressure holds the strain, so the
Bishop-weighted dilatation keeps its remapped value and the corrected
content rises with pressure.
`dppressure` remains the raw $p_{old}-p_{new}$. Each element evaluates its
own Bishop increment $S_e(p_{old})p_{old}-S_e(p_{new})p_{new}$ with its own
saturation law, averaging the nodal products over the element. This differs
from multiplying an averaged saturation by an averaged pressure. Matching
fixed-stress terms use the same element law. Elements
saturated at both states keep the saturated arithmetic.
With physical inertia (`control.is_quasi_static = no`) the nodal mass carries
the pore water at the element saturation, rebuilt after each pressure update,
and the wave-speed step uses the residual-saturation density with the
saturated undrained modulus, which bounds the speed at every saturation.
Partly saturated flow cannot yet be combined with evolving porosity or
permeability, thermal pressurization, fluid heat advection or matrix exchange.

## Evolving porosity and permeability

:::note Not yet merged
This extension is not yet merged into DynEarthSol master. The keys below are
those of DynEarthSol [3774df0](https://github.com/GeoFLAC/DynEarthSol/tree/3774df00ba1708a4f70a836d2073f845653aac64); master stops at them.
:::

With `mat.porosity_model = 1`, porosity follows the deformation through an
element history, the pore strain $\varepsilon_\phi$. Each step adds

$$
\Delta\varepsilon_\phi = \Delta\varepsilon_v + \frac{\Delta p}{K_s}
- \alpha_s\,\Delta T-\Delta h,
\qquad
\phi = \alpha - (\alpha - \phi_0)\,e^{-\varepsilon_\phi},
$$

where $\alpha_s$ is the solid thermal expansivity (`mat.alpha`, used only
with thermal pressurization), $\phi_0$ the material porosity and $\Delta h$
recovery of previously accepted plastic pore dilation (zero unless pore
healing is enabled). A step that
would leave $0<\phi\le\alpha$ stops the run with a diagnostic.

`mat.permeability_model` lets permeability follow porosity:

| Value | Permeability |
| --- | --- |
| `0` (default) | Fixed, $k = k_0$ |
| `1` Kozeny–Carman | $k = k_0\,\left(\dfrac{\phi}{\phi_0}\right)^3\left(\dfrac{1-\phi_0}{1-\phi}\right)^2$ |
| `2` power law | $k = k_0\,(\phi/\phi_0)^n$, $n$ = `mat.permeability_exponent` |

([Costa, 2006](https://doi.org/10.1029/2005GL025134);
[Yang et al., 2021](https://doi.org/10.1029/2021JB021787)).

### Recovery of accepted plastic opening

Recovery uses signed plastic volume, including the out-of-plane stress in
plane strain. Reversible pressure and thermal increments are excluded from
the elastic stress change:

$$
\Delta\varepsilon_v^p=\Delta\varepsilon_v
-\frac{\operatorname{tr}_3\Delta\boldsymbol\sigma_{\rm elastic}}{3K}.
$$

For remaining recoverable opening $\eta\ge0$, each accepted interval uses

$$
\Delta h=\eta_n(1-e^{-\Delta t/\tau}),\qquad
\eta_{n+1}=\max(0,\eta_n-\Delta h+\Delta\varepsilon_v^p).
$$

Closure precedes the new plastic increment; compaction reduces opening and
is not itself healed. Elastic dilation does not enter $\eta$. With
`mat.pore_healing_time` $=\tau_0>0$,

$$
\tau(T)=\tau_0(T/T_0)
\exp\!\left[\frac{E_a}{R}(T^{-1}-T_0^{-1})\right],
$$

where `mat.pore_healing_temperature` is $T_0$ in K,
`mat.pore_healing_energy` is $E_a$ in J/mol and $R=8.3144$ J/(mol K).
Mixed elements average recovery rates by marker count. Frozen pressure,
strain and temperature give expelled pore volume
$\delta\phi_c=(\alpha-\phi_n)(e^{\Delta h}-1)$; its negative increment
enters the hydraulic source. Changing permeability alone would omit it.

During a drained hold starting at the accepted state $(\eta_*,\phi_*)$,

$$
\eta(s)=\eta_*e^{-s/\tau},\qquad
\phi(s)=\alpha-(\alpha-\phi_*)e^{\eta_*[1-e^{-s/\tau}]}.
$$

Together with the chosen permeability law, this is the independent hold
reference in `check_recovery.py`. The recorded 2D/3D controls use finite
grain stiffness, signed dilation/compaction, elastic holds, restart,
changed timestep and remeshing. PT trials freeze recovery; acceptance
commits it once. Checkpoints require its history when enabling recovery.
The qualification covers this property law and tangent Biot coupling;
finite-density recovery energy and retentive remapping are outside it.

## Matrix storage

:::note Not yet merged
This extension is not yet merged into DynEarthSol master. The keys below are
those of DynEarthSol [3774df0](https://github.com/GeoFLAC/DynEarthSol/tree/3774df00ba1708a4f70a836d2073f845653aac64); master stops at them.
:::

`mat.matrix_storage` (1/Pa per bulk volume) and `mat.matrix_exchange`
(1/(Pa s)) add an immobile reservoir to each element, as in a double-porosity
medium ([Warren and Root, 1963](https://doi.org/10.2118/426-PA)). The
reservoir exchanges fluid with the mobile pressure at the rate
$q = c_x\,(p - p_m)$. It starts at the mobile pressure, and the volume it
gains is removed from the flow exactly. Its pressure is saved as
`matrix pressure`.

## Heat transport and thermal pressurization

### Advection by groundwater

With `control.has_darcy_heat_advection = yes`, temperature is carried by
the Darcy flux:

$$
C\,\dot T + \rho_f c_f\,\mathbf q\cdot\nabla T = \nabla\cdot(\lambda\nabla T) + r,
\qquad
C = (1-\phi)\rho_s c_s + \phi\,\rho_f c_f,
$$

with fluid heat capacity $c_f$ (`mat.fluid_heat_capacity`). Saturated
hydraulic models use $C$ in every heat update, also without heat advection,
and weight radiogenic heat by the solid fraction $1-\phi$. With
`control.has_darcy_thermal_buoyancy = yes`, the fluid density in Darcy
gravity varies with temperature (Boussinesq), $\rho_f[1-\alpha_f(T-T_0)]$,
with $\alpha_f$ = `mat.fluid_alpha` and $T_0$ = `bc.surface_temperature`.
This drives free convection; without the switch the fluid density does not
depend on temperature. Heat diffusion also
runs in explicit substeps within each physical step. Thermal boundary types
`bc.tbc_x0` to `bc.tbc_z1` select insulated (0) or prescribed-temperature (1)
faces, with values in `bc.tbc_val_*` (K).

### Thermal pressurization

With `control.has_thermal_pressurization = yes`, heating expands both the
solid and the pore fluid
([McTigue, 1986](https://doi.org/10.1029/JB091iB09p09533);
[Rice, 2006](https://doi.org/10.1029/2005JB004006)). The solid adds a
thermal stress $-K\alpha_s\Delta T$ to each normal component, and the fluid
content gains the term $-\beta(T-T_0)$ with

$$
\beta = \phi\,\alpha_f + (\alpha - \phi)\,\alpha_s .
$$

In a sealed or poorly drained region, heating therefore raises pore
pressure and lowers effective stress. It requires hydraulic and thermal
diffusion and an elastic bulk response.

## Remeshing

After a remesh, nodal pressure is interpolated onto the new mesh like other
nodal fields. For saturated material with fixed properties, DES3D then
adjusts the pressure on free nodes by a common offset, so the total linear
Biot content $\int\zeta\,dV$ is the same before and after the remesh.
Prescribed-pressure nodes keep their values; domain changes and boundary
reservoir reactions are accounted for separately. This is a global
constraint, not conservation element by element. Partly saturated material
and evolving porosity in the default model are interpolated without this
adjustment. The optional inventory model has its own remap, below.

## Finite-density water and sensible heat

:::note Not yet merged
This extension is not yet merged into DynEarthSol master. The keys below are
those of DynEarthSol [3774df0](https://github.com/GeoFLAC/DynEarthSol/tree/3774df00ba1708a4f70a836d2073f845653aac64); master stops at them.
:::

`control.hydraulic_content_model = 1` selects a saturated inventory model.
It requires pressure feedback, `mat.porosity_model = 1`, an elastic bulk
response and `control.is_quasi_static = yes`; ordinary explicit mechanics,
GVS and PT are available, but unscaled physical inertia is excluded.
Partial saturation, matrix exchange, surface processes and material phase conversion
are outside this mode. All solid materials must share one fluid law.

Constant compressibility and expansivity give

$$
\rho_f(p,T)=\rho_{f0}\exp[p/K_f-\alpha_f(T-T_0)],
\qquad M_f=V\rho_f\phi.
$$

$T_0$ is the saved EOS temperature origin and the reference pressure is
zero. This is a constitutive EOS, not a tabulated water-property model.
The porosity law above is integrated over the accepted path. A moving
mesh supplies $V$; a fixed mesh uses the virtual volume
$V_0\exp(\mathrm{tr}\,\boldsymbol\varepsilon)$. That convention does not
establish finite-strain mechanical accuracy.

The forward transport step uses the starting substep's Darcy mass and
sensible-heat fluxes. Converting the updated local inventories to pressure
and temperature requires a local root, without a global implicit transport
solve. A fixed-stress numerical mass buffer $R$ is recorded separately:
the split closes the $M_f+R$ budget, while physical mass alone retains a
coupling defect that must decrease with physical-step refinement. $R$ is
neither fluid density nor heat capacity.

For heat transport this mode requires both thermal pressurization and fluid
thermal advection. Retained sensible energy is

$$
E=(C_s+c_fM_f)T,
$$

where $C_s$ is the retained solid heat-capacity inventory. Injection uses
inlet temperature and density; outflow uses the local state. Remapping
transfers physical water, the numerical buffer, solid mass, $C_s$, sensible
energy and accepted pending shear energy, with domain and reservoir
exchanges recorded separately. The constraint is global, not exact local
inventory matching. Checkpoints preserve these inventories and their time
levels when the next timestep changes.

Full pressure work and thermoelastic caloric energy are outside this
sensible-heat model. A closed ledger alone does not qualify a general
thermal plume or complete earthquake-cycle energy balance.

## Output

Saved frames contain `pore pressure` and, when the corresponding model is
active, `porosity`, `permeability`, `saturation`, `effective saturation`,
`relative permeability` and `matrix pressure`. For the last step, `fluid balance`
lists the change in stored fluid, the mechanical and thermal source, net
extraction by wells and point sources, net boundary inflow and the residual.
The extraction entry increases for fluid removed. Rates in `[fluid_source]`
are positive for injection. The residual measures closure of the discrete
fluid-volume budget.

With content model 1, `fluid mass` and `hydraulic split buffer` separate
physical mass from the numerical reservoir. The six entries of
`fluid mass balance` are physical stored-mass change, buffer change, extraction,
boundary inflow, reservoir reset and residual. With heat transport,
`sensible energy balance` separates retained-energy change, supplied heat,
well enthalpy, carried boundary heat, thermal reaction and residual. These
mass and energy diagnostics are distinct from the default five-entry
`fluid balance`.

## Parameters

All materials share one pore fluid. Enter each of the five `mat.fluid_*`
properties below as a number without brackets. Permeability belongs to
the porous material, so `mat.hydraulic_perm` takes a list.

| Parameter | Default | Meaning |
| --- | --- | --- |
| `control.has_hydraulic_diffusion` | `no` | Enable pore-pressure transport |
| `control.has_poroelastic_pressure_feedback` | `yes` | Let deformation drive pore pressure |
| `ic.porosity_by_mattype` | `[0.0]` | Initial element porosity $\phi_0$, one value for all materials or one per material. `mat.porosity` is accepted as a legacy alias. |
| `mat.hydraulic_perm` | `[1e-14]` | Intrinsic permeability $k_0$ (m²) |
| `mat.permeability_factor_tensor` | isotropic | Dimensionless multipliers of $k_0$, `[xx,yy,zz,xy,xz,yz]` |
| `mat.ti_permeability_ratios`, `mat.ti_axis` | isotropic, `[0,0,1]` | Transversely isotropic multipliers `[in-plane, axial]` about the axis |
| `mat.fluid_visc` | `1.002e-3` | Fluid viscosity $\mu$ (Pa s) |
| `mat.fluid_rho0` | `1000` | Reference fluid density $\rho_f$ (kg/m³) |
| `mat.fluid_bulk_modulus` | `2.17e9` | Fluid bulk modulus $K_f$ (Pa) |
| `mat.fluid_alpha` | `2.07e-4` | Fluid thermal expansivity $\alpha_f$ (1/K) |
| `mat.fluid_heat_capacity` | `4180` | Fluid heat capacity $c_f$ (J/(kg K)) |
| `mat.biot_coeff` | Derived from $K_s$, or `[1.0]` if both are omitted | Biot–Willis coefficient $\alpha$ in porous material |
| `mat.bulk_modulus_s` | Derived from $\alpha$, or incompressible grains if both are omitted | Grain bulk modulus $K_s$ (Pa) |
| `mat.failure_pressure_coeff` | `[1.0]` | Pore-pressure coefficient in the yield and friction laws |
| `mat.pore_saturation_option` | `[0]` | `0` saturated, `1` van Genuchten–Mualem, `2` Brooks–Corey, `3` Gardner |
| `mat.pore_saturation_alpha` | `[1e-4]` | Saturation-law parameter $a$ (1/Pa) |
| `mat.pore_saturation_n` | `[2]` | Saturation-law exponent $n$ |
| `mat.pore_saturation_residual` | `[0]` | Residual saturation $S_r$ |
| `mat.pore_saturation_storage_option` | `0` | `1` (experimental) keeps the fluid storage $\phi_0/K_f$ only in the water |
| `control.has_darcy_heat_advection` | `no` | Heat transport by Darcy flow |
| `control.has_darcy_thermal_buoyancy` | `no` | Boussinesq fluid density in Darcy gravity and hydrostatic initialization |
| `control.has_thermal_pressurization` | `no` | Thermal stress and thermal fluid content |
| `bc.hbc_x0` … `bc.hbc_z1` | `0` | Hydraulic boundary type per face |
| `bc.hbc_val_x0` … `bc.hbc_val_z1` | `0` | Face values for types 2 and 3 |
| `ic.pore_pressure_option` | `0` | Initial pressure field |
| `ic.hydrostatic_head` | `0` | Zero-pressure elevation for hydrostatic initialization (m) |

Keys of the extensions that are not yet merged, as DynEarthSol [3774df0](https://github.com/GeoFLAC/DynEarthSol/tree/3774df00ba1708a4f70a836d2073f845653aac64) reads them:

| Parameter | Default | Meaning |
| --- | --- | --- |
| `control.hydraulic_content_model` | `0` | `0` linear Biot/pore saturation, `1` saturated finite-density inventory |
| `mat.porosity_model` | `0` | `0` fixed, `1` evolving with deformation |
| `mat.permeability_model` | `0` | `0` fixed, `1` Kozeny–Carman, `2` power law |
| `mat.permeability_exponent` | `[3]` | Power-law exponent $n$ |
| `mat.pore_healing_time` | `[0]` | Recovery timescale of accepted plastic pore dilation; zero disables recovery |
| `mat.matrix_storage`, `mat.matrix_exchange` | `[0]`, `[0]` | Immobile reservoir storage (1/Pa) and exchange coefficient (1/(Pa s)) |

## References

- Biot, M. A. (1941). General theory of three-dimensional consolidation.
  *Journal of Applied Physics*, 12(2), 155–164.
  https://doi.org/10.1063/1.1712886
- Biot, M. A., and Willis, D. G. (1957). The elastic coefficients of the
  theory of consolidation. *Journal of Applied Mechanics*, 24, 594–601.
  https://doi.org/10.1115/1.4011606
- Coussy, O. (2004). *Poromechanics*. John Wiley & Sons, Chichester.
  https://doi.org/10.1002/0470092718
- Costa, A. (2006). Permeability-porosity relationship: A reexamination of
  the Kozeny-Carman equation based on a fractal pore-space geometry
  assumption. *Geophysical Research Letters*, 33, L02318.
  https://doi.org/10.1029/2005GL025134
- Kim, J., Tchelepi, H. A., and Juanes, R. (2011). Stability and
  convergence of sequential methods for coupled flow and geomechanics:
  Fixed-stress and fixed-strain splits. *Computer Methods in Applied
  Mechanics and Engineering*, 200, 1591–1606.
  https://doi.org/10.1016/j.cma.2010.12.022
- Lewis, R. W., and Schrefler, B. A. (1998). *The Finite Element Method in
  the Static and Dynamic Deformation and Consolidation of Porous Media*, 2nd
  ed. John Wiley & Sons, Chichester.
- Lu, N., Godt, J. W., and Wu, D. T. (2010). A closed-form equation for
  effective stress in unsaturated soil. *Water Resources Research*, 46,
  W05515. https://doi.org/10.1029/2009WR008646
- McTigue, D. F. (1986). Thermoelastic response of fluid-saturated porous
  rock. *Journal of Geophysical Research*, 91(B9), 9533–9542.
  https://doi.org/10.1029/JB091iB09p09533
- Mualem, Y. (1976). A new model for predicting the hydraulic conductivity
  of unsaturated porous media. *Water Resources Research*, 12(3), 513–522.
  https://doi.org/10.1029/WR012i003p00513
- Rice, J. R. (2006). Heating and weakening of faults during earthquake
  slip. *Journal of Geophysical Research*, 111, B05311.
  https://doi.org/10.1029/2005JB004006
- Rice, J. R., and Cleary, M. P. (1976). Some basic stress diffusion
  solutions for fluid-saturated elastic porous media with compressible
  constituents. *Reviews of Geophysics*, 14(2), 227–241.
  https://doi.org/10.1029/RG014i002p00227
- Richards, L. A. (1931). Capillary conduction of liquids through porous
  mediums. *Physics*, 1, 318–333. https://doi.org/10.1063/1.1745010
- van Genuchten, M. T. (1980). A closed-form equation for predicting the
  hydraulic conductivity of unsaturated soils. *Soil Science Society of
  America Journal*, 44, 892–898.
  https://doi.org/10.2136/sssaj1980.03615995004400050002x
- Warren, J. E., and Root, P. J. (1963). The behavior of naturally
  fractured reservoirs. *SPE Journal*, 3(3), 245–255.
  https://doi.org/10.2118/426-PA
- Yang, Z., Yehya, A., Iwalewa, T. M., and Rice, J. R. (2021). Effect of
  permeability evolution in fault damage zones on earthquake recurrence.
  *Journal of Geophysical Research: Solid Earth*, 126, e2021JB021787.
  https://doi.org/10.1029/2021JB021787
