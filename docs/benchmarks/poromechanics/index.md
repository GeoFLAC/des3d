---
sidebar_position: 0
slug: /benchmarks/poromechanics
title: Overview
---

# Poromechanics benchmarks

:::note
Saturated poromechanics is part of DynEarthSol since [GeoFLAC/DynEarthSol#134](https://github.com/GeoFLAC/DynEarthSol/pull/134). Partly saturated flow ([#182](https://github.com/GeoFLAC/DynEarthSol/pull/182)), groundwater heat transport and anisotropic permeability followed. Finite-density water and evolving porosity are not yet merged. Each page names the DES source that reads its inputs.
:::

Benchmarks of coupled fluid flow, heat and deformation in DES. Each page sets up one problem, gives the input file and the commands to run it, says which output to look at, and compares the result with an analytical or independent reference solution, with the limits of that comparison.

The applications built on these checks, slides, rapid drawdown, embankment stability and land subsidence, compare DES with limit-equilibrium and analytical estimates in [Slopes and land subsidence](./slopes/embankment.md).

Every example ships its input file and any mesh or restart files it needs, so it runs as is with DES built from this source. See [Running the examples](./running.md).

Terms: DES is DynEarthSol. PT is its pseudo-transient solver, which iterates each time step to mechanical equilibrium by dynamic relaxation; a physical step is one model time step, as opposed to a PT iteration. The explicit form is ordinary explicit mechanics with inertial (mass) scaling, and GVS is that form with global velocity scaling. Pressure feedback means that deformation changes the pore pressure, so flow and mechanics are coupled both ways. EP is elasto-plastic Mohr–Coulomb plasticity, and EP-RSF the same with rate-and-state friction.

Pressure is compression-positive; stress and volumetric strain are tension/expansion-positive.

Build DES as each page's *At a glance* box says: DynEarthSol master for most examples. The pages that still build DynEarthSol `3774df0` give the reason in that box.

## Water and energy inventories

- [Finite-density water in a sealed cell](./poroelastic-consolidation/mass.md).
- [Heat and pressure in a drained cell](./heat-and-groundwater/drained-heat.md).
- [Injection and mixing in a storing cell](./heat-and-groundwater/mixing.md).
- [Three-dimensional convection cells](./heat-and-groundwater/convection-3d.md).

The figures use recorded runs. Each download keeps the recorded executable and data hashes. The `reproduction_revision` identifies the checkout for the figure's study script. See the [run instructions](./running.md) for the source that reads the downloadable inputs.

[Version and file hashes](/downloads/poromechanics/manifest.json).
