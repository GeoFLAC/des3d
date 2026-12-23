---
sidebar_position: 7
slug: /tutorial/parallel
title: "Running in parallel: OpenMP and MPI"
description: Time one 3D model on OpenMP threads, MPI ranks and both, and learn which parts of a run speed up and which do not.
---

# Running in parallel: OpenMP and MPI

DES runs in parallel two ways. Every build uses **OpenMP** threads, which share
one process's memory on one computer. The separate MPI build runs several
**MPI ranks**, each holding a part of the mesh, which can also span computers.
This tutorial times one 3D model on 1 to 16 threads, on 1 to 16 ranks and on
mixtures of the two, and finds which parts of a run speed up and which do not.

:::info At a glance

| | |
| --- | --- |
| Dimension | 3D |
| Build | `make ndims=3`, and `make ndims=3 usempi=1` for MPI |
| Run time | under a minute and a half per run; about half an hour for every setup below |
| Inputs | [`scaling.cfg`](/tutorial/parallel/scaling.cfg), [`seed.cfg`](/tutorial/parallel/seed.cfg), [`restarted.cfg`](/tutorial/parallel/restarted.cfg), [`remeshing.cfg`](/tutorial/parallel/remeshing.cfg) and [`timing.py`](/tutorial/parallel/timing.py), or the [bundle](/tutorial/parallel/parallel.zip) |
| Checked with | DynEarthSol `f074408`, on one Intel i7-10700 (8 cores, 16 hardware threads) with Open MPI 5.0.7 |

:::

## What you will learn

- How fast threads, ranks and mixtures of both run the same model
- How to read DES's time summary: setup, time steps, remeshing, output
- Why ranks with several threads need their own cores
- Which work is spread over threads and ranks, and which is done by one process
- Why a model that remeshes often prefers threads to ranks

## Prerequisites

[Your first model](./first-model.md) and the
[explicit-solver tutorial](./explicit-solver.md). Build both 3D executables
in the DynEarthSol checkout:

```bash
make ndims=3
make ndims=3 usempi=1 MPI_CXX=mpicxx
```

The second needs an MPI library with its C++ wrapper and METIS 5 (on Debian
or Ubuntu, `libopenmpi-dev` and `libmetis-dev`); add
`METIS_INCLUDE_DIR=... METIS_LIB_DIR=...` if METIS is elsewhere. It writes
`dynearthsol3d.mpi`. See [Installation](../../getting-started/installation.md).
Put the bundle in a new directory inside the checkout.

## The model

`scaling.cfg` is the block of [Your first model](./first-model.md) in 3D:
20 × 10 × 10 km, elasto-plastic, shortened by its left wall, with 400 m
elements, 15,176 nodes and 78,743 tetrahedra. It runs a fixed 2000 steps and
writes frames only at the start and the end, so every run does the same
work. The mesh never changes:

```cfg
[sim]
max_steps = 2000                # a fixed amount of work
output_step_interval = 2000     # frames at the start and the end only

[mesh]
resolution = 400                # about 15,000 nodes and 79,000 elements
quality_check_step_interval = 100000   # never remesh during the timing
```

