---
sidebar_position: 0
slug: /benchmarks
title: Benchmarks
description: How DynEarthSol compares with analytical, theoretical and independent solutions, and the regression and functional tests that guard its results.
---

# Benchmarks

Each benchmark runs DES on a problem with a known answer, an analytical
solution, a theoretical prediction or an independent calculation, and shows
how close DES comes and where the comparison stops. Each page links to the inputs in DynEarthSol or a downloadable study bundle
and explains how to run the comparison.

DynEarthSol is also checked against stored results to catch unintended
changes, and by functional tests that run in continuous integration; both are
listed below.

## Benchmarks in this section

| Benchmark | Compared with | Inputs |
| --- | --- | --- |
| [Shear bands with and without rate-and-state friction](./geodynamics/localization.md) | Band dips against the Arthur angle | `benchmarks/geodynamics/localization/` |
| [Checking the friction law in simple shear](./faults-friction/simple-shear.md) | Closed-form stresses for static friction and steady-state and aging-law RSF | `benchmarks/simple_shear_rsf/` |
| [Elastoplastic oedometer test](./mechanics/oedometer.md) | Closed-form Mohr–Coulomb stress path under uniaxial strain | `benchmarks/mechanics/oedometer/oedometer-2d.cfg` |
| [Maxwell stress build-up in pure shear](./mechanics/maxwell.md) | Maxwell response at a constant strain rate | `benchmarks/mechanics/maxwell/maxwell.cfg` |
| [Duvaut–Lions relaxation in simple shear](./mechanics/duvaut-lions-simple-shear.md) | The Laghost viscoplastic simple-shear recursion for six relaxation times | `benchmarks/duvaut_lions_simple_shear/` |
| [Elastic circular opening: Kirsch limit](./mechanics/kirsch.md) | Kirsch stresses and displacement around an unlined opening | `benchmarks/poromechanics/` |
| [Plastic tunnel: Salençon solution](./mechanics/salencon.md) | Salençon stresses, plastic radius and wall convergence for perfect Mohr–Coulomb plasticity | `benchmarks/poromechanics/` |
| [Cooling of a half-space](./heat/half-space-cooling.md) | Error-function profile in 2D and 3D | `benchmarks/heat/half-space-cooling/diffusion.cfg` |
| [Rate-and-state friction under a velocity step](./faults-friction/rsf-velocity-step.md) | Closed-form RSF response to a step in slip rate | `benchmarks/poromechanics/` |
| [Reciprocal velocity steps](./faults-friction/rsf/reciprocal-steps.md) | Aging and slip relaxation for equal and opposite log-speed steps | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Critical slider stiffness](./faults-friction/rsf/critical-stiffness.md) | Linear stability and independent integration of Ruina’s single-state slider | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Elastic layers and a slider](./faults-friction/rsf/slider-equivalence.md) | Series stiffness and the uniform-slip solution | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Stepping the drive speed versus prescribing slip](./faults-friction/rsf/drive-vs-slip.md) | Load-point control of a spring slider against a prescribed cell, from the same friction law | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Local slip when the mean stiffness is matched](./faults-friction/rsf/lateral-stiffness.md) | The first departure from uniform slip of a fault with the slider's stiffness | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Periodic fault elasticity](./faults-friction/rsf/elastic-kernel.md) | Plane-strain Fourier stiffness for each wavelength | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Expanding and migrating nucleation zones](./faults-friction/rsf/nucleation.md) | The contrast of Ampuero and Rubin (2008) between aging-law and slip-law nucleation on a periodic fault | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Fixed aging patch](./faults-friction/rsf/fixed-patch.md) | No-healing solution for the patch length and central stiffness | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Expanding aging patch](./faults-friction/rsf/expanding-patch.md) | Large-speed estimates for length and midpoint state | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [When does a slip-law patch start to migrate?](./faults-friction/rsf/slip-acceleration.md) | A local acceleration diagnostic for the slip-law patch | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Does the slip-law pulse follow the crack-tip solution?](./faults-friction/rsf/pulse-tip.md) | The crack-tip amplitude of a migrating slip pulse, derived without fitting | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Numerical accuracy](./faults-friction/rsf/numerical-accuracy.md) | Grid and time-step checks against spectral and analytical solutions | [Study bundle](/downloads/rsf/slider-nucleation.zip) |
| [Fault-zone heating at fixed normal traction](./faults-friction/fault-heat.md) | Thermal weakening by shear heating: shear resistance, temperature and pore pressure against a differential reference | `benchmarks/poromechanics/` |
| [Buried fault in an elastic half-space](./faults-friction/prescribed-slip/okada.md) | Okada's displacement for prescribed strike slip and thrust in 3D and 2D, with a split-node PyLith model | `benchmarks/prescribed_slip_okada/` |
| [Strike slip in layered crust](./faults-friction/prescribed-slip/layered.md) | STATIC1D surface displacement and the change made by the layers | [Study bundle](/downloads/prescribed-slip/prescribed-slip.zip) |
| [Relaxation after a buried thrust](./faults-friction/prescribed-slip/maxwell.md) | Viscoelastic half-space solution and PyLith over one Maxwell time | [Study bundle](/downloads/prescribed-slip/prescribed-slip.zip) |
| [Poromechanics](./poromechanics/index.md) | Consolidation, groundwater and unsaturated flow, openings, injection, heat transport, and slopes and land subsidence, against analytical, limit-equilibrium and independent solutions | `benchmarks/poromechanics/`, `tests/functional/hydromechanics/` |

