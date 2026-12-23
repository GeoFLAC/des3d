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
OMP_NUM_THREADS=4 mpirun --bind-to none -n 2 dynearthsol3d.mpi input.cfg   # 2 ranks of 4 threads
```

- **Set `OMP_NUM_THREADS` for MPI runs too.** It is the number of threads of
  each rank, so ranks × threads is the number of cores the run uses. Left
  unset, every rank takes every hardware thread and they compete for the
  cores.
- **Let a rank's threads use their own cores.** Open MPI binds each rank to
  one core by default, so the threads of a rank then share that core and run
  no faster than one. Add `--bind-to none` when ranks have several threads, or
  give each rank its cores with `--map-by slot:PE=4` for 4 threads. The line
  `[runtime][threads] ... omp_num_procs=` shows how many hardware threads a
  rank can use.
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

## Running on NVIDIA GPUs: OpenACC

A build with `openacc=1`, made with the NVIDIA HPC SDK's `nvc++`, adds
`dynearthsol2d.gpu` and `dynearthsol3d.gpu` (see
[Installation](./installation.md#building)). They read the same configuration
files and run the time steps on the GPU:

```console
make ndims=3 openacc=1               # GPU_CC=90 to build for another GPU
dynearthsol3d.gpu input.cfg
CUDA_VISIBLE_DEVICES=1 dynearthsol3d.gpu input.cfg   # on the second GPU
```

- **Check the device line.** The start of the run prints
  `[runtime][device] kernel=GPU`. A GPU build that finds no GPU stops with
  exit code `52` (see [Diagnostics](../user-guide/running/diagnostics.md#exit-codes)).
- **Some work stays on the CPU.** Remeshing with MMG and the setup run on the
  CPU, on OpenMP threads (`OMP_NUM_THREADS`) unless built with `openmp=0`.
  A model that remeshes often gains less from the GPU.
- **Measure before a long run.** The GPU pays off on large models; time a few
  hundred steps of your own model on the CPU and the GPU, the whole run and
  not only the step time.

For several GPUs, build with `usempi=1 openacc=1`, with an MPI wrapper around
`nvc++`, which makes `dynearthsol2d.mpi.gpu` and `dynearthsol3d.mpi.gpu`. Run
one rank per GPU, each on its own device:

```console
mpiexec -n 2 dynearthsol3d.mpi.gpu input.cfg     # 2 GPUs
```

The solver's [MPI quick start](https://github.com/GeoFLAC/DynEarthSol/blob/master/doc/mpi-quickstart.md#one-or-two-nvidia-gpus)
gives the build commands and a check of a two-GPU run.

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