As in [Running DynEarthSol](../../getting-started/run.md#running-on-several-cores-openmp),
you choose the parallelism when you launch:

```bash
OMP_NUM_THREADS=8 ../dynearthsol3d scaling.cfg                                  # 8 threads
OMP_NUM_THREADS=1 mpirun -n 8 ../dynearthsol3d.mpi scaling.cfg                  # 8 ranks
OMP_NUM_THREADS=4 mpirun --bind-to none -n 2 ../dynearthsol3d.mpi scaling.cfg   # 2 ranks of 4 threads
```

`OMP_NUM_THREADS` sets the threads of each process, so the last line uses
8 cores; *What to look for* explains its `--bind-to none`. Give each run
its own directory, since they all write `scaling.*`.

## Read the time summary

Every run ends with a time summary. For one thread:

```text
Time summary...
  Execute : 000:01:24.5
  Initiate: 000:00:22.3 (26.4%)
  Compute : 000:01:00.9 (72.0%)/ 2000 = 0.030442 s/step
  Output  : ...
```

`Initiate` is the setup, `Compute` the time steps. The lines DES prints at
start, `[runtime][threads] ... omp_threads=1, ..., omp_num_procs=16` and for
MPI `[runtime][mpi] ranks=...`, confirm what the run used; the same lines are in
`scaling.manifest`.

## Time it

Run each setup in its own directory and let `timing.py` collect the
summaries:

```bash
for t in 1 2 4 8 16; do
  mkdir -p runs/omp$t && cp scaling.cfg runs/omp$t/
  (cd runs/omp$t && OMP_NUM_THREADS=$t ../../../dynearthsol3d scaling.cfg > run.log)
done
for r in 1 2 4 8 16; do
  mkdir -p runs/mpi$r && cp scaling.cfg runs/mpi$r/
  (cd runs/mpi$r && OMP_NUM_THREADS=1 mpirun -n $r ../../../dynearthsol3d.mpi scaling.cfg > run.log)
done
python3 timing.py runs
```

Open MPI may refuse more ranks than physical cores; add `--oversubscribe` to
`mpirun` for the 16-rank run. Hybrid runs are directories named `hRxT`, for
example `runs/h2x4` with `OMP_NUM_THREADS=4 mpirun --bind-to none -n 2`. Run
nothing else on the computer while timing.

```text
run        ranks threads  total s  setup s remesh s    s/step
omp1           1       1     84.5     22.3      0.0  0.030442
omp2           1       2     54.0     22.0      0.0  0.015380
omp4           1       4     39.6     22.0      0.0  0.008167
omp8           1       8     33.6     21.9      0.0  0.005238
omp16          1      16     34.5     21.8      0.0  0.005687
mpi1           1       1     84.0     22.0      0.0  0.030335
mpi2           2       1     56.2     22.2      0.0  0.016318
mpi4           4       1     41.7     22.6      0.0  0.008897
mpi8           8       1     40.8     26.3      0.0  0.006395
mpi16         16       1     61.1     44.4      0.0  0.006964
h2x4           2       4     36.2     22.5      0.0  0.006162
h4x2           4       2     37.5     23.1      0.0  0.006492
h8x2           8       2     43.1     27.0      0.0  0.007253
```

![Speedup of a time step against the cores used, for threads, ranks and mixtures](../img/parallel/speedup.png)

## What to look for

**The time steps scale.** A step takes about half as long on 2 threads or
ranks, and 3.4 to 3.7 times less on 4. On 8 it is 5.8 times faster with
threads and 4.8 times with ranks. Past a few cores the cores most likely wait
on the memory they share rather than on arithmetic. 16 is slower than 8: this
computer has 8 cores, each running two hardware threads, and a second thread
on a busy core competes for it rather than adding to it.

**Threads beat ranks on one computer**, here by about 20 % at 8 cores. Ranks
exchange the values on their shared boundaries every step; threads read them
from shared memory. Mixtures fall between, and fewer ranks with more threads
are better: 2 ranks of 4 threads were 18 % slower than 8 threads, and 4 %
faster than 8 ranks. Ranks pay off when one computer is not enough: they are
the only way to use the cores and the memory of several computers.

**Threads need cores of their own.** Launched without
`--bind-to none`, the 2 ranks of 4 threads took 0.0165 s a step, no faster
than 2 ranks of one thread, and so did the other mixtures. Open MPI binds each
rank to one core by default, and the 4 threads of a rank then share it. The
start-of-run line shows it: `omp_num_procs=2`, the two hardware threads of one
core, instead of 16. Single-thread ranks are fine with the default binding,
here even 6 % faster than without it.

**The setup does not scale at all.** It takes 22 s whatever the number of
threads, a quarter of the one-thread run and two thirds of the 8-thread one.
It is TetGen building and improving the 3D mesh, which runs on one core, and
with more ranks the mesh must also be partitioned and sent out (44 s at 16
ranks). However fast the steps go, the run is never faster than its
serial parts.

**The answer does not change.** Every output field after 2000 steps is bit
for bit the same in every run above.

## Mesh once, run many times

When you run a model many times, for timing as here or for a set of
experiments, build the mesh once. Every frame DES writes can be
[restarted](../../user-guide/running/restart.md) from, frame 0 included.
`seed.cfg` runs no steps and writes frame 0; `restarted.cfg` starts from it:

```cfg
[sim]
modelname = restarted
is_restarting = yes             # start from frame 0 of seed.cfg: no meshing
restarting_from_modelname = seed
restarting_from_frame = 0
```

```bash
../dynearthsol3d seed.cfg
OMP_NUM_THREADS=8 ../dynearthsol3d restarted.cfg
```

The setup falls from 22 s to 0.2 s (0.6 s on 8 ranks), and the 8-thread run
from 34 s to 15 s. To restart from another directory, copy
`seed.save.000000.vtkhdf`, `seed.info` and `seed.manifest` there.

## When the mesh changes: remeshing

`remeshing.cfg` is `restarted.cfg` made to remesh every 200 steps, ten
remeshes in the run:

```cfg
[mesh]
quality_check_step_interval = 200  # check the mesh every 200 steps ...
min_quality = 0.99              # ... and remesh at every check
```

| Setup | Time per remesh | Remeshing share of the run | Total |
| --- | ---: | ---: | ---: |
| 1 thread | 8.2 s | 53 % | 154 s |
| 8 threads | 3.4 s | 69 % | 50 s |
| 2 ranks × 4 threads | 4.4 s | 73 % | 60 s |
| 8 ranks × 1 thread | 8.4 s | 83 % | 101 s |

Remeshing, with MMG and the transfer of fields and markers to the new mesh,
is done by the first rank alone, using its own threads, while the other ranks
wait; the whole mesh is gathered to it first and partitioned and sent out
again afterwards. So 8 threads cut the time of a remesh by more than half,
while 8 single-thread ranks are no faster than one thread. The same holds for
the other work only the first rank does: phase changes, marker creation,
prescribed fault slip, surface processes beyond simple diffusion, and output.

## Choosing a setup

The measurements give the advice of
[Running DynEarthSol](../../getting-started/run.md#running-with-mpi):
threads up to the physical cores on one computer; MPI only when one computer
is not enough, with few ranks per computer and several threads each, started
with `--bind-to none`; and a timing of a few hundred steps of your own model
before a long run, since where remeshing, output or setup dominate, more cores
help little.

## Exercises

- Halve `resolution` (eight times the elements) and repeat the 1- and 8-thread
  runs. Does the speedup improve?
- Remesh every 1000 steps instead of 200 and compare the 8-thread and 8-rank
  totals.
- On a computer with two sockets or on a cluster node, compare one rank of all
  threads with one rank per socket (`mpirun -n 2 --map-by socket --bind-to socket`,
  with `OMP_NUM_THREADS` the cores of a socket).
