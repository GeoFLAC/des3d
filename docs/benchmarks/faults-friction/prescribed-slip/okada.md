---
sidebar_position: 1
slug: /benchmarks/prescribed-slip-okada
title: "Buried fault in an elastic half-space"
description: Compare the displacement from prescribed strike slip and thrust slip with Okada's half-space solution in 3D and 2D, and with a PyLith model that splits the fault nodes.
---

# Buried fault in an elastic half-space

A buried rectangular fault slips by 1 m in a uniform elastic half-space. Okada
(1992) gives the displacement in closed form. DES spreads the slip over a band
that reaches one element size to each side of the fault, and this benchmark
measures how closely the displacement away from the band follows the sharp fault.

**On a 1 km mesh the surface displacement differs from Okada's by 1.7% for strike
slip and 2.0% for a thrust. In 2D, on a 0.5 km mesh, the difference is 1.6%.**

:::info At a glance

| | |
| --- | --- |
| Dimension | 3D and 2D (plane strain) |
| Build | `make ndims=3 opt=2 openmp=1` and `make ndims=2 opt=2 openmp=1` |
| Run time | 3D: 4.4 minutes, 32 threads (20,000 steps). 2D: 6.2 minutes, 16 threads (800,000 steps) |
| Inputs | `benchmarks/prescribed_slip_okada/` in the DynEarthSol repository; PyLith files and figure data in the [study bundle](/downloads/prescribed-slip/prescribed-slip.zip) |
| Checked with | DynEarthSol `dc17edc4` |

:::

## Setup

| Setting | 3D | 2D |
| --- | --- | --- |
| Patch | 20 km long, 10 km wide, center 10 km deep | 10 km wide, center 10 km deep |
| Slip | 1 m: left-lateral on a vertical fault, or thrust on a fault dipping 45° east | 1 m of thrust on a fault dipping 45° |
| Box | 300 × 300 × 150 km | 3000 × 1500 km |
| Element size near the fault | 1 km | 0.5 km |
| Band half-width | 1 element | 1 element |

The material is elastic with $G$ = 30 GPa and $K$ = 50 GPa, a Poisson's ratio of
0.25. Gravity is off and the top is free. The sides and bottom are held fixed far
from the fault, and the elements grow outside a refined zone around it. The 2D box
is larger because the displacement of a 2D source decays only as $1/r$. For 2D,
Okada's patch is 1000 times longer than wide.

## Input and how to run

The comparison needs [okada4py](https://github.com/jolivetr/okada4py).

```bash
cd benchmarks/prescribed_slip_okada
for case in ss thrust; do
  python3 run_okada_benchmark.py --case $case --resolution 1e3 \
    --largest-size 8000 --max-steps 20000 --threads 32
done
python3 run_okada_benchmark.py --ndims 2 --case thrust --max-steps 800000 \
  --set sim.output_step_interval=100000 --threads 16
```

Each case gets its own folder, and the script prints the differences from Okada
after the run. `--largest-size 8000` keeps the coarse elements far from the fault as they
are in the 2 km base input.

For a first try, the PT solver takes the 2D case to equilibrium in two steps,
within seconds:

```bash
python3 run_okada_benchmark.py --ndims 2 --case thrust --max-steps 2 \
  --set sim.output_step_interval=1 --set control.has_PT=yes --set control.PT_option=1
```

## Result: surface displacement in 3D

![Surface displacement within 30 km of the fault for strike slip and thrust, from Okada and DES, and their difference on a millimeter scale](./img/okada-maps.png)

Colors show the vertical displacement and arrows the horizontal. The thick line is
the top edge of the patch, and the dashed outline its map view. Panels **c** and
**f** use finer color and arrow scales.

The differences are relative $L_2$ norms over the three displacement components.
The surface values use the 1562 surface nodes within 30 km of the patch center.
The interior values use nodes down to 20 km depth that are more than two band
half-widths from the patch.

| Case | Surface | Interior | Best-fit amplitude | Largest surface difference |
| --- | ---: | ---: | ---: | ---: |
| Strike slip, 1 km | 1.70% | 2.86% | 0.988 | 2.3 mm of 87 mm |
| Thrust, 1 km | 1.95% | 3.68% | 0.993 | 5.8 mm of 286 mm |

The best-fit amplitude is the factor that scales Okada's surface displacement to
the DES result. A value near 1 confirms the size of the slip and its direction.

The difference falls as the mesh is refined:

| Element size | Strike slip, surface | Thrust, surface |
| ---: | ---: | ---: |
| 2 km | 4.96% | 8.21% |
| 1 km | 1.70% | 1.95% |
| 0.5 km | 1.34% | 1.22% |

The 2 km and 0.5 km rows are the results stored with the benchmark in the
DynEarthSol repository.

## Result: a section through the fault in 2D

The same thrust in plane strain was also computed with PyLith 4.1.3 (Aagaard et
al., 2013), which splits the nodes on the fault and imposes the 1 m jump directly.

![Displacement along slip on a section through the fault from Okada, DES and PyLith, and the difference of each code from Okada on a logarithmic scale](./img/pylith-section.png)

**a–c** Displacement along the slip direction. White lines are element edges and
the dashed outline in **b** is the band. **d, e** Size of the displacement
difference from Okada.

| Model | Surface difference | Best-fit amplitude |
| --- | ---: | ---: |
| DES, 0.5 km | 1.58% | 0.999 |
| PyLith, 0.5 km | 3.49% | 0.976 |
| PyLith, 1 km | 6.38% | 0.945 |

The two codes differ from Okada in different places. Next to the fault, PyLith
follows the jump and DES smooths it over the band: 125 m from the fault on each
side, the displacement difference across it is 0.97 m in Okada and PyLith and
0.21 m in DES. From 1 km outward the three agree to within 0.01 m.

The surface rows describe these particular models and do not rank the codes. The
PyLith model uses linear elements and its own mesh, which coarsens farther from
the fault, and its difference nearly halves with the element size.

## Limits

- The comparison covers static displacement after the model has settled. Stress
  near the fault and the waves of an earthquake were not compared.
- The top edge of the patch is at least 5 km deep. A fault that reaches the
  surface was not tested.
- The strike-slip amplitude stays near 0.988 from 2 to 0.5 km. In a box twice as
  wide it is 0.987, so the fixed walls do not explain it. An independent
  finite-element solution with the same band and mesh gives the same amplitude,
  which points to the discretized band.
- Within two band half-widths of the fault the displacement is that of the band.
  See [What the band resolves](../../../theory/prescribed-slip.md#what-the-band-resolves).

A smaller version of the 2D thrust runs in DynEarthSol's continuous integration
(`tests/functional/check_slip_surface.py`). It compares the surface displacement
on a 1 km mesh with the solution of Singh and Rani (1993, eqs. 2–4) for a long
dip-slip fault of finite width. The difference is 3.7%, and the test fails above
6%.

## References

Aagaard, B. T., Knepley, M. G., & Williams, C. A. (2013). A domain decomposition
approach to implementing fault slip in finite-element models of quasi-static and
dynamic crustal deformation. *Journal of Geophysical Research: Solid Earth*,
118(6), 3059–3079. https://doi.org/10.1002/jgrb.50217

Okada, Y. (1992). Internal deformation due to shear and tensile faults in a
half-space. *Bulletin of the Seismological Society of America*, 82(2), 1018–1040.

Singh, S. J., & Rani, S. (1993). Crustal deformation associated with
two-dimensional thrust faulting. *Journal of Physics of the Earth*, 41(2),
87–101. https://doi.org/10.4294/jpe1952.41.87
