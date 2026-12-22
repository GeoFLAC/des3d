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

`GOSPL=1 ./build.sh` builds `dynearthsol/gcc-11-gospl` instead: a 3D executable
with GoSPL coupling, the `gospl` conda environment and `gospl_extensions`
included, so no conda setup is needed on the host. See
[Coupling with GoSPL](../user-guide/model-setup/gospl.md#running-with-docker) for how to run it.

The rest of this page covers building from source.

## Requirements

1. A C++17 compiler: GNU g++ 8 or newer, NVIDIA nvc++ 25.7 or newer, or
   Clang (CI builds with Clang 14 and 18 and with Apple Clang). Intel's
   compilers are not supported, neither the classic `icpc` nor the oneAPI
   `icpx`, and neither is PGI's `pgc++`: `make` with any of them stops at
   `check-deps`.
2. Make, Git (`make` fetches the submodules with it) and CMake 3.5 or newer,
   which configures the bundled MMG.
3. [HDF5](https://www.hdfgroup.org/solutions/hdf5/): DES writes its results
   in the HDF5-based VTKHDF format, so HDF5 is required. `make` locates it
   itself (see [HDF5](#hdf5) below).
4. On macOS, the Xcode Command Line Tools and an OpenMP runtime such as
   Homebrew's `libomp`.
5. Python 3 with NumPy and SciPy for the Python tools. Add `h5py` to read
   VTKHDF output and Matplotlib for the PT tutorial figures.
6. Optional: MPI and METIS 5 for `usempi=1`, ExodusII from
   [SEACAS](https://github.com/sandialabs/seacas) for 3D mesh import,
   [Geodynamic World Builder](https://geodynamicworldbuilder.github.io/) for
   `usegwb=1`, GoSPL for `usegospl=1`, and the NVIDIA HPC SDK for
   `openacc=1`.

Install the required packages with your package manager; the build finds them
on its own, with no paths to edit:

```console
# macOS (Homebrew)
brew install libomp cmake hdf5

# Debian / Ubuntu
sudo apt install git g++ make cmake libhdf5-dev

# Fedora / RHEL
sudo dnf install git gcc-c++ make cmake hdf5-devel
```

These requirements describe Latest. For an older release, select its
manual version and use the dependencies in that release's README. The
[current solver README](https://github.com/GeoFLAC/DynEarthSol#building-des)
has the details of every dependency.

### Submodules (mmg, nanoflann, knn-bvh)

`mmg` and `nanoflann` are always needed, and `knn-bvh` with `openacc=1`.
They are bundled as git submodules and built automatically by `make`; no
separate installation or path configuration is required. After cloning,
initialize them once:

```console
git submodule update --init --recursive
```

`make` will also auto-initialize stale submodules, but running the
command above explicitly after cloning is recommended.

## Configuration

### Build options

| Parameter Name | Possible Values | Description |
|----------------|-----------------|-------------|
| `ndims`        | `2`, `3`        | Choose `2` for two-dimensional models (`dynearthsol2d`) or `3` for three-dimensional models (`dynearthsol3d`). |
| `opt`          | `0`, `1`, `2`, `3` | Integer value for optimization level. |
| `openacc`      | `0`, `1`        | Disable (`0`) or enable (`1`) OpenACC build. |
| `GPU_CC`       | compute capability, e.g. `80`, `90` | GPU compute capability to target when `openacc=1`. Defaults to the capability of the GPU detected on the host (via `nvidia-smi`), or `80` if none is detected. `make config` prints the value in use. |
| `NVHPC_HOST_TARGET` | an nvc++ `-tp` target, e.g. `x86-64-v3` | With nvc++, the CPU the host code is compiled for. Blank (the default) lets nvc++ choose the build machine's own CPU. Set it when nvc++ aborts on a machine with AVX-512, or to build for older CPUs. |
| `openmp`       | `0`, `1`        | Disable (`0`) or enable (`1`) OpenMP build. |
| `nprof`       | `0`, `1`        | Disable (`0`) or enable (`1`) profiling with nprof. |
| `gprof`       | `0`, `1`        | Disable (`0`) or enable (`1`) profiling with gprof. |
| `usegwb`       | `0`, `1`        | Disable (`0`) or enable (`1`) initial conditions from a [Geodynamic World Builder](../user-guide/model-setup/gwb.md) world. Needs an installed GWB; `GWB_DIR` names it (default `~/opt/WorldBuilder`). |
| `useexo`       | `0`, `1`        | Disable (`0`) or enable (`1`) import of an .exo mesh, usually created with the meshing software, CUBIT. Note: Only a 3D mesh can be imported currently.|
| `usempi`       | `0`, `1`        | Build the experimental MPI executable (`dynearthsol2d.mpi`, `dynearthsol3d.mpi`). Needs an MPI C++ wrapper and METIS 5 (`METIS_INCLUDE_DIR`, `METIS_LIB_DIR`); see the solver's [MPI quick start](https://github.com/GeoFLAC/DynEarthSol/blob/master/doc/mpi-quickstart.md). |
| `usegospl`     | `0`, `1`        | Couple the surface processes with GoSPL; see [Coupling with GoSPL](../user-guide/model-setup/gospl.md). Not with `usempi=1`. |

### Required libraries

#### `HDF5`
DES writes its results in the HDF5-based VTKHDF format (compressed, often
~50% smaller, and viewable directly in ParaView without conversion), so every
build needs HDF5:

- install HDF5 with your package manager (`brew install hdf5` on macOS,
  `apt install libhdf5-dev` on Debian/Ubuntu, `dnf install hdf5-devel` on
  Fedora/RHEL); it is commonly pre-installed already.
- `make` locates the include and library paths itself via `pkg-config` and
  the usual install layouts. To force one specific install (an HPC module, a
  conda environment), set both `HDF5_INCLUDE_DIR` and `HDF5_LIB_DIR`; with
  only one set, detection fills neither. `make check-deps` stops with install
  advice when HDF5 is missing.

See [Visualizing outputs](./visualize.md) for the VTKHDF file format and the
`2vtk.py --update-vtkhdf` workflow.

#### `MMG`
MMG, the remesher, is bundled as a git submodule and built by every `make`
with CMake; there is nothing to enable or configure. See
[Adaptive mesh refinement with MMG](../user-guide/numerical-controls/mmg.md).

### Optional external libraries

#### `ExodusII`
If you want to import an `ExodusII` mesh (.exo), 
- build the Exodus library of [SEACAS](https://github.com/sandialabs/seacas)
  on the same HDF5 that DES links, following the procedure in the
  [solver README](https://github.com/GeoFLAC/DynEarthSol#optional-packages),
  which installs it where `make` looks for it.
- set `useexo = 1` and `ndims = 3`. Only 3D exodus mesh can be imported. 

#### `Geodynamic World Builder`
To set the initial temperature, marker materials or weak zone from a
[Geodynamic World Builder](https://geodynamicworldbuilder.github.io/) world
(`ic.temperature_option`, `ic.mattype_option` or `ic.weakzone_option` 936):

- build GWB (CMake 3.5 or newer, a C++14 compiler) as a shared library and
  install it:
  ```bash
  git clone https://github.com/GeodynamicWorldBuilder/WorldBuilder.git
  cmake -S WorldBuilder -B WorldBuilder/build -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=ON -DWB_ENABLE_TESTS=OFF -DWB_ENABLE_PYTHON=OFF \
    -DWB_MAKE_FORTRAN_WRAPPER=OFF -DCMAKE_INSTALL_PREFIX=$HOME/opt/WorldBuilder
  cmake --build WorldBuilder/build -j 4
  cmake --install WorldBuilder/build
  ```
- set `usegwb = 1`, and `GWB_DIR` if GWB is installed elsewhere. GWB puts its
  library in `bin/`, which `GWB_LIB_DIR` overrides.

See [Initial conditions from Geodynamic World Builder](../user-guide/model-setup/gwb.md).

## Building

```BASH
$ make
```

Build options can be set on the command line without editing `Makefile`: e.g.,

-   To build optimized executable (default optimization level, 2): `make`
-   To build a debugging executable: `make opt=0` 
-   To build the executable without `OpenMP`: `make openmp=0` 
    - This build is necessary to debug the code under `valgrind`.

### macOS (Apple Silicon)

Apple's built-in Clang supports OpenMP compilation but ships no OpenMP
runtime. Install the runtime with Homebrew, together with CMake and HDF5:

```console
brew install libomp cmake hdf5
```

Then a plain build finds everything on its own, no paths to edit and none
to pass on the command line:

```console
make ndims=2
```

OpenMP is searched at the Homebrew prefix matching the machine's
architecture (`/opt/homebrew` on Apple Silicon, `/usr/local` on Intel), not
via `PATH`; this matters on a Mac that has ever used both prefixes, where
`PATH` often points at an install of the wrong architecture. If a build picks
up something unexpected:

```console
make config       # prints the compiler and every resolved dependency path
make check-deps   # validates dependencies without building
```

`OPENMP_ROOT_DIR` can be set on the command line to force
a specific runtime install when the search doesn't find the right one.

At startup, DES3D automatically sets `OMP_WAIT_POLICY=active` on macOS
to avoid a performance regression caused by `libomp`'s default
zero-blocktime on Apple Silicon. You can override this by setting the
variable in your environment before running the executable.
