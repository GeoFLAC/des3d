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

## Running with MPI

A build with `usempi=1` adds the executables `dynearthsol2d.mpi` and
`dynearthsol3d.mpi` (see [Installation](./installation.md#optional-libraries)).
They read the same configuration files and split the mesh among several
processes, the *ranks*, which can run on several computers. The MPI launcher
sets the number of ranks, and `OMP_NUM_THREADS` the threads of each rank.

On one computer, a short run on 2 ranks checks that the MPI build works:

```console
OMP_NUM_THREADS=1 mpirun -n 2 dynearthsol3d.mpi input.cfg
```

On several computers, list them in a host file, one name per line, and give
each computer a few ranks of several threads. With Open MPI, for 2 ranks of
4 threads on each of 2 computers:

```console
OMP_NUM_THREADS=4 mpirun --hostfile hosts -n 4 --map-by ppr:2:node --bind-to none dynearthsol3d.mpi input.cfg
```

Open MPI binds each rank to one core by default, so the 4 threads of a rank
would share that core: `--bind-to none` lets them use their own. Other MPI
libraries have their own binding options. Under a scheduler, let it start the
ranks; with Slurm, for 2 ranks of 8 threads on each of 2 computers:

```bash
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=2
#SBATCH --cpus-per-task=8
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
srun dynearthsol3d.mpi input.cfg
```

Three rules:

- **Always set `OMP_NUM_THREADS`.** Left unset, every rank takes every
  hardware thread of its computer, and the ranks compete for the cores.
- **Use few ranks with several threads each.** The time steps are spread over
  the ranks, but setup, remeshing and output are done by the first rank alone,
  on its own threads. On one computer, threads alone are usually faster than
  ranks; MPI pays off when a model needs more cores or memory than one
  computer has.
- **Check what the run got.** The start of the run prints
  `[runtime][mpi] ranks=..., threads_per_rank=...` and
  `[runtime][threads] ... omp_num_procs=...`, the hardware threads a rank can
  use; `omp_num_procs=2` with 4 threads per rank means the threads share a
  core.

The MPI build is experimental: a run that uses an option it does not support
stops at startup and names the option, and GoSPL coupling cannot be built with
it. The [parallel tutorial](../tutorial/fundamentals/parallel.md) times one
model on threads, ranks and mixtures of both, and the solver's
[MPI notes](https://github.com/GeoFLAC/DynEarthSol/blob/master/doc/mpi.md)
describe how the work is divided.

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
