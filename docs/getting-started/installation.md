---
sidebar_position: 2
slug: /usage
---

# Installation

## Docker

If you would rather not install the dependencies yourself, build a Docker
image from the repository root. `build.sh` sets the dimension (`NDIMS=2`) and
the compiler (`gcc-11`, or `clang-14`) at its top: edit them
there or pass them in the environment.

```console
./build.sh
mkdir -p runs && docker run --rm -it --network none -v "$PWD/runs":/home/human/DynEarthSol/runs dynearthsol/gcc-11
```

The shell starts in `~/DynEarthSol`, with `./runs` on the host mounted at
`~/DynEarthSol/runs`. Run models there: results written there stay on the
host, and anything written elsewhere in the container is lost when it exits.
Create `runs` before the first run, since Docker would otherwise create it
owned by root. `--network none` is optional; the image holds everything a
build or a run needs. `build.sh` needs Docker with BuildKit and a regular
clone, not a `git worktree`; the DynEarthSol README has the details.

`GOSPL=1 ./build.sh` builds `dynearthsol/gcc-11-gospl` instead, a 3D
executable with GoSPL coupling and its Python environment included; see
[Coupling with GoSPL](../user-guide/model-setup/gospl.md#running-with-docker).

The rest of this page covers building from source.

## Requirements

1. A C++17 compiler: GNU g++ 8 or newer, NVIDIA nvc++ 25.7 or newer, or
   Clang (CI builds with Clang 14 and 18 and with Apple Clang). Intel's
   compilers are not supported, neither the classic `icpc` nor the oneAPI
   `icpx`, and neither is PGI's `pgc++`: `make` with any of them stops at
   `check-deps`.
2. Make, Git and CMake 3.5 or newer.
3. [HDF5](https://www.hdfgroup.org/solutions/hdf5/): DES writes its results
   in the HDF5-based VTKHDF format, which ParaView reads directly; see
   [Visualizing outputs](./visualize.md).
4. On macOS, the Xcode Command Line Tools and an OpenMP runtime such as
   Homebrew's `libomp`.
5. Python 3 with NumPy and SciPy for the Python tools. Add `h5py` to read
   VTKHDF output and Matplotlib for the PT tutorial figures.

Install them with your package manager:

```console
# macOS (Homebrew)
brew install libomp cmake hdf5

# Debian / Ubuntu
sudo apt install git g++ make cmake libhdf5-dev

# Fedora / RHEL
sudo dnf install git gcc-c++ make cmake hdf5-devel
```

The remesher MMG and the libraries nanoflann and knn-bvh (for `openacc=1`)
are git submodules, which `make` builds itself. Clone with `--recursive`, or
initialize them once after cloning:

```console
git submodule update --init --recursive
```

Optional libraries are listed with the build options that need them
[below](#optional-libraries). These requirements describe Latest; for an older
release, select its manual version and use the dependencies in that release's
README. The [solver README](https://github.com/GeoFLAC/DynEarthSol#building-des)
has the details of every dependency.

## Building

```console
make ndims=2      # dynearthsol2d
make ndims=3      # dynearthsol3d
```

Build options are set on the command line, without editing `Makefile`:

| Option | Values | Description |
|--------|--------|-------------|
| `ndims` | `2`, `3` | Two- (`dynearthsol2d`) or three-dimensional (`dynearthsol3d`) models. |
| `opt` | `0`–`3` | Optimization level, default `2`; `opt=0` for debugging. |
| `openmp` | `0`, `1` | OpenMP threads, default on. `openmp=0` is needed to debug under `valgrind`. |
| `openacc` | `0`, `1` | OpenACC GPU build, with nvc++. |
| `GPU_CC` | e.g. `80`, `90` | GPU compute capability for `openacc=1`. Defaults to that of the GPU found by `nvidia-smi`, or `80`. |
| `NVHPC_HOST_TARGET` | an nvc++ `-tp` target, e.g. `x86-64-v3` | The CPU nvc++ compiles host code for; blank lets it choose the build machine's. Set it when nvc++ aborts on a machine with AVX-512, or to build for older CPUs. |
| `nprof`, `gprof` | `0`, `1` | Profiling with nprof or gprof. |
| `usempi` | `0`, `1` | The experimental MPI executables (`dynearthsol2d.mpi`, `dynearthsol3d.mpi`). |
| `useexo` | `0`, `1` | Import of a 3D ExodusII (`.exo`) mesh, as made by CUBIT. |
| `usegwb` | `0`, `1` | Initial conditions from a Geodynamic World Builder world. |
| `usegospl` | `0`, `1` | Surface processes from GoSPL. Not with `usempi=1`. |

### When `make` does not find a dependency {#finding-dependencies}

`make` finds the packages above on its own, with no paths to edit. To see
what it found, or why it stops:

```console
make config       # prints the compiler and every resolved dependency path
make check-deps   # validates dependencies without building
```

- **HDF5** is located with `pkg-config` and the usual install layouts. To
  force one install (an HPC module, a conda environment), set both
  `HDF5_INCLUDE_DIR` and `HDF5_LIB_DIR`; with only one set, detection fills
  neither.
- **OpenMP on macOS** is searched at the Homebrew prefix of the machine's
  architecture (`/opt/homebrew` on Apple Silicon, `/usr/local` on Intel), not
  through `PATH`, which on a Mac that has used both prefixes often points at
  the wrong one. `OPENMP_ROOT_DIR` forces a specific runtime.

On macOS, DES sets `OMP_WAIT_POLICY=active` at startup, which avoids a slowdown
from `libomp`'s default on Apple Silicon; set the variable yourself to
override it.

## Optional libraries

| Option | Needs |
|--------|-------|
| `usempi=1` | An MPI C++ wrapper and METIS 5 (`METIS_INCLUDE_DIR`, `METIS_LIB_DIR`); see the solver's [MPI quick start](https://github.com/GeoFLAC/DynEarthSol/blob/master/doc/mpi-quickstart.md). |
| `useexo=1` | The Exodus library of [SEACAS](https://github.com/sandialabs/seacas), built on the same HDF5 that DES links, as in the [solver README](https://github.com/GeoFLAC/DynEarthSol#optional-packages), which installs it where `make` looks. 3D only. |
| `usegwb=1` | An installed [Geodynamic World Builder](https://geodynamicworldbuilder.github.io/), found at `GWB_DIR` (default `~/opt/WorldBuilder`); see [Building with GWB](../user-guide/model-setup/gwb.md#building-with-gwb). |
| `usegospl=1` | GoSPL and its Python environment; see [Coupling with GoSPL](../user-guide/model-setup/gospl.md#installation), or use the Docker image above. |
| `openacc=1` | The NVIDIA HPC SDK. |
