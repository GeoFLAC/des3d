---
sidebar_position: 7
title: "Which predictions agree within two percent?"
---

# Which predictions agree within two percent?

**The elasticity calculation and the analytical asymptotes have separate tests.** For elasticity, compare the same problem on the same fault grid. For the theory, keep the observation at the first crossing of $V_{\max}=0.01$ m/s, including the original initial conditions. Additional initial conditions and later snapshots are marked separately.

![Full velocity-field errors on successively refined grids and with four elastic intervals per friction sample](./img/refinement.png)

**a** The slip law at $a/b=0.8$, with the same number of samples for friction and elasticity. **b** Three slip-law runs at 128 fault samples per $L_b$. The legend counts DES elastic cells per $L_b$. The gray bars use one triangle edge per fault sample (128 cells), and the colored bars use four (512 cells). The shaded region marks the 2% target. Every velocity difference uses the whole period without shifting the peaks or rescaling the amplitudes.

## Error definitions

Use the [periodic interface](../../../tutorial/tectonics/rsf/nucleation.md), the same random field on the physical grid, and the [spectral reference](./elastic-kernel.md). For a scalar prediction $p$ and measurement $m$ record the signed gap $100(m/p-1)$. A result passes if its absolute value is at most 2%. For velocity fields use

$$
E_V=100\frac{\sum_j|V_j^{\rm DES}-V_j^{\rm ref}|}
                  {\sum_j|V_j^{\rm ref}|}.
$$

Each run uses the first saved step at or above the target. The actual crossing speeds are stored in `output/operator_checks.csv`. The comparison includes temporal sampling differences. The spectral run shares the time integrator and friction implementation. It checks the elastic operator at fixed fault sampling. It cannot alone establish convergence to a continuum rupture solution.

## Why refining elasticity helps

A narrow traveling pulse contains short wavelengths. For $N$ fault samples at spacing $h$, the periodic wavenumbers are $q_m=2\pi m/(Nh)$. Refine the bulk mesh by an integer factor $r$ in both directions. The period remains $rN(h/r)=Nh$, so the original modes have **the same physical wavelengths** on both grids.

Represent slip by its periodic trigonometric interpolant on the finer boundary. For a single mode, the condensed P1 half-space multiplies it by its stiffness $K_{h/r}(q_m)$. Sampling traction back at the original sites gives the same phase. By superposition,

$$
\dot\tau_{el,j}=-\frac1N\sum_m
  K_{h/r}(q_m)\widehat V_m e^{2\pi i mj/N}.
$$

The code retains the first $N/2+1$ real-FFT multipliers of the refined element operator. For the Nyquist cosine the two opposite wavenumbers have equal stiffness. The zero mode remains stress controlled. No spectral stiffness is substituted in the P1 solver. This transfer requires uniform periodic geometry. It does not introduce new friction sites.

| Slip law $a/b$ | $E_V$, DES with 128 cells | $E_V$, DES with 512 cells | Halving the time-step factor at 64 cells |
| ---: | ---: | ---: | ---: |
| 0.80 | 2.124% | 0.138% | 0.191% |
| 0.90 | 4.086% | 0.397% | 0.088% |
| 0.95 | 7.366% | 1.110% | 0.025% |

All three refined cases meet the 2% operator target. The corresponding slip amplitudes remain 33.12%, 18.70% and 13.04% below Eq. 47. This is a separate comparison against a near-tip approximation.

The last column compares CFL factors 0.8 and 0.4, using the latter as reference. Reducing the time step alone has much less effect here. The reference operator and P1 operator have different maximum eigenvalues, so a common CFL factor does not enforce identical step times. The independent refinement of both grids at 0.8 gives 6.722%, 2.124% and 0.560% for 64, 128 and 256 cells per $L_b$. At 128 samples the aging-law error at 0.8 was already 0.172%.

## Which analytical assumptions matter?

