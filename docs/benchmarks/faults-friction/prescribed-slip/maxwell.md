---
sidebar_position: 3
slug: /benchmarks/prescribed-slip-maxwell
title: "Relaxation after a buried thrust"
description: Compare the displacement that follows a prescribed thrust in a uniform Maxwell half-space with the viscoelastic solution and with PyLith.
---

# Relaxation after a buried thrust

After an earthquake, viscous flow relaxes the stress that the slip left behind
and the ground continues to move. This benchmark gives a uniform Maxwell
half-space 1 m of thrust slip and compares the displacement that follows, over
one Maxwell time, with the viscoelastic half-space solution.

**DES follows the solution to 1.1% at 20 km depth and 1.6% at 30 km depth. At the
surface, where the solution does not move, DES moves by at most 0.33 mm.**

:::info At a glance

| | |
| --- | --- |
| Dimension | 2D (plane strain) |
| Build | `make ndims=2 opt=2 openmp=1` |
| Run time | 6.3 minutes, 16 threads (100 steps) |
| Inputs | `maxwell/` and `pylith/maxwell/` in the [study bundle](/downloads/prescribed-slip/prescribed-slip.zip) |
| Checked with | DynEarthSol `dc17edc4` |

:::

## Setup

| Setting | Value |
| --- | --- |
| Fault | 10 km wide, center 10 km deep, dip 45°, 1 m of thrust at time zero |
| Material | `rheology_type = maxwell`, $G$ = 30 GPa, $K$ = 50 GPa, $\eta = 3\times10^{18}$ Pa s |
| Maxwell time | $\eta/G = 10^8$ s, about 3.2 years |
| Box | 3000 × 1500 km, 0.25 km elements near the fault, gravity off, free top, fixed sides and bottom |
| Solver | [PT](../../../user-guide/numerical-controls/solver.md), `PT_relative_tolerance = 1e-8`, steps of $10^6$ s |
| Compared | displacement between $2\times10^6$ s and $10^8$ s, within 30 km of the fault center |

Setting `min_viscosity` and `max_viscosity` to the same value makes the viscosity
uniform.

The PyLith 4.1.3 model uses split nodes on the fault, quadratic elements, 0.25 km
near the fault, steps of $2\times10^6$ s and a 6000 × 3000 km box.

## Reference

The elastic half-space field depends on the moduli through
$\alpha = (\lambda+\mu)/(\lambda+2\mu)$, in terms proportional to 1, $\alpha$ and
$1/\alpha$. For a Maxwell material with elastic bulk response, the correspondence
principle turns the last two into exponentials in time (Piombo et al., 2007,
eqs. 8–18 and Table 1; for the $\alpha$ term also Singh and Rani, 1993, eq. 8) with the
relaxation times

$$
t_\alpha = \frac{3K + 4G}{3K}\,\frac{\eta}{G},\qquad
t_{1/\alpha} = \frac{3K + G}{3K}\,\frac{\eta}{G},
$$

$1.8\times10^8$ s and $1.2\times10^8$ s here. The reference applies them to
Okada's field for a very long fault.

At the free surface, the plane-strain displacement does not depend on the moduli
(Singh and Rani, 1993, eqs. 2–3). It therefore does not change as the material
relaxes, and the reference there is zero.

## Input and how to run

[Download the study bundle](/downloads/prescribed-slip/prescribed-slip.zip). The
PyLith run needs Gmsh and PyLith 4.1.

```bash
cd maxwell
OMP_NUM_THREADS=16 /path/to/DynEarthSol/dynearthsol2d maxwell.cfg
cd ../pylith/maxwell
gmsh plane-strain.geo -2 -format msh4 -setnumber h 250 -o plane-strain.msh
mkdir -p output && pylith plane-strain.cfg
cd ../..
python extract.py maxwell maxwell/maxwell.cfg \
  pylith/maxwell/output/plane-strain-domain.h5
```

The DynEarthSol repository also holds a version with an elastic layer over a
Maxwell substrate, `benchmarks/prescribed_slip_okada/maxwell/`. It compares DES
with PyLith only, because no independent solution was available for that model.

## Result

![Upward displacement after the thrust at the free surface and at 20 km depth from DES, PyLith and the half-space solution](./img/maxwell.png)

Upward displacement between $2\times10^6$ and $10^8$ s. The scale in **a** covers
0.3 mm; the displacement at depth in **b** reaches 16 mm.

| Depth | Compared as | DES | PyLith |
| --- | --- | ---: | ---: |
| Surface | largest displacement; the reference is 0 | 0.33 mm | 0.15 mm |
| 20 km | relative $L_2$ difference | 1.07% | 2.10% |
| 30 km | relative $L_2$ difference | 1.64% | 2.58% |

The relaxation at depth reaches 19 mm at 20 km and 9.7 mm at 30 km. DES stays
within 0.22 mm of the solution at both depths.

## Limits

- Both boxes are finite, and their fixed walls move the result by a few tenths of a
  millimeter. Widening the DES box from 3000 to 12,000 km, in runs with $2\times10^6$ s
  steps, lowered the largest surface displacement from 0.33 to 0.20 mm and raised the
  difference at 20 km from 1.2% to 2.0%. A nearly uniform upward shift of 0.22 mm
  accounts for the change at depth. Differences of 1 to 2% are therefore at the level
  of the box effect, and the table does not rank the two codes.
- The comparison starts at $2\times10^6$ s, after the elastic response to the slip.
- The material is uniform and Maxwell. Layered viscosity, power-law creep and
  gravity were not compared with an independent solution.

## References

Piombo, A., Tallarico, A., & Dragoni, M. (2007). Displacement, strain and stress
fields due to shear and tensile dislocations in a viscoelastic half-space.
*Geophysical Journal International*, 170(3), 1399–1417.
https://doi.org/10.1111/j.1365-246X.2007.03283.x

Singh, S. J., & Rani, S. (1993). Crustal deformation associated with
two-dimensional thrust faulting. *Journal of Physics of the Earth*, 41(2),
87–101. https://doi.org/10.4294/jpe1952.41.87
