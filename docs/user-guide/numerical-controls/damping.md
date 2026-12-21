---
sidebar_position: 3
slug: /user-guide/damping
title: Damping in the explicit solver
---

# Damping in the explicit solver

The explicit solver reaches a quasi-static state by letting the scaled mass
oscillate and damping the oscillation away (see
[Dynamic relaxation](../../theory/solution-scheme/dynamicrelaxation.md) and the
[explicit-solver tutorial](../../tutorial/fundamentals/explicit-solver.md)).
Two kinds of damping act on the nodal forces.

## Force damping

`control.damping_option` chooses how the force is damped, and
`control.damping_factor` (0–1, default 0.8) how strongly.

| `damping_option` | Damping |
| --- | --- |
| `0` | none |
| `1` (default) | damping or acceleration depending on the force and the direction of the velocity |
| `2` | damping depending on the force |
| `3` | as 1, with weaker acceleration |
| `4` | Rayleigh damping |

## High-pass damping

Slipping faults radiate strain-rate noise in quasi-static runs.
`control.has_highpass_damping = yes` adds, on top of the force damping, the
nodal force

$$
\mathbf f = -\alpha\, m\,(\mathbf v - \bar{\mathbf v}),
$$

where $\bar{\mathbf v}$ is a running mean of the velocity over the averaging
time $T_f$. Motion steadier than $T_f$ (creep, steady fault slip, rigid
rotation) is not damped; faster fluctuations, the elastic waves of the
mass-scaled solver, are. The time step does not change.

| Key (`[control]`) | Meaning |
| --- | --- |
| `has_highpass_damping` | on or off (default off) |
| `highpass_averaging_time` | $T_f$ in seconds; required when the damping is on |
| `highpass_damping_rate` | $\alpha$ in 1/s; 0 (default) derives it from the model, $50\,c/L$ with $c$ the pseudo wave speed and $L$ the largest extent of the domain |

**Choosing $T_f$.** It must be longer than the wave periods and shorter than
the time over which slip rates should change. A $T_f$ near the time over
which a fault localizes damps the localization itself. A starting value is
$10\,H/c$, ten wave crossings of the smallest extent $H$ of the domain,
which DES prints at startup. Compare the localization with a run without the
damping before relying on it.

**Slower drift.** For motion slower than $T_f$ the force acts as an added mass,
and the drift toward equilibrium slows by $\sqrt{1+\alpha T_f}$, which DES also
prints at startup (about 22 on a square domain with the defaults). A model
that starts out of isostatic balance relaxes that many times slower; relax it
first with `ic.isostasy_adjustment_time_in_yr`, or use a shorter $T_f$.

**Limits.** The damping needs `control.is_quasi_static` and the explicit
solver (not `control.has_PT`). It is not available with
`control.use_global_velocity_scaling`, which the rate-and-state rheologies
turn on, nor in MPI or GPU builds. It adds no length scale, so it does not
make shear bands mesh-independent; the
[Duvaut–Lions rheologies](../../theory/rheology.md#duvaut-lions-regularization)
give a band a width instead. The running mean is carried through remeshing
and restarts.