- [Fixed aging patch](./fixed-patch.md#recover-the-low-state-initial-condition). Starting from the paper's low-state distribution reduces the stiffness, acceleration and profile errors below 1%. The stressing-rate peaks still lie inside the predicted support.
- [Expanding aging patch](./expanding-patch.md#separate-the-loading-history-from-the-mesh-error). The smooth initial load brings the midpoint state close to its theoretical value. The half-length retains a strong dependence on initial conditions.
- [Shrinking slip patch](../../../tutorial/tectonics/rsf/slip-acceleration.md#is-the-shrinking-length-error-numerical). The approximation freezes a coefficient that varies across the patch.
- [Moving pulse](../../../tutorial/tectonics/rsf/pulse-tip.md#does-the-tip-approximation-describe-the-material-history). The local stress peaks before the observation. A step to the current global maximum misses the history of the material behind the tip.

## Reproduce the checks

[Download the study files](/downloads/rsf/slider-nucleation.zip) and run the commands from the extracted directory. The bundle README gives the DynEarthSol revision and build settings.

Start from the existing [fault archives](../../../tutorial/tectonics/rsf/nucleation.md#vary-the-friction-parameters), including the spectral runs in the [elastic benchmark](./elastic-kernel.md) at 64 and 128 cells. Use the same DES library and triangle file. Run only the additional cases missing from your archive. Keep the new runs in a separate directory because the original summary expects 25 snapshots per run. The following commands assume a CPU allocation with one BLAS and OpenMP thread.

<details>
<summary>Baseline input · four spectral controls if missing</summary>

Use the existing `des_rsf.so` from the [22 DES runs](../../../tutorial/tectonics/rsf/nucleation.md#run-and-measure). The [elastic benchmark](./elastic-kernel.md#run-and-check) and `run.sh` already include these controls.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for n in 64 128; do
  for law in 1 2; do
    python fault.py "$law" --ab 0.8 --cells "$n" --length 128 --cfl 0.8 --seed 2008 --tau-dot 0.01 \
      --omega-min 0 --omega-max 1 --units-per-m 1 --stop -2 \
      --out results/fault
  done
done
```

</details>

<details>
<summary>Full input · time steps, grids, initial states and continuations</summary>

Unless overridden, `fault.py` uses 64 cells per $L_b$, length $128L_b$, CFL 0.8, seed 2008, $\Omega_0\in[0,1)$, one length unit per metre, 0.01 Pa/s, one elastic edge per sample and a final target of 0.01 m/s. `--peaked` replaces the random state. A missing `--triangle` selects spectral elasticity. `--stop` gives the base-ten exponent of speed in m/s. With all archives available, use only the last three lines.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
# Spectral controls and halved time-step factors
for ab in 0.5 0.9 0.95; do
  python fault.py 2 --ab "$ab" --cells 128 --out results/checks
done
for ab in 0.5 0.7; do
  python fault.py 1 --ab "$ab" --cells 128 --out results/checks
done
python fault.py 1 --ab 0.3 --omega-min 1 --omega-max 2 --cells 128 --out results/checks
python fault.py 1 --ab 0.3 --omega-min 1 --omega-max 2 --cells 64 --triangle triangle.txt --cfl 0.4 --out results/checks
python fault.py 1 --ab 0.8 --cells 64 --triangle triangle.txt --cfl 0.4 --out results/checks
for ab in 0.5 0.8 0.9 0.95; do
  python fault.py 2 --ab "$ab" --cells 64 --triangle triangle.txt --cfl 0.4 --out results/checks
done

# Grid refinement
python fault.py 2 --ab 0.8 --cells 256 --out results/checks
python fault.py 2 --ab 0.8 --cells 256 --triangle triangle.txt --out results/checks
for ab in 0.8 0.9 0.95; do
  python fault.py 2 --ab "$ab" --cells 128 --triangle triangle.txt --elastic-refinement 4 --out results/checks
done

# Initial-state controls and formal continuations
for n in 64 128; do
  python fault.py 1 --ab 0.3 --units-per-m 1e9 --cells "$n" --triangle triangle.txt --stop -1 --out results/checks
  for rate in 0.01 0.001; do
    python fault.py 1 --ab 0.3 --units-per-m 1e9 --peaked --tau-dot "$rate" --cells "$n" --triangle triangle.txt --stop -1 --out results/checks
    python fault.py 1 --ab 0.8 --peaked --tau-dot "$rate" --cells "$n" --triangle triangle.txt --stop -1 --out results/checks
  done
  for run in min1_max2_aging_0.3 aging_0.5 aging_0.7 aging_0.8 slip_0.5 slip_0.8 slip_0.9; do
    python continue_fault.py "results/fault/fe_${run}_${n}_128_0.8_2008.npz" --stop 4 --out results/checks
  done
done
python fault.py 1 --ab 0.3 --cells 64 --units-per-m 1e9 --triangle triangle.txt --omega-min 1 --omega-max 2 --out results/checks
python fault.py 1 --ab 0.3 --cells 64 --units-per-m 1e12 --triangle triangle.txt --stop -1 --out results/checks
[ -f output/patch_limits.npz ] || python patch_limits.py
python check_limits.py --folder results/fault --extra results/checks --out output
python limit_figures.py
```

</details>

The continuation uses elapsed time from the archived checkpoint, with a separate `limit_4_` prefix. Continuity of all four fields, stress balance and the friction equation are checked. The high-speed trajectories are mathematical diagnostics only. The quasi-static model omits inertia and radiation damping. The primary comparison remains at 10 mm/s.

`output/limit_checks.csv` records each prediction, measurement, signed difference and pass flag. Units for velocity are m/s, stress rate Pa/s, length $L_b$ and work $b\sigma D_c$. Blank fields indicate inapplicable or unavailable diagnostics. Use `python limit_figures.py` to redraw the three figures directly from these two tables.