## Other comparisons with reference solutions

These checks compare DES with a reference solution inside a tutorial or a
functional test.

| Check | What it tests | Where | Documented in |
| --- | --- | --- | --- |
| Confined elastic loading (PT) | Stress and strain of a confined cell against the constrained-modulus solution, for both PT schemes | PT tutorial bundle | [Elastic loading and equilibrium](../tutorial/fundamentals/elastic.md) |
| Maxwell creep (PT) | Continued creep under a held load against a discrete Maxwell reference | PT tutorial bundle | [Maxwell creep](../tutorial/fundamentals/maxwell.md) |
| Plane-strain elastic update | The 2D plane-strain stress update, including the out-of-plane stress | `tests/functional/plane_strain_elastic/` | – |
| Homogeneous initial stress | `ic.initial_stress_option = 1` produces the prescribed tensor | `tests/functional/initial_stress/` | [Initial stress](../user-guide/model-setup/initial-stress.md) |
| Prescribed 2D thrust | Surface displacement against the solution of Singh and Rani (1993) for a long dip-slip fault of finite width | `tests/functional/check_slip_surface.py` | [Buried fault in an elastic half-space](./faults-friction/prescribed-slip/okada.md#limits) |
| RSF controls | Slip-rate options and the state-change time-step limit | `tests/functional/rsf_controls/` | [Rate-and-state friction](../theory/rsf/index.md) |

Under `tests/residual-assembly-test/`, component checks call the production
routines directly. They cover nodal force assembly (cancellation, traction,
gravity, damping), PT constraints and failed constitutive trials, with
OpenMP, AddressSanitizer and OpenACC builds.

## Regression tests

`tests/regression/` guards against unintended changes in results. A run of a
reference case is stored, and later runs are compared field by field:

```console
cd tests/regression
make set                 # run once with the current executable and store the result
make cmp                 # rerun and compare with the stored result
make fresh-restart-cmp   # run, restart from a checkpoint and compare: restart determinism
```

`CASE` selects the input (default `test-3d-equ-tiny.cfg`), `NDIMS` the
dimension and `OMP` the thread count. The comparison script `compare.py`
reports the relative difference of every field and fails above $10^{-8}$ or
on a non-finite value. A change to the solver that may alter results is
checked by `make set` with the parent revision and `make cmp` with the
change; see [Testing](../developer/testing.md).

## Continuous integration

Every pull request to DynEarthSol builds the code with several compilers and
options (GCC 8–15, C++20 compatibility, macOS, NVHPC for OpenACC, MMG,
ExodusII and GoSPL builds) and runs the functional tests:

- a 3D elasto-visco-plastic model with remeshing and a temperature dome, and
  its restart determinism;
- a 2D elastoplastic model on an irregular mesh with remeshing, and its
  restart determinism;
- the plane-strain elastic update and homogeneous initial stress checks;
- a subset of the RSF simple-shear benchmark;
- the surface displacement of a prescribed 2D thrust;
- rejection of malformed input files;
- a 3D run in a debug build to catch memory errors.
