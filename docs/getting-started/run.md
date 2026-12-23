---
sidebar_position: 4
slug: /usage/run
---

# Running DynEarthSol {#running_des3d}

``` console
dynearthsol2d input.cfg
```

or

``` console
dynearthsol3d input.cfg
```

-   Several example input files are provided under `examples/`
    directory. The format of the input file is described in
    `examples/defaults.cfg`.
-   Benchmark cases with analytical solution can be found under
    `benchmarks/` directory.
-   Execute the executable with `-h` flag to see the available input
    parameters and their descriptions.

For a force-balanced mechanical solve within each physical timestep, see
[Choosing a mechanical solver (PT)](../user-guide/numerical-controls/solver.md) and the
[elastic-loading tutorial](../tutorial/fundamentals/elastic.md).

## Running on several cores: OpenMP

Every build runs on OpenMP threads unless it was built with `openmp=0`.
Nothing in the configuration file chooses the number of threads: set
`OMP_NUM_THREADS` when you launch.

```console
OMP_NUM_THREADS=8 dynearthsol2d input.cfg
```

Without it, OpenMP takes every hardware thread of the computer. Use up to the
number of physical cores, not hardware threads, and fewer when other jobs
share the computer. The line `[runtime][threads] ... omp_threads=8` at the
start of the run, also in the run's `.manifest` file, confirms what it used.

## Running on several computers: MPI

A build with `usempi=1` adds the executables `dynearthsol2d.mpi` and
`dynearthsol3d.mpi` (see [Installation](./installation.md#optional-libraries)).
They read the same configuration files; you choose the number of processes,
the *ranks*, with the MPI launcher:

```console
OMP_NUM_THREADS=1 mpirun -n 8 dynearthsol3d.mpi input.cfg     # 8 ranks
OMP_NUM_THREADS=4 mpirun -n 2 dynearthsol3d.mpi input.cfg     # 2 ranks of 4 threads
```

- **Set `OMP_NUM_THREADS` for MPI runs too.** It is the number of threads of
  each rank, so ranks × threads is the number of cores the run uses. Left
  unset, every rank takes every hardware thread and they compete for the
  cores.
- **Prefer few ranks with several threads.** The time steps are spread over
  the ranks, but the setup, remeshing and output are done by the first rank
  alone, on its own threads.
- **On one computer, threads alone are usually as fast.** MPI pays off when a
  model needs more cores or memory than one computer has.
- **The MPI build is experimental.** A run that uses an option it does not
  support stops at startup and names the option, and GoSPL coupling cannot be
  built with it.

The start of the run prints `[runtime][mpi] ranks=...`. On a cluster, launch
through the scheduler (for example `srun` under Slurm) with as many cores
reserved as ranks × threads. The [parallel tutorial](../tutorial/fundamentals/parallel.md)
times one model on threads, ranks and mixtures of both, and the solver's
[MPI notes](https://github.com/GeoFLAC/DynEarthSol/blob/master/doc/mpi.md)
describe how the work is divided and the GPU version.

## Progress reporting

The `sim.info_display_step_interval` parameter controls how often
DES3D prints a status line to the screen:

```cfg
info_display_step_interval = 10   # print progress every 10 simulation steps
```

This parameter replaced the older `info_display_interval` (which was
wall-clock seconds) as of 2026. The value must be a positive multiple
of `mesh.quality_check_step_interval`; DES3D will round it up
automatically and notify you if an adjustment is made.

## Going further

- [Restarting from a checkpoint](../user-guide/running/restart.md)
- [Provenance, warnings and exit codes](../user-guide/running/diagnostics.md)
- [Initial stress](../user-guide/model-setup/initial-stress.md)
- [Choosing a mechanical solver](../user-guide/numerical-controls/solver.md)
