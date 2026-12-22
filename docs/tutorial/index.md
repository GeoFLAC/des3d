---
slug: /category/tutorial
title: Tutorials
description: Reproducible worked examples, from basic mechanics to groundwater, tectonics, earthquake cycles and coupled models, with the order to read them in.
---

# Tutorials

Each tutorial builds and runs one model, explains its settings, and says what
to look for in the result. They are written to be read along a path: each
lists what it assumes under *Prerequisites*. The [user guide](/docs/category/user-guide)
describes each feature in full, and the [benchmarks](../benchmarks/index.md)
compare DES with analytical and independent solutions.

## Start here

1. [Quickstart](../getting-started/quickstart.md): build DES and run a
   rifting model.
2. [Your first model](./fundamentals/first-model.md): every section of a
   configuration file, on an elastic block.
3. [Looking at results in ParaView](./fundamentals/paraview.md).

## Fundamental mechanics

What every model rests on; read these before the paths below.

- [Elastic loading and equilibrium](./fundamentals/elastic.md) and
  [Maxwell creep under a held load](./fundamentals/maxwell.md): the
  pseudo-transient (PT) solver.
- [Quasi-static with the explicit solver](./fundamentals/explicit-solver.md):
  mass scaling, the time step and damping, which every tectonic model uses.
- [Gravity and initial stress](./fundamentals/gravity.md).
- [Running in parallel](./fundamentals/parallel.md) and
  [Restarting a run](./fundamentals/restart.md), for long runs.

## Path 1: groundwater

After *Elastic loading* and *Gravity and initial stress*:

1. [Consolidation: a first groundwater model](./groundwater-slopes/consolidation.md).
2. The [slope benchmarks](../benchmarks/poromechanics/slopes/slope.md): rising
   groundwater, rainfall, rapid drawdown and pumping load slopes and aquifers,
   compared with limit-equilibrium and analytical estimates.

## Path 2: tectonics

After *Quasi-static with the explicit solver* and *Gravity and initial stress*:

1. [Convergent wedges and basal friction](./tectonics/accretionary-wedge.md):
   stress, strain and failure, Mohr–Coulomb and strain softening, materials and
   markers, a brittle wedge pushed over a weak base.
2. [Rifting a brittle crust: a core complex](./tectonics/core-complex.md):
   weak zones, remeshing with MMG, the Winkler bottom.
3. [Thermal structure: a lithospheric rift](./tectonics/lithospheric-rift.md):
   temperature, creep and the brittle–ductile transition.
4. [Subduction](./tectonics/subduction.md): a `.poly` geometry, several
   materials, phase changes and a restart with changed forcing.

Then, in any order:

- [Map-view indentation: India and Asia](./tectonics/indentation.md): a map
  view with no gravity and slant boundaries.
- [Initial conditions from Geodynamic World Builder](./tectonics/gwb.md).
- [Coupling with GoSPL](./advanced/couplinggospl.md): rivers, erosion and
  deposition on a 3D rift.

## Path 3: earthquake cycles

After *Quasi-static with the explicit solver*, and the
[rate-and-state theory](../theory/rsf/index.md):

1. [Slip events in a shear band](./tectonics/rsf/rate-state-friction.mdx).
2. [Creep or earthquakes](./tectonics/rsf/earthquake-cycles.md).
3. The [rate-and-state benchmarks](../benchmarks/faults-friction/rsf/reciprocal-steps.md):
   sliders, nucleation and slip pulses against theory.
