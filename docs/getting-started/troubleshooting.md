---
sidebar_position: 6
slug: /getting-started/troubleshooting
title: Troubleshooting
description: Common problems when building and running DynEarthSol, and where to look first.
---

# Troubleshooting

When a run stops, DynEarthSol prints a two-digit exit code and its category.
The first digit says where to look: `1x` is the input, `2x` the environment
(files, libraries), and `3x`–`6x` the computation or the code itself. The
full table is in [exit codes](../user-guide/running/diagnostics.md#exit-codes).

## Building

`make config` prints the compiler and every dependency path the build
resolved, and `make check-deps` checks them without building.

| Symptom | Check |
| --- | --- |
| HDF5 headers or library not found | Install the development package (`libhdf5-dev` on Ubuntu, `hdf5` with Homebrew). Python's `h5py` does not provide it. Set both `HDF5_INCLUDE_DIR` and `HDF5_LIB_DIR` only if the wrong installation is picked up. HDF5 is required: there is no build without it. |
| `omp.h` or `libomp` not found on macOS | `brew install libomp`, then rebuild. |
| `cmake` not found while building MMG | Install CMake 3.5 or newer (`apt install cmake`, `brew install cmake`). Every build configures the bundled MMG with it. |
| `unknown make variable(s): usemmg` (or `hdf5`) | Drop the variable: MMG and HDF5 are now part of every build, and `make` refuses variables it does not know. |
| nvc++ aborts while compiling, naming `X86ISD::SCALEFS` | On a CPU with AVX-512, nvc++'s back end fails for the host code it targets by default. Build with `NVHPC_HOST_TARGET=x86-64-v3`. |
| `Unsupported compiler` from `check-deps` | Use g++, clang++ or nvc++. Intel's `icpc` and `icpx` and PGI's `pgc++` are not supported. |
| Missing `nanoflann`, `knn-bvh` or `mmg` sources | `make` fetches the submodules a build needs, which fails without internet access. On such a computer, clone with `--recursive`, or run `git submodule update --init --recursive` where you have access. |
| METIS not found with `usempi=1` | Install METIS 5 (`libmetis-dev` on Ubuntu, `metis` with Homebrew), or set `METIS_INCLUDE_DIR` and `METIS_LIB_DIR`. |
| An option a page uses is not recognized | The executable is from an older revision. Check `./dynearthsol2d -h` and the revision a tutorial was checked with (its *At a glance* box). |

See [Installation](./installation.md) for dependencies and build options.

## Starting a run

| Symptom | Check |
| --- | --- |
| Exit `10` or `11` before the first step | A configuration error: a misspelled or retired parameter, or a value out of range. The message names the parameter. Look it up in the [parameter reference](../reference/parameters.md). The MPI and GPU executables also stop with `11` on an option they do not support; run that model with the CPU executable. |
| Exit `12` | The `.poly` or `.exo` mesh file is malformed. See [making a mesh with a `.poly` file](../user-guide/model-setup/poly-meshes.md). |
| Exit `20` | A file could not be opened, often the `.poly` file. Run from the directory that holds both the input file and the `.poly` file, or give its path in `mesh.poly_filename`. |
| Exit `21` | Reading or writing a file failed, for example an HDF5 frame on a full disk. |
| Exit `22` when restarting | The checkpoint does not match this executable: it was written by an older file-format revision or lacks records this version needs. See [checkpointing and restart](../user-guide/running/restart.md). |
| Exit `30` or `31` | The feature is not available in this dimension (`30`), or the executable was built without the library it needs (`31`), for example GoSPL, Exodus or World Builder. |
| Exit `52` at startup | A GPU executable found no usable GPU: check `CUDA_VISIBLE_DEVICES` and `ACC_DEVICE_TYPE`, or run a CPU executable. See [Running on NVIDIA GPUs](./run.md#running-on-nvidia-gpus-openacc). |

## During a run

| Symptom | Check |
| --- | --- |
| Exit `50`: NaN or non-finite value | The run prints the affected fields and the first bad element and node. Common causes are a time step too large (`control.dt_fraction`), a `control.inertial_scaling` so small that inertia dominates (see [mass scaling](../theory/solution-scheme/massscaling.md)), or a badly distorted mesh. |
| Exit `51`: lookup failed | A marker or point could not be placed in the mesh. Usually a NaN or a badly distorted mesh that reached the markers before it was detected; check as for `50`. |
| Exit `52`: out of memory | The run needed more memory than it got. Use a coarser mesh, fewer markers per element, or a computer or job with more memory; under MPI, rank zero holds the whole mesh for remeshing and output. |
| Exit `53`: GoSPL step failed | The coupled GoSPL step raised an error; its message is in the log. See [Coupling with GoSPL](../user-guide/model-setup/gospl.md#troubleshooting). |
| Exit `54`: no convergence | Either the PT iterations did not converge (see the PT controls in [choosing a mechanical solver](../user-guide/numerical-controls/solver.md)), or the plastic update found no admissible Mohr–Coulomb stress, reported as `no admissible Mohr-Coulomb return`. The message after it says what to change: a smaller time step for a non-finite stress, or a strength law whose change is spread over a range of plastic strain (`pls0` and `pls1` further apart). |
| Exit `40`–`42`: meshing failed | Triangle or TetGen could not build the initial mesh, or MMG could not rebuild a mesh that became too distorted. Check the quality settings in `[mesh]` and the [remeshing](../theory/remeshing.md) options. |
| Exit `60` or `61` | An internal check failed: a bug. Please report it, as below. |
| Very slow on a small mesh | Too many threads for the work: set `OMP_NUM_THREADS` to 1 or a few. See [Running on several cores](./run.md#running-on-several-cores-openmp). |

## Output

| Symptom | Check |
| --- | --- |
| No `.vtkhdf` files | Every output frame is a `.vtkhdf` file. If none appear, the run stopped before its first output: check the log and the exit code. |
| `2vtk.py` skips frames of a restarted run | Convert with `2vtk.py -g <restarted modelname>` to include the parent run's frames. See [visualizing outputs](./visualize.md#restarted-models). |
| Lost `.info` file | `utils/recreate_info.py` rebuilds it from the frame files. |

## Getting help

If the problem remains, open an issue in the
[DynEarthSol issue tracker](https://github.com/GeoFLAC/DynEarthSol/issues)
with the input file, the exit code and message, and the run's
`<modelname>.manifest`, which records how the executable was built and run.
